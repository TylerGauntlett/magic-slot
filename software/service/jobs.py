"""The jobs a person starts (ICD-04 sections 1, 2.1 and 2d; ICD-05 3.13; T-0352): `intake`, `calibrate`, `add_column`,
`check_columns` and `empty_column`; and `reverify`, started by the answer to a suspect pocket (`attention.py`, T-0366), never
by `POST /jobs`. `retrieve` is refused: it comes with its estimate.

**A job is a generator** that runs on the machine's thread (`serve.MachineThread`): it does one card, or one of the machine's
own jobs that cannot be cut, and yields. Between two steps the thread takes what requests gave it and reads the switches, so
a person's answer to a prompt (`attention.py`) is taken while the job waits. The whole generator runs inside `Machine.job()`, so the cover loop
opening between two cards is *unasked* too (STATE_MACHINE.md section 12).

**A job waits, it does not end,** when the machine needs a person: a tray out, a jam, a loose card, a cover, a fault, the
column that "Add a column" is waiting for. It goes on when the machine is back in `IDLE`. It ends early by Stop now, by a
cancel (after the present card or pocket, at once if it waits), or with the service (`close_left_open`).

**The service starts one kind by itself**: `check_columns`, after a count that found a column to check with no job running
(`_want_check`, T-0359). It is a job like any other: a row, an id, a cancel.

**What it did is read from the logs** (`results`), which hold the job's id in every row: a card that recovery finished after a
jam or a power cut is counted like any other. `service_job` keeps only what no log has.
"""
from __future__ import annotations

import asyncio
import contextlib
import json
import logging
import threading
from typing import NamedTuple

import motion  # noqa: F401  puts the twin's folder on the path, where `params` is
import params as P  # noqa: E402
import wall
from pickplace import FEED_EMPTY, Machine, Stop, now

log = logging.getLogger("card-catalog")

KINDS = ("intake", "calibrate", "add_column", "check_columns", "empty_column")          # what `POST /jobs` starts today
READS_CARDS = ("intake", "reverify")
AT_REST = ("IDLE", "TRAY_OPEN", "JAMMED", "LOOSE", "COVER", "FAULT")      # the states nothing moves in
STALLS = 3                 # [assumed] tries in a row that moved nothing and asked nobody, before a job gives up
CHECK_STARTS = 3           # [assumed] times a re-verify may begin its emptying: each stop may leave one more pocket in doubt
KEEP_FOR_RETURNS = 2       # pockets filled last (lanes/app/RECORD.md decision 3: two are kept for decks that come back)
TRAY_NAMES = ("feed", "retrieved", "reject")


class Refused(Exception):
    """An ICD-04 error answer: its code, the words for the person, and `detail`."""

    def __init__(self, code: str, message: str, **detail):
        super().__init__(message)
        self.code, self.message, self.detail = code, message, detail


class End(NamedTuple):
    state: str                                   # finished, cancelled, failed
    because: str | None = None                   # ICD-04 `stopped_because`
    message: str | None = None


# ---- the request (ICD-04 2.1) --------------------------------------------------------------------------------------------

def parse(body: bytes) -> dict:
    """A `JobRequest` with only the fields its kind reads. Raises `Refused("invalid")`."""
    try:
        asked = json.loads(body)
    except (ValueError, RecursionError):
        raise Refused("invalid", "The request is not JSON.") from None
    if not isinstance(asked, dict):
        raise Refused("invalid", "The request is not a JSON object.")
    kind = asked.get("kind")
    if kind == "retrieve":
        raise Refused("invalid", "This version of the machine's software cannot bring cards out yet.")
    if not isinstance(kind, str) or kind not in KINDS:
        raise Refused("invalid", f"There is no such kind of job. Known: {', '.join(KINDS)}.")
    out = {"kind": kind}

    def number(name, low, high):
        value = asked.get(name)
        if type(value) is not int or not low <= value <= high:         # a bool is an int to Python
            raise Refused("invalid", f"`{name}` must be a whole number from {low} to {high}.")
        out[name] = value

    if kind == "calibrate":
        if asked.get("what") not in ("full", "bin", "camera"):
            raise Refused("invalid", "`what` must be full, bin or camera.")
        out["what"] = asked["what"]
        if out["what"] == "bin":
            number("column", 0, P.COLUMNS_MAX - 1)
            number("level", 0, wall.LEVELS - 1)
    elif kind == "empty_column":
        number("column", wall.REMOVABLE_FROM, P.COLUMNS_MAX - 1)       # the starter does not come off
    return out


