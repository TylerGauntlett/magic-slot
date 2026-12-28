"""Deck pulls with copy choice and station visits, on the enclosed MVP wall, priced by the twin's clock (T-0062).

`sim.py` (T-0019) counts card moves on a wall of anonymous pockets where every card is unique. This module adds what
a real deck pull has to deal with:

  * **copies**: a collection holds several copies of many cards (dozens of each basic land), and a decklist names
    cards, not copies. The planner chooses which copy of each name to take. A card identified by name only, with its
    printing unknown (about half of all cards, finding T-0073), is a copy like any other: decks ask for names.
  * **where pockets are**: the 29 storage pockets, two scratch pockets, the trays and the photo station of the twin's
    enclosed layout (`simulation/twin/params.py`), each with its level and its place along the track and the beam.
  * **time**: every card move is priced by `simulation/twin/movetime.py: card_move_s` from where the head is, the two
    pockets and their stack heights (imported, not copied: finding T-0082). The flat 6, 12 and 20 s are gone.
  * **station visits** (ADR-0013): with `verify=True` every delivered card is carried by way of the photo station and
    photographed before it goes onto the retrieved tray, so a wrong card never reaches the deck.

Digging: `relocate` (T-0019's recommendation) moves a card in the way once, onto the shortest storage pocket of the
same level that holds no card still wanted; `restore` parks it on a scratch pocket and puts it back. Scratch roles
are a parameter: one on each level (`ENCLOSED_ROLES`, the machine) or both on the top level (as it was before T-0196).

Filing (intake from the feed tray, by way of the station): `top-first` puts a card on the shortest top-level storage
pocket while one is under FILL_LINE, else on the shortest pocket anywhere (T-0090: 100 cards in 30 min only when the
top level fills first); `balanced` is the shortest pocket anywhere; `returns` sends returned deck cards to
RETURN_POCKETS pockets kept for them (T-0019).

Models ordering and travel only: no failed picks, exact touches, no `TOUCH EXPECT=` (the service does not send it).
"""
from __future__ import annotations

import random
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "simulation" / "twin"))
import movetime as M   # noqa: E402  the twin's clock (T-0082)
import params as P     # noqa: E402
import twin as T       # noqa: E402

DECKS = Path(__file__).resolve().parent / "decks"
FILL_LINE = 90          # [assumed] cards a top-level pocket takes before filing spills to the bottom level
RETURN_POCKETS = 2      # [assumed] T-0019: pockets kept for returned decks

# One scratch pocket on each level (2, 8) is the machine since T-0196; both on the top level (8, 9) is what it had before,
# kept so that DECKS.md's comparison can still be run
ROLES_SCRATCH_EACH_LEVEL = dict(P.ENCLOSED_ROLES)
ROLES_SCRATCH_ON_TOP = {**{k: v for k, v in P.ENCLOSED_ROLES.items() if v != "scratch"}, 8: "scratch", 9: "scratch"}

# A realistic collection [assumed]: no measured collection was available to this task. Copies per name, by the share
# of names: most cards are single, a sizeable minority come as playsets; basic lands in bulk.
COPIES = ((1, 0.55), (2, 0.20), (3, 0.10), (4, 0.15))       # [assumed] for every name that is not a basic land
BASICS = {"Plains": 70, "Island": 70, "Swamp": 70, "Mountain": 70, "Forest": 70}   # [assumed] 350 basics, 14 % of 2,465
SHARE = 0.85            # the planning fill (digest: about 2,465 cards in 29 pockets)


def load_deck(path: Path) -> Counter:
    """A decklist file: `count name` per line, `#` comments. Returns {name: count}."""
    deck: Counter = Counter()
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            n, name = line.split(" ", 1)
            deck[name] += int(n)
    return deck


def real_decks() -> dict[str, Counter]:
    return {p.stem: load_deck(p) for p in sorted(DECKS.glob("*.txt"))}


