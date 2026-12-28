"""What a person says about a card: what it is (ICD-04 `POST /cards/{card_id}/identity`, `POST /review`, `GET /printings`; ICD-05 3.4; T-0441)
and that it is gone (`POST /cards/{card_id}/write_off`; ICD-05 3.7; T-0454).

An answer is one more `ident_log` row, `source` `user`: nothing is moved and nothing is overwritten, so it may be written while the
machine's thread is in the middle of a move (`catalog_file.writing`). The machine reads a card's identity from the catalog when it
needs it, never from its own memory. What a request cannot use raises `jobs.Refused`; then nothing of it is written.
"""
from __future__ import annotations

import heapq
import json

import photos
from catalog_file import printing_row
from catalog_read import number
from decklist import plain
from jobs import Refused
from wall import now

LISTED = 50                                      # [assumed] printings in one `GET /printings` answer; `count` says how many there are


# ---- the requests ------------------------------------------------------------------------------------------------------

def _object(body: bytes) -> dict:
    try:
        asked = json.loads(body)
    except (ValueError, RecursionError):
        raise Refused("invalid", "The request is not JSON.") from None
    if not isinstance(asked, dict):
        raise Refused("invalid", "The request must be an object.")
    return asked


def _printing(asked: dict) -> str:
    printing = asked.get("scryfall_id")
    if not isinstance(printing, str) or not printing:
        raise Refused("invalid", "Say which printing it is: `scryfall_id`.")
    return printing


def parse_identity(body: bytes) -> str:
    """The `scryfall_id` of an `IdentityRequest`."""
    return _printing(_object(body))


def parse_answers(body: bytes) -> list[tuple[int, str]]:
    """`ReviewAnswers` as [(card_id, scryfall_id)], each card once."""
    answers = _object(body).get("answers")
    if not isinstance(answers, list) or not answers or not all(isinstance(a, dict) for a in answers):
        raise Refused("invalid", "`answers` must be a list with at least one answer.")
    out = []
    for a in answers:
        card = a.get("card_id")
        if type(card) is not int or not 0 < card < 10 ** 18:     # `True` is an int to Python; SQLite's end at 19 digits
            raise Refused("invalid", "Each answer must name a card: `card_id`.")
        out.append((card, _printing(a)))
    if len({card for card, _ in out}) != len(out):
        raise Refused("invalid", "A card is answered twice.")
    return out


# ---- the answers -------------------------------------------------------------------------------------------------------

def need_card_data(station) -> None:
    if station.index is None:
        raise Refused("no_card_data", "This machine has no card data, so it cannot tell which printing that is.")


def _say(db, station, card: int, printing: str) -> dict:
    """One `ident_log` row, in the caller's transaction. Returns ICD-04's `Identity`."""
    about = station.printing(printing)
    if about is None:
        raise Refused("invalid", "That printing is not in the card data.")
    printing_row(db, printing, about)
    db.execute("INSERT INTO ident_log (ts, card_id, scryfall_id, source, printing_sure) VALUES (?, ?, ?, 'user', 1)", (now(), card, printing))
    return {"card_id": card, "scryfall_id": printing, "name": about[0], "printing_sure": True, "source": "user"}


def _in_catalog(db, card_id: str) -> int:
    """The id in a path. A card that left the catalog (a `remove` row) is no card."""
    card = number(card_id)
    last = card and db.execute("SELECT kind FROM move_log WHERE card_id = ? ORDER BY seq DESC LIMIT 1", (card,)).fetchone()
    if not last or last[0] == "remove":
        raise Refused("not_found", "There is no such card.")
    return card


def correct(db, station, card_id: str, printing: str) -> dict:
    """`POST /cards/{card_id}/identity`. `db`: `catalog_file.writing`."""
    return _say(db, station, _in_catalog(db, card_id), printing)


def write_off(db, card_id: str) -> tuple[dict, str | None]:
    """`POST /cards/{card_id}/write_off`: ICD-04's `WriteOff`, and the photo to delete once this is committed. `db`: `catalog_file.writing`.
    The card is in no pocket, so no other card's place changes; one on the cup is still in the pocket it came from (ICD-05 3.9)."""
    card = _in_catalog(db, card_id)
    if db.execute("SELECT 1 FROM placement WHERE card_id = ?", (card,)).fetchone():
        raise Refused("invalid", "This card is in the machine. Bring it out first, then write it off.")
    at, photo = now(), photos.file_of(db, card)
    db.execute("INSERT INTO move_log (ts, card_id, kind, reason) VALUES (?, ?, 'remove', 'written_off')", (at, card))
    db.execute("DELETE FROM service_photo WHERE card_id = ?", (card,))
    return {"card_id": card, "written_off_at": at}, photo


def confirm(db, station, answers: list[tuple[int, str]]) -> dict:
    """`POST /review`: all of them or none. `db`: `catalog_file.writing`. Returns ICD-04's `ReviewCount`."""
    waiting = {card for card, in db.execute("SELECT card_id FROM review_queue")}
    if any(card not in waiting for card, _ in answers):
        raise Refused("not_found", "A card on this page is no longer waiting for review. Nothing was confirmed: look at the list again.")
    for card, printing in answers:
        _say(db, station, card, printing)
    return {"count": db.execute("SELECT COUNT(*) FROM review_queue").fetchone()[0]}


# ---- GET /printings ----------------------------------------------------------------------------------------------------

def find_printings(station, asked: list[str]) -> dict:
    """ICD-04 `PrintingList`. `asked`: every `q` of the request. Each word must be in the name, or be the set's code or the collector
    number; at least one must be in the name. A name that is the words, or begins with them, comes first."""
    wanted = " ".join(plain(asked[0]).split()) if len(asked) == 1 else ""
    if not wanted:
        raise Refused("invalid", "Type a part of the card's name.")
    need_card_data(station)
    words, records, found = wanted.split(), station.index.records, []
    for spelled, name in station.spelled():
        rest = [w for w in words if w not in spelled]
        if len(rest) == len(words):
            continue
        of_name = " ".join(w for w in words if w not in rest)
        rank = 0 if spelled == of_name else 1 if spelled.startswith(of_name) else 2
        for scryfall_id in {records[row]["id"]: None for row in station.index.by_name[name]}:        # a double-faced card has two rows
            name, code, no = station.printing(scryfall_id)
            if all(w in (code.casefold(), no.casefold()) for w in rest):
                found.append((rank, name, code, len(no), no, scryfall_id))
    return {"count": len(found), "rows": [{"scryfall_id": i, "name": name, "set": code, "collector_number": no}
                                               for _, name, code, _, no, i in heapq.nsmallest(LISTED, found)]}
