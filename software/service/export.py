"""The two export files (ICD-04 `GET /export/moxfield.csv`, `GET /export/decklist.txt`; ADR-0011 decision 3; T-0441).

Both are of the whole collection, cards out in a deck included, or of the cards out in one deck. A card the camera never read has no
name to export, and a missing one is left out until it is found (ICD-05 3.7). A card whose printing is still a best guess counts under
its name alone (ICD-05 3.4): the file never states a guess.
"""
from __future__ import annotations

import csv
import io
import re

from catalog_read import number
from decklist import plain
from jobs import Refused

# The columns of a third party's copy of Moxfield's import rules, which finds columns by name, not by order, and wants a condition and
# a language on every row [verified: https://gist.github.com/Jerakin/24be913c6106546136c45d1d028f9af9, 2026-12-25]. That Moxfield reads
# "Collector Number", takes a set's code as its "Edition" and passes over "Scryfall ID" (ADR-0011) is [assumed]: no file of its own was at hand.
COLUMNS = ("Count", "Name", "Edition", "Condition", "Language", "Foil", "Collector Number", "Scryfall ID")
CONDITION, LANGUAGE = "Near Mint", "English"     # not tracked (R5): the same on every row, because the import wants something there

_OWNED = """
SELECT COUNT(*), pr.name, sure, IIF(sure, pr.set_code, ''), IIF(sure, pr.collector_number, ''), IIF(sure, pr.scryfall_id, '')
FROM (SELECT card_id, scryfall_id, outcome = 'exact' AS sure FROM card_identity) ci
JOIN printing pr          ON pr.scryfall_id = ci.scryfall_id
LEFT JOIN placement pl    ON pl.card_id = ci.card_id
LEFT JOIN checkout co     ON co.card_id = ci.card_id
WHERE {which}
GROUP BY pr.name, sure, IIF(sure, pr.scryfall_id, '')
ORDER BY pr.name COLLATE NOCASE, pr.name, sure DESC, pr.set_code, CAST(pr.collector_number AS INTEGER), pr.collector_number, pr.scryfall_id"""


def owned(db, asked: list[str]) -> tuple[list[tuple], str]:
    """([(count, name, printing sure, set, collector number, scryfall_id)], what the file is called). `asked`: every `deck_id` of the
    request. As for `GET /decks/{deck_id}`, a deck none of whose cards is out any more is no deck."""
    if not asked:
        return db.execute(_OWNED.format(which="pl.card_id IS NOT NULL OR co.card_id IS NOT NULL")).fetchall(), "card-catalog"
    deck = number(asked[0]) if len(asked) == 1 else None
    row = None if deck is None else db.execute("SELECT name FROM deck WHERE deck_id = ? AND deck_id IN (SELECT deck_id FROM checkout)", (deck,)).fetchone()
    if row is None:
        raise Refused("not_found", "There is no such deck with cards out.")
    plainly = re.sub(r"[^a-z0-9]+", "-", plain(row[0])).strip("-")[:60].strip("-")
    return db.execute(_OWNED.format(which="co.deck_id = ?"), (deck,)).fetchall(), plainly or f"deck-{deck}"


def moxfield(rows: list[tuple]) -> str:
    out = io.StringIO()
    write = csv.writer(out)
    write.writerow(COLUMNS)
    write.writerows((count, name, code, CONDITION, LANGUAGE, "", no, printing) for count, name, _, code, no, printing in rows)
    return out.getvalue()


def decklist(rows: list[tuple]) -> str:
    """`4 Lightning Bolt (STA) 42`, or `4 Lightning Bolt`: lines `decklist.read` takes back (ICD-04 2e)."""
    return "".join(f"{count} {name}" + (f" ({code.upper()}) {no}" if sure else "") + "\n" for count, name, sure, code, no, _ in rows)
