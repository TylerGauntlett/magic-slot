"""What the machine asks of a person, and the answers (ICD-04 section 2b; T-0359).

**An item is not stored, it is read** (`items`): from the machine's own fields for what it waits in now (`Machine.prompt`:
a jam, a loose card, a tray pulled from under a held card, a fault; the cover loop; the retrieved tray; a column going on or off), from the catalog for what lasts (a suspect
pocket, a missing column). So the list cannot disagree with the machine, and `/status` counts the same list. An item's id
names that one occurrence: a page left open since the jam before cannot answer this one.

**An answer** is looked at twice (`look`): by the request, so a refusal does not wait for the machine, and on the machine's
thread just before it is carried out. What moves the machine runs there and may take minutes; the request waits `ANSWER_WAIT_S`
and then says how the item stands. **Stop now wins**: an answer that moves something is void if Stop now was pressed after
the request came in, whichever of the two the thread sees first (`Machine.stops`).

What a person says about one pocket ("it is right", "I moved cards in here") moves nothing and must not wait for a cycle or a
count, nor may the next cycle miss it: the request writes it, through a connection of its own (`catalog_file.writing`).
"""
from __future__ import annotations

import asyncio
import json
import logging
import re

import jobs
import motion
import wall
from jobs import Refused
from pickplace import Machine, Stop, now

log = logging.getLogger("card-catalog")

ON_A_TRAY = ["pocket_is_right"]                                 # a doubted tray: a person sees its cards without the machine (T-0366)
ANSWER_WAIT_S = 2.0                              # [assumed] what a request gives the machine to carry its answer out
REVERIFY_S_PER_CARD = 31                         # [derived from assumed: STATE_MACHINE.md section 6, 60 cards in about 31 min and back]
STEPS = ["cap", "base", "bins", "frame", "lid", "cap"]                          # ADR-0027 section 3, steps 2 to 5
STEPS_OFF = ["cap", "lid", "frame", "bins", "base", "cap"]                      # the same backward (its Amendment 3)
SENSORS = {"vacuum_ok": "vacuum", "tray_seated": "tray_switch"}                 # any other read of the Pi's own is the camera
CHOICES = {"jam": ["pushed_in", "taken_out"], "loose_card": ["looked"], "fault": ["fault_cleared"],
           "cover_open": ["nothing_moved", "cards_touched"], "retrieved_tray_not_empty": ["took_all", "put_back"],
           "reject_tray_not_empty": ["took_all", "put_back"], "add_column": [], "take_column_off": [], "tray_open": [],
           "suspect_pocket": ["pocket_is_right", "reverify"]}


class Broken(Exception):
    """The software failed while an answer moved the machine: its thread must end, and the next start goes by the journal."""


# ---- the items (ICD-04 2b): any thread, with a connection of its own -------------------------------------------------------

