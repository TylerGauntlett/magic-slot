"""The jobs a person starts (ICD-04 sections 1, 2.1 and 2d; ICD-05 3.13; T-0352): `intake`, `retrieve` (planned by
`retrieval.py`, T-0360), `calibrate`, `add_column`, `check_columns` and `empty_column`; and `reverify`, started by the answer to a
suspect pocket (`attention.py`, T-0366), and `tidy`, begun by the service (T-0384), never by `POST /jobs`.

**A job is a generator** that runs on the machine's thread (`serve.MachineThread`): it does one card, or one of the machine's
own jobs that cannot be cut, and yields. Between two steps the thread takes what requests gave it and reads the switches, so
a person's answer to a prompt (`attention.py`) is taken while the job waits. The whole generator runs inside `Machine.job()`, so the cover loop
opening between two cards is *unasked* too (STATE_MACHINE.md section 12).

**A job waits, it does not end,** when the machine needs a person: a tray out, a jam, a loose card, a cover, a fault, the
column that "Add a column" is waiting for. It goes on when the machine is back in `IDLE`. It ends early by Stop now, by a
cancel (after the present card or pocket, at once if it waits; a retrieval first empties scratch, `TIDY`), or with the service
(`close_left_open`).

**The service starts three kinds by itself**: `check_columns`, after a count that found a column to check with no job running
(`_want_check`, T-0359), a full `calibrate`, when the track motor has stalled and no job runs (T-0390; under a job the next
card's cycle calibrates first), and `tidy`, when cards were left in a scratch pocket and the machine has been idle for `QUIET_S`
(T-0384). They are jobs like any other: a row, an id, a cancel.

**What it did is read from the logs** (`results`), which hold the job's id in every row: a card that recovery finished after a
jam or a power cut is counted like any other. `service_job` keeps only what no log has (for a retrieval in `detail`).
"""
from __future__ import annotations

import asyncio
import contextlib
import copy
import json
import logging
import threading
import time
from typing import NamedTuple

import motion  # noqa: F401  puts the twin's folder on the path, where `params` is
import params as P  # noqa: E402
import retrieval
import wall
from decklist import COUNT_MAX, Names, Unreadable, key, read
from pickplace import CAL_TRIES, FEED_EMPTY, Machine, Stop, now, resumable

log = logging.getLogger("card-catalog")

KINDS = ("intake", "retrieve", "calibrate", "add_column", "check_columns", "empty_column")          # what `POST /jobs` starts today
READS_CARDS = ("intake", "reverify")
AT_REST = ("IDLE", "TRAY_OPEN", "TRAY_HELD", "JAMMED", "LOOSE", "COVER", "FAULT")      # the states nothing moves in
STALLS = 3                 # [assumed] tries in a row that moved nothing and asked nobody, before a job gives up
CHECK_STARTS = 3           # [assumed] times a re-verify may begin its emptying afresh: each time may leave one more pocket in doubt
QUIET_S = 60.0             # [assumed] how long nothing may have run or been asked before the service puts away what lies in scratch (T-0384)
KEEP_FOR_RETURNS = retrieval.KEEP_FOR_RETURNS
DECK_NAME_MAX = 100        # [assumed] characters of a deck's name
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
    elif kind == "retrieve":
        _parse_wanted(asked, out)
    return out


def _parse_wanted(asked: dict, out: dict) -> None:
    wanted, text, deck = asked.get("wanted"), asked.get("decklist"), asked.get("deck_name")
    if (wanted is None) == (text is None):
        raise Refused("invalid", "Give either `wanted` or `decklist`.")
    if not isinstance(deck, str | None):
        raise Refused("invalid", "`deck_name` must be text.")
    out["deck_name"] = deck
    if text is not None:
        if not isinstance(text, str):
            raise Refused("invalid", "`decklist` must be text.")
        out["decklist"] = text
        return
    if not isinstance(wanted, list) or not wanted:
        raise Refused("invalid", "`wanted` must be a list of cards.")
    out["wanted"] = []
    for one in wanted:
        one = one if isinstance(one, dict) else {}
        what = next((w for w in ("scryfall_id", "name") if isinstance(one.get(w), str) and one[w].strip()), None)
        if what is None or type(one.get("count")) is not int or not 1 <= one["count"] <= COUNT_MAX:
            raise Refused("invalid", f"Each of `wanted` needs a `scryfall_id` or a `name`, and a `count` from 1 to {COUNT_MAX}.")
        out["wanted"].append({what: one[what].strip(), "count": one["count"]})