# ---- may it start? (ICD-04 section 1) --------------------------------------------------------------------------------------

def filing(db, but=()) -> tuple[int | None, int | None]:
    """The pocket the next card is filed into and a second one for sorting out a double (STATE_MACHINE.md section 8): the
    usable storage pocket with the fewest cards, nearest the tower among equals (RECORD.md decision 3, "spread new cards
    evenly"); the last `KEEP_FOR_RETURNS` pockets of the wall only when the others are full. Never one of `but`."""
    rows = db.execute("SELECT k.pocket_id, k.capacity, s.state, (SELECT COUNT(*) FROM placement p WHERE p.pocket_id = k.pocket_id) "
                      "FROM pocket k JOIN pocket_state s USING (pocket_id) WHERE k.role = 'storage' AND s.state != 'absent' "
                      "ORDER BY k.pocket_id").fetchall()
    kept = {r[0] for r in rows[-KEEP_FOR_RETURNS:]}
    free = sorted((p in kept, n, p) for p, capacity, state, n in rows if state == "ok" and n < capacity and p not in but)
    return (free[0][2] if free else None), (free[1][2] if len(free) > 1 else None)


def holds(db, pocket: int) -> tuple[int, int] | None:
    """Where a re-verify of `pocket` sets its cards down, and its spare: two empty pockets nobody doubts, the scratch pockets
    before storage, nearest the tower first (T-0366). None: there are no two."""
    free = [p for (p,) in db.execute(
        "SELECT k.pocket_id FROM pocket k JOIN pocket_state s USING (pocket_id) WHERE k.role IN ('scratch', 'storage') "
        "AND s.state = 'ok' AND k.pocket_id != ? AND NOT EXISTS (SELECT 1 FROM placement p WHERE p.pocket_id = k.pocket_id) "
        "ORDER BY k.role != 'scratch', k.pocket_id LIMIT 2", (pocket,))]
    return (free[0], free[1]) if len(free) == 2 else None


NO_HOLDS = "Checking a pocket needs two empty pockets that are not in doubt themselves, and there are not two."


def _in(db, pocket: int) -> int:
    return db.execute("SELECT COUNT(*) FROM placement WHERE pocket_id = ?", (pocket,)).fetchone()[0]


def _full(db, pocket: int) -> bool:
    return _in(db, pocket) >= db.execute("SELECT capacity FROM pocket WHERE pocket_id = ?", (pocket,)).fetchone()[0]


def refusal(m: Machine, db, request: dict, started_up: bool) -> Refused | None:
    """Why this job cannot start now, or None. Reads only: any thread, with `db` a connection of its own. The order is
    ICD-04 section 1's."""
    kind, state = request["kind"], m.state
    running = open_job(db, m)
    if running:
        return Refused("busy", "One job at a time.", job=running)
    if state == "FAULT" or m.stopping:
        return Refused("machine_fault", "The machine has stopped and needs a person first.", cause=m.fault or "stopped")
    if not started_up or state in ("BOOT", "RECOVER"):
        return Refused("busy", "The machine is starting up.", job=None)
    if state in ("JAMMED", "LOOSE", "COVER"):
        return Refused("needs_attention", "The machine is waiting for an answer.")
    if m.covers()["closed"] is False:
        return Refused("cover_open", "A cover, a column joint or the end cap is open.")
    for name, pocket in zip(TRAY_NAMES, (m.input, m.output, m.reject)):
        if pocket in m.trays_open or not _seated(m, pocket):
            return Refused("tray_open", f"Shut the {name} tray.", tray=name)
    if m.looking:                                                # T-0342: a few seconds after the retrieved tray is pushed in
        return Refused("busy", "The machine is looking at the retrieved tray.", job=None)
    if m.parked or state == "WALL":
        return Refused("wall_changing", "The wall is being counted or checked.")
    if state != "IDLE":                                          # a cycle with no job: finishing one after a prompt
        return Refused("busy", "The machine is finishing a card.", job=None)
    if kind in READS_CARDS:
        if kind == "intake" and filing(db)[0] is None:
            return Refused("wall_full", "No pocket can take a card.")
        if kind == "reverify" and holds(db, request["pocket"]) is None:
            return Refused("wall_full", NO_HOLDS)
        if _full(db, m.reject):
            return Refused("reject_tray_full", "Empty the reject tray.")
        if m.station is not None:
            if m.station.index is None:
                return Refused("no_card_data", "There is no card data on this machine.")
            if not m.station.status(db)["calibrated"]:
                return Refused("camera_uncalibrated", "Calibrate the camera first.")
    elif kind == "empty_column":
        if wall.states(db).get(request["column"]) != "ready":
            return Refused("invalid", "That column is not on the wall, or not checked yet.")
        _, cards, _, room = m.emptying(request["column"], db)
        if room < cards:
            return Refused("wall_full", "The column's cards do not fit in the other columns.")
    elif request.get("what") == "bin":
        if wall.states(db).get(request["column"]) not in ("ready", "uncalibrated"):
            return Refused("invalid", "That column is not on the wall.")
    elif request.get("what") == "camera" and _in(db, m.output):
        return Refused("retrieved_tray_full", "Empty the retrieved tray first.")
    return None


