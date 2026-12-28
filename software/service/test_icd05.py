"""ICD-05 as amended by T-0075, checked against the state-machine model.

The model keeps its own copy of the two service tables (`SERVICE_DDL`) and writes `cause` and `reason` strings.
These tests fail if that copy, or any string the model writes, drifts from `docs/interfaces/ICD-05-catalog-schema.md`,
and they execute what the ICD newly defines: a missing card, a write-off, and the section 4 queries.
"""
import re
import sqlite3
from pathlib import Path

import pytest

import catalog
import pickplace
from twin import Twin

ICD_TEXT = catalog.ICD.read_text()
MODEL_SRC = Path(pickplace.__file__).read_text()
WALL_SRC = Path(pickplace.__file__).with_name("wall.py").read_text()


def icd_db() -> sqlite3.Connection:
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(catalog._block("sql"))
    db.executemany("INSERT INTO pocket (pocket_id, label, role, capacity, column_no) VALUES (?, ?, ?, 100, 0)",
                   [(1, "in", "input"), (2, "out", "output"), (10, "A", "storage"), (11, "B", "storage")])
    db.execute("INSERT INTO printing VALUES ('p1', 'o1', 'Bolt', 'tst', 'Test', '1', 'en', 'normal', '2026-01-01')")
    return db


def add_card(db, printing="p1") -> int:
    card = db.execute("INSERT INTO card (created_at) VALUES ('t')").lastrowid
    db.execute("INSERT INTO ident_log (ts, card_id, scryfall_id, source) VALUES ('t', ?, ?, 'vision')", (card, printing))
    return card


def move(db, card, kind, src, dst, reason=None, pos=None):
    db.execute("INSERT INTO move_log (ts, card_id, kind, from_pocket, to_pocket, to_position, reason) VALUES ('t', ?, ?, ?, ?, ?, ?)",
               (card, kind, src, dst, pos, reason))


def columns(db, table):
    return [(r[1], r[2], r[3], r[5]) for r in db.execute(f"PRAGMA table_info({table})")]


def test_the_models_service_tables_are_the_icds():
    icd = icd_db()
    own = sqlite3.connect(":memory:")
    own.execute("CREATE TABLE pocket (pocket_id INTEGER PRIMARY KEY)")
    own.execute("CREATE TABLE move_log (job_id TEXT)")             # `service_job`'s results read it by an index of this DDL
    own.executescript(pickplace.SERVICE_DDL)
    for table in ("service_pocket_height", "service_inflight", "service_reverify", "service_reverify_start", "service_reverify_read", "service_pocket_cal", "service_level_cal", "service_cup_cal", "service_track_cal", "service_station_cal", "service_photo", "service_settings", "service_job"):
        assert columns(icd, table) == columns(own, table), table
    checks = lambda text: sorted(re.findall(r"(\w+)\s+TEXT NOT NULL CHECK \(\w+ IN \(([^)]*)\)\)", text))
    block = catalog._block("sql")
    assert checks(block[block.index("CREATE TABLE service_inflight"):]) == checks(pickplace.SERVICE_DDL)