def collection(decks: dict[str, Counter], total: int, seed: int = 0) -> list[str]:
    """A collection of `total` cards, as names, that holds every deck in `decks` (each on its own) with spare copies:
    every deck name with copies drawn from COPIES (at least what any one deck needs), BASICS, and filler names."""
    rng = random.Random(seed)
    names, need = [], Counter()
    for deck in decks.values():
        for name, n in deck.items():
            need[name] = max(need[name], n)

    def copies() -> int:
        r, acc = rng.random(), 0.0
        for k, share in COPIES:
            acc += share
            if r < acc:
                return k
        return COPIES[-1][0]

    for name in sorted(need):
        k = BASICS[name] if name in BASICS else max(copies(), need[name])
        names += [name] * max(k, need[name])
    for name, k in BASICS.items():
        if name not in need:
            names += [name] * k
    i = 0
    while len(names) < total:
        names += [f"other-{i}"] * min(copies(), total - len(names))
        i += 1
    if len(names) > total:
        raise ValueError(f"the decks and basics alone are {len(names)} cards, more than {total}")
    rng.shuffle(names)
    return names


@dataclass
class Spot:
    pid: int
    role: str
    level: int
    pos: tuple[float, float, int]       # motion frame (x_mm, y_mm, level), as movetime takes it
    rise: float                         # a tray's floor stands this much above a storage floor
    stack: list[tuple[int, str]] = field(default_factory=list)   # (uid, name), bottom first


