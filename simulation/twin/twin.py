"""Machine twin: the physical truth of the card wall, driven by motion commands (T-0041, ADR-0007).

What it is: pockets as ordered stacks, one picker with a suction cup, a contact switch and a vacuum
sensor, a photo station, three pull-out trays with a seated switch each, and a lift that changes level
only in the well. It accepts the eleven named commands of ICD-03 section 1 (HOME, PARK, GOTO_POCKET, GOTO_STATION,
TOUCH [SAMPLES=n], GRIP, RELEASE, LIFT, LIGHTS, SET_POCKET_OFFSET, TRAY_RELEASE), refuses with exactly the `E_`
names of section 3 (a), produces two of Klipper's own messages from section 3 (b), and keeps the idle rule of
section 4 (`wait`). It can inject six faults: a missed pick, a double pick, a jam, a card that stops on a blocked
mouth but stays on the cup, a tray that does not latch, and a cup switch that never trips. It can also lose power.

Z is ICD-03's (T-0104): 0 at the lift's home switch, every working height negative; `z_mm` is where the lift is and
`last_probe_z` what Klipper's `probe.last_probe_position` would read after a TOUCH. `touch()` still returns the
height above the pocket's floor, the conversion the service makes with its floor table (ICD-03 section 2).

Geometry is ICD-01's: `Pocket.xyz` is the motion frame, `Pocket.bin_xyz` the bin frame. Which positions
are pockets, trays or the station comes from a `params.Layout`.

Time: `clock_s` advances by what each command would take on the machine, worked out in `movetime.py` from the
distance on each axis and the firmware's speed and acceleration limits (T-0082). `time_by` splits it by cause.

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

import movetime as M
import params as P


class MotionError(Exception):
    """A command the firmware refused (ICD-03 section 3 a): `code` is one of the section's `E_` names, nothing moved,
    the pump is as it was. `test_icd.py` holds the names this file raises equal to the section's list."""

    def __init__(self, code: str | None, detail: str = ""):
        super().__init__(f"{code}: {detail}" if code and detail else (code or detail))
        self.code = code


class KlipperError(MotionError):
    """One of Klipper's own command errors (ICD-03 section 3 b): no `E_` name (`code` is None), the firmware is still
    ready, but the head **has moved**. The message is Klipper's, as the service will search it; `test_icd.py` holds
    each against the section's table. A subclass, so code that catches every refusal catches these too."""

    def __init__(self, message: str):
        super().__init__(None, message)
        self.message = message


# Klipper's messages the twin can produce (ICD-03 section 3 b; the wording is Klipper v0.14.0's, checked by facts.sh)
NO_TRIGGER = "No trigger on probe after full movement"
SAMPLES_EXCEED = "Probe samples exceed samples_tolerance"
TRIGGERED_PRIOR = "Probe triggered prior to movement"
KLIPPER_MESSAGES = (NO_TRIGGER, SAMPLES_EXCEED, TRIGGERED_PRIOR)
# After any of these the firmware's lift frame is still shifted (machine.cfg TOUCH, finding T-0109): every motion command
# refuses with E_NOT_HOMED until HOME, though Klipper still reports the axes homed.
# ICD-03 section 3 (a) names that no twin command can produce, each with the reason. test_icd.py excuses only these from
# "every ICD-03 name is raised", and fails if the twin starts raising one.
FIRMWARE_ONLY_ERRORS = {
    "E_REACH_LIMIT": "guards a reach beyond a pocket's calibrated centre with a card held (T-0109). It is checked on the "
                     "extra reach `_GOTO ... DY=` asks for; GOTO_POCKET never asks for any, and no twin command takes one "
                     "(CAL_TOUCH, which would, is proposed in ICD-03 section 6, not yet a command)",
}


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
    tray: bool = False     # the pile sits on a pull-out front tray (ADR-0015 addendum 2)

    @property
    def xyz(self) -> tuple[float, float, float]:
        """Motion frame (ICD-01 sections 1 and 2): X along the track from the well centre, Y along the beam from its
        corridor end (row 0 is the rear row), Z the lift position that puts the empty cup on this level's empty storage
        floor, in ICD-03's sign (0 at the lift's home switch, negative below it; T-0104): -42.3 top level, -142.3 bottom."""
        return (P.WELL_TO_FIRST_COLUMN_MM + self.col * P.PITCH_X_MM,
                P.REACH_HOME_TO_REAR_ROW_MM + self.row * P.PITCH_Y_MM,
                round(P.travel_z(self.level) - P.LIFT_REACH_ABOVE_LEVEL_MM, 3))

    @property
    def bin_xyz(self) -> tuple[float, float, float]:
        """Bin frame (ICD-01): X from the left edge of the first storage bin, Y from the front face, Z of the surface
        the pile sits on above the underside of the bottom bins."""
        return (P.PITCH_X_MM / 2 + self.col * P.PITCH_X_MM,
                P.REAR_ROW_Y_BIN_MM - self.row * P.PITCH_Y_MM,
                self.level * P.PITCH_Z_MM + self.floor_mm)

    @property
    def floor_mm(self) -> float:
        """Surface the pile sits on, above the bin's underside. A tray's is higher (finding T-0065)."""
        return P.POCKET_FLOOR_MM + (P.TRAY_FLOOR_RISE_MM if self.tray else 0.0)

    @property
    def mouth_mm(self) -> float:
        """Wall top above this pocket's own floor: the height `touch()` reports when something is lodged in the mouth."""
        return round(P.POCKET_WALL_TOP_MM - self.floor_mm, 3)


