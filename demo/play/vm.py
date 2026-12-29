"""The playground's machine: the service (`software/service`) on the machine twin (`simulation/twin`), on one thread.

`serve.py` runs the same parts on two kinds of thread: the machine's own, and the server's pool. A browser's Python (Pyodide) has
one thread, so `VM` takes `serve.MachineThread`'s place and `serve.Service`'s, and nothing else: the machine is `pickplace.Machine`,
the jobs are `jobs.Jobs`, the answers are `api.build`'s application, the camera is the twin's, read by `station.Station` from pixels.
What differs from `serve.py`, all of it here:

- **One thread.** `turn()` is one pass of `MachineThread.run`'s loop; whoever holds the `VM` calls it again and again. A request
  (`http`) is answered between two turns, or, where `pace` can let other work run (below), in the middle of a move, as on the Pi.
  `call` runs a request's work for the machine at once if the machine is between two turns; if it is in a move the work waits for
  the turn to end and the request is told `busy`, which is what `api.start` answers after its two seconds on the Pi.
- **Time.** The twin charges every command its seconds and returns at once. `pace(seconds)` is called after each command with
  what it cost, so the caller can let that time pass (at whatever speed it likes) before the next command is sent.
- **What is seen.** `emit(frame)` gets the twin's state after every command, in the shape `demo/build.py`'s `Recorder` writes,
  so the playground's picture is drawn by the walk-through's own code. `seconds` is new: what the command cost.
- **A person.** `person(act, …)` is what somebody standing at the machine does to it: a tray pulled, cards set on it, a cover
  lifted. These go to the twin, never to the service: the service learns of them the way it would, from its switches.
- **The plug** (`person("power_cut")`, T-0440). The twin loses its power, whatever it was doing; the service is gone from that moment
  (`_plug_out`) and a new one starts on the same folder and the same twin, as on the Pi when mains comes back.
- **No `/events`.** Its feed needs a thread of its own (`events.Feed`); the app reads `/status` and `/attention` instead.

    python3 demo/play/vm.py DIST_PLAY     # a short session on the built cards, printed: for a look without a browser
"""
from __future__ import annotations

import asyncio
import io
import json
import logging
import shutil
import sqlite3
import sys
import tempfile
import zipfile
from concurrent.futures import TimeoutError as NotYet
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
for _part in ("software/service", "simulation/twin", "simulation/camera", "software/recognition"):
    if str(ROOT / _part) not in sys.path:
        sys.path.insert(0, str(ROOT / _part))

from decklist import Names, Unreadable, read  # noqa: E402

log = logging.getLogger("card-catalog.play")

TRAYS = {"feed": "input", "retrieved": "output", "reject": "reject"}        # ICD-04's tray names to ICD-05's pocket roles
PERSON_OPS = {"pull": "pull", "push": "close", "put": "load", "take": "take", "open_cover": "cover_off", "close_cover": "cover_on",
              "clear_jam": "jam_cleared", "next": "arranged", "power_cut": "power_cut"}
COLUMN_STEPS = ("cap_off", "base_on", "bins_on", "frame_on", "covers_on", "cap_on")      # `demo/grow.json`'s, which the picture plays (a test holds them);
                                                                      # a column comes off by the same list backward (ADR-0027 Amendment 3)
DRAWN_COLUMNS = 3                                                      # as wide as cad's manifest draws the wall (`demo/cad_positions.json`; the same test)
FAULTS = ("missed", "double", "jam", "blocked", "unseated")            # what `person("next", fault=…)` may ask of the twin
SAVED_FORMAT = 2                                                      # of `VM.saved`'s file and `VM.kept`'s first part (T-0439)
LIST_MAX_CHARS = 50_000                                               # [assumed] of a pasted list: a deck with its printings is under 5,000
LIST_MAX_CARDS = 2_000                                                # [assumed] twenty full trays: more in one list is a slip of the finger
NOT_HERE = "The binder has no card of this name."                     # the service's reader says "No card has this name.": here it may well be one
HOST = "localhost"                                                    # a name `api.own_names` knows: the page is the machine's own


def rate_sets() -> list[dict]:
    """How often the twin's faults happen by themselves (T-0440): none, or a set this repository states. `playground.py` puts the list into
    the page. A rate is [the twin's name of the fault, its probability, what it is, its evidence]; no rate is measured, and none is made up here."""
    import params as P  # noqa: PLC0415
    a, invented = P.ASSUMED_RATES, "[assumed]"
    return [
        {"key": "none", "title": "Nothing goes wrong by itself", "about": "Only what you arrange above.", "rates": []},
        {"key": "twin", "title": "The twin's own rates",
         "about": "Round numbers made up to exercise the faults, not estimates (simulation/twin/params.py, ASSUMED_RATES).",
         "rates": [["missed", a.missed, "of picks come up empty", invented], ["double", a.double, "of picks take two cards", invented],
                   ["jam", a.jam, "of placings stick in the pocket's opening", invented]]},
        {"key": "bench", "title": "The most the bench may show",
         "about": "The worst that would still pass (lanes/qa/thresholds.md; simulation/e2e runs on the same three). No machine has been measured.",
         "rates": [["missed", 0.05, "of picks come up empty", "[assumed: TH-P3, at most 25 in 500]"],
                   ["double", 0.02, "of picks take two cards", "[assumed: TH-P2, at most 10 in 500]"],
                   ["jam", 0.0005, "of placings stick in the pocket's opening", "[assumed: section 1's target, 1 in 2,000]"]]},
    ]