def resolve(request: dict, db, station) -> dict:
    """A `retrieve` request with its list read (ICD-04 2e) and every name as the card data writes it, each card once: what the
    estimate and the job go by, and what `service_job.request` keeps. Another kind as it is. Raises `Refused`. Any thread."""
    if request["kind"] != "retrieve":
        return request
    mine = Names(name for name, in db.execute("SELECT DISTINCT name FROM printing"))
    names = station.names() if station is not None else None
    known, deck = (mine if names is None else Names((), names, mine)), request["deck_name"]
    if "decklist" in request:
        try:
            cards, said = read(request["decklist"], known, strict=names is not None)
        except Unreadable as why:
            raise Refused("invalid", str(why), lines=why.lines) from None
        if not cards:
            raise Refused("invalid", "There is no card in the list.")
        wanted, deck = [{"name": name, "count": count} for name, count in cards], deck or said
    else:
        merged: dict[tuple, dict] = {}
        for one in request["wanted"]:
            if printing := one.get("scryfall_id"):
                about = station.printing(printing) if station is not None else None
                row = merged.setdefault(("id", printing), {"scryfall_id": printing, **({"name": about[0]} if about else {}), "count": 0})
            else:
                name = known.find(one["name"]) or one["name"]
                row = merged.setdefault(("name", key(name)), {"name": name, "count": 0})
            row["count"] += one["count"]
        wanted = list(merged.values())
    deck = " ".join((deck or "").split())[:DECK_NAME_MAX]
    return {"kind": "retrieve", "wanted": wanted, **({"deck_name": deck} if deck else {})}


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
    before storage, those on its own level first, then nearest the tower (T-0366, T-0447). None: there are no two."""
    free = sorted(db.execute(
        "SELECT k.role != 'scratch', k.pocket_id FROM pocket k JOIN pocket_state s USING (pocket_id) WHERE k.role IN ('scratch', 'storage') "
        "AND s.state = 'ok' AND k.pocket_id != ? AND NOT EXISTS (SELECT 1 FROM placement p WHERE p.pocket_id = k.pocket_id)",
        (pocket,)), key=lambda f: (f[0], wall.level_of(f[1]) != wall.level_of(pocket), f[1]))
    return (free[0][1], free[1][1]) if len(free) > 1 else None


def checking(db, pocket: int) -> tuple[int, int, int] | None:
    """What a re-verify asked for `pocket` empties, onto which hold and spare (T-0306). A stopped one that can go on comes first when
    `pocket` is one of its three: asked for its hold, it is the emptied pocket's own check that puts both right. None: no two holds."""
    kept, new = resumable(db), holds(db, pocket)
    return kept if kept and pocket in kept else (pocket, *new) if new else None


STALLED_AGAIN = "The track motor has stalled. Look for what is in the cart's way, then calibrate the wall."


def moves_cards(request: dict) -> bool:
    """Whether the job places cards, so that it needs the wall's calibration (T-0390)."""
    return request["kind"] in ("intake", "retrieve", "empty_column", "reverify", "tidy") or request.get("what") == "camera"


NEVER_CALIBRATED = ("The machine has not measured where its pockets are yet, so it moves no cards. Empty the three trays and shut them, "
                    "then start Calibrate the wall.")
NO_HOLDS = "Checking a pocket needs two empty pockets that are not in doubt themselves, and there are not two."


def _in(db, pocket: int) -> int:
    return db.execute("SELECT COUNT(*) FROM placement WHERE pocket_id = ?", (pocket,)).fetchone()[0]


def _full(db, pocket: int) -> bool:
    return _in(db, pocket) >= db.execute("SELECT capacity FROM pocket WHERE pocket_id = ?", (pocket,)).fetchone()[0]