def _seated(m: Machine, pocket: int) -> bool:
    try:
        return bool(m.twin.tray_seated(pocket))
    except motion.LinkError:                                     # the job's first cycle meets it and says so (`sensor_failed`)
        return True


# ---- what each kind does ---------------------------------------------------------------------------------------------------
# Each is a generator: `yield` after every step; its return value is how the job ended. A step may leave the machine waiting
# for a person: the runner resumes the generator only in `IDLE`.

def _tries():
    """Counts steps that moved nothing while the machine was left in `IDLE`; true when it is time to give up."""
    n = 0
    while True:
        moved = yield n >= STALLS
        n = 0 if moved else n + 1


def _intake(m: Machine, job_id: str, request: dict):
    stalled = _tries()
    next(stalled)
    while True:
        dst, alt = filing(m.db)
        full = "wall_full" if dst is None else "reject_tray_full" if _full(m.db, m.reject) else None
        if full:
            left = m.expected(m.input)
            if left is not None and left < P.CARD_THICKNESS_MM / 2:    # it filled with the last card
                return End("finished", "input_empty", FEED_EMPTY)
            return End("failed", full)
        try:
            m.intake(dst, alt, job_id=job_id)
            stalled.send(True)
        except Stop as stop:
            if stop.kind == "input_empty":
                return End("finished", "input_empty", stop.message)        # a card may still lie there (T-0346)
            if stop.kind in ("no_card_data", "camera_uncalibrated"):
                return End("failed", stop.kind)
            if stop.kind == "column":
                return End("failed", "column", m.wall_error)
            if m.state == "IDLE" and stalled.send(False):        # the next pocket is chosen afresh; the feed tray is the same
                return End("failed", "unavailable", "The machine could not take the next card from the feed "
                                                    "tray. Look at the pile and start again.")
        yield


def _a_calibration(m: Machine, run):
    """`run()`, a machine job that measures. `End` if its calibration stopped, else what `run` returned."""
    before, m.calibration_error = m.calibration_error, None
    done = False
    try:
        out = run()
        done = m.state == "IDLE"
        if m.calibration_error:
            return End("failed", "calibration_stopped", m.calibration_error)
        return out
    finally:
        if not done and m.calibration_error is None:             # neither finished nor stopped: the last word on it stands
            m.calibration_error = before


def _calibrate(m: Machine, job_id: str, request: dict):
    what, stalled = request["what"], _tries()
    next(stalled)
    pockets = None
    if what == "bin":
        pockets = [p for p in wall.column_pockets(request["column"]) if wall.level_of(p) == request["level"]]
    while True:
        try:
            got = _a_calibration(m, (lambda: m.calibrate_camera(job_id)) if what == "camera" else
                                    (lambda: m.calibrate_wall(pockets, job_id)))
            if isinstance(got, End):
                return got
            if got is not None:
                return End("finished")
        except Stop as stop:
            if stop.kind == "cancelled":
                raise
            if stop.kind == "tray_not_empty":
                return End("failed", "retrieved_tray_full")
        if m.state == "IDLE" and stalled.send(False):            # a command was refused and recovery homed: from the start
            return End("failed", "calibration_stopped", "The machine could not finish the calibration: a move failed "
                                                        f"{STALLS} times.")
        yield