def default_pockets(roles: dict[int, str] | None = None, capacity: int = P.POCKET_CAPACITY,
                    layout: P.Layout | None = None, with_station: bool = False) -> list[Pocket]:
    """The MVP wall: 9 columns x 2 rows x 2 levels = 36 grid positions, numbered from 1 as ICD-01 section 2 does.

    With a `layout`: its roles, its trays, and its two station positions left out, because they are not pockets
    (nothing can be stored or addressed there). `with_station=True` keeps them, with role "station", for drawing.
    With bare `roles` (the call from before T-0063, still used by cad/): all 36 positions, no trays, no station.
    """
    if layout is None:
        layout = P.Layout("custom", roles) if roles is not None else P.DEFAULT_LAYOUT
    pockets, pid = [], 1
    for level in range(P.BLOCKS_HIGH):
        for row in range(P.POCKET_ROWS_PER_BLOCK):
            for col in range(P.BLOCKS_WIDE * P.POCKET_COLS_PER_BLOCK):
                role = "station" if pid in layout.station else layout.roles.get(pid, "storage")
                if role != "station" or with_station:
                    pockets.append(Pocket(pid, f"L{level}-R{row}-C{col}", role, capacity, col, row, level, tray=pid in layout.trays))
                pid += 1
    return pockets


FAULTS = ("missed", "double", "jam", "blocked", "unseated", "no_trigger")
_NEW_FAULTS = ("blocked", "unseated", "no_trigger")     # drawn only when their rate is not zero, so older seeded runs keep their random stream
COMMANDS = ("home", "park", "goto_pocket", "goto_station", "touch", "grip", "release", "lift", "lights", "set_pocket_offset",
            "tray_release")
PROPOSED_COMMANDS = ()   # in the twin but not yet in ICD-03 section 1 (none since T-0104). test_icd.py holds the lists together


