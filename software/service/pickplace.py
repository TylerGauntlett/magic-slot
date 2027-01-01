"""Executable model of the pick-and-place state machine in STATE_MACHINE.md (task T-0059).

This is not the service. It is the specification written a second time as code, small enough to read
next to the document, so that the document can be run against the machine twin (`simulation/twin`).
`test_pickplace.py` checks that every transition this model takes is a row of the document's table.

It uses only the signals the real service will have: touch height, vacuum, the camera's reading, motion
errors, whether the firmware is homed, and the tray switches. Twin ground truth is never read here.

It runs on the enclosed machine of ADR-0015 and ADR-0016 (T-0092): feed, retrieved and reject piles on front trays
10, 11 and 12, scratch pockets 2 and 8, and a photo station (position 7, camera below) where the camera reads a
card only with the lights on. Firmware commands are the names of ICD-03 section 1; `test_icd03.py` holds them to it.
What the firmware says back (error text, the touch height in its negative Z) is read through `motion.py` (T-0105).

Numbers tagged [assumed] are placeholders owned by other tasks (lanes/qa/thresholds.md, B-002 bench).
"""
from __future__ import annotations

import contextlib
import functools
import json
import re
import sqlite3
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "simulation" / "twin"))

import calibration  # noqa: E402  (ICD-03 section 6: the calibration job, T-0226)
import catalog_file  # noqa: E402
import catalog  # noqa: E402  (ICD-05 schema and replay, executed from the ICD's own text)
import motion  # noqa: E402  (ICD-03 sections 2 and 3: error names, Klipper's messages, the floor table)
import params as P  # noqa: E402
import station as station_camera  # noqa: E402  (ICD-06 section 1a: the camera's calibration, T-0295)
import wall  # noqa: E402  (ADR-0027: the wall's columns in the catalog, T-0170)
from twin import MotionError  # noqa: E402

T = P.CARD_THICKNESS_MM
MISMATCH_MM = 0.15             # [assumed: lanes/qa/thresholds.md TH-H1] a height difference beyond this is a mismatch.
                               # ICD-05 section 3.6 states the same number; test_icd05.py holds the two equal
CLEAR_MM = MISMATCH_MM / 2     # [derived: finding T-0430, from TH-H1] a single touch that decides where a card is answers only this
                               # near one of the heights it may find, a quarter card; anything else is touched twice more
SETTLED_MM = 0.12              # [derived: finding T-0430, from TH-H2's 0.030 mm] and the mean of the three only this near; else nobody knows
COPY_MM = 0.10                 # [assumed] T-0403: how much less than a card higher a pocket may read and still prove a second copy of the same card
SEAT_MM = 0.55                 # how far a tray's first touch after it was put back may be off: TH-Y3's 0.5 mm [assumed:
                               # lanes/qa/thresholds.md] and 0.05 for the touches' own scatter; two cards are 0.61.
                               # ICD-05 section 3.8 states the same number; test_icd05.py holds the two equal
FEED_MM = 0.65                 # how far from its kept floor an empty feed tray may read (T-0346): TH-Y3's 0.5 mm [assumed] and
                               # MISMATCH_MM for the touch and the calibrated floor. Within it only a grip tells a card
                               # from the tray, so more than SEAT_MM costs nothing. ICD-05 3.8 states the same number
FEED_EMPTY = ("The feed tray looks empty. If a card is still lying on it, the machine could not pick it up: "
              "straighten it or feed it later, and start again.")


def in_mouth_mm(tray: bool = False) -> float:
    """Above this touch height (mm over the pocket's own floor) the head stopped on something lodged in the mouth, not
    on a stack: halfway between a full pocket, POCKET_CAPACITY cards [assumed, ICD-05 3.2], and the wall top. A tray's
    pile sits TRAY_FLOOR_RISE_MM higher [assumed, finding T-0065; ICD-01 section 2 says the same since T-0094], so its mouth is that much
    nearer and its threshold half that much lower (T-0092 finding: one figure for both failed at the 6.0 mm ICD-01 had then)."""
    mouth = P.POCKET_MOUTH_MM - (P.TRAY_FLOOR_RISE_MM if tray else 0.0)
    return (P.POCKET_CAPACITY * T + mouth) / 2


IN_MOUTH_MM = in_mouth_mm()    # 34.15 mm for a storage pocket [derived: (30.5 + 37.8) / 2, params.py]; 33.25 mm for a tray at 1.8 mm rise
PICK_ATTEMPTS = 3              # [assumed] one pick plus two retries, as the reference controller
RESOLVE_DEPTH = 3              # [assumed] how many times a double pick is chased before the pockets stay suspect


# What the camera said of a card before a person said which card it is (ICD-05 3.4, T-0446), in the columns of `card_option`.
# MISNAMED is what it named first; MISREAD adds every other printing it took the card for. Only a card a person answered for has rows.
_SAID = ("i.source = 'vision' AND i.scryfall_id IS NOT NULL AND i.seq < "
         "(SELECT MAX(u.seq) FROM ident_log u WHERE u.card_id = i.card_id AND u.source = 'user')")
MISNAMED = f"(SELECT i.card_id, i.scryfall_id, 0 AS rank FROM ident_log i WHERE {_SAID})"
MISREAD = (f"(SELECT i.card_id, i.scryfall_id, 0 AS rank FROM ident_log i WHERE {_SAID} UNION ALL "
           f"SELECT i.card_id, c.scryfall_id, c.rank FROM ident_log i JOIN ident_candidate c ON c.ident_seq = i.seq WHERE {_SAID})")