def _uncalibrated(m: Machine) -> list[int]:
    return [c for c, s in wall.states(m.db).items() if s == "uncalibrated"]


def _check_columns(m: Machine, job_id: str, request: dict):
    before, stalled = m.checks_ended, _tries()
    next(stalled)
    while True:
        try:
            got = _a_calibration(m, lambda: m.check_columns(job_id))
            if isinstance(got, End):
                return got
            if m.state == "IDLE" and m.checks_ended > before and not _uncalibrated(m):      # not one that a refusal cut short
                return End("finished")
        except Stop as stop:
            if stop.kind == "cancelled":
                raise
        if m.state == "IDLE" and stalled.send(False):
            return End("failed", "calibration_stopped", f"The machine could not check the column: a move failed {STALLS} times.")
        yield


def _on_the_wall(m: Machine) -> int:
    return len([s for s in wall.states(m.db).values() if s in ("ready", "uncalibrated")])


def _wall_changes(m: Machine, job_id: str, request: dict, park):
    """`park()`, wait while a person changes the wall, then the count and the check of what is new. `End` if that failed."""
    m.calibration_error = None                                   # the new column's check is the one to report
    parked, stalled = False, _tries()
    next(stalled)
    while not parked:
        with contextlib.suppress(Stop):                          # a cover opened just now: the next try is after it closed
            park()
        parked = m.parked
        if not parked and m.state == "IDLE" and stalled.send(False):
            return End("failed", "unavailable", "The machine could not move into its tower to make room.")
        yield
    # Here the cover loop has opened and closed: the thread's watch of it counted the wall, and the count checked the column.
    while not m.wall_known:                                      # or it could not, and a person cleared what stopped it
        m.count_wall(job_id)
        yield
    if m.calibration_error and _uncalibrated(m):                 # the check stopped, and is not tried a third time by itself
        return End("failed", "calibration_stopped", m.calibration_error)
    if _uncalibrated(m):                                         # cut short by a refusal or a cover
        end = yield from _check_columns(m, job_id, request)
        if end.state != "finished":
            return end
    return None


def _add_column(m: Machine, job_id: str, request: dict):
    before = _on_the_wall(m)
    failed = yield from _wall_changes(m, job_id, request, lambda: m.add_column(job_id))
    after = _on_the_wall(m)
    return failed or End("finished", None, None if after > before else f"The wall has {after} columns: none was added.")


def _empty_column(m: Machine, job_id: str, request: dict):
    column, stalled = request["column"], _tries()
    next(stalled)
    while True:
        try:
            if not m.empty_one(column, job_id):
                break
            stalled.send(True)
        except ValueError:                                       # not `ready` any more: the wall changed during the job
            return End("failed", "column", m.wall_error)
        except Stop as stop:
            if stop.kind in ("wall_full", "column"):
                return End("failed", stop.kind, m.wall_error if stop.kind == "column" else None)
            if m.state == "IDLE":
                src = m.emptying(column)[0]
                if src in m.suspect or stalled.send(False):      # its record is in doubt: a re-verify first
                    return End("failed", "unavailable", "A pocket of the column is not what the catalog says, so its cards "
                                                        "were left where they are. Check that pocket, then start again.")
        yield
    before, apart = _on_the_wall(m), wall.capacity(m.db)["not_connected"]
    failed = yield from _wall_changes(m, job_id, request, lambda: m.take_column_off(column, job_id))
    if failed:
        return failed
    # From four columns the count cannot tell which one went, and every pocket that may have moved is in doubt. The emptied column
    # tells: the wall is touched as if the last one had gone, and if that is not what stands there, as if the emptied one had.
    if wall.ask_which(m.db):
        end = yield from _check_columns(m, job_id, request)
        candidates = wall.ask_which(m.db)
        if end.state == "finished" and candidates and column != candidates[-1]:
            m.column_answer("taken", column, job_id, check=False)
            end = yield from _check_columns(m, job_id, request)
        if end.state != "finished":
            return end
    after, left = _on_the_wall(m), wall.capacity(m.db)["not_connected"] - apart
    if after >= before:
        return End("finished", None, f"The wall has {after} columns: none was taken off. Column {column + 1} is empty.")
    if wall.ask_which(m.db):
        return End("finished", None, f"The wall has {after} columns, but it was not column {column + 1} that came off. Say "
                                     "which one you took, under Needs attention.")
    return End("finished", None, f"A column is off, and {left} cards went with it: it was not the empty one. Put it back at the "
                                 "right-hand end." if left > 0 else f"The column is off. The wall has {after} columns now.")


