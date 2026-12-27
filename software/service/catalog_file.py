"""The catalog on disk (ICD-05; T-0341): the machine's connection, and read-only ones for requests.

**One thread writes.** The machine's thread opens the catalog with `open_catalog` and keeps that connection; Python's
`sqlite3` refuses it to any other thread. A request opens its own with `reading`, read-only, for as long as one answer
takes. The journal mode is WAL (ICD-05 section 3), in which "readers do not block writers and a writer does not block
readers" [verified: https://www.sqlite.org/wal.html, 2026-12-23], so a request cannot hold up a card cycle's commits.
"""
from __future__ import annotations

import contextlib
import sqlite3
from pathlib import Path
from urllib.parse import quote

import motion  # noqa: F401  puts the twin's folder on the path, where `catalog` is
import catalog  # noqa: E402  (ICD-05's schema, read from the ICD's own text)

NAME = "catalog.db"                              # in the service's data folder, beside the index and the guide


def open_catalog(path: Path, pockets) -> sqlite3.Connection:
    """The machine's connection. A new file gets ICD-05's schema and one row per pocket in one transaction, so a power
    cut leaves a whole catalog or an empty file, which the next start fills. One already there is opened as it is:
    `Machine` brings it up to date (`_migrate`, `wall.reconcile`)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    try:
        db.execute("PRAGMA foreign_keys = ON")
        db.execute("PRAGMA journal_mode = WAL")
        db.execute("PRAGMA synchronous = FULL")  # ICD-05 3.9: a commit survives a power cut
        if not db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'pocket'").fetchone():
            db.executescript("BEGIN IMMEDIATE;\n" + catalog._block("sql"))
            db.executemany("INSERT INTO pocket (pocket_id, label, role, capacity, column_no) VALUES (?, ?, ?, ?, ?)",
                           [(p.pocket_id, p.label, p.role, p.capacity, p.column) for p in pockets])
            db.commit()
    except BaseException:
        db.close()                               # and with it what was not committed
        raise
    return db


@contextlib.contextmanager
def reading(path: Path):
    """A read-only connection that sees the catalog as it stood at its first read, whatever is committed meanwhile."""
    db = sqlite3.connect(f"file:{quote(str(Path(path).resolve()))}?mode=ro", uri=True)
    try:
        db.execute("BEGIN")
        yield db
    finally:
        db.close()


@contextlib.contextmanager
def writing(path: Path):
    """A second writer, for what a person says about the catalog while the machine's thread is in a move that may last
    minutes (T-0359): one short transaction, committed at the end. Only for appending rows to a log that the machine reads
    afresh (`pocket_check_log`; `ident_log`, T-0441), for a write-off, whose card is nowhere in the machine, and for a setting that
    the machine never reads (T-0454): never the place of a card that is in it. The two writers take turns: each
    waits for the other's transaction (sqlite3's own 5 s), and neither holds one across a move."""
    db = sqlite3.connect(Path(path), isolation_level=None)
    try:
        db.execute("PRAGMA foreign_keys = ON")
        db.execute("PRAGMA synchronous = FULL")
        db.execute("BEGIN IMMEDIATE")
        yield db
        db.execute("COMMIT")
    finally:
        db.close()                               # and with it what was not committed


def printing_row(db, printing: str, about: tuple[str, str, str]) -> None:
    """The `printing` row an identity points at, as the card data has it: `about` is `Station.printing`'s answer (ICD-05 3.1)."""
    name, code, no = about
    db.execute("INSERT INTO printing VALUES (?, ?, ?, ?, '', ?, '', '', '') ON CONFLICT (scryfall_id) DO UPDATE SET name = excluded.name, "
               "set_code = excluded.set_code, collector_number = excluded.collector_number, set_name = excluded.set_name, "
               "oracle_id = excluded.oracle_id, lang = excluded.lang, layout = excluded.layout, released_at = excluded.released_at "
               "WHERE (name, set_code, collector_number) IS NOT (excluded.name, excluded.set_code, excluded.collector_number)",
               (printing, f"name:{name}", name, code, no))
