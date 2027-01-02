"""The end-to-end harness (T-0045): the real service (`software/service/pickplace.py`) driving the machine twin
(`simulation/twin`), with the synthetic station camera (`simulation/camera`) and the recognition prototype
(`software/recognition`) where a scenario asks for them, and a simulated person answering the service's prompts.

ADR-0008's ports exist only on paper (finding T-0043): `pickplace.Machine` takes a twin and reads the photo through
`twin.visible_printing()`. So the wiring is done here and nowhere else:

* `World.twin` is the twin; the service gets it through `motion.Link` as always, by way of `stream.Recorder`, which
  writes down every command as the G-code Moonraker would send (T-0175; `World.stream`, replayed through Klipper by
  `simulation/klipper/replay.py`).
* With `camera=True`, the twin's `visible_printing` is replaced by `CameraEye`: the station camera photographs the
  card the twin really holds, recognition reads the picture, and only a confident answer is passed on. The service
  sends anything else to the reject tray, as it does for an unidentified card.
* `World.bring` asks for a list of cards as `POST /jobs` does (T-0389): the request goes through `jobs.parse` and
  `jobs.resolve`, and the service's own job runner (`jobs.Jobs`) takes it step by step with its planner (`retrieval.py`),
  on the test's thread instead of the machine's, without HTTP. `World.retrieve` is the reference for one card.
* `Person` is what the app's prompts ask of a human: clear a jam, look for a loose card, say a fault is fixed, load
  the feed tray. A person may look at the machine (twin ground truth); the service never does.

What the suite judges, after each scenario (`World.verdict`):

* `wrong`: pockets where the catalog and the twin disagree (`catalog.diff`), and whether the cards dropped away from
  any pocket agree with ICD-05's `missing` view (`catalog.lost_diff`);
* `undetected`: the wrong pockets the service did not mark suspect and that are not explained by cards it filed
  without an identity and listed in ICD-05's `review_queue` (`unidentified`). **A scenario passes when nothing is undetected**:
  the catalog equals the twin, or the mismatch is detected and reported (the acceptance criterion).

Every number this file computes is computed from `[assumed]` twin, camera and fault parameters, never measured.
"""
from __future__ import annotations

import json
import random
import sqlite3
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for sub in ("simulation/twin", "software/service", "software/planner_sim"):
    p = str(ROOT / sub)
    if p not in sys.path:
        sys.path.insert(0, p)

import attention  # noqa: E402
import catalog  # noqa: E402
import jobs  # noqa: E402
import params as P  # noqa: E402
import pickplace  # noqa: E402
import retrieval  # noqa: E402
from pickplace import Machine, Stop  # noqa: E402
from stream import Recorder  # noqa: E402
from twin import MotionError, Twin  # noqa: E402

# Fault rates at the qa thresholds (lanes/qa/thresholds.md), not the twin's invented ASSUMED_RATES (amendment of
# R-20261204-1903-synth). Each is the most the bench may show and still pass; none is a measured rate.
THRESHOLD_RATES = P.FaultRates(
    missed=0.05,      # [assumed: lanes/qa/thresholds.md TH-P3, first-try misses ≤ 25 in 500]
    double=0.02,      # [assumed: lanes/qa/thresholds.md TH-P2, doubles ≤ 10 in 500]
    jam=0.0005,       # [assumed: lanes/qa/thresholds.md section 1, the stop target 1 in 2,000 (0.05 %)]
)
TOUCH_NOISE_MM = 0.03  # [assumed: lanes/qa/thresholds.md TH-H2 plain pass, 0.030 mm one sigma]; params' 0.05 is the old guess
FEED_BATCH = 50        # [assumed] cards a person sets on the feed tray at a time (as simulation/twin/soak.py)
STREAMS: list[Recorder] = []   # the command streams of the Worlds built since conftest last emptied it (T-0175)
COLUMNS_TODAY = P.BLOCKS_WIDE   # the MVP's width, a `World`'s default; every scenario also runs at the others (T-0177)


def supported_columns() -> tuple[int, ...]:
    """Wall widths every scenario runs at: ADR-0027's 2 (the starter), 3 (the MVP) and 4 (the widest)."""
    return tuple(range(P.COLUMNS_MIN, P.COLUMNS_MAX + 1))


# ---- the camera, through recognition ----------------------------------------------------------------------------