def tray_asked(m: Machine, tray: int) -> bool:
    """Whether a person is being asked what they took from this tray."""
    return tray in m.tray_items or tray in m.tray_checking


def waits_for_tray(m: Machine, kind: str) -> bool:
    """Whether a running job of this kind waits for such an answer (`tray_unsettled`). The others go on beside the question."""
    return (kind == "retrieve" and m.output in m.tray_items) or (kind == "intake" and m.reject in m.tray_items)


def _look_owed(db, tray: int) -> bool:
    return db.execute("SELECT 1 FROM service_tray_look WHERE pocket_id = ?", (tray,)).fetchone() is not None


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
    if state in ("JAMMED", "LOOSE", "COVER", "TRAY_HELD"):
        return Refused("needs_attention", "The machine is waiting for an answer.")
    if m.covers()["closed"] is False:
        return Refused("cover_open", "A cover, a column joint or the end cap is open.")
    for name, pocket in zip(TRAY_NAMES, (m.input, m.output, m.reject)):
        if pocket in m.trays_open or not _seated(m, pocket):
            return Refused("tray_open", f"Shut the {name} tray.", tray=name)
    looking = m.looking
    if looking is not None:                                      # T-0342: a few seconds after the tray is pushed in
        return Refused("busy", f"The machine is looking at the {'reject' if looking == m.reject else 'retrieved'} tray.", job=None)
    if m.parked or state == "WALL":
        return Refused("wall_changing", "The wall is being counted or checked.")
    if state != "IDLE":                                          # a cycle with no job: finishing one after a prompt
        return Refused("busy", "The machine is finishing a card.", job=None)
    lost = m.calibration_lost(db)
    if lost and lost["waits_for_person"] and moves_cards(request):
        return Refused("wall_uncalibrated", "Calibrate the wall first.")
    if moves_cards(request) and wall.never_calibrated(db):       # a new machine (T-0426)
        return Refused("wall_uncalibrated", NEVER_CALIBRATED)
    if kind in READS_CARDS:
        if kind == "intake" and filing(db)[0] is None:
            return Refused("wall_full", "No pocket can take a card.")
        if kind == "reverify" and checking(db, request["pocket"]) is None:
            return Refused("wall_full", NO_HOLDS)
        full = _full(db, m.reject)
        if kind == "intake" or full:                             # a card a person took off it may be on the feed tray (T-0382)
            if tray_asked(m, m.reject):
                return Refused("needs_attention", "Say first what was taken from the reject tray.")
            if _look_owed(db, m.reject):
                return Refused("busy", "The machine is about to look at the reject tray.", job=None)
        if full:
            return Refused("reject_tray_full", "Empty the reject tray.")
        if m.station is not None:
            if m.station.index is None:
                return Refused("no_card_data", "There is no card data on this machine.")
            if not m.station.status(db)["calibrated"]:
                return Refused("camera_uncalibrated", "Calibrate the camera first.")
    elif kind == "tidy":                                         # nobody asked for it, so not while a person is asked anything
        for tray in (m.output, m.reject):
            if tray_asked(m, tray):
                return Refused("needs_attention", "Say first what was taken from the tray.")
            if _look_owed(db, tray):
                return Refused("busy", "The machine is about to look at a tray.", job=None)
    elif kind == "empty_column":
        if wall.states(db).get(request["column"]) != "ready":
            return Refused("invalid", "That column is not on the wall, or not checked yet.")
        _, cards, _, room = m.emptying(request["column"], db)
        if room < cards:
            return Refused("wall_full", "The column's cards do not fit in the other columns.")
    elif kind == "retrieve":                                     # what lies on that tray counts towards the list, so it must be known
        if tray_asked(m, m.output):
            return Refused("needs_attention", "Say first what was taken from the retrieved tray.")
        if _look_owed(db, m.output):
            return Refused("busy", "The machine is about to look at the retrieved tray.", job=None)
        detail, bring = retrieval.begin(db, request["wanted"])
        if len(detail["before"]) + bring > db.execute("SELECT capacity FROM pocket WHERE pocket_id = ?", (m.output,)).fetchone()[0]:
            return Refused("retrieved_tray_full", "The retrieved tray cannot hold these cards with what lies on it. Empty it, or "
                                                  "ask for fewer.")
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
            if stop.kind != "tray_unsettled" and m.state == "IDLE" and stalled.send(False):   # that one waits for a person. Else the next pocket is chosen afresh; the feed tray is the same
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


