"""The catalog side of the twin's consistency check (lanes/sim/INBOX.md, from T-0018).

The schema and the reference `replay()` are read out of `docs/interfaces/ICD-05-catalog-schema.md`
itself, so this file cannot drift from the ICD: when the ICD changes, the twin's tests run against
the new text. (The `app` lane has not shipped the schema as code yet; when it does, import that instead.)
"""
from __future__ import annotations

import re
import sqlite3
from pathlib import Path

ICD = Path(__file__).resolve().parents[2] / "docs" / "interfaces" / "ICD-05-catalog-schema.md"


def _block(lang: str) -> str:
    match = re.search(rf"```{lang}\n(.*?)```", ICD.read_text(), re.S)
    if not match:
        raise RuntimeError(f"no ```{lang} block in {ICD}")
    return match.group(1)


_ns: dict = {}
exec(compile(_block("python"), str(ICD), "exec"), _ns)   # the ICD's own reference code, from this repository
replay = _ns["replay"]
rebuild_placement = _ns["rebuild_placement"]


def new_db(pockets) -> sqlite3.Connection:
    """An in-memory catalog with the ICD-05 schema and one `pocket` row per twin pocket, each with its ADR-0027 column
    (`pocket.column_no`, ICD-05 section 3.2; the twin's `Pocket.column`, T-0229). Every row this writes has one, so the
    column can be `NOT NULL` (proposed to app in finding T-0229)."""
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(_block("sql"))
    db.executemany(
        "INSERT INTO pocket (pocket_id, label, role, capacity, column_no) VALUES (?, ?, ?, ?, ?)",
        [(p.pocket_id, p.label, p.role, p.capacity, p.column) for p in pockets],
    )
    db.commit()
    return db


def believed_printings(db: sqlite3.Connection) -> dict[int, list[str | None]]:
    """What the catalog believes is in each pocket: printings, bottom first, from the two logs alone."""
    identity = dict(db.execute("SELECT card_id, scryfall_id FROM card_identity"))
    return {pocket: [identity.get(card) for card in stack] for pocket, stack in replay(db).items() if stack}


def diff(twin, db: sqlite3.Connection) -> dict[int, tuple[list, list]]:
    """Pockets where the catalog and the machine disagree: pocket_id -> (catalog, truth), bottom first.

    Compared by printing, in order, because that is all the catalog promises (R5: copies of a printing are
    interchangeable). The input pocket is skipped: ICD-05 section 3.2 says its cards are uncatalogued.
    Empty result = consistent.
    """
    believed, truth = believed_printings(db), twin.printings()
    out = {}
    for pocket_id, pocket in twin.pockets.items():
        if pocket.role == "input":
            continue
        b, t = believed.get(pocket_id, []), truth.get(pocket_id, [])
        if b != t:
            out[pocket_id] = (b, t)
    return out


def missing_printings(db: sqlite3.Connection) -> list[str | None]:
    """Printings of the cards in ICD-05's `missing` view (section 3.7): in the catalog, in no pocket, not checked out."""
    identity = dict(db.execute("SELECT card_id, scryfall_id FROM card_identity"))
    return sorted((identity.get(card) for (card,) in db.execute("SELECT card_id FROM missing")), key=str)


def lost_diff(twin, db: sqlite3.Connection) -> tuple[list, list] | None:
    """The other half of the consistency check: cards the machine dropped away from any pocket (`twin.lost`) against
    the catalog's `missing` view. Returns (catalog, truth) as sorted printings when they differ, None when they agree.

    `diff()` cannot see these cards: they are in no pocket on either side. A controller that never writes a
    `correction` to outside (the reference controller here) disagrees as soon as a card is lost; the service does write it.
    """
    believed, truth = missing_printings(db), sorted((c.printing for c in twin.lost), key=str)
    return None if believed == truth else (believed, truth)
