"""Which cards a retrieval takes, the next move, and how long it takes (ICD-04 sections 2.1 and 2d; T-0360).

**One planner, two users.** `next_move` looks at a picture of the wall and gives one move. The estimate applies it to the
picture, again and again, and prices every move; the job (`jobs._retrieve`) hands it to the machine and takes a new picture
from the catalog. So the estimate is the job as it would go if nothing went wrong, and the job never follows a list made before
its last move (STATE_MACHINE.md section 8, T-0174).

**The rules** are finding T-0062's (`software/planner_sim/decks.py`):

- *Which copy*: the easiest to reach, then swaps between two copies of a card while they save moves: two wanted cards in one
  pocket share a dig.
- *A card in the way moves once and stays there* (`lanes/app/RECORD.md` decision 3): to the shortest storage pocket, on the same
  level if one has room, that holds no card still wanted; not to the pockets kept for returned decks. Only when there is no
  such pocket does it go to scratch, and from there to the first storage pocket that no longer holds a wanted card.
- *Which pocket next*: the one with the fewest cards to move before its last wanted card is out.

**A card nobody asked for** (a double) goes back to storage, in the job that put it on the retrieved tray or, when that job ended
first, in the next retrieval (`_unasked`; T-0402).

Reads the catalog and nothing else: no machine, any thread.
"""
from __future__ import annotations

import json
from typing import NamedTuple

import motion  # noqa: F401  puts the twin's folder on the path, where `params` and `movetime` are
import movetime  # noqa: E402
import params as P  # noqa: E402
import pickplace
import wall
from decklist import key

KEEP_FOR_RETURNS = 2       # pockets filled last (lanes/app/RECORD.md decision 3: two are kept for decks that come back)
IN_REACH = ("storage", "scratch")
WHY = ("not_retrievable", "not_connected", "checked_out", "missing")        # ICD-04 `Unavailable.reason`, the soonest mended first
TRAYS = ("input", "output", "reject")


class Move(NamedTuple):
    src: int
    dst: int
    reason: str                                                  # `move_log.reason`: deliver, dig, restore


class Card(NamedTuple):
    printing: str | None
    name: str
    sure: bool                                                   # the printing is known, not a best guess


class Picture:
    """The wall as the catalog has it at one moment. `apply` moves a card in it."""

    def __init__(self, db):
        self.role, self.capacity, self.state, self.stacks = {}, {}, {}, {}
        for pocket, role, capacity, state in db.execute(
                "SELECT k.pocket_id, k.role, k.capacity, s.state FROM pocket k JOIN pocket_state s USING (pocket_id) ORDER BY k.pocket_id"):
            self.role[pocket], self.capacity[pocket], self.state[pocket], self.stacks[pocket] = role, capacity, state, []
        self.where = {}
        for card, pocket in db.execute("SELECT card_id, pocket_id FROM placement ORDER BY pocket_id, position"):
            self.stacks[pocket].append(card)
            self.where[card] = pocket
        self.output = next(p for p, role in self.role.items() if role == "output")
        self.scratch = [p for p, role in self.role.items() if role == "scratch" and self.state[p] == "ok"]
        storage = [p for p, role in self.role.items() if role == "storage" and self.state[p] != "absent"]
        self.kept = set(storage[-KEEP_FOR_RETURNS:])
        self.storage = [p for p in storage if self.state[p] == "ok"]
        self.head = None                                         # over which pocket, once a move was applied
        self.level_changes = 0                                   # with an empty cup, since the track was last homed (machine.cfg `_TRACK.changes`)

    def reachable(self, card: int) -> bool:
        pocket = self.where.get(card)
        return pocket is not None and self.role[pocket] in IN_REACH and self.state[pocket] == "ok"

    def room(self, pocket: int) -> bool:
        return len(self.stacks[pocket]) < self.capacity[pocket]

    def apply(self, move: Move) -> float:
        """The move made, and what it takes, in seconds."""
        took = seconds(self, move) + self._look(move)
        card = self.stacks[move.src].pop()
        self.stacks[move.dst].append(card)
        self.where[card] = self.head = move.dst
        return took

    def _look(self, move: Move) -> float:
        """The firmware's look at the track on the way to the card, when one is due there (machine.cfg `_TRACK_LOOK`, `Twin._look`; T-0569).
        With the card on the cup it never looks, so only the way to `move.src` counts."""
        if position(move.src)[2] == _stands(self)[2]:
            return 0.0
        self.level_changes += 1
        if not P.TRACK_LOOK_EVERY or self.level_changes < P.TRACK_LOOK_EVERY:
            return 0.0
        self.level_changes = 0
        return movetime.look_s()


