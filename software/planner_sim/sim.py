"""Pocket-and-move simulator for retrieval-time estimates (T-0019).

The machine stores cards as ordered stacks ("pockets") and one picker can only take the top card
of a pocket (ADR-0001). Every pick-and-place of one card is one *move*. This module keeps the real
stack state, plans retrievals, applies them, and counts moves. Time is moves x seconds-per-move.

It models ordering only. It knows nothing about distances, acceleration, suction or failed picks.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field

PLACEMENTS = ("sequential", "balanced", "returns-pocket")
DIG_MODES = ("restore", "relocate")


@dataclass
class Wall:
    """Storage pockets plus scratch pockets. A stack is a list, bottom first; the last item is the top."""

    pockets: int                 # number of storage pockets
    depth: int                   # cards per pocket
    placement: str = "balanced"
    scratch: int = 2             # number of scratch pockets (same depth as storage)
    return_pockets: int = 2      # only used by the "returns-pocket" placement
    stacks: list[list[int]] = field(default_factory=list)
    scratch_stacks: list[list[int]] = field(default_factory=list)
    where: dict[int, int] = field(default_factory=dict)   # card -> storage pocket index
    moves: int = 0

    def __post_init__(self) -> None:
        if self.placement not in PLACEMENTS:
            raise ValueError(f"unknown placement {self.placement!r}")
        self.stacks = [[] for _ in range(self.pockets)]
        self.scratch_stacks = [[] for _ in range(self.scratch)]

    # ---- basic operations -------------------------------------------------

    def _push(self, pocket: int, card: int) -> None:
        if len(self.stacks[pocket]) >= self.depth:
            raise RuntimeError(f"pocket {pocket} is full")
        self.stacks[pocket].append(card)
        self.where[card] = pocket
        self.moves += 1

    def _pop(self, pocket: int) -> int:
        card = self.stacks[pocket].pop()
        del self.where[card]
        return card

    def cards_above(self, card: int) -> int:
        stack = self.stacks[self.where[card]]
        return len(stack) - 1 - stack.index(card)

    def count(self) -> int:
        return sum(len(s) for s in self.stacks) + sum(len(s) for s in self.scratch_stacks)

    def _shortest(self, candidates) -> int | None:
        open_ = [p for p in candidates if len(self.stacks[p]) < self.depth]
        return min(open_, key=lambda p: (len(self.stacks[p]), p)) if open_ else None

    # ---- placement (intake) -----------------------------------------------

    def _intake_pocket(self, is_return: bool) -> int:
        everything = range(self.pockets)
        if self.placement == "sequential":
            # Top up the lowest-numbered pocket that still has room.
            choice = next((p for p in everything if len(self.stacks[p]) < self.depth), None)
        elif self.placement == "balanced":
            choice = self._shortest(everything)
        else:  # returns-pocket: the last pockets take returned cards, the rest take new cards
            split = self.pockets - self.return_pockets
            own = range(split, self.pockets) if is_return else range(split)
            other = range(split) if is_return else range(split, self.pockets)
            choice = self._shortest(own)
            if choice is None:
                choice = self._shortest(other)
        if choice is None:
            raise RuntimeError("wall is full")
        return choice

    def intake(self, card: int, is_return: bool = False) -> None:
        """File one card from the input pocket: one move."""
        self._push(self._intake_pocket(is_return), card)

    # ---- retrieval --------------------------------------------------------

    def retrieve(self, targets: list[int], dig: str = "restore") -> int:
        """Deliver every target card to the output pocket. Returns the number of moves used.

        restore:  non-target cards above a target go to a scratch pocket and are put back afterwards.
        relocate: they are moved once, onto another storage pocket, and stay there.
        Pockets are processed cheapest first, and all targets in a pocket come out in one dig.
        """
        if dig not in DIG_MODES:
            raise ValueError(f"unknown dig mode {dig!r}")
        start = self.moves
        remaining = set(targets)
        if not remaining <= self.where.keys():
            raise KeyError("a requested card is not in the wall")
        while remaining:
            pocket = min({self.where[c] for c in remaining}, key=lambda p: (self._dig_cost(p, remaining), p))
            in_pocket = sum(1 for c in self.stacks[pocket] if c in remaining)
            parked: list[tuple[int, int]] = []          # (scratch index, card) for restore mode
            while in_pocket:
                card = self._pop(pocket)
                if card in remaining:
                    remaining.discard(card)
                    in_pocket -= 1
                    self.moves += 1                      # deliver to output
                    continue
                dest = self._relocation_pocket(pocket, remaining) if dig == "relocate" else None
                if dest is not None:
                    self._push(dest, card)
                else:                                    # restore mode, or no free storage space
                    s = next(i for i, st in enumerate(self.scratch_stacks) if len(st) < self.depth)
                    self.scratch_stacks[s].append(card)
                    self.moves += 1
                    parked.append((s, card))
            for s, card in reversed(parked):             # put parked cards back, original order
                assert self.scratch_stacks[s].pop() == card
                self._push(pocket, card)
        return self.moves - start

    def _dig_cost(self, pocket: int, remaining: set[int]) -> int:
        """Non-target cards that must be lifted to free every target in this pocket."""
        stack = self.stacks[pocket]
        deepest = next(i for i, c in enumerate(stack) if c in remaining)
        return sum(1 for c in stack[deepest:] if c not in remaining)

    def _relocation_pocket(self, source: int, remaining: set[int]) -> int | None:
        """Shortest other storage pocket that has room and holds no card still to be retrieved."""
        blocked = {self.where[c] for c in remaining} | {source}
        return self._shortest(p for p in range(self.pockets) if p not in blocked)


def build(pockets: int, depth: int, cards: int, placement: str, seed: int = 0) -> Wall:
    """A wall filled with `cards` cards by the given placement policy, in random intake order."""
    wall = Wall(pockets=pockets, depth=depth, placement=placement)
    ids = list(range(cards))
    random.Random(seed).shuffle(ids)
    for c in ids:
        wall.intake(c)
    wall.moves = 0
    return wall


def single_card_moves(wall: Wall, card: int, dig: str) -> int:
    """Moves to retrieve one card, without changing the wall (closed form of `retrieve`)."""
    k = wall.cards_above(card)
    return 2 * k + 1 if dig == "restore" else k + 1
