# ICD-05 — Catalog schema

Status: **Frozen** (gate G2, 2026-12-28, R-20261228-1511-synthesizer: names, shapes, frames and pin tables change only by an ADR naming every lane affected; a bench measurement may replace an `[assumed]` value with one change-log line; tuning values stay outside the freeze: ADR-0021 decision 5, `README.md`). Before the freeze: Draft, **ready to freeze** (T-0491, 2026-12-28; section 5 says what the freeze covers). Changes: (T-0018, 2026-12-01; pocket check log added by T-0050, ADR-0012; amended for the pick-and-place
state machine by T-0075, 2026-12-04: sections 2, 3.3, 3.5 to 3.9, 4, 5; mismatch threshold in 3.6 by T-0092, 2026-12-05;
`name_only` identifications recorded by T-0085, 2026-12-06: sections 1, 2, 3.4, 3.9, 5; the wall's columns by T-0170,
2026-12-09: sections 1, 2, 3.2, 3.3, 3.6, 3.10, 5; matching against a `name_only` card's candidates by T-0193,
2026-12-10: sections 1, 2, 3.4, 3.9; the calibration record and the wall questions read from the catalog by T-0226,
2026-12-11: sections 1, 2, 3.10, 3.11, 5; one rule for the floor kept, and the level record written when sent, by
T-0265, 2026-12-11: sections 2, 3.11; an `exact` reading matched to `exact` cards of its printing before any
`name_only` card, and 3.9's start-up column check stated as the code has it, by T-0241, 2026-12-13: sections 3.4,
3.9; a re-verify's readings matched to the pocket's cards as a whole at its floor, settling only what the stack's order
decides, and the correction reason `rematch`, by T-0280, 2026-12-13: sections 3.3, 3.4; a re-verify stopped before its
floor settles nothing and doubts its hold (`service_reverify`, cause `reverify_stopped`), and a settle needs the stack's
order and the ranks to agree, by T-0291, 2026-12-14: sections 1, 2, 3.4, 3.6, 3.9; the camera's station calibration by T-0295,
2026-12-22: sections 2, 3.12; the calibration record compared with the firmware's and sent again, by T-0323,
2026-12-23: section 3.11; delivered cards checked out by the service when it finds the retrieved tray empty
(`service_tray_look`), by T-0342, 2026-12-23: sections 1, 2, 3.5, 3.8; when the feed tray counts as empty, by T-0346,
2026-12-23: section 3.8; jobs, by T-0352, 2026-12-23: sections 1, 2, 3.13; a tray's touch with the card on the cup kept for
recovery (`dst_h`), and a pile's height moved with its floor at a first calibration, by T-0347, 2026-12-23: sections 2, 3.6,
3.8, 3.9, 3.11; what a retrieval keeps with its job (`service_job.detail`), and the deck of a delivered card, by T-0360, 2026-12-23: sections
2, 3.5, 3.13; the reject tray's cards leaving the catalog when the service finds it empty, and `service_tray_look` by tray, by T-0382,
2026-12-24: sections 1, 2, 3.5, 3.7, 3.8; whether the wall's calibration still stands after a stalled track motor (`service_track_cal`), by T-0390,
2026-12-24: sections 1, 2, 3.11, 3.12; the cards a retrieval chose and the extra ones it found, kept with its job, by T-0402, 2026-12-24: sections 3.5, 3.13;
a new catalog takes the columns the first count finds, by T-0407, 2026-12-24: section 3.10;
how near a height a touch after a fault must be, and touched again when it is not, by T-0430, 2026-12-24: section 3.6;
what counts as never calibrated, by T-0426, 2026-12-24: sections 3.10, 3.11;
a corrected card found by what the camera said of it before, by T-0446, 2026-12-25: sections 3.3, 3.4, 3.5;
a stopped re-verify goes on from its readings (`service_reverify_start`, `service_reverify_read`), and the two cards of a double matched in the order
they lay, by T-0306, 2026-12-26: sections 1, 2, 3.4, 3.6, 3.9; the station's own offset ends the camera's calibration, by T-0325,
2026-12-26: section 3.12; a jam cleared on a tray that was put back, by T-0364, 2026-12-27: sections 3.6, 3.8; why a reading is or is not trusted (`ident_log.reason`), by T-0383, 2026-12-27: sections 2, 3.4, 3.9;
photos (`service_photo`) and the screen's setting (`service_settings`), by T-0454, 2026-12-27: sections 1, 2, 3.7, 3.9, 3.14, 3.15;
a card logged before a look raises the height the look compares with, and what recovery does with a tray that is out, by T-0398, 2026-12-27: sections 3.5, 3.6;
the deck of a card nobody asked for, by T-0425, 2026-12-28: section 3.5;
three names nothing used taken out (`ident_log.image_ref`, `pocket.enabled`, the job kind `resolve`), and nothing left open, by T-0491, 2026-12-28: sections 2, 3.13, 3.14, 5;
the order of a corrected card in its own pocket, by T-0451, 2026-12-28: section 3.4;
a source tray that is out is not touched again in a cycle, by T-0487, 2026-12-29: section 3.8;
a reading of `none` kept in its place (`service_reverify_read.scryfall_id` may be NULL, a `service_…` table, outside the freeze: C-2343), and a check's new
cards always in the floor's match, by T-0499, 2026-12-29: sections 2, 3.4, 3.9;
the one card of a pocket that could not be read keeps its row, by T-0532, 2026-12-30: sections 3.3, 3.4, 3.5;
the camera's scale and focus given back from the calibration's row at a start, by T-0547, 2026-12-31: section 3.12; no table, view or column changed).
Frozen at G2. Owner: `app`.
Boundary: the SQLite database on the Pi, as read and written by the service (planner, intake, API)
and read by the simulation twin and the export tools.

## 1. What this defines

The machine stores cards in pockets as ordered stacks and never sorts them (ADR-0001). The catalog is
therefore two things: an **append-only log** of what happened, and a **current-state table** that is
nothing more than the log replayed. If they ever disagree, the log wins and the state is rebuilt.

| Entity | Table | Kind |
| --- | --- | --- |
| Printing (Scryfall identifiers) | `printing` | Reference data, reloaded from Scryfall bulk data |
| Pocket | `pocket` | Configuration, written at setup and when a column is added (3.10) |
| Column log | `column_log` | **Append-only source of truth** for which columns of the wall are there (3.10, ADR-0027) |
| Deck (checkout target) | `deck` | User data |
| Card instance | `card` | One row per physical card, created at first intake |
| Move log | `move_log` | **Append-only source of truth** for where cards are |
| Identification log | `ident_log` | **Append-only source of truth** for what each card is |
| Candidate printings | `ident_candidate` | Append-only: the printings a `name_only` identification may be (3.4) |
| Pocket check log | `pocket_check_log` | **Append-only source of truth** for whether a pocket's recorded stack can be trusted |
| Ordered position | `placement` | Derived: replay of `move_log` |
| Checkout | `checkout` (view) | Derived: cards whose last move was a checkout |
| Column state | `column_state` (view) | Derived: `ready`, `uncalibrated`, `absent` or `gone`, from the latest `column_log` row (3.10) |
| Pocket state | `pocket_state` (view) | Derived: `ok` or `suspect` from the latest `pocket_check_log` row, or its column's `uncalibrated` or `absent` (3.10) |
| Card options | `card_option` (view) | Derived: every printing a catalogued card may be, ranked, for matching a reading to it (3.4) |
| Calibration record | `service_pocket_cal`, `service_level_cal`, `service_cup_cal`, `service_track_cal` | Service working state: what the calibration job learnt, and whether it still stands (3.11) |
| Missing card | `missing` (view) | Derived: cards whose last move was a correction to outside (3.7) |
| Pocket height | `service_pocket_height` | Service working state: the last touch height per pocket (3.8) |
| Card in flight | `service_inflight` | Service working state: at most one row, the card cycle in progress (3.9) |
| Trays to be looked at | `service_tray_look` | Service working state: a row for the retrieved (T-0342) and the reject tray (T-0382) each, if it was out with catalogued cards on it (3.5) |
| Photo | `service_photo` | Service working state: the file of the photo kept of a card, one at most (3.14, T-0454) |
| Setting | `service_settings` | User data: what a person set for the machine screen, one row at most (3.15, T-0454) |
| Job | `service_job` | One row per job a person started, running or ended (3.13, T-0352) |
| Re-verify not yet at its floor | `service_reverify` | Service working state: at most one row, the re-verify in progress and its hold and spare (3.9, T-0291) |
| Readings of a re-verify | `service_reverify_start`, `service_reverify_read` | Service working state: what the last re-verify began with and each reading so far, until its floor, so that a stopped one can go on (3.9, T-0306) |

Requirements covered: R2 (always know where each card is), R3 (planner reads `placement`), R4 (search,
fix misidentified cards, Moxfield export), R5 (printing and count only), and the "checked out to a deck" want.

## 2. Schema

SQLite, `PRAGMA foreign_keys = ON`, journal mode WAL, `PRAGMA synchronous = FULL` (3.9 says why). Timestamps are
UTC ISO-8601 text. This block is the normative DDL; it is executed as written by the twin's and the service
model's tests on every change (`simulation/twin/catalog.py` reads it out of this file).

