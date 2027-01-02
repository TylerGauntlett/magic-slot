"""Machine twin: the physical truth of the card wall, driven by motion commands (T-0041, ADR-0007).

What it is: pockets as ordered stacks, one picker with a suction cup, a contact switch and a vacuum
sensor, a photo station, three pull-out trays with a seated switch each, and a lift that changes level
only in the well. It accepts the thirteen named commands of ICD-03 section 1 (HOME, PARK, GOTO_POCKET, GOTO_STATION,
TOUCH [SAMPLES=n], GRIP, RELEASE, LIFT, LIGHTS, SET_POCKET_OFFSET, CAL_TOUCH, SET_LEVEL_OFFSET, TRAY_RELEASE), refuses with exactly the `E_`
names of section 3 (a), produces two of Klipper's own messages from section 3 (b), and keeps the idle rule of
section 4 (`wait`). It can inject six faults: a missed pick, a double pick, a jam, a card that stops on a blocked
mouth but stays on the cup, a tray that does not latch, and a cup switch that never trips. It can also lose power.

Built, not drawn (T-0131): `Twin(build=...)` or `build_with()` puts the wall where a real one is (bins shifted, turned
and scaled, levels high or low, every pocket wall with a 30-degree lead-in of its own; `as_built.py`), and `CAL_TOUCH`
touches those lead-ins as ICD-03 section 6 says, so the calibration method can be run against it. Left out, the wall
is the drawing and nothing touches differently from before.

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

import as_built as B
import movetime as M
import params as P


class MotionError(Exception):
    """A command the firmware refused (ICD-03 section 3 a): `code` is one of the section's `E_` names, nothing moved,
    the pump is as it was. `test_icd.py` holds the names this file raises equal to the section's list."""

    def __init__(self, code: str | None, detail: str = ""):
        super().__init__(f"{code}: {detail}" if code and detail else (code or detail))
        self.code = code
        self.detail = detail          # the text after the name, as machine.cfg's `action_raise_error` gives it (T-0264)


class KlipperError(MotionError):
    """One of Klipper's own command errors (ICD-03 section 3 b): no `E_` name (`code` is None), the firmware is still
    ready, but the head **has moved**. The message is Klipper's, as the service will search it; `test_icd.py` holds
    each against the section's table. A subclass, so code that catches every refusal catches these too."""

    def __init__(self, message: str):
        super().__init__(None, message)
        self.message = message


class FirmwareShutdown(MotionError):
    """The firmware is in shutdown (ICD-03 section 3 c): no `E_` name (`code` is None). Raised by the command that was
    running when it happened and by every command after it until `firmware_restart()`. ICD-03 tells the service to
    recognise a shutdown by the firmware state (`Twin.state`), not by this text; the text is the shutdown's reason."""

    def __init__(self, message: str):
        super().__init__(None, message)
        self.message = message


# Klipper's messages the twin can produce (ICD-03 section 3 b; the wording is Klipper v0.14.0's, checked by facts.sh)
NO_TRIGGER = "No trigger on probe after full movement"
SAMPLES_EXCEED = "Probe samples exceed samples_tolerance"
TRIGGERED_PRIOR = "Probe triggered prior to movement"
# T-0100: `HOME` that cannot find a switch. facts.sh finds "No trigger on %s after full movement" and "Endstop %s still
# triggered after retract" in Klipper's source; %s is the endstop's name: `stepper_x` for the track, `stepper_z` for the lift
# [measured: CI job 158966526841, X's; derived for Z and for the second message, which Klipper names alike]
HOME_NO_TRIGGER = "No trigger on stepper_z after full movement"
HOME_NO_TRIGGER_X = "No trigger on stepper_x after full movement"
HOME_STILL_TRIGGERED = "Endstop stepper_z still triggered after retract"
HOME_STILL_TRIGGERED_X = "Endstop stepper_x still triggered after retract"
# Klipper's guards behind the named commands: nothing moved (ICD-03 section 3 b, last row)
OUT_OF_RANGE = "Move out of range"
MUST_HOME = "Must home axis first"
KLIPPER_MESSAGES = (NO_TRIGGER, SAMPLES_EXCEED, TRIGGERED_PRIOR, HOME_NO_TRIGGER, HOME_NO_TRIGGER_X, HOME_STILL_TRIGGERED, HOME_STILL_TRIGGERED_X, OUT_OF_RANGE,
                   MUST_HOME)
PROBE_MESSAGES = (NO_TRIGGER, SAMPLES_EXCEED, TRIGGERED_PRIOR)
HOME_MESSAGES = (HOME_NO_TRIGGER, HOME_NO_TRIGGER_X, HOME_STILL_TRIGGERED, HOME_STILL_TRIGGERED_X)
LOOK_MESSAGES = (HOME_NO_TRIGGER_X, HOME_STILL_TRIGGERED_X)     # the track's switch: also what a look on a level change can say (T-0520)
GUARD_MESSAGES = (OUT_OF_RANGE, MUST_HOME)
# Shutdowns (ICD-03 section 3 c; both strings found in Klipper's source by facts.sh). 'mcu' is the board's MCU name in
# machine.cfg's [mcu] section [assumed: Klipper's default name for the main MCU]
LOST_COMMS = "Lost communication with MCU 'mcu'"
EMERGENCY_STOP = "Shutdown due to webhooks request"
SHUTDOWN_MESSAGES = (LOST_COMMS, EMERGENCY_STOP)
# What Klipper says while it starts, and when it could not (ICD-03 section 3 c; T-0381). The first line of each is as CI measured it
# (findings T-0340, T-0349), and so are the endings `motion.next_restart` reads; the words between are Klipper v0.14.0's
_CONFIG_ERROR = "\nOnce the underlying issue is corrected, use the\n\"FIRMWARE_RESTART\" command to reset the firmware\nError configuring printer\n"
STARTING = "\nPrinter is not ready\nThe klippy host software is attempting to connect.\n"
NO_BOARD = "mcu 'mcu': Unable to connect" + _CONFIG_ERROR
BOARD_IS_SHUT_DOWN = "Can not update MCU 'mcu' config as it is shutdown" + _CONFIG_ERROR
NO_RESET = "Failed automated reset of MCU 'mcu'" + _CONFIG_ERROR
BAD_VARIABLES = "Unable to parse existing variable file\n\nOnce the underlying issue is corrected\nPrinter is halted\n"
# ICD-03 section 3 (a), as a list `fail_next` checks names against; test_icd.py holds it equal to the section
ERROR_NAMES = ("E_NOT_HOMED", "E_HEAD_DOWN", "E_NOT_AT_POCKET", "E_UNKNOWN_POCKET", "E_CARD_HELD", "E_BAD_PARAMETER",
               "E_REACH_LIMIT", "E_COVER_OPEN", "E_WALL_COUNT")
# After any of these the firmware's lift frame is still shifted (machine.cfg TOUCH, finding T-0109): every motion command
# refuses with E_NOT_HOMED until HOME, though Klipper still reports the axes homed.
# ICD-03 section 3 (a) names that no twin command can produce, each with the reason. test_icd.py excuses only these from
# "every ICD-03 name is raised", and fails if the twin starts raising one. Empty since T-0367 (`E_REACH_LIMIT`, `_goto`).
FIRMWARE_ONLY_ERRORS: dict[str, str] = {}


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
    def column(self) -> int:
        """ADR-0027's column (one bin wide, 216 mm) this pocket is in: 0 at the tower."""
        return self.col // P.POCKET_COLS_PER_BLOCK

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
                    layout: P.Layout | None = None, with_station: bool = False, wall: P.Wall | None = None) -> list[Pocket]:
    """The MVP wall: 9 columns x 2 rows x 2 levels = 36 grid positions, numbered from 1 as ICD-01 section 2 does
    (by column since T-0177).

    With a `wall` (ADR-0027, T-0163): that many columns (2 to 4: 24, 36 or 48 positions), numbered as it says. The
    layout's ids are ICD-01's, the same at every width (`Wall.layout` renumbers them only for the old row numbering);
    the list is in id order.

    With a `layout`: its roles, its trays, and its two station positions left out, because they are not pockets
    (nothing can be stored or addressed there). `with_station=True` keeps them, with role "station", for drawing.
    With bare `roles` (cad/ calls it this way, for where the positions are): all 36 positions, no trays, no station.
    Such a list is not a machine: `Twin` needs a layout, and one with a photo station.
    With neither: `P.ENCLOSED_LAYOUT`, the one machine.
    """
    if layout is None:
        layout = P.Layout("bare roles", roles) if roles is not None else P.ENCLOSED_LAYOUT
    wall = wall or P.MVP_WALL
    layout = wall.layout(layout)
    pockets = []
    for pid in range(1, wall.positions + 1):
        col, row, level = wall.position(pid)
        role = "station" if pid in layout.station else layout.roles.get(pid, "storage")
        if role != "station" or with_station:
            pockets.append(Pocket(pid, f"L{level}-R{row}-C{col}", role, capacity, col, row, level, tray=pid in layout.trays))
    return pockets


FAULTS = ("missed", "double", "jam", "blocked", "unseated", "no_trigger")
_NEW_FAULTS = ("blocked", "unseated", "no_trigger")     # drawn only when their rate is not zero, so older seeded runs keep their random stream
COVER_COMMANDS = ("home", "park", "goto_pocket", "goto_station", "touch", "lift", "cal_touch", "tray_release", "measure_wall")
# ^ the commands that move a motor, so refuse E_COVER_OPEN before anything else while the cover loop is open (ICD-03
#   section 1 "The cover loop", machine.cfg; T-0229). GRIP, RELEASE, LIGHTS, SET_POCKET_OFFSET, SET_LEVEL_OFFSET still work.
TRAVEL_COMMANDS = ("park", "goto_pocket", "goto_station", "tray_release", "measure_wall", "cal_touch")   # commands that move the track
COMMANDS = ("home", "park", "goto_pocket", "goto_station", "touch", "grip", "release", "lift", "lights", "set_pocket_offset",
            "tray_release", "measure_wall", "cal_touch", "set_level_offset")
PROBE_COMMANDS = ("touch", "cal_touch")   # the commands that probe, so can fail with Klipper's probe messages
LOOK_COMMANDS = ("goto_pocket", "goto_station", "tray_release", "cal_touch")   # those that go by way of `_GOTO`, so may look at the track on
                                         # a level change (machine.cfg `_TRACK_LOOK`); PARK and MEASURE_WALL do not
PROPOSED_COMMANDS: tuple = ()   # in the twin but not yet in ICD-03 section 1. MEASURE_WALL went into ICD-03 with T-0169.
                                         # test_icd.py holds the lists together