class DeckWall:
    """The enclosed wall as stacks at places, with a head and a clock: the MVP, or `wall` (2 to 4 columns, T-0177)."""

    def __init__(self, roles: dict[int, str] | None = None, depth: int = P.POCKET_CAPACITY, wall: P.Wall | None = None):
        layout = P.Layout("planner", roles or ROLES_SCRATCH_EACH_LEVEL, P.STATION_POCKETS, P.TRAY_POCKETS)
        wall = wall or P.MVP_WALL
        self.depth = depth
        self.spots: dict[int, Spot] = {}
        for p in T.default_pockets(layout=layout, wall=wall):
            x, y, _ = p.xyz
            self.spots[p.pocket_id] = Spot(p.pocket_id, p.role, p.level, (x, y, p.level),
                                           P.TRAY_FLOOR_RISE_MM if p.tray else 0.0)
        col, row, level = wall.position(wall.layout(layout).station[0])    # ICD-01 section 2, numbered by column (T-0177)
        self.station = (P.WELL_TO_FIRST_COLUMN_MM + col * P.PITCH_X_MM, P.REACH_HOME_TO_REAR_ROW_MM + row * P.PITCH_Y_MM, level)
        self.storage = [s.pid for s in self.spots.values() if s.role == "storage"]
        self.scratch = [s.pid for s in self.spots.values() if s.role == "scratch"]
        role = {s.role: s.pid for s in self.spots.values() if s.role in ("input", "output", "reject")}
        self.feed, self.out = role["input"], role["output"]
        self.top = P.BLOCKS_HIGH - 1
        self.returns = sorted(self.storage, key=lambda p: (self.spots[p].level != self.top, -p))[:RETURN_POCKETS]
        self.head: tuple[float, float, int] = (0.0, P.REACH_HOME_TO_REAR_ROW_MM, self.top)   # parked in the well
        self.clock_s = 0.0
        self.moves = 0
        self.level_changes = 0
        self.photos = 0
        self.where: dict[int, int] = {}
        self.next_uid = 0

    # ---- one card move, priced -------------------------------------------------------------------------------
    def move(self, src: int, dst: int, *, station: bool = False) -> None:
        a, b = self.spots[src], self.spots[dst]
        if len(b.stack) >= (self.depth if b.role in ("storage", "scratch") else 10 ** 6):
            raise RuntimeError(f"pocket {dst} is full")
        self.clock_s += M.card_move_s(a.pos, b.pos, len(a.stack) * P.CARD_THICKNESS_MM, len(b.stack) * P.CARD_THICKNESS_MM,
                                      start=self.head, station=self.station if station else None,
                                      src_floor_rise_mm=a.rise, dst_floor_rise_mm=b.rise)
        hops = [self.head, a.pos] + ([self.station] if station else []) + [b.pos]
        self.level_changes += sum(1 for u, v in zip(hops, hops[1:]) if u[2] != v[2])
        self.photos += station
        card = a.stack.pop()
        b.stack.append(card)
        self.where[card[0]] = dst
        self.head = b.pos
        self.moves += 1

    # ---- filing ------------------------------------------------------------------------------------------------
    def _room(self, pid: int) -> bool:
        return len(self.spots[pid].stack) < self.depth

    def filing_pocket(self, placement: str, is_return: bool = False) -> int:
        def shortest(pids):
            pids = [p for p in pids if self._room(p)]
            return min(pids, key=lambda p: (len(self.spots[p].stack), p)) if pids else None
        new = [p for p in self.storage if p not in self.returns] if placement == "returns" else self.storage
        if placement == "returns" and is_return:
            choice = shortest(self.returns)
        elif placement in ("top-first", "returns"):
            top = [p for p in new if self.spots[p].level == self.top and len(self.spots[p].stack) < FILL_LINE]
            choice = shortest(top) or shortest(new)
        elif placement == "balanced":
            choice = shortest(new)
        else:
            raise ValueError(f"unknown placement {placement!r}")
        choice = choice or shortest(self.storage)
        if choice is None:
            raise RuntimeError("wall is full")
        return choice

    def load(self, names: list[str], placement: str) -> None:
        """Put cards straight into the wall as filing would have, without time: the starting state of an experiment."""
        for name in names:
            pid = self.filing_pocket(placement)
            self.spots[pid].stack.append((self.next_uid, name))
            self.where[self.next_uid] = pid
            self.next_uid += 1

    def file(self, names: list[str], placement: str, is_return: bool = False) -> None:
        """File cards from the feed tray, each by way of the photo station (ADR-0013), timed."""
        for name in names:
            self.spots[self.feed].stack.append((self.next_uid, name))
            self.next_uid += 1
        while self.spots[self.feed].stack:
            self.move(self.feed, self.filing_pocket(placement, is_return), station=True)

    def names(self) -> Counter:
        return Counter(n for s in self.spots.values() if s.role in ("storage", "scratch") for _, n in s.stack)

    # ---- choosing copies ---------------------------------------------------------------------------------------
    def dig_cost(self, chosen: set[int]) -> int:
        """Cards that are not chosen and lie above the deepest chosen card of their pocket: what has to be moved."""
        cost = 0
        for pid in {self.where[u] for u in chosen}:
            stack = self.spots[pid].stack
            deepest = next(i for i, (u, _) in enumerate(stack) if u in chosen)
            cost += sum(1 for u, _ in stack[deepest:] if u not in chosen)
        return cost

    def choose(self, deck: Counter, how: str = "best", seed: int = 0) -> set[int]:
        """Which copies to take. "first": the copy filed first (what a catalog lookup with no planner returns);
        "random": any copy; "best": the shallowest copies, then single swaps between a chosen and an unchosen copy
        of the same name while they lower `dig_cost` (two wanted cards in one pocket share a dig)."""
        copies: dict[str, list[int]] = {}
        for s in self.spots.values():
            if s.role == "storage":
                for u, n in s.stack:
                    if n in deck:
                        copies.setdefault(n, []).append(u)
        short = {n: k - len(copies.get(n, [])) for n, k in deck.items() if len(copies.get(n, [])) < k}
        if short:
            raise KeyError(f"the wall lacks {short}")
        if how == "first":
            return {u for n, k in deck.items() for u in sorted(copies[n])[:k]}
        if how == "random":
            rng = random.Random(seed)
            return {u for n, k in deck.items() for u in rng.sample(copies[n], k)}

        def above(u):
            stack = self.spots[self.where[u]].stack
            return len(stack) - 1 - next(i for i, (v, _) in enumerate(stack) if v == u)
        chosen = {u for n, k in deck.items() for u in sorted(copies[n], key=lambda u: (above(u), u))[:k]}
        best = self.dig_cost(chosen)
        for _ in range(20):
            improved = False
            for n, us in sorted(copies.items()):
                if len(us) == deck[n]:
                    continue
                for a in sorted(u for u in us if u in chosen):
                    for b in sorted(u for u in us if u not in chosen):
                        trial = (chosen - {a}) | {b}
                        c = self.dig_cost(trial)
                        if c < best:
                            chosen, best, improved = trial, c, True
                            break
            if not improved:
                break
        return chosen

    # ---- retrieving --------------------------------------------------------------------------------------------
    def _relocation(self, src: int, remaining: set[int]) -> int | None:
        """Shortest storage pocket on the source's level with room and no wanted card; else on any level. Never a
        returns pocket: those are kept for the deck when it comes back."""
        blocked = {self.where[u] for u in remaining} | {src} | set(self.returns)   # the returns pockets stay free for the deck
        open_ = [p for p in self.storage if p not in blocked and self._room(p)]
        if not open_:
            return None
        lv = self.spots[src].level
        return min(open_, key=lambda p: (self.spots[p].level != lv, len(self.spots[p].stack), abs(self.spots[p].pos[0] - self.spots[src].pos[0]), p))

    def retrieve(self, chosen: set[int], dig: str = "relocate", verify: bool = False) -> None:
        """Deliver every chosen card onto the retrieved tray. Pockets cheapest first; all wanted cards of a pocket in
        one dig. With `verify`, each delivered card goes by way of the photo station."""
        remaining = set(chosen)
        while remaining:
            def cost(pid):
                stack = self.spots[pid].stack
                deepest = next(i for i, (u, _) in enumerate(stack) if u in remaining)
                return sum(1 for u, _ in stack[deepest:] if u not in remaining)
            src = min({self.where[u] for u in remaining}, key=lambda p: (cost(p), p))
            parked: list[int] = []
            while any(u in remaining for u, _ in self.spots[src].stack):
                u = self.spots[src].stack[-1][0]
                if u in remaining:
                    self.move(src, self.out, station=verify)
                    remaining.discard(u)
                    continue
                dest = self._relocation(src, remaining) if dig == "relocate" else None
                if dest is None:
                    lv = self.spots[src].level
                    dest = min(self.scratch, key=lambda s: (self.spots[s].level != lv, len(self.spots[s].stack), s))
                    parked.append(dest)
                self.move(src, dest)
            for s in reversed(parked):
                self.move(s, src)

    def return_deck(self, placement: str) -> list[str]:
        """Take the retrieved pile back to the feed tray (by hand: no time) and file it again."""
        names = [n for _, n in self.spots[self.out].stack]
        self.spots[self.out].stack.clear()
        self.file(names, placement, is_return=True)
        return names


def make_wall(names: list[str], placement: str = "top-first", roles: dict[int, str] | None = None) -> DeckWall:
    wall = DeckWall(roles)
    wall.load(names, placement)
    return wall


def pull(wall: DeckWall, deck: Counter, how: str = "best", dig: str = "relocate", verify: bool = False, seed: int = 0) -> dict:
    """One timed deck pull on `wall` (changed in place). Returns moves, seconds, level changes, photos and the dig cost."""
    chosen = wall.choose(deck, how, seed)
    planned = wall.dig_cost(chosen)
    before = (wall.moves, wall.clock_s, wall.level_changes, wall.photos)
    wall.retrieve(chosen, dig, verify)
    got = Counter(n for _, n in wall.spots[wall.out].stack)
    assert got == deck, "the retrieved tray does not hold the deck"
    return {"moves": wall.moves - before[0], "s": wall.clock_s - before[1], "level_changes": wall.level_changes - before[2],
            "photos": wall.photos - before[3], "planned_dig": planned}