class PowerCut(BaseException):
    """Mains went while the service was in the middle of something. Not an `Exception`: no handler of the service's outlives it."""


class Refused(Exception):
    """A person cannot do that to the machine as it stands (cards onto a tray that is shut, say). The text is for them."""


def one_thread() -> None:
    """Starlette runs a plain handler, and a plain error handler, on a thread of its pool. Here they run where they are called:
    there is one thread. Every module of Starlette's that has taken the function's name gets this one in its place."""
    import starlette.applications  # noqa: F401, PLC0415  (and through it the modules that run handlers)
    import starlette.concurrency  # noqa: PLC0415

    import api  # noqa: PLC0415

    async def here(fn, *args, **kwargs):
        return fn(*args, **kwargs)

    for name, module in list(sys.modules.items()):
        if (name == "api" or name.startswith("starlette")) and hasattr(module, "run_in_threadpool"):
            module.run_in_threadpool = here


class _Flag:
    def __init__(self):
        self._set = False

    def set(self) -> None:
        self._set = True

    def is_set(self) -> bool:
        return self._set


class _Asked:
    """What `MachineThread.call` returns, for one thread: done at once, or waiting for the turn in flight to end."""

    def __init__(self, fn):
        self.fn, self.done, self.value, self.error, self.dropped = fn, False, None, None, False

    def run(self, machine) -> None:
        try:
            self.value = self.fn(machine)
        except BaseException as err:  # noqa: BLE001  the asker's, as `MachineThread.run` hands it on
            self.error = err
        self.done = True

    def result(self, timeout=None):
        if not self.done:
            raise NotYet()
        if self.error is not None:
            raise self.error
        return self.value

    def cancel(self) -> bool:
        if self.done:
            return False
        self.dropped = True
        return True