```sql
-- Reference data: one row per Scryfall card object ("printing").
CREATE TABLE printing (
  scryfall_id      TEXT PRIMARY KEY,          -- Scryfall `id` (UUID)
  oracle_id        TEXT NOT NULL,             -- Scryfall `oracle_id`; see 3.1 for reversible cards
  name             TEXT NOT NULL,             -- Scryfall `name`; faces joined with " // "
  set_code         TEXT NOT NULL,             -- Scryfall `set`
  set_name         TEXT NOT NULL,
  collector_number TEXT NOT NULL,             -- text: may contain letters or symbols
  lang             TEXT NOT NULL,
  layout           TEXT NOT NULL,
  released_at      TEXT NOT NULL
);
CREATE INDEX printing_name   ON printing (name COLLATE NOCASE);
CREATE INDEX printing_oracle ON printing (oracle_id);
CREATE INDEX printing_set    ON printing (set_code, collector_number);

-- Configuration: every pocket the picker can reach.
CREATE TABLE pocket (
  pocket_id  INTEGER PRIMARY KEY,
  label      TEXT NOT NULL UNIQUE,            -- human name; physical address comes from ICD-01
  role       TEXT NOT NULL CHECK (role IN ('storage','input','output','reject','scratch')),
  capacity   INTEGER NOT NULL CHECK (capacity > 0),
  column_no  INTEGER NOT NULL CHECK (column_no BETWEEN 0 AND 3)   -- ADR-0027 column, 0 at the tower (ICD-01 section 2;
                                                                  -- T-0268: every row has one)
);

-- Append-only. One row each time the service learns that a column of the wall came, went or was calibrated (3.10).
CREATE TABLE column_log (
  seq        INTEGER PRIMARY KEY AUTOINCREMENT,
  ts         TEXT NOT NULL,
  column_no  INTEGER NOT NULL CHECK (column_no BETWEEN 0 AND 3),
  event      TEXT NOT NULL CHECK (event IN ('present','added','calibrated','absent','gone')),
  travel_mm  REAL,                                     -- MEASURE_WALL's travel behind the count, if a count did it
  job_id     TEXT
);
CREATE TRIGGER column_log_no_update BEFORE UPDATE ON column_log
  BEGIN SELECT RAISE(ABORT, 'column_log is append-only'); END;
CREATE TRIGGER column_log_no_delete BEFORE DELETE ON column_log
  BEGIN SELECT RAISE(ABORT, 'column_log is append-only'); END;

CREATE TABLE deck (
  deck_id  INTEGER PRIMARY KEY,
  name     TEXT NOT NULL UNIQUE
);

-- One row per physical card. Identity and location are NOT stored here; they are derived.
CREATE TABLE card (
  card_id     INTEGER PRIMARY KEY,
  created_at  TEXT NOT NULL
);

-- Append-only. One row per completed card movement.
CREATE TABLE move_log (
  seq          INTEGER PRIMARY KEY AUTOINCREMENT,
  ts           TEXT NOT NULL,
  card_id      INTEGER NOT NULL REFERENCES card (card_id),
  kind         TEXT NOT NULL CHECK (kind IN ('intake','transfer','checkout','remove','correction')),
  from_pocket  INTEGER REFERENCES pocket (pocket_id),   -- NULL = card was outside the machine
  to_pocket    INTEGER REFERENCES pocket (pocket_id),   -- NULL = card leaves the machine
  to_position  INTEGER,                                 -- corrections only; NULL = on top
  reason       TEXT,                                    -- 'file','dig','deliver','reject','restore',... (statistics only)
  job_id       TEXT,                                    -- groups the moves of one request
  deck_id      INTEGER REFERENCES deck (deck_id),       -- checkouts only
  CHECK (from_pocket IS NOT NULL OR to_pocket IS NOT NULL OR kind = 'remove'),   -- both NULL: a write-off, see 3.7
  CHECK ((kind = 'intake')   = (from_pocket IS NULL)  OR kind IN ('correction','remove')),
  CHECK ((kind IN ('checkout','remove')) = (to_pocket IS NULL) OR kind = 'correction'),
  CHECK (to_position IS NULL OR kind = 'correction'),
  CHECK (deck_id IS NULL OR kind = 'checkout')
);
CREATE INDEX move_log_card ON move_log (card_id, seq);
CREATE INDEX move_log_job ON move_log (job_id) WHERE job_id IS NOT NULL;   -- a job's results (3.13)
CREATE TRIGGER move_log_no_update BEFORE UPDATE ON move_log
  BEGIN SELECT RAISE(ABORT, 'move_log is append-only'); END;
CREATE TRIGGER move_log_no_delete BEFORE DELETE ON move_log
  BEGIN SELECT RAISE(ABORT, 'move_log is append-only'); END;

-- Append-only. One row each time a card's identity is set or changed.
CREATE TABLE ident_log (
  seq          INTEGER PRIMARY KEY AUTOINCREMENT,
  ts           TEXT NOT NULL,
  card_id      INTEGER NOT NULL REFERENCES card (card_id),
  scryfall_id  TEXT REFERENCES printing (scryfall_id),  -- NULL = could not identify
  source       TEXT NOT NULL CHECK (source IN ('vision','user')),
  confidence   REAL,                                    -- from ICD-06; NULL for user entries
  printing_sure INTEGER NOT NULL DEFAULT 1              -- 0 = ICD-06 'name_only': the name is certain, scryfall_id is
                CHECK (printing_sure IN (0, 1)),        -- the best guess, the others are in ident_candidate (3.4)
  reason       TEXT,                                    -- ICD-06's `reason`: why the reading is or is not trusted (3.4); NULL for user entries
  CHECK (printing_sure = 1 OR scryfall_id IS NOT NULL)
);
CREATE INDEX ident_log_card ON ident_log (card_id, seq);
CREATE TRIGGER ident_log_no_update BEFORE UPDATE ON ident_log
  BEGIN SELECT RAISE(ABORT, 'ident_log is append-only'); END;
CREATE TRIGGER ident_log_no_delete BEFORE DELETE ON ident_log
  BEGIN SELECT RAISE(ABORT, 'ident_log is append-only'); END;

-- Append-only. For an ident_log row with printing_sure = 0: every printing the card may be, best first.
-- rank 0 is the row's own scryfall_id. Rows with printing_sure = 1 have none.
CREATE TABLE ident_candidate (
  ident_seq    INTEGER NOT NULL REFERENCES ident_log (seq),
  rank         INTEGER NOT NULL CHECK (rank >= 0),
  scryfall_id  TEXT NOT NULL REFERENCES printing (scryfall_id),
  PRIMARY KEY (ident_seq, rank),
  UNIQUE (ident_seq, scryfall_id)
);
CREATE TRIGGER ident_candidate_no_update BEFORE UPDATE ON ident_candidate
  BEGIN SELECT RAISE(ABORT, 'ident_candidate is append-only'); END;
CREATE TRIGGER ident_candidate_no_delete BEFORE DELETE ON ident_candidate
  BEGIN SELECT RAISE(ABORT, 'ident_candidate is append-only'); END;

-- Append-only. One row each time the machine stops, or resumes, trusting what it has recorded about a pocket.
CREATE TABLE pocket_check_log (
  seq        INTEGER PRIMARY KEY AUTOINCREMENT,
  ts         TEXT NOT NULL,
  pocket_id  INTEGER NOT NULL REFERENCES pocket (pocket_id),
  event      TEXT NOT NULL CHECK (event IN ('suspect','verified')),
  cause      TEXT NOT NULL,                             -- see 3.6 for what each means
  job_id     TEXT,                                      -- the request during which it happened, if any
  CHECK ((event = 'suspect'  AND cause IN ('height_mismatch','jam','obstructed','pick_failed','spread','fault','user','wall_changed','reverify_stopped'))
      OR (event = 'verified' AND cause IN ('reverify','resolved','double_confirmed','height_ok','user')))
);
CREATE INDEX pocket_check_log_pocket ON pocket_check_log (pocket_id, seq);
CREATE TRIGGER pocket_check_log_no_update BEFORE UPDATE ON pocket_check_log
  BEGIN SELECT RAISE(ABORT, 'pocket_check_log is append-only'); END;
CREATE TRIGGER pocket_check_log_no_delete BEFORE DELETE ON pocket_check_log
  BEGIN SELECT RAISE(ABORT, 'pocket_check_log is append-only'); END;

-- Derived state: where every card inside the machine is. position 0 is the bottom of the stack.
CREATE TABLE placement (
  card_id    INTEGER PRIMARY KEY REFERENCES card (card_id),
  pocket_id  INTEGER NOT NULL REFERENCES pocket (pocket_id),
  position   INTEGER NOT NULL CHECK (position >= 0),
  UNIQUE (pocket_id, position)
);

-- Derived: current identity of each card (latest ident_log row; a user entry is just a later row).
-- outcome is ICD-06's word: 'exact', 'name_only' (pick the printing among ident_candidate for ident_seq) or 'none'.
CREATE VIEW card_identity AS
SELECT i.card_id, i.scryfall_id, i.source, i.confidence, i.seq AS ident_seq,
       CASE WHEN i.scryfall_id IS NULL THEN 'none' WHEN i.printing_sure = 1 THEN 'exact' ELSE 'name_only' END AS outcome
FROM ident_log i
WHERE i.seq = (SELECT MAX(seq) FROM ident_log WHERE card_id = i.card_id);

-- Derived: every printing a catalogued card may be (T-0193), for matching a photographed card to it (3.4).
-- rank 0 is the card's own scryfall_id; a 'name_only' card adds the rest of its ident_candidate rows. 'none' has none.
CREATE VIEW card_option AS
SELECT ci.card_id, ci.scryfall_id, 0 AS rank FROM card_identity ci WHERE ci.scryfall_id IS NOT NULL
UNION
SELECT ci.card_id, c.scryfall_id, c.rank FROM card_identity ci
JOIN ident_candidate c ON c.ident_seq = ci.ident_seq AND c.rank > 0
WHERE ci.outcome = 'name_only';

-- Derived: cards currently checked out, and to which deck.
CREATE VIEW checkout AS
SELECT m.card_id, m.deck_id, m.seq AS out_seq, m.ts AS out_ts
FROM move_log m
WHERE m.kind = 'checkout'
  AND m.seq = (SELECT MAX(seq) FROM move_log WHERE card_id = m.card_id);

-- Derived: cards the review queue must show (R4 "fix misidentified cards"): no identity, on the reject tray, or a
-- printing still to pick ('name_only': filed in storage under its best guess, findable by name meanwhile).
CREATE VIEW review_queue AS
SELECT p.card_id, p.pocket_id, ci.scryfall_id, ci.confidence, COALESCE(ci.outcome, 'none') AS outcome, ci.ident_seq
FROM placement p
JOIN pocket k ON k.pocket_id = p.pocket_id
LEFT JOIN card_identity ci ON ci.card_id = p.card_id
WHERE ci.scryfall_id IS NULL OR k.role = 'reject' OR ci.outcome = 'name_only';

-- Derived: each column's state (3.10). A column with no log rows is not listed.
CREATE VIEW column_state AS
SELECT l.column_no,
       CASE l.event WHEN 'present' THEN 'ready' WHEN 'calibrated' THEN 'ready' WHEN 'added' THEN 'uncalibrated'
                    ELSE l.event END AS state,
       l.ts AS since
FROM column_log l
WHERE l.seq = (SELECT MAX(seq) FROM column_log WHERE column_no = l.column_no);

-- Derived: whether each pocket's recorded stack can be trusted, and whether it can be used at all. A pocket with no
-- check rows in a ready (or unlogged) column is 'ok'. 'absent' and 'uncalibrated' come from the column (3.10) and
-- win over the check log; a 'gone' column's pockets read 'absent' too.
CREATE VIEW pocket_state AS
SELECT k.pocket_id,
       CASE WHEN w.state IN ('absent','gone') THEN 'absent' WHEN w.state = 'uncalibrated' THEN 'uncalibrated'
            WHEN c.event = 'suspect' THEN 'suspect' ELSE 'ok' END AS state,
       c.cause, c.ts AS since
FROM pocket k
LEFT JOIN column_state w ON w.column_no = k.column_no
LEFT JOIN pocket_check_log c
  ON c.seq = (SELECT MAX(seq) FROM pocket_check_log WHERE pocket_id = k.pocket_id);

-- Derived: cards the machine lost track of (3.7). Still in the catalog, in no pocket, not checked out.
CREATE VIEW missing AS
SELECT m.card_id, m.from_pocket AS last_pocket, m.reason, m.seq AS lost_seq, m.ts AS lost_ts
FROM move_log m
WHERE m.kind = 'correction' AND m.to_pocket IS NULL
  AND m.seq = (SELECT MAX(seq) FROM move_log WHERE card_id = m.card_id);

-- Service working state (3.8, 3.9). Not logs and not derived: the service updates these rows in place.
CREATE TABLE service_pocket_height (
  pocket_id  INTEGER PRIMARY KEY REFERENCES pocket (pocket_id),
  height_mm  REAL NOT NULL,                 -- last touch, adjusted for the service's own moves since
  ts         TEXT NOT NULL
);
CREATE TABLE service_inflight (             -- at most one row: the card cycle in progress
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
CREATE TABLE service_reverify (             -- at most one row: a re-verify that has not reached its floor (3.6, 3.9; T-0291)
  one        INTEGER PRIMARY KEY CHECK (one = 1),
  pocket_id  INTEGER NOT NULL,              -- the pocket being verified
  hold       INTEGER NOT NULL,              -- where its cards are set down
  spare      INTEGER NOT NULL,              -- where a resolve puts a second card
  job_id     TEXT,
  ts         TEXT NOT NULL
);
CREATE TABLE service_reverify_start (  -- at most one row: how the last re-verify began, until its floor, so that a stopped one can go on (T-0306)
  one        INTEGER PRIMARY KEY CHECK (one = 1),
  pocket_id  INTEGER NOT NULL,
  hold       INTEGER NOT NULL,
  spare      INTEGER NOT NULL,
  cards      TEXT NOT NULL,                 -- JSON: the pocket's cards when it began, bottom first
  moves_seq  INTEGER                        -- the newest move_log row when it stopped; NULL: it has not stopped
);
CREATE TABLE service_reverify_read (  -- its readings so far, in the order the camera made them (T-0306)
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
CREATE TABLE service_tray_look (            -- a row per tray that was out with catalogued cards on it (3.5): the retrieved (T-0342), the reject tray (T-0382)
  pocket_id  INTEGER PRIMARY KEY,
  height_mm  REAL,                          -- the pile's stored height before it came out; NULL: none was stored
  ts         TEXT NOT NULL
);
CREATE TABLE service_pocket_cal (           -- the calibration job's record, one row per grid position (3.11)
  pocket_id  INTEGER PRIMARY KEY,           -- ICD-01 position: a pocket, or the photo station (no `pocket` row)
  dx         REAL,                          -- sent with SET_POCKET_OFFSET, mm
  dy         REAL,
  top_z      REAL,                          -- wall top beside it, Z_motion
  floor_z    REAL,                          -- the floor kept, Z_motion, by the rule of 3.11 (touched empty; else held, or moved with a reseated bin; else the land less the drawn depth); NULL: the drawing's
  floor_top_z REAL,                         -- the land floor_z was set against (3.11 rule 2 compares with it, not with top_z); NULL: top_z
  ts         TEXT NOT NULL,
  job_id     TEXT
);
CREATE TABLE service_level_cal (            -- SET_LEVEL_OFFSET as last sent (3.11)
  level      INTEGER PRIMARY KEY,
  dz         REAL NOT NULL,
  ts         TEXT NOT NULL
);
CREATE TABLE service_cup_cal (              -- the cup's effective radius at the reference height (3.11)
  one        INTEGER PRIMARY KEY CHECK (one = 1),
  r_eff      REAL NOT NULL,
  ts         TEXT NOT NULL
);
CREATE TABLE service_track_cal (            -- at most one row: whether the wall's calibration still stands (3.11, T-0390)
  one        INTEGER PRIMARY KEY CHECK (one = 1),
  slips      INTEGER,                       -- the firmware's track_slips the calibration goes by; NULL: never read
  lost_at    TEXT,                          -- since when every pocket's calibration counts as lost; NULL: it stands
  cause      TEXT CHECK (cause IN ('track_stalled','track_not_found')),
  CHECK ((lost_at IS NULL) = (cause IS NULL))
);
CREATE TABLE service_station_cal (          -- at most one row: the camera's station calibration (3.12, T-0295)
  one        INTEGER PRIMARY KEY CHECK (one = 1),
  file       TEXT NOT NULL,                 -- ICD-06 section 1a's record, a file name in the service's data folder
  sha256     TEXT NOT NULL,                 -- of that file
  settings   TEXT NOT NULL,                 -- JSON: what it was taken with, compared before each use
  stale      TEXT CHECK (stale IN ('picture_size')),   -- why it may not be used again; NULL: it may
  ts         TEXT NOT NULL,
  job_id     TEXT
);
CREATE TABLE service_photo (  -- the photo kept of a card, one at most (3.14, T-0454)
  card_id    INTEGER PRIMARY KEY REFERENCES card (card_id),
  file       TEXT NOT NULL,                 -- its name in `photos/`, never used again for another picture
  ts         TEXT NOT NULL
);
CREATE TABLE service_settings (  -- at most one row: what a person set for the machine screen (3.15, T-0454)
  one        INTEGER PRIMARY KEY CHECK (one = 1),
  screen_dim_after_s INTEGER NOT NULL,
  ts         TEXT NOT NULL
);
CREATE TABLE service_job (         -- one row per job, running or ended (3.13, T-0352)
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
CREATE UNIQUE INDEX service_job_open ON service_job (ended_at IS NULL) WHERE ended_at IS NULL;   -- one job at a time
```