def strays(m: Machine) -> dict[int, int]:
    """The scratch pockets whose cards can go home now, and where the top card of each goes (`_home`; T-0384). Not a doubted one, which has
    a check of its own, nor the pockets of a stopped re-verify that can still go on, as long as the pocket it checks is doubted: a card moved
    there would end that (`pickplace.resumable`)."""
    if not any(m._count(p) for p in m.scratch):                  # asked twice a second
        return {}
    kept, doubted = resumable(m.db), m.suspect
    but = kept if kept and kept[0] in doubted else ()
    out = {}
    for src in m.scratch:
        if src not in doubted | m.unusable and src not in but and m._count(src) and (dst := _home(m, src, src, but)) != src:
            out[src] = dst
    return out


def _tidy(m: Machine, job_id: str, request: dict):
    """Bring home what a job that was cancelled or cut left in the scratch pockets, a card a step, each planned from the catalog as the last
    one left it (T-0384)."""
    stalled = _tries()
    next(stalled)
    while True:
        done, way = _moves(m.db, job_id), strays(m)
        m.checkpoint(done, done + sum(_in(m.db, p) for p in way))        # raises `Stop("cancelled")` if a person asked for it
        if not way:                                              # what is left is doubted, or has nowhere to go
            return End("finished")
        src, dst = next(iter(way.items()))
        try:
            m.transfer(src, dst, "restore", job_id)
            stalled.send(True)
        except Stop as stop:
            if stop.kind == "cancelled":
                raise
            if stop.kind == "column":
                return End("failed", "column", m.wall_error)
            if m.state == "IDLE" and stalled.send(False):
                return End("failed", "unavailable", "The machine could not put away the cards that wait in a scratch pocket. The catalog "
                                                    "has them where they are.")
        yield


def _reverify(m: Machine, job_id: str, request: dict):
    """Empty the pocket through the photo station onto a hold, then put the cards back, a card a step (T-0366). What stops the
    emptying (a jam, a loose card, a cover, a fault) doubts the cards set down so far (`Machine.reverify_give_up`), until the job
    goes on from its readings on the same hold (T-0306), or, if it cannot (`pickplace.resumable`, or the hold's touch disagrees), with what is
    left in the pocket onto two other empty pockets: that at most CHECK_STARTS times. The putting back moves catalogued cards out of
    a trusted pocket, so it goes on after any answer."""
    pocket, stalled, starts, but = request["pocket"], _tries(), 0, ()       # `pocket`: `checking` may name the one its hold is of
    next(stalled)
    try:
        while True:                                              # the emptying
            if m.reads is None:
                goes_on, at = resumable(m.db), checking(m.db, request["pocket"])
                if at is None:
                    return End("failed", "wall_full", NO_HOLDS)
                pocket, *but = at
                if at != goes_on and starts == CHECK_STARTS:
                    return End("failed", "unavailable", "The check was stopped too often. Look at the pocket, then ask again.")
            if _full(m.db, m.reject):
                return End("failed", "reject_tray_full")
            try:
                if m.reads is None:
                    m.reverify_begin(pocket, *but, job_id)
                    starts += at != goes_on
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
    return done, done + (_still(m.db, pocket, *but) if m.reads is not None else sum(_in(m.db, p) for p in but))


def _still(db, pocket: int, *but) -> int:
    return 2 * _in(db, pocket) + sum(_in(db, p) for p in but)


def _was_missing(db, job_id: str) -> str | None:
    n = sum("placed" not in r for r in _results(db, job_id, "reverify"))
    return f"{n} card{'s' * (n > 1)} the catalog had in this pocket {'were' if n > 1 else 'was'} not found." if n else None


