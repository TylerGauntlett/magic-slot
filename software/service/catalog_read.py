"""What the machine holds, for the routes that only read the catalog (ICD-04 sections 2 and 2.1; T-0351): search, copies, decks,
the review queue, the wall map and the calibration record.

Every function takes a request's own connection (`catalog_file.reading`), so an answer is one snapshot and none waits for the
machine's thread. Text from a person is only ever a bound value. What a request cannot use raises `jobs.Refused`.
"""
from __future__ import annotations

import re
import unicodedata

import attention
from jobs import Refused

# Letters that do not come apart into a plain letter and an accent, and the quotes a phone types for ' and ".
_PLAIN = str.maketrans({"æ": "ae", "œ": "oe", "ø": "o", "ł": "l", "đ": "d", "ð": "d", "þ": "th", "’": "'", "‘": "'", "“": '"', "”": '"'})
CANDIDATES = ("2",)                              # ICD-04 `GET /review` `candidates`: the two-choice lane
REVIEW_OUTCOMES = ("name_only", "none")          # and `outcome`
_OF_THE_CAMERA = "({0}.kind = 'calibrate' AND json_extract({0}.request, '$.what') IS 'camera')"


def plain(text: str) -> str:
    """`text` as it is compared in a search: no case, no accents, a phone's quotes as the card data's. `Lim-Dûl` is `lim-dul`."""
    apart = unicodedata.normalize("NFKD", text.casefold())
    return "".join(c for c in apart if not unicodedata.combining(c)).translate(_PLAIN)


def number(text: str) -> int | None:
    """An id in a path; None if no row can have it. SQLite's integers end at 19 digits."""
    return int(text) if text.isascii() and text.isdigit() and len(text) <= 18 else None


def one_of(values: list[str], name: str, allowed: tuple[str, ...]) -> str | None:
    """An optional query parameter, given at most once."""
    if not values:
        return None
    if len(values) > 1 or values[0] not in allowed:
        raise Refused("invalid", f"`{name}` must be {' or '.join(allowed)}, given once.")
    return values[0]


# ---- GET /cards --------------------------------------------------------------------------------------------------------

_SEARCH = """
SELECT pr.scryfall_id, pr.name, pr.set_code, pr.collector_number,
       COUNT(pl.card_id), COUNT(co.card_id), COUNT(ms.card_id),
       SUM(COALESCE(ps.state = 'suspect', 0)), SUM(COALESCE(ps.state IN ('absent', 'uncalibrated'), 0)),
       MIN(ci.outcome = 'exact'), MAX((SELECT COUNT(*) FROM ident_candidate WHERE ident_seq = ci.ident_seq))
FROM card_identity ci
JOIN printing pr          ON pr.scryfall_id = ci.scryfall_id
LEFT JOIN placement pl    ON pl.card_id = ci.card_id
LEFT JOIN pocket_state ps ON ps.pocket_id = pl.pocket_id
LEFT JOIN checkout co     ON co.card_id = ci.card_id
LEFT JOIN missing ms      ON ms.card_id = ci.card_id
WHERE instr(plain(pr.name), ?) AND (pl.card_id IS NOT NULL OR co.card_id IS NOT NULL OR ms.card_id IS NOT NULL)
GROUP BY pr.scryfall_id
ORDER BY pr.name COLLATE NOCASE, pr.set_code, CAST(pr.collector_number AS INTEGER), pr.collector_number, pr.scryfall_id"""


def search(db, asked: list[str]) -> dict:
    """ICD-04 `SearchResult`. `asked`: every `q` of the request."""
    if len(asked) != 1 or not (wanted := plain(asked[0]).strip()):
        raise Refused("invalid", "Type a part of the card's name.")
    db.create_function("plain", 1, plain, deterministic=True)
    return {"rows": [
        {"scryfall_id": printing, "name": name, "set": code, "collector_number": no, "in_machine": inside, "checked_out": out,
         "missing": lost, "not_retrievable": doubted, "not_connected": away, "printing_sure": bool(sure),
         "printings_possible": 1 if sure else possible}
        for printing, name, code, no, inside, out, lost, doubted, away, sure, possible in db.execute(_SEARCH, (wanted,))]}


# ---- copies: GET /printings/{scryfall_id}/copies, GET /decks/{deck_id} ---------------------------------------------------

