"""The wall's columns, as the service keeps them in the catalog (ADR-0027 sections 6 and 7, T-0170).

The wall grows one column at a time (O-5). At start-up and whenever the cover loop closes, the service sends `HOME`
then `MEASURE_WALL` and turns the travel into a column count (`columns_from_travel`). This module compares that count
with what the catalog knows (ICD-05 `column_log`, `column_state`) and writes what changed: nothing here moves the
machine. The state machine (`pickplace.Machine`) does the moving: the count, the calibration of new columns and the
touches that check them (`STATE_MACHINE.md` section 11).

Pocket ids are by column (ICD-01 section 2, ADR-0027 section 6): `12 x column + 6 x level + 3 x row + k + 1`, column 0
at the tower. So a column added at the right takes the next twelve ids and no filed card is renumbered. A catalog
whose ids are still by row (the twin's default until T-0177) can carry on at the width it was set up at, but any change
of width is a fault: the new ids would collide with the old.

Column states (`column_state.state`): `ready` (counted and calibrated), `uncalibrated` (counted, not yet calibrated
and touched: nothing is picked from or filed onto it), `absent` (in the catalog, not on the wall: its cards stay in
the catalog as "in a column that is not connected" and cannot be requested), `gone` (a person confirmed an absent
column will not come back; its cards were written to `missing`, and the position may be filled by a new column).
"""
from __future__ import annotations

from datetime import datetime, timezone

CARD_MM = 0.305                 # [verified: https://mtg.wiki/page/Card, 2026-12-01, via simulation/twin/params.py]
POSITIONS_PER_COLUMN = 12       # [derived] ADR-0027 section 6: 3 pocket columns x 2 rows x 2 levels
POCKET_COLS = 3                 # [derived] ADR-0027: one bin is three pockets wide
ROWS, LEVELS = 2, 2             # [derived] ICD-01 section 2
COLUMN_MM = 216.0               # [derived] ADR-0027 section 7: each column adds 216 mm of travel (3 x 72 mm pitch)
STARTER_STRIKER_MM = 438.0      # [derived from assumed] ADR-0027 section 6: the starter's travel 433 mm plus the 5 mm striker gap
REMAINDER_MM = 10.0             # [assumed] ADR-0027 section 6, B-006 (joints not measured): further than this from a whole number of columns is a fault
COLUMNS_MIN, COLUMNS_MAX = 2, 4 # [assumed] the 2 x 2 starter; [derived from assumed] one starter's cable loop serves four (ADR-0027 s4)
REMOVABLE_FROM = 2              # columns 0 and 1 are the starter (tower, input/output bin) and never come off
POCKET_CAPACITY = 100           # [assumed] ICD-05 3.2: the planning value for a new pocket row
PLANNED_FILL = 0.85             # [assumed] ARCHITECTURE: capacity is planned at 85 % fill (ADR-0027 section 7)


class WallError(Exception):
    """The count cannot be used: a `FAULT` (`wall_count`) with a plain message for the app (ADR-0027 section 6)."""


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def columns_from_travel(travel_mm: float | None) -> int:
    """ADR-0027 section 6: `N = round((T - 438) / 216) + 2`. No trip, a remainder beyond 10 mm, or a count outside 2
    to 4 raises `WallError`. The same formula as `simulation/twin/params.columns_from_travel` and the firmware's
    `_CC.wall_columns` (ICD-03, T-0169); `test_pickplace.py` holds the three to each other."""
    if travel_mm is None:
        raise WallError("The end cap's switch was not found: the cap is missing or the wall-end switch failed")
    n = round((travel_mm - STARTER_STRIKER_MM) / COLUMN_MM) + COLUMNS_MIN
    remainder = travel_mm - STARTER_STRIKER_MM - (n - COLUMNS_MIN) * COLUMN_MM
    if abs(remainder) > REMAINDER_MM:
        raise WallError(f"The wall measured {travel_mm:.1f} mm, {remainder:+.1f} mm from a whole number of columns: "
                        "check that every column is pushed up against the one before and the cap is on")
    if not COLUMNS_MIN <= n <= COLUMNS_MAX:
        raise WallError(f"The wall measured {travel_mm:.1f} mm, which is {n} columns: the machine takes {COLUMNS_MIN} to {COLUMNS_MAX}")
    return n