def _retrieve(m: Machine, job_id: str, request: dict, tidy: bool = False):
    """Bring the cards out, a move a step, each planned from the catalog as the last one left it (`retrieval.next_move`; T-0360).
    A pocket that comes into doubt, a card that is lost or a column that is gone changes the plan, not the job: another copy is
    taken, and what has none is `unavailable` at the end. `tidy`: after a cancel, only what scratch and the tray still owe."""
    detail = json.loads(m.db.execute("SELECT detail FROM service_job WHERE job_id = ?", (job_id,)).fetchone()[0])
    chosen, left, head, level_changes, stalled, stuck = set(), None, None, 0, _tries(), False
    next(stalled)
    while True:
        at = retrieval.Standing(m.db, request["wanted"], detail, chosen)
        pic, bring = at.pic, at.bring
        pic.head, pic.level_changes = head, level_changes
        if tidy:                                                 # no new dig: a wanted card that stepped aside goes back to the tray
            bring = {c for c in bring if pic.role[pic.where[c]] == "scratch"}
        elif left is None or not bring <= chosen:                # at the start, and when the plan changed
            left = retrieval.play(copy.deepcopy(pic), set(bring), at.extra, None if m.home_due else m.moved)[1]
        chosen |= bring
        move = None if stuck else retrieval.next_move(pic, bring, at.extra)
        if not tidy:
            detail["seconds_left"] = 0 if move is None else max(0, round(left))
            detail["chosen"] = sorted(chosen | at.counted)       # before the move: if the job ends in it, the next knows what this one wanted
            _keep_detail(m.db, job_id, detail)
            m.checkpoint(at.done, at.done + len(bring))          # raises `Stop("cancelled")` if a person asked for it
        if move is None:
            return None if tidy else _brought(m, job_id, detail, at, stuck)
        took = (retrieval.home(pic) if m.home_owed else 0.0) + pic.apply(move)       # `pic` is done with: the next round reads the catalog
        try:
            m.transfer(move.src, move.dst, move.reason, job_id)
            stalled.send(True)
            head, level_changes, left = pic.head, pic.level_changes, (left or 0) - took
        except Stop as stop:
            if stop.kind == "cancelled":
                raise
            head, level_changes = None, 0                        # it homed, or a hand moved it
            if stop.kind != "tray_unsettled" and m.state == "IDLE":        # that one waits for a person (`Jobs._waits`)
                stuck = stalled.send(False)
        yield


def _brought(m: Machine, job_id: str, detail: dict, at: retrieval.Standing, stuck: bool) -> End:
    pic, short = at.pic, sorted(at.bring)
    if short and not stuck and not pic.room(pic.output):
        return End("failed", "retrieved_tray_full")
    detail["unavailable"] = [c for line in at.lines for c, _ in line.cannot] + short
    _keep_detail(m.db, job_id, detail)
    n, unknown = len(detail["unavailable"]), sum(line.not_owned for line in at.lines)
    said = []
    if n:
        said.append(f"{n} card{'s' * (n > 1)} could not be brought out.")
    if stuck:
        said.append("The machine could not move a card three times in a row. Look at it, then ask again for what is left.")
    elif short:
        said.append("The retrieved tray may not hold what the catalog says: answer the question about it, then ask again."
                    if pic.state[pic.output] != "ok" else "There is no room to move the cards that lie on top.")
    if at.extra and pic.state[pic.output] == "ok":
        said.append(f"{len(at.extra)} card{'s' * (len(at.extra) > 1)} nobody asked for could not be taken off the retrieved tray.")
    if unknown:
        said.append(f"{unknown} of the list {'are' if unknown > 1 else 'is'} not in the catalog.")
    return End("finished", "unavailable" if n else "delivered", " ".join(said) or None)


def _keep_detail(db, job_id: str, detail: dict) -> None:
    with db:
        db.execute("UPDATE service_job SET detail = ? WHERE job_id = ?", (json.dumps(detail), job_id))