# ---- how long (ICD-04 `Estimate.seconds`) ------------------------------------------------------------------------------------

def position(pocket: int) -> movetime.Position:
    """ICD-01 sections 1 and 2: where the cup stands over a pocket, from its number alone."""
    column, k, row = (pocket - 1) // wall.POSITIONS_PER_COLUMN, (pocket - 1) % wall.POCKET_COLS, (pocket - 1) // wall.POCKET_COLS % wall.ROWS
    return (P.WELL_TO_FIRST_COLUMN_MM + (column * wall.POCKET_COLS + k) * P.PITCH_X_MM, P.REACH_HOME_TO_REAR_ROW_MM + row * P.PITCH_Y_MM,
            wall.level_of(pocket))


def _stands(pic: Picture) -> movetime.Position:
    """Where the head is: over a pocket, or parked in the tower."""
    return position(pic.head) if pic.head else (0.0, P.REACH_HOME_TO_REAR_ROW_MM, wall.LEVELS - 1)


def seconds(pic: Picture, move: Move) -> float:
    """One card move on the twin's clock, `movetime.card_move_s`: the speeds are `machine.cfg`'s, the waits `params.py`'s, both
    `[assumed]` until B-002, and no retry is counted. So every time an estimate gives is `[derived from assumed]`. The look at the
    track that may fall on the way is not in it: `Picture.apply` adds that, because it goes by the moves before."""
    rise = lambda p: P.TRAY_FLOOR_RISE_MM if pic.role[p] in TRAYS else 0.0
    height = lambda p: len(pic.stacks[p]) * P.CARD_THICKNESS_MM
    return movetime.card_move_s(position(move.src), position(move.dst), height(move.src), height(move.dst), start=_stands(pic),
                                src_floor_rise_mm=rise(move.src), dst_floor_rise_mm=rise(move.dst))


def home(pic: Picture) -> float:
    """A `HOME` between two cards (`Machine._owe_home`, T-0489): the seconds. The head is back in the tower, and the count to the next look
    starts again."""
    x, y, level = _stands(pic)
    pic.head, pic.level_changes = None, 0
    return movetime.home_s(x, y, levels_below_top=wall.LEVELS - 1 - level)


# ---- what is asked for, and where it is ----------------------------------------------------------------------------------------

def cards_known(db) -> dict[int, Card]:
    """Every card that has a name."""
    return {card: Card(printing, name, outcome == "exact") for card, printing, outcome, name in db.execute(
        "SELECT ci.card_id, ci.scryfall_id, ci.outcome, pr.name FROM card_identity ci JOIN printing pr USING (scryfall_id)")}


class Line(NamedTuple):
    """One wanted card: `count` copies, and what the catalog has for it."""
    name: str
    printing: str | None
    here: list[int]                                              # copies on the retrieved tray, or taken from it in this job
    bring: list[int]                                             # copies to bring out
    others: list[int]                                            # copies that could come out instead
    cannot: list[tuple[int, str]]                                # (card, why): what the list is short of, as far as copies exist
    not_owned: int


def _depth(pic: Picture, card: int) -> int:
    stack = pic.stacks[pic.where[card]]
    return len(stack) - 1 - stack.index(card)


def lines(db, pic: Picture, wanted: list[dict], here: set[int], prefer: set[int] = frozenset(), first: set[int] = frozenset()) -> list[Line]:
    """`wanted`: ICD-04's, each name once and each printing once. A printing is served before a name, which takes what is left.
    `here`: the cards that count as delivered already. `prefer`: the copies chosen before, kept while each can still be had,
    so that a job does not change its mind in the middle of a dig. `first`: which of `here` count before the others."""
    known, away = cards_known(db), {c for c, in db.execute("SELECT card_id FROM checkout")}
    lost = {c for c, in db.execute("SELECT card_id FROM missing")}
    by_name, by_printing = {}, {}
    for card, about in known.items():
        by_name.setdefault(key(about.name), []).append(card)
        by_printing.setdefault(about.printing, []).append(card)

    def why_not(card: int) -> str | None:
        pocket = pic.where.get(card)
        if pocket is None:
            return "checked_out" if card in away else "missing" if card in lost else None        # None: written off
        return "not_connected" if pic.state[pocket] in ("absent", "uncalibrated") else "not_retrievable"

    used: set[int] = set()
    out: list[Line | None] = [None] * len(wanted)
    for i, want in sorted(enumerate(wanted), key=lambda x: "scryfall_id" not in x[1]):
        printing = want.get("scryfall_id")
        copies = [c for c in (by_printing.get(printing, ()) if printing else by_name.get(key(want["name"]), ())) if c not in used]
        got = sorted((c for c in copies if c in here), key=lambda c: (c not in first, c not in prefer, c))[:want["count"]]
        can = sorted((c for c in copies if c not in here and pic.reachable(c)),
                     key=lambda c: (bool(printing) and not known[c].sure, c not in prefer, _depth(pic, c), c))
        short = want["count"] - len(got)
        bring, others = can[:short], can[short:]
        rest = [(c, why) for c in copies if c not in here and c not in can and (why := why_not(c))]
        rest.sort(key=lambda x: (WHY.index(x[1]), x[0]))
        cannot = rest[:short - len(bring)]
        if printing:                                             # a copy whose printing is a guess is no swap for one that is sure
            others = [c for c in others if known[c].sure or not all(known[b].sure for b in bring)]
        used |= {*got, *bring, *(c for c, _ in cannot)}
        name = want.get("name") or (known[copies[0]].name if copies else printing)
        out[i] = Line(name, printing, got, bring, others, cannot, short - len(bring) - len(cannot))
    if prefer and all(c in prefer for line in out for c in line.bring):
        return out
    return _fewer_moves(pic, out, used)