def _moves(db, job_id: str) -> int:
    """Cards the job has moved, those that a recovery finished included. Corrections of the catalog alone are not moves."""
    return db.execute("SELECT COUNT(*) FROM move_log WHERE job_id = ? AND (kind IN ('intake', 'transfer') OR reason IN "
                      "('reverify', 'found'))", (job_id,)).fetchone()[0]


def _home(m: Machine, pocket: int, src: int, but) -> int:
    """Where the top card of `src` goes once `pocket` is checked: back. The cards of a scratch pocket, which should be empty
    between jobs, go to the storage pocket each last left; if that one is doubted, full or gone, where a new card would go."""
    if pocket not in m.scratch:
        return pocket
    came = m._came_from(m._top(src))
    if came is not None and came not in but and came not in m.suspect | m.unusable and not _full(m.db, came):
        return came
    return filing(m.db, but)[0] or pocket


def _reverify(m: Machine, job_id: str, request: dict):
    """Empty the pocket through the photo station onto a hold, then put the cards back, a card a step (T-0366). What stops the
    emptying (a jam, a loose card, a cover, a fault) doubts the cards set down so far (`Machine.reverify_give_up`), and the job
    then goes on with what is left in the pocket, onto two other empty pockets. The putting back moves catalogued cards out of
    a trusted pocket, so it goes on after any answer."""
    pocket, stalled, starts, but = request["pocket"], _tries(), 0, ()
    next(stalled)
    try:
        while True:                                              # the emptying
            if m.reads is None:
                but = holds(m.db, pocket)
                if but is None:
                    return End("failed", "wall_full", NO_HOLDS)
                if starts == CHECK_STARTS:
                    return End("failed", "unavailable", "The check was stopped too often. Look at the pocket, then ask again.")
            if _full(m.db, m.reject):
                return End("failed", "reject_tray_full")
            try:
                if m.reads is None:
                    m.reverify_begin(pocket, *but, job_id)
                    starts += 1
                more = m.reverify_one(job_id)
                stalled.send(True)
                m.checkpoint(*_reverify_progress(m, job_id, pocket, but))
                if not more:
                    break
            except Stop as stop:
                if stop.kind == "cancelled":
                    raise
                if stop.kind in ("no_card_data", "camera_uncalibrated"):
                    return End("failed", stop.kind)
                if stop.kind == "column":
                    return End("failed", "column", m.wall_error)
                if m.state == "IDLE" and stalled.send(False):
                    return End("failed", "unavailable", "The machine could not take the cards out of the pocket. Look at it: a "
                                                        "card may stand in its mouth.")
            yield
    finally:
        if m.reads is not None:                                  # ended between two cards: a cancel, Stop now, a full reject tray
            m.reverify_give_up()
    while True:                                                  # the putting back
        yield
        src = next((p for p in reversed(but) if m._count(p)), None)
        if src is None:
            return End("finished", None, _was_missing(m.db, job_id))
        dst = _home(m, pocket, src, but)
        if {src, dst} & m.suspect:
            return End("failed", "unavailable", "The pocket was checked. While its cards were put back a pocket came into doubt, "
                                                "so the rest were left where they are, and the catalog has them there.")
        try:
            m.transfer(src, dst, "restore", job_id)
            stalled.send(True)
            m.checkpoint(*_reverify_progress(m, job_id, pocket, but))
        except Stop as stop:
            if stop.kind == "cancelled":
                raise
            if stop.kind == "column":
                return End("failed", "column", m.wall_error)
            if m.state == "IDLE" and stalled.send(False):
                return End("failed", "unavailable", "The pocket was checked, but the machine could not put all its cards back. "
                                                    "The catalog has them where they are.")


def _reverify_progress(m: Machine, job_id: str, pocket: int, but) -> tuple[int, int]:
    """Moves made, and those with the ones still to make: a card in the pocket is taken out and put back."""
    done = _moves(m.db, job_id)
    emptying = m.reads is not None
    return done, done + (2 * _in(m.db, pocket) if emptying else 0) + sum(_in(m.db, p) for p in but)


