"""What the machine holds, for the routes that only read the catalog (ICD-04 sections 2 and 2.1; T-0351): search, copies, decks,
the review queue, the wall map and the calibration record.

`GET /cards` and `GET /review` come in pages (T-0383). A page starts after a row that is named, not at a number of rows, so what
is filed, answered or taken out between two pages shifts nothing: a row that is there throughout comes once.

Every function takes a request's own connection (`catalog_file.reading`), so an answer is one snapshot and none waits for the
machine's thread. Text from a person is only ever a bound value. What a request cannot use raises `jobs.Refused`.
"""
from __future__ import annotations

import re

import attention
import photos
from decklist import plain
from jobs import Refused

CANDIDATES = ("2",)                              # ICD-04 `GET /review` `candidates`: the two-choice lane
REVIEW_OUTCOMES = ("name_only", "none")          # and `outcome`
PAGE, PAGE_MAX = 50, 100                         # rows of `GET /cards` and `GET /review` in one answer, unless `limit` says; and at most [assumed]
NO_DECK = "none"                                 # `GET /decks/none`: the cards out with no deck
_OF_THE_CAMERA = "({0}.kind = 'calibrate' AND json_extract({0}.request, '$.what') IS 'camera')"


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


def page(limit: list[str]) -> int:
    """`?limit=`: rows in one answer."""
    if not limit:
        return PAGE
    asked = number(limit[0]) if len(limit) == 1 else None
    if asked is None or not 1 <= asked <= PAGE_MAX:
        raise Refused("invalid", f"`limit` must be a whole number from 1 to {PAGE_MAX}, given once.")
    return asked


def _paged(rows: list, limit: int, named: str) -> tuple[list, dict]:
    """`rows` were asked for with one over `limit`: what this page holds, and `next` when that one was there."""
    return rows[:limit], ({"next": str(rows[limit - 1][named])} if len(rows) > limit else {})


# ---- GET /cards --------------------------------------------------------------------------------------------------------

_FOUND = """
FROM card_identity ci
JOIN printing pr          ON pr.scryfall_id = ci.scryfall_id
LEFT JOIN placement pl    ON pl.card_id = ci.card_id
LEFT JOIN pocket_state ps ON ps.pocket_id = pl.pocket_id
LEFT JOIN checkout co     ON co.card_id = ci.card_id
LEFT JOIN missing ms      ON ms.card_id = ci.card_id
WHERE instr(plain(pr.name), :wanted) AND (pl.card_id IS NOT NULL OR co.card_id IS NOT NULL OR ms.card_id IS NOT NULL)"""
_ORDER = "{0}.name COLLATE NOCASE, {0}.set_code, CAST({0}.collector_number AS INTEGER), {0}.collector_number, {0}.scryfall_id"
_SEARCH = f"""
SELECT pr.scryfall_id, pr.name, pr.set_code, pr.collector_number,
       COUNT(pl.card_id), COUNT(co.card_id), COUNT(ms.card_id),
       SUM(COALESCE(ps.state = 'suspect', 0)), SUM(COALESCE(ps.state IN ('absent', 'uncalibrated'), 0)),
       MIN(ci.outcome = 'exact'), MAX((SELECT COUNT(*) FROM ident_candidate WHERE ident_seq = ci.ident_seq))
{_FOUND}
  AND (:after IS NULL OR ({_ORDER.format("pr")}) > (SELECT {_ORDER.format("a")} FROM printing a WHERE a.scryfall_id = :after))
GROUP BY pr.scryfall_id
ORDER BY {_ORDER.format("pr")}
LIMIT :rows"""


def search(db, asked: list[str], limit: list[str] = (), after: list[str] = ()) -> dict:
    """ICD-04 `SearchResult`. `asked`, `limit`, `after`: every `q`, `limit` and `after` of the request. `after` is the printing a page
    ended with. A `printing` row is never deleted, so its place in the order is known also when its last copy has gone since."""
    if len(asked) != 1 or not (wanted := plain(asked[0]).strip()):
        raise Refused("invalid", "Type a part of the card's name.")
    size = page(limit)
    if after and (len(after) > 1 or not db.execute("SELECT 1 FROM printing WHERE scryfall_id = ?", (after[0],)).fetchone()):
        raise Refused("invalid", "`after` must be the `next` of the page before.")
    db.create_function("plain", 1, plain, deterministic=True)
    count = db.execute(f"SELECT COUNT(DISTINCT ci.scryfall_id) {_FOUND}", {"wanted": wanted}).fetchone()[0]
    rows, more = _paged([
        {"scryfall_id": printing, "name": name, "set": code, "collector_number": no, "in_machine": inside, "checked_out": out,
         "missing": lost, "not_retrievable": doubted, "not_connected": away, "printing_sure": bool(sure),
         "printings_possible": 1 if sure else possible}
        for printing, name, code, no, inside, out, lost, doubted, away, sure, possible in db.execute(
            _SEARCH, {"wanted": wanted, "after": after[0] if after else None, "rows": size + 1})], size, "scryfall_id")
    return {"count": count, "rows": rows, **more}