_COPIES = """
SELECT c.card_id, ci.scryfall_id, CASE WHEN ci.source = 'user' THEN 'user' ELSE COALESCE(ci.outcome, 'none') END,
       pl.pocket_id, k.role, co.card_id IS NOT NULL, co.deck_id
FROM card c
LEFT JOIN card_identity ci ON ci.card_id = c.card_id
LEFT JOIN placement pl     ON pl.card_id = c.card_id
LEFT JOIN pocket k         ON k.pocket_id = pl.pocket_id
LEFT JOIN checkout co      ON co.card_id = c.card_id
LEFT JOIN missing ms       ON ms.card_id = c.card_id
WHERE {which} AND (pl.card_id IS NOT NULL OR co.card_id IS NOT NULL OR ms.card_id IS NOT NULL)
ORDER BY pl.card_id IS NULL, co.card_id IS NULL, c.card_id"""
_TRAY = {"output": "retrieved_tray", "reject": "reject_tray"}


def _copies(db, which: str, value) -> list[dict]:
    """ICD-04 `Copy`s, those in the machine first. `which` is this module's own text, `value` the request's. No `photo_url`: the
    service keeps no photos yet (ICD-04 2f)."""
    out = []
    for card, printing, outcome, pocket, role, is_out, deck in db.execute(_COPIES.format(which=which), (value,)):
        copy = {"card_id": card, "outcome": outcome}
        if printing is not None:
            copy["scryfall_id"] = printing
        if pocket is not None:
            copy |= {"place": _TRAY.get(role, "pocket"), "pocket_id": pocket}
        elif is_out:
            copy |= {"place": "checked_out", **({} if deck is None else {"deck_id": deck})}
        else:
            copy["place"] = "missing"
        out.append(copy)
    return out


def copies(db, scryfall_id: str) -> dict:
    """ICD-04 `CopyList`."""
    found = _copies(db, "ci.scryfall_id = ?", scryfall_id)
    if not found:
        raise Refused("not_found", "There is no copy of that printing.")
    return {"copies": found}


def _printing_list(db, ids) -> list[dict]:
    """ICD-04 `Printing` for each of `ids`, once: what the app writes beside an id."""
    ids = sorted({i for i in ids if i is not None})
    out = []
    for at in range(0, len(ids), 500):                           # SQLite takes a limited number of values in one statement
        some = ids[at:at + 500]
        out += db.execute(f"SELECT scryfall_id, name, set_code, collector_number FROM printing WHERE scryfall_id IN "
                          f"({', '.join('?' * len(some))})", some)
    return [dict(zip(("scryfall_id", "name", "set", "collector_number"), row)) for row in out]


# ---- GET /decks, GET /decks/{deck_id} ----------------------------------------------------------------------------------

def decks(db) -> dict:
    """ICD-04 `DeckList`: the decks that have cards out, the cards out with no deck last, and the missing cards."""
    out = [{"deck_id": deck, "name": "No deck" if deck is None else name, "cards": cards, "out_since": since}
           for deck, name, cards, since in db.execute(
               "SELECT co.deck_id, d.name, COUNT(*), MIN(co.out_ts) FROM checkout co LEFT JOIN deck d USING (deck_id) "
               "GROUP BY co.deck_id ORDER BY co.deck_id IS NULL, d.name COLLATE NOCASE")]
    lost = db.execute("SELECT ms.card_id, ci.scryfall_id, pr.name, ms.last_pocket, ms.lost_ts FROM missing ms "
                      "LEFT JOIN card_identity ci USING (card_id) LEFT JOIN printing pr USING (scryfall_id) ORDER BY ms.lost_seq DESC").fetchall()
    return {"decks": out,
            "missing_cards": [{"card_id": card, "last_pocket": pocket, "lost_at": at,
                               **({} if printing is None else {"scryfall_id": printing, "name": name})}
                              for card, printing, name, pocket, at in lost],
            "printing_list": _printing_list(db, (row[1] for row in lost))}


def deck(db, deck_id: str) -> dict:
    """ICD-04 `Deck`. One whose last card came back is as gone as one that never was: the app then reloads its list."""
    wanted = number(deck_id)
    row = None if wanted is None else db.execute(
        "SELECT d.name, MIN(co.out_ts) FROM deck d JOIN checkout co USING (deck_id) WHERE d.deck_id = ? GROUP BY d.deck_id", (wanted,)).fetchone()
    if row is None:
        raise Refused("not_found", "There is no such deck with cards out.")
    held = _copies(db, "co.deck_id = ?", wanted)
    return {"deck_id": wanted, "name": row[0], "out_since": row[1], "copies": held,
            "printing_list": _printing_list(db, (c.get("scryfall_id") for c in held))}