def test_every_name_of_the_frozen_tables_is_used_by_the_service():
    """No column is frozen that no code writes or reads (T-0491: `image_ref` and `enabled` were such)."""
    code = "\n".join(p.read_text() for p in sorted(Path(pickplace.__file__).parent.glob("*.py")) if not p.name.startswith("test_"))
    code = re.sub(r"CREATE TABLE.*?\n\);", "", code, flags=re.S)
    db = icd_db()
    tables = [n for n, in db.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT GLOB 'service_*' AND name NOT GLOB 'sqlite_*'")]
    names = {(t, c[0]) for t in tables for c in columns(db, t)}
    assert ("ident_log", "reason") in names and len(tables) == 10
    assert {(t, c) for t, c in names if not re.search(rf"\b{c}\b", code)} == set()


def test_every_cause_the_model_writes_is_in_the_icd_and_the_reverse():
    marked = set(re.findall(r'_mark\(.+?, "(\w+)"', MODEL_SRC))
    cleared = set(re.findall(r'_verify\(.+?, "(\w+)"', MODEL_SRC))
    suspect, verified = (set(re.findall(r"'(\w+)'", group)) for group in
                         re.findall(r"event = '\w+'\s+AND cause IN \(([^)]*)\)", catalog._block("sql")))
    assert marked == suspect - {"user"}          # 'user' is written by the app, not by the model
    assert cleared == verified
    db = icd_db()
    for event, cause in [("suspect", "reverify"), ("verified", "jam"), ("suspect", "nonsense")]:
        with pytest.raises(sqlite3.IntegrityError):
            db.execute("INSERT INTO pocket_check_log (ts, pocket_id, event, cause) VALUES ('t', 10, ?, ?)", (event, cause))


def test_every_correction_reason_the_model_writes_is_listed_in_section_3_3():
    written = set(re.findall(r'"correction", [^)]*?, "(\w+)"', MODEL_SRC)) | set(re.findall(r"'correction', \?, \?, \?, '(\w+)'", MODEL_SRC))
    written |= set(re.findall(r"'correction'[^'\n]*'(\w+)'", WALL_SRC))   # the wall's two, written by wall.py (T-0170)
    section = ICD_TEXT[ICD_TEXT.index("**Who writes a `correction`.**"):ICD_TEXT.index("Reference replay")]
    listed = set(re.findall(r"^\| `(\w+)` \|", section, re.M)) - {"reason"}
    assert written == listed == {"double", "dropped", "removed_by_hand", "missing", "reverify", "found", "rematch", "column_shift", "column_gone"}


def test_a_missing_card_is_found_again_or_written_off():
    db = icd_db()
    a, b = add_card(db), add_card(db)
    move(db, a, "intake", None, 10)
    move(db, b, "intake", None, 10)
    move(db, b, "correction", 10, None, "dropped")
    assert [r[:3] for r in db.execute("SELECT card_id, last_pocket, reason FROM missing")] == [(b, 10, "dropped")]
    assert db.execute("SELECT COUNT(*) FROM checkout").fetchone()[0] == 0
    move(db, b, "intake", None, 11, "found")                      # 3.5: intake reuses the missing card's row
    assert db.execute("SELECT COUNT(*) FROM missing").fetchone()[0] == 0
    move(db, b, "correction", 11, None, "dropped")
    move(db, b, "remove", None, None)                             # 3.7: write-off, both pockets NULL
    assert db.execute("SELECT COUNT(*) FROM missing").fetchone()[0] == 0
    assert catalog.replay(db) == {10: [a], 11: []}
    with pytest.raises(sqlite3.IntegrityError):                   # only 'remove' may have both pockets NULL
        move(db, a, "transfer", None, None)
    with pytest.raises(sqlite3.IntegrityError):
        move(db, a, "checkout", None, None)


def test_a_checked_out_card_can_be_written_off():
    db = icd_db()
    a = add_card(db)
    move(db, a, "intake", None, 2)
    move(db, a, "checkout", 2, None)
    move(db, a, "remove", None, None)
    assert db.execute("SELECT COUNT(*) FROM checkout").fetchone()[0] == 0
    assert catalog.replay(db) == {2: []}


def test_the_section_4_queries_run_and_count_a_missing_card():
    db = icd_db()
    a, b, c = add_card(db), add_card(db), add_card(db)
    move(db, a, "intake", None, 10)
    move(db, b, "intake", None, 10)
    move(db, c, "intake", None, 2)
    move(db, b, "correction", 10, None, "dropped")
    move(db, c, "checkout", 2, None)
    catalog.rebuild_placement(db)
    queries = re.findall(r"```sql\n(SELECT.*?)```", ICD_TEXT[ICD_TEXT.index("## 4. Example queries"):], re.S)
    assert len(queries) == 4
    args = {"q": "Bolt", "oracle_id": "o1", "pocket_id": 10, "include_checked_out": 1}
    rows = [db.execute(q, {k: v for k, v in args.items() if f":{k}" in q}).fetchall() for q in queries]
    assert rows[0] == [("Bolt", "tst", "1", "p1", 1, 1, 1)]       # in machine, checked out, missing
    assert rows[3][0][0] == 2                                     # export: the missing card is left out


def test_the_model_runs_on_the_icds_tables_alone(monkeypatch):
    monkeypatch.setattr(pickplace, "SERVICE_DDL", "")
    twin = Twin()                                                 # the default machine: the enclosed layout since T-0092
    twin.load(10, ["p1", "p2", "p3"])                             # the feed tray (ICD-01 section 3)
    machine = pickplace.Machine(twin)
    for _ in range(3):
        machine.intake(19, alt=20)
    assert machine.db.execute("SELECT COUNT(*) FROM service_pocket_height").fetchone()[0] >= 1
    assert machine.db.execute("SELECT COUNT(*) FROM service_inflight").fetchone()[0] == 0
    assert catalog.diff(twin, machine.db) == {}


def test_the_mismatch_threshold_is_the_one_icd05_section_3_6_states():
    """TH-H1 (lanes/qa/thresholds.md) as ICD-05 carries it since T-0092; the model uses the same number."""
    section = ICD_TEXT[ICD_TEXT.index("### 3.6 Suspect pockets"):ICD_TEXT.index("### 3.7")]
    stated = re.search(r"the mismatch threshold is \*\*(\d+\.\d+) mm\*\*", section)
    assert stated, "ICD-05 section 3.6 no longer states the mismatch threshold in the expected words"
    assert float(stated.group(1)) == pickplace.MISMATCH_MM
    assert "TH-H1" in section


def test_a_trays_seat_error_is_the_one_icd05_section_3_8_states():
    """TH-Y3 (lanes/qa/thresholds.md) and the touches' scatter; under two cards, or two left on a tray would pass (T-0339)."""
    section = ICD_TEXT[ICD_TEXT.index("### 3.8 Pocket heights"):ICD_TEXT.index("### 3.9")]
    stated = re.search(r"within \*\*(\d+\.\d+) mm\*\*", section)
    assert stated, "ICD-05 section 3.8 no longer states how far a tray's first touch may be off in the expected words"
    assert float(stated.group(1)) == pickplace.SEAT_MM < 2 * pickplace.T and "TH-Y3" in section


def test_how_far_from_its_floor_the_feed_tray_is_tried_is_what_icd05_section_3_8_states():
    """TH-Y3's 0.5 mm and the mismatch threshold (T-0346)."""
    section = ICD_TEXT[ICD_TEXT.index("### 3.8 Pocket heights"):ICD_TEXT.index("### 3.9")]
    stated = re.search(r"from \*\*(\d+\.\d+) mm\*\* under the floor kept to (\d+\.\d+) mm over it", section)
    assert stated, "ICD-05 section 3.8 no longer states where a grip decides whether the feed tray is empty in the expected words"
    assert float(stated.group(1)) == float(stated.group(2)) == pickplace.FEED_MM == pytest.approx(0.5 + pickplace.MISMATCH_MM)