class StandIns:
    """Stand-in printings (software/recognition/synth.py), their images and the recognition index over them. The
    twin's printing names are these ids, so the camera photographs the right card image."""

    def __init__(self, n: int, seed: int = 1):
        sys.path.insert(0, str(ROOT / "software" / "recognition"))
        sys.path.insert(0, str(ROOT / "simulation" / "camera"))
        import recog  # noqa: PLC0415
        import synth  # noqa: PLC0415
        self.recs, specs = synth.make_collection(n, seed=seed)
        self.images = {r["id"]: synth.render(**specs[r["id"]]) for r in self.recs}
        hashes = [recog.hash_card(synth.reference_image(self.images[r["id"]])) for r in self.recs]
        self.index = recog.Index([recog.record_from_scryfall(r) for r in self.recs], hashes)
        self.ids = [r["id"] for r in self.recs]


class CameraEye:
    """Stands where `Twin.visible_printing` stands (ICD-06's answer): photographs the station with `TwinCamera`,
    identifies the picture, and returns the printing only when recognition is confident (ICD-06 "exact"). Keeps a
    log of (truth, answer, confident) for the report; the service never reads it."""

    def __init__(self, twin: Twin, stand_ins: StandIns, level: str = "expected", seed: int = 0, scale: float = 0.5):
        import camera as C  # noqa: PLC0415
        self.truth = twin.visible_printing                 # the twin's own oracle: what the camera can see

        class Scene:                                       # what TwinCamera looks at: the twin's own answer, before
            visible_printing = staticmethod(self.truth)    # this eye replaces it on the twin (else it would see itself)
            lit = property(lambda _: twin.lit)

        self.cam = C.TwinCamera(Scene(), lambda printing: stand_ins.images[printing], level, seed=seed, scale=scale)
        self.index = stand_ins.index
        self.log: list[tuple[str | None, str | None, bool]] = []

    def __call__(self) -> str | None:
        truth = self.truth()
        res = self.index.identify(self.cam.capture().image)
        answer = res.card_id if res.confident else None
        self.log.append((truth, res.card_id, bool(res.confident)))
        return answer

    @property
    def confident_wrong(self) -> int:
        return sum(1 for truth, got, sure in self.log if sure and got != truth)


def lens_station(twin: Twin, stand_ins: StandIns, folder: Path, level: str = "expected", seed: int = 0):
    """(camera, station): the service's own photo station (`station.Station`) over the twin's camera with a lens that can be set
    (`camera.LensCamera`, whose optics are `[assumed]`), held cards within ICD-06's placement tolerance. No OCR, as in `hardware.py`'s twin."""
    import camera as C  # noqa: PLC0415
    import station  # noqa: PLC0415
    held = C.LEVELS[level].replace(shift_mm=1.45, tilt_deg=0.3)
    cam = C.LensCamera(twin, stand_ins.images.get, held, seed=seed)
    return cam, station.Station(cam, stand_ins.index, cam.settings, folder, use_ocr=False)


# ---- the world --------------------------------------------------------------------------------------------------

@dataclass
class Verdict:
    wrong: dict                       # pocket -> (catalog, truth)
    lost: tuple | None                # (catalog missing, twin lost) when they differ
    suspect: set
    queued: set = field(default_factory=set)       # pockets of cards in ICD-05's review_queue (no identity, or on the reject tray)

    @property
    def unidentified(self) -> set:
        """Wrong pockets whose only differences are cards the catalog holds with no identity, each of which is in the
        review queue: the catalog says "a card I could not read is here", which is the truth, reported to the person."""
        return {pid for pid, (b, t) in self.wrong.items()
                if pid in self.queued and len(b) == len(t) and all(x is None or x == y for x, y in zip(b, t))}

    @property
    def undetected(self) -> set:
        return set(self.wrong) - self.suspect - self.unidentified

    @property
    def ok(self) -> bool:
        """The acceptance criterion: equal to the twin, or every difference sits in a pocket the service marked."""
        return not self.undetected and self.lost is None