def deck_of(db, job_id: str | None, card_id: int) -> int | None:
    """The deck a card on the retrieved tray goes out to: that of the retrieval which brought it, or of a later one that wanted
    it and found it there (T-0360). None for a card that came along unasked, unless a later list wanted it (T-0425). `job_id`: the last
    that moved it, which may only have put it aside and back (T-0402).
    `Machine.deck_of`."""
    job_id, = retrieval.brought_by(db, card_id) or (job_id,)
    asked = job_id is None or not retrieval.not_its_own(db, job_id, {card_id})
    row = db.execute(
        "SELECT json_extract(detail, '$.deck_id') AS deck FROM service_job WHERE kind = 'retrieve' AND deck IS NOT NULL "
        "AND seq >= (SELECT seq FROM service_job WHERE job_id = ?1) AND (job_id = ?1 AND ?3 OR EXISTS "
        "(SELECT 1 FROM json_each(detail, '$.already') WHERE value = ?2)) ORDER BY seq DESC LIMIT 1", (job_id, card_id, asked)).fetchone()
    return row[0] if row else None


def _deck(db, name: str) -> int:
    """The deck of that name, capitals aside; made if there is none."""
    row = db.execute("SELECT deck_id FROM deck WHERE name = ? COLLATE NOCASE ORDER BY name != ?", (name, name)).fetchone()
    return row[0] if row else db.execute("INSERT INTO deck (name) VALUES (?)", (name,)).lastrowid


RUN = {"intake": _intake, "retrieve": _retrieve, "calibrate": _calibrate, "add_column": _add_column, "check_columns": _check_columns,
       "empty_column": _empty_column, "reverify": _reverify, "tidy": _tidy}
# What a cancelled job still does before it ends, if it does not wait for a person: a dig is not left half done (ICD-04 `cancel`).
TIDY = {"retrieve": lambda m, job_id, request: _retrieve(m, job_id, request, tidy=True)}


# ---- the runner ----------------------------------------------------------------------------------------------------------------