# ---- GET /review -------------------------------------------------------------------------------------------------------

def _why(outcome: str, possible: int) -> str:
    if outcome == "name_only":
        return f"The name is certain. The printing is one of {possible}." if possible > 1 else "The name is certain, the printing is a guess."
    if outcome == "none":
        return "The machine could not read this card."
    return "The printing is known. The card is still on the reject tray."      # not "feed it again": nothing takes it off that tray's list yet


def review(db, outcome: list[str], candidates: list[str]) -> dict:
    """ICD-04 `ReviewQueue`, oldest card first. `count` is the whole queue's, as `/status` counts it, whatever was asked for."""
    outcome, two = one_of(outcome, "outcome", REVIEW_OUTCOMES), one_of(candidates, "candidates", CANDIDATES)
    may_be: dict[int, list[str]] = {}
    queue = db.execute("SELECT card_id, outcome, scryfall_id, ident_seq FROM review_queue ORDER BY card_id").fetchall()
    for seq, printing in db.execute("SELECT c.ident_seq, c.scryfall_id FROM review_queue q JOIN ident_candidate c USING (ident_seq) "
                                    "WHERE q.outcome = 'name_only' ORDER BY c.ident_seq, c.rank"):
        may_be.setdefault(seq, []).append(printing)
    items = []
    for card, what, guess, seq in queue:
        choices = may_be.get(seq, [])
        if (outcome and what != outcome) or (two and len(choices) != int(two)):
            continue
        items.append({"card_id": card, "outcome": what, "reason": _why(what, len(choices)), "candidates": choices,
                      **({} if guess is None else {"guess": guess})})
    return {"count": len(queue), "items": items,
            "printing_list": _printing_list(db, (p for i in items for p in (i.get("guess"), *i["candidates"])))}


# ---- GET /pockets ------------------------------------------------------------------------------------------------------

def pockets(db) -> dict:
    """ICD-04 `PocketList`: every pocket but those of a column that is gone for good."""
    return {"items": [attention.pocket_row(db, p) for (p,) in db.execute(
        "SELECT k.pocket_id FROM pocket k LEFT JOIN column_state w USING (column_no) "
        "WHERE COALESCE(w.state, 'ready') != 'gone' ORDER BY k.pocket_id").fetchall()]}


# ---- GET /calibration --------------------------------------------------------------------------------------------------

def _last_stop(db) -> dict | None:
    """The newest calibration that stopped, unless one of its own sort (the wall's or the camera's) has finished since."""
    row = db.execute(
        f"SELECT job_id, message, ended_at FROM service_job s WHERE stopped_because = 'calibration_stopped' AND NOT EXISTS "
        f"(SELECT 1 FROM service_job f WHERE f.seq > s.seq AND f.state = 'finished' AND f.kind IN ('calibrate', 'add_column', 'check_columns') "
        f" AND {_OF_THE_CAMERA.format('f')} = {_OF_THE_CAMERA.format('s')}) ORDER BY seq DESC LIMIT 1").fetchone()
    if row is None:
        return None
    job, message, at = row
    named = re.match(r"pocket ([1-9]\d*): ", message or "")       # `calibrate.CalibrationStopped`; 0 is no pocket in particular
    return {"job_id": job, "message": message or "", "stopped_at": at, **({"pocket_id": int(named[1])} if named else {})}


def calibration(db, camera: dict) -> dict:
    """ICD-04 `CalibrationRecord`. `camera`: `station.Station.status(db)`. A row with no `top_z` was taken from the firmware (ICD-05
    3.11), so no calibration of this catalog's wrote it, and it gives no `calibrated_at`."""
    r = db.execute("SELECT r_eff FROM service_cup_cal").fetchone()
    at = db.execute("SELECT MAX(ts) FROM service_pocket_cal WHERE top_z IS NOT NULL").fetchone()[0]
    stop = _last_stop(db)
    return {"r_eff": r[0] if r else None,
            "level_cal": [{"level": level, "dz": dz} for level, dz in db.execute("SELECT level, dz FROM service_level_cal ORDER BY level")],
            "pocket_cal": [dict(zip(("pocket_id", "dx", "dy", "top_z", "floor_z"), row)) for row in
                           db.execute("SELECT pocket_id, dx, dy, top_z, floor_z FROM service_pocket_cal ORDER BY pocket_id")],
            "camera": camera,
            **({"calibrated_at": at} if at else {}), **({"last_stop": stop} if stop else {})}