class Person:
    """Answers the service's prompts as the app would ask a person to. Counts what was asked of them."""

    def __init__(self, world: "World"):
        self.w = world
        self.asked: dict[str, int] = {}
        self.takes_s = P.IDLE_TIMEOUT_S + 1.0                     # how long a tray under a held card stays out: past the firmware's idle timeout (T-0397)
        self.lids: str | None = None                              # how a jammed card is reached (T-0420): "cover": a cover comes off, which makes the service
                                                                  # `HOME`; "tray": the same, but at a front tray the tray comes out instead; None: neither
        self.in_hand: list[str] = []                              # taken off a wrong retrieved tray, to be fed in again (T-0421)

    def _count(self, what: str) -> None:
        self.asked[what] = self.asked.get(what, 0) + 1

    def attend(self) -> None:
        """Bring the service back to IDLE from whatever prompt it is waiting on."""
        m, twin = self.w.m, self.w.twin
        for _ in range(10):
            if m.state == "JAMMED":
                pocket = m._inflight()["at_pocket"]               # the app shows which pocket; the person looks there
                tray = self.lids == "tray" and pocket in m.trays
                if tray:
                    twin.pull_tray(pocket)
                    m.tray_opened(pocket)
                elif self.lids:
                    twin.open_cover()
                    m.cover_opened()
                if twin.pockets[pocket].lodged:
                    twin.clear_jam(pocket, "top")
                while tray and not twin.push_tray(pocket):
                    pass
                if self.lids and not tray:
                    twin.close_cover()
                    m.cover_closed()
                self._count("jam")
                m.jam_cleared("top")
            elif m.state == "LOOSE":
                self._count("loose")
                j = m._inflight()
                m.loose_resolved()
                if j and j["kind"] == "intake" and j["card_id"] is None and twin.lost:
                    self.fill_feed([twin.lost.pop().printing])    # never catalogued: found and put back on the feed pile
                # otherwise the card is set aside, and the catalog lists it in ICD-05's `missing` view
            elif m.state == "FAULT":
                self._count("fault")
                m.fault_cleared()
            elif m.state == "TRAY_OPEN":
                for t in sorted(m.trays_open):
                    twin.push_tray(t)
                    m.tray_closed(t)
                self._count("tray")
            elif m.state == "TRAY_HELD":                          # a tray is out under the card on the cup (T-0377): pushed in, late
                self._count("held tray")
                twin.wait(self.takes_s)
                m.watch_held_tray()                               # still out: the service goes on waiting
                while not twin.push_tray(m.over_tray["dst"]):
                    pass
                try:
                    m.watch_held_tray()                           # as `serve.py` does between two calls: the switch is the answer
                except Stop as stop:                              # a jam or a loose card as it was set down: the next prompt
                    self.w.stops[stop.kind] = self.w.stops.get(stop.kind, 0) + 1
            elif m.tray_item is not None and m.output in self.w.verdict().wrong:     # "what did you take?": the pile is not the list's
                self._count("wrong pile")                         # (T-0404): it comes off, and the service looks for itself
                self.in_hand += self.empty_tray(m.output)
            elif m.tray_item is not None:                         # nobody took anything
                self._count("tray question")
                m.tray_answered("put_back")
            else:
                return
        raise RuntimeError(f"service still in {m.state} after ten prompts")

    def look_at_the_retrieved_tray(self) -> None:
        """Answers the `suspect_pocket` item of a doubted retrieved tray, whose only choice is "it is right" (ICD-04 2b): the
        person compares the pile with the list on the screen, and says so only if it is. If it is not, everything comes off the
        tray first, which makes it right, and is fed in again once no pocket is in doubt (`World.repair`; T-0421)."""
        m = self.w.m
        item = next((i for i in attention.items(m, m.db) if i["kind"] == "suspect_pocket" and i["where"]["pocket_id"] == m.output), None)
        if item is None:
            return
        if m.output in self.w.verdict().wrong:
            self._count("wrong pile")
            self.in_hand += self.empty_tray(m.output)
            self.attend()
            if m.output in self.w.verdict().wrong:
                raise RuntimeError("the retrieved tray was emptied, and the catalog still has cards on it")
        self._count("doubted tray")
        with m.db:
            attention.pocket_is_right(m.db, item)

    def fill_feed(self, printings: list[str]) -> None:
        """Pull the feed tray, set the cards on it (last one on top), push it shut, as the app guides."""
        m, twin = self.w.m, self.w.twin
        twin.pull_tray(m.input)
        m.tray_opened(m.input)
        twin.load(m.input, printings)
        while not twin.push_tray(m.input):
            pass
        m.tray_closed(m.input)
        self._count("feed")

    def empty_tray(self, tray: int, take: int | None = None) -> list[str]:
        """Take the cards off a tray (retrieved or reject), or only the `take` top ones. Returns their printings, bottom first. The
        service looks when the tray is back and takes them off the catalog (`Machine.look_at_tray`, T-0342, T-0382), or asks."""
        m, twin = self.w.m, self.w.twin
        twin.pull_tray(tray)
        m.tray_opened(tray)
        stack = twin.pockets[tray].stack
        keep = 0 if take is None else len(stack) - take
        taken = [c.printing for c in stack[keep:]]
        del stack[keep:]
        while not twin.push_tray(tray):
            pass
        m.tray_closed(tray)
        return taken