def _was_missing(db, job_id: str) -> str | None:
    n = sum("placed" not in r for r in _results(db, job_id, "reverify"))
    return f"{n} card{'s' * (n > 1)} the catalog had in this pocket {'were' if n > 1 else 'was'} not found." if n else None


RUN = {"intake": _intake, "calibrate": _calibrate, "add_column": _add_column, "check_columns": _check_columns,
       "empty_column": _empty_column, "reverify": _reverify}


# ---- the runner ----------------------------------------------------------------------------------------------------------------

class Jobs:
    """The one job that runs. Everything here is the machine's thread's, except `cancel`."""

    def __init__(self):
        self.machine: Machine | None = None
        self.job_id: str | None = None
        self._run = None                                         # the generator
        self._cancel: str | None = None                          # the job a person asked to end
        self._kept: tuple | None = None                          # (state, fault_cause) as the row has them
        self._progress: tuple | None = None
        self._check_wanted = False                               # a column check the service owes, not begun yet
        self._lock = threading.Lock()                            # `job_id` against `_cancel`

    def attach(self, machine: Machine) -> None:
        """Before start-up moves anything: close what the last run of the service left, and give the machine the hook that
        its long jobs call between two cards or pockets."""
        self.machine = machine
        close_left_open(machine.db)
        machine.checkpoint, machine.own_check = self._checkpoint, self._want_check

    def _want_check(self) -> bool:
        """`Machine.own_check`: a count found a column to check. Under a job the job does it, as a part of itself; else
        `start_own` makes it a job as soon as the machine's thread is back in its loop."""
        if self._run is not None:
            return False
        self._check_wanted = True
        return True

    def start_own(self) -> None:
        """The check the service owes, if it can start now; else it stays owed (a tray is out, say)."""
        if not self._check_wanted or self._run is not None:
            return
        if _uncalibrated(self.machine):
            try:
                self.start({"kind": "check_columns"}, True)
            except Refused:
                return
        self._check_wanted = False

    def start(self, request: dict, started_up: bool) -> str:
        """The row, committed, and the job, not yet begun. Raises `Refused`."""
        m = self.machine
        why = refusal(m, m.db, request, started_up)
        if why:
            raise why
        total = (m.emptying(request["column"])[1] if request["kind"] == "empty_column" else
                 2 * _in(m.db, request["pocket"]) if request["kind"] == "reverify" else None)
        with m.db:
            n = m.db.execute("SELECT COALESCE(MAX(seq), 0) + 1 FROM service_job").fetchone()[0]
            job_id = f"job-{n}"
            m.db.execute("INSERT INTO service_job (seq, job_id, kind, request, state, started_at, total) VALUES (?, ?, ?, ?, "
                         "'running', ?, ?)", (n, job_id, request["kind"], json.dumps(request), now(), total))
        self._kept, self._progress = ("running", None), None
        m._job_id = job_id                                       # what a count or a check between two steps is logged under
        self._run = self._whole(RUN[request["kind"]](m, job_id, request))
        with self._lock:
            self.job_id = job_id
        return job_id

    def _whole(self, steps):
        with self.machine.job():
            return (yield from steps)

    def cancel(self, job_id: str) -> bool:
        """Any thread. False: no such job is running."""
        with self._lock:
            if self.job_id != job_id:
                return False
            self._cancel = job_id
            return True

    def leave(self) -> None:
        """The machine's thread ends: a job in the middle of something says so in the catalog while it is still open. The row
        stays open: the next start closes it (`close_left_open`)."""
        if self._run is not None:
            try:
                self._run.close()
            except Exception:  # noqa: BLE001  the next start does the same from the catalog
                log.exception("leaving %s", self.job_id)

    def _asked_to_end(self) -> bool:
        return self.job_id is not None and self._cancel == self.job_id

    def _waits(self) -> bool:
        return self.machine.state != "IDLE" or self.machine.parked

    def ready(self) -> bool:
        """Whether `step` has something to do now."""
        return self._run is not None and (self.machine.stopping or self._asked_to_end() or not self._waits())

    def step(self) -> None:
        if self._run is None:
            return
        m = self.machine
        if m.stopping:
            self._end(End("failed", "stopped"))
            return
        if self._asked_to_end():
            self._end(End("cancelled", "cancelled"))
            return
        if self._waits():
            self._keep("waiting_for_person")
            return
        self._keep("running")
        try:
            next(self._run)
        except StopIteration as last:
            self._end(last.value)
        except Stop as stop:
            if stop.kind != "cancelled":
                raise
            self._end(End("cancelled", "cancelled"))
        except asyncio.CancelledError:                           # nobody cancels a call of this thread; if one was, the state says
            log.warning("a machine command was cancelled")       # `FAULT` (`cancelled`), but the generator is spent
            self._end(End("failed", "fault"))
        except Exception as err:  # noqa: BLE001
            if m.state not in AT_REST:
                raise                                            # in mid-move: only a restart, from the journal, is safe
            log.exception("%s failed", self.job_id)
            self._end(End("failed", "fault", f"The machine's software met an error of its own ({type(err).__name__})."))

    def _keep(self, state: str) -> None:
        cause = self.machine.fault if self.machine.state == "FAULT" else None
        if self._kept != (state, cause):
            self._kept = (state, cause)
            with self.machine.db as db:
                db.execute("UPDATE service_job SET state = ?, fault_cause = ? WHERE job_id = ?", (state, cause, self.job_id))

    def _checkpoint(self, done: int | None, total: int | None) -> None:
        if self._run is None:                                    # a check the service started by itself
            return
        if self._asked_to_end():
            raise Stop("cancelled")
        if done is not None and self._progress != (done, total):
            self._progress = (done, total)
            with self.machine.db as db:
                db.execute("UPDATE service_job SET done = ?, total = ? WHERE job_id = ?", (done, total, self.job_id))

    def _end(self, end: End) -> None:
        m, run = self.machine, self._run
        run.close()                                              # leaves `Machine.job()`
        self._run, m.taking_off = None, None
        if end.state == "cancelled" and m.parked:                # a change of the wall given up: the wall is as it was, or the
            m.parked = False                                     # loop closing counts it
            if m.state == "IDLE" and m.covers()["closed"]:
                with contextlib.suppress(Stop):
                    m.count_wall(self.job_id)
        with m.db as db:
            db.execute("UPDATE service_job SET state = ?, stopped_because = ?, message = ?, ended_at = ?, fault_cause = ?, "
                       "done = CASE WHEN ? THEN COALESCE(total, done) ELSE done END WHERE job_id = ?",
                       (end.state, end.because, end.message, now(), m.fault if end.because == "fault" else None,
                        end.state == "finished", self.job_id))
        m._job_id = None
        with self._lock:
            self.job_id = self._cancel = None