def pocket_id(column: int, k: int, row: int, level: int) -> int:
    """ICD-01 section 2 by column (ADR-0027 section 6): column 0 at the tower, `k` 0 to 2 from the left, row 0 rear,
    level 0 bottom."""
    return POSITIONS_PER_COLUMN * column + POCKET_COLS * ROWS * level + POCKET_COLS * row + k + 1


def level_of(pocket: int) -> int:
    """The level (0 bottom) of a pocket numbered by column."""
    return (pocket - 1) % POSITIONS_PER_COLUMN // (POCKET_COLS * ROWS)


def beyond_starter(pocket: int) -> bool:
    """A pocket beyond the two-column starter (columns 0 and 1): the firmware refuses it until `MEASURE_WALL` has
    counted the wall since it started (ICD-03 section 1, T-0223), so the service reads the count first (T-0242)."""
    return pocket > POSITIONS_PER_COLUMN * REMOVABLE_FROM


def column_pockets(column: int) -> list[int]:
    return [pocket_id(column, k, row, level) for level in range(LEVELS) for row in range(ROWS) for k in range(POCKET_COLS)]


def third_pockets(column: int) -> list[int]:
    """The four pockets of `column`'s third pocket column (k = 2). They are placed from the next base's rack, or the
    cap's stub for the last column (ADR-0027 Amendment 1), so they are recalibrated when a column is added after them."""
    return [pocket_id(column, 2, row, level) for level in range(LEVELS) for row in range(ROWS)]


def to_recalibrate(db) -> list[int]:
    """The pockets of other columns that a check of the `uncalibrated` columns must calibrate again, read from the
    catalog each time (T-0226), so a refusal, a re-home or a restart part way through cannot lose them: for each
    uncalibrated column, the third pocket column of the column before it, if that one is not itself uncalibrated (it
    is placed from the new base's rack, ADR-0027 Amendment 1)."""
    st = states(db)
    out = []
    for c, s in sorted(st.items()):
        if s == "uncalibrated" and c >= 1 and st.get(c - 1) != "uncalibrated":
            out += third_pockets(c - 1)
    return sorted(out)


# ---- what the catalog knows ------------------------------------------------------------------------------------------

def never_calibrated(db) -> bool:
    """Whether a pocket of a `ready` column has no offset on record (ICD-05 3.11; T-0426). A new machine's columns are `ready` at the
    first count (`reconcile`) with none, and only a calibration that finished gives them one: `Machine._keep` writes a job's pockets
    together, after the last was sent. A column added later has its own before it is `ready`. A record the catalog lost is taken back
    from the firmware's saved file before the count (`Machine._restore_calibration`)."""
    return db.execute("SELECT 1 FROM pocket k JOIN column_state s ON s.column_no = k.column_no AND s.state = 'ready' "
                      "LEFT JOIN service_pocket_cal c ON c.pocket_id = k.pocket_id WHERE c.dx IS NULL LIMIT 1").fetchone() is not None


def fill_columns(db, pockets) -> None:
    """Write `pocket.column_no` for rows set up before T-0170 (NULL), from ICD-01's address of each pocket
    (`pockets`: the configured positions, each with `pocket_id` and `column`). ICD-05 makes the column `NOT NULL`
    since T-0268, so this finds nothing in a catalog made since; it stays for one made earlier (none outside tests)."""
    with db:
        db.executemany("UPDATE pocket SET column_no = ? WHERE pocket_id = ? AND column_no IS NULL",
                       [(p.column, p.pocket_id) for p in pockets])


def states(db) -> dict[int, str]:
    """`column_state` as {column: state}; a column with pocket rows and no `column_log` row yet is not listed."""
    return dict(db.execute("SELECT column_no, state FROM column_state ORDER BY column_no"))