class World:
    """One machine, one service, one person. `faults` and `seed` set the twin; `camera` puts recognition in the loop;
    `end_cap=False` starts the service with the wall's end cap off, so its first wall count is refused. `build` (an
    `as_built.BuildErrors`) builds the wall off its drawing, seeded by `build_seed`; such a wall needs calibrating
    (`calibrate`) before the service files into it (T-0216). `station_folder` (with `camera`) gives the service its own photo station, as on the
    Pi: it has to calibrate the camera (`calibrate_camera`) before it reads a card, and keeps its files there (T-0608)."""

    def __init__(self, faults: P.FaultRates = THRESHOLD_RATES, seed: int = 1, noise: float = TOUCH_NOISE_MM,
                 columns: int = COLUMNS_TODAY, camera: StandIns | None = None, camera_level: str = "expected",
                 end_cap: bool = True, build=None, build_seed: int = 0, station_folder: Path | None = None):
        self.columns = columns
        self.wall = P.Wall(columns)                         # ValueError outside 2 to 4 columns (ADR-0027)
        self.twin = Twin(params=P.Params(faults=faults, seed=seed, touch_noise_mm=noise), layout=P.ENCLOSED_LAYOUT, wall=self.wall,
                         build=build, build_seed=build_seed)
        self.twin.wall_closed = end_cap                     # False: a person has the end cap off as the service starts (T-0195)
        if build is None:                                   # built as drawn: the saved file of a machine calibrated at set-up, every
            self.twin.offsets.update(dict.fromkeys([*self.twin.pockets, self.twin.layout.station[0]], (0.0, 0.0)))     # offset 0. The
        self.eye = None                                     # service moves no card for a list before that (T-0426); Klipper has 0 for none
        self.lens = None                                    # the camera under the service's own `station.Station` (T-0608), instead of the eye
        if station_folder is not None:
            self.lens, photo_station = lens_station(self.twin, camera, station_folder, camera_level, seed)
        elif camera is not None:
            self.eye = CameraEye(self.twin, camera, camera_level, seed=seed)
            self.twin.visible_printing = self.eye
        self.stream = Recorder(self.twin)                   # every command the service sends, as G-code (T-0175), headed by the width
        STREAMS.append(self.stream)
        self.m = Machine(self.stream) if self.lens is None else Machine(self.stream, station=photo_station)
        self.jobs: jobs.Jobs | None = None                  # the service's job runner, from the first `ask` on (T-0389)
        self.person = Person(self)
        self.rng = random.Random(seed)
        self.storage = sorted(p.pocket_id for p in self.twin.pockets.values() if p.role == "storage")
        self.stops: dict[str, int] = {}
        self.repairs: list[int] = []

    # ---- jobs, as the planner would order them ---------------------------------------------------------

    def _stopped(self, stop: Stop) -> None:
        self.stops[stop.kind] = self.stops.get(stop.kind, 0) + 1
        self.person.attend()

    def filing_pockets(self) -> tuple[int, int | None]:
        """Where the next card goes: the trusted storage pocket with fewest cards (balanced, T-0019), and the next one
        as the planner's spare for sorting out a double on the spot."""
        m = self.m
        ok = sorted((p for p in self.storage if p not in m.suspect and p not in m.unusable and m._count(p) < P.POCKET_CAPACITY),
                    key=lambda p: (m._count(p), p))
        if not ok:
            raise RuntimeError("no trusted storage pocket with room")
        return ok[0], (ok[1] if len(ok) > 1 else None)

    def file(self, printings: list[str], batch: int = FEED_BATCH) -> int:
        """Intake `printings` through the feed tray, `batch` at a time. Returns the cycles that filed a card."""
        filed = 0
        for start in range(0, len(printings), batch):
            self.person.fill_feed(printings[start:start + batch])
            for _ in range(10 * batch):
                dst, alt = self.filing_pockets()
                try:
                    self.m.intake(dst, alt)
                    filed += 1
                except Stop as stop:
                    if stop.kind == "input_empty":
                        break
                    self._stopped(stop)
            else:
                raise RuntimeError("feed tray never ran empty")
        return filed

    def repair(self) -> None:
        """The planner's repair job: re-verify every suspect pocket through the station (pickplace.reverify).
        A doubted retrieved tray is the person's to look at (`Person.look_at_the_retrieved_tray`). Cards the person took off it are
        fed in last: until the pocket they came from was checked, the catalog still has them there and would take them for new."""
        self.person.look_at_the_retrieved_tray()
        for _ in range(3 * len(self.storage)):
            todo = sorted(self.m.suspect - set(self.m.scratch) - self.m.trays)
            scratch_bad = sorted(set(self.m.scratch) & self.m.suspect)
            if not todo and not scratch_bad:
                if not self.person.in_hand:
                    return
                back, self.person.in_hand = self.person.in_hand, []
                self.file(back)
                continue
            pocket = (todo or scratch_bad)[0]
            hold, spare = self._spares(pocket)
            try:
                self.m.reverify(pocket, hold=hold, spare=spare, restore=True)
                self.repairs.append(pocket)
            except Stop as stop:
                self._stopped(stop)
        tray_bad = sorted(self.m.suspect & self.m.trays)
        if tray_bad:
            raise RuntimeError(f"trays still suspect: {tray_bad}")

    def _spares(self, pocket: int) -> tuple[int, int]:
        """Two empty trusted pockets to dig into: the scratch pockets, or the emptiest storage pockets if a scratch
        pocket is the one being re-verified."""
        m = self.m
        free = [p for p in m.scratch + self.storage
                if p != pocket and p not in m.suspect and m._count(p) == 0]
        if len(free) < 2:
            raise RuntimeError("no two empty pockets to re-verify into")
        return free[0], free[1]

    def card_of(self, printing: str) -> int | None:
        """The catalog's first copy of a printing in a storage pocket: how the app resolves a decklist line."""
        rows = self.m.db.execute(
            "SELECT p.card_id FROM placement p JOIN card_identity i ON i.card_id = p.card_id "
            "JOIN pocket k ON k.pocket_id = p.pocket_id WHERE i.scryfall_id = ? AND k.role = 'storage' "
            "ORDER BY p.pocket_id, p.position DESC", (printing,)).fetchall()
        return rows[0][0] if rows else None

    def retrieve(self, card_id: int) -> int | None:
        """Deliver one card to the retrieved tray, repairing first if the service stops on a suspect pocket.
        Returns the card moves the service reported for the attempt that finished, or None when the card is no
        longer in any pocket (it fell during the job: the catalog lists it in `missing`, and the app says so)."""
        for _ in range(5):
            try:
                return self.m.retrieve(card_id)
            except Stop as stop:
                self._stopped(stop)
                if stop.kind == "empty":
                    return None
                if stop.kind == "suspect":
                    self.repair()
        raise RuntimeError(f"card {card_id} not retrieved")

    # ---- a list of cards, as the app asks for it (T-0389) --------------------------------------------------------

    def estimate(self, deck) -> dict:
        """What `POST /jobs/estimate` answers for `deck` ({name: count}); moves nothing."""
        return retrieval.estimate(self.m.db, self._request(deck)["wanted"], check_s_per_card=0.0)

    def _request(self, deck) -> dict:
        body = json.dumps({"kind": "retrieve", "wanted": [{"name": n, "count": c} for n, c in sorted(deck.items())]})
        return jobs.resolve(jobs.parse(body.encode()), self.m.db, self.m.station)

    def ask(self, deck) -> dict:
        """One `retrieve` job from start to end, the person answering what it stops for. Returns the job as `GET /jobs/{id}`
        gives it. What `serve.MachineThread` does between two steps and matters here is done here: the look a retrieved tray
        is owed. `PowerCut` goes through to the test."""
        return self.ask_for(lambda: self._request(deck))

    def ask_for(self, request) -> dict:
        """`ask`, for any job: `request` as `jobs.parse` takes it, or what makes one once the trays were looked at."""
        if self.jobs is None:
            self.jobs = jobs.Jobs()
            self.jobs.attach(self.m)
        self.m.look_at_tray()
        self.person.attend()
        body = request() if callable(request) else jobs.resolve(jobs.parse(json.dumps(request).encode()), self.m.db, self.m.station)
        return self._to_its_end(self.jobs.start(body, True))

    def _to_its_end(self, job_id: str) -> dict:
        for _ in range(10_000):
            if self.jobs.job_id is None:
                return jobs.get(self.m.db, self.m, job_id)
            if not self.jobs._asked_to_end() and (self.m.state != "IDLE" or self.m.tray_item is not None):    # cancelled, it waits for nobody
                kind = self.m.state.lower() if self.m.state != "IDLE" else "tray_unsettled"
                self.stops[kind] = self.stops.get(kind, 0) + 1
                self.person.attend()
            self.jobs.step()
        raise RuntimeError(f"{job_id} never ended")

    def left_alone(self) -> dict | None:
        """Nobody comes near the machine for as long as the service wants it quiet (`jobs.QUIET_S`), and it does what it owes by itself:
        the tidy-up of a scratch pocket (T-0384). Returns that job as `GET /jobs/{id}` gives it, or None when it owes nothing.
        The minute is the service's own clock, not the twin's, so it is skipped and not in the stream."""
        minute, jobs.QUIET_S = jobs.QUIET_S, 0.0
        try:
            self.jobs.start_own()
        finally:
            jobs.QUIET_S = minute
        return None if self.jobs.job_id is None else self._to_its_end(self.jobs.job_id)

    def moves_of(self, job_id: str) -> list[tuple[int, int]]:
        """The card moves a job has made, as (from, to), in order."""
        return self.m.db.execute("SELECT from_pocket, to_pocket FROM move_log WHERE job_id = ? AND kind = 'transfer' ORDER BY seq", (job_id,)).fetchall()

    def bring(self, deck) -> list[dict]:
        """`deck` brought out as a person would have it: ask; if some cards could not come and pockets are in doubt, have those
        checked and ask for the same list again. Returns every job's answer; the last is `delivered`, or nothing is left to
        check."""
        answers = []
        for _ in range(5):
            answers.append(self.ask(deck))
            if answers[-1]["stopped_because"] == "delivered" or not self.m.suspect:
                return answers
            self.repair()
        raise RuntimeError(f"asked five times: {answers[-1]}")

    def power_returns(self, db) -> None:
        """The Pi starts again on the disk as `PowerCut` found it: a new service, whose runner closes the open job first."""
        self.jobs = jobs.Jobs()
        self.m = Machine(self.stream, db, announce=self.jobs.attach)

    # ---- the wall grows or shrinks while the collection is in it (ADR-0027 section 3; T-0229) ----------------

    def change_wall(self, act):
        """A person adds or takes off a column as the app guides (ADR-0027 section 3): "Add a column" parks the retriever
        and holds; the person takes the end cap off (the cover loop opens: `cover_opened`), does `act` on the twin
        (`add_column`, `remove_column`), puts the cap back (the loop closes), and the service homes, counts, and checks
        any column added or put back (`cover_closed`). Returns what `act` returned and the count's notice. The cover
        loop's edges are in the stream as `_SIM_BUTTON` lines, so Klipper's own press_gcode runs in the replay."""
        assert self.jobs is None, "under a job runner the column check is a job of its own (`Jobs.start_own`), which this does not run"
        self.m.add_column()
        self.m.cover_opened()
        out = act()
        notice = self.m.cover_closed()
        self.person.attend()
        self.storage = sorted(p.pocket_id for p in self.twin.pockets.values() if p.role == "storage")
        return out, notice

    # ---- what a park job and a calibration job would send (lane app has neither yet; T-0176) ----------------

    def park(self) -> None:
        """`PARK` through the service's own link, as a job ending would: the head to the well, top level."""
        self.m.twin.park()

    def set_pocket_offset(self, pocket: int, dx: float, dy: float) -> None:
        """`SET_POCKET_OFFSET` through the service's own link, as the calibration job would once it has measured a
        pocket's real centre (ICD-03 section 6). The firmware keeps it across restarts."""
        self.m.twin.set_pocket_offset(pocket, dx, dy)

    def calibrate(self):
        """ICD-03 section 6's calibration through the service's own link, as its calibration job would send it (T-0216;
        the service's own job is T-0226): `simulation/twin/calibrate.Job`, which reads the wall only through `HOME`,
        `MEASURE_WALL`, `CAL_TOUCH`, `PARK`, `SET_LEVEL_OFFSET` and `SET_POCKET_OFFSET`. Returns its `Record`; raises
        `CalibrationStopped` as step 5 says. Every command goes into the scenario's stream and through Klipper.

        The floors go into the service's floor table (ICD-03 section 2; section 6 a, row e) by the service's own rule
        (`Machine.floor_from`, ICD-05 3.11): without them the service reads a bin built 0.8 mm high as a card on its floor.
        A floor past CAL_TOUCH's bound (None) is the land less the drawn depth. Until T-0196 this kept the drawing's floor
        for it, 1.7 mm off, unseen while the only such bin held nothing but scratch pockets."""
        import calibrate  # noqa: PLC0415  (simulation/twin is on the path)
        rec = calibrate.Job(self.m.twin).run()
        for pocket, touched in rec.floors.items():
            floor, _ = self.m.floor_from(pocket, rec.tops.get(pocket), touched)
            if floor is not None:
                self.m.floors.set(pocket, floor)
        return rec

    def calibrate_camera(self) -> dict:
        """"Calibrate the camera" as the app asks for it (`POST /jobs` `calibrate`, `camera`), on cards already on the feed tray.
        Returns the job as `GET /jobs/{id}` gives it. The sweep's commands are the service's own, so they are in the stream."""
        return self.ask_for({"kind": "calibrate", "what": "camera"})

    def attention(self) -> list[dict]:
        """The open items of `GET /attention` (ICD-04 2b)."""
        return attention.items(self.m, self.m.db)

    # ---- judging ---------------------------------------------------------------------------------------

    def verdict(self) -> Verdict:
        db = self.m.db
        queued = {pid for (pid,) in db.execute("SELECT DISTINCT pocket_id FROM review_queue")}
        return Verdict(catalog.diff(self.twin, db), catalog.lost_diff(self.twin, db), set(self.m.suspect), queued)

    def events(self, kind: str) -> int:
        return sum(1 for e in self.twin.events if e[0] == kind)