class Jobs:
    """The one job that runs. Everything here is the machine's thread's, except `cancel`."""

    def __init__(self):
        self.machine: Machine | None = None
        self.job_id: str | None = None
        self._run = None                                         # the generator
        self._request: dict = {}
        self._tidying = False                                    # cancelled, and `TIDY` is at it
        self._cancel: str | None = None                          # the job a person asked to end
        self._kept: tuple | None = None                          # (state, fault_cause) as the row has them
        self._progress: tuple | None = None
        self._check_wanted = False                               # a column check the service owes, not begun yet
        self._quiet_since: float | None = None                   # since when a tidy-up could have begun; None: it could not just now
        self._left: frozenset[int] = frozenset()                 # scratch pockets a tidy-up ended without emptying: not tried again until another job has ended
        self._lock = threading.Lock()                            # `job_id` against `_cancel`

    def attach(self, machine: Machine) -> None:
        """Before start-up moves anything: close what the last run of the service left, and give the machine the hook that
        its long jobs call between two cards or pockets."""
        self.machine = machine
        close_left_open(machine.db)
        machine.checkpoint, machine.own_check = self._checkpoint, self._want_check
        machine.deck_of = lambda job_id, card_id: deck_of(machine.db, job_id, card_id)

    def _want_check(self) -> bool:
        """`Machine.own_check`: a count found a column to check. Under a job the job does it, as a part of itself; else
        `start_own` makes it a job as soon as the machine's thread is back in its loop."""
        if self._run is not None:
            return False
        self._check_wanted = True
        return True

    def start_own(self) -> None:
        """The check, the calibration or the tidy-up the service owes, if it can start now; else it stays owed (a tray is out, say)."""
        if self._run is not None or self.machine.state != "IDLE":
            self._quiet_since = None
            return
        if self._check_wanted:
            if _uncalibrated(self.machine):
                try:
                    self.start({"kind": "check_columns"}, True, own=True)
                except Refused:
                    return
            self._check_wanted = False
        lost = self.machine.calibration_lost()
        if self._run is None and lost and not lost["waits_for_person"]:
            with contextlib.suppress(Refused):
                self.start({"kind": "calibrate", "what": "full"}, True, own=True)
                self.machine.cal_tries += 1
        if self._run is None:
            self._start_tidy()

    def _start_tidy(self) -> None:
        """`tidy`, once it could have started at any moment of the last `QUIET_S`: whoever is at the machine goes first, and a cancel is
        not answered by the same cards moving on at once."""
        m, request = self.machine, {"kind": "tidy"}
        if not strays(m).keys() - self._left or refusal(m, m.db, request, True):
            self._quiet_since = None
            return
        if self._quiet_since is None:
            self._quiet_since = time.monotonic()
        if time.monotonic() - self._quiet_since >= QUIET_S:
            self.start(request, True, own=True)

    def start(self, request: dict, started_up: bool, own: bool = False) -> str:
        """The row, committed, and the job, not yet begun. Raises `Refused`. `own`: nobody asked for it."""
        m = self.machine
        why = refusal(m, m.db, request, started_up)
        if why:
            raise why
        total = (m.emptying(request["column"])[1] if request["kind"] == "empty_column" else
                 _still(m.db, *checking(m.db, request["pocket"])) if request["kind"] == "reverify" else
                 sum(_in(m.db, p) for p in strays(m)) if request["kind"] == "tidy" else None)
        detail = None
        if request["kind"] == "retrieve":
            detail, total = retrieval.begin(m.db, request["wanted"])
        with m.db:
            if request.get("deck_name"):
                detail["deck_id"] = _deck(m.db, request["deck_name"])
            n = m.db.execute("SELECT COALESCE(MAX(seq), 0) + 1 FROM service_job").fetchone()[0]
            job_id = f"job-{n}"
            m.db.execute("INSERT INTO service_job (seq, job_id, kind, request, state, started_at, total, detail) VALUES (?, ?, ?, ?, "
                         "'running', ?, ?, ?)", (n, job_id, request["kind"], json.dumps(request), now(), total, detail and json.dumps(detail)))
        m.own_job = own
        if not own:                                              # a person is here: the service may calibrate by itself again,
            m.cal_tries = CAL_TRIES if request.get("what") == "full" else 0      # but not after theirs has failed
        self._kept, self._progress, self._request, self._tidying = ("running", None), None, request, False
        m.home_due = True                                        # before its first card (`Machine._owe_home`, T-0489)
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
        """For a person. A retrieval also waits while one is asked what they took from the retrieved tray, an intake from the
        reject tray (`tray_unsettled`)."""
        m = self.machine
        return m.state != "IDLE" or m.parked or waits_for_tray(m, self._request.get("kind"))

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
            tidy = TIDY.get(self._request["kind"])
            if self._waits() or tidy is None:
                self._end(End("cancelled", "cancelled"))
                return
            if not self._tidying:
                self._run.close()
                self._run, self._tidying = self._whole(tidy(m, self.job_id, self._request)), True
        if self._waits():
            self._keep("waiting_for_person")
            return
        lost = m.calibration_lost()
        if lost and lost["waits_for_person"] and moves_cards(self._request):
            self._end(End("cancelled", "cancelled") if self._tidying else
                      End("failed", "wall_uncalibrated", m.calibration_error or STALLED_AGAIN))
            return
        self._keep("running")
        try:
            next(self._run)
        except StopIteration as last:
            self._end(End("cancelled", "cancelled") if self._tidying else last.value)
        except Stop as stop:
            if stop.kind != "cancelled":
                raise
            if self._request["kind"] not in TIDY or self._tidying:         # else the next step begins that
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
        self._left = frozenset(strays(m)) if self._request["kind"] == "tidy" else frozenset()
        with self._lock:
            self.job_id = self._cancel = None


def close_left_open(db) -> None:
    """At start: the job the last run of the service did not end. In a fault nobody had answered it is `fault` with its cause
    (ICD-04 2d); otherwise the service stopped under it, by a power cut or a restart: `restarted`. Never resumed by itself."""
    with db:
        db.execute("UPDATE service_job SET state = 'failed', ended_at = ?, stopped_because = "
                   "CASE WHEN fault_cause IS NULL THEN 'restarted' ELSE 'fault' END WHERE ended_at IS NULL", (now(),))


# ---- reading jobs (ICD-04 2d): any thread, with its own connection ----------------------------------------------------------------