def _dig(pic: Picture, pocket: int, chosen) -> int:
    """Cards to move before the last of `chosen` in this pocket is out, those delivered on the way not counted."""
    at = [i for i, c in enumerate(pic.stacks[pocket]) if c in chosen]
    return len(pic.stacks[pocket]) - at[0] - len(at) if at else 0


def _fewer_moves(pic: Picture, found: list[Line], used: set[int]) -> list[Line]:
    """Swap a chosen copy for another of the same card while that saves moves."""
    depth = {c: i for stack in pic.stacks.values() for i, c in enumerate(stack)}
    at: dict[int, set[int]] = {}                                 # pocket -> where the chosen cards are in it
    for line in found:
        for c in line.bring:
            at.setdefault(pic.where[c], set()).add(depth[c])

    def dig(pocket: int, places: set[int]) -> int:
        return len(pic.stacks[pocket]) - min(places) - len(places) if places else 0

    def saves(a: int, b: int) -> int:
        pa, pb = pic.where[a], pic.where[b]
        less = at[pa] - {depth[a]}
        if pa == pb:
            return dig(pa, at[pa]) - dig(pa, less | {depth[b]})
        more = at.get(pb, set())
        return dig(pa, at[pa]) - dig(pa, less) + dig(pb, more) - dig(pb, more | {depth[b]})

    better = True
    while better:                                                # each swap saves a move at least, so it ends
        better = False
        for line in found:
            others = [c for c in line.others if c not in used]
            for i, a in enumerate(line.bring):
                if not others or dig(pic.where[a], at[pic.where[a]]) == 0:
                    continue
                b = max(others, key=lambda c: (saves(a, c), -c))
                if saves(a, b) > 0:
                    at[pic.where[a]].discard(depth[a])
                    at.setdefault(pic.where[b], set()).add(depth[b])
                    line.bring[i] = b
                    used.discard(a)
                    used.add(b)
                    others[others.index(b)] = a
                    line.others.append(a)
                    better = True
    return found


# ---- the next move ---------------------------------------------------------------------------------------------------------------

def _aside(pic: Picture, src: int, chosen: set[int], from_scratch: bool = False) -> int | None:
    """Where a card in the way goes. None: nowhere."""
    level = wall.level_of(src)
    free = [p for p in pic.storage if p != src and pic.room(p)]
    clear = [p for p in free if chosen.isdisjoint(pic.stacks[p])]
    best = lambda pockets: min(pockets, default=None, key=lambda p: (
        wall.level_of(p) != level, len(pic.stacks[p]), abs(position(p)[0] - position(src)[0]), p))
    to = best([p for p in clear if p not in pic.kept])
    if to is not None:
        return to
    if from_scratch:                                             # it can wait there while the job goes on
        return None if chosen else best(clear)
    return best([p for p in pic.scratch if p != src and pic.room(p)]) or best(clear) or best(free)