def address(pocket: int) -> dict:
    """ICD-01 section 2's integers of a position."""
    rest = (pocket - 1) % wall.POSITIONS_PER_COLUMN
    return {"pocket_id": pocket, "column": (pocket - 1) // wall.POSITIONS_PER_COLUMN, "k": rest % wall.POCKET_COLS,
            "level": wall.level_of(pocket), "row": rest // wall.POCKET_COLS % wall.ROWS}


def _cover(where: dict) -> dict:
    """ADR-0018: the top level is reached through the lid, the bottom one through the back cover. A dropped card (no level) is
    looked for through the back cover: both levels' pocket walls and the trough are in reach from there (T-0497)."""
    return {"kind": "lid" if where.get("level") == 1 else "back", "column": where["column"]}


def _item(kind: str, key: str, opened_at: str, detail: dict, job_id=None, where: dict | None = None) -> dict:
    """`key`: a time or a row's number that only this occurrence has."""
    return {"id": f"{kind}-{re.sub(r'[^0-9]', '', key.removesuffix('+00:00'))}", "kind": kind, "opened_at": opened_at,
            **({"job_id": job_id} if job_id else {}), **({"where": where, "cover": _cover(where)} if where else {}),
            "choices": CHOICES[kind], "detail": {k: v for k, v in detail.items() if v is not None}}


def _card_held(m: Machine, db) -> bool:
    try:
        return bool(m.twin.vacuum_ok())
    except motion.LinkError:                                     # not known: the pump was left on, unless the firmware stopped
        return m.fault not in ("stopped", "shutdown") and db.execute(
            "SELECT 1 FROM service_inflight WHERE phase IN ('picking', 'carrying')").fetchone() is not None


def _tray_names(m: Machine) -> dict[int, str]:
    return dict(zip((m.input, m.output, m.reject), jobs.TRAY_NAMES))


def _check_first(db) -> int | None:
    """How many doubted pockets of the wall still list cards. A card in a person's hand may be one of those (a pair came up and the
    service knew of one, T-0421): fed in before the check it is filed as a new card, and the old one is listed missing (T-0431)."""
    return db.execute(
        "SELECT COUNT(*) FROM pocket_state s JOIN pocket k USING (pocket_id) WHERE s.state = 'suspect' AND k.role IN ('storage', 'scratch') "
        "AND EXISTS (SELECT 1 FROM placement p WHERE p.pocket_id = s.pocket_id)").fetchone()[0] or None


def _prompt(m: Machine, db, p: dict) -> dict:
    where = None
    if p["kind"] == "jam" and p["at_pocket"]:
        where = address(p["at_pocket"])
    elif p["kind"] == "loose_card" and p["over"]:
        where = {"column": address(p["over"])["column"], "near": True}
    trays = _tray_names(m)
    detail = {"card": p["card"]}
    if p["kind"] == "loose_card":                                # where it was going: most likely it lies there (T-0364)
        detail |= {"tray": trays.get(p["to"]), "check_first": _check_first(db)}
    if p["kind"] == "fault":
        detail = {"cause": p["cause"], "card_held": _card_held(m, db),
                  "sensor": p["sensor"] and SENSORS.get(p["sensor"], "camera"), "message": p["message"]}
    if p["kind"] == "tray_open":                                 # by the tray's name: no pocket and no cover to look under
        detail = {"tray": trays[p["over"]], "holding_card": True}
    return _item(p["kind"], p["key"], p["opened_at"], detail, p["job_id"], where)


def _missing_columns(db) -> dict | None:
    """One item for all of them. Its key is the last column's row: columns go from the end of the wall and come back from
    the tower's side, so that one is absent as long as any is."""
    absent = sorted(c for c, s in wall.states(db).items() if s == "absent")
    if not absent:
        return None
    seq, since = db.execute(
        "SELECT seq, ts FROM column_log WHERE column_no = ? AND seq > (SELECT COALESCE(MAX(seq), 0) FROM column_log "
        "WHERE column_no = ? AND event != 'absent') ORDER BY seq LIMIT 1", (absent[-1], absent[-1])).fetchone()
    ask = wall.ask_which(db)
    cards = db.execute("SELECT COUNT(*) FROM placement p JOIN pocket k USING (pocket_id) JOIN column_state c USING (column_no) "
                       "WHERE c.state = 'absent'").fetchone()[0]
    return {"id": f"column_missing-{seq}", "kind": "column_missing", "opened_at": since,
            "choices": ["put_back", "gone", *(["taken"] if ask else [])],
            "detail": {"absent": absent, "cards": cards, "ask_which": ask}}


def _suspects(m: Machine, db, but: int | None) -> list[dict]:
    rows = db.execute(
        "SELECT s.pocket_id, s.cause, c.seq, c.ts, c.job_id, k.role IN ('storage', 'scratch'), (SELECT COUNT(*) FROM placement p WHERE p.pocket_id = s.pocket_id) "
        "FROM pocket_state s JOIN pocket_check_log c ON c.seq = (SELECT MAX(seq) FROM pocket_check_log WHERE pocket_id = s.pocket_id) "
        "JOIN pocket k ON k.pocket_id = s.pocket_id WHERE s.state = 'suspect' ORDER BY s.pocket_id").fetchall()
    trays, first = _tray_names(m), _check_first(db)
    return [{**_item("suspect_pocket", str(seq), since, {"cause": cause, "cards": cards, **(
                         {"reverify_seconds": cards * REVERIFY_S_PER_CARD} if in_wall else {"tray": trays.get(pocket), "check_first": first})},
                     job_id, address(pocket)), **({} if in_wall else {"choices": ON_A_TRAY})}
            for pocket, cause, seq, since, job_id, in_wall, cards in rows if pocket != but]


def _asked(m: Machine) -> dict[str, int]:
    """The kinds that ask what a person took from a tray, and the tray."""
    return {"retrieved_tray_not_empty": m.output, "reject_tray_not_empty": m.reject}


def items(m: Machine, db) -> list[dict]:
    """The open items, what the machine waits for first. `db` is the caller's own connection. Changes nothing.

    A pocket with a jam open is not listed as suspect beside it: it is one thing for a person to do, and the jam's answer
    settles the pocket or leaves it suspect, which is listed then: a tray, once the check that follows is over (T-0364)."""
    prompt, cover, parked = m.prompt, m.cover_item, m.parked_at if m.parked else None    # once each
    trays = [(kind, m.tray_items.get(p) or m.tray_checking.get(p)) for kind, p in _asked(m).items()]
    off = m.taking_off
    job = db.execute("SELECT job_id FROM service_job WHERE ended_at IS NULL").fetchone()
    job_id = job and job[0]
    out = []
    if prompt:
        out.append(_prompt(m, db, prompt))
    if cover:
        out.append(_item("cover_open", cover["asked_at"], cover["asked_at"], {"opened_at": cover["opened_at"]}, job_id))
    for kind, tray in trays:
        if tray:
            out.append(_item(kind, tray["opened_at"], tray["opened_at"], {"cards_estimate": tray["cards_estimate"], "job_id": tray["job_id"]}))
    if parked:
        out.append(_item("add_column", parked, parked, {"steps": STEPS}, job_id) if off is None else
                   _item("take_column_off", parked, parked, {"column": off, "steps": STEPS_OFF}, job_id))
    missing = _missing_columns(db)
    if missing and (off is None or not missing["detail"]["ask_which"]):          # else the job is finding that out (T-0361)
        out.append(missing)
    return out + _suspects(m, db, prompt["at_pocket"] if prompt and prompt["kind"] == "jam" else m.freed)


def find(m: Machine, db, item_id: str) -> dict | None:
    return next((i for i in items(m, db) if i["id"] == item_id), None)


# ---- an answer (`POST /attention/{id}`) ----------------------------------------------------------------------------------------

def parse(body: bytes) -> dict:
    """An `Answer`. Raises `Refused("invalid")`."""
    try:
        asked = json.loads(body)
    except (ValueError, RecursionError):
        raise Refused("invalid", "The request is not JSON.") from None
    if not isinstance(asked, dict) or not isinstance(asked.get("choice"), str):
        raise Refused("invalid", "The answer must name a `choice`.")
    return {"choice": asked["choice"], "column": asked.get("column")}


def look(m: Machine, db, item_id: str, asked: dict, started_up: bool) -> dict:
    """The open item, if this answer can be taken now. Raises `Refused`. Reads only: any thread."""
    item = find(m, db, item_id)
    if item is None:
        raise Refused("not_found", "That question is no longer open.")
    kind, choice = item["kind"], asked["choice"]
    if choice not in item["choices"]:
        raise Refused("invalid", f"`choice` must be one of: {', '.join(item['choices'])}." if item["choices"] else
                      "This one is not answered here: it closes by itself when the work is done.")
    if choice == "taken" and (type(asked["column"]) is not int or asked["column"] not in item["detail"]["ask_which"]):
        raise Refused("invalid", f"`column` must be one of: {', '.join(map(str, item['detail']['ask_which']))}.")
    if choice == "reverify":
        why = jobs.refusal(m, db, _check(item), started_up)
        if why:
            raise why
        return item
    if kind == "suspect_pocket" or (kind in _asked(m) and choice == "put_back"):
        return item
    cause = item["detail"].get("cause")
    if m.stopping and kind != "column_missing" and cause != "stopped":          # pressed, and not settled into the fault yet
        raise _stopped()
    if m.covers()["closed"] is False and cause != "cancelled":
        raise Refused("cover_open", "A cover, a column joint or the end cap is still open.")
    if choice == "took_all":
        if m.state == "FAULT":
            raise Refused("machine_fault", "The machine has stopped and needs a person first.", cause=m.fault)
        if m.state in ("JAMMED", "LOOSE", "COVER", "TRAY_HELD"):
            raise Refused("needs_attention", "Answer what the machine is waiting for first.")
        if m.parked:
            raise Refused("wall_changing", "Finish changing the wall first.")
        if not jobs._seated(m, _asked(m)[kind]):
            name = kind.partition("_")[0]
            raise Refused("tray_open", f"Shut the {name} tray.", tray=name)
    if kind == "jam":                                            # a tray they had out to reach the card: nothing to touch yet
        name = dict(zip((m.input, m.output, m.reject), jobs.TRAY_NAMES)).get(item["where"]["pocket_id"])
        if name and not jobs._seated(m, item["where"]["pocket_id"]):
            raise Refused("tray_open", f"Shut the {name} tray.", tray=name)
    if choice == "taken":                                        # a check of what shifted follows at once, or nothing is written
        why = jobs.refusal(m, db, {"kind": "check_columns"}, started_up)
        if why:
            raise why
    return item


def _check(item: dict) -> dict:
    return {"kind": "reverify", "pocket": item["where"]["pocket_id"]}


def _stopped() -> Refused:
    return Refused("machine_fault", "Stop now was pressed. Say first when it is safe to go on.", cause="stopped")


def carry_out(m: Machine, runner: jobs.Jobs, item_id: str, asked: dict, stops: int) -> None:
    """On the machine's thread: the answer, decided again and done. `stops`: `m.stops` as the request came in. Raises
    `Refused` if it can no longer be taken; how the machine then fares is in its state, not raised."""
    item = look(m, m.db, item_id, asked, True)
    kind, choice = item["kind"], asked["choice"]
    if m.stops != stops and choice not in ("put_back", "gone"):
        raise _stopped()
    try:
        if choice == "reverify":                                 # begun after this answer; the item closes at the pocket's floor
            runner.start(_check(item), True)
        elif kind == "jam":
            m.jam_cleared("top" if choice == "pushed_in" else "out")
        elif kind == "loose_card":
            m.loose_resolved()
        elif kind == "fault":
            m.fault_cleared(stops)
        elif kind == "cover_open":
            m.cover_answered(choice)
        elif kind in _asked(m):
            m.tray_answered(choice, _asked(m)[kind])
        elif kind == "column_missing":
            if m.column_answer(choice, asked["column"], check=False) and choice == "taken":
                runner.start({"kind": "check_columns"}, True)
    except Stop as stop:                                         # refused after all (a cover lifted this moment), or a jam or a
        if stop.kind == "stopped":                               # loose card on the way: the list has it
            raise _stopped() from None
        if stop.kind == "cover_open" and find(m, m.db, item_id):
            raise Refused("cover_open", "A cover, a column joint or the end cap is still open.") from None
    except asyncio.CancelledError:                               # as in `jobs.Jobs.step`: the state says `FAULT` (`cancelled`)
        log.warning("a machine command was cancelled")
    except Refused:
        raise
    except Exception as err:
        log.exception("answering %s failed", item_id)
        if m.state not in jobs.AT_REST:
            raise Broken(f"{type(err).__name__} in {m.state}") from err


# ---- what a person says about a pocket --------------------------------------------------------------------------------------------

_SAID = "INSERT INTO pocket_check_log (ts, pocket_id, event, cause) VALUES (?, ?, ?, 'user')"


def pocket_is_right(db, item: dict) -> None:
    """`db`: `catalog_file.writing`. Nothing if the doubt the person answered is not the pocket's latest word any more."""
    pocket, seq = item["where"]["pocket_id"], int(item["id"].rpartition("-")[2])
    if db.execute("SELECT MAX(seq) FROM pocket_check_log WHERE pocket_id = ?", (pocket,)).fetchone()[0] == seq:
        db.execute(_SAID, (now(), pocket, "verified"))


def doubt(db, pocket: int) -> None:
    """`POST /pockets/{pocket_id}/suspect`. `db`: `catalog_file.writing`. Raises `Refused`. A pocket already doubted keeps its
    first reason (ICD-05 3.6)."""
    row = db.execute("SELECT k.role, w.state FROM pocket k LEFT JOIN column_state w USING (column_no) WHERE pocket_id = ?", (pocket,)).fetchone()
    if row is None or row[1] == "gone":
        raise Refused("not_found", "There is no such pocket.")
    if row[0] != "storage":
        raise Refused("invalid", "Only a storage pocket can be marked: the catalog does not vouch for the others.")
    last = db.execute("SELECT event FROM pocket_check_log WHERE pocket_id = ? ORDER BY seq DESC LIMIT 1", (pocket,)).fetchone()
    if last is None or last[0] != "suspect":
        db.execute(_SAID, (now(), pocket, "suspect"))


def pocket_row(db, pocket: int) -> dict:
    """ICD-04 `PocketRow`."""
    role, state, cause, count = db.execute(
        "SELECT k.role, s.state, s.cause, (SELECT COUNT(*) FROM placement p WHERE p.pocket_id = k.pocket_id) "
        "FROM pocket k JOIN pocket_state s USING (pocket_id) WHERE k.pocket_id = ?", (pocket,)).fetchone()
    return {**address(pocket), "role": role, "count": count, "state": state, **({"cause": cause} if state == "suspect" else {})}