class Twin:
    def __init__(self, pockets: list[Pocket] | None = None, params: P.Params | None = None, layout: P.Layout | None = None):
        self.params = params or P.Params(faults=P.FaultRates())
        if layout is None:                # bare pockets (the call from before T-0063): whatever they are, no station
            layout = P.DEFAULT_LAYOUT if pockets is None else P.Layout("custom", {p.pocket_id: p.role for p in pockets},
                                                                       trays=tuple(p.pocket_id for p in pockets if p.tray))
        self.layout = layout
        self.pockets: dict[int, Pocket] = {p.pocket_id: p for p in (pockets or default_pockets(layout=layout))}
        self.rng = random.Random(self.params.seed)
        self.homed = False
        self.probe_locked = False         # a TOUCH failed and left the lift's frame shifted: motion refuses E_NOT_HOMED until HOME (T-0109)
        self.crash_mm = 0.0               # ground truth: how far the last TOUCH EXPECT='s fast move was driven past what it met
        self.at: int | None = None        # pocket the head is over; None = in the well, or over the station
        self.at_station = False           # head holding the cup over the photo station
        self.lit = False                  # station lights on
        self.level = P.BLOCKS_HIGH - 1    # level the lift is at; it changes only in the well (ADR-0016). HOME and PARK end at the top
        self.x_mm = 0.0                   # track position, motion frame: 0 is the well
        self.y_mm = 0.0                   # head position along the beam, motion frame: 0 is its corridor end (home)
        self.depth_mm = 0.0               # how far the cup is below travel height (0 unless `down`)
        self.over_pocket = False          # machine.cfg `_CC.at == 2`: arrived by GOTO_POCKET, so TOUCH is allowed (not after TRAY_RELEASE)
        self.offsets: dict[int, tuple[float, float]] = {}   # SET_POCKET_OFFSET: the firmware's saved variables, kept across restarts
        self.misplaced: dict[int, tuple[float, float]] = {} # ground truth: where a pocket really is against its drawing (tests set it)
        self.last_probe_z: float | None = None   # Z_motion where the switch last tripped (probe.last_probe_position, ICD-03 section 2)
        self.idle_s = 0.0                 # seconds since the last command (ICD-03 section 4)
        self._surface_mm = 0.0            # ground truth: noise-free height of what the cup last came down on, above the floor
        self.time_by: dict[str, float] = {}   # clock_s split by cause: track, reach, lift, touch, grip, release, photo, press, home
        self.well_trips = 0               # level changes made, each a detour through the well
        self.path: list[tuple[float, float, int]] = []   # corners of the last travel, motion frame (x, y, level): what the demo replays
        self.carry_track_ys: list[float] = []            # ground truth: cup Y at each track or lift move made with the pump on
        self.trays: dict[int, float] = {p.pocket_id: 0.0 for p in self.pockets.values() if p.tray}   # mm out of the front face
        self.carry_offset_mm = 0.0        # ground truth: how far off centre the held card sits (picked from an unseated tray)
        self._on_mouth = False            # the held card is resting on a blocked mouth, not on the stack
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

    def pull_tray(self, pocket_id: int) -> None:
        """A person pulls a tray all the way out on its runners (from shut, popped or part-way)."""
        self._need_tray(pocket_id)
        self.trays[pocket_id] = P.TRAY_EJECT_MM
        self.events.append(("tray_pulled", pocket_id, ()))

    def push_tray(self, pocket_id: int) -> bool:
        """A person pushes a tray shut. Returns whether it latched; the `unseated` fault leaves it TRAY_UNSEATED_MM out."""
        self._need_tray(pocket_id)
        missed = self._draw("unseated")
        self.trays[pocket_id] = P.TRAY_UNSEATED_MM if missed else 0.0
        self.events.append(("tray_unseated" if missed else "tray_seated", pocket_id, ()))
        return not missed

    def power_loss(self) -> None:
        """Mains goes. Pump and valve drop out, so a held card falls where the head is: onto the stack if the cup was
        resting on it, into the mouth if the head was up over a pocket, and away from any pocket (lost) in the well
        or over the station. The lights go out and the firmware forgets its position. The head stays where it was:
        the lift holds unpowered [assumed, B-002 steps 19-20], so a lowered cup is still down until HOME raises it."""
        self.events.append(("power_loss", self.at, tuple(c.uid for c in self.held)))
        self._vent()
        self.lit, self.homed, self.probe_locked = False, False, False

    # ---- motion commands -----------------------------------------------------------------------
    # Each refuses in the order machine.cfg checks, so the `E_` name a service sees for a doubly wrong call is the
    # firmware's. Every command resets the idle clock (ICD-03 section 4).

    def home(self) -> None:
        """Safe from any position (ICD-03 section 4, ADR-0020): the lift rises first, so a cup left down in a pocket
        comes out; then the head and the track home, and in the well the lift climbs to the top level. A card still on
        the cup stays there. Timed as machine.cfg's homing sequence from where the head really is."""
        self._command()
        self._charge("home", M.home_s(self.x_mm, self.y_mm, self.depth_mm, P.BLOCKS_HIGH - 1 - self.level))
        self.y_mm, self.depth_mm = 0.0, 0.0
        self.down, self.at, self.at_station, self.homed, self._on_mouth = False, None, False, True, False
        self.over_pocket, self.probe_locked = False, False
        self.x_mm, self.level = 0.0, P.BLOCKS_HIGH - 1

    def park(self) -> None:
        """PARK: the track to the well, then the lift up to the top level's travel height (machine.cfg). The head
        ends where it was along the beam; with the pump on it is drawn back to the rear row while the track and lift
        move, and reaches forward again after (ADR-0016 Amendment 1)."""
        self._command()
        self._need_ready_to_travel()
        self._moves((0.0, self.y_mm, P.BLOCKS_HIGH - 1))      # with the pump on, the travel rule draws the head back first
        self.at, self.at_station, self.over_pocket, self.x_mm, self.level = None, False, False, 0.0, P.BLOCKS_HIGH - 1

    def goto_pocket(self, pocket_id: int) -> None:
        """Travel to the travel height above a pocket's calibrated centre (nominal plus its SET_POCKET_OFFSET), by
        way of the well when the pocket is on another level."""
        self._command()
        self._need_ready_to_travel()
        pocket = self.pockets.get(pocket_id)
        if pocket is None:
            raise MotionError("E_UNKNOWN_POCKET", str(pocket_id))
        dx, dy = self.offsets.get(pocket_id, (0.0, 0.0))
        self._travel(pocket.xyz[0] + dx, pocket.xyz[1] + dy, pocket.level, pocket_id)
        self.at, self.at_station, self.over_pocket = pocket_id, False, True
        e = self.params.place_error_mm
        mx, my = self.misplaced.get(pocket_id, (0.0, 0.0))     # the pocket really is here; the head went to nominal + offset
        self.xy_error_mm = (self.rng.uniform(-e, e) + dx - mx, self.rng.uniform(-e, e) + dy - my)

    def goto_station(self) -> None:
        """Hold the cup over the photo station at the picture height (ADR-0013). The station is the grid position
        `layout.station[0]`, which has no floor; the camera looks up from the bay below it. The picture is the only
        reason to come here, so the wait for it (settle, capture, identification: `movetime.photo_s`) is charged on arrival."""
        self._command()
        self._need_ready_to_travel()
        if not self.layout.station:
            raise MotionError("E_UNKNOWN_POCKET", "this layout has no photo station")
        col, row, level = self.station_position
        self._travel(P.WELL_TO_FIRST_COLUMN_MM + col * P.PITCH_X_MM, P.REACH_HOME_TO_REAR_ROW_MM + row * P.PITCH_Y_MM, level, None)
        self._charge("photo", M.photo_s())
        self.at, self.at_station, self.over_pocket = None, True, False

    def tray_release(self, pocket_id: int) -> None:
        """Go to a tray and press its latch release with the head; the eject springs pop a seated tray TRAY_POP_MM out
        of the front face (ADR-0016). A hand pulls it the rest of the way (`pull_tray`). Pressing a tray that is
        already out does nothing. Refused with the pump on (ICD-03: `E_CARD_HELD`). Afterwards a GOTO_POCKET is needed
        before the next TOUCH. Mechanically unproven until the bench measures the release force and the pop."""
        self._command()
        pocket = self.pockets.get(pocket_id)
        if pocket is None or not pocket.tray:
            raise MotionError("E_UNKNOWN_POCKET", f"{pocket_id} is not a tray")
        if self.pump:
            raise MotionError("E_CARD_HELD")
        self._need_ready_to_travel()
        self._travel(pocket.xyz[0], pocket.xyz[1], pocket.level, pocket_id)
        self.at, self.at_station, self.over_pocket = pocket_id, False, False
        self._charge("press", M.press_s())
        if self.trays[pocket_id] == 0.0:
            self.trays[pocket_id] = P.TRAY_POP_MM
            self.events.append(("tray_popped", pocket_id, ()))

    def set_pocket_offset(self, pocket_id: int, dx: float, dy: float) -> None:
        """SET_POCKET_OFFSET POCKET=<id> DX=<mm> DY=<mm>: store how far a pocket's real centre is from its drawn one
        (ICD-03 section 6). Kept across a power loss, as the firmware's saved variables are. Moves nothing. Like
        machine.cfg it takes any grid position, the station's included."""
        self._command()
        if not 1 <= pocket_id <= 2 * P.BLOCKS_WIDE * P.POCKET_COLS_PER_BLOCK * P.BLOCKS_HIGH:
            raise MotionError("E_UNKNOWN_POCKET", str(pocket_id))
        if abs(dx) > P.MAX_POCKET_OFFSET_MM or abs(dy) > P.MAX_POCKET_OFFSET_MM:
            raise MotionError("E_BAD_PARAMETER", "offset beyond max_offset")
        self.offsets[pocket_id] = (float(dx), float(dy))

    def touch(self, samples: int = 1, expect: float | None = None) -> float:
        """TOUCH [SAMPLES=n] [EXPECT=z]: lower until the contact switch trips, as machine.cfg's bounded TOUCH does
        (ICD-03 section 1, finding T-0109). Returns the trip height in mm above the pocket floor (the top of whatever
        stopped the head, plus the cards on the cup); `last_probe_z` holds the same trip in ICD-03's negative Z, which
        the firmware publishes as `gcode_macro _CC` variable `touch_z` (`touch_z` here too).

        - **Bounded.** The probe never goes more than `touch_over` (2.0 mm) below this level's empty storage floor;
          with `expect`, no more than `touch_below` (5.0 mm) below it. Past the bound: Klipper's "No trigger".
        - **`expect`** (Z_motion, negative, the trip the service expects): the lift comes down at full speed to
          `touch_margin` (3.0 mm) above it, then probes slowly. Outside [bound, travel height]: `E_BAD_PARAMETER`.
          If something is higher than that (a lodged card, a card stopped on a blocked mouth, a stack that grew), the
          fast move, a plain move nothing stops, runs into it; the probe then starts with its switch pressed:
          Klipper's "Probe triggered prior to movement". `crash_mm` says how far past contact the lift was driven.
        - **Already down:** it first rises 3 mm (never above travel height) and touches the same surface again.
        - `samples` above 1: that many touches 2 mm apart, their mean returned; more than 0.05 mm apart twice
          running is Klipper's refusal.
        - **After any of the three probe errors** the lift's frame stays shifted, so every motion command refuses with
          `E_NOT_HOMED` until `home()` (`probe_locked`); `homed` still reads True, as Klipper's homed axes do.
        A re-touch does not pick (the service grips after it)."""
        self._command()
        if not self.homed or self.probe_locked:
            raise MotionError("E_NOT_HOMED")
        if not self.over_pocket:
            raise MotionError("E_NOT_AT_POCKET", "the station has no floor" if self.at_station else "")
        if not 1 <= samples <= P.TOUCH_SAMPLES_MAX:
            raise MotionError("E_BAD_PARAMETER", "SAMPLES")
        pocket, lim = self.pockets[self.at], M.LIMITS
        tz = P.travel_z(pocket.level)
        lo = tz - lim.plunge - lim.touch_over             # the bound: this level's empty storage floor, less the overtravel
        z = self.z_mm
        start = min(z + P.TOUCH_BACKOFF_MM, tz) if z < tz - 0.01 else z
        fast = start
        if expect is not None:
            e = float(expect)
            if e < lo or e > tz:
                raise MotionError("E_BAD_PARAMETER", "EXPECT outside this level's plunge")
            lo, fast = max(lo, e - lim.touch_below), e + lim.touch_margin
        if lo > start - 0.01:
            raise MotionError("E_BAD_PARAMETER", "EXPECT above the head")
        if start > z + 1e-9:                               # back off before a second touch
            self._charge("lift", M.lift_s(start - z))
        if self.down:
            trips, height = True, self._surface_mm        # the same surface again
        else:
            trips = not self._draw("no_trigger")          # the switch never trips
            height = self._landing(pocket) if trips else None
            if not trips:
                self.events.append(("no_trigger", pocket.pocket_id, ()))
        self.down, self.crash_mm = True, 0.0
        floor = self._floor_z(pocket)
        hit = floor + height if trips else None
        if fast < start - 0.001:                           # TOUCH EXPECT=: the fast part, a plain lift move
            if hit is not None and hit > fast + 1e-9:     # it meets something before it ends
                self._charge("touch", M.move_s(dz=start - fast))
                self._set_z(pocket, fast)
                self._surface_mm, self.crash_mm = height, round(hit - fast, 4)
                self.events.append(("fast_crash", pocket.pocket_id, tuple(c.uid for c in self.held)))
                return self._probe_failed(TRIGGERED_PRIOR)
            self._charge("touch", M.move_s(dz=start - fast))
            start = fast
        if hit is None or hit < lo - 1e-9:                 # the probe reaches its bound
            self._charge("touch", M.touch_s(start - lo))
            self._set_z(pocket, lo)
            return self._probe_failed(NO_TRIGGER)
        self._charge("touch", M.touch_s(start - hit))
        self._set_z(pocket, hit)
        self._surface_mm = height
        return self._samples(pocket, height, samples)

    @property
    def touch_z(self) -> float | None:
        """ICD-03 section 2's name for `last_probe_z`: `gcode_macro _CC` variable `touch_z`, the last trip in Z_motion."""
        return self.last_probe_z

    def _probe_failed(self, message: str) -> float:
        """Klipper refuses the probe: the head stays where it stopped, the frame stays shifted (finding T-0109)."""
        self.last_probe_z = None
        self.probe_locked = True
        raise KlipperError(message)

    def _set_z(self, pocket: Pocket, z: float) -> None:
        self.depth_mm = round(P.travel_z(pocket.level) - z, 6)

    def _landing(self, pocket: Pocket) -> float:
        """The cup comes down from travel height: decide what it meets (ground truth), as a height above this pocket's
        floor. A held card can lodge in the mouth on the way (a jam, a full pocket) or stop on a blocked mouth."""
        out = self.trays.get(pocket.pocket_id, 0.0)
        if out >= P.TRAY_EJECT_MM / 2:                  # the tray and its pile are outside: the cup lands on the bay floor
            return -P.TRAY_BAY_DROP_MM
        if self.held and not pocket.lodged and self._draw("blocked"):
            self._on_mouth = True                       # the card stops on the mouth and stays on the cup
            self.events.append(("blocked", pocket.pocket_id, tuple(c.uid for c in self.held)))
            return pocket.mouth_mm
        off = max(map(abs, self.xy_error_mm)) + self.carry_offset_mm + out
        if self.held and (self._draw("jam") or off > self.params.lead_in_mm):
            pocket.lodged.extend(self.held)             # stripped off the cup by the pocket mouth
            self.events.append(("jam", pocket.pocket_id, tuple(c.uid for c in self.held)))
            self.held = []
        if self.held and len(pocket.stack) + len(self.held) > pocket.capacity:
            pocket.lodged.extend(self.held)             # no room: the card cannot go in
            self.events.append(("jam", pocket.pocket_id, tuple(c.uid for c in self.held)))
            self.held = []
        if pocket.lodged:
            self._on_mouth = bool(self.held)            # a held card is resting on what is lodged, not on the stack
            return pocket.mouth_mm
        return (len(pocket.stack) + len(self.held)) * P.CARD_THICKNESS_MM

    def _samples(self, pocket: Pocket, height: float, samples: int) -> float:
        """Klipper's PROBE SAMPLES=n on one surface: n readings with touch noise, a 2 mm retract between them, the
        mean returned; a spread over the tolerance is retried once, then refused (ICD-03 section 3 b)."""
        noise = self.params.touch_noise_mm
        for attempt in range(P.SAMPLES_RETRIES + 1):
            if attempt:
                self._charge("lift", M.lift_s(P.SAMPLE_RETRACT_MM))          # Klipper retracts and starts the whole set again
                self._charge("touch", M.touch_s(P.SAMPLE_RETRACT_MM))
            reads = [height + (self.rng.gauss(0, noise) if noise else 0.0)]
            for _ in range(samples - 1):
                self._charge("lift", M.lift_s(P.SAMPLE_RETRACT_MM))
                self._charge("touch", M.touch_s(P.SAMPLE_RETRACT_MM))
                reads.append(height + (self.rng.gauss(0, noise) if noise else 0.0))
            if samples == 1 or max(reads) - min(reads) <= P.SAMPLES_TOLERANCE_MM:
                measured = sum(reads) / len(reads)
                self.last_probe_z = round(self._floor_z(pocket) + measured, 4)
                return measured
        return self._probe_failed(SAMPLES_EXCEED)

    def grip(self) -> None:
        """Pump on, cup to vacuum. The command returns at once; the time charged is the wait for vacuum to build."""
        self._command()
        self.pump = True
        self._charge("grip", M.grip_s())

    def lights(self, on: bool) -> None:
        """LIGHTS ON=<0|1>: the station lights. Without them the camera reads nothing."""
        self._command()
        self.lit = bool(on)

    def lift(self) -> None:
        """Raise the head to the travel height of the current level. Refused only before HOME (ICD-03). If the pump
        is on and the cup was resting on a stack, this is where a pick succeeds, misses or takes two."""
        self._command()
        if not self.homed or self.probe_locked:
            raise MotionError("E_NOT_HOMED")
        if not self.down:
            return
        pocket = self.pockets[self.at]
        self.down, self._on_mouth = False, False
        self._charge("lift", M.lift_s(self.depth_mm))
        self.depth_mm = 0.0
        if self.trays.get(pocket.pocket_id, 0.0) >= P.TRAY_EJECT_MM / 2:    # the pile is outside the machine
            return
        if not self.pump or self.held or pocket.lodged or not pocket.stack:
            return
        if self._draw("missed"):
            self.events.append(("missed", pocket.pocket_id, ()))
            return
        take = 2 if len(pocket.stack) >= 2 and self._draw("double") else 1
        self.held = pocket.stack[-take:]
        del pocket.stack[-take:]
        self.carry_offset_mm = self.trays.get(pocket.pocket_id, 0.0)    # an unseated tray's pile is off centre under the cup
        self.events.append(("double" if take == 2 else "pick", pocket.pocket_id, tuple(c.uid for c in self.held)))

    def release(self) -> None:
        """Vent the cup and wait for it to let go. Lowered onto a stack: the cards stay there. In the air: they fall."""
        self._command()
        self._charge("release", M.release_s())
        self._vent()

    def wait(self, seconds: float) -> None:
        """Time passes with no command (not a command: the service is idle or waiting for a person). After
        IDLE_TIMEOUT_S the firmware parks the head if it is up, switches the lights off and releases the motors, so
        nothing moves until HOME; never while the pump runs (ICD-03 section 4, machine.cfg [idle_timeout])."""
        self.clock_s += seconds
        self.idle_s += seconds
        if self.idle_s < P.IDLE_TIMEOUT_S or self.pump or not self.homed:
            return
        if not self.down and not self.probe_locked:     # a shifted frame refuses PARK: the motors just go off (T-0109)
            self.park()                                 # resets idle_s, as Klipper's own PARK would
        self.lit, self.homed = False, False
        self.events.append(("idle_off", self.at, ()))
        self.idle_s = 0.0

    @property
    def z_mm(self) -> float:
        """Where the lift is, ICD-03's Z_motion: 0 at the home switch, negative below it."""
        return round(P.travel_z(self.level) - self.depth_mm, 3)

    def _vent(self) -> None:
        self.pump = False
        if not self.held:
            return
        cards, self.held = self.held, []
        uids = tuple(c.uid for c in cards)
        on_mouth, self._on_mouth, self.carry_offset_mm = self._on_mouth, False, 0.0
        if self.at is None:                              # in the well or over the station (no floor): not in any pocket
            self.lost.extend(cards)
            self.events.append(("dropped", None, uids))
        elif self.down and on_mouth:                     # let go while resting on a blocked mouth: it stays in the mouth
            self.pockets[self.at].lodged.extend(cards)
            self.events.append(("jam", self.at, uids))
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
        """What the camera looking up at the held card reports. Cards travel face down, so with two on
        the cup it sees the lower one, not the one the cup is touching. In a layout with a photo station the
        camera sees a card only there, with the lights on; a layout without one keeps the older stand-in
        (a camera that sees the card wherever it is)."""
        if self.layout.station and not (self.at_station and self.lit):
            return None
        return self.held[0].printing if self.held else None

    def tray_seated(self, pocket_id: int) -> bool:
        """The tray's seated switch (ICD-02: read by the Pi, not the firmware). Closed only within the seat tolerance."""
        self._need_tray(pocket_id)
        return self.trays[pocket_id] <= P.TRAY_SEAT_TOLERANCE_MM

    @property
    def station_position(self) -> tuple[int, int, int]:
        """(col, row, level) of the grid position the card is held over for its picture."""
        n = self.layout.station[0] - 1
        cols = P.BLOCKS_WIDE * P.POCKET_COLS_PER_BLOCK
        return (n % cols, n // cols % P.POCKET_ROWS_PER_BLOCK, n // (cols * P.POCKET_ROWS_PER_BLOCK))

    # ---- internals -----------------------------------------------------------------------------

    def _draw(self, fault: str) -> bool:
        if fault in self._forced:
            self._forced.remove(fault)
            return True
        if fault in _NEW_FAULTS and not getattr(self.params.faults, fault):
            return False
        return self.rng.random() < getattr(self.params.faults, fault)

    def _charge(self, kind: str, seconds: float) -> None:
        self.clock_s += seconds
        self.time_by[kind] = self.time_by.get(kind, 0.0) + seconds

    def _floor_z(self, pocket: Pocket) -> float:
        """Z_motion at which the empty cup trips on this pocket's floor (ICD-03 sections 2 and 5): its level's travel
        height less the plunge, raised by a tray's floor. Bottom level, storage: -142.3."""
        return round(P.travel_z(pocket.level) - P.LIFT_REACH_ABOVE_LEVEL_MM + pocket.floor_mm - P.POCKET_FLOOR_MM, 6)

    def _command(self) -> None:
        self.idle_s = 0.0

    def _travel(self, x_mm: float, y_mm: float, level: int, pocket_id: int | None) -> None:
        """Charge one travel at travel height: the straight moves machine.cfg's `_GOTO` makes, each timed from its
        distance and the firmware limits. A level change happens only in the well (ADR-0016, ICD-03 section 4): the
        cart runs to the well, the lift moves, the cart runs out again. With the pump on, the carried-card rule
        applies (ADR-0016 Amendment 1): see `_moves`."""
        self._moves((x_mm, y_mm, level))
        if level != self.level:
            self.well_trips += 1
            self.events.append(("level_change", pocket_id, ()))
        self.x_mm, self.y_mm, self.level = x_mm, y_mm, level

    def _moves(self, to: tuple[float, float, int]) -> None:
        """Make the straight moves from where the head is to `to` (motion frame, travel height) and charge each.
        Keyed on the pump, as the firmware keys it: while it is on, the track and the lift move only with the cup at or
        behind `movetime.RULE_LINE_Y_MM` (the travel rule, ADR-0016 Amendment 1). `path` keeps the corners for the
        demo and the collision sweep, which replay them; `carry_track_ys` the cup's Y at every track or lift move made
        with the pump on (ground truth, for the rule's test)."""
        here = (self.x_mm, self.y_mm, self.level)
        self.path = M.travel_path(here, to, carrying=self.pump)
        for kind, seconds in M.travel_segments(here, to, carrying=self.pump):
            self._charge(kind, seconds)
        if self.pump:
            for (x0, y0, l0), (x1, y1, l1) in zip(self.path, self.path[1:]):
                if x1 != x0 or l1 != l0:
                    self.carry_track_ys.append(max(y0, y1))

    def _need_tray(self, pocket_id: int) -> None:
        if pocket_id not in self.trays:
            raise ValueError(f"pocket {pocket_id} is not a tray in layout {self.layout.name!r}")

    def _need_ready_to_travel(self) -> None:
        if not self.homed or self.probe_locked:
            raise MotionError("E_NOT_HOMED")
        if self.down:
            raise MotionError("E_HEAD_DOWN", "LIFT before travelling")

    def _check_reach(self) -> None:
        for p in self.pockets.values():
            x, y, z = p.xyz
            if not (0 <= x <= P.TRAVEL_X_MM and 0 <= y <= P.TRAVEL_Y_MM and P.Z_MIN_MM <= z and z + P.LIFT_REACH_ABOVE_LEVEL_MM <= -P.Z_TRIP_MM):
                raise ValueError(f"pocket {p.pocket_id} ({p.label}) at {p.xyz} is outside axis travel")