def printings_for(n: int, seed: int = 0, names: list[str] | None = None) -> list[str]:
    """`n` cards to file: stand-in printing ids with repeats, as a collection has copies."""
    rng = random.Random(seed)
    pool = names or [f"printing-{i:03d}" for i in range(max(1, n * 3 // 4))]
    return [rng.choice(pool) for _ in range(n)]


def shutdown_in_transit(world: World, after_moves: int = 0, command: str = "goto_pocket", to: int | None = None) -> dict:
    """Arrange a firmware shutdown in the middle of a carried move (ICD-03 section 3 c): the next `command`
    (`goto_pocket` or `goto_station`) with a card on the cup, after `after_moves` such moves, loses power in the
    corridor (the held card falls away from any pocket) and answers with Klipper's shutdown text. With `to`, only
    carried moves to that pocket count: the scenario names the leg of the job (to the retrieved tray, back to the
    source) instead of counting moves, which a missed or double pick on the way would shift (T-0177: the count held at
    three columns by the seed's luck and not at two). Returns a dict that says whether it fired, and the `held` cards."""
    twin, real = world.twin, getattr(world.twin, command)
    state = {"fired": False, "seen": 0}

    def move(*args):
        if twin.held and not state["fired"] and (to is None or args[:1] == (to,)):
            if state["seen"] >= after_moves:
                state["fired"], state["held"] = True, list(twin.held)     # two after a double pick
                twin.at = None                                  # travelling: no pocket under the head
                twin.power_loss()
                raise MotionError(None, "Shutdown: Lost communication with MCU 'mcu'")
            state["seen"] += 1
        return real(*args)

    setattr(twin, command, move)
    return state


class PowerCut(BaseException):
    """Mains went. `db`: the catalog as the disk had it at that moment. Not an `Exception`, so that no handler of the service
    runs on after it."""

    def __init__(self, db):
        super().__init__("power cut")
        self.db = db


def cut_power_at(world: World, point: str, leg, fell: bool = False) -> None:
    """Mains goes the first time the machine is at `point` (a `Machine.hook` name) of a move for which `leg(src, dst)` holds.
    The held card falls where the head is, or with `fell` in the corridor, in no pocket (the head was travelling). What the old
    service still writes while it unwinds goes to its own database, not to the copy."""
    m, twin = world.m, world.twin

    def hook(name):
        if name != point or not leg(*(m._inflight()[k] for k in ("src", "dst"))):
            return
        m.hook = lambda _: None
        assert not m.db.in_transaction
        disk = sqlite3.connect(":memory:")
        m.db.backup(disk)
        disk.execute("PRAGMA foreign_keys = ON")
        if fell:
            twin.at = None
        twin.power_loss()
        raise PowerCut(disk)
    m.hook = hook


def cancel_at(world: World, point: str, leg) -> dict:
    """A person presses "Stop after this card" (`POST /jobs/{id}/cancel`) the first time the machine is at `point` (a `Machine.hook`
    name) of a move for which `leg(src, dst)` holds: with the card in the air, as another thread would (T-0404). Returns a dict
    that says, once it happened, the `move` and how many the job had made `before` it."""
    m, done = world.m, {}

    def hook(name):
        if name != point or done or not leg(*(m._inflight()[k] for k in ("src", "dst"))):
            return
        done["move"] = tuple(m._inflight()[k] for k in ("src", "dst"))
        done["before"] = len(world.moves_of(world.jobs.job_id))
        if not world.jobs.cancel(world.jobs.job_id):
            raise RuntimeError("no job to cancel")
    m.hook = hook
    return done


def track_moves(world: World, at: int | None = None, pole_pairs: int = 1, turn_mm: float = P.BRIDGE_TURN_MM,
                rightward: bool = False, carrying: bool | None = None) -> dict:
    """Counts the track's moves from now on (`seen`) and stalls the motor in number `at`, counted from 0 (`Twin.stall_track`; T-0420),
    or with `rightward` in the first one to the right from there, and with `carrying` True or False in the first one with a card on the cup
    or with none (T-0493: only a card in the air then lands off its place). No command fails. Once it happened the dict has the `held` cards (a list, maybe empty)."""
    twin, real, state = world.twin, world.twin._jams, {"seen": 0}

    def jams(direction):
        if at is not None and state["seen"] >= at and "held" not in state and (direction > 0 or not rightward) \
                and carrying in (None, bool(twin.held)):
            twin.stall_track(pole_pairs, turn_mm)
            state["held"] = list(twin.held)
        state["seen"] += 1
        real(direction)
    twin._jams = jams
    return state


def pick_two_on(world: World, leg) -> list[tuple[int, int]]:
    """The first of a job's moves for which `leg(src, dst)` holds, out of a pocket with two cards or more, picks two (T-0421). Returns
    a list that names the move once it was made."""
    m, real, made = world.m, world.m.transfer, []

    def transfer(src, dst, *args, **kwargs):
        if not made and len(world.twin.pockets[src].stack) > 1 and leg(src, dst):
            made.append((src, dst))
            world.twin.force_next("double")
        return real(src, dst, *args, **kwargs)
    m.transfer = transfer
    return made


def pull_tray_at(world: World, tray: int, point: str) -> list[str]:
    """A person pulls `tray` out, telling no one, the first time a card for it is on the cup at `point` (a `Machine.hook` name:
    `carrying`, just picked, or `over_dst`, above the tray). At intake no one knows where a card goes before it is read, so
    `carrying` is then the next card's, whichever that is. Returns a list that names the point once it happened."""
    m, done = world.m, []

    def hook(name):
        if name != point or done or not world.twin.held:
            return
        j = m._inflight()
        if j["dst"] == tray or (point == "carrying" and j["kind"] == "intake"):
            done.append(name)
            world.twin.pull_tray(tray)
    m.hook = hook
    return done


def shut_down_on_the_way(world: World, leg) -> dict:
    """The firmware shuts down for real (`Twin.shutdown`, ICD-03 section 3 c) in the first carried move for which `leg(src, dst)`
    holds: the card falls in the corridor, and every command is refused until a person clears the fault and the service
    restarts the firmware. Returns a dict with the `held` cards once it fired."""
    twin, real, shot = world.twin, world.twin.goto_pocket, {}

    def goto_pocket(pocket, *args):
        j = world.m._inflight()
        if twin.held and not shot and pocket == j["dst"] and leg(j["src"], j["dst"]):
            shot["held"] = list(twin.held)
            twin.shutdown(mid_travel=True)
        return real(pocket, *args)

    twin.goto_pocket = goto_pocket
    return shot


__all__ = ["World", "PowerCut", "cancel_at", "cut_power_at", "pick_two_on", "pull_tray_at", "shut_down_on_the_way", "track_moves", "Person", "Verdict", "StandIns", "CameraEye", "lens_station", "THRESHOLD_RATES", "TOUCH_NOISE_MM",
           "printings_for", "shutdown_in_transit", "supported_columns", "pickplace", "STREAMS"]