## 3. Rules

### 3.1 Scryfall identifiers

- A printing is keyed by Scryfall's card `id`, described by Scryfall as "a unique ID for this card in
  Scryfall's database" [verified: https://scryfall.com/docs/api/cards, 2026-12-01]. This is the level R1 asks for ("exact printing").
- `oracle_id` groups all printings of the same card; Scryfall documents it as consistent across
  reprints [verified: https://scryfall.com/docs/api/cards, 2026-12-01]. Search and decklist retrieval ("any Lightning Bolt") use it.
- Scryfall omits top-level `oracle_id` for the `reversible_card` layout and puts it on each face
  [verified: https://scryfall.com/docs/api/cards, 2026-12-01]. The loader stores the first face's `oracle_id` for those rows.
- `collector_number` is text; Scryfall notes it can contain letters or symbols [verified: https://scryfall.com/docs/api/cards, 2026-12-01].
- Scryfall does not state that (`set`, `collector_number`, `lang`) is unique, so this schema does not
  declare it unique [verified: https://scryfall.com/docs/api/cards, 2026-12-01].
- `printing` is loaded from the **Default Cards** bulk file (every card in English, or its printed
  language if it exists in only one), listed at 420 MB uncompressed; the **All Cards** file with every
  language is listed at 2.01 GB [verified: https://www.scryfall.com/docs/api/bulk-data, 2026-12-01].
  Default Cards is the proposed source because R5 excludes language tracking. Consequence: a
  non-English card is catalogued as its English printing.
- Reloading `printing` is an upsert. A printing that a later bulk file no longer contains is kept, never
  deleted, because `ident_log` refers to it. Scryfall's docs do not say whether a card `id` can change or
  be merged [verified: https://www.scryfall.com/docs/api/bulk-data, 2026-12-01]; that `id`s are stable enough to use as a permanent key is [assumed].
- **What the service writes today** (T-0351): not the bulk file's rows but one row per printing that a card of the catalog is or may
  be, from the recognition index (ICD-06 section 5): `name`, `set_code`, `collector_number`. The index has nothing else, so `set_name`,
  `lang`, `layout` and `released_at` are empty and `oracle_id` is `name:<name>`, which groups the printings of one name. Rows are
  brought up to the installed index at each start. Without card data a new row is named by its id until there is an index.
- Foil, condition and language are deliberately absent (R5).

### 3.2 Pockets

- `pocket_id` is the key every other lane uses for a pocket. Its physical address (block, column, row,
  coordinates) belongs to ICD-01; its motion target belongs to ICD-03. This ICD only requires that the
  mapping is one-to-one.
- **Pocket ids are numbered by column** (ADR-0027 section 6, ICD-01 section 2): `pocket_id = 12 × column + 6 × level
  + 3 × row + k + 1`, column 0 at the tower. **A column added at the right takes the next twelve ids, and no pocket
  that already exists changes its id**, so no filed card is renumbered (T-0170; `test_pickplace.py`,
  `test_adding_a_column_keeps_every_filed_card_at_its_id`). `column_no` is the column of that formula, and every
  `pocket` row has one (`NOT NULL`, T-0268): whoever writes the row knows its ICD-01 address. An id names a
  position on the wall, not a bin: a column taken off and put back at the right-hand end takes that end's ids (3.10).
  A catalog still numbered by row (the twin's default until T-0177) works at its width; a change of width with it is a
  fault.
- `capacity` is in cards. The planning value is 100 per pocket [assumed] (ARCHITECTURE v0); it is a
  per-row setting, not a constant, so bench results can change it without a schema change.
- Roles follow ARCHITECTURE v0: one `input`, one `output`, one `reject`, two `scratch`, the rest
  `storage` [assumed]. The schema does not fix these counts.
- The **input pocket holds uncatalogued cards**. A card gets a `card` row and its first `move_log` row
  only when it has been lifted, photographed and placed somewhere. `placement` never contains the input pocket.

### 3.3 Move log and replay

A `move_log` row is written only after the motion layer confirms the card was placed, in the same
database transaction that updates `placement`, stores the destination's new height (3.8) and deletes the
in-flight row (3.9). Nothing is written to `move_log` at the pick. Replay rule, applied to rows in `seq` order starting
from an empty `placement`:

1. If `from_pocket` is not NULL: delete the card's `placement` row and close the gap (cards above it move down one).
2. If `to_pocket` is not NULL: insert the card at `to_position`, or on top if that is NULL (cards at or above it move up one).

For every kind except `correction`, the card must be the top card of `from_pocket` at step 1, because the
picker can only take the top card. A replay that finds otherwise reports a corrupt log instead of guessing.

| Kind | from → to | Meaning |
| --- | --- | --- |
| `intake` | outside → pocket | First filing, or return of a checked-out card (same `card_id`, see 3.5) |
| `transfer` | pocket → pocket | Any machine move: dig, restore, deliver to output |
| `checkout` | pocket → outside | User took the card from the output pocket; `deck_id` optional |
| `remove` | pocket → outside, or outside → outside | Card left the collection for good. With both pockets NULL it writes off a card that is missing (3.7) or checked out |
| `correction` | any → any | The catalog is changed to match reality without a normal top-of-stack move. May take a card from the middle of a stack and may insert at `to_position` |

**Who writes a `correction`.** A person, through the app, or **the service itself** when the machine's own
measurements show the catalog is wrong (`software/service/STATE_MACHINE.md`, sections 5 to 7). The service
writes exactly these, each identified by `reason`:

| `reason` | from → to | When the service writes it |
| --- | --- | --- |
| `double` | pocket → pocket, with `to_position` | A transfer landed one card high and the source, touched again, confirmed that the next card came too. The second card is inserted just under the moved one |
| `dropped` | pocket → outside | The vacuum was lost away from any pocket the service can check, or recovery found the card at neither end |
| `removed_by_hand` | pocket → outside | A person cleared a jam by taking the card out |
| `missing` | pocket → outside | A re-verify reached the floor and the catalog still listed this card in the pocket |
| `reverify` | pocket → pocket | A re-verify photographed a card the catalog has in this pocket, but not on top |
| `found` | outside → pocket, or pocket → pocket | A re-verify photographed a card that the catalog has as missing, or in another suspect pocket |
| `rematch` | pocket → pocket with `to_position`, or outside → pocket | At a re-verify's floor its readings are matched to the pocket's cards as a whole (3.4, T-0280): a card the card-by-card match put under the wrong reading moves to the place where its reading's card lies. The card it displaces, read as no card at all, goes outside with reason `missing`. With kind `remove` (pocket → outside): a card this job itself had made for that reading, which never was one (3.4, T-0446). A `remove` of a card read as `none`, and right after it a correction to its place on the reject tray: the pocket's own card, which could not be read (3.4, T-0532) |
| `column_shift` | pocket → pocket, pocket → outside, outside → pocket | A person said a middle column was the one taken off: every card to its right moves one column (12 ids) down, keeping its stack position, and the taken column's cards go to the absent position at the end, by way of outside (3.10) |
| `column_gone` | pocket → outside | A person confirmed an absent column will not come back: its cards become `missing` (3.7, 3.10) |

A correction by the service is always evidence the machine measured (two touches that agree, or the camera).
The service never writes one to make a height check pass. `reason` stays descriptive: no rule in this ICD reads
it, and the `missing` view depends only on `kind` and `to_pocket`. Other `reason` values the service uses on
ordinary rows: `file`, `reject`, `return`, `found` (intake); `dig`, `deliver`, `restore`, `transfer`,
`reverify`, `resolve`, `empty_column` (transfer).

Reference replay (Python, standard library only). `placement` after this runs must equal `placement`
before it; the service runs this comparison at startup and the simulation twin runs it after every test.

```python
import sqlite3

def replay(db: sqlite3.Connection) -> dict[int, list[int]]:
    """Rebuild every pocket's stack (bottom first) from move_log alone."""
    stacks: dict[int, list[int]] = {}
    for seq, card, kind, src, dst, pos in db.execute(
        "SELECT seq, card_id, kind, from_pocket, to_pocket, to_position FROM move_log ORDER BY seq"
    ):
        if src is not None:
            stack = stacks.get(src, [])
            if card not in stack:
                raise ValueError(f"seq {seq}: card {card} is not in pocket {src}")
            if kind != "correction" and stack[-1] != card:
                raise ValueError(f"seq {seq}: card {card} is not on top of pocket {src}")
            stack.remove(card)
        elif any(card in s for s in stacks.values()):
            raise ValueError(f"seq {seq}: card {card} is already inside the machine")
        if dst is not None:
            stack = stacks.setdefault(dst, [])
            stack.insert(len(stack) if pos is None else pos, card)
    return stacks

def rebuild_placement(db: sqlite3.Connection) -> None:
    stacks = replay(db)
    with db:
        db.execute("DELETE FROM placement")
        db.executemany(
            "INSERT INTO placement (card_id, pocket_id, position) VALUES (?, ?, ?)",
            [(c, p, i) for p, stack in stacks.items() for i, c in enumerate(stack)],
        )
```

What is recorded while a card is in the air (picked but not yet placed) is section 3.9.

### 3.4 Identification

- Every recognition result is appended to `ident_log`, including failures (`scryfall_id` NULL).
  `confidence` is whatever ICD-06 defines; the threshold that sends a card to the reject pocket belongs to `vision`/`qa`, not this schema.
- **`reason` is ICD-06's `reason` for that reading, word for word (T-0383)**, whatever the outcome, or `not photographed` for a card that went to the
  reject tray without a picture because the camera's calibration or the card data was gone. It is for people and for measuring recognition: no rule
  of this document reads it. ICD-04's `ReviewItem.reason` words it. NULL in `user` rows, and in rows written before the column was there: the
  service adds it at start-up (`ALTER TABLE … ADD COLUMN`, 3.9).
- A user fixing a misidentified card appends a row with `source = 'user'`. Nothing is overwritten, so the
  history of what the machine believed is kept for measuring recognition accuracy.
- **ICD-06's three outcomes** (T-0085) map onto one `ident_log` row each:

  | ICD-06 `outcome` | `scryfall_id` | `printing_sure` | `ident_candidate` | Where the card goes |
  | --- | --- | --- | --- | --- |
  | `exact` | the printing | 1 | none | Storage |
  | `name_only` | the best guess (ICD-06 `id`) | 0 | every printing it may be, best first, rank 0 = the best guess | **Storage**, and `review_queue` lists it |
  | `none` | NULL | 1 | none | The reject tray; `review_queue` lists it |

  A `name_only` card is filed and never rejected: its name is certain (ICD-06 section 3; TH-R1a), so it is found and
  retrieved by name like any other card. Search and the planner read `card_identity.scryfall_id` (the best guess) and
  join `printing` for the name; anything that depends on the exact printing (an export with set codes, a price) reads
  `outcome` and treats `name_only` as "one of `ident_candidate`". The person picks the printing in the app: a row with
  `source = 'user'`, `printing_sure = 1`, and the card leaves the queue. Picking one of the candidates is the expected
  answer; any other printing is allowed (the person holds the card).
- **Matching a photographed card to a catalogued one** (re-verify, a found or returned card, 3.5, 3.7) uses the whole
  candidate list of a `name_only` reading, not only the best guess, **and every printing the catalogued card may be
  (`card_option`: its own printing, plus its candidates if it is `name_only`; T-0193)**. A reading and a card match
  when they share a printing. When several cards match, the one with the lowest *score* wins, the score being the
  smallest sum of the two ranks over the shared printings (0 = both best guesses agree); ties go to the rule's own
  order (oldest missing card, oldest checkout, top of the pocket). When it matches a card, the card keeps its catalog
  identity: a `name_only` reading never downgrades an earlier `exact` one, so no row is appended for it. **An `exact`
  reading that matches a `name_only` card settles it**: a `source = 'vision'` row with `printing_sure = 1` for the
  printing read, and the card leaves `review_queue` (T-0193). An `exact` reading outside a `name_only` card's
  candidates does not match it.
- **A card a person corrected is also what the camera said of it before (T-0446).** The camera may misread the same card the same way
  again, so a card with a `user` row also matches by its *old readings*: the `vision` rows before its last `user` row, `scryfall_id` and
  `ident_candidate`. The match changes nothing about its identity: no row is appended, and the person's answer stands.
  - In the pocket being re-verified any old reading counts, and the corrected card comes right after an `exact` card of the printing
    read (for a `name_only` reading: after every card of the pocket that matches by `card_option`), before missing cards. **When as many
    cards were read as the pocket held, the stack's order goes before that (T-0451)**: two corrected cards that are each other's old
    misreading keep their places.
  - Anywhere else (missing cards, other suspect pockets, open checkouts) it comes after every other catalogued card, through all steps.
    There an `exact` reading counts only against what an old reading named *first*: a sure reading of a printing that was merely among
    the candidates is better evidence of another card.
  - A card that is in the machine is not looked for at intake, so a real copy of the misread printing fed in meanwhile is a new card.
  - An `exact` reading does not settle a `name_only` card that is out of the machine while a corrected card that is out too was named
    as that printing first: either may be the one read.
  - What stays ambiguous: with the corrected card itself missing or checked out, a real card of the misread printing, not catalogued
    or not out, is taken for it. The catalog then holds one card fewer than the person has until the corrected card itself comes in again.
- **An `exact` reading goes to an `exact` card of that printing first (T-0241).** A settle is for good, and a
  `name_only` card whose best guess is the printing read scores 0 just as an `exact` card of it does. So an `exact`
  reading is matched in two passes: first against only the cards whose `card_identity` is `exact` with that
  `scryfall_id`, through every step of the rule (re-verify: the pocket it came from, missing cards, other suspect
  pockets; a card fed in: missing cards, then open checkouts); then, only if that found none, against every card
  through the same steps, `name_only` cards included, settling the one it finds. An `exact` card of the printing that
  is checked out therefore wins over an older missing `name_only` card that could be it. A `name_only` reading
  settles nothing and is matched in one pass.
- **A re-verify's readings are matched as a whole at its floor (T-0280).** One by one, a `name_only` reading whose
  wrong best guess is an exact card in the pocket takes that card, and the true copy, read `exact` next, finds no
  exact card left and settles a `name_only` card as the wrong printing. So in a re-verify the card-by-card match above
  only places each card for the moment and settles nothing. At the floor every reading that took a card from the
  pocket or from the missing cards is matched again, in one minimum-cost assignment, against the pocket's cards when
  the job began and every missing card a reading could be (T-0291). The cost of a reading being a card is, in this order: an `exact`
  reading on a card not `exact` as its printing (the second pass above); a missing card rather than one of the
  pocket's; the stack's order (the squared distance between the card's place from the top when the job began and the
  reading's: the camera reads top first, so a stray or a lost card shifts the places without reordering them); the
  score. Cards that change readings move by `rematch` corrections (3.3); a card no reading takes goes outside
  (`missing`). Then an `exact` reading on a `name_only` card settles it **only when the evidence decides it** (T-0280,
  T-0291): every card the pocket held when the job began was read, every other complete match that gives that reading
  another card costs at least one step of the stack's order more (or is impossible), and the ranks do not prefer another
  card for it (without the stack's order, the best match that gives it another card is no cheaper). A rank score alone,
  which wrong best guesses invert, never decides a settle, and neither does the first claim an `exact` card has to an `exact` reading: the step has to hold without
  it too (T-0532); where the stack's order and the ranks disagree nothing tells
  a crossed pair from a swapped one, and where a card of the pocket was not read the places are shifted, so neither
  is evidence. Then only an `exact` card, a lost card or no other possible match decides. Cards not settled stay in
  `review_queue`, right by their candidates. A reading that took a card from another suspect pocket keeps it. **The readings that made a new
  card take part too, with their new cards** (T-0446; in every re-verify since T-0499), at a cost above all others: another reading may have taken
  the card first, and the card's own reading made a new one. A new card given to another reading takes that reading's identity (a further `vision` row); one that no reading needs leaves by a
  `remove` row, reason `rematch`. A new card a person has named meanwhile stays as it is.
- **A reading of `none` keeps its place in the re-verify (T-0499).** The card is a new one on the reject tray and is matched to nothing, but its
  reading is counted with the others: the readings below it keep their own places, and the pocket's cards count as read when each card
  no reading took lay at the place of a `none`.
- **The one card that could not be read keeps its row (T-0532).** When exactly one card of the pocket was taken by no reading, exactly one reading
  was `none`, at that card's place, and as many cards were read as the pocket held, the unread card is that card. In the floor's transaction the
  new card leaves by a `remove` row (`rematch`) and the pocket's card takes its place on the reject tray by the next row, a `rematch` correction. No
  `ident_log` row is written on it: it keeps the identity it had, and the reading that said nothing stays on the removed card. `review_queue` lists
  it because it lies on the reject tray; the service tells it from other cards there by those two rows. In every other case which card the unread one was is a person's to say: its old row goes `missing`.
- **A re-verify that stops before its floor settles nothing (T-0291).** A jam, a fault, a loose card or a power cut
  stops it with its cards placed one reading at a time on the hold (and the spare), and the card in flight is logged
  the same way after `jam_cleared` or a restart. None of them is settled, and since that placement can be wrong (the
  card-by-card mechanism above), the hold and the spare, each that holds a card, become `suspect` (cause
  `reverify_stopped`, 3.6) once nothing is in flight. `service_reverify` (3.9) keeps the job open across a restart for this.
  **The next re-verify of the same pocket goes on with it (T-0306)**: its readings are kept (3.9), that of the card in flight included,
  and its floor matches all of them, before and after the stop, as if it had not stopped. One that is never gone on with settles nothing.
- **Two cards that came up together are matched in the order they lay (T-0306).** The camera sees the lower one of the pair first and the
  upper one when the pair is sorted out, so for the stack's order those two readings change places.

### 3.5 Checkout and return

- Delivering a card to the output pocket is a `transfer`. When the user confirms they took the cards,
  each becomes a `checkout` row (optionally with a deck). Until then the card is still "in the machine".
- **The service writes those rows itself when it finds the tray empty (T-0342, `Machine.look_at_tray`).** The tray coming
  out with delivered cards on it, or a service start, writes one `service_tray_look` row with the height the pile had.
  Once the tray is in again it is touched; within 0.55 mm of its floor (3.8: a seating may move it by more than a card)
  the cup also tries to pick, and only three tries without a card make it empty. Then every card in the output pocket gets
  a `checkout` row (reason `taken`, the `job_id` of its last move, and the deck of the job that delivered it (not of one that only put it aside and back, T-0402) or, if a later retrieval with a deck
  found the card there and counted it (`already`, 3.13), of that one; **no deck for a card that came along unasked**, below), top card first, **in
  the transaction that deletes the look's row**: a power cut leaves all of them or none, and with none the next start looks
  again. A tray found as it was deletes the row and changes nothing. Anything else asks a person (ICD-04 2b,
  `retrieved_tray_not_empty`) and keeps the row until it is settled.
  **A card that the retrieval's list did not want** (the second card of a double, still there because the job ended before it took it back, or because
  the tray was emptied first) gets its row with the same `job_id` and `deck_id` NULL (T-0425). If a later retrieval's list wanted it, it goes to that
  one's deck, and to none if that one has no deck. What the bringing job's list wanted is read from its `chosen` and `already` (3.13) and, for a card that came with its last move, from the list itself; what a later one wanted, from its `already`.
  A card logged onto the tray before the look (one held over it while it was out, or a delivery that recovery finished) raises the row's
  `height_mm` by one card in its own transaction (T-0377); otherwise it would make up for one a person took, and nobody would be asked.
- **The reject tray is looked at in the same way (T-0382)**, with a row and a question of its own (`reject_tray_not_empty`). Found empty, every card on it
  leaves the catalog in one transaction, top card first, reason `taken`, no `job_id` (the taking is no part of the intake that rejected it), by what is known of it:
  - `exact` or `name_only`, or named by a person: a `checkout` row with no deck. Fed in again it is the oldest open checkout its reading allows
    (3.4), so it takes up its row (`return`).
  - `none`: a `remove` row, a write-off. Nothing is known by which a later reading could be matched to it, so the card fed in again is a new one, and
    with the old row written off it is counted once. If a re-verify read a stored card as `none` and could not tell which it was (3.4, T-0532), that card's own row is `missing` and is still
    found by its printing; if it could, the card on the tray is that row, and leaves as the first kind.
  A `card_id` written off is not used again. A cycle that ends on this tray during the question adds one card to the row's `height_mm`.
- R5 tracks printing and count only, so two copies of the same printing are interchangeable. When a
  card comes in through intake and is identified, the service reuses an existing `card_id` for the `intake`
  row instead of creating a card. First match wins: the **oldest missing card of that printing** (3.7, reason
  `found`), then the **oldest open checkout of that printing** (reason `return`), then the same two among cards a person corrected,
  by what the camera said of them before (3.4, T-0446). If none exists, it is a new card.
  Missing comes first because a card the machine lost is the likeliest thing to turn up in the feed tray next.
- A deck's contents are the `checkout` view filtered by `deck_id`. No separate table is needed.

### 3.6 Suspect pockets

Added by ADR-0012 for a double pick found late by the stack-height check (ADR-0002, D3) and a fault that drops a
card in mid-move (finding T-0015, gap 5). Rewritten by T-0075 to match what the service does
(`software/service/STATE_MACHINE.md`, sections 5 to 7), which is the authority for the procedure; this section is
the authority for what gets recorded.

- A pocket is `suspect` when the service has evidence that its real stack may differ from `placement`.
  The service appends a `suspect` row; nothing in `move_log` or `placement` is changed at that moment.
- A pocket that is already `suspect` is not marked again, so `pocket_state.cause` is the first reason it was doubted.
- While a pocket is `suspect` the planner must not take a card from it, dig through it, or file a card onto
  it. Cards in it still appear in search, shown as not retrievable until the pocket is checked. Three kinds of
  cycle are exempt: a re-verify of the pocket, the sorting-out of a double pick (both pass the camera), and a move
  a person explicitly forces.

`suspect` rows, by `cause`. "Height" is a touch compared with the stored height of 3.8; a disagreement counts only
if a second touch repeats it. One card is 0.305 mm [verified: https://mtg.wiki/page/Card, 2026-12-01, via
`simulation/twin/params.py`]; the mismatch threshold is **0.15 mm** [assumed: lanes/qa/thresholds.md TH-H1], about
half a card, owned by `qa` and re-set from B-004's measured thickness, not part of this schema (added by T-0092;
`software/service/test_icd05.py` holds the service's value equal to this one).

| `cause` | Evidence | Pockets marked |
| --- | --- | --- |
| `height_mismatch` | The touch before a pick disagrees with the expected height | That pocket **and** the pocket that received the last card taken from it (a second card may have travelled with that one). For the feed tray, which has no catalog, only the receiver of the last intake |
| `height_mismatch` | The touch when a card is set down disagrees | The destination; if it read high, the source too (not the feed tray) |
| `height_mismatch` | A person cleared a jam and the touch afterwards does not match their answer | The source of the jammed move, unless it is the feed tray (the jammed pocket is already suspect, cause `jam`) |
| `jam` | A touch reads in the pocket mouth: before a pick, after the mouth stripped the card off the cup, or during recovery | That pocket |
| `obstructed` | The pocket mouth refused a card twice and the card is still on the cup (it is diverted to the reject tray) | The destination |
| `pick_failed` | No vacuum after the third pick attempt [assumed count] | The source (not the feed tray) |
| `spread` | A person forced a move out of a suspect pocket without the camera | The destination |
| `fault` | After a firmware fault or power loss, a recovery touch reads a height the in-flight record cannot explain | Only the pocket whose height is unexplained (table below) |
| `reverify_stopped` | A re-verify stopped before its floor (3.4, T-0291): its cards were placed one reading at a time and nothing has checked them as a whole | Its hold and its spare, each that holds a card, once the card in flight is dealt with (after `jam_cleared`, a loose card answered, a fault cleared, start-up, or the job's own stop). Cleared when the re-verify goes on and one touch of each finds its cards (`height_ok`, 3.9), or by their own re-verify |
| `user` | A person says a pocket was disturbed by hand (`POST /pockets/{pocket_id}/suspect`; written by the request itself, T-0359) | That pocket |
| `wall_changed` | The wall lost a column and a middle one could have been the one taken (every pocket that may have shifted), or a new column's pocket was not bare, or a returned or shifted pocket's first touch disagrees with its cards (3.10) | Those pockets. Cleared by a touch that agrees (`height_ok`) or a person's answer (`user`) |

**After a fault.** A firmware fault or power loss with a card on the cup does **not** by itself make any pocket
suspect. (The first draft of this section marked both pockets after every fault; a suspect pocket costs a re-verify of about
19 to 31 minutes for 60 cards [assumed speeds, STATE_MACHINE.md section 6], and two touches settle most cases.) The service homes and
touches the two pockets named in `service_inflight` with an empty cup. A single touch counts as one of the heights below only
within half of TH-H1 of it; otherwise it is made twice more, and the mean must lie within 0.12 mm, or it is "anything else"
(T-0430, `STATE_MACHINE.md` section 5; the touch behind `double_confirmed` and `height_ok` follows the same rule):

| Touch | Reading | Conclusion | Written |
| --- | --- | --- | --- |
| Source | in the mouth | The card fell back and lodged | `suspect` (`jam`) for the source; in-flight phase `jammed` |
| Source | `src_h0`, the height before the pick | It never left, or fell back flat | Nothing; in-flight row deleted |
| Source | one card lower | It left | Nothing; go on to the destination |
| Source | anything else | Unexplained | `suspect` (`fault`) for the source; go on |
| Destination | in the mouth | Lodged there | `suspect` (`jam`) for the destination; in-flight phase `jammed`, the move pending |
| Destination | one card higher, identity known (a tray: the rule below) | It was set down before the cut | The cycle's normal transaction (3.3) |
| Destination | unchanged | Not there | The card is missing (3.7); in-flight phase `loose` |
| Destination | anything else | Unexplained | `suspect` (`fault`) for the destination; the card is missing; phase `loose` |

**A tray as the destination** (T-0347). A tray may sit more than a card's thickness off its last seat, and a restart forgets
every tray's height (3.8), so the reading alone cannot tell the card from the seat. The in-flight row holds `dst_h`, the
touch made with the card on the cup just before the release (3.9), and that decides:

- `dst_h` present and the tray at that height: the card was set down, whether its identity is known or not (an unread card
  on its way to the reject tray gets the row it would have had). The tray is marked `fault` as well if the source is not
  exactly one card lower, or if the reading is further from the catalog's count than a first touch may be (3.8).
- `dst_h` present and the tray not at that height: the last two rows of the table. One card lower: someone took it off.
- `dst_h` absent and the tray has no stored height: the card never got there; the last two rows of the table, even if the tray
  happens to read one card higher. With a stored height (no restart since its last touch), the table as it stands.

**A tray that is out** (T-0377, T-0398). Before recovery touches a tray, source or destination, it reads that tray's switch. A tray that is
out, or has been since the switch was last read, is not touched: there is no pile, and the bay's floor is no height. No height is kept
from it. It is doubted (`fault`) only if the card may have gone out with it:

- *The destination*: only if the card had been set down on it (`dst_h` present). Either way the card is missing, phase `loose`.
- *The source*: the destination is still touched, and settles most cuts: one card higher, the card was set down. (If the
  destination is itself a tray, it is marked `fault` too, by the rule above: nothing shows that the source is exactly one card lower.) If the
  card is not found there, the phase is `loose` and a person is asked. A retrieved or reject tray is then doubted, because
  the card may have fallen back on it while the catalog now says it is missing. The feed tray has no catalog and is never doubted. A tray that was
  only being looked at (3.5) is not doubted: its card never left the catalog, and the look is still owed.

A destination not yet chosen (intake before the photo) is not touched. If only the service stopped (the firmware
is still homed and the vacuum is present) the card is still on the cup and the cycle simply continues.

`verified` rows, by `cause`. Nothing else clears a suspect pocket.

| `cause` | What happened | Pockets cleared |
| --- | --- | --- |
| `reverify` | The pocket was emptied through the camera and every difference written to `move_log` | The pocket |
| `resolved` | A double pick at intake or during a re-verify was sorted out on the spot: the unseen top card was picked again, photographed and set on a different pocket, and that place read right. The first pocket was touched again before anything was written, and showed whether one card or two had come (T-0403) | Both pockets |
| `double_confirmed` | A transfer landed one card high, the source read one card lower than a single pick explains, and the `double` correction (3.3) was written | Source and destination |
| `height_ok` | Same check, but the source read exactly one card lower: the source lost one card as planned | The source only; the destination stays suspect |
| `user` | A person confirms the pocket is right; or a person cleared a jam, said what they did, and the touch agrees (a tray with no stored height: 3.8's rule) | The pocket |

The vocabulary is enforced by the `CHECK` on `pocket_check_log`. Adding a cause is a schema change and goes through this ICD.
A catalog made before a cause was added keeps its old `CHECK`, which no statement can alter, and would refuse the mark. So
at start-up the service compares the table's causes with this document's and, if one is missing, rebuilds
`pocket_check_log` from section 2's statements in one transaction, every row and `seq` kept (`Machine._migrate_check_log`, T-0298).

### 3.7 Missing cards

A card is **missing** when its last `move_log` row is a `correction` to outside (`to_pocket` NULL): the machine
knows the card left its pocket and does not know where it is. It is still in the catalog, in no pocket and not
checked out. The `missing` view lists these cards with the pocket they were last in.

- Written by the service with reason `dropped`, `removed_by_hand` or `missing` (3.3), or by a person correcting the catalog.
- A missing card stops being missing in one of three ways:
  1. Its printing comes through the feed tray: intake reuses the oldest missing `card_id` of that printing (3.5).
  2. Its printing turns up in a re-verify: a `correction` from outside to the holding pocket, reason `found`.
  3. A person writes it off (ICD-04 `POST /cards/{card_id}/write_off`, T-0454): a `remove` row with both pockets NULL, reason `written_off`. (A `remove` row from the reject tray is the service's own, 3.5.)
- A checked-out card is written off with the same row. The app's request writes it, not the machine's thread, so the transactions in which the
  machine chooses a missing or checked-out card and moves it take the write lock first (`BEGIN IMMEDIATE`: the end of a cycle, a re-verify's floor).
  Without that a card could be written off after it was chosen, and moved in after that.
- Copies of a printing are interchangeable (R5), so "the same card" means "a card of the same printing".
- A missing card is not `placement`, so the planner never plans around it. Search shows it as missing (section 4).
  It is left out of the Moxfield export until it is found.
- `card_id`s are never reused, but a missing card's row is **continued**, not replaced, so counts do not double
  when a dropped card is fed in again.

### 3.8 Pocket heights (`service_pocket_height`)

The stack-height check compares one touch with an earlier touch of the same pocket, never with count × card
thickness (finding T-0041, rule a): pile height depends on curl and pressure, and only differences are reliable.
The earlier touch has to survive a restart, so it is stored here.

- `height_mm` is the height above **that pocket's own floor** at which an empty cup's contact switch would close
  now: the last touch, lowered by one card when the service picks from the pocket and raised by one when it places.
- No row means there is nothing to compare with. For a catalogued pocket the service then falls back, once, to
  count × 0.305 mm above the floor kept (3.11); for the feed tray it accepts whatever the first touch reads.
- **A tray's first touch after it was put back is its baseline** (T-0339). A tray's floor may move by up to 0.5 mm at each
  seating `[assumed: lanes/qa/thresholds.md TH-Y3]`, more than a card. So where a catalogued tray (retrieved, reject)
  has no row, a first touch within **0.55 mm** of the fallback is stored and raises no doubt (0.5 and 0.05 for the
  touches' scatter `[judgment call, T-0339]`; two cards are 0.61 mm). Two rules keep a real error from passing as the seat:
  - *A card set down* that reads more than TH-H1 off: the source is touched with an empty cup first. It lost only the one
    card: the reading is the seat, or, past 0.55 mm, only the tray is doubted. It lost more: that many cards came, and
    3.6 applies as for any double.
  - *A card taken off*: only for a plain transfer of a catalogued card. A re-verify or a double being sorted out compares
    as before.

  *The source is a tray that is out by then* (T-0487): it is not touched. A reading from 0.55 mm under one card to 0.245 mm under it can only be
  one card, and is the seat. Any other reading that is more than TH-H1 off puts the tray in doubt (3.6), since one card on a
  high tray and two on a low one read alike.

  *A jam cleared on such a tray* (T-0364) is judged by the source first (one card lower for each card that was in the mouth), then by a try
  to pick from the tray up to 0.65 mm over its floor (a card, or none), and by the height only to 0.65 mm, the feed tray's figure below. The source is doubted (3.6) only if more than its one card
  left it; the tray if it is not as the person said, or holds a card too many.

  The look of 3.5 comes first and takes the baseline, so these rules meet only a tray that was put back with no catalogued
  card on it.

  What this cannot see: one card left on the tray, or taken from it, without the catalog being told (it is counted into the
  baseline; a card taken is mostly asked about, 3.5), and two cards arriving on a tray that sits one card low (found at the source's next touch, 3.6). From the
  second touch on, a tray is compared touch against touch, to TH-H1.
- **The feed tray: a grip says when it is empty, not its height** (T-0346). It moves at each load like the other two, and
  one card on a tray that sits low reads as its floor. So from **0.65 mm** under the floor kept to 0.65 mm over it (TH-Y3's
  0.5 `[assumed]`, and TH-H1's 0.15 for the touch and the calibrated floor) the service tries to pick. No vacuum on the
  last attempt: intake ends (`input_empty`), and the person is told that a card may still lie there. Vacuum, but no
  printing read: before anything is logged the feed tray is touched again, and if it is as high as before the pick there was
  no card, nothing is written to `move_log` or `card`, and intake ends. Lower than 0.65 mm under: there is no tray.
  A feed tray whose switch reads out is not touched, and its bay ends no intake: the job waits for it (T-0487). Whether there was a card is then
  told by the height of the pocket it was set down in, or, on a tray just put back, not at all: the card is logged and that tray doubted.
- The row is written after every touch; set to the measured value for the destination inside the cycle's transaction
  (3.3); and **deleted** for a tray when it is opened and at every service start (its pile may have changed), when a calibration changes the floor
  of a tray or of an empty pocket (the height was measured from the old one; for a pocket with cards see 3.11), or when a touch reads in the pocket mouth.
- It is working state, not a log: it cannot be rebuilt by replay, and losing it costs only the fallback above.
- A pile on a tray sits 1.8 mm higher than in a storage pocket [assumed: CAD figure, `lanes/cad/findings/T-0065.md`,
  not measured]. That offset is a per-pocket calibration value for ICD-01/ICD-03; this table is already
  relative to each pocket's floor and does not carry it.

### 3.9 The card in flight (`service_inflight`)

Closes what section 3.3 left open in the first draft. `move_log` says nothing between a pick and a place, so
the service keeps one row describing the cycle in progress. It is what recovery reads after a power cut.

| When | Written |
| --- | --- |
| After the touch at the source, **before** the cup grips | Row inserted: `phase = 'picking'`, kind, `src`, `dst` if known, `card_id` if catalogued, `src_h0` = the height just measured |
| Vacuum present after the lift | `phase = 'carrying'` |
| After the photo (intake, re-verify) | `scryfall_id`, `confidence`, `candidates` (for `name_only` only), `read_reason`, `photo` (3.14), and the `dst` the planner chose |
| After the touch at a **tray** with the card on the cup, before the release | `dst_h` = the height just measured (T-0347). Set back to NULL if the card turns out to be still on the cup and travels again |
| A card lodges in a pocket mouth | `phase = 'jammed'`, `at_pocket`; nothing in `move_log` until a person answers |
| The card is lost away from a pocket | `phase = 'loose'`; a catalogued card becomes missing in the same transaction |
| The card is placed | Row deleted, in the same transaction as the `move_log` row |
| A pick is abandoned, recovery finds the card never left, or a person has answered a jam or loose-card prompt | Row deleted |

- At most one row (`one = 1`): the machine carries one card.
- At startup, an empty table means nothing was in the air. A row means recovery runs first (3.6, "After a fault");
  phases `jammed` and `loose` survive a restart and show their prompt again.
- Until the row is deleted the catalog still shows the card in its source pocket. Readers that need the exact
  truth during a job (the planner, the app's status line) read this table as well as `placement`.
- These writes must be on disk before the motion they describe, which is why the database runs with
  `synchronous = FULL`: SQLite's documentation says a transaction committed in WAL mode with `synchronous = NORMAL`
  might roll back after a power loss, and that FULL adds a sync of the WAL after each commit
  [verified: https://www.sqlite.org/pragma.html, 2026-12-04, as summarised by the fetch tool; wording not checked verbatim].
  The cost on the Pi's SD card (a few syncs per card cycle) is not measured [assumed acceptable against a 12 s move].
- `kind` here is the service's cycle kind (`intake`, `transfer`, `reverify`, `resolve`), not `move_log.kind`.
- A database made before a column was added to this table (`candidates`, T-0085) keeps its old table, since the
  service creates it with `CREATE TABLE IF NOT EXISTS`; at start-up the service adds `candidates` if it is missing
  (`ALTER TABLE … ADD COLUMN`, T-0193). A column added here
  later needs its own line in the service's start-up check (`Machine._migrate`) in the same change (T-0241). `read_reason`, here and in
  `service_reverify_read`, and `ident_log.reason` are added the same way (T-0383), and `photo` in the first two (T-0454).

**A re-verify not yet at its floor (`service_reverify`, T-0291).** One row, written in its own transaction when a
re-verify starts (the pocket, the hold, the spare, the job) and deleted in the floor's transaction. A row found when
nothing is in flight and no re-verify runs is a job that stopped: the service marks its hold and spare `suspect`
(`reverify_stopped`, 3.6) where they hold a card, and deletes the row. Checked at start-up, after a person answers a jam,
a loose card or a fault, when the job itself stops, and before the next re-verify starts. A database made before
T-0291 gains the table at start-up (`CREATE TABLE IF NOT EXISTS`).

**Its readings (`service_reverify_start`, `service_reverify_read`, T-0306).** When a re-verify begins, one row says which pocket, hold
and spare, and the pocket's cards at that moment. Each reading is a row written in the transaction of its card's move, also when recovery
or a person's answer finishes the card in flight; one of `none` too, with `scryfall_id` NULL (T-0499). The floor's transaction deletes all of them; so does the next re-verify that begins
afresh. When a stopped re-verify's `service_reverify` row is deleted, `moves_seq` takes the newest `move_log.seq`. It can go on, for the
same pocket on the same hold and spare, while all of this holds (`pickplace.resumable`):

- no `move_log` row after `moves_seq` names one of the three pockets, and none of them is off the wall;
- the hold and the spare are each `ok`, or `suspect` for `reverify_stopped` and nothing else;
- no person has answered `cards_touched` to a cover that came off in it (ICD-04 2b).

Before its first card, one empty-cup touch of the hold and of the spare, where they hold cards, must agree with 3.8: then each is `verified`
(`height_ok`). If one does not, the rows are deleted and both stay `suspect`. A database made before T-0306 gains both tables at start-up,
empty (`CREATE TABLE IF NOT EXISTS`), and a re-verify it had left open cannot go on: no column or `CHECK` of an existing table changed. One made before T-0499 has
`scryfall_id` NOT NULL; at start-up the table is made again with its readings kept (`Machine._migrate`), and a stopped re-verify in it can go on.

### 3.10 The wall's columns (`column_log`, `column_state`; ADR-0027, T-0170)

The wall grows and shrinks one column at a time (ADR-0027). The service counts the columns after every `HOME` that
follows its start or the cover loop closing (`HOME`, then `MEASURE_WALL`, ICD-03), and compares the count with the
catalog (`software/service/wall.py`, `reconcile`). What it learns is appended to `column_log`.

| `column_log.event` | Written when | `column_state.state` | Its pockets (`pocket_state.state`) |
| --- | --- | --- | --- |
| `present` | The first count: every column the `pocket` rows name, calibrated or not (3.11, "Whether there is one"). In a catalog that has never moved a card, also every column counted beyond them, whose twelve rows are inserted: a real machine's new catalog is made before its first count, with the starter's two columns (T-0407) | `ready` | `ok` / `suspect` |
| `added` | The count rose. A new column: its twelve `pocket` rows are inserted (`storage`, capacity 100 `[assumed]`). A column put back: its rows and cards were kept | `uncalibrated` | `uncalibrated` |
| `calibrated` | The service calibrated the column and touched each of its pockets (`Machine.check_columns`) | `ready` | `ok`, or `suspect` (`wall_changed`) where the touch disagreed |
| `absent` | The count fell. The last columns are taken as the ones removed | `absent` | `absent` |
| `gone` | A person confirmed an absent column will not come back; its cards became `missing` (`column_gone`) | `gone` | `absent` |

- **Nothing is dropped when a column goes.** Its cards keep their `placement` rows; they are "in a column that is
  not connected". The planner must not pick from, dig through or file onto an `absent` or `uncalibrated` pocket, and
  no cycle of any kind is exempt (not a re-verify, not a forced move): the service refuses them. Search shows such a
  card as not retrievable, with why (ICD-04).
- **Positions, not bins.** A column has no identity (ADR-0027 section 6). The count falls at the end; when a middle
  column could have been the one taken (four columns down to three), every pocket that may have shifted is `suspect`
  (`wall_changed`) and the app asks which. The answer rewrites the catalog with `column_shift` corrections (3.3) so
  that ids again name positions: the cards of the columns to the right move twelve ids down, and the taken column's
  cards wait at the absent end, which is where a person puts a column back (ADR-0027 section 3).
- **A column that comes back** is `uncalibrated` until it has been calibrated and every pocket touched; a touch that
  disagrees with its cards (count × 0.305 mm, the stored height being forgotten) makes that pocket `suspect`
  (`wall_changed`). **A new column** is touched for a bare floor; a pocket that is not bare is `suspect` the same way.
- **Heights and offsets do not survive a change of column.** The service forgets `service_pocket_height` (3.8) for every
  pocket of a column added, put back or shifted. The firmware keeps its pocket offsets by id across a wall change
  (`SET_POCKET_OFFSET`, finding T-0163), so the calibration of a new column re-measures them, together with the
  third pocket column of the column before it, which is placed from the new base's rack (ADR-0027 Amendment 1).
- **Capacity** (ICD-04 `/status` `wall`) counts storage pockets in `ready` columns: 17, 29 or 41 at two, three or four
  columns `[derived from assumed: ADR-0027 section 7]`, times `pocket.capacity`.
- **Which column was taken** is read from the catalog, not held in memory (T-0226): the app asks while a column is
  `absent`, more columns could have been the one taken than are absent, and a pocket of the present columns that
  could have shifted is still `suspect` (`wall_changed`). The person's answer (`taken`) appends a second `absent` row
  for the absent column, with no travel; a log that ends in one `absent` row is a question still open
  (`wall.ask_which`). "Put it back" writes nothing and leaves it open; "gone" closes it.
- **What is checked again** is read from the catalog each time the check runs (`wall.to_recalibrate`, T-0226): the
  pockets of every `uncalibrated` column, and the third pocket column of the column before each. A check cut short by
  a refusal, a re-home or a restart starts again, whole, at the next count.

### 3.11 The calibration record (`service_pocket_cal`, `service_level_cal`, `service_cup_cal`, `service_track_cal`; T-0226)

What the calibration job (ICD-03 section 6; `software/service/calibration.py`) learnt, kept by the service so that a
partial calibration can build on it and the firmware's values are sent again if its variables file is lost
(ICD-03 section 6 b, "Restore"; `Machine._restore_calibration`, T-0323). Working state like 3.8: rows are updated in place, nothing is replayed.

| Table | Row | Written | Read |
| --- | --- | --- | --- |
| `service_pocket_cal` | One per grid position calibrated: `dx`, `dy` as sent with `SET_POCKET_OFFSET`; `top_z` the land beside it, as last touched; `floor_z` the floor kept (below); `floor_top_z` the land that floor was set against | After every job, for the positions it measured; a column left out keeps its row. `dx`, `dy` alone are also taken from the firmware when this table has none for a position the firmware holds (the catalog was lost, not the firmware's file) | `floor_z` seeds the floor table at start-up in place of the drawing's (ICD-03 section 2); `top_z` and the level rows decide a partial job's level heights; **`dx`, `dy` are compared with the firmware's before every count of the wall, and sent again where it has lost them or holds others** (not for an `absent` column) |
| `service_level_cal` | One per level: `dz` as last sent with `SET_LEVEL_OFFSET` | As soon as the firmware accepts each `SET_LEVEL_OFFSET`, before the job goes on (T-0265): a job that stops or faults after it leaves the row equal to what the firmware holds. A full job sends and writes every level, changed or not (T-0323). Taken from the firmware when this table has no row for a level it holds | A partial job never lowers a level below it; compared and sent again as `dx`, `dy` are |
| `service_cup_cal` | The cup's effective radius `r` at the reference height (T-0210: kept in the record) | By a full job, by the first, and by a partial job whose own pockets' `r` is more than 0.18 mm from it (`calibration.KEEP_R_MM`: the cup was changed); any other partial job leaves the row as it is (T-0323) | Every other partial job places its pockets with it |
| `service_track_cal` | One: the firmware's `track_slips` (ICD-03 section 2) the calibration goes by, and since when and why it counts as lost | See "Whether it still stands" below | After every `HOME` and every travel that changed level (T-0519), and before every card cycle |

- **The floor kept** (`floor_z`, and the floor table from it) for a storage or scratch pocket or a tray the job touched, from
  the land beside it (`top_z`, row c) and one touch at its drawn centre (row e). One rule, `Machine.floor_from`
  (T-0265), held by `test_the_floor_a_calibration_keeps_is_the_rule_icd05_states`:
  1. The pocket is empty in the catalog and the touch lies no more than TH-H1 (0.15 mm `[assumed: lanes/qa/thresholds.md
     TH-H1]`) above the land less the drawn land-to-floor depth (37.8 mm) `[assumed: drawn]`: the touched floor. A
     card left in a new bin reads 0.305 mm high `[verified: https://mtg.wiki/page/Card, 2026-12-01, via
     simulation/twin/params.py]` and is not taken for the floor (T-0226).
  2. Otherwise (the pocket holds cards, so the touch met its stack; a touch past that bound; or Klipper's "No
     trigger" past `CAL_TOUCH`'s bound, T-0216), with an earlier `floor_z` in this table: it **stays as it was**,
     with its `floor_top_z`, while the land lies within TH-H1 of **`floor_top_z`, the land the floor was set
     against** (`top_z` in a row written before T-0268), since that much is a touch's own scatter `[judgment call,
     T-0265]`. Not the latest `top_z`: that is rewritten every job, so a land creeping by less than TH-H1 a job would
     never move the floor (review of #309: +0.1 mm four times left the depth at 38.2 against 37.8; T-0268,
     `test_a_land_that_creeps_less_than_th_h1_a_job_still_moves_the_floor`). A land further off means the bin was
     seated again: the floor moves with it, keeping the depth it was set at (`floor_top_z` less `floor_z`), and
     `floor_top_z` becomes this job's land. So the kept depth never differs from the set depth by more than TH-H1.
  3. Otherwise, with no earlier floor: the land less the drawn 37.8 mm, which carries the bin's own height error
     where the drawing's figure would not `[judgment call, C-1018 as revised by T-0226]`.
  4. No land touched: the row's `floor_z` and `floor_top_z` are left as they are (NULL: the drawing's).

  Rules 1 and 3 set `floor_top_z` to this job's land.

  Once a pocket holds cards its check is touch against touch (3.8) anyway. **Its stored height follows the floor it is
  measured from** (T-0347): where the pocket holds cards and this table had no `floor_z` for it (a first calibration), the
  pile has not moved, only what is known of its floor, so `height_mm` changes by the old floor less the new one. Where rule 2
  moves the floor, the bin was seated again and its pile moved with it: `height_mm` stands. An empty pocket's is deleted.

  **Trays** (T-0339): the same rule, with a drawn depth of 36.0 mm (37.8 less the tray's 1.8 mm rise `[assumed: CAD
  figure, lanes/cad/findings/T-0065.md]`), and in rule 1 a touch more than 0.55 mm below the land less that depth is not
  taken either: it is the bay under a tray left open. The feed pile is not in the catalog, so rule 1 always counts the feed
  tray as empty and its upper bound alone keeps cards on it from being taken for its floor. This floor is what a tray's
  first touch after a seating is compared with (3.8); a seating does not change it.
- **Whether there is one** (T-0426; `wall.never_calibrated`). The wall counts as never calibrated while a pocket of a `ready` column has no `dx` in
  `service_pocket_cal`, and then no job that moves cards starts (ICD-04 `wall_uncalibrated`). A job's rows are written together, after its last
  `SET_POCKET_OFFSET`, so one that stopped leaves none; the offsets it had already sent are taken from the firmware at the next start, and the pockets
  it did not reach still have none. One bin's calibration, or a new column's, does not make up for the others. A lost catalog gets every `dx` back
  from the firmware, and with them the wall counts as calibrated.
- **Whether it still stands** (T-0390; `Machine._read_slips`). A jam that stalls the track motor may turn the cart bridge, up to 0.8 mm at the
  front row `[derived from assumed: finding T-0336]`, and no height shows it (ICD-03 section 4). After every `HOME`, and after every
  travel that changed level (the firmware looks on some of them: T-0494, T-0519), the service compares `track_slips` with `slips`. **Higher**: `lost_at` and `cause` `track_stalled` are written. **Lower, or no number kept yet**: `slips` becomes the new one and
  nothing else follows; a `lost_at` that stands goes on standing. **`null`**: not known, nothing is written. A `HOME` that failed with `No trigger
  on stepper_x`, and a travel whose look at the track failed, write `lost_at` at once (`track_not_found`). With no `dx` in `service_pocket_cal` there is no calibration to lose, and the number is just taken.
  - `lost_at` holds for every pocket. No row of the other tables is removed: the old offsets are still the best known, and a card on the cup is set
    down by them. No card cycle starts while it is set (`software/service/STATE_MACHINE.md` section 15).
  - Only a calibration of the whole wall clears it, and then `slips` is the number read at the `HOME` that calibration began with, so a stall
    during it loses it again: the number is read once more when it ends, and at the next `HOME` (T-0519). One bin, or a new column's check, does not.
- Positions, not bins, as in 3.10: when a middle column is taken and the catalog shifts its cards (`column_shift`),
  these rows do not move; the shifted pockets are touched by `check_columns`, not calibrated again (section 5).

### 3.12 The camera's station calibration (`service_station_cal`; T-0295)

Recognition finds a card at the photo station only through the record of ICD-06 section 1a (`recog.StationCalibration`).
The service takes it (`Machine.calibrate_camera`), stores it and decides whether it may be used
(`software/service/station.py`). Working state like 3.11: one row, replaced whole by the next calibration.

- **The record itself is a file** (`file`, an `.npz` in the service's data folder beside this database), because most of
  it is a picture; the row names it. It is written, synced and renamed before the row is committed, and the file it
  replaces is deleted after, so a power cut leaves the old calibration or the new one, never a row without its file. **A
  copy of the database without the folder has no camera calibration**: it is taken again.
- **It may be used** only while all of these hold, checked before every cycle that passes the camera: the row exists; the
  file is there, matches `sha256` and loads; `stale` is NULL; and each key of `settings` (`px_per_mm`, `exposure_us`,
  `gain`, `lens_position`, `level_offset_mm`, `station_dx_mm`, `station_dy_mm`) equals what the service has now. `level_offset_mm` is `dz` of level 1, the
  station's, in `service_level_cal` (3.11), 0 before any; it counts as equal within 0.15 mm `[assumed: TH-H1, a touch's scatter]`,
  because every calibration of the whole wall measures it afresh (T-0390). `station_dx_mm` and `station_dy_mm` are `dx` and
  `dy` of position 7 in `service_pocket_cal` (3.11), 0 before any; each counts as equal within **1.0 mm** `[assumed:
  lanes/vision/OFFSET-SWEEP.md]`: more than a second calibration of the same wall scatters, less than what loses cards when
  the station's bin has moved (ICD-06 section 1a, T-0325). Only a calibration of the whole wall writes them; one of that bin
  alone does not, so a bin seated again needs the whole wall's. A setting put back makes the calibration usable again.
- **The camera's scale and focus come back from it.** The calibration finds `px_per_mm` and `lens_position` (ICD-06 section 1), and the
  service sets the camera to this row's two when it starts (`Station.attach`, T-0547), whether or not the calibration may be used. Without a row the
  camera's defaults stand. Exposure and gain are the program's own and are not taken from here.
- `stale` is set when a picture did not fit the calibration's `frame` (`recog.CaptureError`, "retake the calibration").
  Only a new calibration clears it.
- **Without a usable one nothing is filed at the station**: intake, re-verify and resolve cycles are refused before
  anything moves (`STATE_MACHINE.md` section 4, `refused_camera`).
- **The cards it is taken with are not catalogued.** `service_inflight` holds each while it is carried, as `kind`
  `transfer` with `card_id` NULL and `reason` `calibrate_camera`; placing it writes no `move_log`, `ident_log` or `card`
  row, only the tray's height (3.8).

### 3.13 Jobs (`service_job`; T-0352)

One row per job started with `POST /jobs`, by the service itself (`check_columns` after a count, T-0359; `calibrate` with `what` `full` after a stalled track motor, T-0390; `tidy`, whose `request` is `{kind}`, T-0384; ICD-04 2d), or by the answer to a doubted pocket (`reverify`, whose `request` is `{kind, pocket}`; T-0366), written when it starts, kept when it ends and never deleted.

- **`job_id`** is what `move_log`, `column_log`, `pocket_check_log` and the working tables hold for everything done in that job.
- **What a job did is not stored here but read from those logs**, so a card that recovery finished after a power cut is in its
  job's results, and nothing can disagree. `done` and `total` hold only what no log has: pockets measured, pictures taken, and the moves a re-verify still expects to make (`total`).
- **`request` of a `retrieve`** is the list as it was read, not the pasted text: `{kind, wanted: [{scryfall_id?, name, count}], deck_name?}`, each
  card once, each name as the card data has it (T-0360). `deck_name` makes a `deck` row when the job starts, unless one has that name, capitals aside.
- **`request` of a `calibrate` or an `empty_column`** holds `what`, `column` and `level` as asked; `Job` (ICD-04 2d) reads them from there (T-0491).
- **`detail`** is NULL but for a `retrieve` (T-0360): `since`, the last `move_log` row before it; `before`, the cards then on the retrieved tray
  that stay there; `extra`, those that go back to storage, because no list wanted them (T-0402); `already`, those of `before` the list wanted; `chosen`, every
  card the job went for or counted, written before each move, by which a later job tells an extra card from a wanted one (T-0402); `deck_id`; `seconds_left`; and, once it has ended by itself, `unavailable`, the cards that exist and did not come. A
  catalog made before T-0360 gets the column at the next start.
- **At most one row is open** (`ended_at` NULL), held by a unique index. A row found open when the service starts is closed
  before anything moves: `fault` if the job was waiting in a fault (`fault_cause`), else `restarted`.
- A double pick is sorted out inside the job it happens in, as cycles of kind `resolve` (3.9): there is no job of that kind (T-0491).
- A catalog made before T-0352 gets the table and both indexes at the next start. Its older moves belong to no job. One made before T-0384 has its table made
  again at the next start, every row kept, because its `CHECK` refuses `tidy`.

### 3.14 Photos (`service_photo`; T-0454)

ICD-04 section 2f says what is kept and for how long; this says how it is written down (`software/service/photos.py`).

- **One row per card that has a photo**: the name of its file in `photos/` of the service's data folder. A name is random and never used again,
  so an address with the name in it always means the same picture. `ident_log` does not name it: that log is never changed, a check that reads a
  sure card again adds no row to it, and a check's floor may give a reading to another card. (Its column `image_ref`, never written, was taken out by
  T-0491; a catalog made before keeps the empty column, and nothing minds it.)
- **Order of writing**: the file, synced; its name in `service_inflight.photo` with the reading; `service_photo` in the transaction that places the
  card; then the file it replaced is deleted. A power cut leaves at most a file that no row names. At each start, and after each photographed card,
  every file goes that is in none of `service_photo`, `service_inflight` and `service_reverify_read`.
- **During a re-verify** the photo of a card the catalog had stays with its reading (`service_reverify_read.photo`) until the floor's match says which
  card that was (3.4). A new card gets its photo at once. A re-verify that stops and is never gone on with changes no such card's photo.
- A `remove` row ends the photo: the write-off deletes both itself; the service does so after emptying the reject tray and at a floor.
- **A copy of the database without the folder has no photos**: at the next start the rows go, and nothing else is lost.
- A catalog made before T-0454 gets both tables and both columns at the next start; its cards have no photo until they pass the camera again.

### 3.15 The machine screen's setting (`service_settings`; T-0454)

At most one row: `screen_dim_after_s` as `PUT /settings` last set it (ICD-04), written by the request. No row is the default, 300 s
`[assumed, ADR-0025]`. The machine never reads it.

## 4. Example queries

All of these were executed against the DDL above with test data (findings T-0018 and T-0075).

**Search by name** — what the search screen needs: each printing owned, how many are in the machine, how many are out, how many are missing (3.7).

```sql
SELECT pr.name, pr.set_code, pr.collector_number, pr.scryfall_id,
       COUNT(pl.card_id)  AS in_machine,
       COUNT(co.card_id)  AS checked_out,
       COUNT(ms.card_id)  AS missing
FROM card_identity ci
JOIN printing pr       ON pr.scryfall_id = ci.scryfall_id
LEFT JOIN placement pl ON pl.card_id = ci.card_id
LEFT JOIN checkout co  ON co.card_id = ci.card_id
LEFT JOIN missing ms   ON ms.card_id = ci.card_id
WHERE pr.name LIKE '%' || :q || '%'
  AND (pl.card_id IS NOT NULL OR co.card_id IS NOT NULL OR ms.card_id IS NOT NULL)
GROUP BY pr.scryfall_id
ORDER BY pr.name, pr.released_at;
```

**Find copies to retrieve** — what the planner needs: every copy of a card (any printing), cheapest first.
`cards_above` is the number of cards that must be dug out first.

```sql
SELECT pl.card_id, pl.pocket_id, pr.set_code, pr.collector_number,
       (SELECT COUNT(*) FROM placement x
         WHERE x.pocket_id = pl.pocket_id AND x.position > pl.position) AS cards_above
FROM placement pl
JOIN pocket k          ON k.pocket_id = pl.pocket_id AND k.role = 'storage'
JOIN card_identity ci  ON ci.card_id = pl.card_id
JOIN printing pr       ON pr.scryfall_id = ci.scryfall_id
WHERE pr.oracle_id = :oracle_id
ORDER BY cards_above;
```

**One pocket, top first** — for the calibration and review screens.

```sql
SELECT pl.position, pl.card_id, pr.name, pr.set_code, pr.collector_number
FROM placement pl
LEFT JOIN card_identity ci ON ci.card_id = pl.card_id
LEFT JOIN printing pr      ON pr.scryfall_id = ci.scryfall_id
WHERE pl.pocket_id = :pocket_id
ORDER BY pl.position DESC;
```

**Moxfield export** — one row per printing with its count. `:include_checked_out` = 1 exports the whole
collection (the normal case: a card in a deck is still owned); 0 exports only what is in the machine.

```sql
SELECT COUNT(*)            AS "Count",
       pr.name             AS "Name",
       pr.set_code         AS "Edition",
       pr.collector_number AS "Collector Number",
       pr.scryfall_id      AS scryfall_id
FROM card_identity ci
JOIN printing pr       ON pr.scryfall_id = ci.scryfall_id
LEFT JOIN placement pl ON pl.card_id = ci.card_id
LEFT JOIN checkout co  ON co.card_id = ci.card_id
WHERE pl.card_id IS NOT NULL
   OR (:include_checked_out = 1 AND co.card_id IS NOT NULL)
GROUP BY pr.scryfall_id
ORDER BY pr.name, pr.set_code, pr.collector_number;
```

The query returns everything Moxfield needs to pin a printing (count, name, set code, collector number).
**The exact CSV header Moxfield's collection import expects is not verified.** No official specification
was found; the column names above are [assumed]. Third-party descriptions disagree with each other
(one lists "Count, Name, Set Code, Collector Number, Condition, Language, Foil, Tags, Last Modified"
[verified: https://scrytics.com/blog/mtg-collection-import-export, 2026-12-01]; a converter script
targets a different header through Moxfield's deckstats import option
[verified: https://gist.github.com/Mikulas/e25265acd261662e7e0ec1b308e8c85f, 2026-12-01]). The exporter
(`software/service/export.py`, T-0441) writes the columns ICD-04 2.1 lists, groups `name_only` cards by name alone, and is to be
held to a real Moxfield export file once there is one. That is a formatting step on top of this
query and does not change the schema. Cards with no identity are left out of the export and stay in the review queue.
Missing cards (3.7) are left out too, until they are found.

## 5. What other lanes can rely on, and what may still change

Rules another lane may build on:

- Log-is-truth: `move_log` and `ident_log` are append-only; `placement` is their replay.
- `pocket_id` and `card_id` are integers and never reused; `scryfall_id` is the printing key.
- Position 0 is the bottom of a pocket; the top card is the highest position.
- Pocket ids are numbered by column and never change when a column is added (3.2, 3.10).
- A pocket is `ok` or `suspect` (`pocket_state`), or `uncalibrated` or `absent` with its column (3.10); a suspect pocket is not picked from or filed onto, except by a
  re-verify, the sorting-out of a double pick, or a move a person forces (3.6).
- Exactly one catalog transaction per card cycle, after the place; nothing in `move_log` at the pick (3.3, 3.9).
- A card is in a pocket (`placement`), checked out (`checkout`), missing (`missing`), or gone (`remove`).
- A card's identity is `exact`, `name_only` (best guess plus `ident_candidate`) or `none` (`card_identity.outcome`,
  3.4); `name_only` cards are in storage and in `review_queue` (T-0085).

**What the freeze covers** (T-0491):

- **Frozen**: the names, types and `CHECK` vocabularies of every table and view of section 2 whose name does not begin with `service_`. A new `cause`
  (3.6), column event (3.10) or column is then a change by ADR, like any other name (`docs/interfaces/README.md`).
- **Not frozen: the `service_…` tables.** They are the service's own memory between two starts; no other lane's part of the machine reads them (the end-to-end
  suite looks at `service_inflight` to see which phases it reached). The service may add or change a column with a line in this document's
  Status paragraph and a step in `Machine._migrate`, without an ADR. What they hold reaches the app only through ICD-04, which is frozen.
- **Tuning values** (0.15, 0.55 and 0.65 mm, the count of tries) stay outside, as in every ICD (ADR-0021 decision 5).

**Nothing is open.** What this list held before, and how it was closed:

- Pocket address columns: none. `column_no` and the formula of 3.2 give the ICD-01 address of every id.
- `column_log` events and `column_state` names: as they stand. The app shows them since T-0479 (More, Columns).
- Full-text search in place of `LIKE`: not needed for the freeze. An index beside these tables changes no name of theirs.
- The columns to the right of a middle column taken off are touched, not calibrated again (3.10, 3.11). Whether they should be is a question of what the
  service does, not of a name here.
- Photos: `service_photo` (3.14); how long they are kept is ICD-04 section 2f.

**Kept though nothing reads them today**, each for a reason:

| Name | Why it stays |
| --- | --- |
| `printing.set_name`, `lang`, `layout`, `released_at` | Fields of Scryfall's card object, empty while the rows come from the recognition index (3.1). They cost nothing, and a load of the bulk file needs them |
| `column_log.travel_mm`, `ident_log.ts`, `card.created_at`, `missing.reason`, `column_state.since`, `pocket_state.since` | The record of when and on what evidence. A log is there to be read by a person when something is wrong |
| `ident_log.confidence`, `review_queue.confidence`, `review_queue.pocket_id` | The first measures recognition (3.4). The view carries it and the card's pocket; the app shows neither |
| `pocket_check_log.cause` `spread` | The service's model can force a move out of a doubted pocket (3.6), and a test does. No request of ICD-04 asks for it |
