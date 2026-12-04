"""Machine twin: the physical truth of the card wall, driven by motion commands (T-0041, ADR-0007).

What it is: pockets as ordered stacks, one picker with a suction cup, a contact switch and a vacuum
sensor. It accepts the named motion commands proposed in finding T-0015 (HOME, PARK, GOTO_POCKET,
TOUCH, GRIP, RELEASE) plus LIFT, and it can inject three faults: a missed pick, a double pick and a jam.

What it is not: physics. Whether a card separates, seals or lodges is drawn from a configured rate
(`params.FaultRates`, all [assumed] until B-002). The twin tells you what the software does *given*
a fault rate, never what the rate is.

Two kinds of information come out of it, and callers must keep them apart:
- **signals** a real controller would also have: `touch()` height, `vacuum_kpa()`, `visible_printing()`, errors;
- **ground truth** only a test may read: `stacks()`, `printings()`, `held`, `events`.

Conventions match ICD-05: pockets are keyed by integer `pocket_id`, a stack is listed bottom first,
position 0 is the bottom and the top card is the last item.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field

import params as P


class MotionError(Exception):
    """A command the firmware would refuse. `code` is a fixed string, as finding T-0015 proposes for ICD-03."""

    def __init__(self, code: str, detail: str = ""):
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code = code


@dataclass(frozen=True)
class Card:
    """One physical card. `uid` exists only in the twin; the catalog never sees it."""

    uid: int
    printing: str          # stands in for a Scryfall id: what the camera would report


@dataclass
class Pocket:
    pocket_id: int
    label: str
    role: str              # ICD-05: storage | input | output | reject | scratch
    capacity: int
    col: int
    row: int
    level: int
    stack: list[Card] = field(default_factory=list)     # bottom first
    lodged: list[Card] = field(default_factory=list)    # jammed in the mouth, not on the stack

    @property
    def xyz(self) -> tuple[float, float, float]:
        """Pocket centre and floor height, in mm from the first pocket. Stand-in until ICD-01 exists."""
        return (self.col * P.PITCH_X_MM, P.FRONT_POCKET_Y_MM + self.row * P.PITCH_Y_MM, self.level * P.PITCH_Z_MM)


def default_pockets(roles: dict[int, str] | None = None, capacity: int = P.POCKET_CAPACITY) -> list[Pocket]:
    """The MVP wall: 9 columns x 2 rows x 2 levels = 36 pockets, numbered from 1, 31 of them storage."""
    roles = P.DEFAULT_ROLES if roles is None else roles
    pockets, pid = [], 1
    for level in range(P.BLOCKS_HIGH):
        for row in range(P.POCKET_ROWS_PER_BLOCK):
            for col in range(P.BLOCKS_WIDE * P.POCKET_COLS_PER_BLOCK):
                pockets.append(Pocket(pid, f"L{level}-R{row}-C{col}", roles.get(pid, "storage"), capacity, col, row, level))
                pid += 1
    return pockets


FAULTS = ("missed", "double", "jam")


class Twin:
    def __init__(self, pockets: list[Pocket] | None = None, params: P.Params | None = None):
        self.params = params or P.Params(faults=P.FaultRates())
        self.pockets: dict[int, Pocket] = {p.pocket_id: p for p in (pockets or default_pockets())}
        self.rng = random.Random(self.params.seed)
        self.homed = False
        self.at: int | None = None        # pocket the head is over; None = parked
        self.down = False                 # head lowered until the switch triggered
        self.pump = False                 # pump on and cup connected to it (GRIP); False = vented (RELEASE)
        self.held: list[Card] = []        # on the cup, bottom first: the last item is the one the cup touches
        self.lost: list[Card] = []        # dropped outside any pocket
        self.clock_s = 0.0
        self.xy_error_mm = (0.0, 0.0)     # ground truth: where the head really is relative to the pocket centre
        self.events: list[tuple] = []     # ground truth log: (kind, pocket_id, card uids)
        self._forced: list[str] = []
        self._next_uid = 1
        self._check_reach()

    # ---- setup and ground truth (tests only) ---------------------------------------------------

    def load(self, pocket_id: int, printings: list[str]) -> list[Card]:
        """Put cards on a pocket by hand, bottom first (for example the stack a person drops in the input)."""
        cards = []
        for printing in printings:
            cards.append(Card(self._next_uid, printing))
            self._next_uid += 1
        self.pockets[pocket_id].stack.extend(cards)
        return cards

    def stacks(self) -> dict[int, list[int]]:
        """Same shape as ICD-05 `replay()`: pocket_id -> card uids, bottom first. Empty pockets are left out."""
        return {p.pocket_id: [c.uid for c in p.stack] for p in self.pockets.values() if p.stack}

    def printings(self) -> dict[int, list[str]]:
        return {p.pocket_id: [c.printing for c in p.stack] for p in self.pockets.values() if p.stack}

    def count(self) -> int:
        """Every card the twin knows about, wherever it is. Cards are never created or destroyed by motion."""
        return sum(len(p.stack) + len(p.lodged) for p in self.pockets.values()) + len(self.held) + len(self.lost)

    def force_next(self, fault: str) -> None:
        """Make the next opportunity for `fault` happen, whatever the rates say."""
        if fault not in FAULTS:
            raise ValueError(f"unknown fault {fault!r}")
        self._forced.append(fault)

    def clear_jam(self, pocket_id: int, to: str = "top") -> list[Card]:
        """A person clears a jam: pushes the lodged cards onto the stack ("top") or takes them away ("out")."""
        pocket = self.pockets[pocket_id]
        cards, pocket.lodged = pocket.lodged, []
        if to == "top":
            pocket.stack.extend(cards)
        elif to != "out":
            raise ValueError("to must be 'top' or 'out'")
        self.events.append(("jam_cleared", pocket_id, tuple(c.uid for c in cards)))
        return cards

    # ---- motion commands -----------------------------------------------------------------------

    def home(self) -> None:
        self.down, self.at, self.homed = False, None, True

    def park(self) -> None:
        self._need_ready_to_travel()
        self.at = None

    def goto_pocket(self, pocket_id: int) -> None:
        """Travel to the safe height above a pocket. Half a move's time is charged per travel."""
        self._need_ready_to_travel()
        pocket = self.pockets.get(pocket_id)
        if pocket is None:
            raise MotionError("E_UNKNOWN_POCKET", str(pocket_id))
        self.at = pocket_id
        e = self.params.place_error_mm
        self.xy_error_mm = (self.rng.uniform(-e, e), self.rng.uniform(-e, e))
        self.clock_s += self.params.seconds_per_move / 2

    def touch(self) -> float:
        """Lower the head until the contact switch triggers. Returns the trigger height in mm above the
        pocket floor: the top of whatever stopped the head, plus the cards the cup is carrying."""
        pocket = self._need_pocket()
        if self.down:
            raise MotionError("E_HEAD_DOWN", "already lowered; LIFT first")
        self.down = True
        if self.held and (self._draw("jam") or max(map(abs, self.xy_error_mm)) > self.params.lead_in_mm):
            pocket.lodged.extend(self.held)             # stripped off the cup by the pocket mouth
            self.events.append(("jam", pocket.pocket_id, tuple(c.uid for c in self.held)))
            self.held = []
        if self.held and len(pocket.stack) + len(self.held) > pocket.capacity:
            pocket.lodged.extend(self.held)             # no room: the card cannot go in
            self.events.append(("jam", pocket.pocket_id, tuple(c.uid for c in self.held)))
            self.held = []
        if pocket.lodged:
            height = P.POCKET_MOUTH_MM
        else:
            height = (len(pocket.stack) + len(self.held)) * P.CARD_THICKNESS_MM
        return height + self.rng.gauss(0, self.params.touch_noise_mm) if self.params.touch_noise_mm else height

    def grip(self) -> None:
        self.pump = True

    def lift(self) -> None:
        """Raise the head to the safe height. If the pump is on and the cup was resting on a stack,
        this is where a pick succeeds, misses or takes two."""
        pocket = self._need_pocket()
        if not self.down:
            return
        self.down = False
        if not self.pump or self.held or pocket.lodged or not pocket.stack:
            return
        if self._draw("missed"):
            self.events.append(("missed", pocket.pocket_id, ()))
            return
        take = 2 if len(pocket.stack) >= 2 and self._draw("double") else 1
        self.held = pocket.stack[-take:]
        del pocket.stack[-take:]
        self.events.append(("double" if take == 2 else "pick", pocket.pocket_id, tuple(c.uid for c in self.held)))

    def release(self) -> None:
        """Vent the cup. Lowered onto a stack: the cards stay there. In the air: they fall."""
        self.pump = False
        if not self.held:
            return
        cards, self.held = self.held, []
        uids = tuple(c.uid for c in cards)
        if self.at is None:
            self.lost.extend(cards)
            self.events.append(("dropped", None, uids))
        elif self.down:
            self.pockets[self.at].stack.extend(cards)
            self.events.append(("place", self.at, uids))
        else:                                            # dropped from the safe height: lands askew in the mouth
            self.pockets[self.at].lodged.extend(cards)
            self.events.append(("jam", self.at, uids))

    # ---- signals a real controller also has -----------------------------------------------------

    def vacuum_kpa(self) -> float:
        """Line pressure relative to ambient. Sealed whenever anything is on the cup: one card and two
        read the same (ADR-0002 D6)."""
        return self.params.vacuum_sealed_kpa if self.pump and self.held else 0.0

    def vacuum_ok(self) -> bool:
        return self.vacuum_kpa() < self.params.vacuum_ok_below_kpa

    def visible_printing(self) -> str | None:
        """What a camera looking up at the held card reports. Cards travel face down, so with two on
        the cup it sees the lower one, not the one the cup is touching."""
        return self.held[0].printing if self.held else None

    # ---- internals -----------------------------------------------------------------------------

    def _draw(self, fault: str) -> bool:
        if fault in self._forced:
            self._forced.remove(fault)
            return True
        return self.rng.random() < getattr(self.params.faults, fault)

    def _need_ready_to_travel(self) -> None:
        if not self.homed:
            raise MotionError("E_NOT_HOMED")
        if self.down:
            raise MotionError("E_HEAD_DOWN", "LIFT before travelling")

    def _need_pocket(self) -> Pocket:
        if not self.homed:
            raise MotionError("E_NOT_HOMED")
        if self.at is None:
            raise MotionError("E_NOT_AT_POCKET")
        return self.pockets[self.at]

    def _check_reach(self) -> None:
        for p in self.pockets.values():
            x, y, z = p.xyz
            if not (0 <= x <= P.TRAVEL_X_MM and 0 <= y <= P.TRAVEL_Y_MM and 0 <= z + P.POCKET_MOUTH_MM <= P.TRAVEL_Z_MM):
                raise ValueError(f"pocket {p.pocket_id} ({p.label}) at {p.xyz} is outside axis travel")