def close_left_open(db) -> None:
    """At start: the job the last run of the service did not end. In a fault nobody had answered it is `fault` with its cause
    (ICD-04 2d); otherwise the service stopped under it, by a power cut or a restart: `restarted`. Never resumed by itself."""
    with db:
        db.execute("UPDATE service_job SET state = 'failed', ended_at = ?, stopped_because = "
                   "CASE WHEN fault_cause IS NULL THEN 'restarted' ELSE 'fault' END WHERE ended_at IS NULL", (now(),))


# ---- reading jobs (ICD-04 2d): any thread, with its own connection ----------------------------------------------------------------

FIELDS = "job_id, kind, state, started_at, ended_at, done, total, stopped_because, fault_cause, message"


def _results(db, job_id: str, kind: str) -> list[dict]:
    if kind == "intake":                                         # the camera's own answer, not a person's later correction
        rows = db.execute(
            "SELECT f.card_id, m.to_pocket, k.role, i.scryfall_id, i.printing_sure FROM "
            "(SELECT card_id, MIN(seq) AS first, MAX(seq) AS last FROM move_log WHERE job_id = ? AND card_id IN "
            "  (SELECT card_id FROM move_log WHERE job_id = ? AND kind = 'intake') GROUP BY card_id) f "
            "JOIN move_log m ON m.seq = f.last LEFT JOIN pocket k ON k.pocket_id = m.to_pocket "
            "LEFT JOIN ident_log i ON i.seq = (SELECT MAX(seq) FROM ident_log WHERE card_id = f.card_id AND source = 'vision') "
            "ORDER BY f.first", (job_id, job_id)).fetchall()
        return [{"card_id": card, **({"scryfall_id": printing} if printing else {}),
                 "outcome": "none" if not printing else "exact" if sure else "name_only", **_placed(pocket, role)}
                for card, pocket, role, printing, sure in rows]
    if kind == "empty_column":
        rows = db.execute(
            "SELECT f.card_id, m.to_pocket, k.role, c.scryfall_id FROM "
            "(SELECT card_id, MIN(seq) AS first, MAX(seq) AS last FROM move_log WHERE job_id = ? AND card_id IN "
            "  (SELECT card_id FROM move_log WHERE job_id = ? AND reason = 'empty_column') GROUP BY card_id) f "
            "JOIN move_log m ON m.seq = f.last LEFT JOIN pocket k ON k.pocket_id = m.to_pocket "
            "LEFT JOIN card_identity c ON c.card_id = f.card_id ORDER BY f.first", (job_id, job_id)).fetchall()
        return [{"card_id": card, **({"scryfall_id": printing} if printing else {}), **_placed(pocket, role)}
                for card, pocket, role, printing in rows]
    if kind == "reverify":                                       # a card that was missing before and is again was never touched
        rows = db.execute(
            "SELECT f.card_id, l.to_pocket, k.role, c.scryfall_id FROM "
            "(SELECT card_id, MIN(seq) AS first, MAX(seq) AS last FROM move_log WHERE job_id = ? GROUP BY card_id) f "
            "JOIN move_log b ON b.seq = f.first JOIN move_log l ON l.seq = f.last "
            "LEFT JOIN pocket k ON k.pocket_id = l.to_pocket LEFT JOIN card_identity c ON c.card_id = f.card_id "
            "WHERE b.from_pocket IS NOT NULL OR l.to_pocket IS NOT NULL ORDER BY f.first", (job_id,)).fetchall()
        return [{"card_id": card, **({"scryfall_id": printing} if printing else {}), **_placed(pocket, role)}
                for card, pocket, role, printing in rows]
    if kind in ("add_column", "check_columns"):
        rows = dict(db.execute("SELECT column_no, event FROM column_log WHERE job_id = ? AND event IN ('added', 'calibrated') "
                               "ORDER BY seq", (job_id,)).fetchall())
        return [{"column": c, "state": "ready" if event == "calibrated" else "uncalibrated"} for c, event in sorted(rows.items())]
    return []