# ---- copies: GET /printings/{scryfall_id}/copies, GET /decks/{deck_id} ---------------------------------------------------

_COPIES = """
SELECT c.card_id, ci.scryfall_id, CASE WHEN ci.source = 'user' THEN 'user' ELSE COALESCE(ci.outcome, 'none') END,
       pl.pocket_id, k.role, co.card_id IS NOT NULL, co.deck_id, ph.file
FROM card c
LEFT JOIN service_photo ph ON ph.card_id = c.card_id
LEFT JOIN card_identity ci ON ci.card_id = c.card_id
LEFT JOIN placement pl     ON pl.card_id = c.card_id
LEFT JOIN pocket k         ON k.pocket_id = pl.pocket_id
LEFT JOIN checkout co      ON co.card_id = c.card_id
LEFT JOIN missing ms       ON ms.card_id = c.card_id
WHERE {which} AND (pl.card_id IS NOT NULL OR co.card_id IS NOT NULL OR ms.card_id IS NOT NULL)
ORDER BY pl.card_id IS NULL, co.card_id IS NULL, c.card_id"""
_TRAY = {"output": "retrieved_tray", "reject": "reject_tray"}


def _copies(db, which: str, value) -> list[dict]:
    """ICD-04 `Copy`s, those in the machine first. `which` is this module's own text, `value` the request's."""
    out = []
    for card, printing, outcome, pocket, role, is_out, deck, photo in db.execute(_COPIES.format(which=which), (value,)):
        copy = {"card_id": card, "outcome": outcome, **photos.url(card, photo)}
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
    if deck_id == NO_DECK:                                       # the row of `decks` with no number to ask by (T-0383)
        since = db.execute("SELECT MIN(out_ts) FROM checkout WHERE deck_id IS NULL").fetchone()[0]
        wanted, row = None, None if since is None else ("No deck", since)
    else:
        wanted = number(deck_id)
        row = None if wanted is None else db.execute(
            "SELECT d.name, MIN(co.out_ts) FROM deck d JOIN checkout co USING (deck_id) WHERE d.deck_id = ? GROUP BY d.deck_id", (wanted,)).fetchone()
    if row is None:
        raise Refused("not_found", "There is no such deck with cards out.")
    held = _copies(db, "co.card_id IS NOT NULL AND co.deck_id IS ?", wanted)
    return {"deck_id": wanted, "name": row[0], "out_since": row[1], "copies": held,
            "printing_list": _printing_list(db, (c.get("scryfall_id") for c in held))}


# ---- GET /review -------------------------------------------------------------------------------------------------------

_LOOKS = "They look alike, and the line with the set and the number "
WORDS = (                                                        # ICD-06 `reason`, how it begins or a pattern, and its sentence for a person
    # the card was not read
    (r"no card found", "The picture showed no card."),
    (r"nearest hash is \d+ bits away", "It looks like no card in the machine's card data. It may be newer than the data, or it was face down."),
    (r"another card is almost as close", "It looks almost the same as another card, so the machine did not guess."),
    (r"recognition failed", "The machine's software failed on this picture. The card itself may be fine: feed it in again."),
    (r"not photographed", "It was not photographed: the camera's calibration or the card data was gone. Feed it in again."),      # `pickplace.NOT_PHOTOGRAPHED`
    # the name was read, the printing not
    (r"(\d+|several) printings look alike", "They look alike."),
    (r"the collector line read matches only a printing that looks different", "The set and number it read belong to a printing that looks different."),
    (r"several printings and the collector line was not read", _LOOKS + "could not be read."),
    (r"\d+ printings print this collector line", _LOOKS + "does not tell them apart."),
    (r"collector number read, set code not", "It read the number, but not the set."),
    (r"several printings and the collector line did not settle it", _LOOKS + "did not settle it."),
)