class Twin:
    def __init__(self, pockets: list[Pocket] | None = None, params: P.Params | None = None, layout: P.Layout | None = None,
                 wall: P.Wall | None = None, columns: int | None = None, build: B.BuildErrors | None = None,
                 build_seed: int = 0):
        """`wall` (or just `columns`, numbered as `wall` or ICD-01 says) sets the width and numbering (ADR-0027, T-0163);
        left out, the MVP as ICD-01 numbers it, by column. A `layout` is given in ICD-01's ids, the same at every width.
        `build` (T-0131): the wall as built, its errors drawn from `build_seed` (`build_with`); left out, the drawing."""
        self.params = params or P.Params(faults=P.FaultRates())
        wall = wall or P.MVP_WALL
        if columns is not None:
            wall = P.Wall(columns, wall.numbering)
        self.wall = wall
        if layout is None:
            if pockets is not None:
                raise ValueError("bare pockets do not say where the photo station is: give the layout they were built from")
            layout = P.ENCLOSED_LAYOUT
        if not layout.station:
            raise ValueError(f"layout {layout.name!r} has no photo station: every machine has one (ADR-0013)")
        self._icd01_layout = layout       # as given, in ICD-01's ids: kept so the wall can change between runs
        self.layout = wall.layout(layout)
        self.pockets: dict[int, Pocket] = {p.pocket_id: p for p in (pockets or default_pockets(layout=layout, wall=wall))}
        self.rng = random.Random(self.params.seed)
        self._station_rng = random.Random(f"{self.params.seed} station")   # the station's placing errors: drawn apart, so older
                                                                           # seeded runs keep their random stream (T-0314)
        self.homed = False
        self.probe_locked = False         # a TOUCH failed and left the lift's frame shifted: motion refuses E_NOT_HOMED until HOME (T-0109)
        self.at: int | None = None        # pocket the head is over; None = in the well, or over the station
        self.at_station = False           # head holding the cup over the photo station
        self.lit = False                  # station lights on
        self.station_visits = 0           # ground truth: arrivals at the station. A held card hangs the same for every picture of one visit (T-0608)
        self.level = P.BLOCKS_HIGH - 1    # level the lift is at; it changes only in the well (ADR-0016). HOME and PARK end at the top
        self.x_mm = 0.0                   # track position, motion frame: 0 is the well
        self.y_mm = 0.0                   # head position along the beam, motion frame: 0 is its corridor end (home)
        self.depth_mm = 0.0               # how far the cup is below travel height (0 unless `down`)
        self.over_pocket = False          # machine.cfg `_CC.at == 2`: arrived by GOTO_POCKET, so TOUCH is allowed (not after TRAY_RELEASE)
        self._offsets: dict[int, tuple[float, float]] = {}   # SET_POCKET_OFFSET: the firmware's saved variables, kept across restarts
        self.misplaced: dict[int, tuple[float, float]] = {} # ground truth: where a pocket really is against its drawing (tests set it)
        self._level_dz: dict[int, float] = {}                # SET_LEVEL_OFFSET: the firmware's saved `l<level>_dz`, kept across restarts
        self.track_slips = 0                                # machine.cfg's saved `track_slips`: stalls HOME or a look has found; kept across restarts (T-0390)
        self.track_off_mm = 0.0                             # ground truth: the cart is this far right of where the firmware has it (a stall; 0 after HOME or a look)
        self.bridge_turn_mm = 0.0                           # ground truth: a jam turned the cart bridge: the cup's X shift at the front row
        self._stall: tuple[int, float] | None = None        # `stall_track`: the next track move jams
        self._track_known = False                           # machine.cfg `_TRACK` KEPT: the motor has been on since the last HOME
        self._track_home_failed = False                     # machine.cfg `_TRACK` FAILED: an earlier HOME or look never found the X switch
        self.look_every = P.TRACK_LOOK_EVERY                # machine.cfg `_TRACK.look_every`: which level change with the pump off looks (0: none)
        self._level_changes = 0                             # machine.cfg `_TRACK.changes`: those since the track was last homed
        self.track_looks = 0                                # ground truth: looks that found the switch (T-0520)
        self._look_says: list[str] = []                     # `fail_next`'s queue of the command under way, when its next look is to fail
        self.built = B.Built()                              # ground truth: the wall as built (lead-ins, bin heights); the drawing until build_with
        self.cal_down = False             # machine.cfg `_CC.at == 4`: down at a CAL_TOUCH's trip; the travel commands rise first
        self.last_probe_z: float | None = None   # Z_motion where the switch last tripped (probe.last_probe_position, ICD-03 section 2)
        self.idle_s = 0.0                 # seconds since the last command (ICD-03 section 4)
        self.landed_on = ""               # ground truth: the part of the head the last CAL_TOUCH came down on (`Built.meets`)
        self.body_hits: list[tuple] = []  # ground truth: (pocket, dx, dy) of every CAL_TOUCH that put the head's body on a wall (T-0516)
        self._surface_mm = 0.0            # ground truth: noise-free height of what the cup last came down on, above the floor
        self.time_by: dict[str, float] = {}   # clock_s split by cause: track, reach, lift, touch, grip, release, photo, press, home
        self.well_trips = 0               # level changes made, each a detour through the well
        self.path: list[tuple[float, float, int]] = []   # corners of the last travel, motion frame (x, y, level): what the demo replays
        self.carry_track_ys: list[float] = []            # ground truth: cup Y at each track or lift move made with the pump on
        self.trays: dict[int, float] = {p.pocket_id: 0.0 for p in self.pockets.values() if p.tray}   # mm out of the front face
        self.hang_mm = (0.0, 0.0)         # ground truth: where the held card sits against the cup's centre (x, y), because the cup was not over
                                          # its pile's real centre when it picked (T-0493): the pick's chance error and a tray left out are in it (T-0518)
        self._on_mouth = False            # the held card is resting on a blocked mouth, not on the stack
        self.down = False                 # head lowered until the switch triggered
        self.pump = False                 # pump on and cup connected to it (GRIP); False = vented (RELEASE)
        self.held: list[Card] = []        # on the cup, bottom first: the last item is the one the cup touches
        self.lost: list[Card] = []        # dropped outside any pocket, or loose in the bay of a tray that was out (T-0397)
        self.clock_s = 0.0
        self.xy_error_mm = (0.0, 0.0)     # ground truth: where the head really is relative to the pocket's (or the station's) centre
        self.events: list[tuple] = []     # ground truth log: (kind, pocket_id, card uids)
        self._forced: list[str] = []
        self._next_uid = 1
        self.seams_mm: list[float] = [0.0] * wall.columns   # ground truth: what each column's right-hand joint (the last: to the
                                                             # cap) adds, counted in rack teeth, to the travel to anything reached with
                                                             # the pinion beyond it: the striker, and every pocket placed from a later
                                                             # rack (`seam_shift_mm`; tests set it; ADR-0027 section 2 and Amendment 1)
        self.backlash_mm = P.RACK_BACKLASH_MM                # ground truth: the rack's backlash as built (tests set it within
                                                             # P.RACK_BACKLASH_RANGE_MM); read by MEASURE_WALL (`measure_wall`) and by
                                                             # an arrival made moving left (`backlash_lag_mm`, T-0224)
        self.x_dir = -1                   # ground truth: the direction of the track's last move (+1 right, -1 left; homing ends left)
        self.arrive_over_mm = M.LIMITS.arrive_over   # the firmware's one-sided arrival (machine.cfg `arrive_over`, T-0224);
                                                     # 0 makes the paths of before T-0224, for the tests that show what it buys
        self.held_y_max_mm = M.LIMITS.held_y_max     # the firmware's held-card reach limit (machine.cfg `held_y_max`); a test lowers
                                                     # both to see a public command refused (T-0367)
        self.detached: list[dict] = []    # ground truth: columns taken off, with their cards (`remove_column`)
        self.wall_travel_mm: float | None = None   # what the last MEASURE_WALL read; None before one, or when nothing tripped
        self._wall_columns = 0            # machine.cfg `_CC.wall_columns` (ICD-03 section 2): see `wall_columns` (T-0245)
        self.last_wall_plan: M.WallPlan | None = None   # the last MEASURE_WALL's moves and clocks (`movetime.measure_wall_plan`)
        self.cover_open = False           # the cover loop (ICD-02 section 6, `gcode_button cover_loop`): True while a lid, a back
                                          # cover or the end cap is off; `open_cover`, `close_cover` (T-0229)
        self._cover_during: str | None = None   # `open_cover(during="measure_wall")`: the loop opens during the next search
        # Klipper, its board, the USB cable between them, and Moonraker in front (ICD-03 section 3 c; T-0100, T-0381)
        self._state = "ready"             # /printer/info `state` (ICD-03 section 2): "ready", "startup", "error" or "shutdown"
        self._message: str | None = None  # its `state_message`; None while "ready"
        self.cable_in = True              # the board's USB cable (`unplug_usb`, `plug_in_usb`)
        self._board = "running"           # "running" with Klipper's configuration, "shut_down", or "blank" (reset, or its power was off)
        self._link_up = True              # Klipper is talking to the board
        self._knows_board = True          # Klipper has read who the board is since it last started, so it has a reset command for it
        self._start: tuple[str, float] | None = None    # Klipper is starting: which request began it, and at what `clock_s`
        self.start_in_time = False        # True: with the board there a start reads "startup" for FIRMWARE_RESTART_S of `wait`; False: the
                                          # restart returns with it over. With no board it always lasts KLIPPER_LOOKS_S of `wait`
        self.variables_ok = True          # False: Klipper cannot read its saved variables' file, and will not start on it
        self.silent = False               # Moonraker answers nothing about Klipper (T-0340), until `restart_klipper_process`
        self.stale_reads = 0              # after a restart was asked for, this many reads of `state` still serve the old one
        self._stale: list | None = None   # [reads left, state, message]
        self._fail: dict[str, list[str]] = {}   # fail_next: queued failures per command
        self._probe_fault: str | None = None    # a probe error queued for the touch in progress
        self._idle_fired = False          # idle_timeout has fired since the last command
        self._check_reach()
        if build is not None:
            self.build_with(build, build_seed)

    # ---- setup and ground truth (tests only) ---------------------------------------------------

    def load(self, pocket_id: int, printings: list[str]) -> list[Card]:
        """Put cards on a pocket by hand, bottom first (for example the stack a person drops in the input)."""
        cards = []
        for printing in printings:
            cards.append(Card(self._next_uid, printing))
            self._next_uid += 1
        self.pockets[pocket_id].stack.extend(cards)
        return cards

    def build_with(self, errors: B.BuildErrors, seed: int = 0) -> B.Built:
        """Make the wall the one a person built (T-0131): every bin shifted, turned and scaled, levels high or low, every
        pocket wall its own lead-in, drawn from `seed` within `errors` (`as_built.py`; `B.ASSUMED` is calibration_sim's
        range). Sets `misplaced` from it. The firmware knows none of it: its offsets are untouched."""
        self.built = B.build(self.wall, tuple(self.layout.trays), errors, seed)
        self.misplaced = dict(self.built.misplaced)
        return self.built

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

    def stall_track(self, pole_pairs: int = 1, turn_mm: float = P.BRIDGE_TURN_MM) -> None:
        """The next track move jams (T-0390; ICD-03 section 4): the motor loses `pole_pairs` whole pole pairs and the shove turns
        the cart bridge, `turn_mm` at the front row. No command fails. The cart stays that far off until HOME or a look
        on a level change (`_look`) counts the stall in `track_slips`; the bridge stays turned until every pocket is calibrated again (or a person squares it)."""
        self._stall = (pole_pairs, turn_mm)

    def _jams(self, direction: int) -> None:
        if self._stall is not None:
            (pairs, turn), self._stall = self._stall, None
            self.track_off_mm -= direction * pairs * P.TRACK_POLE_PAIR_MM      # it falls short of where it was sent
            self.bridge_turn_mm -= direction * turn
            self.events.append(("track_stall", None, ()))

    def _cart_off_mm(self) -> float:
        """Ground truth: how far right of where the firmware has it the cup stands, by a stall and by a turned bridge."""
        lever = P.BRIDGE_LEVER_REAR_MM + self.y_mm - P.REACH_HOME_TO_REAR_ROW_MM
        return self.track_off_mm + self.bridge_turn_mm * lever / (P.BRIDGE_LEVER_REAR_MM + P.PITCH_Y_MM)

    def _track_homed(self) -> None:
        """machine.cfg `_TRACK`, straight after the track has found its switch."""
        if (self._track_known and abs(self.track_off_mm) >= P.TRACK_SLIP_MM) or self._track_home_failed:
            self.track_slips += 1
        self.track_off_mm, self._track_known, self._track_home_failed = 0.0, True, False
        self._level_changes = 0                        # any count starts the number again

    def _look(self) -> None:
        """machine.cfg `_TRACK_LOOK` (T-0494, T-0520; ICD-03 section 4): the cart is in the well, the cup is empty and the lift is about to
        change level. Every `look_every`th such change homes the track alone, which counts a stall and ends it. A switch that is not
        found (only when `fail_next` asks for it) fails the command as a failed HOME does, the lift where it was. machine.cfg also skips
        the look with the cover loop open, which here cannot happen inside a travel."""
        self._level_changes += 1
        if not self.look_every or self._level_changes < self.look_every:
            return
        if self._look_says:
            said = self._look_says.pop(0)
            self._charge("look", M.look_s() if said == HOME_STILL_TRIGGERED_X else M.track_search_s())
            self._inject("home", said)
        self._charge("look", M.look_s())
        self.track_looks += 1
        self._track_homed()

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
        self.built.tray_dz.pop(pocket_id, None)          # the cup would meet the bay's floor now, which has no seat error
        self.events.append(("tray_pulled", pocket_id, ()))

    def push_tray(self, pocket_id: int, seat_dz: float | None = None) -> bool:
        """A person pushes a tray shut. Returns whether it latched; the `unseated` fault leaves it TRAY_UNSEATED_MM out.
        Each push is a new seating: the tray, floor and walls, sits a little higher or lower than it first did, drawn within
        `BuildErrors.tray_z_mm` (TH-Y3, T-0368; 0 unless the wall was built with one), or exactly `seat_dz` where a test says so."""
        self._need_tray(pocket_id)
        missed = self._draw("unseated")
        self.trays[pocket_id] = P.TRAY_UNSEATED_MM if missed else 0.0
        self.built.seat_tray(pocket_id, seat_dz)
        self.events.append(("tray_unseated" if missed else "tray_seated", pocket_id, ()))
        return not missed

    # ---- the wall grows or shrinks between runs (ADR-0027 section 3; T-0163). A person's acts, like `pull_tray` -----------

    wall_closed = True                    # ground truth: the end cap is on (False while a person has it off)

    def add_column(self, column: dict | None = None) -> None:
        """A person adds a column at the right-hand end and puts the cap back (ADR-0027 section 3, steps 1 to 5): a new,
        empty one, or one taken off earlier (`column`, from `detached`, cards and all). The motors lose their hold when
        the cover loop opens, so the twin is not homed after; the service homes and runs `measure_wall`.

        The new grid positions get this wall's numbering. By column (ADR-0027) every existing pocket keeps its id and its
        saved offset; by row (ICD-01 before T-0166) every pocket on the wall is renumbered and the firmware's saved offsets, kept
        by id, now point at other pockets: the reason the ADR numbers by column."""
        self._person_changes_wall(self.wall.columns + 1)
        new = P.Wall(self.wall.columns + 1, self.wall.numbering)
        cards = column["stacks"] if column else {}
        if column:
            self.detached.remove(column)
        self._rebuild(new, keep=lambda c: c, added={new.columns - 1: cards})
        self.seams_mm.append(column["seam_mm"] if column else 0.0)
        self.close_cover()                            # the cap back on (step 5)

    def remove_column(self, column: int | None = None) -> dict:
        """A person takes a column off (the last, or a middle one, the ones to its right pushed up against the rest) and
        puts the cap back. Its cards go with it: they are in no pocket of the machine and not lost (`detached`). Column 0
        and 1 are the starter and do not come off. Returns the detached column, for `add_column`."""
        n = self.wall.columns
        column = n - 1 if column is None else column
        if not P.COLUMNS_MIN <= column < n:
            raise ValueError(f"column {column} cannot come off a {n}-column wall: 0 and 1 are the starter")
        self._person_changes_wall(n - 1)
        taken = {(p.col % P.POCKET_COLS_PER_BLOCK, p.row, p.level): list(p.stack)
                 for p in self.pockets.values() if p.column == column and p.stack}
        if any(p.lodged for p in self.pockets.values() if p.column == column):
            raise ValueError(f"column {column} has a card lodged in a mouth: clear it first")
        out = {"stacks": taken, "seam_mm": self.seams_mm[column]}
        self.detached.append(out)
        del self.seams_mm[column]
        self._rebuild(P.Wall(n - 1, self.wall.numbering), keep=lambda c: None if c == column else c - (c > column), added={})
        self.events.append(("column_removed", None, tuple(c.uid for s in taken.values() for c in s)))
        self.close_cover()
        return out

    # ---- the cover loop (ICD-02 section 6; ICD-03 section 1 "The cover loop" and section 4; machine.cfg; T-0229) -------

    def open_cover(self, during: str | None = None) -> None:
        """A person lifts a lid, a back cover or the end cap: the cover loop opens. Klipper runs `cover_loop`'s press_gcode
        between commands, so a command already running has finished (ICD-03: "a command already running finishes"; the
        twin's commands are whole, so opening between two calls is that case). Then the head holds where it is, motors on,
        the pump as it was; it counts as not homed and the measured wall as unknown (`wall_columns` 0). So a RELEASE sent next
        lays the card on the pile the cup rests on, and a GRIP there takes the top card when HOME raises the lift (T-0314).
        Every motor command refuses `E_COVER_OPEN` first until `close_cover`, and `E_NOT_HOMED` after it until `HOME`.

        `during="measure_wall"`: the loop opens during the next MEASURE_WALL instead, which machine.cfg's `_WALL_COVER`
        reads after every settle: the search stops where it is (after the run out to the starter's window, here), refuses
        `E_COVER_OPEN` and does not go back to the well. No other command reads the loop while it runs."""
        if during is not None:
            if during != "measure_wall":
                raise ValueError("only MEASURE_WALL reads the cover loop while it runs; open it after the command instead")
            self._cover_during = during
            return
        self._open_cover_now()

    def close_cover(self) -> None:
        """The person puts the cover back: the loop closes. Nothing else changes: `HOME`, then `MEASURE_WALL` (ADR-0027
        section 6), before anything moves again."""
        if self.cover_open:
            self.cover_open = False
            self.events.append(("cover_closed", None, ()))

    def _open_cover_now(self) -> None:
        if self.cover_open:
            return
        self.cover_open = True
        # press_gcode: `_CC` level -1, at 0, wall_columns 0. That is what the firmware believes; the head holds where it is
        # (ICD-03 section 4), so `at`, `at_station`, `down` and `cal_down`, where it really is, stay until HOME (T-0314)
        self.homed, self.over_pocket, self._wall_columns = False, False, 0
        self.events.append(("cover_opened", self.at, tuple(c.uid for c in self.held)))

    def _need_cover_closed(self) -> None:
        if self.cover_open:
            raise MotionError("E_COVER_OPEN")

    def _person_changes_wall(self, columns: int) -> None:
        if not P.COLUMNS_MIN <= columns <= P.COLUMNS_MAX:
            raise ValueError(f"a wall has {P.COLUMNS_MIN} to {P.COLUMNS_MAX} columns (ADR-0027), not {columns}")
        if self.x_mm != 0.0 or self.down or self.held:
            raise ValueError("park the retriever in the tower with an empty cup first (ADR-0027 section 3, step 1)")
        if not self.cover_open:                       # the cap comes off: the loop opens (ADR-0027 section 3, step 2)
            self.open_cover()

    def _rebuild(self, wall: P.Wall, keep, added: dict) -> None:
        """Lay the pockets out again for `wall`. `keep(column)` is where an old column now is (None: gone); `added` maps a
        new column to the stacks it arrives with, keyed (k, row, level). Stacks, lodged cards and the ground-truth
        misplacement move with their bins; the firmware's saved offsets stay with their ids."""
        old = list(self.pockets.values())
        old_wall, old_trays, moved_misplaced = self.wall, self.trays, {}
        self.wall, self.layout = wall, wall.layout(self._icd01_layout)
        self.pockets = {p.pocket_id: p for p in default_pockets(layout=self._icd01_layout, wall=wall,
                                                                capacity=next(iter(self.pockets.values())).capacity)}
        here = {(p.col, p.row, p.level): p for p in self.pockets.values()}
        for p in old:
            c = keep(p.column)
            if c is None:
                continue
            q = here[(c * P.POCKET_COLS_PER_BLOCK + p.col % P.POCKET_COLS_PER_BLOCK, p.row, p.level)]
            q.stack, q.lodged = p.stack, p.lodged
            if p.pocket_id in self.misplaced:
                moved_misplaced[q.pocket_id] = self.misplaced[p.pocket_id]
        for c, stacks in added.items():
            for (k, row, level), cards in stacks.items():
                here[(c * P.POCKET_COLS_PER_BLOCK + k, row, level)].stack = list(cards)
        self.misplaced = moved_misplaced
        # A changed wall keeps its pockets' places (misplaced, above) and its levels' heights; each bin's own height and its
        # walls' lead-ins go back to the drawing (judgment call, finding T-0131: build_with again for a fresh build)
        self.built = B.Built(errors=self.built.errors, lip_r=self.built.lip_r, level_dz=dict(self.built.level_dz), seats=self.built.seats,
                             tray_dz={wall.pocket_id(*old_wall.position(t)): dz for t, dz in self.built.tray_dz.items()})
        self.trays = {wall.pocket_id(*old_wall.position(t)): out for t, out in old_trays.items()}   # trays are in column 0
        self.homed, self.at, self.at_station, self.over_pocket, self.lit = False, None, False, False, False
        self.wall_travel_mm, self._wall_columns = None, 0   # the cover loop opened: machine.cfg forgets the count
        self.events.append(("wall_changed", None, ()))
        self._check_reach()

    # ---- the firmware's count of the wall (ICD-03 section 2 `_CC.wall_columns`; machine.cfg since T-0223; T-0245) -----

    @property
    def wall_columns(self) -> int:
        """What `_CC.wall_columns` reads: the column count the last `measure_wall` found since the firmware started, else
        0. It is 0 at start-up, after `power_loss` and `firmware_restart` (Klipper starts again with every `_CC` variable
        at its config value; a `shutdown` keeps it until the restart), after the cover loop opens (`add_column`,
        `remove_column`: machine.cfg's `cover_loop` press_gcode), and from the start of a `measure_wall` until it counts,
        so a refused count leaves 0. While it is 0, `goto_pocket` and `cal_touch` are held to the two-column starter's
        wall (`x_max`), as machine.cfg's `_GOTO` and `CAL_TOUCH` are."""
        return self._wall_columns

    @property
    def x_max(self) -> float:
        """machine.cfg's bound on X for `_GOTO` and `CAL_TOUCH` (T-0223): the last pocket column of the counted wall, or of
        the starter's (`wall_min`, 2 columns) before a count, plus `x_over` (`AXIS_OVERTRAVEL_MM`, 3 mm)."""
        wc = self._wall_columns or P.COLUMNS_MIN
        return P.WELL_TO_FIRST_COLUMN_MM + P.PITCH_X_MM * (wc * P.POCKET_COLS_PER_BLOCK - 1) + P.AXIS_OVERTRAVEL_MM

    # ---- failures on demand and the firmware's shutdown (T-0100; ICD-03 section 3) ------------------------------------

    def fail_next(self, command: str, error: str) -> None:
        """Make the next call of `command` fail with `error`, whatever the rates say. Queued per command, used once.

        - an `E_` name of ICD-03 section 3 (a): refused before anything moves, the pump as it was;
        - `HOME_NO_TRIGGER`, `HOME_STILL_TRIGGERED` (the lift's switch) and the same two with `_X` (the track's), for `home`: Klipper switches the
          motors off, position unknown, not homed; a held card stays on the cup (the pump is not a motor);
        - the track's two (`LOOK_MESSAGES`) for a command of `LOOK_COMMANDS`: its next **look** at the track says so (`_look`). A call that
          does not look is carried out and leaves the failure waiting; a test that wants it at once sets `look_every = 1`;
        - `NO_TRIGGER`, `TRIGGERED_PRIOR`, `SAMPLES_EXCEED` (only `touch`; the first two also `cal_touch`): as the natural
          fault would, frame shifted after;
        - `OUT_OF_RANGE`, `MUST_HOME` (travel commands): Klipper's guard, nothing moved, the firmware still ready;
        - `LOST_COMMS` or `EMERGENCY_STOP` (any command): the firmware shuts down during the command (`shutdown`)."""
        if command not in COMMANDS:
            raise ValueError(f"unknown command {command!r}")
        ok = (error in ERROR_NAMES or error in SHUTDOWN_MESSAGES or (error in HOME_MESSAGES and command == "home")
              or (error in LOOK_MESSAGES and command in LOOK_COMMANDS)
              or (error in PROBE_MESSAGES and command in PROBE_COMMANDS) or (error in GUARD_MESSAGES and command in TRAVEL_COMMANDS))
        if not ok:
            raise ValueError(f"{command} cannot fail with {error!r}")
        self._fail.setdefault(command, []).append(error)

    def shutdown(self, message: str = LOST_COMMS, mid_travel: bool = False) -> None:
        """The firmware shuts down (ICD-03 section 3 c): lost contact with the board, a driver fault, an emergency stop.
        The board's outputs go off, so pump, valve and lights stop and a held card falls by `power_loss`'s rule (onto the
        stack if the cup rested on it, into the mouth over a pocket, lost in the well or over the station). Position is
        lost. With `mid_travel` the head had already left where it was: a card falls between pockets and is lost
        [assumed: it lands on the wall tops or in the corridor, in no pocket]. Every command then raises
        `FirmwareShutdown` until a restart; the state reads "shutdown". `LOST_COMMS` here is a board that lost its power
        for a moment and is back, blank; one that only lost its USB cable is `unplug_usb` (T-0381). After any other
        message the board itself is shut down and waits for a reset. Klipper keeps the first message of a shutdown."""
        if mid_travel:
            self.at, self.at_station, self.over_pocket = None, False, False
        self._klipper_down(message)
        self._outputs_off()
        self._board = "blank" if message == LOST_COMMS else "shut_down"
        self._link_up = self._link_up and message != LOST_COMMS

    def _klipper_down(self, message: str) -> None:
        """Klipper goes to "shutdown". The message is replaced only when it said `ready` or `startup`: Klipper that could not
        start keeps its reason under an emergency stop [measured: CI job 158676619040, T-0349]."""
        self._track_known = self._track_home_failed = False       # what `_TRACK` knows goes with Klipper's restart
        self.events.append(("shutdown", self.at, tuple(c.uid for c in self.held)))
        self.homed, self.probe_locked, self.over_pocket = False, False, False
        if self._state in ("ready", "startup"):
            self._message = message
        self._state = "shutdown"

    def _outputs_off(self) -> None:
        self._vent()
        self.lit = False

    def emergency_stop(self) -> None:
        """Moonraker's `POST /printer/emergency_stop` (ICD-03 section 3 c): a shutdown the service asks for. It reaches the
        board only over a link that is up: with the USB cable out the pump runs on and a card stays on the cup (T-0381)."""
        self._answers()
        if self._link_up:
            self.shutdown(EMERGENCY_STOP)
        else:
            self._klipper_down(EMERGENCY_STOP)

    # ---- the board and its USB cable (ICD-03 section 3 c; T-0381) ----------------------------------------------------------
    # Klipper, the board and the cable fail separately. What each did is from the pinned Klipper run in CI with its
    # Linux-process board and a cable that could be pulled (findings T-0340, T-0349, T-0353), not from a real board.

    def unplug_usb(self, mid_travel: bool = False) -> None:
        """The board's USB cable comes out and nothing else does: Klipper shuts down (`LOST_COMMS`), but the board does not
        know it. Its outputs stay as they were, so the pump runs and a card stays on the cup, until a restart of Klipper
        reaches the board again [measured: CI job 158687557702]. `mid_travel`: as in `shutdown`, though the card is still held."""
        self.cable_in = False
        if not self._link_up:
            return
        if mid_travel:
            self.at, self.at_station, self.over_pocket = None, False, False
        self._link_up = False
        if self._state == "ready":
            self._klipper_down(LOST_COMMS)

    def plug_in_usb(self) -> None:
        """The cable is back. Klipper that is still looking for its board finds it; any other needs a restart."""
        self.cable_in = True
        self._klipper_looks()

    def board_loses_power(self) -> None:
        """The board alone goes off and on again (the Pi stays up): outputs off, a held card drops, and it comes back blank."""
        if self._link_up:
            self._link_up = False
            if self._state == "ready":
                self._klipper_down(LOST_COMMS)
        self._board = "blank"
        self._outputs_off()

    def board_shuts_down(self) -> None:
        """The board, with its cable out, shuts itself down and keeps its power: outputs off, a held card drops, and it wants a
        reset. With the cable in Klipper hears of it: `shutdown`."""
        if self._link_up:
            raise ValueError("the cable is in: use shutdown(message)")
        self._board = "shut_down"
        self._outputs_off()

    # ---- what Moonraker answers about Klipper (ICD-03 sections 2 and 3 c; T-0381) --------------------------------------------

    def _answers(self, limit_s: float = P.READ_LIMIT_S) -> None:
        """Moonraker gone silent (`silent`): the caller waits its whole limit, then has no answer."""
        if self.silent:
            self.wait(limit_s)
            raise TimeoutError(f"no answer in {limit_s:g} s")

    @property
    def state(self) -> str:
        """`/printer/info` `state`: "ready", "startup", "error" or "shutdown". Raises `TimeoutError` while `silent`."""
        self._answers()
        if self._stale:
            self._stale[0] -= 1
            old = self._stale[1]
            if self._stale[0] <= 0:
                self._stale = None
            return old
        return self._state

    @state.setter
    def state(self, value: str) -> None:
        self._state = value

    @property
    def shutdown_message(self) -> str | None:
        """`/printer/info` `state_message`: Klipper's own words, None while it is `ready`."""
        self._answers()
        return self._stale[2] if self._stale else self._message

    @shutdown_message.setter
    def shutdown_message(self, value: str | None) -> None:
        self._message = value

    def _served(self, saved: dict) -> dict | None:
        """`save_variables` reads `null` when Klipper could not start (ICD-03 section 2) [measured: CI job 158274648535]; while it is
        starting Moonraker refuses the question, which the twin answers with None too [assumed the same to the service]."""
        return None if self._state in ("startup", "error") else saved

    @property
    def offsets(self) -> dict[int, tuple[float, float]] | None:
        """The saved `p<id>_dx`, `p<id>_dy` as the service reads them: None, "not known", while Klipper has not started."""
        return self._served(self._offsets)

    @property
    def level_dz(self) -> dict[int, float] | None:
        """The saved `l<level>_dz`, as `offsets`."""
        return self._served(self._level_dz)

    # ---- restarts (ICD-03 section 3 c; T-0100, T-0381) -----------------------------------------------------------------------

    def firmware_restart(self) -> None:
        """Moonraker's `POST /printer/firmware_restart`, the recovery from a shutdown (ICD-03 section 3 c): reset the board,
        then start Klipper again. A reset that reaches the board switches its outputs off (a held card falls); the saved
        variables (the pocket offsets) are kept; nothing moves until `home()`. With the link down the reset cannot be sent.
        If Klipper does not even know who the board is it pulls the port's reset line, and with no port there it fails before
        it closes Moonraker's connection: Moonraker is `silent` from then on (T-0340)."""
        self._restart("firmware_restart")

    def restart(self) -> None:
        """Moonraker's `POST /printer/restart` (T-0381): start Klipper again and leave the board alone. Once Klipper has
        reached it, every output is set to its starting value, so a held card falls then. A board that is shut down stays so:
        the state is `error`."""
        self._restart("restart")

    def _restart(self, how: str) -> None:
        self._answers()
        if self.stale_reads:
            self._stale = [self.stale_reads, self._state, self._message]
        if how == "firmware_restart":
            if not self.cable_in and not self._knows_board:
                self.silent = True
            elif self.cable_in and self._link_up:
                self._board = "blank"
                self._dropped_by_restart()
        self._start_klipper(how)

    def restart_klipper_process(self) -> None:
        """`sudo systemctl restart klipper`, or the Pi off and on: a new Klipper process, which Moonraker hears again. What the
        service runs first moves a variables file Klipper cannot read aside, so nothing is stored any more (T-0348)."""
        if not self.variables_ok:
            self._offsets, self._level_dz, self.track_slips, self.variables_ok = {}, {}, 0, True
        self.silent, self._stale = False, None
        self._start_klipper("klipper_process")

    def _dropped_by_restart(self) -> None:
        if self.held or self.pump:
            self.events.append(("dropped_by_restart", self.at, tuple(c.uid for c in self.held)))
        self._outputs_off()

    def _start_klipper(self, how: str) -> None:
        self.events.append((how, None, ()))
        self._track_known = self._track_home_failed = False
        self._level_changes = 0
        self.homed, self.probe_locked, self.over_pocket, self.idle_s = False, False, False, 0.0
        self._idle_fired = False
        self._wall_columns = 0                         # Klipper starts again: `_CC.wall_columns` at its config value (T-0245)
        self._link_up = self._knows_board = False
        self._state, self._message, self._start = "startup", STARTING, (how, self.clock_s)
        if self.cable_in and not self.start_in_time and how != "klipper_process":
            self._charge("restart", P.FIRMWARE_RESTART_S)
        self._klipper_looks()

    def _klipper_looks(self) -> None:
        """A start in progress, looked at when time has passed or the cable went in: is it over, and how did it end?"""
        if self._start is None:
            return
        how, since = self._start
        if not self.variables_ok:                      # read before Klipper looks for its board
            self._start_ends("error", BAD_VARIABLES)
        elif not self.cable_in:
            if self.clock_s - since >= P.KLIPPER_LOOKS_S:
                self._start_ends("error", NO_BOARD)
        elif not self.start_in_time or self.clock_s - since >= P.FIRMWARE_RESTART_S:
            self._link_up = self._knows_board = True
            if self._board == "shut_down":
                self._start_ends("error", BOARD_IS_SHUT_DOWN)
            elif self._board == "running" and how == "firmware_restart":     # the reset was asked for and never arrived
                self._start_ends("error", NO_RESET)
            else:
                self._start_ends("ready", None)
                if self._state == "ready":
                    self._board = "running"
                    self._dropped_by_restart()         # every output at its starting value

    def _start_ends(self, state: str, message: str | None) -> None:
        """An emergency stop that came during the start stands: Klipper stays `shutdown`, with the stop's message."""
        self._start = None
        if self._state == "startup":
            self._state, self._message = state, message

    def _inject(self, command: str, error: str) -> None:
        """Act out a failure `fail_next` queued for this command (called once its own refusals, if any, are past)."""
        if error in ERROR_NAMES:
            raise MotionError(error, "injected (fail_next)")
        if error in SHUTDOWN_MESSAGES:
            self.shutdown(error, mid_travel=command in TRAVEL_COMMANDS)
            raise FirmwareShutdown(error)
        if error in HOME_MESSAGES:                     # Klipper's homing.py switches the motors off
            self.homed, self.probe_locked, self.over_pocket, self.at, self.at_station = False, False, False, None, False
            self._track_known, self._track_home_failed = False, self._track_home_failed or error in LOOK_MESSAGES
            self.events.append(("home_failed", None, ()))
            raise KlipperError(error)
        if error in GUARD_MESSAGES:
            raise KlipperError(error)
        self._probe_fault = error                      # a probe error: `touch` acts it out where it would happen

    def power_loss(self) -> None:
        """Mains goes. Pump and valve drop out, so a held card falls where the head is: onto the stack if the cup was
        resting on it, into the mouth if the head was up over a pocket, and away from any pocket (lost) in the well
        or over the station. The lights go out and the firmware forgets its position. The head stays where it was:
        the lift holds unpowered [assumed, B-002 steps 19-20], so a lowered cup is still down until HOME raises it."""
        self.events.append(("power_loss", self.at, tuple(c.uid for c in self.held)))
        self._outputs_off()
        self._board = "blank"
        self.restart_klipper_process()                 # the Pi and the board start again with mains: the count is gone (T-0245)

    # ---- motion commands -----------------------------------------------------------------------
    # Each refuses in the order machine.cfg checks, so the `E_` name a service sees for a doubly wrong call is the
    # firmware's. Every command resets the idle clock (ICD-03 section 4).

    def home(self) -> None:
        """Safe from any position (ICD-03 section 4, ADR-0020): the lift rises first, so a cup left down in a pocket
        comes out; then the head and the track home, and in the well the lift climbs to the top level. A card still on
        the cup stays there, and a cup gripping a pile takes its top card, as in LIFT (T-0314). Timed as machine.cfg's homing sequence from where the head really is."""
        self._command("home")
        self._need_cover_closed()
        self._charge("home", M.home_s(self.x_mm, self.y_mm, self.depth_mm, P.BLOCKS_HIGH - 1 - self.level))
        self._rise_takes()
        self.y_mm, self.depth_mm = 0.0, 0.0
        self.down, self.at, self.at_station, self.homed, self._on_mouth = False, None, False, True, False
        self.x_dir = -1                                # the track homes into the well moving left
        self.over_pocket, self.probe_locked, self.cal_down = False, False, False
        self.x_mm, self.level = 0.0, P.BLOCKS_HIGH - 1
        self._track_homed()

    def park(self) -> None:
        """PARK: the track to the well, then the lift up to the top level's travel height (machine.cfg). The head
        ends where it was along the beam; with the pump on it is drawn back to the rear row while the track and lift
        move, and reaches forward again after (ADR-0016 Amendment 1)."""
        self._command("park")
        self._need_cover_closed()
        self._need_ready_to_travel()
        self._moves((0.0, self.y_mm, P.BLOCKS_HIGH - 1))      # with the pump on, the travel rule draws the head back first
        self.at, self.at_station, self.over_pocket, self.x_mm, self.level = None, False, False, 0.0, P.BLOCKS_HIGH - 1

    def seam_shift_mm(self, x_mm: float) -> float:
        """Ground truth: how far short of the commanded track position `x_mm` the cart really stops, because the joints
        the pinion has crossed to get there each put the next rack's teeth `seams_mm[j]` further on. Nothing at the well
        or on the first column's first two pockets; joint j from column j's third pocket on (T-0177)."""
        return sum(self.seams_mm[:P.rack_under_pinion(x_mm)])

    def backlash_lag_mm(self) -> float:
        """Ground truth: how far right of where a rightward arrival would put it the cart stands, because its last track
        move was to the left and the pinion turned through the rack's backlash before the cart followed. Every
        calibration (CAL_TOUCH) and MEASURE_WALL meet the rack moving right, so a rightward arrival is the reference and
        its constant share of the backlash is in the stored offsets; with one-sided arrival (T-0224) every pocket is
        reached moving right and this is 0. It is `backlash_mm` only when `arrive_over_mm` is 0 and the pocket was left
        of the cart."""
        return self.backlash_mm if self.x_dir < 0 else 0.0

    def goto_pocket(self, pocket_id: int) -> None:
        """Travel to the travel height above a pocket's calibrated centre (nominal plus its SET_POCKET_OFFSET), by
        way of the well when the pocket is on another level.

        Refuses in machine.cfg `_GOTO`'s order (T-0279): `E_COVER_OPEN`; `E_NOT_HOMED`; an id outside 1 to 48 (bare
        `E_UNKNOWN_POCKET`, even with the head down); the photo station's two grid positions, which have no floor
        (`E_UNKNOWN_POCKET` with CAL_TOUCH's texts, T-0313: `goto_station` goes there); `E_HEAD_DOWN`; with the pump on a
        row past the held-card reach limit (`E_REACH_LIMIT`: neither row is, T-0367); an id past the wall."""
        self._command("goto_pocket")
        self._goto(pocket_id)

    def _goto(self, pocket_id: int, extra: float = 0.0) -> None:
        """machine.cfg's internal `_GOTO POCKET=<id> DY=<mm> AT=2`, which GOTO_POCKET sends with no `DY` (T-0367). `extra` is
        the extra reach past the pocket's calibrated centre: the one way to ask for a move the held-card limit refuses. No
        ICD-03 command asks for any, so nothing but a test calls this with one. The reach is not held to the beam's travel
        here; Klipper answers that with its own `Move out of range`."""
        self._need_cover_closed()
        self._need_homed()
        self._need_an_id(pocket_id)
        self._need_a_floor(pocket_id)
        self._need_head_up()
        self._need_reach((pocket_id - 1) // P.POCKET_COLS_PER_BLOCK % P.POCKET_ROWS_PER_BLOCK, extra)
        pocket = self.pockets.get(pocket_id)
        if pocket is None:
            self._not_on_this_wall(pocket_id, self._offsets.get(pocket_id, (0.0, 0.0))[0])
        dx, dy = self._offsets.get(pocket_id, (0.0, 0.0))
        self._need_on_the_wall(pocket.xyz[0] + dx)
        dy += extra
        self._travel(pocket.xyz[0] + dx, pocket.xyz[1] + dy, pocket.level, pocket_id)
        self.at, self.at_station, self.over_pocket = pocket_id, False, True
        self.xy_error_mm = self._placing_error(pocket_id, dx, dy, self.rng)

    def _placing_error(self, position: int, dx: float, dy: float, rng: random.Random) -> tuple[float, float]:
        """Ground truth: how far the cup, sent to grid position `position`'s drawn centre plus (dx, dy) and now there (`x_mm`),
        is from that position's real centre: a chance part, drawn anew at each visit, and what is the same every time until something is
        calibrated, homed or bent (zero with no build error and no stall)."""
        e = self.params.place_error_mm
        mx, my = self.misplaced.get(position, (0.0, 0.0))      # the position really is here; the head went to nominal + offset,
        short = self.seam_shift_mm(self.x_mm)                  # less what the joints under the pinion's path took (T-0177),
        lag = self.backlash_lag_mm()                           # plus the backlash if it came moving left (none since T-0224)
        x, y = dx - mx - short + lag + self._cart_off_mm(), dy - my
        return rng.uniform(-e, e) + x, rng.uniform(-e, e) + y

    def _over_pile_mm(self, pocket: Pocket) -> tuple[float, float]:
        """Ground truth: how far the cup is from the middle of this pocket's pile and mouth. A tray that stands out has both that much
        further along the reach, which grows to the front (T-0518)."""
        x, y = self.xy_error_mm
        return x, y - self.trays.get(pocket.pocket_id, 0.0)

    def goto_station(self) -> None:
        """Hold the cup over the photo station at the picture height (ADR-0013): its drawn centre plus its stored offset,
        as machine.cfg's `_GOTO` goes there (T-0314). The station is the grid position `layout.station[0]`, which has no
        floor; the camera looks up from the bay below it. `xy_error_mm` is then how far the cup is from the station's real
        centre, made up as a pocket's is; `visible_printing` judges it (T-0335). The picture is the only
        reason to come here, so the wait for it (settle, capture, identification: `movetime.photo_s`) is charged on arrival."""
        self._command("goto_station")
        self._need_cover_closed()
        self._need_ready_to_travel()
        col, row, level = self.station_position
        self._need_reach(row)
        station = self.layout.station[0]
        dx, dy = self._offsets.get(station, (0.0, 0.0))
        self._travel(P.WELL_TO_FIRST_COLUMN_MM + col * P.PITCH_X_MM + dx, P.REACH_HOME_TO_REAR_ROW_MM + row * P.PITCH_Y_MM + dy, level, None)
        self._charge("photo", M.photo_s())
        self.station_visits += 1
        self.at, self.at_station, self.over_pocket = None, True, False
        self.xy_error_mm = self._placing_error(station, dx, dy, self._station_rng)

    def tray_release(self, pocket_id: int) -> None:
        """Go to a tray and press its latch release with the head; the eject springs pop a seated tray TRAY_POP_MM out
        of the front face (ADR-0016). A hand pulls it the rest of the way (`pull_tray`). Pressing a tray that is
        already out does nothing. Refused with the pump on (ICD-03: `E_CARD_HELD`). Afterwards a GOTO_POCKET is needed
        before the next TOUCH. Mechanically unproven until the bench measures the release force and the pop."""
        self._command("tray_release")
        self._need_cover_closed()
        pocket = self.pockets.get(pocket_id)
        if pocket is None or not pocket.tray:
            raise MotionError("E_UNKNOWN_POCKET", "not a tray")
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
        machine.cfg it takes any grid position, the station's included, and moves nothing, so it holds no id to the reach:
        it takes the ids of the counted wall (`wall_columns`), and before a count those of the largest wall a starter
        serves (`COLUMNS_MAX`, ids 1 to 48), whatever this twin's own wall is (machine.cfg since T-0224; T-0264). Its
        `E_UNKNOWN_POCKET` has no text, as machine.cfg's."""
        self._command("set_pocket_offset")
        if not 1 <= pocket_id <= (self._wall_columns or P.COLUMNS_MAX) * P.POSITIONS_PER_COLUMN:
            raise MotionError("E_UNKNOWN_POCKET")
        if abs(dx) > P.MAX_POCKET_OFFSET_MM or abs(dy) > P.MAX_POCKET_OFFSET_MM:
            raise MotionError("E_BAD_PARAMETER", "offset beyond max_offset")
        self._offsets[pocket_id] = (float(dx), float(dy))

    def cal_touch(self, pocket_id: int, dx: float, dy: float) -> float:
        """CAL_TOUCH POCKET=<id> DX=<mm> DY=<mm> (ICD-03 sections 1 and 6, machine.cfg; T-0131): calibration only. Rises if
        down, goes over the pocket's **drawn** centre plus (dx, dy), its stored offset ignored, and touches once as TOUCH
        does from travel height (find at `touch_fast`, rise `touch_back`, measure), bounded the same way. Returns the trip
        in ICD-03's Z_motion, as the firmware leaves it in `_CC.touch_z` (also `touch_z` here).

        What it meets is the wall as built (`as_built.py`): the floor or the stack, a lead-in slope (where the switch trips
        `give` lower) or the land, at the bin's real height, with the touch noise of `Params.touch_noise_mm`. The whole head
        comes down, not the lip alone (T-0516): a post, leg or the spring's tube that lands first trips the switch and its
        height is returned as the lip's; the cage landing first trips nothing: Klipper's "No trigger", and `body_hits`.

        Refuses, in machine.cfg's order: `E_COVER_OPEN`; `E_NOT_HOMED`; `E_UNKNOWN_POCKET` (not a pocket: the photo
        station's two grid positions have no floor to touch; a pocket beyond the counted wall, or before a count beyond the
        starter's, with `_GOTO`'s texts: T-0224, T-0229); `E_CARD_HELD`; `E_BAD_PARAMETER` (beyond half a pitch; outside the axes'
        travel, "outside the reach"). Leaves the head down at the trip; TOUCH is then refused (`E_NOT_AT_POCKET`) until a
        GOTO_POCKET; LIFT, another CAL_TOUCH and every travel command rise first. Klipper's probe errors as TOUCH's."""
        self._command("cal_touch")
        self._need_cover_closed()
        if not self.homed or self.probe_locked:
            raise MotionError("E_NOT_HOMED")
        pocket = self.pockets.get(pocket_id)
        if pocket is None:
            self._need_a_floor(pocket_id)
            self._not_on_this_wall(pocket_id)
        self._need_on_the_wall(pocket.xyz[0])            # a pocket beyond the counted wall, or the starter's (machine.cfg, T-0224)
        if self.pump:
            raise MotionError("E_CARD_HELD")
        if abs(dx) > P.PITCH_X_MM / 2 + 1e-6 or abs(dy) > P.PITCH_Y_MM / 2 + 1e-6:
            raise MotionError("E_BAD_PARAMETER", "DX or DY beyond half a pitch")
        nx, ny, _ = pocket.xyz
        x, y = nx + dx, ny + dy
        if not (0 <= x <= self.x_max + 1e-6 and 0 <= y <= P.TRAVEL_Y_MM + P.AXIS_OVERTRAVEL_MM):   # T-0245: the counted wall
            raise MotionError("E_BAD_PARAMETER", "outside the reach")
        if self.down and not self.cal_down:              # down after a TOUCH: machine.cfg sends LIFT (the pump is off: no pick)
            self._charge("lift", M.lift_s(self.depth_mm))
            self.down, self.depth_mm, self._on_mouth = False, 0.0, False
        self._travel(x, y, pocket.level, pocket_id)       # rises first if down at the last CAL_TOUCH (`_moves`)
        self.at, self.at_station, self.over_pocket, self.cal_down = pocket_id, False, False, True
        fault, self._probe_fault = self._probe_fault, None
        lim = M.LIMITS
        start = self._tz(pocket.level)
        lo = max(start - lim.plunge - lim.touch_over, P.Z_MIN_MM)
        if fault == TRIGGERED_PRIOR:                     # the probe refuses at travel height: nothing more moves
            self.cal_down = False
            return self._probe_failed(TRIGGERED_PRIOR)
        mx, my = self.misplaced.get(pocket_id, (0.0, 0.0))
        x_true = x - self.seam_shift_mm(x) + self.backlash_lag_mm() + self._cart_off_mm()
        height, self.landed_on = self.built.meets(pocket_id, x_true - (nx + mx), y - (ny + my), pocket.floor_mm + self._inside_mm(pocket),
                                                  self._around(pocket))
        hit = round(P.travel_z(pocket.level) - P.LIFT_REACH_ABOVE_LEVEL_MM + height - P.POCKET_FLOOR_MM + self._bin_dz(pocket), 6)
        trips = fault != NO_TRIGGER and not self._draw("no_trigger")
        if self.landed_on == "cage":                     # T-0516: the head's body stands on the wall, the switch is free, and
            self.body_hits.append((pocket_id, dx, dy))   # the lift pushes on to the bound: Klipper only sees that nothing tripped
            trips = False
        if trips and hit > start - 1e-9:                 # pressed already where the probe starts
            self.cal_down = False
            return self._probe_failed(TRIGGERED_PRIOR)
        self.down = True
        if not trips or hit < lo - 1e-9:
            self.events.append(("no_trigger", pocket_id, ()))
            self._charge("touch", M.find_s(start - lo))
            self.depth_mm = round(start - lo, 6)
            return self._probe_failed(NO_TRIGGER)
        self._charge("touch", M.find_s(start - hit))
        rise = M.touch_rise_mm(start - hit)
        self._charge("touch", M.move_s(dz=rise) + M.touch_s(rise))
        self.depth_mm = round(start - hit, 6)
        self._surface_mm = hit - self._floor_z(pocket)
        noise = self.params.touch_noise_mm
        self.last_probe_z = round(hit + (self.rng.gauss(0, noise) if noise else 0.0), 4)
        self.events.append(("cal_touch", pocket_id, ()))
        return self.last_probe_z

    def set_level_offset(self, level: int, dz: float) -> None:
        """SET_LEVEL_OFFSET LEVEL=<n> DZ=<mm> (ICD-03 sections 1 and 5, machine.cfg; T-0131): raise (+) or lower (-) level
        `n`'s travel height, and with it every touch's start and bound on that level. Kept across restarts, like the
        pocket offsets. Works before HOME and after a probe error. A head waiting at that level's old travel height (in
        the well or over a pocket) is moved to the new one; anywhere else on that level it stays where it is."""
        self._command("set_level_offset")
        if not 0 <= level < P.BLOCKS_HIGH:
            raise MotionError("E_BAD_PARAMETER", "LEVEL")
        if dz < P.LEVEL_DZ_MIN_MM - 1e-6 or dz > P.LEVEL_DZ_MAX_MM + 1e-6:
            raise MotionError("E_BAD_PARAMETER", "DZ outside dz_min to dz_max")
        old = self._level_dz.get(level, 0.0)
        self._level_dz[level] = float(dz)
        if self.level != level:
            return
        if self.homed and not self.probe_locked and not self.down and not self.at_station:
            self._charge("lift", M.lift_s(abs(dz - old)))   # machine.cfg moves it to the new travel height
        else:
            self.depth_mm = round(self.depth_mm + dz - old, 6)   # the head stays: the same Z_motion against the new travel height

    @property
    def striker_mm(self) -> float | None:
        """Ground truth: the commanded X at which the cart's wall-end switch meets the end cap's striker, met moving right:
        the wall's nominal striker travel, plus what every joint adds (`seams_mm`) and the rack's backlash (`backlash_mm`).
        None with the cap off (`wall_closed` False). To 0.1 µm, as the stream writes it for the replay's `_SIM_STRIKER`."""
        if not self.wall_closed:
            return None
        return round(self.wall.striker_travel_mm + sum(self.seams_mm) + self.backlash_mm, 4)

    def measure_wall(self) -> float | None:
        """MEASURE_WALL (ADR-0027 section 6; ICD-03 section 1 since T-0169), as machine.cfg runs it (T-0229): rise to
        travel height, the head home along the beam, then a run to 10 mm short of each width's striker and 0.5 mm steps
        through its 20 mm window, always moving right, the switch read after each move has settled; then back to the
        well. Returns the travel `T` in mm from the well (motion X) where the switch was first read pressed, what the
        firmware reports as `_CC.wall_travel`: on the step grid, never short of the trip, at most one step past it.
        `params.columns_from_travel` turns it into the count, as the firmware does into `_CC.wall_columns`.

        Faults, as `_WALL_VERDICT` names them, each `E_WALL_COUNT` with `wall_travel_mm` None and the count 0: no trip
        (the cap off: `wall_closed` False, or a striker past the last window), then back by HOME; a trip outside every
        window (seen at a window's first reading), back by HOME. Refused like any travel before HOME or with the head down,
        with the pump on (`E_CARD_HELD`), and with the cover loop open (`E_COVER_OPEN`, first). A cover opened during the
        search (`open_cover(during="measure_wall")`) stops it where it is: `E_COVER_OPEN`, the cart left there, not homed.

        The clock is `movetime.measure_wall_plan`'s: each move and each 20 ms settle restarted after an M400 (Klipper's
        0.25 s start-up buffer, M400's 0.1 s poll). `last_wall_plan` keeps the plan; `simulation/e2e/stream.py` writes its
        `klipper_s` for the replay to hold Klipper's own planner clock against. Ground truth: the striker sits at the
        wall's nominal travel plus the gap, plus what every joint adds (`seams_mm`) and the rack's backlash
        (`backlash_mm`), met from the same side every time."""
        self._command("measure_wall")
        self._need_cover_closed()
        self._need_ready_to_travel()
        if self.pump:
            raise MotionError("E_CARD_HELD")
        self._wall_columns = 0                                    # machine.cfg zeroes the count before it searches (T-0245)
        self.wall_travel_mm = None
        striker = self.striker_mm                                 # a cart that lags after a stall is sent further before it trips
        plan = M.measure_wall_plan(None if striker is None else striker - self.track_off_mm, x=self.x_mm, y=self.y_mm, rise_mm=self.depth_mm,
                                   levels_below_top=P.BLOCKS_HIGH - 1 - self.level)
        self.last_wall_plan = plan
        self.at, self.at_station, self.over_pocket = None, False, False
        self.down, self.cal_down, self.depth_mm, self._on_mouth = False, False, 0.0, False
        self.y_mm = 0.0
        if self._cover_during == "measure_wall":                  # `_WALL_COVER` reads it after the run out: fault 3
            self._cover_during = None
            first = next(i for i, (kind, _) in enumerate(plan.blocks) if kind == "track")
            for kind, seconds in plan.blocks[:first + 2]:         # Z and Y, the settle, the run, its settle
                self._charge("track" if kind == "settle" else kind, M.restarted_s(seconds))
            self.x_mm, self.x_dir = M.WALL_SEARCH.striker(M.WALL_SEARCH.wall_min) - M.WALL_SEARCH.window, 1
            self.events.append(("measure_wall", None, ()))
            self._open_cover_now()
            raise MotionError("E_COVER_OPEN", "during MEASURE_WALL: the cart stopped where it was")
        for kind, seconds in plan.by_kind().items():
            self._charge("track" if kind == "settle" else kind, seconds)
        self.x_mm, self.x_dir = 0.0, -1                           # back to the well moving left (a plain move, or HOME)
        if plan.home_s:
            self.homed, self.probe_locked, self.level = True, False, P.BLOCKS_HIGH - 1
            self._track_homed()
        self.events.append(("measure_wall", None, ()))
        if plan.fault == 1:
            raise MotionError("E_WALL_COUNT", "wall-end switch pressed before the cart moved")
        if plan.fault == 2:
            raise MotionError("E_WALL_COUNT", "tripped outside every window: the travel fits no whole column count")
        if not plan.hit:
            raise MotionError("E_WALL_COUNT", "no trip: the end cap is missing or the wall-end switch failed")
        try:
            n = P.columns_from_travel(plan.hit)
        except ValueError:
            raise MotionError("E_WALL_COUNT", f"travel {plan.hit:.2f} mm fits no whole column count") from None
        self.wall_travel_mm, self._wall_columns = plan.hit, n
        return self.wall_travel_mm

    def touch(self, samples: int = 1, expect: float | None = None) -> float:
        """TOUCH [SAMPLES=n] [EXPECT=z]: lower until the contact switch trips, as machine.cfg's bounded TOUCH does
        (ICD-03 section 1, findings T-0109 and T-0137). Returns the trip height in mm above the pocket floor (the top of
        whatever stopped the head, plus the cards on the cup); `last_probe_z` holds the same trip in ICD-03's negative
        Z, which the firmware publishes as `gcode_macro _CC` variable `touch_z` (`touch_z` here too).

        - **From travel height, two probes, the switch live in both** (T-0137): find the surface at `touch_fast`
          (20 mm/s), rise `touch_back` (2.0 mm, never above travel height), measure at the touch speed. Whatever is
          first in the way (a lodged card, a card stopped on a blocked mouth, a stack taller than the catalog says) is
          met by the switch and read as the trip: nothing is ever lowered into a pocket with the switch ignored.
        - **Bounded.** Neither probe goes more than `touch_over` (2.0 mm) below this level's empty storage floor;
          with `expect`, no more than `touch_below` (5.0 mm) below it. Past the bound: Klipper's "No trigger".
        - **`expect`** (Z_motion, negative, the trip the service expects) only sets that bound. Outside [bound, travel
          height]: `E_BAD_PARAMETER`.
        - **Already down:** it first rises 3 mm (never above travel height) and measures the same surface again.
        - `samples` above 1: that many measuring touches 2 mm apart, their mean returned; spread over
          samples_tolerance (0.15 mm) twice running is Klipper's refusal.
        - **After any of the three probe errors** the lift's frame stays shifted, so every motion command refuses with
          `E_NOT_HOMED` until `home()` (`probe_locked`); `homed` still reads True, as Klipper's homed axes do.
        A re-touch does not pick (the service grips after it)."""
        self._command("touch")
        self._need_cover_closed()
        if not self.homed or self.probe_locked:
            raise MotionError("E_NOT_HOMED")
        if not self.over_pocket:
            raise MotionError("E_NOT_AT_POCKET")      # at the station too (it has no floor): bare, as machine.cfg (T-0264)
        if not 1 <= samples <= P.TOUCH_SAMPLES_MAX:
            raise MotionError("E_BAD_PARAMETER", "SAMPLES")
        pocket, lim = self.pockets[self.at], M.LIMITS
        tz = self._tz(pocket.level)                       # with the level's SET_LEVEL_OFFSET (T-0131)
        lo = tz - lim.plunge - lim.touch_over             # the bound: this level's empty storage floor, less the overtravel
        z = self.z_mm
        again = z < tz - 0.01                              # the head is already down: measure only
        start = min(z + P.TOUCH_BACKOFF_MM, tz) if again else z
        if expect is not None:
            e = float(expect)
            if e < lo or e > tz:
                raise MotionError("E_BAD_PARAMETER", "EXPECT outside this level's plunge")
            lo = max(lo, e - lim.touch_below)
        lo = max(lo, P.Z_MIN_MM)                           # never past the lift's end: a bottom level set low (machine.cfg)
        if lo > start - 0.01:
            raise MotionError("E_BAD_PARAMETER", "EXPECT above the head")
        fault, self._probe_fault = self._probe_fault, None   # fail_next: past the refusals, the probe itself fails (T-0100)
        if fault == SAMPLES_EXCEED and samples < 2:
            raise ValueError("Probe samples exceed samples_tolerance needs SAMPLES of 2 or more")
        if fault == TRIGGERED_PRIOR:                       # the switch reads pressed before the probe moves: nothing moves
            return self._probe_failed(TRIGGERED_PRIOR)
        if start > z + 1e-9:                               # back off before a second touch
            self._charge("lift", M.lift_s(start - z))
        if self.down:
            trips, height = fault != NO_TRIGGER, self._surface_mm   # the same surface again
            if not trips:
                self.events.append(("no_trigger", pocket.pocket_id, ()))
        else:
            trips = fault != NO_TRIGGER and not self._draw("no_trigger")   # the switch never trips
            height = self._landing(pocket) if trips else None
            if not trips:
                self.events.append(("no_trigger", pocket.pocket_id, ()))
        self.down = True
        floor = self._floor_z(pocket)
        hit = floor + height if trips else None
        probe = M.touch_s if again else M.find_s          # the first probe: measuring (second touch) or finding
        if hit is None or hit < lo - 1e-9:                 # the probe reaches its bound
            self._charge("touch", probe(start - lo))
            self._set_z(pocket, lo)
            return self._probe_failed(NO_TRIGGER)
        if hit > start - 1e-9:                             # already pressed where the probe starts
            self._surface_mm = height
            return self._probe_failed(TRIGGERED_PRIOR)
        self._charge("touch", probe(start - hit))
        if not again:                                      # T-0137: rise touch_back (capped at travel height), measure slowly
            rise = M.touch_rise_mm(start - hit)
            self._charge("touch", M.move_s(dz=rise) + M.touch_s(rise))
        self._set_z(pocket, hit)
        self._surface_mm = height
        return self._samples(pocket, height, samples, spread=fault == SAMPLES_EXCEED)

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
        self.depth_mm = round(self._tz(pocket.level) - z, 6)

    def _tz(self, level: int) -> float:
        """Where the firmware puts `level`'s travel height: the drawing's plus its SET_LEVEL_OFFSET (ICD-03 section 5)."""
        return round(P.travel_z(level) + self._level_dz.get(level, 0.0), 6)

    @staticmethod
    def _inside_mm(pocket: Pocket) -> float:
        """Ground truth: how high what lies in the pocket reaches over its floor: its cards, or one lodged in the mouth."""
        return pocket.mouth_mm if pocket.lodged else len(pocket.stack) * P.CARD_THICKNESS_MM

    def _around(self, pocket: Pocket) -> dict:
        """Ground truth for `Built.meets`: the pockets round this one on its level. The photo station's two places have no
        floor and are open; an empty pocket's floor stands for theirs (nothing of the head reaches so deep beside its pocket)."""
        out = {}
        mx, my = self.misplaced.get(pocket.pocket_id, (0.0, 0.0))
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                col, row = pocket.col + i, pocket.row + j
                if not (i or j) or not (0 <= col < self.wall.pocket_cols and 0 <= row < P.POCKET_ROWS_PER_BLOCK):
                    continue
                pid = self.wall.pocket_id(col, row, pocket.level)
                q = self.pockets.get(pid)
                qx, qy = self.misplaced.get(pid, (0.0, 0.0))
                dz = self.built.bin_dz.get((col // P.POCKET_COLS_PER_BLOCK, pocket.level), self.built.level_dz.get(pocket.level, 0.0)) \
                    if q is None else self._bin_dz(q)
                out[i, j] = (pid, i * P.PITCH_X_MM + qx - mx, j * P.PITCH_Y_MM + qy - my, dz - self._bin_dz(pocket),
                             P.POCKET_FLOOR_MM if q is None else q.floor_mm + self._inside_mm(q))
        return out

    def _bin_dz(self, pocket: Pocket) -> float:
        """Ground truth: how far this pocket's bin (floor and wall tops) sits above the drawing (`as_built.py`),
        and with it a tray's own seat, which moves its floor and its walls (T-0368)."""
        return (self.built.bin_dz.get((pocket.column, pocket.level), self.built.level_dz.get(pocket.level, 0.0))
                + self.built.tray_dz.get(pocket.pocket_id, 0.0))

    def _landing(self, pocket: Pocket) -> float:
        """The cup comes down from travel height: decide what it meets (ground truth), as a height above this pocket's
        floor. A held card can lodge in the mouth on the way (a jam, a full pocket) or stop on a blocked mouth. It comes
        down where the cup is plus where it hangs on the cup (`hang_mm`, T-0493), so a card picked and set down with the cart
        off by the same amount goes in straight, and so does one put back into a tray that is still out by as much (T-0518)."""
        if self._tray_is_out(pocket.pocket_id):         # the tray and its pile are outside: the cup lands on the bay floor
            return -P.TRAY_BAY_DROP_MM
        if self.held and not pocket.lodged and self._draw("blocked"):
            self._on_mouth = True                       # the card stops on the mouth and stays on the cup
            self.events.append(("blocked", pocket.pocket_id, tuple(c.uid for c in self.held)))
            return pocket.mouth_mm
        off = max(abs(e + h) for e, h in zip(self._over_pile_mm(pocket), self.hang_mm))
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

    def _samples(self, pocket: Pocket, height: float, samples: int, spread: bool = False) -> float:
        """Klipper's PROBE SAMPLES=n on one surface: n readings with touch noise, a 2 mm retract between them, the
        mean returned; a spread over the tolerance is retried once, then refused (ICD-03 section 3 b)."""
        noise = self.params.touch_noise_mm
        for attempt in range(P.SAMPLES_RETRIES + 1):
            if attempt:
                self._charge("touch", 2 * M.touch_s(P.SAMPLE_RETRACT_MM))    # Klipper retracts and starts the whole set again
            reads = [height + (self.rng.gauss(0, noise) if noise else 0.0)]
            for _ in range(samples - 1):
                self._charge("touch", 2 * M.touch_s(P.SAMPLE_RETRACT_MM))    # up at [probe] lift_speed (= the touch speed), down again
                reads.append(height + (self.rng.gauss(0, noise) if noise else 0.0))
            if not spread and (samples == 1 or max(reads) - min(reads) <= P.SAMPLES_TOLERANCE_MM):
                measured = sum(reads) / len(reads)
                self.last_probe_z = round(self._floor_z(pocket) + measured, 4)
                return measured
        return self._probe_failed(SAMPLES_EXCEED)

    def grip(self) -> None:
        """Pump on, cup to vacuum. The command returns at once; the time charged is the wait for vacuum to build."""
        self._command("grip")
        self.pump = True
        self._charge("grip", M.grip_s())

    def lights(self, on: bool) -> None:
        """LIGHTS ON=<0|1>: the station lights. Without them the camera reads nothing."""
        self._command("lights")
        self.lit = bool(on)

    def lift(self) -> None:
        """Raise the head to the travel height of the current level. Refused only before HOME (ICD-03). If the pump
        is on and the cup was resting on a stack, this is where a pick succeeds, misses or takes two (`_rise_takes`)."""
        self._command("lift")
        self._need_cover_closed()
        if not self.homed or self.probe_locked:
            raise MotionError("E_NOT_HOMED")
        if not self.down:
            return
        self._charge("lift", M.lift_s(self.depth_mm))
        self._rise_takes()
        self.down, self._on_mouth, self.cal_down, self.depth_mm = False, False, False, 0.0

    def _rise_takes(self) -> None:
        """Ground truth: the lift is about to raise the cup (LIFT, or HOME's first move). If it rests on a pile with the
        pump on and nothing held, this is where a pick succeeds, misses or takes two. A card picked with the cup off its pile's
        centre by d hangs d off the cup the other way (`hang_mm`, T-0493) [derived: geometry, if the pile lies in the middle of its
        pocket and stays there]. d is all of the error of the visit that picked, its chance part (`place_error_mm`) and a tray left out
        included (T-0518). ADR-0003 allows ±0.75 mm at each visit: two of them alone stay inside the lead-in."""
        pocket = self.pockets.get(self.at)
        if not self.down or pocket is None:
            return
        if self._tray_is_out(pocket.pocket_id):          # the pile is outside the machine
            return
        if not self.pump or self.held or pocket.lodged or not pocket.stack:
            return
        if self._draw("missed"):
            self.events.append(("missed", pocket.pocket_id, ()))
            return
        take = 2 if len(pocket.stack) >= 2 and self._draw("double") else 1
        self.held = pocket.stack[-take:]
        del pocket.stack[-take:]
        x, y = self._over_pile_mm(pocket)
        self.hang_mm = (round(-x, 6), round(-y, 6))
        self.events.append(("double" if take == 2 else "pick", pocket.pocket_id, tuple(c.uid for c in self.held)))

    def release(self) -> None:
        """Vent the cup and wait for it to let go. Lowered onto a stack: the cards stay there. In the air: they fall."""
        self._command("release")
        self._charge("release", M.release_s())
        self._vent()

    def wait(self, seconds: float) -> None:
        """Time passes with no command (not a command: the service is idle or waiting for a person). After
        IDLE_TIMEOUT_S the firmware parks the head if it is up, switches the lights off and releases the motors, so
        nothing moves until HOME; never while the pump runs (ICD-03 section 4, machine.cfg [idle_timeout]): the timeout
        fires then too, and does nothing (event `idle_held`, which the replay runs through Klipper; T-0397)."""
        self.clock_s += seconds
        self.idle_s += seconds
        self._klipper_looks()
        if self.idle_s < P.IDLE_TIMEOUT_S or self._idle_fired or self._state != "ready":
            return
        if self.pump:
            self.events.append(("idle_held", self.at, ()))
            self._idle_fired = True
            return
        if self.homed and (not self.down or self.cal_down) and not self.probe_locked:   # machine.cfg parks a homed head that is up
                                                        # or down at a CAL_TOUCH's trip;
            self.park()                                 # a shifted frame refuses PARK (T-0109). Resets idle_s, as Klipper's own PARK would
            self._track_homed()                         # and homes (T-0369): a stall nobody asked about is counted
        self._track_known = False
        self.lit, self.homed = False, False             # lights off and M84 whether or not it was homed (T-0100: machine.cfg [idle_timeout])
        self.events.append(("idle_off", self.at, ()))
        self.idle_s, self._idle_fired = 0.0, True       # Klipper's idle_timeout fires once, then waits for the next command

    @property
    def z_mm(self) -> float:
        """Where the lift is, ICD-03's Z_motion: 0 at the home switch, negative below it."""
        return round(self._tz(self.level) - self.depth_mm, 3)

    def _vent(self) -> None:
        self.pump = False
        if not self.held:
            return
        cards, self.held = self.held, []
        uids = tuple(c.uid for c in cards)
        on_mouth, self._on_mouth, self.hang_mm = self._on_mouth, False, (0.0, 0.0)
        if self.at is None:                              # in the well or over the station (no floor): not in any pocket
            self.lost.extend(cards)
            self.events.append(("dropped", None, uids))
        elif self._tray_is_out(self.at):                 # nothing of that tray is under the cup: the card lies loose in its bay, in no
            self.lost.extend(cards)                      # pocket, and stays there when the tray is pushed in over it [assumed; T-0397]
            self.events.append(("dropped", self.at, uids))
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
        the cup it sees the lower one, not the one the cup is touching. It sees a card only at the photo station,
        with the lights on, and only while the whole card is in view (`card_in_view`): None otherwise, which is
        what the service gets for a picture nothing can be read from (ICD-06's `none`)."""
        if not (self.at_station and self.lit and self.card_in_view()):
            return None
        return self.held[0].printing if self.held else None

    def card_in_view(self) -> bool:
        """Ground truth, at the station: is the held card near enough to the station's real centre that position 7's
        walls hide none of its edges (ICD-06 section 1, "Card position"; T-0335)? The card is off by the cup's own error and by where
        it hangs on the cup (`hang_mm`). That is where an edge is hidden, not
        where recognition is known to fail: on stand-ins it still reads somewhat further out (finding T-0325), so the twin
        is the stricter of the two."""
        across, along = P.STATION_CARD_IN_VIEW_MM
        x, y = (e + h for e, h in zip(self.xy_error_mm, self.hang_mm))
        return abs(x) <= across and abs(y) <= along

    def tray_seated(self, pocket_id: int) -> bool:
        """The tray's seated switch (ICD-02: read by the Pi, not the firmware). Closed only within the seat tolerance."""
        self._need_tray(pocket_id)
        return self.trays[pocket_id] <= P.TRAY_SEAT_TOLERANCE_MM

    @property
    def station_position(self) -> tuple[int, int, int]:
        """(col, row, level) of the grid position the card is held over for its picture."""
        return self.wall.position(self.layout.station[0])

    @property
    def station_offset_mm(self) -> float:
        """Ground truth: how much higher than drawn the card is held over the camera, which its level's SET_LEVEL_OFFSET does (T-0608)."""
        return self._level_dz.get(self.station_position[2], 0.0)

    def camera_waits(self, again: bool, lens_moved: bool) -> None:
        """Not a command: the simulated camera says what a picture took beyond the one `goto_station` has charged (T-0608; `movetime.camera_waits_s`)."""
        if again or lens_moved:
            self._charge("focus", M.camera_waits_s(again, lens_moved))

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
        height less the plunge, raised by a tray's floor. Bottom level, storage: -142.3. On a built wall (T-0131) it moves
        with the bin's real height (ground truth); SET_LEVEL_OFFSET moves only the travel height, never the floor."""
        return round(P.travel_z(pocket.level) - P.LIFT_REACH_ABOVE_LEVEL_MM + pocket.floor_mm - P.POCKET_FLOOR_MM
                     + self._bin_dz(pocket), 6)

    def _command(self, name: str) -> None:
        """Every command: refused in shutdown, resets the idle clock, then any failure `fail_next` queued for it. Klipper
        refuses a macro before its body runs, so a shutdown wins over every `E_` name."""
        self._answers(P.COMMAND_LIMIT_S)
        if self._state != "ready":
            raise FirmwareShutdown(self._message)
        self.idle_s, self._idle_fired = 0.0, False
        queued = self._fail.get(name)
        self._look_says = queued if queued and name in LOOK_COMMANDS and queued[0] in LOOK_MESSAGES else []
        if queued and not self._look_says:
            error = queued.pop(0)
            if name in PROBE_COMMANDS and error in PROBE_MESSAGES:
                self._probe_fault = error      # the touch checks its own refusals first, then fails at the probe
            else:
                self._inject(name, error)

    def _travel(self, x_mm: float, y_mm: float, level: int, pocket_id: int | None) -> None:
        """Charge one travel at travel height: the straight moves machine.cfg's `_GOTO` makes, each timed from its
        distance and the firmware limits. A level change happens only in the well (ADR-0016, ICD-03 section 4): the
        cart runs to the well, the lift moves, the cart runs out again; with the pump off it may look at its switch there
        first (`_look`). With the pump on, the carried-card rule
        applies (ADR-0016 Amendment 1): see `_moves`."""
        self._moves((x_mm, y_mm, level), looks=True)
        if level != self.level:
            self.well_trips += 1
            self.events.append(("level_change", pocket_id, ()))
        self.x_mm, self.y_mm, self.level = x_mm, y_mm, level

    def _moves(self, to: tuple[float, float, int], looks: bool = False) -> None:
        """Make the straight moves from where the head is to `to` (motion frame, travel height) and charge each.
        Keyed on the pump, as the firmware keys it: while it is on, the track and the lift move only with the cup at or
        behind `movetime.RULE_LINE_Y_MM` (the travel rule, ADR-0016 Amendment 1). `path` keeps the corners for the
        demo and the collision sweep, which replay them; `carry_track_ys` the cup's Y at every track or lift move made
        with the pump on (ground truth, for the rule's test). `looks`: a command that goes by way of `_GOTO`, so with the pump off
        it may look at the track before the lift moves (T-0520); the look's 5 mm out of the tower and back is in the clock, not in `path`."""
        if self.down:                                    # only after a CAL_TOUCH (`_need_ready_to_travel`): _GOTO rises first
            self._charge("lift", M.lift_s(self.depth_mm))
            self.down, self.cal_down, self.depth_mm, self._on_mouth = False, False, 0.0, False
        here = (self.x_mm, self.y_mm, self.level)
        path = self.path = M.travel_path(here, to, carrying=self.pump, over=self.arrive_over_mm)
        times = M.travel_segments(here, to, carrying=self.pump, over=self.arrive_over_mm)
        for n, ((kind, seconds), (x0, y0, l0), (x1, y1, l1)) in enumerate(zip(times, path, path[1:])):
            if looks and l1 != l0 and not self.pump:
                self.path, self.x_mm, self.y_mm = path[:n + 1], x0, y0      # where it stands if the look fails
                self._look()
                self.path = path
            self._charge(kind, seconds)
            if abs(x1 - x0) > M.ARRIVE_EPS_MM:
                self.x_dir = 1 if x1 > x0 else -1
                self._jams(self.x_dir)
            if self.pump and (abs(x1 - x0) > M.ARRIVE_EPS_MM or l1 != l0):   # the firmware's "the track moves" (T-0263, T-0279)
                self.carry_track_ys.append(max(y0, y1))

    def _tray_is_out(self, pocket_id: int) -> bool:
        """This pocket is a tray and more than half of it is outside the front face: neither it nor its pile is under the cup."""
        return self.trays.get(pocket_id, 0.0) >= P.TRAY_EJECT_MM / 2

    def _need_tray(self, pocket_id: int) -> None:
        if pocket_id not in self.trays:
            raise ValueError(f"pocket {pocket_id} is not a tray in layout {self.layout.name!r}")

    def _not_on_this_wall(self, pocket_id: int, dx: float = 0.0) -> None:
        """An id that is no pocket of this twin's wall, sent to GOTO_POCKET or CAL_TOUCH: refused as machine.cfg refuses it
        (T-0264). The firmware takes every id of the largest wall a starter serves (1 to 48, by column) and holds it to
        the wall by X, so an id past the largest is a bare `E_UNKNOWN_POCKET` and one inside it but past this wall gets
        `_need_on_the_wall`'s text. Always raises."""
        largest = P.Wall(P.COLUMNS_MAX, self.wall.numbering)
        if self.wall.numbering != "column":                       # the old by-row numbering: no firmware numbers so
            raise MotionError("E_UNKNOWN_POCKET", str(pocket_id))
        self._need_an_id(pocket_id)
        col = largest.position(pocket_id)[0]
        self._need_on_the_wall(P.WELL_TO_FIRST_COLUMN_MM + col * P.PITCH_X_MM + dx)
        raise MotionError("E_UNKNOWN_POCKET", str(pocket_id))    # inside the counted wall yet not a pocket here: a twin
                                                                  # whose wall is narrower than its own count

    def _need_on_the_wall(self, x_mm: float) -> None:
        """machine.cfg `_GOTO` (T-0223): a pocket past `x_max` is refused, with the firmware's own two texts."""
        if x_mm > self.x_max + 1e-6:
            raise MotionError("E_UNKNOWN_POCKET", "beyond the measured wall" if self._wall_columns
                              else "beyond the starter: the wall is not measured, MEASURE_WALL first")

    def _need_an_id(self, pocket_id: int) -> None:
        """machine.cfg's first look at an id (`_GOTO`, `CAL_TOUCH`): outside 1 to 48 it is no pocket of any wall. Bare."""
        if not 1 <= pocket_id <= P.COLUMNS_MAX * P.POSITIONS_PER_COLUMN:
            raise MotionError("E_UNKNOWN_POCKET")

    def _need_a_floor(self, pocket_id: int) -> None:
        """machine.cfg's second look at an id (`_GOTO` for all but GOTO_STATION, `CAL_TOUCH`; T-0313): the photo station
        (bare) and the camera bay under it are grid positions with no floor, not pockets."""
        if pocket_id in self.layout.station:
            raise MotionError("E_UNKNOWN_POCKET", "the camera bay has no floor" if pocket_id == self.layout.station[-1] else "")

    def _need_ready_to_travel(self) -> None:
        self._need_homed()
        self._need_head_up()

    def _need_homed(self) -> None:
        if not self.homed or self.probe_locked:
            raise MotionError("E_NOT_HOMED")

    def _need_head_up(self) -> None:
        if self.down and not self.cal_down:              # after a CAL_TOUCH the travel rises by itself (machine.cfg `at` 4)
            raise MotionError("E_HEAD_DOWN")          # LIFT before travelling; bare, as machine.cfg (T-0264)

    def _need_reach(self, row: int, dy: float = 0.0) -> None:
        """machine.cfg `_GOTO`'s held-card reach limit (T-0109, ICD-03 section 1): with the pump on, a move that would put the
        cup more than `held_y_max` along the beam, measured from the row's drawn centre plus the extra reach `dy`. A pocket's
        stored offset is left out, as there: it says where that bin's front wall really is, so the limit moves with it."""
        if self.pump and P.REACH_HOME_TO_REAR_ROW_MM + row * P.PITCH_Y_MM + dy > self.held_y_max_mm + 0.001:
            raise MotionError("E_REACH_LIMIT", "a held card would meet the front wall")

    def _check_reach(self) -> None:
        for p in self.pockets.values():
            x, y, z = p.xyz
            if not (0 <= x <= self.wall.travel_x_mm and 0 <= y <= P.TRAVEL_Y_MM and P.Z_MIN_MM <= z and z + P.LIFT_REACH_ABOVE_LEVEL_MM <= -P.Z_TRIP_MM):
                raise ValueError(f"pocket {p.pocket_id} ({p.label}) at {p.xyz} is outside axis travel")