def next_move(pic: Picture, chosen: set[int], extra: set[int] = frozenset()) -> Move | None:
    """The next move of a retrieval, or None when there is none left to make. `chosen`: the copies still to bring out.
    `extra`: cards on the retrieved tray that a job put there and nobody asked for (a double)."""
    tray = pic.stacks[pic.output]
    if pic.state[pic.output] != "ok":                            # doubted: nothing goes to it or from it
        chosen, extra = set(), set()
    if extra and not extra.isdisjoint(tray):
        if tray[-1] in extra:
            to = _aside(pic, pic.output, chosen)
        else:                                                    # cards that belong there lie on it: aside, then back
            above = next(i for i, c in enumerate(reversed(tray)) if c in extra)
            fits = above <= sum(pic.capacity[p] - len(pic.stacks[p]) for p in pic.scratch)      # else they would go to and fro for ever
            to = next((p for p in pic.scratch if pic.room(p)), None) if fits else None
        if to is not None:
            return Move(pic.output, to, "restore" if tray[-1] in extra else "dig")
    chosen = {c for c in chosen if pic.reachable(c)}
    tops = [pic.where[c] for c in chosen if pic.stacks[pic.where[c]][-1] == c]
    if tops and pic.room(pic.output):
        return Move(min(tops, key=lambda p: (pic.role[p] != "scratch", wall.level_of(p) != wall.level_of(pic.output), p)), pic.output, "deliver")
    for pocket in pic.scratch:                                   # what a dig left there, or a job before this one
        if pic.stacks[pocket] and (to := _aside(pic, pocket, chosen, from_scratch=True)) is not None:
            return Move(pocket, to, "restore")
    if pic.room(pic.output):
        for pocket in sorted({pic.where[c] for c in chosen}, key=lambda p: (_dig(pic, p, chosen), p)):
            if (to := _aside(pic, pocket, chosen)) is not None:
                return Move(pocket, to, "dig")
    return None


def play(pic: Picture, chosen: set[int], extra: set[int] = frozenset(), since_home: int | None = None) -> tuple[int, float]:
    """Every move from here to the end, made in `pic`: how many, and the seconds, with each `HOME` the machine sends between them
    (`since_home`: cards moved since the last; None: one is due, as at a job's start) and each look the firmware makes on the way.
    `chosen` keeps what could not be brought."""
    moves, took, limit = 0, 0.0, 4 * (len(pic.where) + 1)
    while moves < limit and (move := next_move(pic, chosen, extra)) is not None:
        if since_home is None or since_home >= pickplace.HOME_EVERY:
            took, since_home = took + home(pic), 0
        took += pic.apply(move)
        since_home += 1
        moves += 1
        chosen -= set(pic.stacks[pic.output][-1:])
        if move.src == pic.output and move.reason == "dig":      # it stepped aside, and comes back
            chosen.add(pic.stacks[move.dst][-1])
    return moves, took


# ---- what a job before this one left on the retrieved tray (T-0402) ------------------------------------------------------------------

def brought_by(db, card: int) -> tuple[str | None] | None:
    """The job that put a card on the retrieved tray, in a tuple. A later job that only moved it aside and back found it there
    (`before`), so that one does not count. None: no log has it there."""
    return db.execute(
        "SELECT l.job_id FROM move_log l LEFT JOIN service_job j ON j.job_id = l.job_id WHERE l.card_id = ? "
        "AND l.to_pocket = (SELECT pocket_id FROM pocket WHERE role = 'output') "
        "AND NOT EXISTS (SELECT 1 FROM json_each(j.detail, '$.before') WHERE value = l.card_id) ORDER BY l.seq DESC LIMIT 1", (card,)).fetchone()


def not_its_own(db, job: str, cards: set[int], pic: Picture | None = None) -> set[int]:
    """Of `cards`, which this job put on the retrieved tray: those that its list did not want. Empty if it was no retrieval. The same
    while a person's taking is being logged, card by card (`jobs.deck_of`): one just checked out still counts as put there."""
    row = db.execute("SELECT request, detail FROM service_job WHERE job_id = ? AND kind = 'retrieve' AND detail IS NOT NULL", (job,)).fetchone()
    if row is None:
        return set()
    kept = json.loads(row[1])
    cards = cards - {*kept.get("chosen", ()), *kept["already"]}
    if not cards:
        return cards
    pic = pic or Picture(db)
    # What came after the job last wrote down its choice: a second card may be one its list was still short of.
    put = {c for c, to, kind, _ in db.execute("SELECT card_id, to_pocket, kind, MAX(seq) FROM move_log WHERE job_id = ? GROUP BY card_id", (job,))
           if to == pic.output or kind == "checkout"}
    put &= {*pic.stacks[pic.output], *(c for c, in db.execute("SELECT card_id FROM checkout WHERE out_seq > ?", (kept["since"],)))}
    before = set(kept["before"])
    found = lines(db, pic, json.loads(row[0])["wanted"], put | before, set(kept.get("chosen", ())), before)
    return cards - {c for line in found for c in line.here}