class VM:
    """`folder`: the service's data folder (catalog, index, calibration); `cards`: where `cards.py` wrote (`cards.json`, `cards/`,
    `index/`). `picture(card id)` returns a card's JPEG bytes; left out, they are read from `cards`. `columns`: how wide a new machine
    is; left out, as ICD-01 draws it. One that is restored is as wide as it was."""

    def __init__(self, folder, cards, emit=None, pace=None, picture=None, columns=None):
        self.folder, self.cards = Path(folder), Path(cards)
        self.emit = emit or (lambda frame: None)
        self.pace = pace or (lambda seconds: None)
        self._picture = picture or (lambda card: (self.cards / "cards" / f"{card}.jpg").read_bytes())
        self._masters: dict = {}
        self._list = None                                        # `_spelled`
        self.machine = None
        self.jobs = None
        self.error: BaseException | None = None
        self.announced, self.started_up = _Flag(), _Flag()
        self._calls: list[_Asked] = []
        self._in_turn = False
        self._cover_open = False
        self._frames = 0
        self.table: list[str] = []                               # cards a person took off a tray, newest last
        self.twin = None
        self.app = None
        self.silent = False                                      # no frames and no waiting: a start that is not watched
        self._found: dict | None = None                          # `restore`: what the machine to be switched on already holds
        self._kept: tuple | None = None                          # `kept`: the catalog's version and `_standing` as last given
        self._looker = None
        self.columns = columns
        self.column_step = 0                                     # how many steps of the change under way are done; the end cap is off while it is not 0.
                                                                 # Which change: a wall as wide as is drawn can only lose a column, the starter only gain one
        self.rates = "none"                                      # which of `rate_sets()` the twin draws its faults from
        self._db = None                                          # the running service's own connection to the catalog
        self._dark = False                                       # the plug was pulled and the service has not been started again

    # ---- a machine that is not new (T-0437, T-0439) --------------------------------------------------------------------------

    def _standing(self) -> str:
        """Everything about the machine that is not in the service's folder, as it stands this moment, as JSON: every card where it
        lies (one on the cup or in a pocket's opening too), the trays, the lid, where the head is, the firmware's saved variables."""
        t = self.twin

        def lying(which) -> dict:
            return {str(p.pocket_id): [c.printing for c in getattr(p, which)] for p in t.pockets.values() if getattr(p, which)}

        # the variables' own store, not `t.offsets`: that is what the service may read, which is nothing while Klipper starts
        return json.dumps({
            "format": SAVED_FORMAT, "columns": t.wall.columns, "piles": lying("stack"), "lodged": lying("lodged"),
            "held": [c.printing for c in t.held], "lost": [c.printing for c in t.lost], "table": self.table,
            "trays": {str(k): v for k, v in t.trays.items() if v}, "cover_open": bool(t.cover_open),
            "column_step": self.column_step, "rates": self.rates,
            "head": {"x_mm": t.x_mm, "y_mm": t.y_mm, "level": t.level, "depth_mm": t.depth_mm, "at": t.at, "down": t.down,
                     "_on_mouth": t._on_mouth},
            "variables": {"offsets": {str(k): v for k, v in t._offsets.items()}, "level_dz": {str(k): v for k, v in t._level_dz.items()},
                          "track_slips": t.track_slips}}, separators=(",", ":"))

    def _folder(self) -> bytes:
        """The service's folder as a power cut would leave it: the catalog as last committed, in one file whatever its write-ahead log
        still held, and the camera's calibration beside it. (The index is the page's own.) Stored, not packed: this is asked for often."""
        with tempfile.TemporaryDirectory() as tmp:
            whole = Path(tmp) / self.catalog_path.name
            db = sqlite3.connect(self.catalog_path)
            try:
                db.execute("VACUUM INTO ?", (str(whole),))
            finally:
                db.close()
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w") as z:
                for path in [whole, *sorted(self.folder.glob("station-*.npz"))]:
                    z.write(path, f"data/{path.name}")
        return buf.getvalue()

    def saved(self) -> bytes:
        """What this machine would still have after its plug was pulled, as one file for `restore`. Only of a machine at rest."""
        t = self.twin
        if self._in_turn or t.held or t.lost or any(p.lodged for p in t.pockets.values()) or any(t.trays.values()) or self.jobs.ready():
            raise RuntimeError("the machine is not at rest: a card is on its way, a tray is out or a job is running")
        buf = io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(self._folder())) as z, zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as out:
            out.writestr("machine.json", self._standing())
            for name in z.namelist():
                out.writestr(name, z.read(name))
        return buf.getvalue()

    def kept(self) -> tuple[str, bytes | None] | None:
        """For a page that keeps the machine as it goes (T-0439): what a power cut at this moment would leave, wherever a card is. The
        first part is `_standing`; the second is `_folder`, or None if nothing was committed since the last answer, and the one given
        then still belongs with the first. None: nothing at all has changed. Both parts go to `restore`."""
        if self._looker is None:                                 # its own connection: `data_version` counts the others' commits
            self._looker = sqlite3.connect(self.catalog_path)
        version, standing = self._looker.execute("PRAGMA data_version").fetchone()[0], self._standing()
        if (version, standing) == self._kept:
            return None
        folder = None if self._kept and version == self._kept[0] else self._folder()
        self._kept = (version, standing)
        return standing, folder

    def restore(self, data: bytes, standing: str | None = None) -> None:
        """Before the first `boot`: the machine that will be switched on is the one `saved` (or `kept`, in its two parts) wrote, not a
        new one. The service then starts on it as after a power cut: it finds its catalog and calibration, homes and counts, and what
        was in the air it finds by its journal (`STATE_MACHINE.md` section 7)."""
        if self.twin is not None or (self.folder / "catalog.db").exists():
            raise RuntimeError("a machine is already here")
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            found = json.loads(z.read("machine.json") if standing is None else standing)
            if found["format"] != SAVED_FORMAT:
                raise RuntimeError(f"a saved machine of format {found['format']}, not {SAVED_FORMAT}")
            self.folder.mkdir(parents=True, exist_ok=True)
            for name in z.namelist():
                if name.startswith("data/"):
                    (self.folder / Path(name).name).write_bytes(z.read(name))
        self._found = found

    def _lay(self, t) -> None:
        """The machine found, on a twin that has just been made: as it stood, and then its power goes. Where a card on the cup falls
        is `Twin.power_loss`'s to say."""
        found, self._found = self._found, None
        for pocket, cards in found["piles"].items():
            t.load(int(pocket), cards)

        def loose(cards) -> list:                                # cards in no pile: set on some pile and taken off it, so the twin numbers them
            pile = next(iter(t.pockets.values()))
            made = t.load(pile.pocket_id, cards)
            del pile.stack[len(pile.stack) - len(made):]
            return made

        for pocket, cards in found["lodged"].items():
            t.pockets[int(pocket)].lodged = loose(cards)
        t.held, t.lost, self.table = loose(found["held"]), loose(found["lost"]), list(found["table"])
        t.trays.update({int(k): v for k, v in found["trays"].items()})
        for name, value in found["head"].items():
            setattr(t, name, value)
        kept = found["variables"]
        t.offsets.clear()                                        # a column not yet calibrated has none
        t.offsets.update({int(k): tuple(v) for k, v in kept["offsets"].items()})
        t.level_dz.update({int(k): v for k, v in kept["level_dz"].items()})
        t.track_slips = kept["track_slips"]
        if found["cover_open"]:
            t.open_cover()
        self.column_step = found.get("column_step", 0)           # neither is in a machine kept or filled before T-0440
        self._draw_from(found.get("rates", "none"))
        t.power_loss()

    def _wide(self, made):
        """`hardware.build` makes its twin as wide as ICD-01 draws the wall. One of another width is made here, as it makes that one."""
        columns = self._found["columns"] if self._found else self.columns
        if columns in (None, made.wall.columns):
            return made
        t = type(made)(params=made.params, layout=made.layout, columns=columns)
        t.offsets.update(dict.fromkeys([*t.pockets, t.layout.station[0]], (0.0, 0.0)))
        return t

    def _draw_from(self, key: str) -> None:
        import params as P  # noqa: PLC0415
        chosen = next((s for s in rate_sets() if s["key"] == key), None)
        if chosen is None:
            raise Refused("There are no such rates.")
        self.rates, self.twin.params.faults = key, P.FaultRates(**{fault: rate for fault, rate, _, _ in chosen["rates"]})

    # ---- start, as `serve.Service` -------------------------------------------------------------------------------------------

    def boot(self) -> None:
        """Everything started in `serve.Service`'s order; returns when start-up's moves are done (the machine homes and counts)."""
        import api  # noqa: PLC0415
        import card_data  # noqa: PLC0415
        import catalog_file  # noqa: PLC0415
        import hardware  # noqa: PLC0415
        import jobs  # noqa: PLC0415
        import station  # noqa: PLC0415
        from pickplace import Machine  # noqa: PLC0415

        one_thread()
        self.folder.mkdir(parents=True, exist_ok=True)
        if not (self.folder / "index").exists():                 # the install's part (ICD-06 section 5): the pair, in place
            shutil.copytree(self.cards / "index", self.folder / "index")
        hw = self.hw = hardware.build("twin", self.folder)
        hw.camera.source = self.master                           # the twin's camera photographs the playground's cards
        if self.twin is None:
            self.twin = hw.motion = hw.camera.twin = self._wide(hw.motion)
            if self._found:
                self._lay(self.twin)
            self._watch_twin()
        else:                                                    # after a power cut: the same machine, the service new
            hw.motion = hw.camera.twin = self.twin
        self.data = card_data.CardData(self.folder)
        self.catalog_path = self.folder / catalog_file.NAME
        self.jobs = jobs.Jobs()
        self.announced, self.started_up = _Flag(), _Flag()
        self.machine, self.error, self._calls = None, None, []
        self._dark = False

        def announce(machine) -> None:
            self.jobs.attach(machine)
            self.machine = machine
            self.app = api.build(self, self.data, card_data.Guide(self.folder), self.catalog_path)
            self.announced.set()

        self._in_turn = True
        try:
            db = self._db = catalog_file.open_catalog(self.catalog_path, hw.motion.pockets.values())
            camera = station.Station(hw.camera, self.data.load(), hw.camera_settings, self.folder, use_ocr=hw.use_ocr)
            Machine(hw.motion, db, station=camera, announce=announce, pause=hw.pause)
        except BaseException as err:
            if self._dark:                                       # the plug again, while it was starting: the next turn starts it again
                return
            self.error = err
            raise
        finally:
            self._in_turn = False
            self.started_up.set()
        if self._dark:
            return
        self._cover_open = False
        self._run_calls()

    def _plug_out(self) -> None:
        """Mains goes this moment. The twin does what it does then (`Twin.power_loss`: a held card falls where the head is). Nothing the
        service was in the middle of reaches the catalog or the machine any more: what it had not committed is rolled back and its
        connection closed, and every command it still tries ends in `PowerCut` (`_wrap`). The next turn starts it again."""
        self._dark, self.app, self.machine = True, None, None
        if self._db is not None:
            self._db.rollback()
            self._db.close()
            self._db = None
        self.twin.power_loss()

    def master(self, card: str):
        """A card's picture as the camera's model wants it (BGR), decoded once."""
        import cv2  # noqa: PLC0415
        import numpy as np  # noqa: PLC0415
        if card not in self._masters:
            try:
                picture = self._picture(card)
            except OSError as err:                               # a filled machine's card, met before its picture was fetched (T-0437)
                import recog  # noqa: PLC0415
                raise recog.CaptureError(f"no picture of card {card}: {err}") from err
            self._masters[card] = cv2.imdecode(np.frombuffer(picture, np.uint8), cv2.IMREAD_COLOR)
        return self._masters[card]

    # ---- the machine's thread, one turn at a time ----------------------------------------------------------------------------

    @property
    def machine_thread(self):                                    # what `serve.Service` calls it
        return self

    def turn(self) -> bool:
        """One pass of `serve.MachineThread.run`'s loop. True: there is more to do at once; False: call again in a while (its
        `WATCH_S`), or sooner when a request or a person has done something."""
        if self._dark and not self._in_turn:                     # mains is back
            self.boot()
            return True
        if self.machine is None or self.error is not None:
            return False
        self._in_turn = True
        try:
            self.jobs.start_own()
            if not self._calls and not self.jobs.ready():
                if not self.machine.stopping:
                    self._watch()
            self._drain()
            self.jobs.step()
        except BaseException as err:  # noqa: BLE001  as the thread's end on the Pi: only a restart is safe
            if self._dark:                                       # `PowerCut`, or what the service met of the closed catalog on its way out
                return True
            self.error = err
            log.critical("the machine's loop ended", exc_info=err)
            raise
        finally:
            self._in_turn = False
        if self._dark:
            return True
        self._run_calls()
        return self.jobs.ready()

    def _drain(self) -> None:
        import attention  # noqa: PLC0415
        while self._calls:
            asked = self._calls.pop(0)
            if asked.dropped:
                continue
            asked.run(self.machine)
            if isinstance(asked.error, attention.Broken):
                raise asked.error

    def _run_calls(self) -> None:
        if self._calls and not self._in_turn and not self._dark and self.machine is not None and self.error is None:
            self._in_turn = True
            try:
                self._drain()
            finally:
                self._in_turn = False

    def call(self, fn) -> _Asked:
        asked = _Asked(fn)
        self._calls.append(asked)
        self._run_calls()
        return asked

    def stop_now(self) -> None:
        err = self.machine.stop_now()
        self.call(lambda m: m.settle_stop(err))

    def cancel(self, job_id: str) -> bool:
        return self.jobs.cancel(job_id)

    def _watch(self) -> None:
        """`serve.MachineThread._watch`, line for line."""
        import motion  # noqa: PLC0415
        m = self.machine
        try:
            if m.state in ("IDLE", "TRAY_OPEN"):
                m._read_tray_switches()
                m.look_at_tray()
            elif m.state == "TRAY_HELD":
                m.watch_held_tray()
            closed = m.covers()["closed"]
            if closed is not None and closed == self._cover_open:
                self._cover_open = not closed
                if closed:
                    m.cover_closed()
                else:
                    m.cover_opened()
        except motion.LinkError as err:
            log.warning("a switch could not be read: %s", err)
        except Exception:  # noqa: BLE001
            log.exception("after a switch changed")

    # ---- the app's requests --------------------------------------------------------------------------------------------------

    async def http(self, method: str, path: str, body: bytes = b"", content_type: str | None = None) -> tuple[int, dict, bytes]:
        """One request to `api.build`'s application, as from the machine's own page: (status, headers, body)."""
        if self.app is None:
            return 503, {"content-type": "application/json"}, b'{"error":"busy","message":"The machine is switching on."}'
        path, _, query = path.partition("?")
        headers = [(b"host", HOST.encode())]
        if content_type:
            headers.append((b"content-type", content_type.encode()))
        scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": method.upper(), "scheme": "http",
                 "path": unquote(path), "raw_path": path.encode(), "query_string": query.encode(), "root_path": "", "headers": headers,
                 "client": ("127.0.0.1", 0), "server": (HOST, 80)}
        sent = [{"type": "http.request", "body": bytes(body), "more_body": False}]
        got = {"status": 500, "headers": {}, "body": bytearray()}

        async def receive():
            if sent:
                return sent.pop(0)
            await asyncio.sleep(3600)                            # nobody hangs up
            return {"type": "http.disconnect"}

        async def send(message):
            if message["type"] == "http.response.start":
                got["status"] = message["status"]
                got["headers"] = {k.decode().lower(): v.decode() for k, v in message.get("headers", [])}
            elif message["type"] == "http.response.body":
                got["body"] += message.get("body", b"")

        if path.endswith("/events"):                             # its feed is a thread (`events.Feed`): not here
            return 404, {"content-type": "application/json"}, b'{"error":"not_found","message":"There is no such address."}'
        await self.app(scope, receive, send)
        return got["status"], got["headers"], bytes(got["body"])

    # ---- what is seen --------------------------------------------------------------------------------------------------------

    def _watch_twin(self) -> None:
        """Every command of the twin sends a frame and is given its time, as `demo/build.py`'s `Recorder` records them."""
        import twin as T  # noqa: PLC0415
        t = self.twin
        for name in T.COMMANDS:
            self._wrap(name)
        look = t.visible_printing

        def visible_printing():
            seen = look()
            if seen:
                self.frame("photo", None, "", 0.0)
            return seen

        t.visible_printing = visible_printing

    def _wrap(self, name: str) -> None:
        t, fn = self.twin, getattr(self.twin, name)

        def wrapped(*args, **kwargs):
            if self._dark:
                raise PowerCut
            before, clock, start = len(t.events), t.clock_s, [t.x_mm, t.y_mm, t.level]
            try:
                return fn(*args, **kwargs)
            finally:
                cost = t.clock_s - clock
                if cost or len(t.events) != before:              # a command refused before it moved shows nothing
                    events = ", ".join(e[0] for e in t.events[before:])
                    f = self.frame(name, t.at, events, cost, send=False)
                    if name == "measure_wall" and t.wall_travel_mm:
                        far, level = t.wall_travel_mm, t.level
                        corners = [start, [start[0], 0.0, level], [far, 0.0, level], [t.x_mm, 0.0, level]]
                        f["path"] = [[round(x, 3), round(y, 3), lv] for n, (x, y, lv) in enumerate(corners)
                                     if n == 0 or corners[n - 1] != [x, y, lv]]
                    self._send(f)
                    if cost and not self.silent:
                        self.pace(cost)
                    if self._dark:                               # pulled while that time passed: the service never hears how it went
                        raise PowerCut

        setattr(t, name, wrapped)

    def frame(self, op: str, pocket, events: str = "", seconds: float = 0.0, send: bool = True) -> dict:
        t = self.twin
        f = {
            "i": self._frames, "clock": round(t.clock_s, 1), "seconds": round(seconds, 3), "phase": "live", "note": "",
            "op": op, "pocket": pocket, "station": t.at_station, "lit": t.lit, "down": t.down, "pump": t.pump,
            "held": [c.printing for c in t.held], "events": events,
            "stacks": {str(p.pocket_id): [c.printing for c in p.stack] for p in t.pockets.values() if p.stack},
            "slide": {str(k): v for k, v in t.trays.items() if v},
            "lodged": {str(p.pocket_id): len(p.lodged) for p in t.pockets.values() if p.lodged},
            "pose": {"x": round(t.x_mm, 3), "y": round(t.y_mm, 3), "level": t.level, "depth": round(t.depth_mm, 3)},
            "wall": [t.wall.columns, t.wall_columns], "cover_open": bool(t.cover_open),
        }
        if op in ("goto_pocket", "goto_station", "tray_release", "park"):
            f["path"] = [[round(x, 3), round(y, 3), lv] for x, y, lv in t.path]
        if t.wall.columns < DRAWN_COLUMNS:                       # the walk-through's first act draws the starter by this, and a column going on
            f["grow"] = self.column_step
        elif self.column_step:                                   # one coming off: the picture is that of the same wall going up, so far from its end
            f["grow"] = len(COLUMN_STEPS) - self.column_step
        if send:
            self._send(f)
        return f

    def _send(self, f: dict) -> None:
        self._frames += 1
        if not self.silent:
            self.emit(f)

    # ---- a person at the machine ---------------------------------------------------------------------------------------------

    def _tray(self, tray: str):
        if tray not in TRAYS:
            raise Refused(f"There is no {tray} tray.")
        return next(p for p in self.twin.pockets.values() if p.role == TRAYS[tray])

    def person(self, act: str, **how) -> dict:
        """One thing somebody does with their hands; returns `bench()`. Raises `Refused` for what hands cannot do."""
        t = self.twin
        if act in ("pull", "push", "put", "take"):
            p = self._tray(how.get("tray"))
            out = t.trays[p.pocket_id] > 0
            if act == "pull":
                if not out:
                    t.pull_tray(p.pocket_id)
            elif act == "push":
                if out:
                    t.push_tray(p.pocket_id)
            elif not out:
                raise Refused(f"The {how['tray']} tray is shut: pull it out first.")
            elif act == "put":
                cards = [str(c) for c in how.get("cards", [])]
                if len(p.stack) + len(cards) > p.capacity:
                    raise Refused(f"A tray takes {p.capacity} cards.")
                t.load(p.pocket_id, cards)
            else:
                n = how.get("count")
                taken = p.stack[:] if n is None else p.stack[len(p.stack) - int(n):]
                del p.stack[len(p.stack) - len(taken):]
                self.table.extend(c.printing for c in taken)
            self.frame(PERSON_OPS[act], p.pocket_id)
        elif act == "open_cover":
            t.open_cover()
            self.frame(PERSON_OPS[act], None)
        elif act == "close_cover" and self.column_step > 1:
            raise Refused("The end cap is off and the column half built: finish it first.")
        elif act == "close_cover":
            t.close_cover()
            self.column_step = 0                                 # the end cap back where it was, if that is what was off
            self.frame(PERSON_OPS[act], None)
        elif act == "clear_jam":
            if not t.cover_open:
                raise Refused("The card is inside: lift the lid first.")
            cards = t.clear_jam(int(how["pocket"]), how.get("to", "top"))
            if how.get("to") == "out":
                self.table.extend(c.printing for c in cards)
            self.frame(PERSON_OPS[act], int(how["pocket"]))
        elif act == "take_loose":                                # a card dropped outside any pocket (`Twin.lost`)
            if not t.cover_open:
                raise Refused("The card is inside: lift the lid first.")
            self.table.extend(c.printing for c in t.lost)
            t.lost.clear()
        elif act == "column":
            self._column(how.get("step"))
        elif act == "column_off":
            self._column_off(how.get("step"))
        elif act == "power_cut":
            self._plug_out()
            self.frame(PERSON_OPS[act], None, "power_loss")
        elif act == "rates":                                     # not hands either
            self._draw_from(how.get("key"))
        elif act == "next":                                      # not hands: the playground arranges what goes wrong next
            if how.get("fault") not in FAULTS:
                raise Refused("No such mishap.")
            t.force_next(how["fault"])
        elif act == "clear_table":
            self.table.clear()
        else:
            raise Refused(f"Nobody can {act} here.")
        return self.bench()

    def _column(self, step) -> None:
        """One of a person's steps of adding a column (ADR-0027 section 3), in their order. The first opens the cover loop; with the last
        the wall is a column longer and the loop is closed (`Twin.add_column`), and the service finds that out by counting."""
        t = self.twin
        if t.wall.columns >= DRAWN_COLUMNS:
            raise Refused(f"The picture is drawn {DRAWN_COLUMNS} columns wide, so this wall cannot grow here.")
        if step != COLUMN_STEPS[self.column_step]:
            raise Refused("That is not the next step.")
        if step == "cap_off":
            if t.x_mm != 0.0 or t.down or t.held:                # what `Twin.add_column` asks for, before anything is taken apart
                raise Refused("The retriever is out in the wall. In the app, More › Columns › Add a column parks it in the tower first.")
            t.open_cover()
        elif step == "cap_on":
            t.add_column()
        self._column_drawn(step, self.column_step + 1)

    def _column_off(self, step) -> None:
        """One of a person's steps of taking the last column off: `COLUMN_STEPS` backward, each named by the step it undoes (T-0501). The
        first opens the cover loop; with the last the wall is a column shorter and the loop is closed (`Twin.remove_column`). As for
        adding one, the service is told nothing: it finds out from the loop and by counting."""
        import params as P  # noqa: PLC0415
        t, done = self.twin, self.column_step
        last = t.wall.columns - 1
        if last < P.COLUMNS_MIN:
            raise Refused("Only a column you added comes off: columns 1 and 2 are the machine.")
        if step != COLUMN_STEPS[-1 - done]:
            raise Refused("That is not the next step.")
        if not done:                                             # all that `Twin.remove_column` asks for, before anything is taken apart
            if n := sum(len(p.stack) + len(p.lodged) for p in t.pockets.values() if p.column == last):
                raise Refused(f"Column {last + 1} still holds {n} {'card' if n == 1 else 'cards'}. In the app, More › Columns › Empty a column moves them first.")
            if t.x_mm != 0.0 or t.down or t.held:
                raise Refused("The retriever is out in the wall. In the app, More › Columns › Empty a column parks it in the tower first.")
            t.open_cover()
        elif done == len(COLUMN_STEPS) - 1:
            t.remove_column()
        self._column_drawn(step, len(COLUMN_STEPS) - done, back=True)

    def _column_drawn(self, step: str, grow: int, back: bool = False) -> None:
        """One more step is done, and here is its frame: step number `grow` of the picture's, played backward if `back`. The last one is
        still drawn as a step, on a wall that is whole after it."""
        self.column_step += 1
        f = self.frame(step, None, send=False)
        f["grow"] = grow
        if back:
            f["back"] = True
        self._send(f)
        self.column_step %= len(COLUMN_STEPS)

    # ---- a pasted decklist (T-0438) --------------------------------------------------------------------------------------------

    def _spelled(self) -> tuple[Names, dict[str, tuple[str, str | None]]]:
        """(what may stand on a line, {it: (the binder's name, the printing it picks or None)}), made once. A printing is one more
        name, `Sol Ring (CLB) 871`: `decklist.read` tries a line's longest spelling first, so it needs to know nothing of printings.
        A double-faced card goes by the binder's name, the card data's (`A // B`) and its front's."""
        if self._list is None:
            if self.machine is None:
                raise Refused("The machine is still switching on: try again in a moment.")
            names, printings = {}, {}
            for c in json.loads((self.cards / "cards.json").read_text())["cards"]:
                known = self.machine.station.printing(c["id"])
                whole = known[0] if known else c["name"]
                for name in dict.fromkeys((c["name"], whole, whole.partition(" // ")[0])):
                    names.setdefault(name, (c["name"], None))
                    printings.setdefault(f"{name} ({c['set']}) {c['number']}", (c["name"], c["id"]))
            meant = {**names, **printings}                       # names first: a front alone must not lead to one printing
            self._list = Names(meant), meant
        return self._list

    def decklist(self, text: str) -> dict:
        """`text` read by the service's own reader against the binder: `cards`, [count, name, printing or None (any: the page's
        choice)] in the list's order; `unread`, every line that gave no card, `{line, text, why}`. The service refuses a list with
        one bad line; a visitor's own deck has many cards that are not here, so here the other lines still count."""
        if len(text) > LIST_MAX_CHARS:
            raise Refused(f"That is too long for a decklist: {len(text)} characters, and {LIST_MAX_CHARS} is the most read here.")
        names, meant = self._spelled()
        lines, unread = text.lstrip("\ufeff").splitlines(), []
        while True:
            try:
                wanted, _ = read("\n".join(lines), names)
                break
            except Unreadable as bad:                            # it names at most `LINES_TOLD` lines at a time
                for b in bad.lines:
                    lines[b["line"] - 1] = ""
                    unread.append(dict(b, why=NOT_HERE if b["why"] == "No card has this name." else b["why"]))
        total = sum(n for _, n in wanted)
        if total > LIST_MAX_CARDS:
            raise Refused(f"That list is {total} cards. Take at most {LIST_MAX_CARDS} at a time.")
        return {"cards": [[n, *meant[said]] for said, n in wanted], "unread": sorted(unread, key=lambda b: b["line"])}

    def bench(self) -> dict:
        """What somebody standing at the machine sees: the trays and what lies on them, the covers, the table. Ground truth
        (the twin's), not what the service believes: that is the app's to say."""
        t = self.twin
        trays = {}
        for tray in TRAYS:
            p = self._tray(tray)
            trays[tray] = {"pocket_id": p.pocket_id, "out": t.trays[p.pocket_id] > 0, "out_mm": t.trays[p.pocket_id],
                           "cards": [c.printing for c in p.stack], "capacity": p.capacity}
        return {"trays": trays, "cover_open": bool(t.cover_open), "table": list(self.table),
                "columns": t.wall.columns, "column_step": self.column_step, "may_grow": t.wall.columns < DRAWN_COLUMNS, "rates": self.rates,
                "held": [c.printing for c in t.held], "clock": round(t.clock_s, 1),
                "loose": [c.printing for c in t.lost],
                "jams": {str(p.pocket_id): [c.printing for c in p.lodged] for p in t.pockets.values() if p.lodged},
                "in_machine": sum(len(p.stack) for p in t.pockets.values() if p.role in ("storage", "scratch")),
                "dead": None if self.error is None else f"{type(self.error).__name__}: {self.error}"}