def _placed(pocket: int | None, role: str | None) -> dict:
    if pocket is None:                                           # it left the machine again in the job: a hand, or lost
        return {}
    return {"placed": "reject_tray"} if role == "reject" else {"placed": "pocket", "pocket_id": pocket}


def _view(db, row, m: Machine | None = None) -> dict:
    job_id, kind, state, started_at, ended_at, done, total, because, cause, message = row
    results = _results(db, job_id, kind)
    out = {"job_id": job_id, "kind": kind, "state": state, "started_at": started_at,
           "done": len(results) if kind in ("intake", "empty_column") else _moves(db, job_id) if kind == "reverify" else done, "total": total, "results": results}
    for name, value in (("ended_at", ended_at), ("stopped_because", because), ("message", message),
                        ("fault_cause", cause if because == "fault" else None)):
        if value is not None:
            out[name] = value
    if m is not None and kind == "intake" and ended_at is None:
        height = db.execute("SELECT height_mm FROM service_pocket_height WHERE pocket_id = ?", (m.input,)).fetchone()
        out["feed_estimate"] = None if height is None else max(0, round(height[0] / P.CARD_THICKNESS_MM))
    return out


def open_job(db, m: Machine) -> dict | None:
    row = db.execute(f"SELECT {FIELDS} FROM service_job WHERE ended_at IS NULL").fetchone()
    return _view(db, row, m) if row else None


def last_job(db) -> dict | None:
    row = db.execute("SELECT job_id, kind, state, ended_at FROM service_job WHERE ended_at IS NOT NULL ORDER BY seq DESC LIMIT 1").fetchone()
    return dict(zip(("job_id", "kind", "state", "ended_at"), row)) if row else None


def get(db, m: Machine, job_id: str) -> dict | None:
    row = db.execute(f"SELECT {FIELDS} FROM service_job WHERE job_id = ?", (job_id,)).fetchone()
    return _view(db, row, m) if row else None


def newest(db, m: Machine, limit: int) -> list[dict]:
    rows = db.execute(f"SELECT {FIELDS} FROM service_job ORDER BY seq DESC LIMIT ?", (limit,)).fetchall()
    return [_view(db, row, m) for row in rows]