def _unasked(db, pic: Picture) -> set[int]:
    """The cards on the retrieved tray that a retrieval put there and that neither its list nor a later one wanted: the second
    card of a double, when the job ended before it was taken back. From the log and what each job kept (`service_job.detail`)."""
    tray, by = pic.stacks[pic.output], {}
    for card in tray:
        job = brought_by(db, card)
        if job and job[0] is not None:
            by.setdefault(job[0], set()).add(card)
    out: set[int] = set()
    for job, cards in by.items():
        cards = not_its_own(db, job, cards, pic)
        if not cards:
            continue
        for detail, in db.execute("SELECT detail FROM service_job WHERE seq > (SELECT seq FROM service_job WHERE job_id = ?) "
                                  "AND kind = 'retrieve' AND detail IS NOT NULL", (job,)):
            later = json.loads(detail)
            cards -= {*later.get("chosen", ()), *later["already"]}
        out |= cards
    return out


def _start(db, pic: Picture, wanted: list[dict]) -> tuple[list[Line], set[int]]:
    """A list as it stands when nothing has moved for it yet, and the cards on the retrieved tray that go back to storage first. One
    of those that this list wants counts towards it like any other card there, after those that stay in any case."""
    tray, unasked = set(pic.stacks[pic.output]), _unasked(db, pic)
    found = lines(db, pic, wanted, tray, first=tray - unasked)
    return found, unasked - {c for line in found for c in line.here}


class Standing:
    """How far a job's retrieval is, from the catalog alone. `kept`: what `begin` wrote down. `chosen`: the copies it went for."""

    def __init__(self, db, wanted: list[dict], kept: dict, chosen: set[int] = frozenset()):
        self.pic = Picture(db)
        tray, before = set(self.pic.stacks[self.pic.output]), set(kept["before"])
        since = lambda table, seq: {c for c, in db.execute(f"SELECT card_id FROM {table} WHERE {seq} > ?", (kept["since"],))}
        moved = since("move_log", "seq")
        aside = {c for c in before - tray if c in moved and self.pic.reachable(c)}     # stepped aside, or a double lifted it off: it goes back
        here = tray | aside | since("checkout", "out_seq")       # a person may empty the tray meanwhile: delivered all the same
        self.lines = lines(db, self.pic, wanted, here, chosen, before)
        self.counted = {c for line in self.lines for c in line.here}
        self.done = len(self.counted - before)
        self.extra = (tray & (moved | set(kept.get("extra", ())))) - self.counted - before
        self.bring = {c for line in self.lines for c in line.bring} | aside


def begin(db, wanted: list[dict]) -> tuple[dict, int]:
    """What no log will tell of a retrieval that starts now (`service_job.detail`), and how many cards it is to bring."""
    pic = Picture(db)
    found, extra = _start(db, pic, wanted)
    return ({"since": db.execute("SELECT COALESCE(MAX(seq), 0) FROM move_log").fetchone()[0],
             "before": [c for c in pic.stacks[pic.output] if c not in extra], "extra": sorted(extra),
             "already": [c for line in found for c in line.here]}, sum(len(line.bring) for line in found))


def estimate(db, wanted: list[dict], check_s_per_card: float) -> dict:
    """ICD-04 `Estimate`. `check_s_per_card`: what a check of a doubted pocket takes for each card in it."""
    pic = Picture(db)
    known = cards_known(db)
    found, extra = _start(db, pic, wanted)
    unavailable: dict[tuple, dict] = {}
    pockets: dict[tuple, set[int]] = {}
    for line in found:
        for card, why in line.cannot:
            at = (known[card].printing, why)
            row = unavailable.setdefault(at, {"scryfall_id": at[0], "name": known[card].name, "count": 0, "reason": why})
            row["count"] += 1
            if why == "not_retrievable" and pic.role[pic.where[card]] in IN_REACH:
                pockets.setdefault(at, set()).add(pic.where[card])
    for at, doubted in pockets.items():
        unavailable[at]["check_seconds"] = check_s_per_card * sum(len(pic.stacks[p]) for p in doubted)
    bring = {c for line in found for c in line.bring}
    left = set(bring)
    moves, took = play(pic, left, extra)
    return {"cards": len(bring), "moves": moves, "seconds": round(took), "unavailable": list(unavailable.values()),
            "not_owned": [{"name": line.name, "count": line.not_owned} for line in found if line.not_owned],
            "already_on_tray": [{"card_id": c, "scryfall_id": known[c].printing} for line in found for c in line.here]}