def numbered_by_column(db) -> bool:
    rows = db.execute("SELECT pocket_id, column_no FROM pocket").fetchall()
    return all(c is not None and (pid - 1) // POSITIONS_PER_COLUMN == c for pid, c in rows)


def _add_rows(db, column: int) -> None:
    """The `pocket` rows of a column that has none: twelve storage pockets (the reserved ones are all in column 0)."""
    db.executemany("INSERT OR IGNORE INTO pocket (pocket_id, label, role, capacity, column_no) VALUES (?, ?, 'storage', ?, ?)",
                   [(pocket_id(column, k, r, lv), f"L{lv}-R{r}-C{column * POCKET_COLS + k}", POCKET_CAPACITY, column)
                    for lv in range(LEVELS) for r in range(ROWS) for k in range(POCKET_COLS)])


def _log(db, column: int, event: str, travel=None, job_id=None) -> None:
    db.execute("INSERT INTO column_log (ts, column_no, event, travel_mm, job_id) VALUES (?, ?, ?, ?, ?)",
               (now(), column, event, travel, job_id))


def _cards(db, pockets) -> list[tuple[int, int, int]]:
    """(card_id, pocket_id, position) of every card in `pockets`, bottom of each pocket first."""
    marks = ",".join("?" * len(pockets))
    return db.execute(f"SELECT card_id, pocket_id, position FROM placement WHERE pocket_id IN ({marks}) "
                      "ORDER BY pocket_id, position", list(pockets)).fetchall()


def _suspect(db, pockets, cause: str, job_id=None) -> None:
    doubted = {r[0] for r in db.execute("SELECT pocket_id FROM pocket_state WHERE state = 'suspect'")}
    db.executemany("INSERT INTO pocket_check_log (ts, pocket_id, event, cause, job_id) VALUES (?, ?, 'suspect', ?, ?)",
                   [(now(), p, cause, job_id) for p in pockets if p not in doubted])


def _forget_heights(db, pockets) -> None:
    """The service's last touch heights (ICD-05 3.8) belong to the bins that were there: a column that comes back,
    or a pocket a new column now fills, is touched afresh."""
    db.executemany("DELETE FROM service_pocket_height WHERE pocket_id = ?", [(p,) for p in pockets])


def reconcile(db, measured: int, travel: float | None = None, job_id=None) -> dict:
    """Compare a measured count with the catalog and write what changed (ADR-0027 section 6's events table). Returns
    the notice for the app (ICD-04 `wall`): `{"event": "same" | "more" | "fewer" | "first", "columns": measured,
    "added": [...], "returned": [...], "absent": [...], "ask_which": [...], "recalibrate": [pocket ids]}`.

    - **first** start: every column the catalog's pocket rows name is logged `present` (`ready`, calibrated or not: `never_calibrated`), then
      the count is compared as below. A catalog that has never moved a card is a new machine's: it was made before anything
      was counted, with the starter's rows (`moonraker.py`, T-0407), so it gets the rows of the columns counted beyond
      them, `present` like the others. None of them was added to a machine that ran without it.
    - **same**: carries on.
    - **more**: each position beyond the present ones is either an `absent` column put back (`returned`: its cards
      are expected) or a new one (`added`: pocket rows written, bare floors expected). Both are `uncalibrated`
      until `Machine.check_columns` has calibrated and touched them. The third pocket column of the column before the
      first added one is recalibrated with them (ADR-0027 Amendment 1).
    - **fewer**: the last columns become `absent`; nothing is dropped. A column has no identity, so when a middle
      column could have been the one taken (four columns down to three), the app asks which (`ask_which`) and every
      pocket that might have shifted is `suspect` (`wall_changed`) until `column_taken` or a touch settles it.

    Raises `WallError` for a change of width on a catalog numbered by row, or a count above the pocket positions."""
    with db:
        first = not db.execute("SELECT 1 FROM column_log").fetchone()
        if first:
            for (c,) in db.execute("SELECT DISTINCT column_no FROM pocket ORDER BY column_no").fetchall():
                _log(db, c, "present", travel, job_id)
            if numbered_by_column(db) and not db.execute("SELECT 1 FROM move_log").fetchone():
                rows = db.execute("SELECT MAX(column_no) FROM pocket").fetchone()[0]
                for c in range(rows + 1, measured):
                    _add_rows(db, c)
                    _log(db, c, "present", travel, job_id)
        st = states(db)
        present = [c for c, s in st.items() if s in ("ready", "uncalibrated")]
        have = len(present)
        notice = {"event": "first" if first else "same", "columns": measured, "added": [], "returned": [],
                  "absent": [], "ask_which": [], "recalibrate": []}
        if measured == have:
            return notice
        if not numbered_by_column(db):
            raise WallError(f"The wall now has {measured} columns and the catalog {have}, but its pockets are numbered "
                            "by row: a new width would renumber them (T-0177 moves the numbering)")
        if present != list(range(have)):
            raise WallError(f"The catalog's present columns are {present}, not 0 to {have - 1}")
        if measured > have:
            notice["event"] = "more"
            for c in range(have, measured):
                if st.get(c) == "absent":
                    notice["returned"].append(c)
                else:                                      # never seen, or gone for good: a new, empty column
                    _add_rows(db, c)
                    notice["added"].append(c)
                _log(db, c, "added", travel, job_id)
                _forget_heights(db, column_pockets(c))
            notice["recalibrate"] = third_pockets(have - 1)
            return notice
        notice["event"] = "fewer"
        for c in range(measured, have):
            _log(db, c, "absent", travel, job_id)
            notice["absent"].append(c)
        candidates = [c for c in range(REMOVABLE_FROM, have)]
        if len(candidates) > have - measured:              # more columns could have been taken than were
            notice["ask_which"] = candidates
            shifted = [p for c in range(REMOVABLE_FROM, measured) for p in column_pockets(c)]
            _suspect(db, shifted, "wall_changed", job_id)
            _forget_heights(db, shifted)
        return notice


def ask_which(db) -> list[int]:
    """The columns the app offers when it asks "which column did you take?" (ICD-04 `wall.ask_which`), read from the
    catalog alone, so the question survives a restart (T-0226). Asked while all of these hold:

    - a column is `absent`, and more columns could have been the one taken than are absent (four down to three);
    - a pocket of the present columns that could have shifted is still `suspect` (`wall_changed`), as `reconcile` left
      it: a touch that agreed with every one of them settles it as well;
    - nobody has answered: `column_taken` appends a second `absent` row to the absent column's log, so the log ending
      in one `absent` row (the count's) means the question is open. "Put it back" leaves it open; "gone" closes it."""
    st = states(db)
    absent = sorted(c for c, s in st.items() if s == "absent")
    if not absent:
        return []
    end = max(absent)
    candidates = list(range(REMOVABLE_FROM, end + 1))
    if len(candidates) <= len(absent):
        return []
    tail = [e for (e,) in db.execute("SELECT event FROM column_log WHERE column_no = ? ORDER BY seq DESC LIMIT 2", (end,))]
    if tail == ["absent", "absent"]:
        return []
    doubted = {r[0] for r in db.execute("SELECT pocket_id FROM pocket_state WHERE state = 'suspect' AND cause = 'wall_changed'")}
    if not any(p in doubted for c in range(REMOVABLE_FROM, min(absent)) for p in column_pockets(c)):
        return []
    return candidates


def column_taken(db, taken: int, job_id=None) -> list[int]:
    """A person answers "which column did you take?" after one column fewer (ADR-0027 section 6). The catalog filed
    the absent column at the end of the wall; if the one taken was a middle one, the columns to its right were pushed
    one place left, so their cards are now at ids one column lower. Writes `correction` rows (`column_shift`) that
    move every card accordingly, keeping each stack's order, and moves the taken column's cards to the absent
    position, where they wait to be put back at the right-hand end (ADR-0027 section 3: a column is added from the
    right). Columns left of the taken one did not move and are trusted again (`user`). Returns the pockets whose cards
    moved, which stay `suspect` (`wall_changed`) until a touch agrees (`Machine.check_columns`)."""
    st = states(db)
    absent = [c for c, s in st.items() if s == "absent"]
    present = [c for c, s in st.items() if s in ("ready", "uncalibrated")]
    if len(absent) != 1 or not REMOVABLE_FROM <= taken <= absent[0]:
        raise ValueError(f"column {taken} cannot be the one taken: absent {absent}, present {present}")
    end = absent[0]
    ts = now()
    with db:
        settled = [p for c in range(REMOVABLE_FROM, taken) for p in column_pockets(c)]
        doubted = {r[0] for r in db.execute("SELECT pocket_id FROM pocket_state WHERE state = 'suspect' AND cause = 'wall_changed'")}
        db.executemany("INSERT INTO pocket_check_log (ts, pocket_id, event, cause, job_id) VALUES (?, ?, 'verified', 'user', ?)",
                       [(ts, p, job_id) for p in settled if p in doubted])
        _log(db, end, "absent", None, job_id)              # the answer: the question is closed (`ask_which`)
        if taken == end:                                   # the last column was the one taken: nothing shifted
            return []
        stash = _cards(db, column_pockets(taken))
        move = "INSERT INTO move_log (ts, card_id, kind, from_pocket, to_pocket, reason, job_id) VALUES (?, ?, 'correction', ?, ?, 'column_shift', ?)"
        db.executemany(move, [(ts, card, pocket, None, job_id) for card, pocket, _ in stash])
        _replay(db)
        for c in range(taken + 1, end + 1):
            for card, pocket, _ in _cards(db, column_pockets(c)):
                db.execute(move, (ts, card, pocket, pocket - POSITIONS_PER_COLUMN, job_id))
            _replay(db)
        shift = (end - taken) * POSITIONS_PER_COLUMN
        db.executemany(move, [(ts, card, None, pocket + shift, job_id) for card, pocket, _ in stash])
        _replay(db)
        moved = [p for c in range(taken, end) for p in column_pockets(c)]
        _forget_heights(db, moved + column_pockets(end))
        return moved


def column_gone(db, job_id=None) -> list[int]:
    """A person confirms the absent columns will not come back (ADR-0027 section 6). Their cards leave the machine as
    `correction` rows to outside (`column_gone`), so they are `missing` (ICD-05 3.7): still in the catalog, written
    off only by a person. The positions become `gone` and a new column may take them. Returns the cards."""
    st = states(db)
    cols = [c for c, s in st.items() if s == "absent"]
    pockets = [p for c in cols for p in column_pockets(c)]
    cards = [card for card, _, _ in sorted(_cards(db, pockets), key=lambda r: (r[1], -r[2]))]
    ts = now()
    with db:
        db.executemany("INSERT INTO move_log (ts, card_id, kind, from_pocket, to_pocket, reason, job_id) "
                       "SELECT ?, ?, 'correction', pocket_id, NULL, 'column_gone', ? FROM placement WHERE card_id = ?",
                       [(ts, card, job_id, card) for card in cards])
        for c in cols:
            _log(db, c, "gone", None, job_id)
        _replay(db)
    return cards


def _replay(db) -> None:
    import catalog                                         # ICD-05's own replay, as pickplace uses it
    catalog.rebuild_placement(db)


# ---- what the app shows (ICD-04 section 2a, `wall`) -----------------------------------------------------------------

def capacity(db, measured_travel: float | None = None, counted: bool = True) -> dict:
    """ICD-04 `/status` `wall`: the column count, each column's state, and the storage capacity the planner may use.

    Capacity counts storage pockets in `ready` columns only: an `uncalibrated` column is not usable until checked, an
    `absent` one not at all (ADR-0027 section 6). `filed` counts the cards in those pockets; `not_connected` the
    cards in absent columns. A suspect pocket stays in the capacity: doubt is temporary (ICD-05 3.6)."""
    st = states(db)
    cols = []
    for c, s in st.items():
        if s == "gone":
            continue
        row = db.execute(
            "SELECT COUNT(*), COALESCE(SUM(k.capacity), 0), "
            "(SELECT COUNT(*) FROM placement pl JOIN pocket q ON q.pocket_id = pl.pocket_id "
            "  WHERE q.column_no = ? AND q.role = 'storage') "
            "FROM pocket k WHERE k.column_no = ? AND k.role = 'storage'", (c, c)).fetchone()
        cols.append({"column": c, "state": s, "storage_pockets": row[0], "capacity": row[1], "cards": row[2]})
    ready = [c for c in cols if c["state"] == "ready"]
    cards = sum(c["capacity"] for c in ready)
    filed = sum(c["cards"] for c in ready)
    return {
        "columns": sum(1 for c in cols if c["state"] != "absent"),
        "counted": counted,
        "travel_mm": measured_travel,
        "column_states": cols,
        "capacity": {"storage_pockets": sum(c["storage_pockets"] for c in ready), "cards": cards,
                     "planned": int(cards * PLANNED_FILL), "filed": filed, "free": cards - filed},
        "not_connected": sum(c["cards"] for c in cols if c["state"] == "absent"),
    }