FIELDS = "job_id, kind, state, started_at, ended_at, done, total, stopped_because, fault_cause, message, detail, request"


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
    if kind in ("reverify", "tidy"):                             # a card that was missing before and is again was never touched
        rows = db.execute(
            "SELECT f.card_id, l.to_pocket, k.role, c.scryfall_id FROM "
            "(SELECT card_id, MIN(seq) AS first, MAX(seq) AS last FROM move_log WHERE job_id = ? GROUP BY card_id) f "
            "JOIN move_log b ON b.seq = f.first JOIN move_log l ON l.seq = f.last "
            "LEFT JOIN pocket k ON k.pocket_id = l.to_pocket LEFT JOIN card_identity c ON c.card_id = f.card_id "
            "WHERE b.from_pocket IS NOT NULL OR l.to_pocket IS NOT NULL ORDER BY f.first", (job_id,)).fetchall()
        return [{"card_id": card, **({"scryfall_id": printing} if printing else {}), **_placed(pocket, role)}
                for card, pocket, role, printing in rows]
    if kind == "retrieve":                                       # delivered: put on the tray in this job, and still there or taken from it
        rows = db.execute(
            "SELECT f.card_id, c.scryfall_id FROM (SELECT card_id, MAX(seq) AS last, MAX(CASE WHEN to_pocket = o.pocket_id THEN seq END) AS put "
            "  FROM move_log, (SELECT pocket_id FROM pocket WHERE role = 'output') o WHERE job_id = ? GROUP BY card_id) f "
            "JOIN move_log l ON l.seq = f.last LEFT JOIN card_identity c ON c.card_id = f.card_id "
            "WHERE f.put IS NOT NULL AND (f.put = f.last OR l.kind = 'checkout') AND f.card_id NOT IN "      # found there, aside and back
            "  (SELECT value FROM json_each((SELECT detail FROM service_job WHERE job_id = ?), '$.before')) ORDER BY f.put", (job_id, job_id)).fetchall()
        return [{"card_id": card, **({"scryfall_id": printing} if printing else {}), "outcome": "delivered"} for card, printing in rows]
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
    job_id, kind, state, started_at, ended_at, done, total, because, cause, message, detail, request = row
    results = _results(db, job_id, kind)
    detail = json.loads(detail or "{}")
    out = {"job_id": job_id, "kind": kind, "state": state, "started_at": started_at,
           "done": len(results) if kind in ("intake", "empty_column", "retrieve") else _moves(db, job_id) if kind in ("reverify", "tidy") else done, "total": total, "results": results}
    for name, value in (("ended_at", ended_at), ("stopped_because", because), ("message", message),
                        ("fault_cause", cause if because == "fault" else None)):
        if value is not None:
            out[name] = value
    asked = json.loads(request)
    out.update({name: asked[name] for name in ("what", "column", "level") if name in asked})       # what it calibrates or empties (T-0491)
    if kind == "retrieve":
        printing = dict(db.execute("SELECT i.card_id, i.scryfall_id FROM card_identity i JOIN json_each(?) c ON c.value = i.card_id",
                                   (json.dumps(detail.get("already", []) + detail.get("unavailable", [])),)))
        for name, outcome in (("already", "already_on_tray"), ("unavailable", "unavailable")):
            results += [{"card_id": c, **({"scryfall_id": printing[c]} if printing.get(c) else {}), "outcome": outcome} for c in detail.get(name, ())]
        if ended_at is None and "seconds_left" in detail:
            out["seconds_left"] = detail["seconds_left"]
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


def ended_after(db, m: Machine, seq: int | None) -> tuple[list[dict], int]:
    """The jobs that ended after the `seq`-th, oldest first, and the number of the newest that has ended (jobs end in the order they
    start). None: no jobs, only the number."""
    rows = [] if seq is None else db.execute(f"SELECT {FIELDS} FROM service_job WHERE ended_at IS NOT NULL AND seq > ? ORDER BY seq", (seq,)).fetchall()
    last = db.execute("SELECT COALESCE(MAX(seq), 0) FROM service_job WHERE ended_at IS NOT NULL").fetchone()[0]
    return [_view(db, row, m) for row in rows], last