def assign(cost: list[list]) -> list[int]:
    """Minimum-cost assignment of every row to a different column (rows <= columns); `None` is forbidden. Returns the
    column of each row. The Hungarian method with potentials, O(rows^2 x columns): a pocket holds at most 100 cards
    (ICD-05 3.2), standard library only (the service runs on the Pi; T-0280)."""
    n, m = len(cost), len(cost[0]) if cost else 0
    big = 1 + 2 * sum(max((abs(w) for w in row if w is not None), default=0) for row in cost)   # dearer than any whole assignment
    a = [[big if w is None else w for w in row] for row in cost]
    u, v, p, way = [0] * (n + 1), [0] * (m + 1), [0] * (m + 1), [0] * (m + 1)
    for i in range(1, n + 1):
        p[0], j0 = i, 0
        minv, used = [float("inf")] * (m + 1), [False] * (m + 1)
        while True:
            used[j0], i0, delta, j1 = True, p[j0], float("inf"), 0
            for j in range(1, m + 1):
                if not used[j]:
                    cur = a[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j], way[j] = cur, j0
                    if minv[j] < delta:
                        delta, j1 = minv[j], j
            for j in range(m + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while j0:
            j1 = way[j0]
            p[j0], j0 = p[j1], j1
    out = [0] * n
    for j in range(1, m + 1):
        if p[j]:
            out[p[j] - 1] = j - 1
    if any(cost[i][out[i]] is None for i in range(n)):
        raise ValueError("no assignment avoids a forbidden pair")
    return out
RECOVER_TRIES = 3              # [assumed] motion errors in a row, counting the one that started recovery, before FAULT (T-0141, T-0149)
SAVED_MM = 0.0005              # T-0323: a saved offset or level nearer than this to the record is the same: both are sent to 0.001 mm
CAL_TRIES = 2                  # [assumed] T-0390: whole calibrations the service begins by itself, per job, before it waits for a person
HOME_EVERY = 100               # [assumed] cards moved between two `HOME`s (T-0489); 100 since T-0569: finding T-0520, "Read together". B-002 step 58 and B-007 step 4.3 settle it
CHECK_TRIES = 2                # [assumed] T-0265: column checks in a row whose calibration stopped before the service stops starting one by itself
RESTART_POLL_S = 1.0           # [assumed] T-0184: how often the firmware state is read after `firmware_restart`
RESTART_POLLS = 120            # T-0349: reads before giving up on one start. Klipper looks for its board for 90 s before it says there is none [measured: CI job 158660945731, 91.4 s at most]
RESTART_SEEN_POLLS = 10        # T-0349: reads for which an unchanged answer may still be the old one: 1.4 s at most in CI job 158660945731, times seven [assumed: enough on a Pi]

# State the service keeps across restarts. Defined in ICD-05 since T-0075, so these statements find the tables
# already there; test_icd05.py fails if this copy differs from the ICD.
SERVICE_DDL = """
CREATE TABLE IF NOT EXISTS service_pocket_height (
  pocket_id  INTEGER PRIMARY KEY REFERENCES pocket (pocket_id),
  height_mm  REAL NOT NULL,                 -- last touch, adjusted for the service's own moves since
  ts         TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS service_inflight (  -- at most one row: the card cycle in progress
  one         INTEGER PRIMARY KEY CHECK (one = 1),
  phase       TEXT NOT NULL CHECK (phase IN ('picking','carrying','jammed','loose')),
  kind        TEXT NOT NULL CHECK (kind IN ('intake','transfer','reverify','resolve')),
  card_id     INTEGER,                      -- NULL = the card on the cup has no catalog row yet
  src         INTEGER NOT NULL,             -- pocket it was picked from
  dst         INTEGER,                      -- NULL until decided (intake decides after the photo)
  origin      INTEGER,                      -- re-verify: the pocket being verified
  reason      TEXT,
  job_id      TEXT,
  scryfall_id TEXT,                         -- set once photographed
  confidence  REAL,
  candidates  TEXT,                         -- ICD-06 'name_only': JSON list of printing ids, best first; NULL otherwise
  read_reason TEXT,                         -- ICD-06's `reason` for that reading, as `ident_log.reason` keeps it (T-0383)
  photo       TEXT,                         -- its picture's file in `photos/`, if one was kept (3.14, T-0454)
  src_h0      REAL,                         -- source height at the touch before the pick
  dst_h       REAL,                         -- a tray destination: its touch with the card on the cup, just before the release (T-0347)
  at_pocket   INTEGER,                      -- phase 'jammed': the pocket with a card in its mouth
  ts          TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS service_reverify (  -- at most one row: a re-verify that has not reached its floor (T-0291)
  one        INTEGER PRIMARY KEY CHECK (one = 1),
  pocket_id  INTEGER NOT NULL,              -- the pocket being verified
  hold       INTEGER NOT NULL,              -- where its cards are set down
  spare      INTEGER NOT NULL,              -- where a resolve puts a second card
  job_id     TEXT,
  ts         TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS service_reverify_start (  -- at most one row: how the last re-verify began, until its floor, so that a stopped one can go on (T-0306)
  one        INTEGER PRIMARY KEY CHECK (one = 1),
  pocket_id  INTEGER NOT NULL,
  hold       INTEGER NOT NULL,
  spare      INTEGER NOT NULL,
  cards      TEXT NOT NULL,                 -- JSON: the pocket's cards when it began, bottom first
  moves_seq  INTEGER                        -- the newest move_log row when it stopped; NULL: it has not stopped
);
CREATE TABLE IF NOT EXISTS service_reverify_read (  -- its readings so far, in the order the camera made them (T-0306)
  seq         INTEGER PRIMARY KEY,
  card_id     INTEGER NOT NULL,             -- the card it was placed as, one reading at a time (3.4)
  step        TEXT NOT NULL CHECK (step IN ('pocket','missing','suspect','new')),
  scryfall_id TEXT,                         -- NULL: read as `none`; kept for its place among the others (T-0499)
  confidence  REAL,
  candidates  TEXT,                         -- as in service_inflight: NULL for an `exact` reading
  read_reason TEXT,                         -- ICD-06's `reason` for that reading, as `ident_log.reason` keeps it (T-0383)
  photo       TEXT,                         -- its picture's file in `photos/`, if one was kept (3.14, T-0454)
  lay_on      INTEGER NOT NULL              -- 1: the upper card of a double, seen when the pair was sorted out: it lay on the card read before it
);
CREATE TABLE IF NOT EXISTS service_tray_look (  -- a row per tray that was out with catalogued cards on it: retrieved (T-0342), reject (T-0382)
  pocket_id  INTEGER PRIMARY KEY,
  height_mm  REAL,                          -- the pile's stored height before it came out; NULL: none was stored
  ts         TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS service_pocket_cal (  -- the calibration job's record, one row per grid position (3.11)
  pocket_id  INTEGER PRIMARY KEY,           -- ICD-01 position: a pocket, or the photo station (no `pocket` row)
  dx         REAL,                          -- sent with SET_POCKET_OFFSET, mm
  dy         REAL,
  top_z      REAL,                          -- wall top beside it, Z_motion
  floor_z    REAL,                          -- the floor kept, Z_motion, by the rule of 3.11 (touched empty; else held, or moved with a reseated bin; else the land less the drawn depth); NULL: the drawing's
  floor_top_z REAL,                         -- the land floor_z was set against (3.11 rule 2 compares with it, not with top_z); NULL: top_z
  ts         TEXT NOT NULL,
  job_id     TEXT
);
CREATE TABLE IF NOT EXISTS service_level_cal (   -- SET_LEVEL_OFFSET as last sent (3.11)
  level      INTEGER PRIMARY KEY,
  dz         REAL NOT NULL,
  ts         TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS service_cup_cal (     -- the cup's effective radius at the reference height (3.11)
  one        INTEGER PRIMARY KEY CHECK (one = 1),
  r_eff      REAL NOT NULL,
  ts         TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS service_track_cal (   -- at most one row: whether the wall's calibration still stands (3.11, T-0390)
  one        INTEGER PRIMARY KEY CHECK (one = 1),
  slips      INTEGER,                       -- the firmware's track_slips the calibration goes by; NULL: never read
  lost_at    TEXT,                          -- since when every pocket's calibration counts as lost; NULL: it stands
  cause      TEXT CHECK (cause IN ('track_stalled','track_not_found')),
  CHECK ((lost_at IS NULL) = (cause IS NULL))
);
CREATE TABLE IF NOT EXISTS service_station_cal ( -- at most one row: the camera's station calibration (3.12, T-0295)
  one        INTEGER PRIMARY KEY CHECK (one = 1),
  file       TEXT NOT NULL,                 -- ICD-06 section 1a's record, a file name in the service's data folder
  sha256     TEXT NOT NULL,                 -- of that file
  settings   TEXT NOT NULL,                 -- JSON: what it was taken with, compared before each use
  stale      TEXT CHECK (stale IN ('picture_size')),   -- why it may not be used again; NULL: it may
  ts         TEXT NOT NULL,
  job_id     TEXT
);
CREATE TABLE IF NOT EXISTS service_photo (  -- the photo kept of a card, one at most (3.14, T-0454)
  card_id    INTEGER PRIMARY KEY REFERENCES card (card_id),
  file       TEXT NOT NULL,                 -- its name in `photos/`, never used again for another picture
  ts         TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS service_settings (  -- at most one row: what a person set for the machine screen (3.15, T-0454)
  one        INTEGER PRIMARY KEY CHECK (one = 1),
  screen_dim_after_s INTEGER NOT NULL,
  ts         TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS service_job (         -- one row per job, running or ended (3.13, T-0352)
  seq             INTEGER PRIMARY KEY AUTOINCREMENT,
  job_id          TEXT NOT NULL UNIQUE,     -- what every log's job_id holds for this job
  kind            TEXT NOT NULL CHECK (kind IN ('intake','retrieve','calibrate','add_column','check_columns','empty_column','reverify','tidy')),
  request         TEXT NOT NULL,            -- JSON: ICD-04's JobRequest, as asked
  state           TEXT NOT NULL CHECK (state IN ('running','waiting_for_person','finished','cancelled','failed')),
  started_at      TEXT NOT NULL,
  ended_at        TEXT,                     -- NULL while it runs or waits
  done            INTEGER NOT NULL DEFAULT 0,   -- steps done, for the kinds whose results are not counted from the logs
  total           INTEGER,
  stopped_because TEXT,                     -- ICD-04 section 2d
  fault_cause     TEXT,                     -- while it waits: the fault it waits in, so a restart can say so
  message         TEXT,
  detail          TEXT,                     -- JSON, a retrieval's: what no log has of it (T-0360)
  CHECK ((ended_at IS NULL) = (state IN ('running','waiting_for_person')))
);
CREATE UNIQUE INDEX IF NOT EXISTS service_job_open ON service_job (ended_at IS NULL) WHERE ended_at IS NULL;
CREATE INDEX IF NOT EXISTS move_log_job ON move_log (job_id) WHERE job_id IS NOT NULL;
"""

ASKS = {"JAMMED": "jam", "LOOSE": "loose_card", "FAULT": "fault", "TRAY_HELD": "tray_open"}       # the states that ask a person: ICD-04 2b's kinds
SEEN: set[tuple[str, str, str]] = set()     # every transition any Machine has taken in this process


def reading(answer) -> tuple[str | None, float | None, str | None]:
    """What the station's ICD-06 call said, as (printing, confidence, candidates). `answer` is ICD-06's record: a dict
    with `outcome`, `id`, `confidence` and `candidates`, or `software/recognition`'s `Result` (`card_id`, `outcome`,
    `candidates`; finding T-0073: bare ids, best first, the best guess included). The twin's oracle answers with a
    bare printing id (`exact`) or None (`none`). `candidates` is a JSON list for `name_only` and None otherwise, the
    form `service_inflight` keeps it in (T-0085)."""
    if answer is None or isinstance(answer, str):
        return answer, (1.0 if answer else None), None
    get = answer.get if isinstance(answer, dict) else lambda k, d=None: getattr(answer, k, d)
    outcome = get("outcome")
    printing = get("id") if isinstance(answer, dict) else get("card_id")
    if outcome == "none" or not printing:
        return None, None, None
    confidence = get("confidence")
    if outcome != "name_only":
        return printing, confidence, None
    ids = [c["id"] if isinstance(c, dict) else c for c in (get("candidates") or [])]   # ICD-06 says objects, the code ids
    ids = [printing] + [c for c in dict.fromkeys(ids) if c != printing]                # best guess first, no repeats
    return printing, confidence, json.dumps(ids)


def reading_reason(answer) -> str | None:
    """Why ICD-06's answer is or is not trusted, in recognition's own words (`reason`), for `ident_log` (T-0383). None from the
    twin's oracle. `catalog_read.why` words it for a person."""
    if answer is None or isinstance(answer, str):
        return None
    return (answer.get("reason") if isinstance(answer, dict) else getattr(answer, "reason", None)) or None


NOT_PHOTOGRAPHED = "not photographed"     # `ident_log.reason` of a card that went to the reject tray without a picture (T-0383)


class Stop(Exception):
    """A card cycle ended without the planned move. `kind`: input_empty, floor, empty, suspect, tray_open,
    jam_at_source, missed, jam, loose, fault, busy; `column` (a pocket whose column is absent or uncalibrated);
    `no_card_data` (a card would be read and the service has no recognition index, T-0324);
    `camera_uncalibrated` (the same without a usable calibration, T-0295); `wall_uncalibrated` (the track motor stalled, and
    the service could not calibrate the wall again by itself, T-0390); `tray_not_empty`; `tray_unsettled` (a move to or
    from the retrieved tray while a person is asked what they took from it, T-0342: ICD-04's `needs_attention`);
    `cancelled` (a person cancelled the job between two cards or pockets, `Machine.checkpoint`; nothing is in flight, T-0352);
    `stopped` (Stop now was pressed after a person had answered a fault: the answer is void, T-0359);
    `cover_open` (the cover loop: in `IDLE`, or a prompt's own state, the request is refused until it closes, ICD-04's `409
    cover_open`; in `COVER` the job is paused until a person answers, `cover_answered`; section 12, T-0298).
    (`wall_unknown` is gone: `check_columns` counts first since T-0242.) After `fault` the state says what next: `IDLE` re-plan, `FAULT`
    a person must look at the machine (`fault_cleared`), `JAMMED` or `LOOSE` as for a jam or a loose card.
    `tray_held`: the tray the card on the cup is to be set down on is out; in `TRAY_HELD` until it is in (`tray_closed`, T-0377).
    `message`: words for the person when the kind alone claims too much (`FEED_EMPTY`, T-0346; ICD-04 2d)."""

    def __init__(self, kind: str, pocket: int | None = None, message: str | None = None):
        super().__init__(f"{kind}" + (f" at pocket {pocket}" if pocket is not None else ""))
        self.kind, self.pocket, self.message = kind, pocket, message


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def passes_cancel_on(method):
    """A public entry point. If a call inside it was cancelled (`motion.Cancelled`), the state machine has already
    stopped in `FAULT` (`cancelled`) with the journal kept; the cancellation then goes on to the caller as the
    `asyncio.CancelledError` it was, so the task that was cancelled ends as cancelled (T-0156, judgment call)."""
    @functools.wraps(method)
    def entry(self, *args, **kwargs):
        try:
            return method(self, *args, **kwargs)
        finally:
            self._pass_cancel()
    return entry


def closes_stopped_reverify(method):
    """A person's answer, or start-up, that can finish the cycle a re-verify stopped in: afterwards the stopped job's
    `hold` and `spare` are doubted (`Machine._close_stopped_reverify`, T-0291), after any mark the answer itself cleared."""
    @functools.wraps(method)
    def entry(self, *args, **kwargs):
        try:
            return method(self, *args, **kwargs)
        finally:
            self._close_stopped_reverify()
    return entry


def resumable(db) -> tuple[int, int, int] | None:
    """A re-verify that stopped before its floor and can go on: its pocket, hold and spare (T-0306). None if there is none, or
    if what its readings say about those three may no longer hold: a card was moved in or out of one of them since, one is off the wall,
    or the hold or the spare is doubted for another reason than the stop. Reads only: any thread."""
    row = db.execute("SELECT pocket_id, hold, spare, moves_seq FROM service_reverify_start WHERE moves_seq IS NOT NULL "
                     "AND NOT EXISTS (SELECT 1 FROM service_reverify) AND NOT EXISTS (SELECT 1 FROM service_inflight)").fetchone()
    if row is None:
        return None
    three, seq = row[:3], row[3]
    if db.execute("SELECT 1 FROM move_log WHERE seq > ? AND (from_pocket IN (?, ?, ?) OR to_pocket IN (?, ?, ?)) LIMIT 1",
                  (seq, *three, *three)).fetchone():
        return None
    state = {p: (s, c) for p, s, c in db.execute("SELECT pocket_id, state, cause FROM pocket_state WHERE pocket_id IN (?, ?, ?)", three)}
    if state[three[0]][0] not in ("ok", "suspect") or any(
            state[p][0] != "ok" and state[p] != ("suspect", "reverify_stopped") for p in three[1:]):
        return None
    return three


def a_job(method):
    """A job, or one cycle of one: while it runs, the cover loop opening is *unasked* (section 12; `Machine.job`)."""
    @functools.wraps(method)
    def entry(self, *args, **kwargs):
        with self.job():
            return method(self, *args, **kwargs)
    return entry


class CountLost(MotionError):
    """The firmware has no count (`_CC.wall_columns` 0) while a card is on the cup, read just before a move to a pocket
    beyond the starter (T-0242). Only a firmware restart or the cover loop opening zeroes it. Nothing is sent. A restart
    stops the pump and the card falls: the vacuum reads lost and recovery (`count_lost`) homes, counts and looks for the
    card. The cover loop opening leaves the pump on (ICD-03 section 4) and the card held: `_deliver` catches this, sets
    the card down in the starter, counts and carries it on (`count_lost_held`, T-0281). Never a `RELEASE` of a card the
    vacuum switch says is still held."""

    def __init__(self, pocket: int):
        super().__init__(None, f"no count from the firmware before GOTO_POCKET {pocket} with a card on the cup: it "
                               "restarted, or the cover loop opened")
        self.pocket = pocket


class CalibrationLost(Exception):
    """The `HOME` before a pick found that the track motor had stalled (T-0390): nothing is gripped, the cycle starts over."""


class WallUncounted(Exception):
    """Recovery needed the wall's count and could not have it (the firmware found no count, a count the service cannot use, or a
    journal pocket in a column no longer usable): `FAULT` (`wall_count`), journal kept (T-0233)."""


class Machine:
    def __init__(self, twin, db=None, calibrate=None, station=None, announce=None, pause=None):
        self.twin = motion.Link(twin, self._track_looked)        # no answer to a command is a LinkError, never a raw exception (T-0149)
        self.db = db or catalog.new_db(twin.pockets.values())
        self.db.executescript(SERVICE_DDL)
        self._migrate()
        role = lambda r: [p.pocket_id for p in twin.pockets.values() if p.role == r]
        self.input, self.output, self.reject = role("input")[0], role("output")[0], role("reject")[0]
        self.scratch = role("scratch")
        self.trays = {self.input, self.output, self.reject}      # ADR-0015 addendum 2: three front trays
        self._pulls_seen: dict[int, int] = {}                    # tray -> how often it had come out when last asked (`_tray_now`)
        self.trays_open: set[int] = set()                        # trays whose seated switch reads open (ICD-02, read by the Pi)
        self.not_opened: set[int] = set()                        # trays not seen open since the service started (`_stands`)
        self.hook = lambda name: None                            # tests interrupt a cycle here (power cut, drop)
        self.floors = motion.FloorTable(twin.pockets.values(), self.trays)   # ICD-03 section 2: Z to height above the floor
        self.must_home = False                                   # a probe error or a not-homed refusal: HOME before anything moves
        self.home_due = False                                    # a job began and nothing has homed since: HOME before its first card (`jobs.py`, T-0489)
        self.moved = 0                                           # cards picked since the last HOME (HOME_EVERY)
        self.fault_message: str | None = None                    # in FAULT `shutdown`: Klipper's words for it; `wall_count`: `wall_error` (ICD-04 `fault_message`, T-0349)
        self.fault: str | None = None                            # in FAULT: why (switch_failed, home_failed, recovery_failed, link_lost, sensor_failed, cancelled, shutdown, stopped, wall_count)
        self.stopping = False                                    # a person pressed Stop now (`stop`) and has not yet answered the fault
        self.stops, self._stop_lock = 0, threading.Lock()        # how often it was pressed: an answer given before a press is void (T-0359)
        # What JAMMED, LOOSE or FAULT asks of a person, from entering it to leaving it, for `attention.py` (T-0359).
        self.prompt: dict | None = None
        self.over_tray: dict | None = None                       # in TRAY_HELD: the cycle whose card is held over an open tray (T-0377)
        self.sensor: str | None = None                           # the read that ended in FAULT `sensor_failed`
        # Between state reads after a restart, start-up's included. The twin's restart charges its own time, so nothing by
        # default; on a real machine it must be `time.sleep`, or the service gives up at once (T-0349; T-0353 passes it).
        self.pause = pause or (lambda seconds: None)
        self.firmware_started = True                              # it read `ready` since its last restart (`motion.next_restart`, T-0381)
        self.resolve_base: float | None = None                   # height of a `resolve`'s source before the cards in doubt came (T-0403)
        self.cancel: BaseException | None = None                 # a cancellation caught on the way to FAULT, raised again to the caller
        self.state, self.trace = "BOOT", []
        self.retries = 0
        self.reads: list[dict] | None = None                    # not None: a re-verify is under way. Its readings are in `service_reverify_read`
                                                                 # (T-0306) and are loaded at its floor, to be matched as a whole (T-0280)
        self.held: list[int] = []                                # a resumed one's hold and spare, those with cards: touched before it goes on
        self._drawn_floors()
        self._own_floors()                                       # the floors the calibration record keeps (ICD-05 3.11) replace the drawing's
        # The wall (ADR-0027, T-0170; section 11). `calibrate(pockets)` is the calibration job (`calibration.py`,
        # T-0226) on the pocket ids whose X, Y and floor must be measured again; a test may hand in its own.
        self.calibrate = calibrate or self._calibrate
        # The camera (`station.Station`, T-0295). None: the twin's oracle (`visible_printing`) answers for it and needs no
        # calibration; for tests and simulation only. The service on the Pi always has one.
        self.station = station
        if station is not None:
            station.attach(self.db, self._station_level_dz, self._station_offset)
            self._name_printings()
            self._sweep_photos()
        self.calibration_error: str | None = None                # the last job's stop: the pocket and why (ICD-04: open)
        self.calibration_resent: dict | None = None              # the last time the firmware's saved calibration was not the record's: what was sent again (T-0323)
        self.slips_seen: int | None = None                       # `track_slips` at the last `HOME` (T-0390)
        self.cal_tries = 0                                       # whole calibrations begun by the service itself (CAL_TRIES)
        self.own_job = False                                     # the job that runs was begun by the service (`jobs.py`)
        self._in_cycle = False                                   # such a one runs inside another job: its pockets are not that job's progress
        self.check_stops = 0                                     # column checks in a row whose calibration stopped (CHECK_TRIES)
        self.wall_known = False                                  # counted since start, the cover loop closing, or a fault
        self.wall_travel: float | None = None                    # MEASURE_WALL's last travel, mm
        self.wall_notice: dict | None = None                     # what the last count changed, for the app (ICD-04 `wall`)
        self.wall_error: str | None = None                       # FAULT `wall_count`: the plain message
        self._job_id = None                                      # the job a count made inside a cycle or a check is logged under (T-0281)
        # The cover loop (section 12, T-0298). In memory only: a restart reads the loop again and starts from the journal.
        self.opened_at: str | None = None                        # when the loop was last seen to open; ICD-04 `covers.opened_at`
        self.cover_item: dict | None = None                      # in COVER, under a job: the open `cover_open` item (ICD-04 2b)
        self.cover_event = False                                 # the loop opened under a command, unasked: COVER before anything more
        self.touched: set[int] | None = None                     # the touches owed after an unasked opening: pockets done; None: none owed
        self.parked = False                                      # "Add a column" or "Empty a column" sent the person to the end cap: an opening is asked
        self.taking_off: int | None = None                       # the emptied column they were told to take off, until its job ends (T-0361)
        self.checks_ended = 0                                    # column checks that touched every pocket they had to (`jobs.py`)
        self.parked_at: str | None = None                        # since when, while `parked` (T-0359)
        # The retrieved and the reject tray after they were out (T-0342, T-0382), each by its pocket. In memory only: a restart
        # looks at the tray again (`service_tray_look`).
        self.tray_items: dict[int, dict] = {}                    # the open `retrieved_tray_not_empty`, `reject_tray_not_empty` items (ICD-04 2b)
        self.tray_checking: dict[int, dict] = {}                 # such an item while `took_all` is being checked: still open (T-0359)
        self.looking: int | None = None                          # the tray `look_at_tray` is moving at, for `/status`
        self.freed: int | None = None                            # the tray whose cleared jam is being checked: not a doubt to list yet
        self.deck_of = lambda job_id, card_id: None              # the deck a delivered card is for: `jobs.deck_of` under a job runner
        # Called between two cards or two pockets of a long job with how far it is (`done`, `total`); the job runner
        # (`jobs.py`) puts its own here, which raises `Stop("cancelled")` when a person asked for that (ICD-04 `/cancel`).
        self.checkpoint = lambda done, total: None
        # Asked before the service checks a column by itself: true if the job runner will do it as a job of its own (T-0359).
        self.own_check = lambda: False
        self._jobs, self._job_cycles = 0, 0                      # jobs running, one inside another; cycles the outermost has begun
        if announce is not None:                                 # start-up moves for a minute or more and may stop in FAULT:
            announce(self)                                       # `/status` and Stop now need the machine before it ends (T-0341)
        try:
            self._startup()
            self._close_stopped_reverify()                       # a re-verify the power cut stopped (T-0291)
        finally:
            self._pass_cancel()

    # ---- bookkeeping -----------------------------------------------------------------------------

    def _go(self, state: str, signal: str) -> None:
        step = (self.state, signal, state)
        self.trace.append(step)
        SEEN.add(step)
        if state in ASKS and signal != "cover_opened_asked":     # before the state: whoever reads the state finds the prompt
            self.prompt = self._ask(state)
        self.state = state
        if state not in ASKS:
            self.prompt = None
        if state != "TRAY_HELD":
            self.over_tray = None

    def _ask(self, state: str) -> dict:
        """The facts of a prompt as the machine stops for it (ICD-04 2b; T-0359). `key` names it: a jam or a loose card by the
        cycle it happened in, which the journal keeps, so it is the same after a restart; a fault by the moment, and so a tray
        a card is held over, because it may come out again under the same card (T-0377)."""
        j, at = self._inflight() or {}, now()
        return {"kind": ASKS[state], "key": at if state in ("FAULT", "TRAY_HELD") else j.get("ts", at), "opened_at": at,
                "job_id": self._job_id or j.get("job_id"), "card": j.get("card_id"), "at_pocket": j.get("at_pocket"),
                "over": j.get("dst") or j.get("src"), "to": j.get("dst"), "cause": self.fault if state == "FAULT" else None,
                "sensor": self.sensor if state == "FAULT" and self.fault == "sensor_failed" else None,
                "message": self.fault_message if state == "FAULT" else None}

    @property
    def suspect(self) -> set[int]:
        return {r[0] for r in self.db.execute("SELECT pocket_id FROM pocket_state WHERE state = 'suspect'")}

    def _mark(self, pocket: int | None, cause: str, job_id=None) -> None:
        if pocket is None or pocket in self.suspect:
            return
        with self.db:
            self.db.execute("INSERT INTO pocket_check_log (ts, pocket_id, event, cause, job_id) VALUES (?, ?, 'suspect', ?, ?)",
                            (now(), pocket, cause, job_id))

    def _verify(self, pocket: int, cause: str) -> None:
        if pocket in self.suspect:
            with self.db:
                self.db.execute("INSERT INTO pocket_check_log (ts, pocket_id, event, cause) VALUES (?, ?, 'verified', ?)",
                                (now(), pocket, cause))

    def _count(self, pocket: int) -> int:
        return self.db.execute("SELECT COUNT(*) FROM placement WHERE pocket_id = ?", (pocket,)).fetchone()[0]

    def _top(self, pocket: int) -> int | None:
        row = self.db.execute("SELECT card_id FROM placement WHERE pocket_id = ? ORDER BY position DESC LIMIT 1", (pocket,)).fetchone()
        return row and row[0]

    def expected(self, pocket: int) -> float | None:
        """Height the next empty-cup touch should read: the last touch adjusted for our own moves; for a
        pocket never touched, the catalog's count; for a tray pocket just closed, nothing."""
        height = self._stored(pocket)
        if height is not None:
            return height
        return None if pocket == self.input else self._count(pocket) * T

    def _new_seat(self, pocket: int) -> bool:
        """A catalogued tray with no stored height: nothing has touched it since it was put back, so its floor may lie up
        to SEAT_MM from the one kept (ICD-05 3.8). Its first touch becomes the baseline (`_pick`, `_settle_seat`)."""
        return pocket in self.trays and pocket != self.input and self._stored(pocket) is None

    def _stored(self, pocket: int) -> float | None:
        row = self.db.execute("SELECT height_mm FROM service_pocket_height WHERE pocket_id = ?", (pocket,)).fetchone()
        return row and row[0]

    def _set_height(self, pocket: int, height: float | None) -> None:
        if height is None:
            self.db.execute("DELETE FROM service_pocket_height WHERE pocket_id = ?", (pocket,))
        else:
            self.db.execute("INSERT OR REPLACE INTO service_pocket_height VALUES (?, ?, ?)", (pocket, height, now()))
        self.db.commit()

    def _journal(self, **fields) -> None:
        with self.db:
            if self.db.execute("SELECT 1 FROM service_inflight").fetchone():
                sets = ", ".join(f"{k} = ?" for k in fields)
                self.db.execute(f"UPDATE service_inflight SET {sets}", tuple(fields.values()))
            else:
                fields = {"one": 1, "ts": now(), **fields}
                self.db.execute(f"INSERT INTO service_inflight ({', '.join(fields)}) VALUES ({', '.join('?' * len(fields))})",
                                tuple(fields.values()))

    def _inflight(self) -> dict | None:
        cur = self.db.execute("SELECT * FROM service_inflight")
        row = cur.fetchone()
        return row and dict(zip([d[0] for d in cur.description], row))

    def _last_receiver(self, pocket: int) -> int | None:
        """The pocket that received the last card taken from `pocket` (ICD-05 3.6, height_mismatch)."""
        if pocket == self.input:
            row = self.db.execute("SELECT to_pocket FROM move_log WHERE kind = 'intake' ORDER BY seq DESC LIMIT 1").fetchone()
        else:
            row = self.db.execute("SELECT to_pocket FROM move_log WHERE from_pocket = ? AND to_pocket IS NOT NULL "
                                  "ORDER BY seq DESC LIMIT 1", (pocket,)).fetchone()
        return row and row[0]

    # ---- touch -----------------------------------------------------------------------------------

    def _touch(self, pocket: int, carrying: int) -> tuple[str, float, int]:
        """Lower onto a pocket and classify what the switch found: mouth, floor, match, mismatch, unknown.
        Returns (class, measured, difference in whole cards). A mismatch must repeat on a second touch before it
        stands. An empty-cup touch re-baselines the stored height."""
        known = self.expected(pocket)
        for sample in (1, 2):
            measured = self._read_touch(pocket)                   # a second TOUCH with the head down backs off 3 mm itself
            if measured > self._mouth(pocket):
                return "mouth", measured, 0
            want = None if known is None else known + carrying * T
            if want is None or abs(measured - want) <= MISMATCH_MM or sample == 2:
                break
        if carrying == 0:                                         # a place is stored with its move row, in one transaction
            self._set_height(pocket, measured)
        if carrying == 0 and measured < T / 2:
            return "floor", measured, 0 if known is None else round((measured - known) / T)
        if want is None:
            return "unknown", measured, 0
        if abs(measured - want) > MISMATCH_MM:
            return "mismatch", measured, round((measured - want) / T)
        return "match", measured, 0

    def _mouth(self, pocket: int) -> float:
        return in_mouth_mm(pocket in self.trays)

    def _read_touch(self, pocket: int) -> float:
        """`TOUCH` (never with `EXPECT` yet: the twin does not model it, T-0140, and its fast approach is unguarded
        against a lodged card, T-0137), then the trip height from `_CC.touch_z` (the twin's `last_probe_z`), in
        ICD-03's Z with zero at the top, turned into mm above this pocket's floor by the service's floor table."""
        self.twin.touch()
        return self.floors.height(pocket, self.twin.last_probe_z)

    def _probe(self, pocket: int) -> float:
        """Recovery: an empty-cup touch that only measures."""
        self._ready()
        self._to_pocket(pocket)
        measured = self._read_touch(pocket)
        self.twin.lift()
        return measured

    def _probe_between(self, pocket: int, *heights: float) -> tuple[float, int | None]:
        """A probe that decides where a card is (T-0430): the height, and which of `heights` it is. One touch answers within
        CLEAR_MM of one. Else the pocket is touched twice more where the head stands, and the mean of the three answers within
        SETTLED_MM. Else None: nobody knows, and the caller puts the pocket in doubt. A reading in the mouth is returned as it is,
        with None. Nothing is written here, so a motion error in any of the touches starts recovery again as in any probe."""
        def nearest(measured: float, within: float) -> int | None:
            off, i = min((abs(measured - h), i) for i, h in enumerate(heights))
            return i if off <= within else None
        self._ready()
        self._to_pocket(pocket)
        touches = [self._read_touch(pocket)]
        which = nearest(touches[0], CLEAR_MM)
        while which is None and touches[-1] <= self._mouth(pocket) and len(touches) < 3:
            touches.append(self._read_touch(pocket))
        self.twin.lift()
        if touches[-1] > self._mouth(pocket):
            return touches[-1], None
        measured = sum(touches) / len(touches)
        return measured, nearest(measured, SETTLED_MM) if which is None else which

    # ---- homing -----------------------------------------------------------------------------------

    def _home(self) -> None:
        """`HOME`. A failure is raised as `motion.HomeFailed`, so recovery knows the command, not only the text. No
        answer at all (`motion.LinkError`) is not a failed `HOME`, and neither is the cover refusal: nothing moved and a
        person has a cover off (T-0298). Both are raised as they are."""
        try:
            self.twin.home()
        except (motion.LinkError, motion.HomeFailed):
            raise
        except MotionError as err:
            if motion.classify(err) == motion.COVER_OPEN:
                raise
            raise motion.HomeFailed(err) from err
        self.must_home, self.home_due, self.moved = False, False, 0

    # ---- the track motor's stalls (ICD-03 section 4; STATE_MACHINE.md section 15; T-0390) ---------------------------

    def _track_looked(self, failed: motion.HomeFailed | None) -> None:
        """`motion.Link` calls this when the firmware has, or may have, looked at the track: after every `HOME` and every travel that
        changed level (T-0494, T-0519). `failed`: it did not find the switch. That is kept now, because the firmware counts it only at the next
        `HOME` and the machine may be switched off before; and a `HOME` is owed, whatever the firmware says of itself."""
        if failed is None:
            self._read_slips()
            return
        self.must_home = True
        if failed.command in motion.LOOKS or motion.NO_TRACK_SWITCH in motion.text(failed):
            self._lose_calibration("track_not_found")

    def _read_slips(self) -> None:
        """What the firmware counted of the track's stalls: `track_slips` against the number the calibration goes by.
        Higher: the calibration is lost. Lower (the variables file was lost), or none kept yet: the new number is taken and
        nothing follows from it; a calibration already lost stays lost. `null`: not known, and nothing follows either."""
        slips = self.twin.track_slips
        if slips is None:
            return
        self.slips_seen = slips
        row = self.db.execute("SELECT slips FROM service_track_cal").fetchone()
        kept = row and row[0]
        if kept is not None and slips > kept and self._lose_calibration("track_stalled"):
            return
        if slips != kept:
            self._keep_slips()

    def _keep_slips(self) -> None:
        with self.db:
            self.db.execute("INSERT INTO service_track_cal (one, slips) VALUES (1, ?) ON CONFLICT (one) DO UPDATE SET "
                            "slips = excluded.slips", (self.slips_seen,))

    def _lose_calibration(self, cause: str) -> bool:
        """Every pocket's calibration counts as lost, from now until the whole wall has been calibrated (ICD-05 3.11). False:
        no pocket has one yet, so there is nothing to lose."""
        if not self.db.execute("SELECT 1 FROM service_pocket_cal WHERE dx IS NOT NULL LIMIT 1").fetchone():
            return False
        with self.db:
            self.db.execute("INSERT INTO service_track_cal (one, lost_at, cause) VALUES (1, ?, ?) ON CONFLICT (one) DO UPDATE SET "
                            "cause = COALESCE(cause, excluded.cause), lost_at = COALESCE(lost_at, excluded.lost_at)", (now(), cause))
        return True

    def _calibration_stands(self, began: int | None) -> None:
        """The whole wall is calibrated. It goes by `began`, the number read at the `HOME` it began with. A stall the firmware counted
        since then shifted a part of what was measured: the number is read once more, and the calibration is lost again (T-0519)."""
        with self.db:
            self.db.execute("INSERT INTO service_track_cal (one, slips) VALUES (1, ?1) ON CONFLICT (one) DO UPDATE SET "
                            "slips = COALESCE(?1, slips), lost_at = NULL, cause = NULL", (began,))
        self._read_slips()

    def calibration_lost(self, db=None) -> dict | None:
        """ICD-04 `Wall.calibration_lost`; None while the calibration stands. `waits_for_person`: the service will not begin
        one by itself (any more). Any thread, with `db` its own connection."""
        row = (db or self.db).execute("SELECT lost_at, cause FROM service_track_cal WHERE lost_at IS NOT NULL").fetchone()
        return row and {"since": row[0], "cause": row[1], "waits_for_person": self.cal_tries >= CAL_TRIES}

    def _calibrate_lost(self, job_id) -> None:
        """In `IDLE`, before a card cycle: a lost calibration is made again there and then, as a part of the job, and once more if the
        motor stalled during it. Returns with it done; else raises `Stop`: `wall_uncalibrated` in `IDLE`, or what the state says."""
        while lost := self.calibration_lost():
            if lost["waits_for_person"]:
                break
            self.cal_tries += 1
            self._in_cycle, self.calibration_error = True, None
            try:
                self._calibrate_wall(None, job_id)
            finally:
                self._in_cycle = False
            if self.state != "IDLE":
                raise Stop(self._stopped_kind())
            if self.calibration_error is not None:               # it stopped at a pocket: not tried again under the same card
                break
        if lost is None:
            return
        self._go("IDLE", "refused_calibration")
        raise Stop("wall_uncalibrated")

    def _ready(self) -> None:
        """`HOME` first when the firmware is not homed (`toolhead.homed_axes`: it released the motors after 600 s
        idle, ICD-03 section 4) or the service knows it must (a probe error or a not-homed refusal, T-0109)."""
        if self.must_home or not self.twin.homed:
            self._home()

    @property
    def home_owed(self) -> bool:
        """The next card's cycle begins with a `HOME` that only looks for a stall (`_owe_home`)."""
        return self.home_due or self.moved >= HOME_EVERY

    def _owe_home(self, kind: str) -> None:
        """Nothing on the cup, a card's cycle about to begin: `HOME` is owed before a job's first card and after every HOME_EVERY cards,
        because nothing else notices a stalled track motor while every card still goes in (section 15, T-0489). Any `HOME` in between
        starts the count afresh. Not for the look that finds the feed tray empty: it stays owed, should a card lie there after all. Nor
        between a card and the sorting out of its double (`resolve`), which goes by heights just touched."""
        if kind == "resolve" or not self.home_owed:
            return
        if kind == "intake":
            pile = self.expected(self.input)
            if pile is not None and pile < T / 2:
                return
        self.must_home = True

    # ---- startup, trays ----------------------------------------------------------------------------

    def _no_answer(self, err: motion.LinkError) -> None:
        """A command or a read got no usable answer (T-0149, T-0156): `FAULT` with the cause `motion.fault_cause` names.
        A cancellation is kept so the public entry point can raise it again once the state is consistent."""
        if isinstance(err, motion.Cancelled):
            self.cancel = err.cause
        self.sensor = err.command
        self._fault(motion.fault_cause(err))

    def _pass_cancel(self) -> None:
        cancel, self.cancel = self.cancel, None
        if cancel is not None:
            raise cancel

    def _fault(self, why: str) -> None:
        """Stop and wait for a person to look at the machine itself (`fault_cleared`). Nothing more is sent; a card on
        the cup stays there with the pump on, with no time limit (STATE_MACHINE.md section 7, T-0149); the journal row,
        if any, is kept, so recovery can start again from it.

        A failed `HOME`, a failed count or recovery that kept failing may each have been the firmware shutting down under
        the command (ICD-03 section 3 c: told by the state, not the text), so for those the state is read first, and a
        firmware that is not `ready` gives `shutdown` (or `stopped` after Stop now) instead (T-0184)."""
        if why in ("home_failed", "wall_count", "recovery_failed"):
            try:
                if self._firmware_down():
                    why = self._shutdown_cause()
            except motion.LinkError as err:
                if isinstance(err, motion.Cancelled):
                    self.cancel = err.cause
                why = motion.fault_cause(err)
        self.fault_message = self._fault_words(why)
        self.fault, self.cover_item = why, None
        self._go("FAULT", why)

    def _fault_words(self, why: str) -> str | None:
        """What is known of the fault beyond its cause, for the screen (ICD-04 `Status.fault_message`, T-0349). Klipper that
        cannot be asked gives none: the cause stands."""
        if why == "wall_count":
            return self.wall_error
        if why != "shutdown":
            return None
        try:
            return (self.twin.shutdown_message or "").strip() or None
        except motion.LinkError as err:
            if isinstance(err, motion.Cancelled):
                self.cancel = err.cause
            return None

    # ---- the firmware's shutdown (ICD-03 section 3 c; T-0184) ---------------------------------------------------------

    def _firmware_down(self) -> bool:
        """The firmware state (`/printer/info`, read through the link) is anything but `ready`: `shutdown` or `error`
        (needs `firmware_restart`), or `startup`."""
        ready = self.twin.state == motion.READY
        self.firmware_started = self.firmware_started or ready
        return not ready

    def _shutdown_cause(self) -> str:
        return "stopped" if self.stopping else "shutdown"

    def _firmware(self) -> tuple[str, str]:
        """The firmware's state and Klipper's words for it (`/printer/info`: `state`, `state_message`), belonging together:
        they are two reads here, so the state is read again after the words, in case Klipper restarted between them."""
        state = self.twin.state
        while True:
            words, again = self.twin.shutdown_message or "", self.twin.state
            if again == state:
                return state, words
            state = again

    def _settled(self, old: tuple[str, str] | None = None) -> tuple[str, str]:
        """`_firmware()` once Klipper has finished starting: read every RESTART_POLL_S until it is not `startup`, at most
        RESTART_POLLS times. `old`: what it was when a restart was asked for; the same answer again within
        RESTART_SEEN_POLLS reads is taken for the old one (Moonraker may still serve it, T-0340). Stop now ends the wait."""
        now_ = self._firmware()
        for n in range(RESTART_POLLS):
            if self.stopping or (now_[0] != motion.STARTUP and (now_ != old or n >= RESTART_SEEN_POLLS)):
                break
            self.pause(RESTART_POLL_S)
            now_ = self._firmware()
        return now_

    def _restart(self) -> None:
        """Bring back a firmware that is not `ready` (ICD-03 section 3 c; T-0184, T-0349): wait while it reads `startup`, then
        send what `motion.next_restart` names until it is `ready`. Each reason is acted on once, so at most three requests.
        Raises `motion.NotReady` if it does not get there, or Stop now was pressed meanwhile (it may have found
        no firmware to stop, so nothing moves: T-0359). A restart is a start-up: nothing moves until `HOME` (ICD-03 section 4),
        and Klipper has forgotten the wall's count (section 1 `MEASURE_WALL`, T-0223), so the service forgets it too and
        counts before the next cycle."""
        self.must_home, self.wall_known = True, False
        found = self._firmware()
        last, tried = None, set()
        if found[0] == motion.STARTUP:
            self.firmware_started = False
            found, last = self._settled(), motion.STARTUP
        while found[0] != motion.STARTUP and not self.stopping:
            step = motion.next_restart(*found, last, self.firmware_started)
            if step is None or step[1] in tried:
                break
            last = step[0]
            tried.add(step[1])
            self.firmware_started = False
            if last == "restart":
                self.twin.restart()
            else:
                self.twin.firmware_restart()
            found = self._settled(old=found)
        self.firmware_started = self.firmware_started or found[0] == motion.READY
        if found[0] != motion.READY or self.stopping:
            raise motion.NotReady(found[0])

    @passes_cancel_on
    def stop(self) -> None:
        """Stop now (ICD-04 `POST /stop`): Moonraker's emergency stop (ICD-03 section 3 c), so pump, valve and lights go
        off and a carried card drops. Always accepted. Waiting (`IDLE`, a tray open, a prompt, `FAULT`) it ends in
        `FAULT` (`stopped`) at once; in a cycle or in any recovery, the next command is refused by the stopped firmware
        and recovery ends in `FAULT` (`stopped`) without restarting it (T-0235). `fault_cleared` restarts the firmware, homes and runs recovery from the
        journal, which finds the dropped card as after a power cut (STATE_MACHINE.md section 7).

        In two halves, because a person must not wait for the machine's thread (T-0352): `stop_now` from any thread, then
        `settle_stop` on the machine's own."""
        self.settle_stop(self.stop_now())

    def stop_now(self) -> motion.LinkError | None:
        """The half of `stop` that cuts in: from any thread, at any moment. It touches neither the state nor the catalog.
        Returns the error if the stop got no answer (whether it ran is unknown)."""
        with self._stop_lock:
            self.stops += 1
            self.stopping = True                                 # first: whatever the refused command meets reads it
        try:
            self.twin.emergency_stop()
        except motion.LinkError as err:
            return err
        return None

    def settle_stop(self, err: motion.LinkError | None = None) -> None:
        """The other half, on the machine's thread, once the command that was cut has ended: a machine that was waiting, or
        whose last command had already run, goes to `FAULT` too."""
        if err is not None:
            self._no_answer(err)
            return
        if self.state == "FAULT" and self.fault == "stopped":    # the cut command's own recovery came here already
            return
        if self.state in ("BOOT", "IDLE", "TRAY_OPEN", "TRAY_HELD", "JAMMED", "LOOSE", "COVER", "FAULT"):   # BOOT: waiting for the loop
            self._fault("stopped")

    def _startup(self) -> None:
        """Never raises: whatever the machine is found in, the service comes up in a state a person or a job can act on
        (T-0141). A cycle the restart cannot finish stops in `JAMMED`, `LOOSE` or `FAULT`, as it would have running."""
        catalog.rebuild_placement(self.db)                       # ICD-05 3.3: the log wins
        wall.fill_columns(self.db, self.twin.pockets.values())  # ICD-05 3.2: rows written before T-0170 (nullable then) get their column
        for pocket in (self.output, self.reject):
            self._owe_look(pocket)
        for pocket in self.trays:                                # a tray may have been opened while we were off
            self._set_height(pocket, None)
        self.not_opened = set(self.trays)
        self._begin()

    def _begin(self) -> None:
        """The part of start-up that moves. With the cover loop open it sends nothing and waits in `BOOT`; `cover_closed`
        runs it again (section 12, T-0298)."""
        try:
            waiting = self._cover_reads_open()
        except motion.LinkError as err:                          # as for a `HOME` with no answer: a person is told
            self._no_answer(err)
            return
        if waiting:
            self._go("BOOT", "cover_open_at_start")
            return
        if self._inflight():
            self._go("RECOVER", "journal_found")
            try:
                self._recover(restart=True)                      # a person who restarts the service wants it to carry on
            except Stop:                                         # a jam or a loose card while finishing the cycle: the
                pass                                             # state says so, and there is no caller to tell
            if self.state == "IDLE" and not self.wall_known:     # the wall may have changed while the service was off;
                self.count_wall()                                # recovery counted already if it moved to a pocket
        else:
            try:
                if self._firmware_down():                        # shut down while the service was off (T-0184)
                    if self.stopping:                            # or by Stop now, pressed before start-up moved anything:
                        self._fault("stopped")                   # a person must answer first (T-0352)
                        return
                    self._restart()
                self._home()
            except motion.HomeFailed:
                self._fault("home_failed")
                return
            except motion.LinkError as err:                      # Moonraker did not answer (T-0149), or cancelled (T-0156)
                self._no_answer(err)
                return
            except motion.NotReady:
                self._fault(self._shutdown_cause())
                return
            except MotionError:                                  # the cover refusal: open since the read, or read too late (a
                self._go("BOOT", "cover_open_at_start")          # firmware that was down could not say)
                return
            self._go("WALL", "journal_empty")
            self._count_wall()
            self._check_new()                                    # a column found at start-up is checked at once (T-0226)

    # ---- the wall's columns (ADR-0027 section 6, T-0170; STATE_MACHINE.md section 11) ------------------------------

    @property
    def unusable(self) -> set[int]:
        """Pockets whose column is `absent` or `uncalibrated` (ICD-05 3.10): no cycle of any kind starts there."""
        return {r[0] for r in self.db.execute("SELECT pocket_id FROM pocket_state WHERE state IN ('absent', 'uncalibrated')")}

    def _measure_wall(self, job_id=None) -> None:
        """Homed: `MEASURE_WALL`, the count, and the catalog brought into line (`wall.reconcile`). Changes no state.
        A count the firmware refused or the service cannot use raises `WallUncounted` (the plain message kept in
        `wall_error`); no answer raises the `LinkError` as it is, and so is the refusal of a cover that is off.
        First the firmware's saved calibration is compared with the record (`_restore_calibration`, T-0323): every start
        and every firmware restart comes through here before a cycle begins (`_to_pocket` covers one in mid-job)."""
        self._restore_calibration()
        try:
            travel = self.twin.measure_wall()
            n = wall.columns_from_travel(travel)
            self.wall_notice = wall.reconcile(self.db, n, travel, job_id)
        except motion.LinkError:
            raise
        except (MotionError, wall.WallError) as err:            # the firmware found no count (T-0169), any refusal, or a count it cannot use
            if isinstance(err, MotionError) and motion.classify(err) in (motion.COVER_OPEN, motion.NOT_HOMED):
                self.wall_known = False                          # a cover is off, perhaps opened during the search, or was off
                raise                                            # for a moment since the `HOME`: not a wall it cannot count (T-0298)
            self.wall_error, self.wall_known = motion.text(err), False
            raise WallUncounted(self.wall_error) from err
        self._drawn_floors()                                     # a new column's, until calibrated
        self.wall_travel, self.wall_known, self.wall_error, self.parked = travel, True, None, False

    def _restore_calibration(self) -> None:
        """The firmware's saved offsets and levels (ICD-03 section 2) against the record (ICD-05 3.11; T-0323). What the
        firmware lacks or holds differently is sent again, so a lost variables file never leaves the machine at the drawn
        centres and travel heights. What only the firmware holds (the catalog was lost, not the file) is taken into the
        record, so a later part run does not lower a level it knows nothing of. Moves nothing but a head waiting at a level
        whose height changes. Two status reads when nothing is wrong, and nothing sent.

        Not sent: the pockets of an `absent` column. The firmware refuses them once it has counted, and a column put back
        is calibrated again before it is used. A value the firmware refuses raises `WallUncounted` with a plain message:
        going on would mean the drawn centre, unnoticed."""
        offsets, levels = self.twin.offsets, self.twin.level_dz
        if offsets is None or levels is None:                    # `null`: not known, which is not "nothing stored" (T-0349)
            raise motion.NotServed()
        offsets, levels = dict(offsets), dict(levels)
        rec = self.calibration_record()
        with self.db:
            for p in set(offsets) - set(rec["offsets"]):
                self.db.execute("INSERT INTO service_pocket_cal (pocket_id, dx, dy, ts) VALUES (?, ?, ?, ?) ON CONFLICT "
                                "(pocket_id) DO UPDATE SET dx = excluded.dx, dy = excluded.dy", (p, *offsets[p], now()))
            for level in set(levels) - set(rec["level_dz"]):
                self.db.execute("INSERT INTO service_level_cal (level, dz, ts) VALUES (?, ?, ?)", (level, levels[level], now()))
        absent = {p for c, s in wall.states(self.db).items() if s == "absent" for p in wall.column_pockets(c)}
        lost_levels = {n: dz for n, dz in sorted(rec["level_dz"].items())
                       if n not in levels or abs(levels[n] - dz) > SAVED_MM}
        lost = {p: d for p, d in sorted(rec["offsets"].items()) if p not in absent
                and (p not in offsets or any(abs(a - b) > SAVED_MM for a, b in zip(offsets[p], d)))}
        if not lost and not lost_levels:
            return
        what = ""
        try:
            for level, dz in lost_levels.items():
                what = f"the travel height of level {level}"
                self.twin.set_level_offset(level, dz)
            for p, (dx, dy) in lost.items():
                what = f"the place of pocket {p}"
                self.twin.set_pocket_offset(p, dx, dy)
        except MotionError as err:
            if not (motion.classify(err) or "").startswith("refused:"):
                raise
            self.wall_error, self.wall_known = (f"The controller lost its calibration and would not take back {what} "
                                                f"({motion.text(err)})"), False
            raise WallUncounted(self.wall_error) from err
        self.calibration_resent = {"ts": now(), "levels": list(lost_levels), "pockets": list(lost)}

    def _count_wall(self, job_id=None) -> None:
        """In `WALL`, homed: `_measure_wall`. Ends in `IDLE` (`wall_counted`) or `FAULT` (`wall_count`, or the cause of
        no answer)."""
        try:
            self._measure_wall(job_id)
        except motion.LinkError as err:
            self._no_answer(err)
            return
        except WallUncounted:
            self._fault("wall_count")
            return
        except MotionError as err:                               # a cover came off before or during the count, or since the `HOME`
            self._go("RECOVER", "motion_error")
            self._recover(err=err)
            return
        self._go("IDLE", "wall_counted")

    def _count_kept(self) -> bool:
        """Whether the service's count still stands: it does only while the firmware has one too. `_CC.wall_columns`
        (ICD-03 section 2) reads 0 after any firmware restart and after the cover loop opens, however the service
        learned of it or whether it learned at all: a restart reported as a dropped link, or one while the service sat
        idle (T-0235). Then the service forgets its count. A read with no answer raises the `LinkError` as it is."""
        if self.wall_known and not self.twin.wall_columns:
            self.wall_known = False
        return self.wall_known

    def _counted(self, job_id=None) -> None:
        """Nothing on the cup, about to move: if the firmware has no count (`_count_kept`), `HOME` if owed and
        `MEASURE_WALL` now, since the firmware holds an unmeasured wall to the starter (ICD-03 section 1, T-0223).
        Changes no state. Raises `WallUncounted` (no usable count), `motion.HomeFailed`, or the `LinkError` of a read
        or command with no answer. Logged under `job_id`, else the job running (`_job_id`)."""
        if not self._count_kept():
            self._ready()
            self._measure_wall(self._job_id if job_id is None else job_id)

    def _scratch_near(self, pocket: int) -> list[int]:
        """The scratch pockets, the one on `pocket`'s level first: a move to it does not cross the lift tower (T-0447)."""
        return sorted(self.scratch, key=lambda p: (wall.level_of(p) != wall.level_of(pocket), p))

    def _scratch_free(self, pocket: int, but=()) -> int | None:
        """Where a card from `pocket` waits: the scratch pocket of its level, the other one only when that one is full, in
        doubt, in a column that cannot be used, or in `but`. None: neither can take it."""
        out = self.suspect | self.unusable | set(but)
        full = {p for p, n in self.db.execute("SELECT pocket_id, capacity FROM pocket WHERE role = 'scratch'") if self._count(p) >= n}
        return next((p for p in self._scratch_near(pocket) if p not in out | full), None)

    def _to_pocket(self, pocket: int, carrying: bool = False) -> None:
        """`GOTO_POCKET`: the one place the service sends it (T-0242). Before a pocket beyond the two-column starter
        (`wall.beyond_starter`) it reads the firmware's count (`_CC.wall_columns`, ICD-03 section 2), because a firmware
        that restarted since the last read (silently, while idle or mid-job) refuses such a pocket until `MEASURE_WALL`.
        With nothing on the cup it counts there and then (`_counted`) and goes on; with a card on the cup it raises
        `CountLost` and sends nothing, since the restart has already dropped the card. Call sites: the pick's source
        (`_pick`), the destination (`_deliver`), and every empty-cup touch (`_probe`: recovery, `check_columns`, a jam a
        person cleared).

        A count made here may find the wall changed (the cover loop opened and a column came off): a pocket now in a
        column `absent` or `uncalibrated` is not sent, and `WallUncounted` says why, as `_wall_before_move` does (T-0281)."""
        if wall.beyond_starter(pocket):
            if carrying:
                if not self._count_kept():
                    raise CountLost(pocket)
            elif not self._count_kept():
                self._counted()
                if pocket in self.unusable:
                    self.wall_error = (f"Pocket {pocket} is in a column that is not on the wall or not calibrated since "
                                       "the wall was counted again in the middle of a job: put the column back, or empty it")
                    raise WallUncounted(self.wall_error)
        elif not carrying and self.wall_known and not self._count_kept():
            self._restore_calibration()                          # restarted since the last read: the starter needs no count,
        self.twin.goto_pocket(pocket)                            # but the firmware may have lost its offsets (T-0323)

    def _wall_before_move(self, pockets=()) -> None:
        """Recovery, homed, about to move to a pocket: count first if the count was forgotten (a firmware restart,
        T-0233, T-0235: read from the firmware, `_counted`). Raises `WallUncounted` if it cannot be counted, or if one
        of `pockets` is now in a column that is `absent` or `uncalibrated` (the wall changed while the power was off):
        either way a person must look."""
        self._counted()
        gone = sorted(p for p in pockets if p is not None and p in self.unusable)
        if gone:
            self.wall_error = (f"Pocket {gone[0]} is in a column that is not on the wall or not calibrated since the "
                               "power came back, and a card was on its way there: put the column back, or empty it")
            raise WallUncounted(self.wall_error)

    @passes_cancel_on
    def count_wall(self, job_id=None) -> dict | None:
        """Count the columns from `IDLE`: `HOME` if the firmware is not homed or must be (after the cover loop
        closes it always must), then as at start-up. Returns the notice (`wall.reconcile`), or None in `FAULT`."""
        if self.state != "IDLE":
            raise Stop("busy")
        job_id = self._job_id if job_id is None else job_id      # a count the cover loop or a cleared fault asks for in a job
        self._go("WALL", "count_wall")
        try:
            self._ready()
        except motion.HomeFailed:
            self._fault("home_failed")
            return None
        except motion.LinkError as err:
            self._no_answer(err)
            return None
        except MotionError as err:                               # the cover refusal: open again already (T-0298)
            self._go("RECOVER", "motion_error")
            self._recover(err=err)
            return None
        self._count_wall(job_id)
        notice = self.wall_notice if self.state == "IDLE" and self.wall_known else None
        if notice and (notice["added"] or notice["returned"]):
            self.check_stops = 0                                 # a person changed the wall: the check gets its tries again
        self._check_new(job_id)                                  # a column added or put back is checked at once (T-0226)
        return notice

    # ---- the cover loop (STATE_MACHINE.md section 12; ICD-03 sections 2 and 4; ICD-04 2a, 2b; T-0298) ---------------

    @contextlib.contextmanager
    def job(self):
        """While a job runs, the cover loop opening with no prompt asking for it is *unasked*: it pauses the job in `COVER`
        and costs the touches of section 12. Every job method here enters it; the service's job runner wraps the whole of a
        job that is many calls (one `intake` per card) in `with machine.job():`, so that an opening between two of them
        counts too."""
        if not self._jobs:
            self._job_cycles, self.cover_event = 0, False        # an opening before the job is not the job's
        self._jobs += 1
        try:
            yield
        finally:
            self._jobs -= 1
            if not self._jobs and self.cover_event and self.state in ("IDLE", "TRAY_OPEN"):
                self.cover_event = False                         # it opened under the job's last command: nothing is left to
                self._owe_touches()                              # pause, so no prompt; the touches come before the next cycle

    def _owe_touches(self) -> None:
        self.touched = set()

    def _cover_reads_open(self) -> bool:
        """`gcode_button cover_loop` reads `PRESSED` (ICD-03 section 2), from a firmware that is `ready`: one that is not
        still answers with the state it had when it stopped, which no closing would change."""
        return bool(self.twin.cover_open) and self.twin.state == motion.READY

    def _need_cover_closed(self) -> None:
        """A request refused while the loop is open (ICD-04 `409 cover_open`). A loop that cannot be read refuses nothing
        (`covers.closed` null): what the request sends next finds the link down."""
        try:
            is_open = self._cover_reads_open()
        except motion.LinkError as err:
            if isinstance(err, motion.Cancelled):                # nothing was sent: the caller gets its cancellation
                self.cancel = err.cause
                raise Stop("busy") from err
            return
        if is_open:
            raise Stop("cover_open")

    def covers(self) -> dict:
        """ICD-04 `/status` `covers`. `closed` is None while the firmware cannot be read. Changes nothing."""
        try:
            closed = None if self.twin.state != motion.READY else not self.twin.cover_open
        except motion.LinkError as err:
            if isinstance(err, motion.Cancelled):
                raise err.cause
            closed = None
        return {"closed": closed, "opened_at": self.opened_at if closed is False else None}

    def cover_opened(self) -> None:
        """The cover loop opened (ICD-02 `^PA0`, read through Klipper). The firmware forgets where it is and its count
        (ICD-03, T-0169), so the service forgets the count. *Asked* (a jam, a loose card, a fault or "Add a column" sent
        the person there) or between jobs, that is all. *Unasked* while a job runs, the job pauses in `COVER`: at once
        between two cycles; in a cycle, a count or a check, when its next command is refused."""
        self.wall_known, self.opened_at = False, now()
        if self.state in ("JAMMED", "LOOSE", "FAULT"):
            self._go(self.state, "cover_opened_asked")
        elif self.state in ("IDLE", "TRAY_OPEN"):
            if self.parked:
                self._go(self.state, "cover_opened_asked")
            elif self._jobs:
                self._pause_for_cover("cover_opened_in_job")
            else:
                self._go(self.state, "cover_opened")
        elif self.state == "TRAY_HELD":                          # waiting with a card held: nothing is running to be refused
            self._pause_for_cover("cover_opened_in_job" if self._jobs else "cover_opened", self.over_tray["choose_dst"])
        elif self.state not in ("BOOT", "COVER"):
            self.cover_event = True

    def _pause_for_cover(self, signal: str, choose_dst=None) -> None:
        """Into `COVER`: nothing more is sent, the journal is kept, and a card on the cup stays there with the pump on. With
        a job running a `cover_open` item waits for an answer and the touches are owed; without one (recovery at start or
        after `fault_cleared`, a count) only the loop has to close."""
        self.cover_event, self.wall_known, self.must_home = False, False, True
        self.reads = None                                        # hands may have been in a re-verify's pockets: it stops here, its hold
        self.cover_item = None                                   # is doubted once the answer has come, and touched if it goes on (T-0306)
        if self._jobs:
            self.cover_item = {"asked_at": now(), "opened_at": self.opened_at or now(), "choose_dst": choose_dst}
            self._owe_touches()
        self._go("COVER", signal)

    @passes_cancel_on
    @closes_stopped_reverify
    def cover_closed(self, job_id=None) -> dict | None:
        """The cover loop closed. From `IDLE`: `HOME`, count, and if columns were added or put back, calibrate and touch
        them (ADR-0027 section 3, step 6); returns the count's notice. In `BOOT`, start-up goes on. In `COVER` with no
        item, recovery goes on; with one, closing alone does not answer it (`cover_answered`)."""
        self.must_home, self.opened_at = True, None               # the next opening has a time of its own
        if self.state == "BOOT":
            self._begin()
        elif self.state == "COVER" and self.cover_item is None:
            self._cover_resume()
        elif self.state == "IDLE":
            return self.count_wall(job_id)                       # which checks a column added or put back
        return None

    @passes_cancel_on
    @closes_stopped_reverify
    def cover_answered(self, answer: str) -> dict | None:
        """A person answers the `cover_open` item (ICD-04 2b): `nothing_moved` or `cards_touched`. The service does the same
        for both (T-0219's call), except that after `cards_touched` a stopped re-verify does not go on from its readings (T-0306): `HOME`, the cycle in flight finished from the journal, the count, then one touch of every
        storage pocket that holds cards. `cards_touched` also sends the person to mark the pockets they moved cards in,
        which is the app's part. Refused (`cover_open`) while the loop is open. Returns the cycle's result if one was
        finished; the job then carries on, or is asked for again, as after any other prompt."""
        if answer not in ("nothing_moved", "cards_touched"):
            raise ValueError(f"no answer {answer!r}")
        if self.state != "COVER" or self.cover_item is None:
            raise Stop("busy")
        self._need_cover_closed()
        if answer == "cards_touched":                            # a touch cannot tell two cards swapped in a stopped re-verify's hold,
            self._forget_reverify()                              # and its readings are matched by their order (T-0306)
        with self.job():                                         # the paused job runs again: a second opening is unasked too
            self._job_cycles += 1
            return self._cover_resume()

    def _cover_resume(self) -> dict | None:
        choose_dst = (self.cover_item or {}).get("choose_dst")
        self.cover_item, self.must_home = None, True
        self._go("RECOVER", "cover_closed_answered")
        result = self._recover(choose_dst)
        if self.state == "IDLE" and not self.wall_known:         # with a card held the count waits until it is set down
            self.count_wall()
        if self.state == "IDLE":
            self._cover_touches()
        return result

    def _cover_touches(self) -> None:
        """The touches owed after an unasked opening in a job: one empty-cup touch of every storage pocket holding cards,
        nearest the tower first (ids run by column), a disagreement touched twice before it stands (`_touch`). A pocket
        already doubted is left to its re-verify. Moves no card. Cut short, the pockets not yet touched stay owed."""
        if self.touched is None:
            return
        def seen(pocket, found):
            if found == "mouth":
                self._mark(pocket, "jam", self._job_id)
            elif found != "match":
                self._mark(pocket, "height_mismatch", self._job_id)
            self.touched.add(pocket)
        def owed():                                              # read after the count, which may change the wall
            skip = self.touched | self.suspect | self.unusable
            storage = self.db.execute("SELECT pocket_id FROM pocket WHERE role = 'storage' ORDER BY pocket_id").fetchall()
            return [p for (p,) in storage if p not in skip and self._count(p)]
        if self._touch_each("cover_touches", owed, seen):
            self.touched = None
            self._go("IDLE", "cover_touched")

    def _touch_each(self, signal: str, pockets, seen) -> bool:
        """From `IDLE`: count the wall if need be, then one empty-cup touch of each of `pockets()`, told to `seen(pocket, found)`.
        False if it was cut short: the state says by what."""
        self._go("WALL", signal)
        try:
            self._counted()
            for pocket in pockets():
                self._ready()
                self._to_pocket(pocket)
                found, _, _ = self._touch(pocket, carrying=0)
                self.twin.lift()
                seen(pocket, found)
        except motion.HomeFailed:
            self._fault("home_failed")
            return False
        except WallUncounted:
            self._fault("wall_count")
            return False
        except MotionError as err:                               # nothing is in flight; the cover refusal: `COVER` again, all owed again
            self._go("RECOVER", "motion_error")
            self._recover(err=err)
            return False
        return True

    def _held_touches(self) -> None:
        """Before a resumed re-verify's first cycle (T-0306): one empty-cup touch of its hold and its spare, those that hold cards.
        Hands were in the machine, or a card fell, since they were filled. One that reads its cards is trusted again
        (`height_ok`); if one does not, the readings are dropped and both stay doubted: `Stop("suspect")`."""
        if not self.held:
            return
        wrong = []
        def seen(pocket, found):
            wrong.extend([pocket] if found != "match" else [])
        if not self._touch_each("hold_touches", lambda: list(self.held), seen):
            raise Stop(self._stopped_kind(), self.held[0])
        self._go("IDLE", "hold_touched")
        if wrong:
            self._forget_reverify()
            raise Stop("suspect", wrong[0])
        for p in self.held:
            self._verify(p, "height_ok")
        self.held = []

    @passes_cancel_on
    def add_column(self, job_id=None) -> None:
        """"Add a column" (ADR-0027 section 3, step 1): park in the tower and hold. The person then takes the cap
        off; `cover_opened` and `cover_closed` do the rest."""
        self._park_for("add_column")

    @passes_cancel_on
    def take_column_off(self, column: int, job_id=None) -> None:
        """The end of "Empty a column" (T-0361): park and hold as for "Add a column", so that nothing of the retriever reaches
        into `column` while a person takes it off."""
        self._park_for("take_column_off", column)

    def _park_for(self, signal: str, column: int | None = None) -> None:
        if self.state != "IDLE":
            raise Stop("busy")
        self._need_cover_closed()
        self._go("WALL", signal)
        try:
            self._ready()
            self.twin.park()
        except motion.HomeFailed:
            self._fault("home_failed")
            return
        except MotionError as err:                               # nothing is in flight: recovery re-homes
            self._go("RECOVER", "motion_error")
            self._recover(err=err)
            return
        self.wall_known, self.parked_at, self.taking_off, self.parked = False, now(), column, True
        self._go("IDLE", "parked")

    def _check_new(self, job_id=None) -> None:
        """After a count, in `IDLE`: any `uncalibrated` column starts `check_columns` by itself (ICD-04: "after a count
        that added or brought back a column"; T-0226). Read from the catalog, so a check a refusal or a restart cut
        short starts again at the next count. A check whose calibration stopped CHECK_TRIES times in a row (the first
        try and one more) is not started by itself again: the column stays `uncalibrated`, `calibration_error` says
        why, and it waits for a person (the app's `check_columns`, or a count after a column is added or put back;
        T-0265). A service restart gives it its tries again."""
        if (self.state == "IDLE" and self.wall_known and self.check_stops < CHECK_TRIES
                and "uncalibrated" in wall.states(self.db).values()):
            if self.own_check():                                 # a job of its own, begun next, with an id people can see (T-0359)
                return
            try:
                self.check_columns(job_id)
            except Stop as stop:                                 # a cover came off since the count: closing it counts again;
                if stop.kind not in ("cover_open", "cancelled"):   # or a person cancelled the job the count was made for
                    raise

    @passes_cancel_on
    @a_job
    def check_columns(self, job_id=None, recalibrate=()) -> list[int]:
        """Make `uncalibrated` columns usable, and settle pockets doubted for `wall_changed` (ICD-05 3.10). Calibrates the
        uncalibrated columns' pockets and the third pocket column before each (ADR-0027 Amendment 1), both read from the
        catalog every time it runs (`wall.to_recalibrate`, T-0226), with any `recalibrate` given; then touches every
        pocket to check: a new pocket must be bare, any other must read its cards (count x 0.305 mm, heights having
        been forgotten), two touches before a disagreement stands (section 1). A calibration that stops (ICD-03
        section 6 step 5) leaves the columns `uncalibrated` and says why in `calibration_error`. Returns the pockets
        left `suspect` (and, after a stop or a motion error, those still unusable)."""
        if self.state != "IDLE":
            raise Stop("busy")
        self._need_cover_closed()
        prev, self._job_id = self._job_id, job_id
        try:
            return self._check_columns(job_id, recalibrate)
        finally:
            self._job_id = prev

    def _check_columns(self, job_id, recalibrate) -> list[int]:
        try:
            kept = self._count_kept()                            # the firmware may have restarted while we waited (T-0242)
        except motion.LinkError as err:
            self._no_answer(err)
            return sorted(self.suspect | self.unusable)
        if not kept:                                             # ICD-04: "as calibrate", counted first if not; the lists
            self._go("WALL", "count_wall")                       # below are read after the count, which may change them
            try:
                self._counted(job_id)
            except motion.HomeFailed:
                self._fault("home_failed")
                return sorted(self.suspect | self.unusable)
            except motion.LinkError as err:
                self._no_answer(err)
                return sorted(self.suspect | self.unusable)
            except WallUncounted:
                self._fault("wall_count")
                return sorted(self.suspect | self.unusable)
            except MotionError as err:                           # the cover refusal (T-0298)
                self._go("RECOVER", "motion_error")
                self._recover(err=err)
                return sorted(self.suspect | self.unusable)
            self._go("IDLE", "wall_counted")
        cols = [c for c, s in wall.states(self.db).items() if s == "uncalibrated"]
        new = [p for c in cols for p in wall.column_pockets(c)]
        known = {r[0] for r in self.db.execute("SELECT pocket_id FROM pocket")}
        new = [p for p in new if p in known]
        again = sorted(set(wall.to_recalibrate(self.db)) | set(recalibrate))
        doubted = [r[0] for r in self.db.execute(
            "SELECT pocket_id FROM pocket_state WHERE state = 'suspect' AND cause = 'wall_changed' ORDER BY pocket_id")]
        self._go("WALL", "check_columns")
        left = []
        try:
            if new or again:
                self._ready()
                self.calibrate(sorted(set(new) | set(again)))
            for pocket in new + [p for p in doubted if p not in new]:
                self.checkpoint(None, None)
                want = self._count(pocket) * T
                measured = self._probe(pocket)
                if abs(measured - want) > MISMATCH_MM:           # a first disagreement is not believed
                    measured = self._probe(pocket)
                if measured > self._mouth(pocket) or abs(measured - want) > MISMATCH_MM:
                    left.append(pocket)
                    continue
                self._set_height(pocket, measured)
                if pocket in doubted:
                    self._verify(pocket, "height_ok")
        except Stop:                                             # cancelled (`checkpoint`): the columns stay uncalibrated
            self._go("IDLE", "calibration_cancelled")
            raise
        except calibration.CalibrationStopped as err:            # step 5: a pocket still wrong; nothing is in flight
            self.calibration_error = str(err)
            self.check_stops += 1
            self._go("IDLE", "calibration_stopped")
            return sorted(self.suspect | self.unusable)
        except motion.HomeFailed:
            self._fault("home_failed")
            return sorted(self.suspect | self.unusable)
        except WallUncounted:                                    # a restart mid-check, and the count then failed
            self._fault("wall_count")
            return sorted(self.suspect | self.unusable)
        except MotionError as err:                               # nothing in flight: re-home; what is unchecked stays as it is
            self._go("RECOVER", "motion_error")
            self._recover(err=err)
            return sorted(self.suspect | self.unusable)
        with self.db:
            for c in cols:
                wall._log(self.db, c, "calibrated", self.wall_travel, job_id)
        for pocket in left:
            self._mark(pocket, "wall_changed", job_id)
        self.check_stops, self.calibration_error = 0, None
        self.checks_ended += 1
        self._go("IDLE", "columns_checked")
        return sorted(left)

    # ---- calibration (ICD-03 section 6; ICD-04 `calibrate`; T-0226) ------------------------------------------------

    def _calibrate(self, pockets) -> None:
        """The calibration job on `pockets` (`calibration.Job`), homed, the wall counted. Writes the record (ICD-05
        3.11) and takes each touched empty floor into the floor table. Raises `calibration.CalibrationStopped` or the
        motion error as it came."""
        on_pocket = (lambda done, total: self.checkpoint(None, None)) if self._in_cycle else self.checkpoint
        rec = calibration.run(self.twin, pockets, self.calibration_record(), on_level=self._level_sent, on_pocket=on_pocket)
        self._keep(rec, self._job_id)

    def _level_sent(self, level: int, dz: float) -> None:
        """`SET_LEVEL_OFFSET` accepted: kept at once (ICD-05 3.11), so a job that stops after it leaves the record
        holding what the firmware holds, and a later partial run cannot lower it (T-0265)."""
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO service_level_cal (level, dz, ts) VALUES (?, ?, ?)", (level, dz, now()))

    def calibration_record(self) -> dict:
        """What the service holds from earlier calibrations (ICD-05 3.11): `r_eff`, `tops`, `level_dz`, `offsets`,
        `floors` (every floor kept by `floor_from`: touched empty, held, moved with a reseated bin, or the land less the
        drawn depth). ICD-04 `GET /calibration` reads the same rows (`catalog_read.calibration`)."""
        r = self.db.execute("SELECT r_eff FROM service_cup_cal").fetchone()
        rows = self.db.execute("SELECT pocket_id, dx, dy, top_z, floor_z FROM service_pocket_cal").fetchall()
        return {"r_eff": r[0] if r else None,
                "tops": {p: t for p, _, _, t, _ in rows if t is not None},
                "offsets": {p: (dx, dy) for p, dx, dy, _, _ in rows if dx is not None},
                "floors": {p: f for p, _, _, _, f in rows if f is not None},
                "level_dz": dict(self.db.execute("SELECT level, dz FROM service_level_cal"))}

    def floor_from(self, pocket: int, top: float | None, touched: float | None,
                   before: tuple | None = None) -> tuple[float | None, float | None]:
        """The floor to keep for a pocket or a tray from one job's two touches beside and in it (ICD-03 section 6 rows
        c, e and f; ICD-05 3.11, which states this rule), and the land it is kept against: `(floor_z, floor_top_z)`. The
        land and a pocket's floor are one print. A tray's floor is a part of its own, TRAY_FLOOR_RISE_MM higher as drawn
        (T-0339): the depth below is that much less for it, and a touch more than SEAT_MM under the drawn depth is the bay
        of a tray left open, not its floor. The feed pile is not in the catalog, so rule 1's bound alone keeps a card on
        it from being taken for the floor. So:

        1. The touched floor, if the catalog says the pocket is empty and it lies no more than TH-H1 (0.15 mm) above the
           land less the drawn depth `LAND_ABOVE_FLOOR` (37.8 mm). A card left in a new bin reads 0.305 mm high and
           would otherwise become the floor its own check is measured from (T-0226). Kept against this job's land.
        2. Otherwise (cards in it, a touch that met something, or "No trigger" past `CAL_TOUCH`'s bound: None, T-0216,
           C-1018), with an earlier floor in the record (`before`: its `top_z`, `floor_z`, `floor_top_z`): that floor
           and its land stay as they were while this job's land lies within TH-H1 of **the land the floor was set
           against** (`floor_top_z`; `top_z` for a row written before T-0268), since a touch's own scatter is not the
           bin moving. Comparing with the latest `top_z` instead let a land creeping by less than TH-H1 a job never
           move the floor (review of #309: +0.1 mm four times, depth 38.2 against 37.8; T-0268). A land further off
           (the bin was taken off and seated again) moves the floor with it, at the depth the floor was set at
           (`floor_top_z` less `floor_z`; T-0265), kept against this job's land.
        3. Otherwise, with no earlier floor: the land less the drawn 37.8 mm, kept against this job's land.
        4. `(None, None)` when the land was not touched either: the earlier figures, or the drawing's, stand."""
        if top is None:
            return None, None
        tray = pocket in self.trays
        from_land = round(top - calibration.C.LAND_ABOVE_FLOOR + (P.TRAY_FLOOR_RISE_MM if tray else 0.0), 4)   # [derived
                                                                  # from assumed: the drawing's 37.8 mm, and a tray's 1.8 less]
        if (touched is not None and not self._count(pocket) and touched <= from_land + MISMATCH_MM
                and not (tray and touched < from_land - SEAT_MM)):
            return touched, top
        if before is not None and before[1] is not None:
            ref = before[2] if len(before) > 2 and before[2] is not None else before[0]
            if ref is not None:
                if abs(top - ref) <= MISMATCH_MM:
                    return before[1], ref
                return round(top - (ref - before[1]), 4), top
        return from_land, top

    def _keep(self, rec, job_id=None) -> None:
        """Write a job's record (ICD-05 3.11) and take each kept floor into the floor table (`floor_from`), the trays'
        too (T-0339): the floor kept is what a tray's first touch after a seating is compared with (ICD-05 3.8). A stored
        height was measured from the floor this one replaces. A tray's is forgotten, and so is an empty pocket's. Where a
        pocket holds cards and had no floor in the record, only what is known of the floor changed: the pile is where it was,
        so its height moves by the difference (T-0347). With a floor in the record (rule 2) the floor moves only when the bin
        was seated again, and its pile moved with it: the height stands."""
        ts = now()
        roles = dict(self.db.execute("SELECT pocket_id, role FROM pocket"))
        before = {p: (t, f, ft) for p, t, f, ft in
                  self.db.execute("SELECT pocket_id, top_z, floor_z, floor_top_z FROM service_pocket_cal")}
        with self.db:
            for p in sorted(set(rec.offsets) | set(rec.tops)):
                dx, dy = rec.offsets.get(p, (None, None))
                floor = land = None
                if roles.get(p) in ("storage", "scratch") or p in self.trays:
                    floor, land = self.floor_from(p, rec.tops.get(p), rec.floors.get(p), before.get(p))
                self.db.execute(
                    "INSERT INTO service_pocket_cal (pocket_id, dx, dy, top_z, floor_z, floor_top_z, ts, job_id) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?) "
                    "ON CONFLICT (pocket_id) DO UPDATE SET dx = COALESCE(excluded.dx, dx), dy = COALESCE(excluded.dy, dy), "
                    "top_z = COALESCE(excluded.top_z, top_z), floor_z = COALESCE(excluded.floor_z, floor_z), "
                    "floor_top_z = COALESCE(excluded.floor_top_z, floor_top_z), "
                    "ts = excluded.ts, job_id = excluded.job_id",
                    (p, dx, dy, rec.tops.get(p), floor, land, ts, job_id))
                if floor is not None:
                    was = self.floors.z.get(p)
                    if floor != was and (p in self.trays or not self._count(p)):
                        self.db.execute("DELETE FROM service_pocket_height WHERE pocket_id = ?", (p,))
                    elif was is not None and before.get(p, (None, None))[1] is None:
                        self.db.execute("UPDATE service_pocket_height SET height_mm = height_mm + ? WHERE pocket_id = ?",
                                        (round(was - floor, 4), p))
                    self.floors.set(p, floor)
            for level, dz in rec.level_dz.items():
                self.db.execute("INSERT OR REPLACE INTO service_level_cal (level, dz, ts) VALUES (?, ?, ?)", (level, dz, ts))
            held = self.db.execute("SELECT r_eff FROM service_cup_cal").fetchone()
            if rec.r_eff == rec.r_eff and (held is None or held[0] != rec.r_eff):   # not NaN; a part run kept the wall's
                self.db.execute("INSERT OR REPLACE INTO service_cup_cal (one, r_eff, ts) VALUES (1, ?, ?)", (rec.r_eff, ts))

    def _drawn_floors(self) -> None:
        """The drawing's floor for every pocket of the catalog that the floor table lacks: a machine that has not been counted yet
        lays out the starter alone, however wide its catalog is (T-0407), and a count may add a column."""
        for pocket in {p for (p,) in self.db.execute("SELECT pocket_id FROM pocket")} - set(self.floors.z):
            self.floors.set(pocket, motion.nominal_floor_z(wall.level_of(pocket), pocket in self.trays))

    def _own_floors(self) -> None:
        """At start: every floor kept in the calibration record (ICD-05 3.11, by `floor_from`'s rule, not only floors
        touched empty) replaces the drawing's in the floor table (ICD-03 section 2)."""
        for pocket, floor in self.db.execute("SELECT pocket_id, floor_z FROM service_pocket_cal WHERE floor_z IS NOT NULL"):
            if pocket in self.floors.z:
                self.floors.set(pocket, floor)

    @passes_cancel_on
    @a_job
    def calibrate_wall(self, pockets=None, job_id=None) -> dict | None:
        """ICD-04 `POST /jobs` kind `calibrate`: `what` `full` (every pocket, `pockets` None) or `bin` (that bin's
        pockets). From `IDLE`, with the wall counted (counted first if not). Ends in `IDLE` (`calibrated`, the record
        returned), `IDLE` (`calibration_stopped`, None, `calibration_error` says which pocket), or as recovery does."""
        if self.state != "IDLE":
            raise Stop("busy")
        self._need_cover_closed()
        prev, self._job_id = self._job_id, job_id
        try:
            return self._calibrate_wall(pockets, job_id)
        finally:
            self._job_id = prev

    def _calibrate_wall(self, pockets, job_id) -> dict | None:
        try:
            kept = self._count_kept()                            # the firmware may have restarted while we waited (T-0281)
        except motion.LinkError as err:
            self._no_answer(err)
            return None
        if not kept:
            self.count_wall(job_id)
            if self.state != "IDLE":
                return None
        self._go("WALL", "calibrate")
        self.must_home = self.must_home or pockets is None       # a stall since the last `HOME` would shift all it measures (T-0390)
        try:
            self._ready()
            began = self.slips_seen
            self.calibrate(pockets)                              # None: the whole wall, levels set from their own tops
            if pockets is None:
                self._calibration_stands(began)
                if not (self._in_cycle or self.own_job):         # a person had it made: the service has its tries again
                    self.cal_tries = 0
        except Stop:                                             # cancelled (`checkpoint`): no pocket's offset was sent
            self.cal_tries = CAL_TRIES                           # and the service does not begin another by itself
            self._go("IDLE", "calibration_cancelled")
            raise
        except calibration.CalibrationStopped as err:
            self.calibration_error = str(err)
            self._go("IDLE", "calibration_stopped")
            return None
        except motion.HomeFailed:
            self._fault("home_failed")
            return None
        except MotionError as err:
            self._go("RECOVER", "motion_error")
            self._recover(err=err)
            return None
        self.calibration_error = None
        self._go("IDLE", "calibrated")
        return self.calibration_record()

    # ---- the camera's calibration (ICD-06 section 1a; ICD-04 `calibrate`, `what` `camera`; T-0295) --------------------

    def _station_level_dz(self, db=None) -> float:
        """The travel height offset of the station's level, as last sent (ICD-05 3.11); 0, the drawing's, before any."""
        row = (db or self.db).execute("SELECT dz FROM service_level_cal WHERE level = ?",
                                      (wall.level_of(station_camera.POSITION),)).fetchone()
        return row[0] if row else 0.0

    def _station_offset(self, db=None) -> tuple[float, float]:
        """The station's own stored X and Y offset (ICD-05 3.11); 0, the drawing's, before any. A calibration of the whole
        wall writes it, from the fit of the station's bin; one of that bin alone does not (`calibration.Job.station_in`)."""
        row = (db or self.db).execute("SELECT dx, dy FROM service_pocket_cal WHERE pocket_id = ? AND dx IS NOT NULL",
                                      (station_camera.POSITION,)).fetchone()
        return tuple(row) if row else (0.0, 0.0)

    @passes_cancel_on
    @a_job
    def calibrate_camera(self, job_id=None) -> dict | None:
        """ICD-04 `POST /jobs` kind `calibrate`, `what` `camera`. From `IDLE`: a picture of the empty station, then
        `station.cards` (five) cards from the feed tray, one after another, each held at the station for a picture and
        set down on the retrieved tray. Different cards, not one card five times: a card put down and picked up again
        hangs where it hung before, and the calibration is the mean of where cards hang (judgment call, T-0295).
        A camera whose lens can be set looks for its focus on each card, and pictures the empty station again at the mean (T-0547).

        The cards get no catalog rows; the journal has each while it is carried, as a `transfer` with no `card_id`, so a
        restart sets it down on the retrieved tray. Returns `station.status()`, or None when it did not finish:
        `calibration_error` says why in `IDLE`, or the machine is in `FAULT`. A calibration that does not finish leaves
        the earlier one as it was. A jam or a loose card raises `Stop`, as in any job."""
        if self.state != "IDLE":
            raise Stop("busy")
        if self.station is None:
            raise ValueError("this machine has no camera to calibrate")
        self._need_cover_closed()
        self.look_at_tray()                                       # emptied, and not looked at yet: those cards are out (T-0342)
        if self.state != "IDLE":
            raise Stop(self._stopped_kind(), self.output)
        if self._count(self.output):                              # someone's cards: do not bury them
            raise Stop("tray_not_empty", self.output)
        try:
            kept = self._count_kept()                            # a firmware that restarted while we waited may have lost the
        except motion.LinkError as err:                          # station's offset: the count compares it first (T-0323)
            self._no_answer(err)
            return None
        if not kept:
            self.count_wall(job_id)
            if self.state != "IDLE":
                return None
        self.calibration_error = None
        with self.station.tuning():                               # the scale and the lens go back unless it is kept (T-0547)
            return self._calibrate_camera(job_id)

    def _empty_station(self):
        """A picture of the station with nothing on the cup; None when it did not come to one (recovered, or in `FAULT`)."""
        self._go("WALL", "calibrate_camera")
        try:
            self._ready()
            self.twin.goto_station()
            empty = self._lit(self.station.capture)
            if self.cover_event or self._cover_reads_open():      # daylight in it: not kept, as with a card (`_over_station`)
                raise MotionError(None, "a cover came off at the empty station: its picture is not used")
        except motion.HomeFailed:
            self._fault("home_failed")
            return None
        except MotionError as err:                                # the camera's failure too: `sensor_failed`
            self._go("RECOVER", "motion_error")
            self._recover(err=err)
            return None
        self._go("IDLE", "empty_pictured")
        return empty

    def _calibrate_camera(self, job_id) -> dict | None:
        settings = self.station.settings()
        empty = self._empty_station()
        if empty is None:
            return None
        pictures: list = []
        taken = 0                                                 # pictures of a card that was really there (T-0346)
        try:
            while len(pictures) < self.station.cards:             # a cycle that recovery finished gave no picture: another card
                self.checkpoint(len(pictures), self.station.cards)
                self._cycle("transfer", self.input, self.output, reason="calibrate_camera", job_id=job_id,
                            snap=lambda: pictures.append(self.station.look()))
                taken = len(pictures)
        except Stop as stop:
            if stop.kind != "input_empty":
                raise
            self.calibration_error = (f"The feed tray ran out after {taken} of {self.station.cards} cards: put "
                                      f"{self.station.cards} or more on it and start again")
            return None
        focused = None
        try:
            if self.station.tunable:                              # the station once more, as sharp as every card will be read (T-0547)
                if self.station.settings() != settings:
                    raise ValueError("the camera's settings changed while the pictures were taken: take them again")
                self.station.settle_focus()
                settings = self.station.settings()
                focused = self._empty_station()
                if focused is None and self.state == "IDLE":      # a refused move, and recovery homed: the five cards are not wasted
                    focused = self._empty_station()
                if focused is None:
                    return None
            self.station.keep(empty, pictures, settings, now(), job_id, focused)
        except (ValueError, OSError) as err:                      # recog refused the pictures, or the file could not be written
            self.calibration_error = str(err)
            return None
        return self.station.status()

    @passes_cancel_on
    @a_job
    def empty_column(self, column: int, job_id=None) -> int:
        """"Empty a column" (ADR-0027 section 6): move every card in `column`'s storage pockets to free pockets in the
        other `ready` columns, top card first, nearest the tower first, so the column can come off with nothing in it.
        Refused with `Stop("wall_full")` before anything moves if the cards do not fit in pockets that are neither
        suspect nor unusable. The reference job: the planner owns the real choice of pockets. Returns the moves made."""
        moves = 0
        while self.empty_one(column, job_id):
            moves += 1
        return moves

    @passes_cancel_on
    @a_job
    def empty_one(self, column: int, job_id=None) -> bool:
        """One move of `empty_column`, planned from the catalog as it stands (T-0352: the job runner asks for one at a time, so
        a person can cancel, and a jam in between costs no plan). False, and nothing moved, when the column is empty."""
        if column < wall.REMOVABLE_FROM or wall.states(self.db).get(column) != "ready":
            raise ValueError(f"column {column} cannot be emptied to come off")
        src, cards, dst, room = self.emptying(column)
        if src is None:
            return False
        if room < cards:
            raise Stop("wall_full")
        self.transfer(src, dst, "empty_column", job_id)
        return True

    def emptying(self, column: int, db=None) -> tuple[int | None, int, int | None, int]:
        """Where `empty_column` stands: the next pocket to take from (None: empty), the cards left in the column, the pocket
        they go to next, and the room in the other `ready` columns' pockets that are not suspect. Reads the catalog only."""
        db = db or self.db
        rows = db.execute("SELECT k.pocket_id, k.capacity, k.column_no, s.state, (SELECT COUNT(*) FROM placement p WHERE "
                          "p.pocket_id = k.pocket_id) FROM pocket k JOIN pocket_state s USING (pocket_id) "
                          "WHERE k.role = 'storage' ORDER BY k.pocket_id").fetchall()
        mine = [(p, n) for p, _, c, _, n in rows if c == column and n]
        room = [(p, cap - n) for p, cap, c, state, n in rows if c != column and state == "ok" and n < cap]
        return (mine[0][0] if mine else None, sum(n for _, n in mine), room[0][0] if room else None, sum(r for _, r in room))

    def column_answer(self, choice: str, column: int | None = None, job_id=None, check=True) -> list[int]:
        """A person answers the `column_missing` prompt (ICD-04 2b): `put_back` (nothing to do until the count rises),
        `gone` (the absent columns' cards become missing), or `taken` with the column they took (the catalog follows the
        columns that shifted). `check` False: the caller starts the check of those (`attention.py`: a job of its own).
        Returns the cards written off (`gone`) or pockets shifted (`taken`)."""
        if choice == "put_back":
            return []
        if choice == "gone":
            return wall.column_gone(self.db, job_id)
        if choice == "taken":                                    # ICD-04 2b: then a check touches the shifted pockets
            moved = wall.column_taken(self.db, column, job_id)
            if check and self.state == "IDLE" and self.wall_known and self.suspect:
                self.check_columns(job_id)
            return moved
        raise ValueError(f"no answer {choice!r}")

    def wall_status(self, db=None) -> dict:
        """ICD-04 `/status` `wall`. `counted` is false as soon as the firmware reads no count (`_CC.wall_columns` 0: it
        restarted, T-0235), even before the next cycle makes the service forget its own; a read with no answer reports
        the service's own. Changes nothing. `db`: a request's own connection (`api.py`); None: the machine's."""
        db = db or self.db
        known = self.wall_known
        if known:
            try:
                known = bool(self.twin.wall_columns)
            except motion.LinkError:
                pass
        out = wall.capacity(db, self.wall_travel, known)
        out["ask_which"] = wall.ask_which(db)               # from the catalog: survives a restart (T-0226)
        if lost := self.calibration_lost(db):
            out["calibration_lost"] = lost
        return out

    def tray_opened(self, pocket: int) -> None:
        self.trays_open.add(pocket)
        self.not_opened.discard(pocket)
        if pocket != self.input:
            self._owe_look(pocket)
        self._set_height(pocket, None)
        if self.state == "IDLE":
            self._go("TRAY_OPEN", "tray_open")

    @passes_cancel_on
    @closes_stopped_reverify
    def tray_closed(self, pocket: int) -> None:
        """A tray is in. The one a card is held over (`TRAY_HELD`): the card is set down and its cycle finished, which may raise
        `Stop` for a jam or a loose card as any cycle (T-0377)."""
        self.trays_open.discard(pocket)
        if self.state == "TRAY_HELD":
            if pocket == self.over_tray["dst"]:
                self._tray_resume()
        elif self.state == "TRAY_OPEN" and not self.trays_open:
            self._go("IDLE", "trays_seated")
            self.look_at_tray()

    def _tray_in(self, pocket: int) -> bool:
        """The switch of a tray the head is about to be lowered into, read as a level in the middle of a cycle."""
        seated, pulled = self._tray_now(pocket)
        if seated and not pulled:
            self.trays_open.discard(pocket)
            return True
        if pocket not in self.trays_open:
            self.tray_opened(pocket)
        return False

    def _stands(self, src: int) -> bool:
        """After a pick from `src`: may its pile still be compared with what it was then? Read before every later touch of the
        source in the cycle (T-0487). Always for a storage or scratch pocket. A tray must be in and not have been out since: the pick
        stored its height, and only `tray_opened` takes that away (it may be back in with another pile, while the card waited
        in `TRAY_HELD`), or a restart of the service with the card on the cup, after which a tray that is in is believed as in all
        of recovery. If not, the tray is not touched, nothing is stored for it, and the caller says what it then knows."""
        return src not in self.trays or (self._tray_in(src) and (self._stored(src) is not None or src in self.not_opened))

    def _need_source_in(self, ctx: dict) -> None:
        """In `_pick`, nothing on the cup: a source tray that is out ends the cycle as if it had not begun. Nothing left the tray, so
        nothing is logged or marked, and the job asks again once it is in (T-0487)."""
        if ctx["src"] in self.trays and not self._tray_in(ctx["src"]):
            self.twin.lift()
            self._clear_journal()
            self._go("TRAY_OPEN", "tray_open")
            raise Stop("tray_open", ctx["src"])

    def _tray_now(self, pocket: int) -> tuple[bool, bool]:
        """(its switch reads seated, it has come out since the machine last asked). A Pi counts the pulls itself (`pi_inputs.py`,
        T-0395), so one between two reads is not missed; hardware without `tray_pulls`, the twin, has the first answer only."""
        seated = self.twin.tray_seated(pocket)
        count = getattr(self.twin, "tray_pulls", None)
        pulls = count(pocket) if count else 0
        pulled = pulls != self._pulls_seen.get(pocket, 0)
        self._pulls_seen[pocket] = pulls
        return seated, pulled

    def _hold_over_tray(self, ctx: dict):
        """The tray under the held card is out: no pile and no floor there. Nothing more is sent: the head is up, the pump on, the
        journal says `carrying`. No time limit (the firmware keeps its motors on while the pump runs, ICD-03 section 4)."""
        self.over_tray = ctx
        self._go("TRAY_HELD", "tray_open_held")
        raise Stop("tray_held", ctx["dst"])

    def _tray_resume(self) -> None:
        """The tray is in again: from above it on, as if the cycle had never waited. A card that was lost meanwhile, a firmware that
        restarted or a tray pulled again are met there as in any cycle."""
        ctx = self.over_tray
        self._go("TO_DST", "tray_seated")
        self._or_recover(self._set_down, ctx)
        if self.state == "IDLE" and not self.wall_known:         # as at start-up: the card had to be set down first
            self.count_wall()
        self.look_at_tray()                                      # owed if it was the retrieved one, with cards on it
        if self.state == "IDLE" and self.trays_open:             # another tray came out meanwhile
            self._go("TRAY_OPEN", "tray_open")

    @passes_cancel_on
    def watch_held_tray(self) -> None:
        """In `TRAY_HELD`: read the switches. No cycle will meet a switch that cannot be read, so that is a fault here."""
        try:
            self._read_tray_switches()
        except motion.LinkError as err:
            if self.state != "TRAY_HELD":                        # the card is down; the next cycle meets it
                raise
            self._no_answer(err)

    # ---- the retrieved and the reject tray after they were out (ICD-04 2b, ICD-05 3.5; STATE_MACHINE.md section 8; T-0342, T-0382)

    @property
    def tray_item(self) -> dict | None:
        """The open question about the retrieved tray."""
        return self.tray_items.get(self.output)

    def _owe_look(self, tray: int) -> None:
        """The tray came out, or may have while the service was off: if the catalog has cards on it, one look is
        owed before they are believed again. The height the pile had is kept from the first opening on, so a tray opened
        twice before it is settled is still compared with what was put there."""
        self.tray_items.pop(tray, None)                          # what a person was asked about has changed: look again
        if self._count(tray):
            with self.db:
                self.db.execute("INSERT OR IGNORE INTO service_tray_look VALUES (?1, (SELECT height_mm FROM "
                                "service_pocket_height WHERE pocket_id = ?1), ?2)", (tray, now()))

    def _look_owed(self, tray: int) -> bool:
        return self.db.execute("SELECT 1 FROM service_tray_look WHERE pocket_id = ?", (tray,)).fetchone() is not None

    def _tray_settled(self, tray: int) -> None:
        with self.db:
            self.db.execute("DELETE FROM service_tray_look WHERE pocket_id = ?", (tray,))

    @passes_cancel_on
    def look_at_tray(self, *trays: int) -> None:
        """`_look` at each of `trays` (none given: the retrieved and the reject tray), as far as the machine stays in `IDLE`."""
        for tray in trays or (self.output, self.reject):
            self._look(tray)

    def _look(self, tray: int) -> None:
        """What is left on a tray since it was out. Does nothing unless a look is owed, nothing runs, the tray is
        in, the covers are on and the retriever is not parked for "Add a column" (a person is at the end cap). Three ends:

        - *empty*: every card the catalog has there leaves it, all in one transaction (`_taken`);
        - *as it was*: nothing changes;
        - *anything else*, a look that could not finish included: `tray_items`, a person is asked (`tray_answered`).

        A tray's floor may lie SEAT_MM off after a seating (ICD-05 3.8), more than a card is thick, so near the floor the
        height cannot tell an empty tray from a card or two: the cup tries to pick there. A card that comes up is set down
        again where it was (a card felt under one delivered card is that card); it is in the journal meanwhile as a transfer from the tray to itself with no `card_id`, so that
        recovery puts it back and writes nothing. A pile that reads lower than it was by more than a touch's scatter is
        asked about, though the tray may only sit lower: a needless question costs a tap, a card taken unseen a wrong
        catalog. One that reads higher lost nothing, up to the two seatings compared (twice SEAT_MM)."""
        row = self.db.execute("SELECT height_mm FROM service_tray_look WHERE pocket_id = ?", (tray,)).fetchone()
        if row is None or tray in self.tray_items or self.state != "IDLE" or self.cover_event or self.parked:
            return
        cards = self._cards(tray)
        if not cards:                                            # taken off the catalog some other way
            self._tray_settled(tray)
            return
        try:
            if self.trays_open or not self.twin.tray_seated(tray) or self._cover_reads_open():
                return                                           # still owed
        except motion.LinkError as err:
            self._no_answer(err)
            return
        self._go("WALL", "look_at_tray")
        self.looking = tray
        try:
            measured, card = self._feel_tray(tray)
        except Stop:                                             # the card felt fell or jammed on its way back down, or the
            return                                               # tray went: the state says so, and the look is still owed
        except motion.HomeFailed:
            self._fault("home_failed")
            return
        except WallUncounted:
            self._fault("wall_count")
            return
        except MotionError as err:
            self._go("RECOVER", "motion_error")
            try:
                self._recover(err=err)                           # a card on the cup is set down on the tray again
            except Stop:
                return
            if self.state != "IDLE":
                return
            measured = card = None
        finally:
            self.looking = None
        if card is False:
            self._taken(tray, cards)
            return
        had = len(cards) * T if row[0] is None else row[0]
        if measured is not None and (card and len(cards) == 1 or -MISMATCH_MM <= measured - had <= 2 * SEAT_MM):
            self._tray_settled(tray)
            return
        job = self.db.execute("SELECT job_id FROM move_log WHERE card_id = ? ORDER BY seq DESC LIMIT 1", (cards[-1],)).fetchone()
        self.tray_items[tray] = {"opened_at": now(), "job_id": job[0],
                                 "cards_estimate": None if measured is None else max(1, round(measured / T))}

    def _feel_tray(self, tray: int, near: float = SEAT_MM) -> tuple[float | None, bool | None]:
        """In `WALL`: touch the tray and, within `near` of its floor, try to pick. Ends in `IDLE`. Returns the
        height (None: something stands in the mouth) and whether a card came up (None: too high to need trying). `Stop` if the
        tray was pulled out meanwhile."""
        t = self.twin
        self._ready()
        self._to_pocket(tray)
        for _ in range(PICK_ATTEMPTS):
            found, measured, _ = self._touch(tray, carrying=0)
            if found == "mouth" or measured > near:
                t.lift()
                self._go("IDLE", "tray_touched")
                return (None if found == "mouth" else measured), None
            self._journal(phase="picking", kind="transfer", card_id=None, src=tray, dst=tray, reason="look",
                          job_id=self._job_id, src_h0=measured)
            t.grip()
            t.lift()
            self.hook("felt")
            if t.vacuum_ok():
                self._set_height(tray, measured - T)
                self._journal(phase="carrying")
                self._go("CARRY", "card_on_tray")
                self._deliver(dict(self._inflight(), choose_dst=None))
                return measured, True
            t.release()
            if not self._tray_in(tray):                           # no card came up because the tray went, cards and all: not
                self._clear_journal()                             # taken. The look is owed until it is in (T-0487)
                self._go("TRAY_OPEN", "tray_open")
                raise Stop("tray_open", tray)
        self._clear_journal()
        self._go("IDLE", "tray_empty")
        return measured, False

    def _taken(self, tray: int, cards: list[int]) -> None:
        """A person took every card off the tray (ICD-05 3.5), all in one transaction with the end of the look, so a power cut
        leaves all or none. From the retrieved tray: one `checkout` row each, under the retrieval that brought it and that
        retrieval's deck. From the reject tray, under no job: a card whose printing or name is known is checked out to nobody's
        deck, so that intake knows it when it is fed in again (`_known`); one that was never read is written off (`remove`),
        because no reading could ever be matched to it and the card fed in again is a new one (T-0382)."""
        with self.db:
            for card_id in reversed(cards):                       # from the top, as a card leaves a pile (ICD-05 3.3)
                if tray == self.reject:
                    known = self.db.execute("SELECT 1 FROM card_identity WHERE card_id = ? AND outcome != 'none'", (card_id,)).fetchone()
                    self._move(card_id, "checkout" if known else "remove", tray, None, "taken")
                    self.hook("checking_out")
                    continue
                job_id, = self.db.execute("SELECT job_id FROM move_log WHERE card_id = ? ORDER BY seq DESC LIMIT 1", (card_id,)).fetchone()
                self.db.execute("INSERT INTO move_log (ts, card_id, kind, from_pocket, reason, job_id, deck_id) "
                                "VALUES (?, ?, 'checkout', ?, 'taken', ?, ?)", (now(), card_id, tray, job_id, self.deck_of(job_id, card_id)))
                self.hook("checking_out")
            self.db.execute("DELETE FROM service_tray_look WHERE pocket_id = ?", (tray,))
        catalog.rebuild_placement(self.db)
        self._sweep_photos()

    @passes_cancel_on
    def tray_answered(self, answer: str, tray: int | None = None) -> bool:
        """A person answers the `retrieved_tray_not_empty` item, or with `tray` the reject tray's (ICD-04 2b). `put_back`: every
        card is on the tray; nothing moves, nothing changes. `took_all`: look again, since only an empty tray lets the cards go
        from the catalog. Returns whether the item is closed."""
        tray = self.output if tray is None else tray
        if answer not in ("took_all", "put_back"):
            raise ValueError(f"no answer {answer!r}")
        if tray not in self.tray_items:
            raise Stop("busy")
        if answer == "put_back":
            del self.tray_items[tray]
            self._tray_settled(tray)
            return True
        if self.state != "IDLE":
            raise Stop("busy")
        self._need_cover_closed()
        self._trays_now()
        if self.state == "TRAY_OPEN":
            raise Stop("tray_open", tray)
        asked = self.tray_items.get(tray)                        # none: the switches, just read, showed the tray out and in
        if asked:
            self.tray_checking[tray] = asked                     # first, so that a request meanwhile never finds neither
            del self.tray_items[tray]
        try:
            self.look_at_tray(tray)
        finally:
            if tray in self.tray_items and asked:                # the same question again
                self.tray_items[tray]["opened_at"] = asked["opened_at"]
            self.tray_checking.pop(tray, None)
        if self.state != "IDLE":
            raise Stop(self._stopped_kind(), tray)
        return tray not in self.tray_items

    def _trays_now(self) -> None:
        """Waiting: read the tray switches, which may look at a tray. `Stop` if that ended with a person needed."""
        try:
            self._read_tray_switches()
        except motion.LinkError as err:                          # a switch read raised: no tray can be trusted (T-0156)
            self._no_answer(err)
        if self.state not in ("IDLE", "TRAY_OPEN"):
            raise Stop(self._stopped_kind(), self.output)

    def _need_trays_settled(self, kind: str, src: int, dst: int | None) -> None:
        """Before a cycle to or from the retrieved or the reject tray: its look is done and no person is being asked about it.
        Two rules more for the reject tray (T-0382). Its look is done before any cycle, because any may end there. And no card
        is taken from the feed tray while it is asked about: it may be one of those the person took, and the catalog would have
        it twice."""
        for tray in (self.output, self.reject):
            if tray not in (src, dst, self.reject):
                continue
            self.look_at_tray(tray)
            if self.state != "IDLE":
                raise Stop(self._stopped_kind(), tray)
            if tray in self.tray_items and (tray in (src, dst) or kind == "intake"):
                raise Stop("tray_unsettled", tray)

    def _read_tray_switches(self) -> None:
        """Before every cycle, read the three seated switches as levels. A tray pulled and pushed back between two reads
        is opened and closed here, one after the other."""
        for pocket in sorted(self.trays):
            seated, pulled = self._tray_now(pocket)
            if pocket not in self.trays_open and (pulled or not seated):
                self.tray_opened(pocket)
            if seated and pocket in self.trays_open:
                self.tray_closed(pocket)
        if self.state == "IDLE" and self.trays_open:             # it came out in a prompt or a fault, and is still out (T-0377)
            self._go("TRAY_OPEN", "tray_open")

    # ---- one card cycle ----------------------------------------------------------------------------

    def _cycle(self, kind: str, src: int, dst: int | None, *, card_id=None, reason=None, origin=None,
               choose_dst=None, job_id=None, force=False, snap=None) -> dict:
        """Pick the top card of `src` and place it. Returns what was logged; raises Stop otherwise. A count made inside
        the cycle is logged under `job_id` (T-0281)."""
        prev, self._job_id = self._job_id, job_id
        try:
            return self._one_cycle(kind, src, dst, card_id=card_id, reason=reason, origin=origin, choose_dst=choose_dst,
                                   job_id=job_id, force=force, snap=snap)
        finally:
            self._job_id = prev

    def _one_cycle(self, kind: str, src: int, dst: int | None, *, card_id, reason, origin, choose_dst, job_id,
                   force, snap=None) -> dict:
        if self.state in ("IDLE", "TRAY_OPEN"):
            self._trays_now()
        if self.state != "IDLE":
            raise Stop({"TRAY_OPEN": "tray_open", "TRAY_HELD": "tray_held", "COVER": "cover_open"}.get(self.state, "busy"))
        try:
            cover_open = self._cover_reads_open()
            self._count_kept()                                   # the firmware restarted while we waited (T-0235)
        except motion.LinkError as err:
            self._no_answer(err)
            raise Stop("fault", src)
        if (cover_open or self.cover_event) and self._job_cycles:   # opened between two cycles of this job (section 12)
            self._pause_for_cover("cover_opened_in_job")
            raise Stop("cover_open")
        if cover_open:                                           # open when the job was asked for: refused, nothing sent
            self._go("IDLE", "refused_cover")
            raise Stop("cover_open")
        self._job_cycles += 1
        if not self.wall_known:                                  # not counted since the cover loop opened, a restart
            self.count_wall(job_id)                              # that ended with a prompt, or a fault: count first
            if self.state != "IDLE":
                raise Stop(self._stopped_kind(), src)
        self._calibrate_lost(job_id)                             # before any touch: the cart may stand beside its pockets (T-0390)
        self._cover_touches()                                    # still owed: a prompt or a fault came between (T-0298)
        if self.state != "IDLE":
            raise Stop(self._stopped_kind(), src)
        self._need_trays_settled(kind, src, dst)
        self._held_touches()                                     # a resumed re-verify's hold and spare (T-0306)
        blocked = [p for p in (src, dst) if p is not None and p in self.unusable]
        if blocked:                                              # ICD-05 3.10: no cycle of any kind, forced or not
            self._go("IDLE", "refused_column")
            raise Stop("column", blocked[0])
        trusted = force or kind in ("reverify", "resolve")       # reverify and resolve pass the camera, so doubt does not block them
        unread = kind != "transfer" and self._cannot_read()
        if unread:                                               # nothing is filed at the station without both (T-0295, T-0324)
            self._go("IDLE", "refused_card_data" if unread == "no_card_data" else "refused_camera")
            raise Stop(unread)
        doubtful = [p for p in (src, dst) if p in self.suspect and p != self.input]
        if doubtful and not trusted:
            self._go("IDLE", "refused_suspect")
            raise Stop("suspect", doubtful[0])
        ctx = dict(kind=kind, card_id=card_id, src=src, dst=dst, origin=origin, reason=reason, job_id=job_id,
                   scryfall_id=None, confidence=None, candidates=None, read_reason=None, photo=None, choose_dst=choose_dst, force=force,
                   snap=snap)                                     # calibrate_camera: takes the picture; never in the journal
        self._owe_home(kind)
        def cycle(ctx):
            self._pick(ctx)
            return self._deliver(ctx)
        try:
            resumed = self._or_recover(cycle, ctx)
        except CalibrationLost:                                  # nothing was touched: from the start, which calibrates first
            return self._one_cycle(kind, src, dst, card_id=card_id, reason=reason, origin=origin, choose_dst=choose_dst,
                                   job_id=job_id, force=force, snap=snap)
        if resumed is None:
            raise Stop(self._stopped_kind(), src)
        return resumed

    def _or_recover(self, steps, ctx: dict) -> dict | None:
        """`steps(ctx)`, the rest of a cycle; after a motion error what recovery made of it: its result, or None (the state says)."""
        try:
            return steps(ctx)
        except WallUncounted:                                     # a silent restart before the grip, and no usable count
            self._fault("wall_count")                             # (T-0242): nothing is in flight
            return None
        except MotionError as err:
            self._go("RECOVER", "count_lost" if isinstance(err, CountLost) else "motion_error")
            return self._recover(ctx["choose_dst"], err)

    def _stopped_kind(self) -> str:
        """Why a cycle did not finish, for `Stop`: `cover_open` in `COVER`, `tray_open` in `TRAY_OPEN` (the look before it found
        its tray pulled out), else `fault` (the state says what next)."""
        return {"COVER": "cover_open", "TRAY_OPEN": "tray_open"}.get(self.state, "fault")

    def _pick(self, ctx: dict) -> None:
        t, src, kind = self.twin, ctx["src"], ctx["kind"]
        self._go("TO_SRC", "start")
        self._ready()                                             # a job after an idle park starts with HOME
        if self.calibration_lost():                               # which found a stall nobody had asked about (T-0390)
            self._go("IDLE", "calibration_lost")
            raise CalibrationLost()
        self._to_pocket(src)                                      # counts first after a silent restart (T-0242)
        if self.calibration_lost():                               # the look on that level change found a stall (T-0519): nothing touched yet
            self._go("IDLE", "calibration_lost")
            raise CalibrationLost()
        for attempt in range(PICK_ATTEMPTS):
            self._need_source_in(ctx)
            before = self._stored(src)
            known, slack = self.expected(src), SEAT_MM if self._new_seat(src) else MISMATCH_MM
            found, h0, _ = self._touch(src, carrying=0)
            if src in self.trays and found not in ("match", "unknown"):
                touched = self._stored(src)
                self._set_height(src, before)                     # pulled as the cup came down, that was the bay's floor: a look
                self._need_source_in(ctx)                         # owed must compare with the pile's height, not with it
                self._set_height(src, touched)
            if (kind == "transfer" and src in self.trays and found in ("floor", "mismatch") and self._count(src)
                    and abs(h0 - known) <= slack):
                found = "match"                                   # the tray sits higher or lower than before (ICD-05 3.8): the
                                                                  # first touch is the baseline, and a low pile is not the floor
            if found == "mouth":
                t.lift()
                self._mark(src, "jam", ctx["job_id"])
                self._clear_journal()
                self._go("IDLE", "touch_mouth")
                raise Stop("jam_at_source", src)
            if found == "floor" and src == self.input and h0 >= -FEED_MM:
                found = "match"                                   # the tray may sit low with a card on it: only a grip tells (T-0346)
            if found == "floor" and src == self.input:            # lower than any seat: the bay's floor, no tray (T-0104)
                t.lift()
                self._clear_journal()
                self._go("IDLE", "touch_floor_input")
                raise Stop("input_empty", src)
            if found == "floor" and kind == "reverify":
                t.lift()
                self._go("IDLE", "touch_floor_reverify")
                raise Stop("floor", src)
            if found == "floor" and self._count(src) == 0:
                t.lift()
                self._go("IDLE", "touch_floor_empty")
                raise Stop("empty", src)
            if found in ("mismatch", "floor"):
                if src == self.input:                             # the feed pile is not catalogued: doubt falls on where its last card went
                    self._mark(self._last_receiver(src), "height_mismatch", ctx["job_id"])
                elif kind not in ("reverify", "resolve") and not ctx.get("force"):
                    t.lift()
                    self._mark(src, "height_mismatch", ctx["job_id"])
                    self._mark(self._last_receiver(src), "height_mismatch", ctx["job_id"])
                    self._clear_journal()
                    self._go("IDLE", "touch_mismatch")
                    raise Stop("suspect", src)
                if found == "floor":                              # re-verify or resolve reached the floor unexpectedly
                    t.lift()
                    self._clear_journal()
                    self._go("IDLE", "touch_floor_empty")
                    raise Stop("empty", src)
            self._journal(phase="picking", kind=kind, card_id=ctx["card_id"], src=src, dst=ctx["dst"], origin=ctx["origin"],
                          reason=ctx["reason"], job_id=ctx["job_id"], src_h0=h0)
            self._go("GRIP", "touch_ok")
            t.grip()
            self.hook("gripped")
            t.lift()
            self.hook("lifted")
            if t.vacuum_ok():
                break
            t.release()
            if attempt < PICK_ATTEMPTS - 1:
                self.retries += 1
                self._go("TO_SRC", "no_vacuum_retry")
        else:
            self._need_source_in(ctx)                             # no card came up because the tray went: that says nothing
            self._clear_journal()
            if src == self.input and h0 <= FEED_MM:               # as low as an empty tray may read: this is how intake ends
                self._go("IDLE", "no_vacuum_input")
                raise Stop("input_empty", src, FEED_EMPTY)
            if src != self.input:
                self._mark(src, "pick_failed", ctx["job_id"])
            self._go("IDLE", "no_vacuum_final")
            raise Stop("missed", src)
        ctx["src_h0"] = h0
        self.moved += 1
        self._set_height(src, h0 - T)
        self._journal(phase="carrying")
        self._go("CARRY", "vacuum_ok")
        self.hook("carrying")

    def _cannot_read(self) -> str | None:
        """Why a card cannot be read at the photo station now, as the `Stop` kind and ICD-04 code; None when it can.
        Card data first: with neither, calibrating the camera would not let a card be read."""
        if self.station is None:                                 # the twin's oracle needs neither
            return None
        if self.station.index is None:
            return "no_card_data"
        return "camera_uncalibrated" if self.station.why_not() else None

    def _over_station(self, ctx: dict, read):
        """Carry the card to the station, make sure it is still there, and return what `read` says with the lights on."""
        self.twin.goto_station()                                  # a refusal here is CARRY -> RECOVER
        self._go("STATION", "at_station")
        self.hook("at_station")
        if not self.twin.vacuum_ok():
            self._nothing_picked(ctx)
            return self._loose(ctx, "vacuum_lost")
        answer = self._lit(read)
        if self.cover_event or self._cover_reads_open():          # daylight on the card: not believed. `COVER`, then the
            raise MotionError(None, "a cover came off with the card at the station: its picture is not used")   # station again
        return answer

    def _lit(self, read):
        """`read()` with the station's lights on: the camera reads nothing in the dark (ADR-0013)."""
        t = self.twin
        t.lights(True)
        try:
            answer = read()
        except motion.LinkError:                                  # already on the way to FAULT: if switching the lights
            with contextlib.suppress(motion.LinkError):           # off fails too, keep the first error, so a cancellation
                t.lights(False)                                   # still reaches the caller (T-0174)
            raise
        except BaseException:
            t.lights(False)
            raise
        t.lights(False)
        return answer

    def _deliver(self, ctx: dict) -> dict:
        """From CARRY to the logged place. Also the re-entry point when a restart finds the card still on the cup."""
        t, src, kind = self.twin, ctx["src"], ctx["kind"]
        if kind != "transfer" and ctx["scryfall_id"] is None and self._cannot_read():
            ctx["dst"], ctx["read_reason"] = self.reject, NOT_PHOTOGRAPHED      # held already, and the calibration or the card data went
            self._journal(dst=self.reject, read_reason=NOT_PHOTOGRAPHED)        # (a fault cleared, a restart): never read or file it (T-0295)
            self._go("TO_DST", "unread")
        elif kind != "transfer" and ctx["scryfall_id"] is None:
            read = t.visible_printing if self.station is None else self.station.identify    # ICD-06 stands here
            answer = self._over_station(ctx, read)
            printing, confidence, candidates = reading(answer)  # exact, name_only (filed, listed for review) or none
            ctx["scryfall_id"], ctx["confidence"], ctx["candidates"], ctx["read_reason"] = printing, confidence, candidates, reading_reason(answer)
            ctx["photo"] = self.station and self.station.photo(answer)
            if printing is None:
                ctx["dst"] = self.reject
            elif ctx.get("choose_dst"):
                ctx["dst"] = ctx["choose_dst"](printing)
            self._journal(scryfall_id=printing, confidence=ctx["confidence"], candidates=candidates,
                          read_reason=ctx["read_reason"], photo=ctx["photo"], dst=ctx["dst"])
            self._go("TO_DST", "identified" if printing else "unidentified")
            self.hook("photographed")
        elif ctx.get("snap"):                                     # a card held for a calibration picture (T-0295)
            self._over_station(ctx, ctx["snap"])
            self._go("TO_DST", "pictured")
        else:
            self._go("TO_DST", "travel")
        return self._set_down(ctx)

    def _set_down(self, ctx: dict) -> dict:
        """In TO_DST, from the travel to the destination on. Also where a card held over an open tray goes on (`_tray_resume`)."""
        t, src, kind = self.twin, ctx["src"], ctx["kind"]
        blocked = 0
        if self.calibration_lost():
            self._set_down_for_calibration(ctx)
        while True:
            dst = ctx["dst"]
            try:
                self._to_pocket(dst, carrying=True)               # CountLost after a silent restart (T-0242)
            except CountLost:
                if not t.vacuum_ok() or self.cover_event:         # a restart: the pump stopped and the card fell. Or the
                    raise                                         # service was told of the loop: `COVER` first (T-0298)
                self._set_down_for_count(ctx)                     # the cover loop opened: the card is still held (T-0281)
                continue
            self.hook("over_dst")
            if not t.vacuum_ok():
                self._nothing_picked(ctx)
                return self._loose(ctx, "vacuum_lost")
            if dst in self.trays and not self._tray_in(dst):      # never lowered into an open tray (T-0377)
                self._hold_over_tray(ctx)
            new_seat = self._new_seat(dst)
            found, measured, delta = self._touch(dst, carrying=1)
            if found != "mouth" and dst in self.trays:            # from here the card is on the tray, whatever stops: recovery
                self._journal(dst_h=measured)                     # compares its touch with this one (ICD-05 3.6, T-0347)
            self.hook("at_dst_down")
            if dst in self.trays and not self._tray_in(dst):      # pulled from under the card as it came down
                if t.vacuum_ok():                                 # still on the cup: nothing was set down
                    t.lift()
                    self._journal(dst_h=None)
                    self._hold_over_tray(ctx)
                self.trays_open.discard(dst)                      # the card went with it: the next cycle's read finds the tray out,
                self._pulls_seen.pop(dst, None)                   # or back in and pulled since (T-0395)
            if found != "mouth":
                break
            if not t.vacuum_ok():                                 # the mouth stripped the card off the cup
                t.release()
                t.lift()
                self._mark(dst, "jam", ctx["job_id"])
                self._journal(phase="jammed", at_pocket=dst)
                self._go("JAMMED", "touch_mouth_card_lost")
                raise Stop("jam", dst)
            t.lift()                                              # card still held: something else is in the way
            blocked += 1
            if blocked == 1:
                self._go("TO_DST", "touch_mouth_card_held")
                continue
            self._mark(dst, "obstructed", ctx["job_id"])
            if dst == self.reject:                                # nowhere left: set it down where it is and ask for help
                t.touch()
                t.release()
                t.lift()
                self._journal(phase="jammed", at_pocket=dst)
                self._go("JAMMED", "reject_blocked")
                raise Stop("jam", dst)
            ctx["dst"], ctx["reason"] = self.reject, "reject"
            ctx.pop("then", None)                                 # a card set down for a count goes no further from the tray
            self._journal(dst=self.reject)
            self._go("TO_DST", "divert_to_reject")
        t.release()
        self.hook("released")
        t.lift()
        unsure = self._nothing_picked(ctx, None if new_seat else delta)
        was_suspect = src in self.suspect
        source_right = False
        if unsure and new_seat:                                   # a card or none, on a tray that may sit a card off, and the feed
            found, delta = "mismatch", 0                          # tray is out: logged as a card, and doubted (T-0487)
        elif found == "mismatch" and new_seat:
            found, delta, source_right = self._settle_seat(ctx, measured, delta)
            if source_right and self._look_owed(dst):              # a person had the tray while the card was held
                found = "match"                                   # over it: the look asks what they took, no doubt beside it (T-0377)
        if found == "mismatch":
            if not self._uncatalogued(ctx):                       # two calibration cards at once: nothing in the catalog is in doubt
                self._mark(dst, "height_mismatch", ctx["job_id"])
            if delta >= 1 and not source_right:                   # extra cards arrived: they came off the source with this one
                if src != self.input:
                    self._mark(src, "height_mismatch", ctx["job_id"])
                if self._stored(src) is not None:                 # not a tray that came out: it keeps no height
                    self._set_height(src, self.expected(src) - delta * T)
        if kind == "transfer" and was_suspect:                    # T-0041 rule (c); only reachable by a forced move
            self._mark(dst, "spread", ctx["job_id"])
        if kind == "resolve" and self.resolve_base is not None:   # one card or two? before the catalog is written (T-0403)
            at_src = self._probe(src) if self._stands(src) else None      # a tray only if a caller files there: no job does
            if at_src is not None:
                self._set_height(src, at_src if at_src <= self._mouth(src) else None)
            ctx["cards"] = self._one_or_two(ctx, at_src)
        card_id = self._log(ctx, delta if found == "mismatch" else 0, measured)
        self._go("IDLE", "placed" if found != "mismatch" else "placed_mismatch")
        placed = dict(card_id=card_id, dst=dst, printing=ctx["scryfall_id"], delta=delta if found == "mismatch" else 0,
                      cards=ctx.get("cards"))
        if ctx.get("then") is not None:
            return self._carry_on(ctx, placed)
        return placed

    def _nothing_picked(self, ctx: dict, delta: int | None = None) -> bool:
        """Vacuum with no card (T-0346): the cup sealed on the feed tray's bare floor, or its line is blocked. Only asked of a
        pick made as low as an empty tray may read, and only when no camera reading vouches for a card. The pump is stopped
        and the feed tray touched again: as high as before the pick means nothing left it, so nothing is logged and intake
        ends. One card lower: there was a card, and this returns. A motion error here is recovered from the journal.

        The feed tray out, now or since the pick (T-0487): it is not touched. `delta` is what the touch that set the card
        down read against that pocket's stored height, None where there was none: one card lower than it should be is the
        height from before, so the cup came down bare and nothing is logged. Else True if nobody knows whether there was a card."""
        src, h0 = ctx["src"], ctx["src_h0"]
        if src != self.input or h0 > FEED_MM or ctx["scryfall_id"] is not None:
            return False
        if not self._stands(src):
            if delta != -1:
                return delta is None
            self._clear_journal()
            self._go("IDLE", "nothing_picked")
            raise Stop("tray_open", src)                          # not `input_empty`: the pile is with the person
        self.twin.release()
        at_src = self._probe(src)
        if h0 - at_src > T / 2:
            return False
        self._set_height(src, at_src)
        self._clear_journal()
        self._go("IDLE", "nothing_picked")
        raise Stop("input_empty", src, FEED_EMPTY)

    def _settle_seat(self, ctx: dict, measured: float, delta: int) -> tuple[str, int, bool]:
        """The first card on a tray since it was put back read off by more than a touch's scatter: the tray sits
        differently, or two cards came. The source tells them apart (ICD-05 3.8): one empty-cup touch there says how many
        cards left it beyond the one planned. None, and the reading within SEAT_MM of one card: the tray's new baseline, no
        doubt. One or more, and the reading within SEAT_MM of that many: that many, whatever the reading alone would round
        to. Anything else stands as it was read, and the third value says whether the source lost just its one card: then
        only the tray is in doubt. A motion error here is recovered from the journal like any in the cycle:
        the card is down and not yet logged.

        The source is a tray that is out, now or since the pick (T-0487): only the reading is left. Two cards would read a card
        higher, so where that is past SEAT_MM of a seat, one came: the baseline, no doubt. Else one card on a tray that sits high
        and two on one that sits low read alike, and the tray is doubted."""
        src, dst = ctx["src"], ctx["dst"]
        if not self._stands(src):
            off = measured - (self._count(dst) + 1) * T
            return ("match", 0, False) if -SEAT_MM <= off < T - SEAT_MM else ("mismatch", delta, False)
        at_src = self._probe(src)
        gone = ctx["src_h0"] - T - at_src                         # beyond the one card
        extra = round(gone / T)
        off = measured - (self._count(dst) + 1 + extra) * T
        whole = abs(gone - extra * T) <= MISMATCH_MM
        if extra >= 0 and whole and abs(off) <= SEAT_MM:
            return ("mismatch", extra, False) if extra else ("match", 0, True)
        return "mismatch", delta, whole and extra == 0

    def _one_or_two(self, ctx: dict, at_src: float | None) -> int | None:
        """A `resolve` has taken the top card (or the pair again) off a pocket that read one card high; `at_src` is that
        pocket's touch since. As high as before it received anything (`resolve_base`): nothing is left of what it received,
        so 1, the catalog's one row for it moves on. One card higher: the first card is still there, so 2, the one just moved
        is another card. Anything else: None, nobody knows (T-0403).

        `resolve_base` is itself one noisy touch, and one read too low is how a single card comes to look like two, here
        again. The camera shares none of that. One card cannot be read as two different ones: None. And two cards it cannot
        tell apart must read nearly the whole card higher (COPY_MM), since one card seen twice looks the same."""
        if at_src is None:                                       # a tray that is out: not touched
            return None
        above = at_src - self.resolve_base
        alike = ctx["scryfall_id"] is None or self._seen_again(ctx)
        if abs(above) <= MISMATCH_MM:
            return 1 if alike else None
        return 2 if T - (COPY_MM if alike else MISMATCH_MM) <= above <= T + MISMATCH_MM else None

    def _seen_again(self, ctx: dict) -> bool:
        """Did the camera read the card a `resolve` has taken off its pocket as what may be the card logged last on it? The
        catalog must not have that card's move yet. A card it could not read: False."""
        read = ctx["scryfall_id"] and self._options(ctx["scryfall_id"], ctx.get("candidates"))
        top = self._top(ctx["src"])                              # a person may have corrected it since its photo (T-0446)
        first = {o for (o,) in self.db.execute("SELECT scryfall_id FROM card_option WHERE card_id = ? UNION "
                                               f"SELECT scryfall_id FROM {MISREAD} WHERE card_id = ?", (top, top))}
        return bool(read) and not first.isdisjoint(read)

    def _set_down_for_count(self, ctx: dict) -> None:
        """A card still held, on its way to a pocket beyond the starter, and the firmware has no count: the cover loop
        opened and closed under the cycle (ICD-03 section 4: the head held, the pump on, not homed, `_CC.wall_columns` 0).
        `MEASURE_WALL` refuses a held card (ICD-03 section 1), and the firmware refuses the pocket until it counts, so the
        card is set down in the starter first: `HOME` (a held card stays on the cup), then a scratch pocket, the one
        on the source's level first (`_scratch_free`), else the reject tray. Once it is placed and logged there, `_carry_on` counts and
        moves it on to where it was going. The journal follows the new destination, so a restart on the way recovers as
        for any move to that pocket (T-0281, judgment call)."""
        park = self._scratch_free(ctx["src"])
        self.must_home = True
        self._ready()
        if park is None:                                         # nowhere in the starter to wait: the reject tray, and stop there
            ctx["dst"], ctx["reason"] = self.reject, "reject"
            ctx.pop("then", None)
        else:
            ctx["then"], ctx["dst"] = ctx["dst"], park
        self._journal(dst=ctx["dst"])
        self._go("TO_DST", "count_lost_held")
        if self._jobs and self.touched is None:                  # nobody told the service: this is how it learns that the
            self._owe_touches()                                  # loop opened, so the touches are owed all the same (T-0298)

    def _set_down_for_calibration(self, ctx: dict) -> None:
        """Recovery's `HOME` found that the track motor had stalled, with a card on the cup (T-0390). `CAL_TOUCH` refuses a held
        card, so it is set down first, in a scratch pocket (`_scratch_free`): they are in the rear row, where a turned bridge shifts the cup by a
        sixth of what it does in front. `_carry_on` then moves it to where it was going, and that cycle calibrates first. A
        card on its way to scratch goes there; so does a calibration card, which has no catalog row, to its tray. With no
        scratch pocket free of doubt the card goes to its destination as it is: there is no better place."""
        if ctx["dst"] in self.scratch or "then" in ctx or self._uncatalogued(ctx):
            return
        park = self._scratch_free(ctx["src"], but={ctx["src"]})
        if park is None:
            return
        ctx["then"], ctx["dst"] = ctx["dst"], park
        self._journal(dst=park)
        self._go("TO_DST", "calibration_lost_held")

    def _carry_on(self, ctx: dict, placed: dict) -> dict:
        """The second half of `_set_down_for_count` and `_set_down_for_calibration`: the card lies on top of the scratch pocket and is catalogued there.
        A transfer from there to where it was going, which counts first as every cycle does after the firmware lost its
        count. Returns that move, with the identification the first half made."""
        trusted = ctx.get("force") or ctx["kind"] in ("reverify", "resolve")
        moved = self._cycle("transfer", placed["dst"], ctx["then"], card_id=placed["card_id"],
                            reason=ctx["reason"] or "transfer", job_id=ctx["job_id"], force=bool(trusted))
        return dict(moved, printing=placed["printing"], cards=None if placed["delta"] else placed["cards"])

    def _loose(self, ctx: dict, signal: str) -> dict:
        """The card left the cup somewhere that is not a pocket the machine can name."""
        with self.db:
            if ctx["card_id"] is not None:
                self._move(ctx["card_id"], "correction", ctx["src"], None, "dropped", ctx["job_id"])
            self.db.execute("UPDATE service_inflight SET phase = 'loose'")
        catalog.rebuild_placement(self.db)
        self.twin.release()
        self._go("LOOSE", signal)
        raise Stop("loose", ctx["src"])

    # ---- catalog writes ----------------------------------------------------------------------------

    def _move(self, card_id, kind, src, dst, reason, job_id=None) -> None:
        self.db.execute("INSERT INTO move_log (ts, card_id, kind, from_pocket, to_pocket, reason, job_id) VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (now(), card_id, kind, src, dst, reason, job_id))

    def _new_card(self, printing, confidence, candidates=None, why=None) -> int:
        card_id = self.db.execute("INSERT INTO card (created_at) VALUES (?)", (now(),)).lastrowid
        self._ident(card_id, printing, confidence, candidates, why)
        return card_id

    def _printing_row(self, printing: str) -> None:
        """The `printing` row an identity points at, from the card data in use (T-0351). It has the name, the set and the number;
        what it lacks is empty, and `oracle_id` is `name:<name>`, which groups a card's printings as Scryfall's would (ICD-05
        3.1). With no card data (the twin's oracle, a re-verify's old id) a row that is there stays, and a new one is named by its id."""
        about = self.station and self.station.printing(printing)
        if not about:
            self.db.execute("INSERT OR IGNORE INTO printing VALUES (?, ?, ?, 'twin', 'Twin', '0', 'en', 'normal', '2026-01-01')", (printing,) * 3)
            return
        catalog_file.printing_row(self.db, printing, about)

    def _name_printings(self) -> None:
        """At start: every printing the catalog names, as the card data in use has it. Catalogs made before T-0351 hold ids for
        names, and an update of the card data may correct one."""
        with self.db:
            for (printing,) in self.db.execute("SELECT scryfall_id FROM printing").fetchall():
                if self.station.printing(printing):
                    self._printing_row(printing)

    def _ident(self, card_id, printing, confidence, candidates=None, why=None) -> None:
        """One `ident_log` row; for a `name_only` reading (`candidates`, ICD-05 3.4) `printing_sure` 0 and one
        `ident_candidate` row per printing it may be, best first. `why`: `reading_reason`'s words."""
        ids = json.loads(candidates) if candidates else []
        for one in {*ids, printing} - {None}:
            self._printing_row(one)
        seq = self.db.execute("INSERT INTO ident_log (ts, card_id, scryfall_id, source, confidence, printing_sure, reason) "
                              "VALUES (?, ?, ?, 'vision', ?, ?, ?)", (now(), card_id, printing, confidence, 0 if ids else 1, why)).lastrowid
        self.db.executemany("INSERT INTO ident_candidate (ident_seq, rank, scryfall_id) VALUES (?, ?, ?)",
                            [(seq, rank, other) for rank, other in enumerate(ids)])

    def _migrate(self) -> None:
        """`CREATE TABLE IF NOT EXISTS` adds no column to a table that is already there: a database made before T-0085
        has a `service_inflight` without `candidates` (T-0193), one made before T-0268 a `service_pocket_cal` without
        `floor_top_z`, one made before T-0347 a `service_inflight` without `dst_h`, one made before T-0360 a `service_job` without `detail`,
        one made before T-0383 no place for a reading's reason. Add what ICD-05 has and the table lacks."""
        have = {r[1] for r in self.db.execute("PRAGMA table_info(service_inflight)")}
        if "candidates" not in have:
            with self.db:
                self.db.execute("ALTER TABLE service_inflight ADD COLUMN candidates TEXT")
        if "dst_h" not in have:
            with self.db:
                self.db.execute("ALTER TABLE service_inflight ADD COLUMN dst_h REAL")
        for table, column in (("ident_log", "reason"), ("service_inflight", "read_reason"), ("service_reverify_read", "read_reason")):
            if column not in {r[1] for r in self.db.execute(f"PRAGMA table_info({table})")}:       # T-0383: what was read before has none
                with self.db:
                    self.db.execute(f"ALTER TABLE {table} ADD COLUMN {column} TEXT")
        for table in ("service_inflight", "service_reverify_read"):
            if "photo" not in {r[1] for r in self.db.execute(f"PRAGMA table_info({table})")}:      # T-0454
                with self.db:
                    self.db.execute(f"ALTER TABLE {table} ADD COLUMN photo TEXT")
        if any(r[1] == "scryfall_id" and r[3] for r in self.db.execute("PRAGMA table_info(service_reverify_read)")):
            columns = ", ".join(r[1] for r in self.db.execute("PRAGMA table_info(service_reverify_read)"))
            with self.db:                              # T-0499: no statement takes a NOT NULL off, so the table is made again, every reading kept
                self.db.execute("BEGIN IMMEDIATE")
                self.db.execute("ALTER TABLE service_reverify_read RENAME TO service_reverify_read_old")
                self.db.execute(re.search(r"CREATE TABLE IF NOT EXISTS service_reverify_read .*?\n\);", SERVICE_DDL, re.S)[0])
                self.db.execute(f"INSERT INTO service_reverify_read ({columns}) SELECT {columns} FROM service_reverify_read_old ORDER BY seq")
                self.db.execute("DROP TABLE service_reverify_read_old")
        have = {r[1] for r in self.db.execute("PRAGMA table_info(service_pocket_cal)")}
        if "floor_top_z" not in have:                  # a record made before T-0268: rule 2 reads its top_z instead
            with self.db:
                self.db.execute("ALTER TABLE service_pocket_cal ADD COLUMN floor_top_z REAL")

        have = {r[1] for r in self.db.execute("PRAGMA table_info(service_job)")}
        if "detail" not in have:                       # T-0360
            with self.db:
                self.db.execute("ALTER TABLE service_job ADD COLUMN detail TEXT")

        have = {r[1] for r in self.db.execute("PRAGMA table_info(service_tray_look)")}
        if "pocket_id" not in have:                    # made before T-0382: its one row was the retrieved tray's
            with self.db:
                self.db.execute("BEGIN IMMEDIATE")
                rows = self.db.execute("SELECT pocket_id, height_mm, ts FROM service_tray_look, pocket WHERE role = 'output'").fetchall()
                self.db.execute("DROP TABLE service_tray_look")
                self.db.execute(re.search(r"CREATE TABLE IF NOT EXISTS service_tray_look .*?\n\);", SERVICE_DDL, re.S)[0])
                self.db.executemany("INSERT INTO service_tray_look VALUES (?, ?, ?)", rows)

        have = self.db.execute("SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'service_job'").fetchone()
        if "'tidy'" not in have[0]:                    # T-0384: no statement changes a `CHECK`, so the table is made again, every row kept
            columns = ", ".join(r[1] for r in self.db.execute("PRAGMA table_info(service_job)"))
            with self.db:
                self.db.execute("BEGIN IMMEDIATE")
                self.db.execute("ALTER TABLE service_job RENAME TO service_job_old")
                self.db.execute(re.search(r"CREATE TABLE IF NOT EXISTS service_job .*?\n\);", SERVICE_DDL, re.S)[0])
                self.db.execute(f"INSERT INTO service_job ({columns}) SELECT {columns} FROM service_job_old ORDER BY seq")
                self.db.execute("DROP TABLE service_job_old")  # its index goes with it
                self.db.execute(re.search(r"CREATE UNIQUE INDEX IF NOT EXISTS service_job_open .*?;", SERVICE_DDL)[0])

        self._migrate_check_log()

    def _migrate_check_log(self) -> None:
        """No statement changes a `CHECK` on a table that exists, so a catalog made before a cause joined ICD-05 3.6
        (`reverify_stopped`, T-0291) refuses that mark, inside start-up too. Rebuild `pocket_check_log` from the ICD's own
        statements, every row and `seq` kept, in one transaction (T-0298). The views that read it are dropped and made
        again as they were, because SQLite will not rename a table under a view that names a missing one."""
        icd = sqlite3.connect(":memory:")
        icd.executescript(catalog._block("sql"))
        parts = "SELECT type, sql FROM sqlite_master WHERE tbl_name = 'pocket_check_log' AND sql IS NOT NULL ORDER BY type = 'table' DESC"
        want = icd.execute(parts).fetchall()
        icd.close()
        have = self.db.execute("SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'pocket_check_log'").fetchone()
        causes = lambda sql: set(re.findall(r"'(\w+)'", sql))
        if have is None or causes(want[0][1]) <= causes(have[0]):
            return
        views = self.db.execute("SELECT name, sql FROM sqlite_master WHERE type = 'view' ORDER BY rowid").fetchall()
        self.db.commit()
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            for name, _ in views:
                self.db.execute(f"DROP VIEW {name}")
            self.db.execute(want[0][1].replace("pocket_check_log", "pocket_check_log_new", 1))
            self.db.execute("INSERT INTO pocket_check_log_new (seq, ts, pocket_id, event, cause, job_id) "
                            "SELECT seq, ts, pocket_id, event, cause, job_id FROM pocket_check_log ORDER BY seq")
            self.db.execute("DROP TABLE pocket_check_log")       # its index and append-only triggers go with it
            self.db.execute("ALTER TABLE pocket_check_log_new RENAME TO pocket_check_log")
            for _, sql in want[1:] + views:
                self.db.execute(sql)

    @staticmethod
    def _options(printing, candidates) -> list[str]:
        """The printings a reading allows: the candidate list of a `name_only` reading, else the one printing."""
        return json.loads(candidates) if candidates else [printing]

    @staticmethod
    def _passes(printing, candidates) -> tuple:
        """The order in which a reading is matched (ICD-05 3.4, T-0241). An `exact` reading is first matched only against
        cards already `exact` as that printing, through every step of its rule; only if none of them is there is it
        matched against everything, `name_only` cards included (which it then settles). So an exact reading never
        settles a `name_only` card while an exact card of that printing is waiting to be found or returned. A `name_only`
        reading settles nothing and has one pass."""
        return (printing, None) if candidates is None and printing is not None else (None,)

    def _match(self, ids: list[str], rows_sql: str, params: tuple, order: str, sure: str | None = None,
               of: str = "card_option"):
        """The best catalogued card a reading allowing `ids` (best first) can be, among `rows_sql`'s rows (a SELECT with
        a `card_id` column). A card may be any of its `card_option` printings (ICD-05 3.4, T-0193: a `name_only` card is
        any of its candidates, not only its best guess). Lowest score first, the score being the smallest sum of the two
        ranks over the printings they share, then `order` (the rule's own preference). With `sure`, only cards whose
        identity is `exact` as that printing count (`_passes`, T-0241). With `of` MISREAD or MISNAMED a card a person corrected
        is instead what the camera took it for before (T-0446). Returns the row or None."""
        reading = ",".join("(?, ?)" for _ in ids)
        score = (f"(SELECT MIN(o.rank + r.column2) FROM {of} o JOIN (VALUES {reading}) r ON r.column1 = o.scryfall_id "
                 "WHERE o.card_id = x.card_id)")
        flat = tuple(v for rank, i in enumerate(ids) for v in (i, rank))
        only = ("AND card_id IN (SELECT card_id FROM card_identity WHERE outcome = 'exact' AND scryfall_id = ?) "
                if sure is not None else "")
        return self.db.execute(f"SELECT * FROM (SELECT x.*, {score} AS score FROM ({rows_sql}) x) "
                               f"WHERE score IS NOT NULL {only}ORDER BY score, {order} LIMIT 1",
                               flat + tuple(params) + ((sure,) if sure is not None else ())).fetchone()

    @staticmethod
    def _said_before(candidates) -> str:
        """Outside its own pocket, what makes a reading a corrected card's old misreading (ICD-05 3.4, T-0446): an unsure
        reading, any printing it was taken for; an `exact` one, only a printing the camera named first. A sure reading of a
        printing that was merely among the candidates is better evidence of another card."""
        return MISREAD if candidates else MISNAMED

    def _missing(self, printing, candidates=None, sure=None, of="card_option") -> int | None:
        """A catalogued card this reading can be (`_match`) that the machine lost track of (ICD-05 `missing`: last
        move a correction to outside); the oldest of the best-scored."""
        row = self._match(self._options(printing, candidates), "SELECT card_id, lost_seq FROM missing", (), "lost_seq", sure, of)
        return row and row[0]

    def _known(self, printing, candidates) -> tuple:
        """Intake (ICD-05 3.5, 3.7): the card a reading is, if catalogued and out of the wall: a missing card, then the
        oldest open checkout, in `_passes` order; when none is, the same two among the cards a person corrected, by what
        the camera said of them before (T-0446). Returns (card_id, reason) or (None, None)."""
        for sure, of in [*((s, "card_option") for s in self._passes(printing, candidates)), (None, self._said_before(candidates))]:
            card_id = self._missing(printing, candidates, sure, of)
            if card_id is not None:
                return card_id, "found"
            row = self._match(self._options(printing, candidates), "SELECT card_id, out_seq FROM checkout", (), "out_seq", sure, of)
            if row:
                return row[0], "return"
        return None, None

    def _ident_known(self, card_id, printing, confidence, why=None) -> None:
        """Intake: an `exact` reading of a card already catalogued is logged, except where its row would undo a person's
        answer (the card was found by its old misreading), or would settle a `name_only` card for good while a corrected card
        that is out too was read as that printing before, and so may be the one fed in (ICD-05 3.4, T-0446)."""
        own, outcome = self.db.execute("SELECT scryfall_id, outcome FROM card_identity WHERE card_id = ?", (card_id,)).fetchone()
        if outcome == "name_only":
            out = "SELECT card_id FROM missing UNION SELECT card_id FROM checkout"
            if self._match([printing], out, (), "card_id", of=MISNAMED):
                return
        elif own != printing:
            return
        self._ident(card_id, printing, confidence, why=why)

    def _settle(self, card_id, printing, confidence, candidates, why=None) -> None:
        """An `exact` reading of a card already catalogued: a `name_only` card is settled by it (ICD-05 3.4, T-0193);
        an `exact` card gets nothing new. A `name_only` reading never downgrades anything."""
        if candidates is None and printing is not None:
            outcome = self.db.execute("SELECT outcome FROM card_identity WHERE card_id = ?", (card_id,)).fetchone()
            if outcome and outcome[0] == "name_only":
                self._ident(card_id, printing, confidence, why=why)

    def _log(self, ctx: dict, delta: int, measured: float | None = None) -> int:
        """One transaction: the move row, the identification, the destination's new height, the cleared journal.
        Then placement is the replay."""
        kind, src, dst, printing, job = ctx["kind"], ctx["src"], ctx["dst"], ctx["scryfall_id"], ctx["job_id"]
        candidates, why = ctx.get("candidates"), ctx.get("read_reason")       # a name_only reading's (ICD-05 3.4), else None; and why
        photo = ctx.get("photo")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")                    # no card is written off between being chosen here and moved (T-0454)
            if self._uncatalogued(ctx):                           # it was only pictured: a person takes it from the tray
                card_id = None
            elif kind == "transfer":
                card_id = ctx["card_id"]
                self._move(card_id, "transfer", src, dst, ctx["reason"], job)
            elif kind == "resolve" and ctx.get("cards") != 2 and (delta >= 1 or ctx.get("cards") == 1 or self._seen_again(ctx)):
                # There was only the one card (T-0403), or the pair came up together again. Either way the camera saw the
                # card already logged a second time: move its catalog row, add nothing. So too when nobody knows and the camera
                # saw what may be the same card (T-0492): a re-verify adds a card it finds, but cannot tell that a row was never one.
                card_id = self._top(src)
                self._move(card_id, "transfer", src, dst, "resolve", job)
            elif kind == "intake" or (kind == "resolve" and ctx["origin"] is None) or printing is None:
                card_id = how = None
                if printing:                                      # a card the machine lost, then (ICD-05 3.5) the oldest open checkout
                    card_id, how = self._known(printing, candidates)
                if card_id is None:
                    card_id = self._new_card(printing, ctx["confidence"], candidates, why)
                    how = ctx["reason"] or ("file" if printing else "reject")
                elif candidates is None:                          # a name_only reading never downgrades a catalogued identity
                    self._ident_known(card_id, printing, ctx["confidence"], why)
                self._move(card_id, "intake", None, dst, how, job)
                if printing is None and kind in ("reverify", "resolve"):       # matched to nothing, but it had its place in the pocket (T-0499)
                    self._keep_read(ctx["origin"], card_id, "new", None, None, None, why, photo, kind == "resolve")
            else:
                card_id = self._log_found(ctx["origin"], printing, dst, ctx["confidence"], job, candidates, lay_on=kind == "resolve", why=why, photo=photo)
            if photo and card_id is not None and not self.db.execute(
                    "SELECT 1 FROM service_reverify_read WHERE photo = ? AND step != 'new'", (photo,)).fetchone():
                self._photo_of(card_id, photo)                    # a re-verify's floor says which card such a reading was
            if measured is not None:
                self.db.execute("INSERT OR REPLACE INTO service_pocket_height VALUES (?, ?, ?)", (dst, measured, now()))
            if not self._uncatalogued(ctx):                       # a look still owed compares with the pile this card is on
                self.db.execute("UPDATE service_tray_look SET height_mm = height_mm + ? WHERE pocket_id = ?", (T, dst))
            self.db.execute("DELETE FROM service_inflight")
        catalog.rebuild_placement(self.db)
        if photo:
            self._sweep_photos(whole=False)
        return card_id

    def _photo_of(self, card_id: int, photo: str) -> None:
        """In the caller's transaction: this is the card's photo now (ICD-05 3.14)."""
        self.db.execute("INSERT OR REPLACE INTO service_photo (card_id, file, ts) VALUES (?, ?, ?)", (card_id, photo, now()))

    def _sweep_photos(self, whole: bool = True) -> None:
        if self.station is not None:
            self.station.photos.sweep(self.db, whole)

    def _log_found(self, origin: int, printing: str, dst: int, confidence, job, candidates=None, lay_on=False, why=None, photo=None) -> int:
        """Re-verify: the camera saw `printing` come out of `origin`. Decide which catalog card it is (R5: copies are
        interchangeable). A `name_only` reading matches any of its candidates (ICD-05 3.4). This is the card-by-card
        guess; the reading is also kept in the re-verify's `service_reverify_read`, the settle waits, and the floor matches all of
        the pocket's readings at once (`_rematch`, T-0280). So is that of the card in flight when it stopped, logged after a
        jam, a fault or a restart: if the re-verify goes on, its floor has that one too (T-0306)."""
        ids = self._options(printing, candidates)
        card_id, step = self._pick_found(origin, printing, dst, ids, candidates, confidence, job, why)
        self._keep_read(origin, card_id, step, printing, confidence, candidates, why, photo, lay_on)
        # Placed card by card it settles nothing: only the floor's match may settle (T-0291).
        return card_id

    def _keep_read(self, origin, card_id, step, printing, confidence, candidates, why, photo, lay_on) -> None:
        """In the caller's transaction: one more reading of the re-verify of `origin`, if one is open."""
        if self.db.execute("SELECT 1 FROM service_reverify JOIN service_reverify_start USING (pocket_id) WHERE pocket_id = ?", (origin,)).fetchone():
            self.db.execute("INSERT INTO service_reverify_read (card_id, step, scryfall_id, confidence, candidates, read_reason, photo, lay_on) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                            (card_id, step, printing, confidence, candidates, why, photo, lay_on))

    def _pick_found(self, origin, printing, dst, ids, candidates, confidence, job, why=None) -> tuple:
        """`_log_found`'s rule, step by step; writes the move. Returns (card_id, step): pocket, missing, suspect, new.
        A card a person corrected is also what the camera said of it before (T-0446): in this pocket right after the first
        pass's cards, because it is expected here; anywhere else after every other card."""
        here = "SELECT card_id, position FROM placement WHERE pocket_id = ?"
        ours = {p for row in self.db.execute("SELECT hold, spare FROM service_reverify") for p in row}   # what lies there was read already
        passes = [(sure, "card_option") for sure in self._passes(printing, candidates)] + [(None, self._said_before(candidates))]
        for n, (sure, of) in enumerate(passes):                   # an exact reading: exact cards of it first (T-0241)
            believed = self._match(ids, here, (origin,), "position DESC", sure, of)
            if not believed and n == 0:
                believed = self._match(ids, here, (origin,), "position DESC", of=MISREAD)
            if believed:                                          # 1. the catalog already had it in this pocket
                on_top = believed[0] == self._top(origin)
                self._move(believed[0], "transfer" if on_top else "correction", origin, dst, "reverify", job)
                return believed[0], "pocket"
            card_id = self._missing(printing, candidates, sure, of)   # 2. a card the machine had lost
            if card_id is not None:
                self._move(card_id, "correction", None, dst, "found", job)
                return card_id, "missing"
            suspects = [p for p in self.suspect if p not in (origin, dst, *ours)]
            if suspects:                                          # 3. believed to be in another doubtful pocket
                marks = ",".join("?" * len(suspects))
                row = self._match(ids, f"SELECT card_id, pocket_id FROM placement WHERE pocket_id IN ({marks})", tuple(suspects),
                                  "pocket_id", sure, of)
                if row:
                    self._move(row[0], "correction", row[1], dst, "found", job)
                    return row[0], "suspect"
        card_id = self._new_card(printing, confidence, candidates, why)  # 4. never catalogued
        self._move(card_id, "intake", None, dst, "found", job)
        return card_id, "new"

    # Costs of one reading being one card, in `_rematch`, lexicographic: `_pick_found`'s order first (an exact reading on
    # an exact card of its printing, then the pocket before cards it lost), then the stack's order, then the score. The
    # stack term is the squared distance between the card's place counted from the top when the job began and the
    # reading's (the camera reads top first), so a match that keeps the order wins even when a stray or a lost card
    # shifts every place below it. A score is at most twice the longest candidate list (under 100); a place under 100
    # (ICD-05 3.2), its square under 10,000. A corrected card read as it was misread before (T-0446) costs a little in its
    # own pocket, less than any lost card, and more than every other catalogued card when it is lost itself; a card this job
    # made costs most of all. With as many readings as the pocket had cards its place there is the better evidence (T-0451):
    # KEPT_COST, under one step of the stack's order, or two corrected cards that are each other's old misreading trade
    # places; and an `exact` reading at another place than the corrected card's costs PASS_COST as well, or that card takes the
    # reading of a `name_only` card it may be. Each of the others is over 100 times the one below, so 100 readings of one never outweigh one of the next.
    NEW_COST, FAR_COST, PASS_COST, LOST_COST, MISREAD_COST, PLACE_COST, KEPT_COST = 10 ** 21, 10 ** 18, 10 ** 15, 10 ** 12, 10 ** 9, 100, 50

    def _rematch(self, start: list[int], job) -> dict[int, int]:
        """The floor of a re-verify (T-0280; ICD-05 3.4; STATE_MACHINE.md section 6). One by one, a `name_only` reading
        whose wrong best guess is an exact card in the pocket takes that card, and the true copy, read exact next, finds
        it gone and settles the `name_only` card as the wrong printing. So at the floor the readings are matched to the
        cards as a whole: every reading that took a card from this pocket (`start`, the pocket's cards when the job
        began) or from `missing` is matched again, by one minimum-cost assignment, against all of those cards. A card
        that ends up under another reading moves to where that reading's card lies (`rematch` corrections); a card no
        reading takes goes outside (`missing`), as the floor would make it. Then an exact reading on a `name_only` card
        settles it where `_decided` says the evidence decides it. A reading that took a card from another suspect pocket
        keeps it. One that made a new card takes part with that card (T-0446, T-0499): another reading may have taken this
        one's card first. A new card given to another reading takes that reading's identity, and one no reading needs was
        never a card and is removed. A reading of `none` is matched to nothing and only counts for the places (T-0499); `_give_back` looks at it after.
        Returns, by the card each matched reading had, the card it has now."""
        for k, r in enumerate(self.reads):
            r["place"] = k                                        # read k-th from the top of the pocket
            if k and r["lay_on"]:                                 # but of two that came up together the camera saw the lower one first (T-0306)
                self.reads[k - 1]["place"], r["place"] = k, k - 1
        where = {c: (p, i) for c, p, i in self.db.execute("SELECT card_id, pocket_id, position FROM placement")}
        unread = {r["place"] for r in self.reads if r["printing"] is None}   # the places of the cards nothing could be read from
        every = [r for r in self.reads if r["place"] not in unread and r["step"] != "suspect" and r["card"] in where]   # one a later step moved out stays as it is
        answered = {c for c, in self.db.execute("SELECT card_id FROM ident_log WHERE source = 'user'")}
        reads = [r for r in every if r["step"] != "new" or r["card"] not in answered]   # a person named that one already
        new = {r["card"] for r in reads if r["step"] == "new"}
        if not reads:
            return {}
        # Every missing card a reading could be takes part, not only those the readings took card by card: a lost
        # `name_only` card whose partner was lost too must not be settled because its partner was not offered (T-0291).
        def could_be(reads, of):
            printings = {p for r in reads for p in r["ids"]}
            return [c for (c,) in self.db.execute(
                f"SELECT DISTINCT m.card_id FROM missing m JOIN {of} o ON o.card_id = m.card_id "
                f"WHERE o.scryfall_id IN ({','.join('?' * len(printings))}) ORDER BY m.lost_seq", tuple(printings))]
        def ranks(cards, of):
            out: dict[int, dict[str, int]] = {c: {} for c in cards}
            for c, printing, rank in self.db.execute(
                    f"SELECT card_id, scryfall_id, rank FROM {of} WHERE card_id IN ({','.join('?' * len(cards))})", tuple(cards)):
                out[c][printing] = min(rank, out[c].get(printing, rank))
            return out
        old = ranks([*start, *could_be(every, MISREAD)], MISREAD)   # corrected cards by what the camera said of them (T-0446)
        missing = could_be(reads, "card_option") + [c for c in old if c not in start]
        left = {c for c, in self.db.execute(f"SELECT card_id FROM move_log WHERE kind = 'remove' AND card_id IN ({','.join('?' * len(start))})", start)}
        pool = [c for c in dict.fromkeys([*start, *(r["card"] for r in reads), *missing]) if c not in left]   # written off meanwhile: no card any more (T-0498)
        lost = {r["card"] for r in reads if r["step"] == "missing"} | set(missing)
        options = ranks(pool, "card_option")
        ident = {c: (pr, out) for c, pr, out in self.db.execute(
            f"SELECT card_id, scryfall_id, outcome FROM card_identity WHERE card_id IN ({','.join('?' * len(pool))})", pool)}
        depth = {c: len(start) - 1 - i for i, c in enumerate(start)}  # 0 = the top card when the job began
        def misread(r, c):
            """The scores of `r` being corrected card `c`, misread as before (`_said_before` for a lost one)."""
            return [old[c][p] + rank for rank, p in enumerate(r["ids"])
                    if p in old.get(c, ()) and not (c in lost and r["exact"] and old[c][p])]
        here = self.KEPT_COST if len(every) + len(unread) == len(start) else self.MISREAD_COST   # none lost, none added: the places count (T-0451)
        def cost(r, c, places=True, first=True):
            if c in new:
                return self.NEW_COST
            shared, sure, extra = [options[c][p] + rank for rank, p in enumerate(r["ids"]) if p in options[c]], False, 0
            if shared:
                sure = r["exact"] and ident.get(c) == (r["printing"], "exact")
                extra = 0 if sure or not r["exact"] or not first else self.PASS_COST
            else:                                                 # its own card always can be: a person may have named it since
                shared = misread(r, c) or ([0] if c == r["card"] else [])
                extra = self.FAR_COST if c in lost else here
                if extra == self.KEPT_COST and places and r["exact"] and depth.get(c) != r["place"]:
                    extra += self.PASS_COST                       # elsewhere in the pile it is no better than a card it may be (T-0451)
            if not shared:
                return None
            place = (depth[c] - r["place"]) ** 2 if c in depth and places else 0
            return extra + (self.LOST_COST if c in lost else 0) + self.PLACE_COST * place + min(shared)
        table = [[cost(r, c) for c in pool] for r in reads]
        bare = [[cost(r, c, places=False) for c in pool] for r in reads]   # the same without the stack's order (T-0291)
        order = [[cost(r, c, first=False) for c in pool] for r in reads]    # and without an exact card's claim to an exact reading (T-0532)
        # Ties keep the one-by-one choice: each reading's own card a hair cheaper.
        own = [pool.index(r["card"]) for r in reads]
        weights = [[(w * 2 if w is not None else None) for w in row] for row in table]
        for i, j in enumerate(own):
            weights[i][j] -= 1
        pick = assign(weights)
        moves = {r["card"]: pool[j] for r, j in zip(reads, pick)}
        if any(a != b for a, b in moves.items()):
            self._reseat({where[a]: b for a, b in moves.items()}, set(moves) - set(moves.values()), job, new)
        # The stack's order is evidence for a settle only when every card the pocket held at the start was read: a card
        # taken away unseen shifts every place above it (T-0291). A card no reading took was read too if nothing could be
        # read from the card at its own place (T-0499).
        whole = {depth[c] for c in set(start) - {pool[j] for j in pick}} <= unread
        for i, (r, j) in enumerate(zip(reads, pick)):           # settle only what the evidence decides (section 6)
            if pool[j] in new:
                if pool[j] != r["card"]:                          # made for another reading: it is what this one says
                    self._ident(pool[j], r["printing"], r["confidence"], r["candidates"], r["why"])
            elif r["exact"] and ident.get(pool[j], (None, None))[1] == "name_only" and self._decided(table, bare, order, i, j, whole):
                if pool[j] in lost and any(misread(r, c) for c in lost):   # a lost corrected card may be the one read (T-0446)
                    continue
                self._settle(pool[j], r["printing"], r["confidence"], None, r["why"])
        return moves

    def _give_back(self, start: list[int], now_is: dict[int, int], job) -> dict[int, int]:
        """After `_rematch`, in its transaction: the card nothing could be read from is the pocket's one card no reading took, if it
        lay at that card's place and as many cards were read as the pocket held (T-0532; ICD-05 3.4). Its row takes the new card's place on
        the reject tray, and the new card was never one. Its identity stays: nothing was read that speaks against it. What the camera
        said is in the removed card's `ident_log` row, and `catalog_read.unread_at_its_check` finds it for the review list. Two such cards, a
        `none` elsewhere in the pile, a card lost or added, or a new card that a person named or took away meanwhile: nothing changes.
        Returns the new card and whose row it has now, or nothing."""
        none = [r for r in self.reads if r["printing"] is None]
        left = set(start) - {now_is.get(r["card"], r["card"]) for r in self.reads if r["printing"] is not None}
        if len(none) != 1 or len(left) != 1 or len(self.reads) != len(start):
            return {}
        card, new = left.pop(), none[0]["card"]
        at = self._place(new)                                     # `placement` is still that of before the floor: no pile on a tray changed since
        if none[0]["place"] != len(start) - 1 - start.index(card) or at is None or self._place(card) is None or self.db.execute(
                "SELECT 1 FROM ident_log WHERE card_id = ? AND source = 'user'", (new,)).fetchone():
            return {}
        src, = self.db.execute("SELECT to_pocket FROM move_log WHERE card_id = ? ORDER BY seq DESC LIMIT 1", (card,)).fetchone()
        self._move(new, "remove", at[0], None, "rematch", job)
        self.db.execute("INSERT INTO move_log (ts, card_id, kind, from_pocket, to_pocket, to_position, reason, job_id) "
                        "VALUES (?, ?, 'correction', ?, ?, ?, 'rematch', ?)", (now(), card, src, *at, job))
        return {new: card}

    def _reseat(self, want: dict, out: set, job, made: set = frozenset()) -> None:
        """Write the `rematch` corrections that put card `want[(pocket, position)]` at each of those places, every other
        card staying where it is, and the cards in `out` outside (`missing`; one of `made`, the job's own new cards, was never a
        card: `remove`). Each pocket is filled from the bottom: when
        place i is written, places below it already hold their final cards, so taking a card from higher up, or from
        another pocket, never disturbs them (ICD-05 3.3's replay inserts at `to_position`)."""
        stacks: dict[int, list[int]] = {}
        for c, p in self.db.execute("SELECT card_id, pocket_id FROM placement ORDER BY pocket_id, position"):
            stacks.setdefault(p, []).append(c)
        final = {q: [want.get((q, i), c) for i, c in enumerate(stacks[q])] for q in sorted({q for q, _ in want})}
        def at(card):
            return next((q for q, stack in stacks.items() if card in stack), None)
        for q, target in final.items():
            for i, card in enumerate(target):
                if i < len(stacks[q]) and stacks[q][i] == card:   # shorter: a pocket rewritten earlier took a card from here
                    continue
                src = at(card)
                if src is not None:
                    stacks[src].remove(card)
                stacks[q].insert(i, card)
                self.db.execute("INSERT INTO move_log (ts, card_id, kind, from_pocket, to_pocket, to_position, reason, job_id) "
                                "VALUES (?, ?, 'correction', ?, ?, ?, 'rematch', ?)", (now(), card, src, q, i, job))
        for c in sorted(out):                                     # read as some other card: it is not here
            self._move(c, *(("remove", at(c), None, "rematch") if c in made else ("correction", at(c), None, "missing")), job)

    def _decided(self, table: list[list], bare: list[list], order: list[list], i: int, j: int, whole: bool) -> bool:
        """May reading `i`, matched to `name_only` card `j`, settle it (T-0280, T-0291)? `table` holds the costs with the
        stack's order, `bare` the same without it, `order` the same without the first claim an `exact` card has to an `exact` reading. A rank score alone never decides a settle: wrong best guesses invert it.
        So, with every card of the pocket read (`whole`): every complete match that gives the reading another card is
        worse by at least one step of the stack's order, or impossible; and the ranks do not prefer another card for it
        (without the order, the best match that gives it another card is no cheaper). When the order and the ranks
        disagree nothing tells right from wrong: two `name_only` partners each filed with the other's printing first,
        and the same two filed rightly with their places swapped, read the same. And the order has to say so by itself (`order`, T-0532): an
        `exact` card that takes the reading of an unsettled copy above it pushes that one onto its neighbour's reading. With a card of the pocket unread, the
        order is no evidence: only a margin of a whole step without it (an exact card, a lost card, or nothing else
        possible) decides. Two lost `name_only` cards with the same candidates are told apart by nothing, so an exact
        reading settles neither and both stay in the review queue."""
        if whole:
            return min(self._margin(table, i, j), self._margin(order, i, j)) >= self.PLACE_COST and self._margin(bare, i, j) >= 0
        return self._margin(bare, i, j) >= self.PLACE_COST

    @staticmethod
    def _margin(table: list[list], i: int, j: int) -> float:
        """How much more the cheapest complete match costs when reading `i` may not have card `j` than when it must."""
        forced = [row[:] for row in table]
        forced[i] = [w if c == j else None for c, w in enumerate(table[i])]
        without = [row[:] for row in table]
        without[i][j] = None
        try:
            other = assign(without)
        except ValueError:
            return float("inf")
        pick = assign(forced)
        return sum(without[k][c] for k, c in enumerate(other)) - sum(forced[k][c] for k, c in enumerate(pick))

    def _close_stopped_reverify(self, job_id=None) -> None:
        """A re-verify that stopped before its floor (a jam, a fault, a loose card, a power cut: T-0291). Its cards were
        placed on `hold` and `spare` card by card, one reading at a time, and that can be wrong (STATE_MACHINE.md section
        6: a `name_only` reading whose wrong best guess is an exact card of the pocket takes that card). Nothing was
        settled from them, but the catalog's order and choice of cards there is unchecked: once nothing is in flight and
        no re-verify is running, each of the two that holds a card is doubted (`reverify_stopped`) and the row is closed. Its
        readings stay, with the number of the newest move: a re-verify of the same pocket goes on from them (`resumable`, T-0306).
        Called where a stopped job comes back to rest: the job's own exit, `jam_cleared`, `loose_resolved`,
        `fault_cleared`, start-up, and before the next re-verify. Written to the database, so a power cut loses nothing."""
        if self.reads is not None or self._inflight():
            return
        row = self.db.execute("SELECT hold, spare, job_id FROM service_reverify").fetchone()
        if row is None:
            return
        for p in row[:2]:
            if self._count(p):
                self._mark(p, "reverify_stopped", row[2] if job_id is None else job_id)
        with self.db:
            self.db.execute("DELETE FROM service_reverify")
            self.db.execute("UPDATE service_reverify_start SET moves_seq = (SELECT COALESCE(MAX(seq), 0) FROM move_log)")

    def _forget_reverify(self) -> None:
        """The readings of a stopped re-verify are of no more use: its hold and spare need re-verifies of their own."""
        with self.db:
            self._drop_reads()

    def _drop_reads(self) -> None:
        self.db.execute("DELETE FROM service_reverify_start")
        self.db.execute("DELETE FROM service_reverify_read")

    def _kept_reads(self) -> list[dict]:
        return [dict(card=card, step=step, ids=self._options(printing, candidates), printing=printing, confidence=confidence,
                     candidates=candidates, exact=candidates is None and printing is not None, lay_on=lay_on, why=why, photo=photo)
                for card, step, printing, confidence, candidates, lay_on, why, photo in self.db.execute(
                    "SELECT card_id, step, scryfall_id, confidence, candidates, lay_on, read_reason, photo FROM service_reverify_read ORDER BY seq")]

    @staticmethod
    def _uncatalogued(ctx: dict) -> bool:
        """A calibration card (`calibrate_camera`): the journal's `transfer` with no catalog card. It gets no rows."""
        return ctx["kind"] == "transfer" and ctx["card_id"] is None

    def _clear_journal(self) -> None:
        with self.db:
            self.db.execute("DELETE FROM service_inflight")

    # ---- jobs ----------------------------------------------------------------------------------------

    @passes_cancel_on
    @a_job
    def intake(self, dst: int, alt: int | None = None, job_id=None) -> dict:
        """File the top card of the feed pile into `dst`. `alt` is a second pocket the planner offers, used only
        to sort out a double pick on the spot."""
        dst_ok, before = dst not in self.suspect, self.expected(dst)
        result = self._cycle("intake", self.input, dst, job_id=job_id)
        if result["delta"] == 1 and result["dst"] == dst and dst_ok and alt is not None and alt not in self.suspect:
            if self._resolve_top(dst, alt, before, origin=None, depth=1, clear={dst, alt}, job_id=job_id) == 1:
                self._none_followed(self.input)
        return result

    @passes_cancel_on
    @a_job
    def transfer(self, src: int, dst: int, reason: str = "transfer", job_id=None, force: bool = False) -> dict:
        """Move the catalog's top card of `src` to `dst`. `force`: a person ordered a move out of (or onto) a doubtful
        pocket without the camera, for example "empty this pocket to the tray"; doubt then travels with the card."""
        card_id = self._top(src)
        if card_id is None:
            raise Stop("empty", src)
        trusted = not force and not ({src, dst} & self.suspect)
        result = self._cycle("transfer", src, dst, card_id=card_id, reason=reason, job_id=job_id, force=force)
        if result["delta"] == 1 and result["dst"] == dst and trusted:
            self._confirm_double(src, dst, card_id, job_id)
        return result

    def _confirm_double(self, src: int, dst: int, card_id: int, job_id=None) -> None:
        """A transfer between two trusted pockets landed one card high. If the source now reads one card lower
        than a single pick explains, two independent touches agree that the next card came too: write that into
        the catalog and trust both pockets again. Otherwise leave the doubt where the touches put it. A touch of the source
        that lies between the two answers is repeated (`_probe_between`)."""
        self._go("CONFIRM", "one_high_after_transfer")
        want = self.expected(src)                                 # already lowered for the suspected second card
        try:
            if not self._stands(src):                             # a tray that is out: not touched, both stay suspect (T-0487)
                self._go("IDLE", "source_unclear")
                return
            at_src, lost = self._probe_between(src, want, want + T)
        except WallUncounted:                                     # a silent restart, and then no usable count (T-0242)
            self._fault("wall_count")
            return
        except MotionError as err:                                # nothing is in flight: re-home; both pockets stay suspect
            self._go("RECOVER", "motion_error")
            self._recover(err=err)
            return
        self._set_height(src, at_src if at_src <= self._mouth(src) else None)
        second = self._top(src)
        if lost == 0 and second is not None:
            with self.db:                                         # the second card lies under the one that was moved
                position = self.db.execute("SELECT position FROM placement WHERE card_id = ?", (card_id,)).fetchone()[0]
                self.db.execute("INSERT INTO move_log (ts, card_id, kind, from_pocket, to_pocket, to_position, reason, job_id) "
                                "VALUES (?, ?, 'correction', ?, ?, ?, 'double', ?)", (now(), second, src, dst, position, job_id))
            catalog.rebuild_placement(self.db)
            self._verify(src, "double_confirmed")
            self._verify(dst, "double_confirmed")
            self._go("IDLE", "source_confirms_double")
        elif lost == 1:                                           # the source lost exactly the one card: the surprise is the destination's
            self._verify(src, "height_ok")
            self._go("IDLE", "source_denies_double")
        else:
            self._go("IDLE", "source_unclear")

    @passes_cancel_on
    @a_job
    def retrieve(self, card_id: int, job_id=None) -> int:
        """Reference job: dig to a scratch pocket, deliver to the retrieved tray, restore. The planner owns the real one.

        Every move is chosen from the catalog as it stands after the move before (T-0174), never from a count taken
        at the start: a double pick confirmed at the source (rule 2) moves two catalog rows at once, and the job
        reads that instead of digging one card too far. The job ends when the retrieved tray holds exactly what it
        held before plus the wanted card, and no scratch pocket holds a card it could put back:

        1. a card on the retrieved tray that the job did not mean to put there (a double on the deliver put the
           card under the wanted one there too) goes back to the storage pocket it last came from; while the wanted
           card lies on top of it, the wanted card steps aside to scratch first;
        2. a card that should be on the tray and is not (the wanted card, or a delivered card a double lifted off
           the tray) is delivered, digging the cards above it to the other pocket;
        3. what is left in scratch goes back to the storage pocket each card last came from, the last one in first.

        A card is dug onto the scratch pocket of the level it is lifted from, the other one only when that one is full or
        in doubt (`_scratch_free`, T-0447). Where a dig went is read from the catalog, in every scratch pocket, never
        assumed: a job run again finds the cards where the one before put them. A doubted scratch pocket is left to its own
        check, unless cards of this storage pocket lie in it: the job cannot end without them, so it stops (`suspect`).

        Returns the number of transfers made. Cards found in scratch at the start (an interrupted dig) are restored
        the same way, so a job run again after a `Stop` finishes the one before.

        The person may empty the retrieved tray while the job runs (T-0342): a card checked out was delivered, so it is no
        longer owed to the tray, and the job goes on to put scratch back; also when it is run again after that."""
        if self.state in ("IDLE", "TRAY_OPEN"):                   # before the first dig, not after it
            self._trays_now()
            if self.state == "IDLE":
                self._need_trays_settled("transfer", self.output, None)
        row = self.db.execute("SELECT pocket_id FROM placement WHERE card_id = ?", (card_id,)).fetchone()
        output = self.output
        taken = lambda: {c for c, in self.db.execute("SELECT card_id FROM checkout")}
        if row is None and not (any(self._count(p) for p in self.scratch) and card_id in taken()):
            raise Stop("empty")
        src = row[0] if row and row[0] not in (*self.scratch, output) else self._came_from(card_id)
        for pocket in (src, output):
            if pocket is not None and pocket in self.suspect:
                raise Stop("suspect", pocket)
        on_tray = self._cards(output)
        keep = set(on_tray) | {card_id}                           # what the retrieved tray must hold at the end
        moves, limit = 0, 4 * (self._count(src or output) + sum(self._count(p) for p in self.scratch) + 4)
        while True:
            if moves > limit:                                     # doubles on every move: stop and let the planner re-plan
                raise Stop("busy", src)
            waiting = self._waiting(src)                          # the scratch pockets with cards, the last one laid on first
            on_tray, keep = self._cards(output), keep - taken()
            extra = [c for c in on_tray if c not in keep]
            short = [c for c in keep if c not in on_tray]
            if extra:                                             # 1
                top = on_tray[-1]
                if top in extra:
                    self.transfer(output, self._came_from(top) or src, "restore", job_id)
                else:
                    self.transfer(output, self._dig_to(output), "dig", job_id)
            elif short:                                           # 2: the one nearest its pocket's top first
                where = {c: self._place(c) for c in short}
                if any(w is None for w in where.values()):        # it left the machine during the job (dropped, missing)
                    raise Stop("empty")
                c = min(short, key=lambda c: self._count(where[c][0]) - where[c][1])
                pocket = where[c][0]
                if pocket not in (src, *self.scratch):            # a double put it somewhere the job does not dig
                    raise Stop("busy", pocket)
                if self._top(pocket) == c:
                    self.transfer(pocket, output, "deliver", job_id)
                elif pocket in self.scratch:
                    self.transfer(pocket, self._came_from(self._top(pocket)) or src, "restore", job_id)
                else:
                    self.transfer(src, self._dig_to(src), "dig", job_id)
            elif waiting:                                         # 3
                home = self._came_from(self._top(waiting[0])) or src
                if home is None:
                    raise Stop("busy", waiting[0])
                self.transfer(waiting[0], home, "restore", job_id)
            else:
                return moves
            moves += 1

    def _dig_to(self, pocket: int) -> int:
        """The scratch pocket a card lifted from `pocket` waits in, or `Stop` on the one of its level: `suspect`, or `busy` when full."""
        to = self._scratch_free(pocket)
        if to is None:
            near = self._scratch_near(pocket)[0]
            raise Stop("suspect" if near in self.suspect else "busy", near)
        return to

    def _waiting(self, src: int | None) -> list[int]:
        """The scratch pockets whose cards `retrieve` puts back, the one that took a card last first, so that a dig that went
        on in the second pocket goes home in its own order. Not a doubted one, which has its own check; `Stop` if cards dug from
        `src` lie in it."""
        held = [p for p in self.scratch if self._count(p)]
        for p in held:
            if p in self.suspect and src is not None and any(self._came_from(c) == src for c in self._cards(p)):
                raise Stop("suspect", p)
        last_in = lambda p: self.db.execute("SELECT MAX(seq) FROM move_log WHERE card_id = ? AND to_pocket = ?", (self._top(p), p)).fetchone()[0] or 0
        return sorted((p for p in held if p not in self.suspect), key=last_in, reverse=True)

    def _cards(self, pocket: int) -> list[int]:
        """The catalog's cards in `pocket`, bottom first."""
        return [r[0] for r in self.db.execute("SELECT card_id FROM placement WHERE pocket_id = ? ORDER BY position", (pocket,))]

    def _place(self, card_id: int) -> tuple[int, int] | None:
        return self.db.execute("SELECT pocket_id, position FROM placement WHERE card_id = ?", (card_id,)).fetchone()

    def _came_from(self, card_id: int | None) -> int | None:
        """The storage pocket a card last left: where a dug or stray card goes back to."""
        row = card_id is not None and self.db.execute(
            "SELECT m.from_pocket FROM move_log m JOIN pocket k ON k.pocket_id = m.from_pocket "
            "WHERE m.card_id = ? AND k.role = 'storage' ORDER BY m.seq DESC LIMIT 1", (card_id,)).fetchone()
        return row[0] if row else None

    def _resolve_top(self, pocket: int, other: int, base: float, origin, depth: int, clear: set[int], job_id=None) -> int:
        """A place read one card high: two cards arrived and the top one was never seen by the camera, or the reading was
        wrong and there is only the one. Take the top card to the station and put it on a different pocket, then touch the
        first again and hold it against `base`, its height before anything arrived (`_one_or_two`, T-0403). Returns how many
        cards there were, 1 or 2, when the doubt is gone; 0 when it is not."""
        next_base = self.expected(other)
        self.resolve_base = base                                  # in memory only: after a restart both pockets keep their doubt
        try:
            result = self._cycle("resolve", pocket, other, origin=origin, job_id=job_id)
        finally:
            self.resolve_base = None
        if result["delta"] == 0 and result["dst"] == other and result["cards"]:
            for p in clear:
                self._verify(p, "resolved")
            return result["cards"]
        if result["delta"] == 1 and result["dst"] == other and result["cards"] == 1 and depth < RESOLVE_DEPTH:
            return self._resolve_top(other, pocket, next_base, origin, depth + 1, clear, job_id)
        if result["dst"] == other:                                # nothing says how many there were: neither pocket is trusted
            self._mark(other, "height_mismatch", job_id)
        return 0

    def _none_followed(self, src: int) -> None:
        """No second card came off `src` after all: take back the card its stored height was lowered by at the place, or its
        next touch would read a card high and put a good pocket in doubt (T-0403)."""
        known = self.expected(src)
        if known is not None:
            self._set_height(src, known + T)

    @passes_cancel_on
    @a_job
    def reverify(self, pocket: int, hold: int | None = None, spare: int | None = None, restore: bool = True, job_id=None) -> int:
        """Empty `pocket` through the photo station onto `hold`, correcting the catalog card by card; then put the
        cards back (`restore`) or leave them where they are. One of this pocket that stopped goes on, on its own hold and spare whatever
        is given here (T-0306). Returns the number of cards found now. In one piece; the job runner
        does the same one card at a time (`jobs._reverify`, T-0366)."""
        near = self._scratch_near(pocket)                         # the hold on the pocket's own level (T-0447)
        hold = next(p for p in near if p != spare) if hold is None else hold
        spare = next(p for p in near if p != hold) if spare is None else spare
        hold, spare = self.reverify_begin(pocket, hold, spare, job_id)
        found = 0
        try:
            while more := self.reverify_one(job_id):
                found += more
        finally:
            if self.reads is not None:                           # a tray came out between two cards
                self.reverify_give_up()
        if restore:
            for back in (spare, hold):
                while self._count(back):
                    self.transfer(back, pocket, "restore", job_id)
        return found

    def reverify_begin(self, pocket: int, hold: int, spare: int, job_id=None) -> tuple[int, int]:
        """A re-verify of `pocket` is open: its readings are kept until its floor (`reverify_one`), or until it stops. If the
        last one of this pocket stopped and can go on (`resumable`), it is that one, on its own hold and spare, which are
        touched before its next card (`_held_touches`, T-0306). Returns the hold and the spare. `Stop` (`suspect`, `busy`) if a
        new one's `hold` or `spare` is not empty and trusted. Moves nothing."""
        self._close_stopped_reverify()                            # an earlier job's doubt first: it may be this hold
        kept = resumable(self.db)
        resumed = kept is not None and kept[0] == pocket
        if resumed:
            hold, spare = kept[1:]
        for p in () if resumed else (hold, spare):
            if p in self.suspect or self._count(p):
                raise Stop("suspect" if p in self.suspect else "busy", p)
        with self.db:                                             # open until the floor; survives a restart (T-0291)
            self.db.execute("INSERT OR REPLACE INTO service_reverify VALUES (1, ?, ?, ?, ?, ?)", (pocket, hold, spare, job_id, now()))
            if resumed:
                self.db.execute("UPDATE service_reverify_start SET moves_seq = NULL")
            else:
                self._drop_reads()
                self.db.execute("INSERT INTO service_reverify_start VALUES (1, ?, ?, ?, ?, NULL)",
                                (pocket, hold, spare, json.dumps(self._cards(pocket))))
        self.reads = []
        self.held = [p for p in (hold, spare) if resumed and self._count(p)]
        return hold, spare

    @passes_cancel_on
    @a_job
    def reverify_one(self, job_id=None) -> int:
        """The next card of the open re-verify, through the station onto its hold. Returns the cards found by it (2: a double,
        sorted out; 1 also when the hold only read one high, T-0403), or 0 at the floor: the readings are matched, the catalog is written, the pocket is verified and the
        re-verify is closed. Any `Stop` stops the re-verify (`reverify_begin` goes on with it), except `tray_open` before the card was touched: nothing
        moved, so it may be asked again once the tray is in."""
        if self.reads is None:                                    # a cover came off since the last card (`_pause_for_cover`)
            raise Stop("cover_open")
        pocket, hold, spare = self.db.execute("SELECT pocket_id, hold, spare FROM service_reverify").fetchone()
        waits, before = False, self.expected(hold)
        try:
            try:
                result = self._cycle("reverify", pocket, hold, origin=pocket, reason="reverify", job_id=job_id)
            except Stop as stop:
                if stop.kind != "floor":
                    waits = stop.kind == "tray_open"
                    raise
            else:
                if result["delta"] != 1 or result["dst"] != hold:
                    waits = True
                    return 1
                cards = self._resolve_top(hold, spare, before, origin=pocket, depth=1, clear={hold, spare}, job_id=job_id)
                if not cards:
                    raise Stop("suspect", hold)
                if cards == 1:
                    self._none_followed(pocket)
                waits = True
                return cards
            self.reads = self._kept_reads()                       # those from before a stop too (T-0306)
            start = json.loads(self.db.execute("SELECT cards FROM service_reverify_start").fetchone()[0])
            with self.db:
                self.db.execute("BEGIN IMMEDIATE")                # as in `_log`: a lost card may be written off meanwhile
                now_is = self._rematch(start, job_id)
                now_is.update(self._give_back(start, now_is, job_id))
                for r in self.reads:
                    if r["photo"]:
                        self._photo_of(now_is.get(r["card"], r["card"]), r["photo"])
                self.db.execute("DELETE FROM service_reverify")
                self._drop_reads()
        finally:
            if not waits:                                         # a re-verify that stops before its floor settles nothing
                self.reverify_give_up()                           # (section 6); after the floor there is no row left to doubt
        catalog.rebuild_placement(self.db)                        # the floor's own rows below read `placement`
        with self.db:                                             # the floor was touched: whatever the catalog still lists here is not here
            for card_id in self._cards(pocket):
                self._move(card_id, "correction", pocket, None, "missing", job_id)
        catalog.rebuild_placement(self.db)
        self._sweep_photos()
        self._verify(pocket, "reverify")
        return 0

    def reverify_give_up(self) -> None:
        """The open re-verify ends before its floor. Its hold and spare are doubted now, or when a person or a restart has
        finished the cycle in flight (`_close_stopped_reverify`)."""
        self.reads, self.held = None, []
        self._close_stopped_reverify()

    # ---- a person helps ------------------------------------------------------------------------------

    @passes_cancel_on
    @closes_stopped_reverify
    def jam_cleared(self, how: str) -> None:
        """A person dealt with the card in a pocket mouth: pushed it onto the stack ("top") or took it away ("out"). `HOME`
        first, wherever the jam was: a stalled track motor may be why it jammed, and then the check would put the card down in the same wrong
        place (T-0489). Then one touch checks the answer, or, on a tray that is a new seat, `_check_tray` (T-0364)."""
        j = self._inflight()
        if self.state != "JAMMED" or not j:
            raise Stop("busy")
        self._need_cover_closed()
        pocket, at_dst = j["at_pocket"], j["at_pocket"] == j["dst"] != j["src"]   # a card `look_at_tray` felt goes back to its source
        if pocket in self.trays:                                  # they may have had it out to reach the card
            try:
                seated, pulled = self._tray_now(pocket)
            except motion.LinkError as err:
                self._no_answer(err)
                return
            if pocket not in self.trays_open and (pulled or not seated):
                self.tray_opened(pocket)
            if not seated:
                raise Stop("tray_open", pocket)                   # nothing to touch: not answered yet
            self.trays_open.discard(pocket)
        ctx = dict(j, choose_dst=None)
        base, new_seat = self.expected(pocket), self._new_seat(pocket)
        if how == "top":
            if at_dst:
                self._log(ctx, 0)                                 # the move that was pending when it jammed
            expect = base + T if at_dst else j["src_h0"]
        else:
            with self.db:
                if j["card_id"] is not None:                      # a catalogued card left the machine in someone's hand
                    self._move(j["card_id"], "correction", j["src"], None, "removed_by_hand", j["job_id"])
            catalog.rebuild_placement(self.db)
            expect = base if at_dst else j["src_h0"] - T
        self._clear_journal()
        self.must_home = True
        try:
            self._ready()
            if not self._count_kept():                            # JAMMED found after a firmware restart (T-0233, T-0235)
                self._wall_before_move()
            if new_seat:
                right, source_right = self._check_tray(pocket, j, how, at_dst)
            else:
                measured = self._probe(pocket)
                self._set_height(pocket, measured if measured <= self._mouth(pocket) else None)
                right = source_right = (abs(measured - expect) <= MISMATCH_MM or       # the feed tray came out: no height to hold
                                        base is None and measured <= self._mouth(pocket))   # it to, and no catalog to doubt
        except WallUncounted:                                     # no count, as at start-up; the catalog is already written
            self._fault("wall_count")
            return
        except Stop:                                              # the card `_check_tray` picked up fell or stuck on its way back:
            return                                                # the state asks a person, and the tray stays suspect
        except MotionError as err:                                # the catalog is already written; the pocket stays suspect
            self._go("RECOVER", "motion_error")
            try:
                self._recover(err=err)                            # a card `_check_tray` had picked up is set down again
            except Stop:
                pass
            return
        finally:
            self.looking = self.freed = None
        cause = self.db.execute("SELECT cause FROM pocket_state WHERE pocket_id = ?", (pocket,)).fetchone()[0]
        if right and cause in ("jam", "obstructed"):              # this incident's own mark
            self._verify(pocket, "user")
        elif not new_seat:                                        # not what the person said: more than one card was in the mouth, or
            source_right = False                                  # the wrong button. The source may have lost a second card too.
        if not source_right and j["src"] != self.input:
            self._mark(j["src"], "height_mismatch", j["job_id"])
        self._go("IDLE", "person_cleared" if right and source_right else "person_cleared_unverified")

    def _check_tray(self, tray: int, j: dict, how: str, at_dst: bool) -> tuple[bool, bool]:
        """After a jam on a tray that is a new seat (T-0364): (the tray is as the person said, the source lost its one card). The tray's
        height cannot say it, since the seat may be further off than a card is thick (ICD-05 3.8). So the source is touched first: it
        says how many cards were in the mouth, whatever became of them (not a tray that came out as well: it proves nothing). Then the tray is touched and, near its floor, the cup tries
        to pick (`_feel_tray`): a card is there, or none. Beyond that the height only has to be within FEED_MM, the
        reach of a tray's seat and a touch. Cards that were on the
        tray before are looked at as well before the next move to or from it (`look_at_tray`), as after any time it was out."""
        src, extra, touched = j["src"], 0, True                   # `extra`: cards that left the source beyond the one; None: unclear
        if at_dst:
            touched = src not in self.trays or (self.twin.tray_seated(src) and not self._new_seat(src))
            extra = None
            if touched:
                at_src = self._probe(src)
                self._set_height(src, at_src if at_src <= self._mouth(src) else None)
                gone = j["src_h0"] - at_src
                if at_src <= self._mouth(src) and gone > T / 2 and abs(gone - round(gone / T) * T) <= MISMATCH_MM:
                    extra = round(gone / T) - 1
        cards = self._count(tray) - (how == "out" and not at_dst and j["card_id"] is None)     # a card a look had felt: still catalogued
        owed = self._look_owed(tray)
        self._owe_look(tray)                                      # until this is over: the card may fall or stick on its way back
        self.looking = self.freed = tray
        self._go("WALL", "feel_tray")
        measured, card = self._feel_tray(tray, near=FEED_MM)
        off = None if measured is None else abs(measured - cards * T)
        right = off is not None and off <= FEED_MM and card in (None, cards > 0)
        if right and not owed:
            self._tray_settled(tray)
        if how == "top" and extra != 0:                           # one card too many, or, unclear, only a tray that sits as before
            right = right and extra is None and off <= MISMATCH_MM                             # tells two cards from one
        return right, extra == 0 or not touched                   # a source tray that came out is looked at for itself

    @passes_cancel_on
    @closes_stopped_reverify
    def loose_resolved(self) -> None:
        """A person looked for the loose card. Found or not, the catalog already says it left its pocket."""
        if self.state != "LOOSE":
            raise Stop("busy")
        self._need_cover_closed()
        failed: MotionError | None = None
        try:
            self._home()
        except (motion.HomeFailed, motion.LinkError) as err:
            failed = err
        except MotionError as err:                                # the cover refusal: opened since the read. Not answered yet
            raise Stop("cover_open") from err
        self._clear_journal()                                     # the person's answer is kept, whatever became of the `HOME`
        if isinstance(failed, motion.HomeFailed):
            self._fault("home_failed")
            return
        if failed is not None:
            self._no_answer(failed)
            return
        self._go("IDLE", "person_confirmed")

    @passes_cancel_on
    @closes_stopped_reverify
    def fault_cleared(self, stops: int | None = None) -> dict | None:
        """A person has looked at the machine after a `FAULT` (a cup switch that never tripped or was already
        pressed, a failed `HOME`, recovery that kept failing, or no answer from the firmware) and says it is fixed. Recovery runs again from the
        journal, `HOME` first; a card still on the cup is carried on to its destination. Returns the cycle's result if
        it was finished. Never raises a motion error: if the machine is not fixed after all, it is back in `FAULT`; a
        jam or a loose card on the way raises `Stop` as in any cycle. `stops`: `self.stops` when the person answered; if Stop
        now was pressed since, it wins: `Stop("stopped")`, and nothing is restarted (T-0359)."""
        if self.state != "FAULT":
            raise Stop("busy")
        if self.fault != "cancelled":                            # ICD-04: that one sends nobody to the machine; recovery waits
            self._need_cover_closed()                            # for the loop by itself (`COVER`)
        with self._stop_lock:                                    # against `stop_now`, from another thread
            if stops is not None and stops != self.stops:
                raise Stop("stopped")
            self.stopping = False
        self.fault, self.fault_message, self.must_home = None, None, True
        self._go("RECOVER", "person_repaired")
        result = self._recover(restart=True)                     # a shut-down firmware is restarted: the person has looked
        if self.state == "IDLE" and not self.wall_known:         # after `wall_count`, or a restart that never counted
            self.count_wall()
        return result

    # ---- recovery --------------------------------------------------------------------------------------

    def _recover(self, choose_dst=None, err: BaseException | None = None, restart: bool = False) -> dict | None:
        """Entered at startup when the journal holds a cycle, after any motion error (`err`), and when a person has
        cleared a fault. Returns the cycle's result if it could be finished, else None.

        A motion error during recovery itself (a `HOME`, a probe, or the rest of the cycle once the card is found on
        the cup) does not escape (T-0141): it is classified and recovery starts again from the journal, which every
        step keeps consistent. A failed `HOME`, a switch that cannot be trusted, no answer from the firmware
        (`link_lost`, T-0149), or RECOVER_TRIES errors in a row end in `FAULT`. The errors in a row include the one that
        started recovery, so the count is the same whether recovery began from a cycle, a restart or a person (T-0149).

        A firmware that is not `ready` (ICD-03 section 3 c) is read first on every pass (T-0184). With `restart` (a person
        cleared the fault, or the service has just started) a firmware found down on the first read is restarted, read
        until `ready`, and recovery goes on with `HOME` owed. A firmware that goes down later in the same recovery (a
        shutdown, or Stop now pressed while recovery runs) is never restarted: `FAULT` (`shutdown`, or `stopped` after
        Stop now), the card has dropped and a person should look before anything moves (T-0235). Stop now pressed during
        recovery's last command, with nothing sent after it to be refused, still ends in `FAULT` (`stopped`).

        Next, on every pass, the cover loop (section 12, T-0298): a cover off, or one that came off unasked under a job, is
        `COVER` before anything is sent, and is not one of the errors in a row."""
        errors = 0 if err is None else 1
        while True:
            kind = motion.classify(err)
            if kind == "link":                                    # whether the command ran is unknown: a person must look
                self._no_answer(err)
                return None
            cover = False
            try:
                down = self._firmware_down()
                if down and restart and not self.stopping:
                    restart = False
                    self._restart()
                    err, kind, down = None, None, False           # what failed before the restart no longer stands
                cover = not down and self._cover_reads_open()
            except motion.LinkError as again:
                self._no_answer(again)
                return None
            except motion.NotReady:
                down = True
            restart = False                                       # only a firmware found down as recovery begins is restarted:
            if down:                                              # one that goes down during it (a shutdown, Stop now) is a
                                                                  # person's to look at (T-0184 call 1, T-0235)
                self._fault(self._shutdown_cause())
                return None
            if cover or ((self.cover_event or kind == motion.COVER_OPEN) and self._jobs):
                self._pause_for_cover("cover_open", choose_dst)   # the refusal does not count toward RECOVER_TRIES
                return None
            self.cover_event = False                              # opened and closed again with no job to pause: `HOME` and go on
            self.must_home = self.must_home or motion.needs_home(kind)
            if errors >= RECOVER_TRIES and kind not in motion.SWITCH_FAILED and kind != "home_failed":
                break                                             # the same thing keeps failing: a person must look
            try:
                result = self._recover_steps(choose_dst, kind)
                if self.stopping and self.state != "FAULT":       # Stop now came during recovery's last command, after
                    self._fault("stopped")                        # which nothing more was sent to be refused (T-0235)
                    return None
                return result
            except motion.HomeFailed:                             # Klipper switched the motors off: a person must look
                self._fault("home_failed")
                return None
            except WallUncounted:                                 # no count, as at start-up; the journal is kept (T-0233)
                self._fault("wall_count")
                return None
            except MotionError as again:                          # from a probe, or from the cycle being finished
                err, errors = again, errors + 1
                if motion.classify(again) != "link":              # no answer goes straight to FAULT (top of the loop)
                    self._go("RECOVER", "motion_error")
        self._fault("recovery_failed")
        return None

    def _recover_steps(self, choose_dst, kind: str | None) -> dict | None:
        t, j = self.twin, self._inflight()
        if kind == "home_failed":
            raise motion.HomeFailed(MotionError(None, "HOME"))
        if kind in motion.SWITCH_FAILED:                          # no EXPECT was sent, so the switch has failed (ICD-03 3 b)
            self._home()                                          # out of the pocket; a card on the cup stays there, pump on
            self.fault, self.fault_message = "switch_failed", None
            self._go("FAULT", "switch_failed")
            return None
        if j is None:                                             # the error came before anything was gripped
            self._home()
            self._go("IDLE", "nothing_in_flight")
            return None
        ctx = dict(j, choose_dst=choose_dst)
        if j["phase"] in ("jammed", "loose"):                     # still waiting for a person
            self._home()
            self._go("JAMMED" if j["phase"] == "jammed" else "LOOSE", "still_waiting")
            return None
        src, dst, h0 = j["src"], j["dst"], j["src_h0"]
        if (t.homed or self.must_home) and t.vacuum_ok():         # the firmware is up and the card is still on the cup
            self._ready()                                         # HOME after a probe error; the card stays on the cup
            # No count here: the pump is on (MEASURE_WALL refuses a held card), and a card still held means the firmware
            # did not restart, so it still has its count even when this service has just started (T-0233).
            t.lift()
            if j["phase"] == "picking":
                if self.expected(src) is not None and not self._new_seat(src):   # no height: a tray that was out since the
                    self._set_height(src, h0 - T)                 # pick, and may hold another pile now (T-0398)
                self._journal(phase="carrying")
            if j["dst_h"] is not None:                            # touched, not released: it is touched again
                self._journal(dst_h=None)
            self._go("CARRY", "card_still_held")
            return self._deliver(ctx)
        t.release()                                               # pump and valve are off anyway; make the outputs agree
        self._home()
        self._wall_before_move([src, dst])                        # the touches below may be beyond the starter (T-0233)
        src_out = src in self.trays and not self._tray_in(src)    # no pile to touch, and the bay's floor is no height (T-0398)
        at_src = left = None
        if not src_out:
            at_src, left = self._probe_between(src, h0, h0 - T)   # 0: as before the pick; 1: one card lower; None: nobody knows
        if not src_out and at_src > self._mouth(src):             # it fell back onto its own pocket and lodged
            self._mark(src, "jam", j["job_id"])
            self._journal(phase="jammed", at_pocket=src)
            self._go("JAMMED", "card_in_source_mouth")
            return None
        if left == 0:                                             # never left, or dropped back flat
            self._set_height(src, at_src)
            self._clear_journal()
            self._go("IDLE", "card_at_source")
            return None
        if not src_out:
            self._set_height(src, at_src)
        if left is None and src != self.input and not src_out:    # the feed pile has no catalog to doubt, and nothing
            self._mark(src, "fault", j["job_id"])                 # would ever clear the mark (T-0174; rule 3 does the same)
        if dst is not None:
            if dst in self.trays and not self._tray_in(dst):      # out: no pile to touch, and the bay's floor is no height
                if j["dst_h"] is not None:                        # it was set down there, and went out with the tray (T-0377)
                    self._mark(dst, "fault", j["job_id"])
                return self._not_found(j, src_out)
            before, new_seat = self.expected(dst), self._new_seat(dst)
            # A tray may sit a card's thickness off where the catalog's count puts it, and a restart forgets every tray's
            # height, so a tray that is a new seat proves nothing by itself: the touch that set the card down does (T-0347).
            set_down = dst in self.trays and j["dst_h"] is not None
            if set_down:
                at_dst, came = self._probe_between(dst, j["dst_h"] - T, j["dst_h"])
            elif new_seat:                                        # never lowered onto: the touch is the new baseline, no answer
                at_dst = self._probe(dst)
                came = 0 if abs(at_dst - before) <= MISMATCH_MM else None
            else:
                at_dst, came = self._probe_between(dst, before, before + T)
            if at_dst > self._mouth(dst):
                self._mark(dst, "jam", j["job_id"])
                self._journal(phase="jammed", at_pocket=dst)
                self._go("JAMMED", "card_in_destination_mouth")
                return None
            if came == 1 and (set_down or j["kind"] == "transfer" or j["scryfall_id"] is not None):
                off = abs(at_dst - before - T) > (SEAT_MM if new_seat else MISMATCH_MM)
                if set_down and not self._uncatalogued(ctx) and (off or left is None):
                    self._mark(dst, "fault", j["job_id"])         # more than the one card came, or was there: its re-verify tells
                if j["kind"] == "resolve" and self.resolve_base is not None and not src_out:   # an error in this process, not a restart
                    ctx["cards"] = self._one_or_two(ctx, at_src)
                card_id = self._log(ctx, 0, at_dst)               # it was set down before the lights went out
                self._go("IDLE", "card_at_destination")
                return dict(card_id=card_id, dst=dst, printing=j["scryfall_id"], delta=0, cards=ctx.get("cards"))
            self._set_height(dst, at_dst)
            if came != 0 or (set_down and abs(at_dst - before) > MISMATCH_MM):
                self._mark(dst, "fault", j["job_id"])
        return self._not_found(j, src_out)

    def _not_found(self, j: dict, src_out: bool = False) -> None:
        """Recovery: the card is at neither end. With the source tray out (`src_out`) it may have fallen back and gone out with it:
        a catalogued tray is doubted, since the catalog now says the card left it. Not after a look at that tray, whose
        card stays in the catalog and which is looked at again; and the feed tray has no catalog to doubt (T-0398)."""
        if src_out and j["src"] not in (self.input, j["dst"]):
            self._mark(j["src"], "fault", j["job_id"])
        with self.db:
            if j["card_id"] is not None:
                self._move(j["card_id"], "correction", j["src"], None, "dropped", j["job_id"])
            self.db.execute("UPDATE service_inflight SET phase = 'loose'")
        catalog.rebuild_placement(self.db)
        self._go("LOOSE", "card_not_found")
        return None