UNREAD = ("The machine could not read this card when it checked its pocket, so it goes by the place the card lay in. "
          "If it is another card, say which. Then feed it in again.")
# SQL: the card `q.card_id` got its row back at a check's floor although nothing could be read from it (`pickplace._give_back`, T-0532): its
# last move is the correction right after the removal of the unread new card. Not once a person has said since
# that picture which card it is (by `seq`: a Pi has no clock of its own after a power cut).
unread_at_its_check = """EXISTS (SELECT 1 FROM move_log m JOIN move_log n ON n.seq = m.seq - 1 JOIN card_identity x ON x.card_id = n.card_id
    WHERE m.card_id = q.card_id AND m.seq = (SELECT MAX(seq) FROM move_log WHERE card_id = q.card_id)
    AND m.kind = 'correction' AND m.reason = 'rematch' AND n.kind = 'remove' AND n.reason = 'rematch' AND n.from_pocket = m.to_pocket
    AND x.outcome = 'none' AND NOT EXISTS (SELECT 1 FROM ident_log u WHERE u.card_id = q.card_id AND u.source = 'user' AND u.seq > x.ident_seq))"""


def why(outcome: str, possible: int, reason: str | None, unread: bool = False) -> str:
    """ICD-04 `ReviewItem.reason`. `reason`: ICD-06's, as `ident_log` keeps it; None for a card read before T-0383. One with no words here
    adds nothing, and `test_every_reason_recognition_gives_has_words` fails. `unread`: `unread_at_its_check`; what an earlier picture said is no help then."""
    if unread:
        return UNREAD
    if outcome == "exact":                                       # taken off, it leaves this list (T-0382)
        return "The printing is known. Take the card off the reject tray and feed it in again."
    if outcome == "none":
        said = "The machine could not read this card."
    else:
        said = f"The name is certain. The printing is one of {possible}." if possible > 1 else "The name is certain, the printing is a guess."
    return " ".join([said, *(words for begins, words in WORDS if re.match(begins, reason or ""))])


_LANE = """
FROM review_queue q
WHERE (:outcome IS NULL OR q.outcome = :outcome)
  AND (:choices IS NULL OR (q.outcome = 'name_only' AND (SELECT COUNT(*) FROM ident_candidate WHERE ident_seq = q.ident_seq) = :choices))"""


def review(db, outcome: list[str], candidates: list[str], limit: list[str] = (), after: list[str] = ()) -> dict:
    """ICD-04 `ReviewQueue`, oldest card first. `count` is the whole queue's, as `/status` counts it, whatever was asked for; `matching`
    is how many cards the filters leave, on all pages. `after`: the card a page ended with, still in the queue or not."""
    outcome, two = one_of(outcome, "outcome", REVIEW_OUTCOMES), one_of(candidates, "candidates", CANDIDATES)
    size, last = page(limit), number(after[0]) if len(after) == 1 else None
    if after and last is None:
        raise Refused("invalid", "`after` must be the `next` of the page before.")
    asked = {"outcome": outcome, "choices": two and int(two)}
    count = db.execute("SELECT COUNT(*) FROM review_queue").fetchone()[0]
    matching = db.execute(f"SELECT COUNT(*) {_LANE}", asked).fetchone()[0]
    items = []
    for card, what, guess, seq, reason, photo, unread in db.execute(
            f"SELECT q.card_id, q.outcome, q.scryfall_id, q.ident_seq, (SELECT reason FROM ident_log WHERE seq = q.ident_seq), "
            f"(SELECT file FROM service_photo WHERE card_id = q.card_id), {unread_at_its_check} {_LANE} "
            "AND q.card_id > :after ORDER BY q.card_id LIMIT :rows", {**asked, "after": last or 0, "rows": size + 1}).fetchall():
        choices = [p for (p,) in db.execute("SELECT scryfall_id FROM ident_candidate WHERE ident_seq = ? ORDER BY rank", (seq,))]
        items.append({"card_id": card, "outcome": what, "reason": why(what, len(choices), reason, unread), "candidates": choices, **photos.url(card, photo),
                      **({} if guess is None else {"guess": guess})})
    items, more = _paged(items, size, "card_id")
    return {"count": count, "matching": matching, "items": items,
            "printing_list": _printing_list(db, (p for i in items for p in (i.get("guess"), *i["candidates"]))), **more}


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