def _session(cards: Path) -> None:
    """A look without a browser: calibrate the camera, file eight cards, bring two back and take them."""
    doc = json.loads((cards / "cards.json").read_text())
    ids = [c["id"] for c in doc["cards"][:8]]
    names = {c["id"]: c["name"] for c in doc["cards"]}
    vm = VM(tempfile.mkdtemp(prefix="card-catalog-play-"), cards)
    vm.boot()

    def ask(method, path, body=None):
        status, _, answer = asyncio.run(vm.http(method, "/api/v1" + path, json.dumps(body).encode() if body is not None else b"",
                                                "application/json" if body is not None else None))
        return status, json.loads(answer) if answer else None

    def run():
        while vm.turn() or ask("GET", "/status")[1]["state"] == "running":
            pass

    def hands(tray, *acts):
        for act, how in acts:
            vm.person(act, tray=tray, **how)
            vm.turn()                                            # hands are slower than the service's watch

    def rest():
        for _ in range(8):
            run()

    hands("feed", ("pull", {}), ("put", {"cards": ids}), ("push", {}))
    print("calibrate the camera", ask("POST", "/jobs", {"kind": "calibrate", "what": "camera"})); run()
    hands("retrieved", ("pull", {}), ("take", {}), ("push", {})); rest()
    back, vm.table = list(vm.table), []
    print("  the five it looked at came back:", [names[i] for i in back])
    hands("feed", ("pull", {}), ("put", {"cards": back}), ("push", {}))
    print("add cards", ask("POST", "/jobs", {"kind": "intake"})); run()
    print("  stored:", ask("GET", "/status")[1]["counts"]["stored"], f"· machine time {vm.twin.clock_s / 60:.1f} min")
    wanted = [{"scryfall_id": i, "count": 1} for i in ids[2:4]]
    print("retrieve", [names[i] for i in ids[2:4]], ask("POST", "/jobs", {"kind": "retrieve", "wanted": wanted})); run()
    print("  on the retrieved tray:", [names[i] for i in vm.bench()["trays"]["retrieved"]["cards"]], f"· machine time {vm.twin.clock_s / 60:.1f} min")
    hands("retrieved", ("pull", {}), ("take", {}), ("push", {})); rest()
    print("  taken; the catalog says:", ask("GET", "/status")[1]["counts"])


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING)
    _session(Path(sys.argv[1]))
