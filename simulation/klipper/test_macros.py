#!/usr/bin/env python3
"""Check the ICD-03 commands in config/machine.cfg against a model of the machine.

Klipper's batch mode (run.sh) proves the real program accepts the config and the commands. It cannot show
where the head physically is: it has no switches and no walls. This file renders the same macros with Jinja2,
the way Klipper does (whole macro first, then its commands), and runs them on a small model that knows two
things Klipper does not: where the lift really is when the firmware has lost its position, and what the head
would hit. It then checks the rules of ICD-03 section 4 on every single move.

    python3 simulation/klipper/test_macros.py        needs jinja2; exits non-zero on the first failure
    python3 simulation/klipper/test_macros.py NAME   only that check (CI runs the CAD one this way, T-0109)

The model is ours, not Klipper: G1, G28, PROBE, SET_PIN, M84 and the variable commands are re-implemented in
about a hundred lines below. It is evidence about the macros' logic and geometry, not about Klipper or hardware.
"""
import ast
import functools
import os
import random
import re
import sys
from pathlib import Path

import jinja2

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
EPS = 0.011
PARAMS_PY = ROOT / "simulation" / "twin" / "params.py"
PARAMS = {"__file__": str(PARAMS_PY)}               # params.py finds ICD-01's pocket table from its own place (T-0386)
exec(PARAMS_PY.read_text(), PARAMS)
# Where something stuck in a pocket's mouth stops the cup: a card lodged there, or a held card resting on a blocked
# mouth (the twin's `jam` and `blocked`, finding T-0104). Its top is the pocket's wall top [derived: params.py].
MOUTH = PARAMS["POCKET_MOUTH_MM"]
# The fastest the cup may meet anything with its switch live: the fastest touch speed B-002 step 11 tries (TH-H2), so
# the bench exercises the switch and the lift's stop at it [assumed until B-002] (T-0137).
STRIKE_MAX = 20.0
# The carried-card travel rule (ADR-0016 Amendment 1, ICD-03 section 4): with the pump on, the track moves and the lift
# changes level only with the cup at or behind this motion Y. Taken from the twin, the one statement of the path (T-0123).
sys.path.insert(0, str(ROOT / "simulation" / "twin"))
import movetime as MT  # noqa: E402
RULE_LINE = MT.RULE_LINE_Y_MM
# The board's switch inputs and where machine.cfg configures each (ICD-02 section 2, T-0244). Every one is wired
# normally closed between its input and ground with the controller's pull-up: the input reads high when the contact
# opens (the switch pressed, or the cover loop open) or when the wire is broken, and Klipper reads TRIGGERED / PRESSED
# when the input is high, unless the pin carries `!`. The model reads each switch through that wiring, so a pin with
# the wrong polarity shows up as a refusal at rest or a switch that never trips.
SWITCH_PINS = {"x": ("stepper_x", "endstop_pin"), "y": ("stepper_y", "endstop_pin"), "z": ("stepper_z", "endstop_pin"),
               "cup": ("probe", "pin"), "wall": ("gcode_button wall_end", "pin"),
               "cover": ("gcode_button cover_loop", "pin")}
# How far the cart may go past the point where its wall-end lever meets the striker: the track motor is then 2 mm from
# the cap's wall after 1 mm (ADR-0027 Amendment 1, finding T-0166) [derived from assumed]. MEASURE_WALL must stop inside it.
WALL_LEVER_OVERTRAVEL = 1.0
# Where a cart whose wall-end switch never trips first meets something hard, past the point where its lever meets the
# striker (T-0223): the lever's switch bottoms out after its over-travel, at least 0.55 mm on a D2F [assumed:
# lanes/mech/section_check.py SW_OVER]; at the latest the track motor meets the cap's wall, 2 mm past the 1 mm the
# cap is drawn for (ADR-0027 Amendment 1) [derived from assumed]. The dead-switch tests sweep both.
CAP_CONTACT_MM = (0.55, WALL_LEVER_OVERTRAVEL + 2.0)
# Where HOME's first raise has nothing over the lift's home switch, so that the beam meets the bin above first (T-0464, T-0466):
# (name, on the top level?, from and to along the mast's X_bin, repeats every so many mm or 0, does it stay?). A place that stays
# ends HOME in Klipper's own refusal and a person slides the cart into the tower; one that must not be there is a Crash.
# ICD-01 section 5, "Where the first raise has no ceiling", found on the CAD by lanes/mech/home_raise.py;
# `test_the_open_places_are_icd01s` holds these figures to that row.
OPEN_DECIDED = (("the crossing out of the tower", False, -32.5, 23.0, 0, True), ("the tower's seam", True, 20.7, 20.8, 0, True))
# The wall before T-0465 drew the bridge under position 7 and the 1.0 mm lead-ins. Kept as the fault the model must be able to see.
OPEN_BEFORE_T0465 = (("the crossing out of the tower", False, -32.5, 24.3, 0, True), ("position 7's open floor", False, 24.3, 91.5, 0, False),
                     ("a seam between bins", False, 234.5, 239.0, 216.0, False), ("the tower's seam", True, 20.7, 20.8, 0, True))
WELL_X_BIN = PARAMS["PITCH_X_MM"] / 2 - PARAMS["WELL_TO_FIRST_COLUMN_MM"]      # -37: X_motion = X_bin + 37 (ICD-01 section 1)
NO_TRIGGER_Z = "No trigger on stepper_z after full movement"


# What the real board's pin file sets each motor's driver to; hold_current is Klipper's own default where the file has none.
BOARD_CURRENTS = {m[1]: {"run_current": float(m[2]), "hold_current": float(m[3] or 2.0)} for m in re.finditer(
    r"^\[(tmc2209 stepper_[xyz])\]\n(?:[a-z_]+pin: .*\n|uart_address: .*\n)*run_current: ([\d.]+)\n(?:hold_current: ([\d.]+)\n)?",
    (HERE / "config" / "mcu-skr-mini-e3-v3.cfg").read_text(), re.M)}


class Refused(Exception):
    """A command the firmware refused: nothing moved."""


class PowerCut(Exception):
    """Mains went part of the way through a move (`Machine.cut_after`)."""


class Crash(AssertionError):
    """The model's head would have hit something, or broke a rule of ICD-03 section 4."""


# The delimiters Klipper uses. Every Machine renders the same few templates, so each is compiled once.
ENV = jinja2.Environment("{%", "%}", "{", "}")
template = functools.lru_cache(maxsize=None)(ENV.from_string)


def parse_cfg(path):
    """Klipper config -> {section: {option: value}}; multi-line values keep their lines."""
    out, sec, opt = {}, None, None
    for raw in path.read_text().splitlines():
        line = raw.split("#")[0].rstrip()
        if not line.strip():
            continue
        if line.startswith("["):
            sec, opt = line.strip()[1:-1], None
            out[sec] = {}
        elif line[0] in " \t":
            out[sec][opt] += line.strip() + "\n"
        else:
            opt, _, val = line.partition(":")
            out[sec][opt.strip()] = val.strip() + ("\n" if not val.strip() else "")
    return out


def raise_error(msg):
    raise Refused(msg)


class Machine:
    """The firmware's belief (pos, homed) and the physical truth (pos + err), for a wall of `levels` levels."""

    def __init__(self, cfg=None, level_err=None, open_places=OPEN_DECIDED):
        self.cfg = cfg or parse_cfg(HERE / "config" / "machine.cfg")
        # How far each level really sits from the drawing, + up (T-0128): what SET_LEVEL_OFFSET is for. The well has
        # no bins, so its top (the lift's zero) is not moved by it.
        self.level_err = dict(level_err or {})
        self.open_places = open_places                  # where the lift's home switch has nothing over it
        self.pushed = []                                # (place, X_bin) each time the lift was driven against the bin above there
        # Mains goes during the move after this many more (G1, a homing move or a probe), `cut_part` of the way along it (T-0466).
        self.cut_after, self.cut_part = None, 0.5
        self.macros, self.vars = {}, {}
        for sec, opts in self.cfg.items():
            if sec.startswith("gcode_macro "):
                name = sec.split()[1]
                self.macros[name.upper()] = template(opts["gcode"])
                self.vars[name] = {k[9:]: ast.literal_eval(v) for k, v in opts.items() if k.startswith("variable_")}
        self.homing = template(self.cfg["homing_override"]["gcode"])
        self.idle = template(self.cfg["idle_timeout"]["gcode"])
        self.lim = {a: (float(self.cfg["stepper_" + a].get("position_min", 0)),
                        float(self.cfg["stepper_" + a]["position_max"])) for a in "xyz"}
        self.c = self.vars["_CC"]
        self.invert = {k: "!" in self.cfg[sec][opt] for k, (sec, opt) in SWITCH_PINS.items()}
        self.wire_broken = set()                        # switches (SWITCH_PINS keys) whose wire or plug is open
        self.saved = {}
        self.pins = {"pump": 0.0, "valve": 0.0, "lights": 0.0}
        self.pos = {"x": 0.0, "y": 0.0, "z": 0.0}      # what the firmware believes
        self.err = {"x": 0.0, "y": 0.0, "z": 0.0}      # physical = believed + err
        self.homed = set()
        self.absolute = True
        self.in_homing = False
        self.surface = {}                               # pocket id -> height of the stack top above the floor
        self.lodged = set()                             # pocket ids with something stuck in the mouth (T-0137)
        self.strikes = []                               # (speed, what) each time the cup met something with its switch live
        self.switch_dead = False                        # the cup switch never trips (stuck open): finding T-0072's case
        self.last_probe_z = None                        # Klipper's probe.last_probe_position.z, in the frame of the moment
        self.trace = []                                 # primitive commands, in the order executed
        self.corners = []                               # (x, y, level) after each move that moved X or Y or changed level
        # The wall's end (ADR-0027 section 6, T-0169): the cart's X at which its wall-end lever meets the cap's striker.
        # The MVP's three columns by default: 654 nominal plus the rack's backlash, met driving right (params.py).
        self.striker = PARAMS["Wall"](3).striker_travel_mm + PARAMS["RACK_BACKLASH_MM"]
        self.wall_switch_dead = False                   # the wall-end contact never opens (welded, or the lever off)
        self.cover_open = False                         # the cover loop: a lid, a back cover or the cap off
        self.cover_opens_after = None                   # open the loop after this many more G1 moves (mid-command)
        self.info = []                                  # action_respond_info lines
        # A hard stop at physical X `cap` (T-0223): the cart stops there and its motor skips while the firmware goes on
        # commanding. None: no hard stop is modelled and the lever's over-travel rule (a Crash) applies instead.
        self.cap = None
        self.cap_hits = []                              # (speed at contact mm/s, commanded speed mm/s) per move into it
        # The ceiling switch pressed before HOME begins (T-0293): how far the lift must come down from where it stands
        # before the lever lets go. None: the lever is free, as it is at every other start here.
        self.z_lets_go_mm = None
        self.stalled_mm = 0.0                           # commanded X travel the cart did not make, held against the cap
        # The track motor's own step count (T-0369): what [endstop_phase] reports where the X switch tripped. A cart that
        # does not follow leaves the count off by what it lost (`err` when it homes). None: no TMC driver, so no count.
        self.x_steps, self.count_offset_mm = None, 0.0
        self.has_tmc = True
        self.x_jammed = False                           # the cart is held fast: homing X never meets its switch
        self.feed = 0.0                                 # G1 F, mm/min: modal, as in Klipper
        self.accel = float(self.cfg["printer"]["max_accel"])
        # The service (T-0170) sends MEASURE_WALL after a HOME whenever the count is unknown (start-up, the cover loop
        # closed); until one succeeds the firmware holds every move to the starter (T-0223). Tests of the firmware
        # alone (wall_machine) turn this off.
        self.service_measures = True
        self.cover_press = template(self.cfg["gcode_button cover_loop"]["press_gcode"])

    # --- geometry of the real thing (ADR-0016, ICD-01), in the motion frame ---
    def ceiling(self, level, well=False):
        """Physical Z at which the lift's upward switch trips on a level (the top one trips at 0, the tower's top at 0)."""
        return -self.c["pitch_z"] * (self.c["levels"] - 1 - level) + (0.0 if well else self.level_err.get(level, 0.0))

    def travel(self, level):
        return self.ceiling(level, self.in_well()) - self.c["trip"]

    def phys(self, a):
        return self.pos[a] + self.err[a]

    def phys_level(self):
        """Which level's headroom the beam is physically in."""
        well = self.in_well()                           # in the well the levels are the tower's, as drawn
        for level in range(self.c["levels"]):
            if self.ceiling(level, well) - self.c["pitch_z"] < self.phys("z") <= self.ceiling(level, well) + EPS:
                return level
        raise Crash("lift outside the mast: z=%.2f" % self.phys("z"))

    def level_at(self, z):
        """Which level's headroom a physical lift height is in (None outside the mast)."""
        well = self.in_well()
        for level in range(self.c["levels"]):
            if self.ceiling(level, well) - self.c["pitch_z"] < z <= self.ceiling(level, well) + EPS:
                return level
        return None

    def in_well(self):
        return abs(self.phys("x")) < EPS

    @property
    def beam_gap(self):
        """How far the beam may rise past the trip before it meets a flush ceiling: 0.9 mm (ICD-01 section 5)."""
        return PARAMS["LID_CLEARANCE_MM"] - self.c["trip"]

    def x_bin(self):
        """The mast's place in the bin frame."""
        return self.phys("x") + WELL_X_BIN

    def open_place(self, level):
        """(name, does it stay?) of the place the cart stands at if the lift's switch has nothing over it there, else None."""
        x = self.x_bin()
        for name, top, a, b, every, stays in self.open_places:
            k = max(0, (x - a) // every) if every else 0
            if top == (level == self.c["levels"] - 1) and a <= x - k * (every or 0) <= b:
                return name, stays
        return None

    def under_the_stop(self):
        """In the well, or so little out of it that nothing is over the beam yet and the lever is still under the tower's
        stop: up to where the crossing begins, 4.5 mm on [derived: ICD-01 section 5, the stop's X_bin -61.7 to -54.9
        and the lever 20.8 behind the mast]. A raise there goes to the top of the tower from any level."""
        return self.in_well() or WELL_X_BIN < self.x_bin() < OPEN_DECIDED[0][2]

    def may_cut(self, **to):
        """The primitive about to run takes these axes to these physical places. If mains goes during it, they get part of the way."""
        if self.cut_after is None:
            return
        self.cut_after -= 1
        if self.cut_after < 0:
            self.cut_after = None
            for a, end in to.items():
                self.err[a] += (end - self.phys(a)) * self.cut_part
            raise PowerCut

    def obstacle(self, level):
        """Physical Z of the first thing the cup meets going down in the pocket it is over, and what it is."""
        floor = self.travel(level) - self.c["plunge"]
        if self.c["pocket"] in self.lodged:
            return floor + MOUTH, "something lodged in the mouth"
        return floor + self.surface.get(self.c["pocket"], 0.0), "the stack"

    # --- the firmware as a macro sees it ---
    def printer(self):
        return {
            "toolhead": {"position": dict(self.pos), "homed_axes": "".join(a for a in "xyz" if a in self.homed)},
            "gcode_macro _CC": dict(self.c),
            "gcode_macro _TRACK": dict(self.vars["_TRACK"]),
            "gcode_macro CHECK_MOTOR": dict(self.vars["CHECK_MOTOR"]),
            "save_variables": {"variables": dict(self.saved)},
            "endstop_phase": {"last_home": {"stepper_x": {"mcu_position": self.x_steps}} if self.x_steps is not None else {}},
            "probe": {"last_probe_position": {"z": self.last_probe_z}},
            "configfile": {"settings": {**{"stepper_" + a: {"position_min": self.lim[a][0], "position_max": self.lim[a][1]}
                                           for a in "xyz"}, **({} if not self.has_tmc else BOARD_CURRENTS)}},
            "gcode_button cover_loop": {"state": "PRESSED" if self.reads("cover", self.cover_open) else "RELEASED"},
            "gcode_button wall_end": {"state": "PRESSED" if self.wall_pressed() else "RELEASED"},
        }

    def reads(self, switch, pressed):
        """What Klipper reads from `switch` (True: triggered / PRESSED) when it is physically `pressed`: the normally
        closed contact opens, or the wire is broken, and the pull-up takes the input high; `!` inverts."""
        high = pressed or switch in self.wire_broken
        return high != self.invert[switch]

    def wall_pressed(self):
        return self.reads("wall", not self.wall_switch_dead and self.phys("x") >= self.striker - 1e-9)

    def open_cover(self):
        """A person opens the loop between commands: the board reports it and Klipper runs press_gcode."""
        self.cover_open = True
        for sub in self.render(self.cover_press):
            self.run(sub)

    def render(self, compiled, params=None):
        text = compiled.render(printer=self.printer(), params=params or {}, action_raise_error=raise_error,
                               action_respond_info=lambda msg: self.info.append(msg) or "")
        return [ln.strip() for ln in text.splitlines() if ln.strip()]

    def send(self, line):
        """One command from the service. Returns None, or raises Refused with the error text."""
        self.run(line)
        if self.service_measures and line.split()[0].upper() == "HOME" and self.c["wall_columns"] == 0:
            self.run("MEASURE_WALL")

    def run(self, line):
        words = line.split(";")[0].split()
        if not words:
            return
        cmd, args = words[0].upper(), words[1:]
        if cmd in self.macros:
            params = {k.upper(): v for k, v in (a.split("=", 1) for a in args)}
            for sub in self.render(self.macros[cmd], params):      # whole macro first, then its commands
                self.run(sub)
            return
        self.trace.append(line)
        if cmd == "G28":
            if not self.in_homing:
                self.in_homing = True
                try:
                    for sub in self.render(self.homing):
                        self.run(sub)
                finally:
                    self.in_homing = False
            else:
                self.home_axis(args[0].lower())
        elif cmd == "G1":
            for a in args:
                if a[0] == "F":
                    self.feed = float(a[1:])
            self.move({a[0].lower(): float(a[1:]) for a in args if a[0] in "XYZ"})
        elif cmd == "G90":
            self.absolute = True
        elif cmd == "G91":
            self.absolute = False
        elif cmd in ("M400", "G4"):
            pass
        elif cmd == "M84":
            self.homed = set()
        elif cmd == "SET_PIN":
            kv = dict(a.split("=") for a in args)
            self.pins[kv["PIN"]] = float(kv["VALUE"])
        elif cmd == "SET_GCODE_VARIABLE":
            kv = dict(a.split("=") for a in args)
            self.vars[kv["MACRO"]][kv["VARIABLE"]] = ast.literal_eval(kv["VALUE"])
        elif cmd == "SAVE_VARIABLE":
            kv = dict(a.split("=") for a in args)
            assert kv["VARIABLE"] == kv["VARIABLE"].lower(), "Klipper: the VARIABLE must be lowercase"
            self.saved[kv["VARIABLE"]] = ast.literal_eval(kv["VALUE"])
        elif cmd == "PROBE":
            kv = dict(a.split("=") for a in args)
            self.probe(float(kv.get("PROBE_SPEED", self.cfg["probe"]["speed"])))
        elif cmd == "SET_KINEMATIC_POSITION":
            kv = dict(a.split("=") for a in args)
            true = self.phys("z")
            self.pos["z"] = float(kv["Z"])               # the firmware's belief changes; the lift does not move
            self.err["z"] = true - self.pos["z"]
            self.homed |= set("xyz")                    # Klipper's default SET_HOMED=xyz
        elif cmd == "FORCE_MOVE":                       # the axis moves, Klipper's position does not (T-0448)
            kv = dict(a.split("=") for a in args)
            self.err[kv["STEPPER"][-1]] += float(kv["DISTANCE"])
        elif cmd == "SET_TMC_CURRENT":
            assert self.has_tmc, "Klipper has no SET_TMC_CURRENT for a motor without a TMC driver"
        elif cmd == "SET_STEPPER_ENABLE":
            pass
        else:
            raise AssertionError("the model does not know %r" % line)

    # --- primitives, each checking the physical rules ---
    def home_axis(self, a):
        # Klipper's homing with a switch that reads triggered before it moves: the first move stops at once, the
        # retract backs off, the second move stops at once too (klippy/extras/homing.py). One that never reads
        # triggered drives the axis into whatever ends it.
        if self.reads(a, False):
            raise Refused("Endstop stepper_%s still triggered after retract" % a)
        if not self.reads(a, True):
            raise Crash("homing %s: its switch never reads triggered, the axis is driven into its end" % a)
        # The carried-card travel rule holds for homing too (ICD-03 section 4, T-0201): with the pump on, the track may
        # home, and the lift may change level by rising to the tower's top in the well, only with the cup behind the
        # line. A rise that stays in its level (to that level's ceiling, or in the well from the top level) is not a
        # level change, as in `move`.
        if a == "z" and self.z_lets_go_mm is not None:
            # Klipper's first approach ends at once on a switch that reads triggered; it then backs off by
            # homing_retract_dist and approaches again, and only that second approach is checked for no movement
            # (klippy/extras/homing.py; `test_klippers_own_homing_with_the_switch_pressed` runs it).
            back = float(self.cfg["stepper_z"]["homing_retract_dist"])
            self.err["z"] -= back                       # the lift is lower by that much, whatever the firmware believed
            if back < self.z_lets_go_mm:
                self.homed = set()                      # a failed home switches the motors off (ICD-03 section 3 b)
                raise Refused("Endstop stepper_z still triggered after retract")
            self.z_lets_go_mm = None
        top = self.c["levels"] - 1
        changes_level = a == "z" and self.under_the_stop() and self.level_at(self.phys("z")) != top
        if self.pins["pump"] and (a == "x" or changes_level) and self.phys("y") > RULE_LINE + 1e-6:
            raise Crash("the %s homed with the pump on and the cup at Y %.2f, forward of the rule's line %.2f"
                        % ("track" if a == "x" else "lift", self.phys("y"), RULE_LINE))
        if a == "z":
            # Rises until the upward switch trips on whatever is above: the tower top in the well, else this level's ceiling.
            if self.under_the_stop():
                top = self.ceiling(self.c["levels"] - 1, well=True)
            else:
                # An earlier HOME that failed here left the beam against the bin above, `beam_gap` over the trip: still this level.
                level = self.level_at(self.phys("z") - self.beam_gap)
                if level is None:
                    raise Crash("lift outside the mast: z=%.2f" % self.phys("z"))
                top, place = self.ceiling(level), self.open_place(level)
                if place:
                    self.may_cut(z=top + self.beam_gap)
                    self.err["z"] += top + self.beam_gap - self.phys("z")       # the beam meets the bin above and stays there
                    self.pushed.append((place[0], self.x_bin()))
                    self.homed = set()                  # Klipper gives up after 1.5 times the range and switches the motors off
                    if place[1]:
                        raise Refused(NO_TRIGGER_Z)
                    raise Crash("HOME drove the lift into the bin above level %d at X_bin %.1f, %s: nothing over its home switch"
                                % (level, self.x_bin(), place[0]))
            self.may_cut(z=top)
            self.err["z"], self.pos["z"] = top, 0.0
        else:
            self.check_sideways("homing " + a)
            if a == "x" and self.x_jammed:
                self.homed = set()                      # a failed home switches the motors off (ICD-03 section 3 b)
                raise Refused("No trigger on stepper_x after full movement")
            self.may_cut(**{a: 0.0})
            if a == "x":
                self.count_offset_mm -= self.err["x"]
                if self.has_tmc:
                    self.x_steps = 1000 + round(self.count_offset_mm * 3200 / float(self.cfg["stepper_x"]["rotation_distance"]))
            self.err[a], self.pos[a] = 0.0, 0.0
        self.homed.add(a)

    def check_sideways(self, what, x_to=None):
        """ICD-03 section 4: no sideways move with the head below travel height (or above it, into the ceiling).
        Inside the well (no bins) only the tower's top limits it; a move that ends in a column is held to that
        level's real heights, with any `level_err` (T-0128)."""
        z = self.phys("z")
        if self.in_well() and (x_to is None or abs(x_to) < EPS):
            if z > self.ceiling(self.c["levels"] - 1, well=True) + EPS:
                raise Crash("%s with the head above the tower's top" % what)
            return
        level = next((lv for lv in range(self.c["levels"])
                      if self.ceiling(lv) - self.c["pitch_z"] < z <= self.ceiling(lv) + EPS), None)
        if level is None:
            raise Crash("%s with the lift between levels: z=%.2f" % (what, z))
        if not (self.ceiling(level) - self.c["trip"] - EPS <= z <= self.ceiling(level) + EPS):
            raise Crash("%s with the head at z=%.2f, travel height of level %d is %.2f"
                        % (what, z, level, self.ceiling(level) - self.c["trip"]))

    def move(self, target):
        if self.cover_opens_after is not None:
            self.cover_opens_after -= 1
            if self.cover_opens_after < 0:
                self.cover_open, self.cover_opens_after = True, None    # the board sees it at once; press_gcode waits
        new = dict(self.pos)
        for a, v in target.items():
            new[a] = v if self.absolute else self.pos[a] + v
        moving = [a for a in "xyz" if abs(new[a] - self.pos[a]) > 1e-9]
        for a in moving:
            if a not in self.homed:
                raise Refused("Must home axis first")
            if not (self.lim[a][0] - 1e-9 <= new[a] <= self.lim[a][1] + 1e-9):
                raise Refused("Move out of range")
        if "x" in moving or "y" in moving:
            assert "z" not in moving, "a diagonal move in Z: not used, not modelled"
            self.check_sideways("G1 " + str(target), new["x"] + self.err["x"])
        lvl0, lvl1 = self.level_at(self.phys("z")), self.level_at(new["z"] + self.err["z"])
        # "The track moved" by _GOTO's own threshold, eps 1e-6 mm (T-0263): less is rounding, not a motor step (T-0279).
        if self.pins["pump"] and (abs(new["x"] - self.pos["x"]) > MT.ARRIVE_EPS_MM or lvl0 != lvl1):
            y0, y1 = self.phys("y"), new["y"] + self.err["y"]
            if max(y0, y1) > RULE_LINE + 1e-6:
                raise Crash("the %s moved with the pump on and the cup at Y %.2f, forward of the rule's line %.2f"
                            % ("track" if "x" in moving else "lift", max(y0, y1), RULE_LINE))
        if "z" in moving:
            level, znew = self.phys_level(), new["z"] + self.err["z"]
            if self.c["at"] == 2 and znew < self.phys("z"):
                top, what = self.obstacle(level)
                if znew < top - EPS:
                    raise Crash("a plain move, switch ignored, drove the cup into %s in pocket %d (to z=%.2f, top %.2f)"
                                % (what, self.c["pocket"], znew, top))
            if self.in_well():
                if znew > self.ceiling(self.c["levels"] - 1, well=True) + EPS:
                    raise Crash("lift driven into the top of the tower")
            else:
                if znew > self.ceiling(level) + EPS:
                    raise Crash("lift driven into the ceiling of level %d away from the well" % level)
                if znew < self.travel(level) - self.c["plunge"] - 2.0 - EPS:
                    raise Crash("head driven through the floor of level %d" % level)
        if moving:
            self.may_cut(**{a: new[a] + self.err[a] for a in moving})
        if "x" in moving and self.cap is not None and new["x"] + self.err["x"] > self.cap + 1e-9:
            x0, d = self.phys("x"), abs(new["x"] - self.pos["x"])
            s = max(0.0, self.cap - x0)                 # travelled before contact, from rest (each search move starts at rest)
            v = min(self.feed / 60, (2 * self.accel * s) ** 0.5, (2 * self.accel * max(0.0, d - s)) ** 0.5)
            self.cap_hits.append((v, self.feed / 60))
            self.stalled_mm += new["x"] + self.err["x"] - max(x0, self.cap)
            self.err["x"] = self.cap - new["x"]         # the cart stays at the cap; the firmware believes it went on
        elif "x" in moving and self.cap is None and new["x"] + self.err["x"] > self.striker + WALL_LEVER_OVERTRAVEL + 1e-9:
            raise Crash("the cart drove %.2f mm past the striker at %.2f: the lever allows %.1f (ADR-0027 Amendment 1)"
                        % (new["x"] + self.err["x"] - self.striker, self.striker, WALL_LEVER_OVERTRAVEL))
        if "x" in moving and new["x"] + self.err["x"] < -EPS:
            raise Crash("the cart was driven %.1f mm into the tower end at %.0f mm/s: its X was wrong"
                        % (-(new["x"] + self.err["x"]), self.feed / 60))
        if moving and ("x" in moving or "y" in moving or lvl0 != lvl1):
            self.corners.append((new["x"] + self.err["x"], new["y"] + self.err["y"], lvl1))
        self.pos = new

    def probe(self, speed):
        """Klipper's PROBE: down at `speed` toward stepper_z position_min **as the firmware believes it**, stopping
        where the switch trips. With a dead switch it goes all the way and reports no trigger. Meeting anything faster
        than STRIKE_MAX is a crash: the switch and the lift's stop are only trusted up to there."""
        if "z" not in self.homed:
            raise Refused("Must home before probe")
        level = self.phys_level()
        floor = self.travel(level) - self.c["plunge"]
        top, what = self.obstacle(level)
        dead = self.switch_dead or not self.reads("cup", True)
        if self.reads("cup", False) or (self.phys("z") <= top + EPS and not dead):
            raise Refused("Probe triggered prior to movement")
        end = self.lim["z"][0] + self.err["z"]          # physical end of the probing move
        self.deepest = floor - end                      # how far below the empty floor the probe may go
        if end < floor - self.c["touch_over"] - EPS:
            raise Crash("TOUCH could drive the head %.1f mm below the floor of level %d" % (floor - end, level))
        if dead or top < end - EPS:
            self.pos["z"] = self.lim["z"][0]
            raise Refused("No trigger on probe after full movement")
        if speed > STRIKE_MAX + 1e-9:
            raise Crash("the cup met %s at %.1f mm/s, over the %.1f mm/s its switch is trusted at" % (what, speed, STRIKE_MAX))
        self.may_cut(z=top)
        self.strikes.append((speed, what))
        self.pos["z"] = top - self.err["z"]
        self.last_probe_z = self.pos["z"]

    def power_cut(self):
        """Motors off, position forgotten, variables back to their config values; the lift may sink a little."""
        self.homed = set()
        self.absolute, self.cut_after = True, None
        self.vars["_TRACK"].update(steps=0, known=0, homing=0)
        self.pins = dict.fromkeys(self.pins, 0.0)
        for k in ("at", "pocket", "grip"):
            self.c[k] = 0
        self.c["level"] = self.c["touch_level"] = -1
        self.c["touch_k"] = self.c["touch_z"] = 0.0
        self.c["wall_columns"], self.c["wall_travel"] = 0, 0.0
        true = {a: self.phys(a) for a in "xyz"}
        self.pos = {"x": 0.0, "y": 0.0, "z": 0.0}       # Klipper starts at zero, unhomed
        self.err = true


def expect_refusal(m, line, text):
    before = (dict(m.pos), dict(m.err), len(m.trace))
    try:
        m.send(line)
    except Refused as e:
        assert str(e).startswith(text), "%s: expected %s, got %s" % (line, text, e)
        assert (m.pos, m.err) == before[:2], "%s was refused but something moved" % line
        return
    raise AssertionError("%s was accepted, expected %s" % (line, text))


NO_FLOOR = tuple(PARAMS["STATION_POCKETS"])             # the photo station and the camera bay: no pockets to GOTO_POCKET (T-0313)


def goto(pid):
    """The command that puts the cup over grid position `pid`: only GOTO_STATION goes to the station (T-0313)."""
    return "GOTO_STATION" if pid == NO_FLOOR[0] else "GOTO_POCKET POCKET=%d" % pid


# ----------------------------------------------------------------------------------------------------------

def test_limits_match_the_twin_and_the_geometry():
    params = {"__file__": str(PARAMS_PY)}
    exec(PARAMS_PY.read_text(), params)
    m, c = Machine(), Machine().c
    over = 3.0
    four = params["Wall"](4)                           # ADR-0027: one X limit for every width, the widest wall's search
    assert m.lim["x"] == (0.0, four.striker_travel_mm + c["wall_window"])
    assert four.travel_x_mm + c["striker_gap"] + c["wall_window"] == 880.0
    assert c["x_over"] == over == c["max_offset"]       # how far past the wall's last pocket column a move may go
    assert m.lim["y"] == (0.0, params["TRAVEL_Y_BEAM_MM"] + over)
    # ADR-0016: lift travel = one level pitch per extra level + the plunge to an empty pocket's floor
    plunge = (params["POCKET_WALL_TOP_MM"] - 3.0) + params["CARD_CLEARANCE_MM"] + 1.5
    assert abs(plunge - c["plunge"]) < 1e-9 and abs(plunge - 41.3) < 1e-9
    travel = params["PITCH_Z_MM"] * (c["levels"] - 1) + plunge
    assert abs(travel - 141.3) < 1e-9
    assert m.lim["z"][1] == 0.0 and abs(m.lim["z"][0] + (c["trip"] + travel + 2.0)) < 1e-9
    assert c["z_min"] == m.lim["z"][0], "TOUCH's bound is computed from z_min: it must be stepper_z position_min"
    assert c["trip"] < params["LID_CLEARANCE_MM"], "the switch must trip before the beam reaches the bin above"
    assert (c["pitch_x"], c["pitch_y"], c["pitch_z"]) == (params["PITCH_X_MM"], params["PITCH_Y_MM"], params["PITCH_Z_MM"])
    assert c["x0"] == -params["WELL_X_MM"] and c["station_pocket"] == params["STATION_POCKETS"][0]
    assert (c["tray_first"], c["tray_last"]) == (params["TRAY_POCKETS"][0], params["TRAY_POCKETS"][-1])
    assert "cols" not in c, "the wall's width is counted by MEASURE_WALL, not configured (T-0263)"
    assert PARAMS["Wall"]().pocket_cols * c["pitch_x"] - c["pitch_x"] + c["x0"] == params["TRAVEL_X_ENCLOSED_MM"]
    cfg = m.cfg
    assert cfg["stepper_z"]["rotation_distance"] == "8", "ADR-0012: an 8 mm-lead screw"
    # ADR-0016 Amendment 3: the reach's GT2 belt on the 16-tooth pulley cad draws (T-0168); one turn is teeth x pitch.
    # Read from the part's source, not imported: build123d is not needed for this check (T-0201)
    pulley = (ROOT / "cad" / "bought" / "gt2_16t.py").read_text()
    teeth, pitch = re.search(r"^TEETH, PITCH = (\d+), ([\d.]+)", pulley, re.M).groups()
    assert float(cfg["stepper_y"]["rotation_distance"]) == int(teeth) * float(pitch) == 32.0, \
        "the reach's rotation_distance is the drawn pulley's teeth x the belt's pitch"
    # ADR-0027 section 1: 20 pinion teeth on a rack of 69 teeth in each 216 mm column. T-0169
    rd = float(cfg["stepper_x"]["rotation_distance"])
    exact = 20 * (c["pitch_x"] * c["col_pockets"]) / 69
    assert abs(exact - 62.6087) < 1e-4 and rd == round(exact, 2) == 62.61
    assert abs(rd - exact) * four.striker_travel_mm / exact < 0.02, "over the widest wall the rounding stays under 0.02 mm"


def test_every_pocket_is_reached_at_its_icd01_centre():
    """The lookup is ICD-01 section 2's numbering by column, held to the twin's `Wall.position` for every id at two,
    three and four columns (T-0177). The firmware is the same config at every width (T-0263 dropped `cols`): the
    wall's width is the striker's place, which MEASURE_WALL counts after HOME as the service does. The track's
    `position_max` is the four-column striker's (T-0169); the measured wall's limit is the twin's travel plus overtravel."""
    n = refused = 0
    for columns in (2, 3, 4):
        wall = PARAMS["Wall"](columns)
        m = Machine()
        m.striker = wall.striker_travel_mm + PARAMS["RACK_BACKLASH_MM"]                  # the model's wall is that width (T-0169)
        assert m.c["x0"] + m.c["pitch_x"] * (wall.pocket_cols - 1) + m.c["x_over"] == wall.travel_x_mm + PARAMS["AXIS_OVERTRAVEL_MM"]
        assert wall.positions == 2 * wall.pocket_cols * m.c["levels"]
        m.send("HOME")
        assert m.c["wall_columns"] == columns
        for pid in range(1, wall.positions + 1):
            col, row, level = wall.position(pid)
            assert pid == 12 * (col // 3) + 6 * level + 3 * row + col % 3 + 1                # ICD-01 section 2
            if pid in NO_FLOOR:
                expect_refusal(m, "GOTO_POCKET POCKET=%d" % pid, "E_UNKNOWN_POCKET")         # T-0313
                refused += 1
                continue
            m.send("GOTO_POCKET POCKET=%d" % pid)
            assert (m.pos["x"], m.pos["y"]) == (73 + 72 * col, 10 + 97 * row), (columns, pid)
            assert abs(m.pos["z"] - (-1.0 - 100 * (m.c["levels"] - 1 - level))) < 1e-9
            assert (m.c["at"], m.c["pocket"], m.c["level"]) == (2, pid, level)
            n += 1
        assert refused == len(NO_FLOOR) * (columns - 1)
        expect_refusal(m, "GOTO_POCKET POCKET=%d" % (wall.positions + 1), "E_UNKNOWN_POCKET")
        expect_refusal(m, "SET_POCKET_OFFSET POCKET=%d DX=0.1" % (wall.positions + 1), "E_UNKNOWN_POCKET")
        m.send("GOTO_STATION")                                                           # the same place at every width
        assert (m.pos["x"], m.pos["y"], m.c["level"]) == (73.0, 10.0, 1)
        m.send("TRAY_RELEASE POCKET=%d" % PARAMS["TRAY_POCKETS"][-1])
        assert (m.pos["x"], m.c["level"]) == (73.0 + 2 * 72 + m.c["tray_dx"], 1)
        m.send("CAL_TOUCH POCKET=%d DX=0 DY=0" % (wall.positions - 6))                   # the last column's bottom front right pocket
        assert (m.pos["x"], m.pos["y"]) == (wall.travel_x_mm, 107.0)
    return n + refused, refused


def test_one_filing_cycle_as_icd03_writes_it():
    m = Machine()
    m.surface = {17: 12.2, 24: 3.05}
    for line in ("HOME", "GOTO_POCKET POCKET=17", "TOUCH"):
        m.send(line)
    assert abs(m.c["touch_z"] - (-101.0 - 41.3 + 12.2)) < 1e-9
    for line in ("GRIP", "LIFT", "GOTO_STATION", "LIGHTS ON=1", "LIGHTS ON=0", "GOTO_POCKET POCKET=24", "TOUCH", "RELEASE", "LIFT", "PARK"):
        m.send(line)
    assert m.pins == {"pump": 0.0, "valve": 0.0, "lights": 0.0}
    assert (m.pos["x"], m.pos["z"], m.c["at"]) == (0.0, -1.0, 1)


def test_home_raises_the_lift_before_anything_moves_sideways():
    m = Machine()
    m.send("HOME")
    motion = [t for t in m.trace if t.split()[0] in ("G28", "G1")]
    assert motion[:6] == ["G28", "G28 Z", "G1 Z-1.0 F3000", "G28 Y", "G28 X", "G28 Z"], motion


def power_cuts(n, seed, open_places=OPEN_DECIDED):
    """`n` machines, each after a power cut at a random moment of some random work: half of them at rest between two commands,
    half part of the way through a move (T-0466). Yields (machine, level its beam was on, was the cut in mid-move?)."""
    rng = random.Random(seed)
    pockets = [p for p in range(1, 37) if p not in NO_FLOOR]
    for i in range(n):
        m = Machine(open_places=open_places)
        m.send("HOME")
        pid = rng.choice(pockets)
        m.surface[pid] = rng.uniform(0, 30.5)
        steps = ["GOTO_POCKET POCKET=%d" % pid, "TOUCH", "GRIP", "LIFT", "GOTO_STATION", "GOTO_POCKET POCKET=%d" % rng.choice(pockets), "TOUCH",
                 "RELEASE", "LIFT", "PARK", "HOME"]
        done, moving = rng.randint(0, 7), bool(i % 2)
        for line in steps[:done]:
            m.send(line)
        if moving:
            m.cut_after, m.cut_part = rng.randint(0, 5), rng.random()
            try:
                for line in steps[done:]:
                    m.send(line)
            except PowerCut:
                pass
            else:
                moving = False                          # the work was over first: it stands in the well
        m.power_cut()
        level = m.level_at(m.phys("z"))
        m.err["z"] -= rng.uniform(0, 0.5)              # the lift may sink up to 0.5 mm unpowered (TH-P11)
        m.service_measures = False                      # HOME alone: where it leaves the head
        yield m, level, moving


def homes(m):
    """HOME, and it ends where it always does."""
    m.send("HOME")                                      # raises Crash if any move breaks a rule
    assert max(abs(v) for v in m.err.values()) < 1e-9, "after HOME the firmware knows where it is"
    assert (m.phys("x"), m.phys("y"), m.phys("z")) == (0.0, 0.0, -1.0) and m.c["at"] == 1 and m.homed == set("xyz")


def home_gives_up(m):
    """HOME at a place that stays open: Klipper's own error, the motors off, nothing moved sideways and the lift against the bin."""
    x, y, n = m.phys("x"), m.phys("y"), len(m.pushed)
    try:
        m.send("HOME")
    except Refused as e:
        assert str(e) == NO_TRIGGER_Z, e
    else:
        raise AssertionError("HOME passed at X_bin %.1f, where nothing is over its switch" % m.x_bin())
    assert (m.phys("x"), m.phys("y")) == (x, y) and m.homed == set() and len(m.pushed) == n + 1
    expect_refusal(m, "PARK", "E_NOT_HOMED")


def slide_into_the_well(m):
    """A person, with the motors off: the cart by hand all the way into the tower (ADR-0020 Amendment 1, item 3)."""
    assert not m.homed
    m.err["x"] -= m.phys("x")


def at_a_pocket_column(m):
    return any(abs(m.phys("x") - PARAMS["WELL_TO_FIRST_COLUMN_MM"] - PARAMS["PITCH_X_MM"] * i) < 0.01 for i in range(9))


def test_home_is_safe_from_any_position_after_a_power_cut():
    """2,000 random cuts on the wall as decided. HOME passes from every one but those with the cart half out of the tower on the
    bottom level (and in the 0.1 mm of the tower's seam); there it fails as Klipper does, and passes once the cart is slid in."""
    seen = dict.fromkeys(("at a pocket column", "of them first column, bottom level", "in mid-move", "of them between columns", "given up"), 0)
    for m, level, moving in power_cuts(2000, 72):
        column, x = at_a_pocket_column(m), m.x_bin()
        seen["at a pocket column"] += column
        seen["of them first column, bottom level"] += column and level == 0 and x < 40
        seen["in mid-move"] += moving
        seen["of them between columns"] += moving and not column and not m.in_well()
        if (level == 0 and -32.5 <= x <= 23.0) or (level == 1 and 20.7 <= x <= 20.8):
            assert not column
            seen["given up"] += 1
            home_gives_up(m)
            slide_into_the_well(m)
        homes(m)
    assert all(v >= 20 for v in seen.values()), seen


def test_before_t0465_the_power_cuts_fail_at_the_first_pocket_column():
    """The fault T-0460 found, seen by the same cuts on the wall as it was drawn: every stop at the first pocket column on the
    bottom level drives the lift into the bin above, and no stop at any other pocket column does."""
    first, others, seam = 0, 0, 0
    for m, level, _ in power_cuts(2000, 72, OPEN_BEFORE_T0465):
        column, x = at_a_pocket_column(m), m.x_bin()
        try:
            homes(m)
        except Refused as e:
            assert str(e) == NO_TRIGGER_Z and not column
        except Crash as e:
            assert level == 0 and "nothing over its home switch" in str(e), e
            assert not column or abs(x - 36) < 0.01, (x, str(e))
            first += column
            seam += "seam between bins" in str(e)
        else:
            assert not (column and level == 0 and abs(x - 36) < 0.01), "a stop at the first pocket column went unnoticed"
            others += column
    assert first >= 20 and others >= 500 and seam >= 1, (first, others, seam)


def stopped_at(x_bin, level, down=0.0, **kw):
    """The cart stopped with the mast at `x_bin`, the lift `down` mm under that level's travel height, the power gone."""
    m = Machine(**kw)
    m.service_measures = False
    m.send("HOME")
    m.power_cut()
    m.err.update(x=x_bin - WELL_X_BIN, z=m.ceiling(level) - m.c["trip"] - down)
    return m


def test_home_in_the_crossing_out_of_the_tower_gives_up_until_the_cart_is_slid_in():
    """ADR-0020 Amendment 1, items 3 and 4. Again HOME without sliding the cart: the same error, no other. The top level's
    crossing passes but for the tower's seam, and so does the first 4.5 mm out of the well, where nothing is over the beam."""
    for x in (-32.5, -20.0, 0.0, 10.0, 23.0):
        m = stopped_at(x, 0, 0.3)
        home_gives_up(m)
        assert abs(m.phys("z") - (m.ceiling(0) + 0.9)) < 1e-9, "the beam stands against the bin, 1.9 mm over travel height"
        home_gives_up(m)
        slide_into_the_well(m)
        homes(m)
        assert [p for p, _ in m.pushed] == ["the crossing out of the tower"] * 2
        homes(stopped_at(x, 1, 0.3))
    m = stopped_at(20.75, 1)
    home_gives_up(m)
    slide_into_the_well(m)
    homes(m)
    for x, level in ((-36.9, 0), (-32.6, 0), (23.1, 0), (20.6, 1), (20.9, 1)):
        homes(stopped_at(x, level))
    for x in (24.4, 36.0, 91.5, 234.5, 239.0, 450.5, 455.0):      # position 7 and the seams: closed by T-0465, open before
        homes(stopped_at(x, 0))
        try:
            stopped_at(x, 0, open_places=OPEN_BEFORE_T0465).send("HOME")
        except Crash as e:
            assert "nothing over its home switch" in str(e), e
        else:
            raise AssertionError("X_bin %.1f on the wall as it was drawn went unnoticed" % x)


def test_the_open_places_are_icd01s():
    """The figures above are ICD-01 section 5's. T-0465 has drawn the change, so the figures in OPEN_BEFORE_T0465
    are history, and only what stays is held."""
    icd = (ROOT / "docs" / "interfaces" / "ICD-01-mechanical.md").read_text().replace("\u2212", "-")
    row = [ln for ln in icd.splitlines() if ln.startswith("| Where the first raise has no ceiling")]
    assert len(row) == 1, "ICD-01 section 5's row on the open places is gone or renamed"
    num = r"(-?\d+(?:\.\d+)?)"

    def said(pattern):
        found = re.search(pattern.replace("N", num), row[0])
        assert found, "ICD-01 section 5 no longer says %r" % pattern
        return tuple(map(float, found.groups()))

    crossing, seam = OPEN_DECIDED
    assert said(r"X_bin N to N on the bottom level, where the cart is half out of the tower") == crossing[2:4]
    assert said(r"N to N on the top level, at the tower's seam") == seam[2:4]
    assert said(r"at most N mm higher than the one over the beam") == (round(Machine().beam_gap, 9),)
    offset = re.search(r"\| X_motion \| X_bin \+ (\d+) \|", icd)
    assert offset and float(offset[1]) == -WELL_X_BIN


def test_home_keeps_the_travel_rule_by_homing_the_reach_first():
    """ICD-03 section 4 (T-0201): HOME with a card held from a front-row pocket draws the cup back by homing the reach
    before the track; the same HOME with the track homed first is caught."""
    for order_ok in (True, False):
        m = Machine()
        m.send("HOME")
        for line in ("GOTO_POCKET POCKET=4", "TOUCH", "GRIP", "LIFT"):     # pocket 4: the front row, level 0
            m.send(line)
        assert m.phys("y") > RULE_LINE and m.pins["pump"]
        if not order_ok:
            text = m.cfg["homing_override"]["gcode"]
            swapped, n = re.subn(r"G28 Y(\s+SET_GCODE_VARIABLE MACRO=_TRACK [^\n]*\s+)G28 X", r"G28 X\1G28 Y", text)
            assert n == 1, "homing_override no longer homes Y just before X: update this check"
            m.homing = template(swapped)
        try:
            m.send("HOME")
        except Crash as e:
            assert not order_ok and "forward of the rule's line" in str(e), e
            continue
        assert order_ok, "homing the track before the reach, with a card held forward of the line, went unnoticed"
        assert m.pins["pump"] and (m.phys("x"), m.phys("y")) == (0.0, 0.0)


def test_the_old_order_would_have_crashed():
    """Finding T-0015's sketch homed the reach first. The model must catch that, or it proves nothing."""
    m = Machine()
    m.send("HOME"); m.send("GOTO_POCKET POCKET=14"); m.send("TOUCH")
    m.power_cut()
    m.homing = template("G28 Y\nG28 Z\nG28 X\n")
    try:
        m.send("HOME")
    except Crash:
        return
    raise AssertionError("homing the reach with the cup down in a pocket went unnoticed")


def refusal(m, line):
    """The whole text of a refusal, which moved nothing and left the macro's state alone."""
    before = (dict(m.pos), dict(m.err), dict(m.c))
    try:
        m.send(line)
    except Refused as e:
        assert (m.pos, m.err, m.c) == before, "%s was refused but something changed" % line
        return str(e)
    raise AssertionError("%s was accepted" % line)


def test_goto_pocket_refuses_the_photo_station_and_the_camera_bay():
    """T-0313: neither has a floor, so a TOUCH there ran to its bound and locked the machine until HOME. GOTO_POCKET
    answers CAL_TOUCH's own texts, in this order: cover, homed, the id (these two included), head down, the wall. The
    pump, the wall's count and a stored offset change nothing, and GOTO_STATION still goes."""
    texts = dict(zip(NO_FLOOR, ("E_UNKNOWN_POCKET", "E_UNKNOWN_POCKET the camera bay has no floor")))
    assert set(texts) == {Machine().c["station_pocket"], Machine().c["bay_pocket"]}
    sent = refused = 0
    for pid, text in texts.items():
        line = "GOTO_POCKET POCKET=%d" % pid
        m = wall_machine(3)
        assert m.c["wall_columns"] == 0 and refusal(m, line) == text                     # before a count
        m.send("MEASURE_WALL")
        assert refusal(m, line) == refusal(m, "CAL_TOUCH POCKET=%d DX=0 DY=0" % pid) == text
        m.send("SET_POCKET_OFFSET POCKET=%d DX=1.0 DY=0" % pid)
        m.send("GOTO_POCKET POCKET=14"); m.send("TOUCH")
        assert refusal(m, line) == text and refusal(m, "GOTO_POCKET POCKET=15") == "E_HEAD_DOWN"   # the id before the head
        m.send("GRIP"); m.send("LIFT")
        assert refusal(m, line) == text
        m.send("GOTO_STATION")
        assert (m.c["at"], m.c["pocket"]) == (3, NO_FLOOR[0]) and refusal(m, line) == text
        m.power_cut()
        assert refusal(m, line) == "E_NOT_HOMED"
        m.open_cover()
        assert refusal(m, line) == "E_COVER_OPEN"
        sent += 16
        refused += 9
    return sent, refused


def test_refusals_move_nothing():
    m = Machine()
    for line in ("GOTO_POCKET POCKET=14", "GOTO_STATION", "TOUCH", "LIFT", "PARK", "TRAY_RELEASE POCKET=10"):
        expect_refusal(m, line, "E_NOT_HOMED")
    m.send("HOME")
    expect_refusal(m, "TOUCH", "E_NOT_AT_POCKET")
    for bad in ("0", "37", "99", "-3"):
        expect_refusal(m, "GOTO_POCKET POCKET=" + bad, "E_UNKNOWN_POCKET")
    expect_refusal(m, "GOTO_POCKET", "E_UNKNOWN_POCKET")
    m.send("GOTO_POCKET POCKET=14"); m.send("TOUCH")
    for line in ("GOTO_POCKET POCKET=15", "GOTO_STATION", "PARK", "TRAY_RELEASE POCKET=10"):
        expect_refusal(m, line, "E_HEAD_DOWN")
    m.send("LIFT")
    expect_refusal(m, "TOUCH SAMPLES=9", "E_BAD_PARAMETER")
    expect_refusal(m, "TRAY_RELEASE POCKET=14", "E_UNKNOWN_POCKET")
    m.send("GRIP")
    expect_refusal(m, "TRAY_RELEASE POCKET=10", "E_CARD_HELD")
    m.send("RELEASE")
    expect_refusal(m, "SET_POCKET_OFFSET POCKET=14 DX=3.1", "E_BAD_PARAMETER")
    expect_refusal(m, "SET_POCKET_OFFSET POCKET=40 DX=0.1", "E_UNKNOWN_POCKET")
    m.send("GOTO_STATION")
    expect_refusal(m, "TOUCH", "E_NOT_AT_POCKET")       # the station has no floor to touch


def test_a_second_touch_needs_no_lift():
    m = Machine()
    m.surface[25] = 10.0
    for line in ("HOME", "GOTO_POCKET POCKET=25", "TOUCH"):
        m.send(line)
    first = m.c["touch_z"]
    m.send("TOUCH")
    moves = [t for t in m.trace if t.startswith("G1 Z")]
    assert abs(m.c["touch_z"] - first) < 1e-9 and moves[-1] == "G1 Z%s F3000" % (first + 3.0)
    m.surface[25] = 30.5 + 9.0                           # a card lodged in the mouth, less than 3 mm under the head
    m.send("LIFT"); m.send("TOUCH"); m.send("TOUCH")    # the retract stops at travel height


def test_calibration_offsets_are_kept_and_applied():
    m = Machine()
    m.send("HOME")
    m.send("SET_POCKET_OFFSET POCKET=36 DX=0.4 DY=-0.25")
    m.send("SET_POCKET_OFFSET POCKET=27 DX=3.0 DY=3.0")
    assert m.saved == {"p36_dx": 0.4, "p36_dy": -0.25, "p27_dx": 3.0, "p27_dy": 3.0}
    m.send("GOTO_POCKET POCKET=36")
    assert (m.pos["x"], m.pos["y"]) == (73 + 72 * 8 + 0.4, 107 - 0.25)
    m.send("GOTO_POCKET POCKET=27")                      # the far corner with the largest offset is inside the travel
    m.send("SET_POCKET_OFFSET POCKET=7 DX=-3.0 DY=-3.0")
    m.send("GOTO_STATION")                               # the near corner too: the station's offset is used
    assert (m.pos["x"], m.pos["y"]) == (73 - 3.0, 10 - 3.0)
    m.power_cut(); m.send("HOME"); m.send("GOTO_POCKET POCKET=36")
    assert m.pos["x"] == 73 + 72 * 8 + 0.4, "offsets survive a restart"


def test_the_station_is_reached_where_the_twin_reaches_it_with_an_offset_stored():
    """T-0314: calibration stores an offset for the photo station (ICD-03 section 6), and `GOTO_STATION` applies it. The twin
    must stop at the same X and Y by the same corners, from any pocket, pump on or off: the end-to-end replay compares
    answers, not positions, so nothing else would see a twin that went to the drawn centre."""
    import twin as T
    station, n = PARAMS["STATION_POCKETS"][0], 0
    most = PARAMS["MAX_POCKET_OFFSET_MM"]
    for dx, dy in ((0.0, 0.0), (0.4, -0.25), (-0.7, 0.9), (most, most), (-most, -most)):
        for pump in (False, True):
            m, t = Machine(), T.Twin(layout=T.P.ENCLOSED_LAYOUT, params=T.P.Params(faults=T.P.FaultRates()))
            m.send("HOME"); t.home(); t.measure_wall()                                  # the model counts at its HOME
            m.send("SET_POCKET_OFFSET POCKET=%d DX=%g DY=%g" % (station, dx, dy))
            t.set_pocket_offset(station, dx, dy)
            if pump:
                m.send("GRIP"); t.grip()
            for start in (1 + station, 4 + station - 1, 14, 28, 36):                    # beside, before, below and far off
                m.send("GOTO_POCKET POCKET=%d" % start); t.goto_pocket(start)
                corners = path_of(m, "GOTO_STATION")
                t.goto_station()
                assert abs(m.pos["x"] - (73 + dx)) < 1e-9 and abs(m.pos["y"] - (10 + dy)) < 1e-9, (dx, dy, m.pos)
                assert same([where(m)], [(t.x_mm, t.y_mm, t.level)]), (dx, dy, pump, start, where(m), t.x_mm, t.y_mm)
                assert same(corners, t.path), (dx, dy, pump, start, corners, t.path)
                n += 1
    return n, 0


def test_tray_release_presses_and_comes_back_up():
    m = Machine()
    m.send("HOME"); m.send("TRAY_RELEASE POCKET=11")
    zs = [t for t in m.trace if t.startswith("G1 Z")][-2:]
    assert zs == ["G1 Z-1.5 F300", "G1 Z1.5 F3000"] and m.pos["z"] == -1.0 and m.c["at"] == 0
    expect_refusal(m, "TOUCH", "E_NOT_AT_POCKET")


def test_idle_parks_and_releases_but_never_with_a_card_held():
    m = Machine()
    for line in ("HOME", "GOTO_POCKET POCKET=8", "TOUCH", "GRIP", "LIFT"):
        m.send(line)
    for sub in m.render(m.idle):
        m.run(sub)
    assert m.homed == {"x", "y", "z"}, "pump running: motors stay on"
    for line in ("GOTO_POCKET POCKET=3", "TOUCH", "RELEASE", "LIFT"):
        m.send(line)
    for sub in m.render(m.idle):
        m.run(sub)
    assert m.homed == set() and m.in_well() and m.phys("z") == -1.0
    expect_refusal(m, "GOTO_POCKET POCKET=3", "E_NOT_HOMED")     # nothing moves until HOME (TH-P11)
    m.send("HOME"); m.send("GOTO_POCKET POCKET=3"); m.send("TOUCH")
    for sub in m.render(m.idle):                        # head down in a pocket: release in place, do not travel
        m.run(sub)
    assert m.homed == set() and not m.in_well()
    m.send("HOME")


def expect(m, rng):
    """An EXPECT= as the service would send it: from its own record of the stack, which may be wrong either way and by
    any amount (since T-0137 a low one is no danger: nothing goes down with the switch ignored). Elsewhere: any number."""
    if m.c["at"] != 2 or m.c["level"] < 0:
        return rng.uniform(-150.0, 5.0)
    floor = m.travel(m.c["level"]) - m.c["plunge"]
    return floor + m.surface.get(m.c["pocket"], 0.0) + rng.uniform(-30.0, 12.0)


def test_no_sequence_of_commands_breaks_a_rule():
    """Whatever the service sends, in any order, the head never travels low and never changes level outside the well."""
    known = ("E_NOT_HOMED", "E_HEAD_DOWN", "E_NOT_AT_POCKET", "E_UNKNOWN_POCKET", "E_CARD_HELD", "E_BAD_PARAMETER",
             "E_REACH_LIMIT", "E_COVER_OPEN", "Probe triggered prior to movement", "No trigger on probe after full movement")
    rng = random.Random(3)
    sent = refused = 0
    for _ in range(300):
        m = Machine(level_err={lv: rng.uniform(-2.0, 0.9) for lv in range(2)})
        m.saved = {"l%d_dz" % lv: e for lv, e in m.level_err.items()}  # calibrated already; a wrong DZ is refused below
        m.surface = {p: rng.uniform(0, 30.5) for p in range(1, 37)}
        m.lodged = {p for p in range(1, 37) if rng.random() < 0.15}      # jams and blocked mouths (T-0137)
        for _ in range(120):
            line = rng.choice([
                "HOME", "PARK", "LIFT", "TOUCH", "TOUCH SAMPLES=%d" % rng.randint(0, 6), "GRIP", "RELEASE", "GOTO_STATION",
                "LIGHTS ON=%d" % rng.randint(0, 1), "GOTO_POCKET POCKET=%d" % rng.randint(-1, 38),
                "GOTO_POCKET POCKET=%d" % rng.randint(1, 36), "TRAY_RELEASE POCKET=%d" % rng.randint(26, 31),
                "SET_POCKET_OFFSET POCKET=%d DX=%.2f DY=%.2f" % (rng.randint(1, 36), rng.uniform(-3.5, 3.5), rng.uniform(-3.5, 3.5)),
                "TOUCH EXPECT=%.2f" % expect(m, rng), "_GOTO POCKET=%d DY=%.1f AT=2" % (rng.randint(1, 36), rng.uniform(-3, 3)),
                "CAL_TOUCH POCKET=%d DX=%.2f DY=%.2f" % (rng.randint(0, 37), rng.uniform(-40, 40), rng.uniform(-50, 50)),
                "CAL_TOUCH POCKET=%d DX=%.2f DY=%.2f" % (rng.randint(1, 36), rng.uniform(-3, 3), rng.uniform(-3, 3)),
                "SET_LEVEL_OFFSET LEVEL=%d DZ=%.2f" % (rng.randint(-1, 2), rng.uniform(-3, 2)),
                "IDLE", "POWER", "MEASURE_WALL", "COVER_OPEN", "COVER_CLOSE"])
            sent += 1
            try:
                if line.startswith("SET_LEVEL_OFFSET"):
                    kv = dict(a.split("=") for a in line.split()[1:])
                    lv = int(kv["LEVEL"])
                    if lv in m.level_err and m.c["dz_min"] <= float(kv["DZ"]) <= m.c["dz_max"]:
                        line = "SET_LEVEL_OFFSET LEVEL=%d DZ=%.6f" % (lv, m.level_err[lv])   # a right value, re-sent
                if line == "POWER":
                    m.power_cut()
                elif line == "COVER_OPEN":
                    m.open_cover()
                elif line == "COVER_CLOSE":
                    m.cover_open = False
                elif line == "IDLE":
                    for sub in m.render(m.idle):
                        m.run(sub)
                else:
                    m.send(line)
            except Refused as e:
                refused += 1
                assert str(e).startswith(known), "%s -> %s" % (line, e)
            for a in "xy":
                assert abs(m.err[a]) < 1e-9 or a not in m.homed
            if m.homed == {"x", "y", "z"} and m.c["level"] >= 0:
                assert abs(m.err["z"]) < 1e-9, "homed, yet the firmware's lift height is wrong"
            assert m.c["touch_k"] == 0.0 or m.c["level"] == -1, "a shifted frame that motion commands would trust"
            assert m.c["wall_columns"] in (0, 3), "MEASURE_WALL miscounted the three-column wall"
    return sent, refused


# ---- T-0109: the held-card reach limit and the bounded, two-speed TOUCH -----------------------------------

def test_held_card_reach_limit_is_enforced():
    m = Machine()
    m.send("HOME")
    lim = m.c["held_y_max"]
    m.send("GRIP")
    for pid in range(1, 37):                            # every pocket is reachable with a card held: the front row is at 107
        if pid != NO_FLOOR[1]:
            m.send(goto(pid))
    m.send("_GOTO POCKET=17 DY=%.1f AT=2" % (lim - 107.0))           # exactly at the limit: accepted
    expect_refusal(m, "_GOTO POCKET=17 DY=%.1f AT=2" % (lim - 107.0 + 0.1), "E_REACH_LIMIT")
    expect_refusal(m, "_GOTO POCKET=14 DY=%.1f AT=2" % (lim - 10.0 + 0.1), "E_REACH_LIMIT")   # rear row: the same reach
    m.send("SET_POCKET_OFFSET POCKET=17 DX=0 DY=3.0")  # a bin that really sits 3 mm forward: its front wall does too
    m.send("GOTO_POCKET POCKET=17")
    assert m.pos["y"] == 110.0
    m.send("RELEASE")
    m.send("_GOTO POCKET=17 DY=3.0 AT=2")               # no card: the whole travel is clear (finding T-0068)


def test_held_card_reach_limit_is_the_cads():
    """`held_y_max` is not retyped: it must equal what cad/parts/retriever_envelope.py derives (what-if 4). Needs
    build123d; CI runs this with CC_REQUIRE_CAD=1 after installing cad/requirements.txt (sim-klipper.yml)."""
    sys.path.insert(0, str(ROOT / "cad" / "parts"))
    try:
        import retriever_envelope as R
    except ImportError as e:
        if os.environ.get("CC_REQUIRE_CAD"):
            raise
        if "pytest" in sys.modules:                     # under pytest a returned string would count as a pass (T-0137)
            sys.modules["pytest"].skip("needs build123d: %s" % e)
        return "skipped: %s" % e
    c = Machine().c
    y_bin = R.B.MOUTH_Y + R.GAP + R.CARD_L / 2            # the expression of verify(), what-if 4: 47.3
    y_motion = c["y0"] + R.P.REAR_ROW_Y_BIN_MM - y_bin    # ICD-01: bin Y grows to the back, motion Y to the front
    assert abs(y_motion - c["held_y_max"]) < 0.005, "held_y_max %.2f, CAD says %.3f" % (c["held_y_max"], y_motion)
    assert R.HEAD_Y[0] < y_bin, "the CAD no longer finds a held card at the front end in the wall: re-read T-0068"


def floor_of(m, level):
    return m.travel(level) - m.c["plunge"]


def test_touch_with_a_dead_switch_stops_within_its_bound():
    """Finding T-0072: the switch never trips. Before T-0109 the probe ran to position_min, 100 mm through the top
    level's floor. Now it stops `touch_over` below the empty floor, or `touch_below` under EXPECT, and nothing moves
    again until HOME."""
    for pid in (14, 20):                                 # bottom and top level
        m = Machine()
        m.surface[pid] = 30.5
        m.send("HOME"); m.send("GOTO_POCKET POCKET=%d" % pid)
        level = m.c["level"]
        m.switch_dead = True
        expect_failure(m, "TOUCH", "No trigger")
        assert abs(m.phys("z") - (floor_of(m, level) - m.c["touch_over"])) < 1e-9
        for line in ("LIFT", "GOTO_POCKET POCKET=3", "PARK", "TOUCH", "GOTO_STATION"):
            expect_refusal(m, line, "E_NOT_HOMED")
        m.send("HOME")
        assert max(abs(v) for v in m.err.values()) < 1e-9 and m.c["touch_k"] == 0.0
        m.send("GOTO_POCKET POCKET=%d" % pid)
        e = floor_of(m, level) + 30.5                     # a full pocket, as the service expects it
        expect_failure(m, "TOUCH EXPECT=%.3f" % e, "No trigger")
        assert abs(m.phys("z") - (e - m.c["touch_below"])) < 1e-9, "went further than touch_below under EXPECT"
        m.send("HOME")


def expect_failure(m, line, text):
    try:
        m.send(line)
    except Refused as e:
        assert str(e).startswith(text), "%s: expected %s, got %s" % (line, text, e)
        return
    raise AssertionError("%s was accepted, expected %s" % (line, text))


def test_the_unbounded_touch_would_have_gone_through_the_floor():
    """The model must catch the old TOUCH (a bare PROBE to position_min) on the top level, or it proves nothing."""
    m = Machine()
    m.send("HOME"); m.send("GOTO_POCKET POCKET=20")
    m.macros["TOUCH"] = template("PROBE SAMPLES=1")
    try:
        m.send("TOUCH")
    except Crash:
        return
    raise AssertionError("a probe able to reach position_min from the top level went unnoticed")


def touch_moves(m, start):
    return [t for t in m.trace[start:] if t.startswith(("G1", "PROBE"))]


def watch_rises(m):
    """Record, for each measuring probe, how far the lift physically rose since the probe before it stopped (mm)."""
    rises, last = [], {}
    probe = m.probe

    def wrapped(speed):
        if "z" in last:
            rises.append(round(m.phys("z") - last["z"], 6))
        try:
            probe(speed)
        finally:
            last["z"] = m.phys("z")
    m.probe = wrapped
    return rises


def test_touch_finds_fast_with_the_switch_live_then_measures_slowly():
    """T-0137: from travel height TOUCH probes at touch_fast to find the surface, rises touch_back, and probes again at
    the configured speed; that second probe is the reading. With or without EXPECT. With the head already down (the
    second touch) it backs off 3 mm and measures only. Nothing goes down as a plain move."""
    m = Machine()
    rises = watch_rises(m)
    m.send("HOME")
    fast, back, n = m.c["touch_fast"], m.c["touch_back"], "PROBE SAMPLES=%d"
    for pid, height in ((20, 20.0), (14, 0.0), (23, 30.5)):
        m.surface[pid] = height
        m.send("GOTO_POCKET POCKET=%d" % pid)
        top = floor_of(m, m.c["level"]) + height
        for line in ("TOUCH EXPECT=%.3f" % top, "TOUCH"):
            start = len(m.trace)
            m.send(line)
            moves = touch_moves(m, start)
            assert len(moves) == 3 and moves[0] == "PROBE PROBE_SPEED=%s SAMPLES=1" % fast and moves[2] == n % 1, moves
            assert re.fullmatch(r"G1 Z(-?[\d.]+) F%s" % m.c["f_z"], moves[1]), moves
            assert rises[-1] == back, rises[-1]            # the full touch_back: the surface is well under travel height
            assert abs(m.c["touch_z"] - top) < 1e-9 and abs(m.err["z"]) < 1e-9 and m.c["level"] >= 0
            start = len(m.trace)
            m.send("TOUCH SAMPLES=3 EXPECT=%.3f" % top)     # the second touch: backs off 3 mm, measures only
            assert [t for t in touch_moves(m, start) if t.startswith("PROBE")] == [n % 3]
            assert abs(m.c["touch_z"] - top) < 1e-9
            m.send("LIFT")
    # the stack differs from what the service expected, either way: a low EXPECT is no danger any more
    m.send("GOTO_POCKET POCKET=20")
    top = floor_of(m, 1) + 20.0
    for wrong in (0.305, 2.9, -4.9, 15.0, 19.9):        # a card more; 2.9 mm more; 16 cards fewer; 49 and 65 cards more
        m.send("TOUCH EXPECT=%.3f" % (top - wrong))
        assert abs(m.c["touch_z"] - top) < 1e-9
        m.send("LIFT")
    expect_failure(m, "TOUCH EXPECT=%.3f" % (top + 5.5), "No trigger")   # 18 cards fewer than expected
    m.send("HOME"); m.send("GOTO_POCKET POCKET=20"); m.send("TOUCH")      # the protocol: HOME, then TOUCH without EXPECT
    assert abs(m.c["touch_z"] - top) < 1e-9
    assert {s for s, _ in m.strikes} == {fast, float(m.cfg["probe"]["speed"])}


def test_a_lodged_card_is_met_by_the_switch_never_by_a_plain_move():
    """T-0137, the guard. A card lodged in the mouth, or a held card resting on a blocked mouth, sits far above the
    stack the service expects. Whatever EXPECT says, the cup must meet it with the switch live, at touch_fast at most,
    and report its height, which tells the service something is in the way (the firmware still judges nothing)."""
    for pid, height, grip in ((20, 0.0, False), (14, 10.0, True), (23, 30.5, False), (17, 30.5, True)):
        m = Machine()
        m.surface[pid] = height
        m.send("HOME")
        if grip:
            m.send("GRIP")                              # placing: a held card stopped on a blocked mouth
        m.send("GOTO_POCKET POCKET=%d" % pid)
        floor = floor_of(m, m.c["level"])
        m.lodged.add(pid)
        for line in ("TOUCH EXPECT=%.3f" % (floor + height), "TOUCH", "TOUCH SAMPLES=3"):
            m.strikes = []
            m.send(line)
            assert abs(m.c["touch_z"] - (floor + MOUTH)) < 1e-9, "%s: read %.3f" % (line, m.c["touch_z"])
            assert m.strikes and max(s for s, _ in m.strikes) <= m.c["touch_fast"] <= STRIKE_MAX
            assert all(w == "something lodged in the mouth" for _, w in m.strikes)
            m.send("LIFT")
        assert m.c["touch_fast"] <= float(m.cfg["printer"]["max_z_velocity"])


def test_the_t0109_fast_approach_would_have_struck_a_lodged_card():
    """The model must catch what T-0137 removed: T-0109's plain move at full lift speed to 3.0 mm above EXPECT, with the
    switch ignored, drives the cup through a card lodged in the mouth. And a finding probe faster than STRIKE_MAX
    is caught too."""
    m = Machine()
    m.send("HOME"); m.send("GOTO_POCKET POCKET=20")
    m.lodged.add(20)
    e = floor_of(m, 1) + 10.0                           # the stack the service expects, under the lodged card
    try:
        m.run("G1 Z%.3f F%s" % (e + 3.0, m.c["f_z"]))
    except Crash as crash:
        assert "lodged" in str(crash)
    else:
        raise AssertionError("a plain move through a lodged card went unnoticed")
    m = Machine()
    m.c["touch_fast"] = STRIKE_MAX + 5.0
    m.send("HOME"); m.send("GOTO_POCKET POCKET=20")
    try:
        m.send("TOUCH")
    except Crash:
        return
    raise AssertionError("a finding probe at %.1f mm/s went unnoticed" % (STRIKE_MAX + 5.0))


def test_the_rise_before_the_measuring_touch_stops_at_travel_height():
    """Review of #142: a surface met less than touch_back under travel height. The rise is capped at where the touch
    started (travel height), so the beam never goes up into the level above, and the reading is still the surface."""
    for under in (0.5, 1.0, 1.99, 2.5):
        m = Machine()
        rises = watch_rises(m)
        m.send("HOME"); m.send("GOTO_POCKET POCKET=20")
        level = m.c["level"]
        top = m.travel(level) - under
        m.surface[20] = top - floor_of(m, level)
        m.send("TOUCH")                                 # Crash if the rise went into the ceiling
        assert abs(m.c["touch_z"] - top) < 1e-9
        assert rises[-1] == round(min(under, m.c["touch_back"]), 6), (under, rises)
        m.send("LIFT")
        assert abs(m.phys("z") - m.travel(level)) < 1e-9


def test_probe_settings_are_the_twins_and_the_rise_releases_the_switch():
    """The numbers TOUCH relies on, stated once: the twin's copies equal machine.cfg (T-0137), the rise between the
    finding and the measuring probe is the rise Klipper takes between samples, and the tolerance is TH-H1's 0.15 mm."""
    m = Machine()
    pr = m.cfg["probe"]
    assert float(pr["samples_tolerance"]) == PARAMS["SAMPLES_TOLERANCE_MM"] == 0.15
    assert int(pr["samples_tolerance_retries"]) == PARAMS["SAMPLES_RETRIES"] == 1
    assert float(pr["sample_retract_dist"]) == PARAMS["SAMPLE_RETRACT_MM"] == m.c["touch_back"]
    assert pr["samples_result"] == "average", "the twin returns the mean of the samples"
    assert float(pr["speed"]) < m.c["touch_fast"] <= STRIKE_MAX


def test_touch_with_a_bad_expect_is_refused_and_moves_nothing():
    m = Machine()
    m.surface[20] = 12.0
    m.send("HOME"); m.send("GOTO_POCKET POCKET=20")
    for bad in (5.0, -1.0 + 0.5, floor_of(m, 1) - m.c["touch_over"] - 0.1, -150.0):
        expect_refusal(m, "TOUCH EXPECT=%.2f" % bad, "E_BAD_PARAMETER")


# ---- T-0122: the carried-card travel rule ---------------------------------------------------------------------

def where(m):
    return (m.phys("x"), m.phys("y"), m.phys_level())


def path_of(m, line):
    """The corners one command makes, start first, as movetime.travel_path writes them."""
    start = where(m)
    m.corners = []
    m.send(line)
    pts = [start] + m.corners
    return [p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]


def same(a, b):
    return len(a) == len(b) and all(abs(p - q) < 1e-6 for u, v in zip(a, b) for p, q in zip(u, v))


def test_carried_travels_keep_the_rule_and_take_the_twins_corners():
    """Every pocket to every pocket (station and trays included, the camera bay not: 35 x 35), PARK from every pocket,
    with the pump on and off: the model crashes on any track or level move with a held card forward of the line, and
    the corners must be movetime.travel_path's (the twin's, T-0123)."""
    n = 0
    for pump in (False, True):
        m = Machine()
        m.send("HOME")
        if pump:
            m.send("GRIP")
        ids = [p for p in range(1, PARAMS["Wall"]().positions + 1) if p != NO_FLOOR[1]]
        for a in ids:
            for b in ids:
                m.send(goto(a))
                start = where(m)
                got = path_of(m, goto(b))
                want = MT.travel_path(start, where(m), carrying=pump)
                assert same(got, want), (pump, a, b, got, want)
                n += 1
            m.send(goto(a))
            start = where(m)
            got = path_of(m, "PARK")
            end = where(m)
            assert (end[0], end[1], end[2]) == (0.0, start[1], m.c["levels"] - 1), (pump, a, end)
            assert same(got, MT.travel_path(start, end, carrying=pump)), (pump, a, "PARK", got)
            n += 1
    return n, 0


def test_a_carried_card_is_drawn_back_and_an_empty_head_is_not():
    m = Machine()
    for line in ("HOME", "GOTO_POCKET POCKET=4", "GRIP"):
        m.send(line)
    assert path_of(m, "GOTO_POCKET POCKET=17") == [(73.0, 107.0, 0), (73.0, 10.0, 0), (361.0, 10.0, 0), (361.0, 107.0, 0)]
    assert path_of(m, "GOTO_POCKET POCKET=23") == [(361.0, 107.0, 0), (361.0, 10.0, 0), (0.0, 10.0, 0), (0.0, 10.0, 1),
                                                   (361.0, 10.0, 1), (361.0, 107.0, 1)]
    assert path_of(m, "PARK") == [(361.0, 107.0, 1), (361.0, 10.0, 1), (0.0, 10.0, 1), (0.0, 107.0, 1)]
    m.send("RELEASE")
    m.send("GOTO_POCKET POCKET=17")
    assert path_of(m, "GOTO_POCKET POCKET=4") == [(361.0, 107.0, 0), (72.0, 107.0, 0), (73.0, 107.0, 0)]   # one-sided (T-0224)


def test_without_the_rule_a_carried_card_would_cross_the_webs():
    """The check bites: with the line moved out of reach (rule_slack 1000) the macros carry the card along the front
    row, and the model must report it."""
    m = Machine()
    for line in ("HOME", "GOTO_POCKET POCKET=4", "GRIP"):
        m.send(line)
    m.c["rule_slack"] = 1000.0
    try:
        m.send("GOTO_POCKET POCKET=17")
    except Crash as e:
        assert "forward of the rule's line" in str(e)
        return
    raise AssertionError("a card carried along the front row was not caught")


def test_the_rule_line_is_the_twins():
    c = Machine().c
    assert abs(c["y0"] - MT.REAR_ROW_Y_MM) < 1e-9 and abs(c["rule_slack"] - MT.RULE_SLACK_MM) < 1e-9
    assert abs(c["y0"] + c["rule_slack"] - RULE_LINE) < 1e-9


# ---- T-0128: CAL_TOUCH and SET_LEVEL_OFFSET (ICD-03 section 6 c) --------------------------------------------

def test_level_offset_limits_are_icd03s():
    c = Machine().c
    assert (c["dz_min"], c["dz_max"]) == (-2.0, 0.9)                     # ICD-03 section 6 (c)
    assert abs(c["dz_max"] - (c["trip"] - 0.1)) < 1e-9, "dz_max keeps the top level 0.1 mm under the switch's trip"


def test_cal_touch_touches_at_the_nominal_centre_and_ignores_the_stored_offset():
    m = Machine()
    m.surface = {14: 0.0, 20: 6.1}
    m.send("HOME")
    m.send("SET_POCKET_OFFSET POCKET=14 DX=1.5 DY=-2.0")
    m.send("CAL_TOUCH POCKET=14 DX=0 DY=0")
    assert (m.pos["x"], m.pos["y"]) == (73 + 72 * 4, 10.0), "the drawing's centre, not the stored one"
    assert abs(m.c["touch_z"] - (-101.0 - 41.3)) < 1e-9 and m.c["at"] == 4
    assert [sp for sp, _ in m.strikes] == [20.0, 5.0], "TOUCH's own two-speed touch, switch live"
    expect_refusal(m, "TOUCH", "E_NOT_AT_POCKET")                       # section 6 (c): a TOUCH is refused
    m.send("CAL_TOUCH POCKET=14 DX=27.2 DY=0")                            # straight on to the next touch: rises first
    assert m.pos["x"] == 73 + 72 * 4 + 27.2
    m.send("GOTO_POCKET POCKET=20")                                     # another level: rises, through the well
    assert (m.pos["x"], m.pos["y"], m.c["at"]) == (73 + 72 * 4, 10.0, 2)
    m.send("CAL_TOUCH POCKET=20 DX=-36 DY=0")                           # the land beside the pocket (half a pitch)
    m.send("PARK")
    assert m.in_well() and m.c["at"] == 1
    m.send("GOTO_POCKET POCKET=20"); m.send("TOUCH")
    m.send("CAL_TOUCH POCKET=20 DX=0 DY=0")                             # from down after a TOUCH: LIFT first
    assert abs(m.c["touch_z"] - (-1.0 - 41.3 + 6.1)) < 1e-9
    m.send("LIFT")
    assert abs(m.pos["z"] + 1.0) < 1e-9


def test_cal_touch_refusals_move_nothing():
    m = Machine()
    expect_refusal(m, "CAL_TOUCH POCKET=14 DX=0 DY=0", "E_NOT_HOMED")
    m.send("HOME")
    for bad in ("0", "37", "7"):                                        # 7: the photo station has no floor
        expect_refusal(m, "CAL_TOUCH POCKET=%s DX=0 DY=0" % bad, "E_UNKNOWN_POCKET")
    for dx, dy in ((36.1, 0), (-36.1, 0), (0, 48.6), (0, -48.6)):
        expect_refusal(m, "CAL_TOUCH POCKET=17 DX=%s DY=%s" % (dx, dy), "E_BAD_PARAMETER")
    # Inside half a pitch, yet past the reach: a rear-row pocket's back wall, a front-row pocket's front wall
    expect_refusal(m, "CAL_TOUCH POCKET=14 DX=0 DY=-39.9", "E_BAD_PARAMETER outside the reach")
    expect_refusal(m, "CAL_TOUCH POCKET=17 DX=0 DY=39.9", "E_BAD_PARAMETER outside the reach")
    m.send("GRIP")
    expect_refusal(m, "CAL_TOUCH POCKET=14 DX=0 DY=0", "E_CARD_HELD")
    m.send("RELEASE")
    m.send("CAL_TOUCH POCKET=17 DX=0 DY=-39.9")                         # the wall the reach does get to
    m.send("CAL_TOUCH POCKET=14 DX=0 DY=39.9")


def test_set_level_offset_refuses_and_keeps_its_values():
    m = Machine()
    for line in ("SET_LEVEL_OFFSET LEVEL=2 DZ=0", "SET_LEVEL_OFFSET LEVEL=-1 DZ=0", "SET_LEVEL_OFFSET DZ=0",
                 "SET_LEVEL_OFFSET LEVEL=0 DZ=0.91", "SET_LEVEL_OFFSET LEVEL=1 DZ=-2.01"):
        expect_refusal(m, line, "E_BAD_PARAMETER")
    assert not m.saved
    m.send("SET_LEVEL_OFFSET LEVEL=0 DZ=-1.25")                         # allowed before HOME: moves nothing
    m.power_cut()
    assert m.saved == {"l0_dz": -1.25}, "kept across a restart, as [save_variables] keeps it"


def test_a_level_offset_is_used_by_every_travel_height():
    """A bottom level 1.5 mm low and a top level 0.6 mm high (bins on their shelves): with SET_LEVEL_OFFSET each command
    that computes a travel height uses the level's real one, and the model finds no rule broken."""
    err = {0: -1.5, 1: 0.6}
    m = Machine(level_err=err)
    m.surface = {17: 0.0, 24: 4.0}
    m.send("SET_LEVEL_OFFSET LEVEL=0 DZ=-1.5")
    m.send("SET_LEVEL_OFFSET LEVEL=1 DZ=0.6")
    m.send("HOME")                                                      # ends at the top level's real travel height
    assert abs(m.phys("z") - (-1.0 + 0.6)) < 1e-9
    m.send("GOTO_POCKET POCKET=17")                                     # _GOTO: level change in the well
    assert abs(m.phys("z") - (-101.0 - 1.5)) < 1e-9
    m.send("TOUCH")                                                     # TOUCH: start, bound and reading
    assert abs(m.c["touch_z"] - (-101.0 - 1.5 - 41.3)) < 1e-9
    m.send("TOUCH")
    m.send("LIFT")                                                      # LIFT
    assert abs(m.phys("z") - (-102.5)) < 1e-9
    m.send("CAL_TOUCH POCKET=17 DX=0 DY=0")
    m.send("GOTO_STATION")
    m.send("PARK")                                                      # PARK: back up to the top level's height
    assert abs(m.phys("z") - (-0.4)) < 1e-9
    m.send("GOTO_POCKET POCKET=24"); m.send("TOUCH")
    assert abs(m.c["touch_z"] - (-0.4 - 41.3 + 4.0)) < 1e-9
    m.send("LIFT")
    for sub in m.render(m.idle):                                        # the idle timeout parks at the real height
        m.run(sub)
    assert m.homed == set() and m.in_well() and abs(m.phys("z") + 0.4) < 1e-9


def test_without_the_level_offset_the_same_wall_breaks_a_rule():
    """The model must see the difference, or the test above proves nothing."""
    m = Machine(level_err={0: -1.5, 1: 0.0})
    m.send("HOME")
    try:
        m.send("GOTO_POCKET POCKET=17")
    except Crash:
        return
    raise AssertionError("travelling at the drawn height on a level 1.5 mm low went unnoticed")


def test_set_level_offset_moves_a_waiting_head_to_the_new_height():
    m = Machine(level_err={1: 0.5})
    m.service_measures = False      # no count before the offset: the level sits 0.5 high and nothing has said so yet
    m.send("HOME")                                                      # at the drawn -1.0 in the well
    m.send("SET_LEVEL_OFFSET LEVEL=1 DZ=0.5")
    assert abs(m.pos["z"] + 0.5) < 1e-9
    m.send("GOTO_POCKET POCKET=24")                                     # not "down": it is at the new travel height
    m.send("SET_LEVEL_OFFSET LEVEL=0 DZ=-0.3")                          # another level: the head stays
    assert abs(m.pos["z"] + 0.5) < 1e-9


def test_a_bottom_level_set_low_never_probes_past_the_lift_s_end():
    """DZ -2.0 on the bottom level puts its floor at z_min; TOUCH's bound is held at z_min, not 2.0 mm under it."""
    m = Machine(level_err={0: -2.0})
    m.send("SET_LEVEL_OFFSET LEVEL=0 DZ=-2.0")
    m.send("HOME"); m.send("GOTO_POCKET POCKET=17")
    m.switch_dead = True
    try:
        m.send("TOUCH")
    except Refused as e:
        assert str(e).startswith("No trigger")
    else:
        raise AssertionError("a dead switch was not reported")
    assert m.deepest <= 0.0 + 1e-9 and m.pos["z"] >= m.lim["z"][0] - 1e-9


def idle_parks_a_waiting_head_on_a_low_level(cfg=None):
    """A bottom level 1.5 mm low, calibrated (DZ -1.5), the head waiting over one of its pockets at that level's real
    travel height: does the idle timeout take it for "up" and park it? (T-0210)"""
    m = Machine(cfg=cfg, level_err={0: -1.5})
    m.saved = {"l0_dz": -1.5}
    m.send("HOME"); m.send("GOTO_POCKET POCKET=14")
    assert m.c["level"] == 0 and abs(m.phys("z") - (-101.0 - 1.5)) < 1e-9
    for sub in m.render(m.idle):
        m.run(sub)
    return m.homed == set() and m.in_well() and abs(m.phys("z") - (-1.0)) < 1e-9


def test_the_idle_timeout_judges_up_by_the_level_offset():
    """[idle_timeout] parks a head that is up and releases one that is down in place. "Up" must be the level's
    calibrated travel height: judged against the drawn one, a head waiting over a low level reads as down and is left
    over the pocket with the motors off, where an unpowered lift sinks into it. Until T-0210 only replay.py's
    word-for-word match with _SIM_IDLE guarded the offset in this line."""
    assert idle_parks_a_waiting_head_on_a_low_level(), "the idle timeout left a waiting head over a low level"
    cfg = parse_cfg(HERE / "config" / "machine.cfg")
    gcode = cfg["idle_timeout"]["gcode"]
    assert gcode.count("+ dz - 0.01") == 1, "the idle timeout's height test moved: update this check"
    cfg["idle_timeout"]["gcode"] = gcode.replace("+ dz - 0.01", "- 0.01")       # the same line without the offset
    assert not idle_parks_a_waiting_head_on_a_low_level(cfg), "the check cannot see an idle timeout without the offset"


POLE_PAIR_MM = 62.61 * 4 / 200      # what a stalled motor loses, or a multiple: 4 full steps [derived]


def slips(m):
    return m.saved.get("track_slips", 0)


def idle(m):
    """600 s with no command."""
    for sub in m.render(m.idle):
        m.run(sub)


def in_the_well_homed(**kw):
    m = Machine(**kw)
    m.send("HOME")
    assert slips(m) == 0, "the first HOME after a start has nothing to compare with"
    return m


def test_a_track_stall_is_counted_at_the_next_home():
    """A jammed cart loses whole pole pairs and nothing says so (T-0369, finding T-0336). The next HOME finds the motor's
    step count off and `track_slips` goes up by one, once. A HOME after ordinary work, or with the switch tripping up
    to 0.2 mm elsewhere, adds nothing."""
    m = in_the_well_homed()
    for lost in (0.0, 0.2, -0.2, 0.0):
        m.send("GOTO_POCKET POCKET=33"); m.send("TOUCH"); m.send("LIFT"); m.send("PARK")
        m.err["x"] = lost                                   # not a stall: under half a pole pair
        m.send("HOME")
        assert slips(m) == 0, lost
    for n, pairs in enumerate((1, -1, 2, 40), 1):           # the cart behind or ahead of what the motor was told
        m.err["x"] = -pairs * POLE_PAIR_MM
        m.run("HOME")
        assert slips(m) == n and any("track motor slipped" in i for i in m.info), pairs
        m.run("HOME")
        assert slips(m) == n, "a stall is counted once"


LOOK_EVERY = 5                       # machine.cfg `_TRACK.look_every`; ICD-03 section 4 states it
DOWN, UP = "GOTO_POCKET POCKET=14", "GOTO_POCKET POCKET=33"      # a pocket on each level


def test_a_level_change_looks_for_a_stall_every_fifth_time():
    """T-0494: on every fifth level change with nothing on the cup the track is homed alone in the well, before the lift moves:
    a stall is counted there and then, once, and the cart is where the firmware has it. Never with a card held."""
    m = in_the_well_homed()
    assert m.vars["_TRACK"]["look_every"] == LOOK_EVERY
    m.send(UP)
    for n in range(1, 2 * LOOK_EVERY + 1):
        m.trace.clear()
        m.send(DOWN if n % 2 else UP)
        looked = "G28 X" in m.trace
        assert looked == (n % LOOK_EVERY == 0) and not {"G28 Y", "G28 Z"} & set(m.trace), (n, m.trace)
        assert m.vars["_TRACK"]["changes"] == n % LOOK_EVERY
        if looked:                                          # to the well, the look, then the lift
            moves = [t.split()[:2] for t in m.trace if t[:3] in ("G1 ", "G28")]
            at = moves.index(["G28", "X"])                  # twice: what the macro asks for, and homing_override's own
            assert moves[at - 1] == ["G1", "X0"] and moves[at + 1] == ["G28", "X"] and moves[at + 2][1][0] == "Z", moves
    assert slips(m) == 0 and m.c["level"] == 1
    m.vars["_TRACK"]["changes"] = LOOK_EVERY - 1
    m.err["x"] = POLE_PAIR_MM                               # the cart fell short on its way back
    m.send(DOWN)
    assert slips(m) == 1 and m.err["x"] == 0.0 and m.vars["_TRACK"]["look"] == 0
    m.send("HOME")
    assert slips(m) == 1 and m.homed == set("xyz"), "counted once, and HOME is the whole of HOME"
    m.vars["_TRACK"]["changes"] = LOOK_EVERY - 1
    m.send(DOWN if m.c["level"] else UP)
    m.vars["_TRACK"]["changes"] = LOOK_EVERY - 1
    m.send("GRIP"); m.trace.clear(); m.send(UP)
    assert "G28 X" not in m.trace and m.vars["_TRACK"]["changes"] == LOOK_EVERY - 1
    m.send("RELEASE"); m.vars["_TRACK"]["look_every"] = 0; m.trace.clear(); m.send(DOWN)
    assert "G28 X" not in m.trace, "0 is never"


def test_a_level_change_that_does_not_find_the_x_switch_leaves_the_lift_where_it_is():
    """The cart never reached the tower: the look ends as a failed HOME does, before the lift has moved, and the next HOME is
    the whole of it and counts a stall. Without the look the lift would have changed level wherever the cart stood."""
    m = in_the_well_homed()
    m.send(UP)
    m.vars["_TRACK"]["changes"] = LOOK_EVERY - 1
    m.x_jammed, z = True, m.phys("z")
    try:
        m.send(DOWN)
        raise AssertionError("accepted")
    except Refused as e:
        assert str(e) == "No trigger on stepper_x after full movement"
    assert m.homed == set() and m.phys("z") == z and slips(m) == 0
    expect_refusal(m, DOWN, "E_NOT_HOMED")
    m.x_jammed = False
    m.send("HOME")
    assert m.homed == set("xyz") and slips(m) == 1 and m.vars["_TRACK"]["look"] == 0


def test_a_restart_and_a_controller_without_the_count_say_nothing():
    m = in_the_well_homed()
    for name, val in Machine().vars["_TRACK"].items():      # a restart: Klipper's variables and the board's count start again
        m.vars["_TRACK"][name] = val
    m.homed, m.count_offset_mm = set(), 77.0
    m.send("HOME")
    assert slips(m) == 0
    m = Machine()
    m.has_tmc = False                                       # mcu-linux.cfg: last_home has no stepper_x
    m.send("HOME"); m.err["x"] = 5 * POLE_PAIR_MM; m.send("HOME")
    assert slips(m) == 0 and m.vars["_TRACK"]["known"] == 0


def test_the_idle_timeout_looks_for_a_stall_before_the_motors_let_go():
    """With the motor off the cart may be moved by hand and the count proves nothing, so a stall not yet seen is looked
    for first: HOME after PARK. After the motors have been off, a cart pushed along is no stall."""
    def stalled_then_idle(cfg=None):
        m = in_the_well_homed(cfg=cfg)
        m.err["x"] = -POLE_PAIR_MM                          # lost on the way back to the well, unseen
        idle(m)
        assert m.homed == set() and m.pins["lights"] == 0.0
        seen = slips(m)
        m.err["x"] = 30.0                                   # pushed along the rail with the motors off
        m.send("HOME")
        assert slips(m) == seen, "a cart moved with the motors off is not a stall"
        return seen
    assert stalled_then_idle() == 1
    cfg = parse_cfg(HERE / "config" / "machine.cfg")
    gcode = cfg["idle_timeout"]["gcode"]
    assert gcode.count("HOME\n") == 1
    cfg["idle_timeout"]["gcode"] = gcode.replace("HOME\n", "")
    assert stalled_then_idle(cfg) == 0, "the check cannot see an idle timeout that does not look"


def test_a_home_that_never_found_the_x_switch_is_a_stall():
    """A cart still jammed when HOME looks for the X switch: the motor is driven against it for the whole search and is
    then off, so there is no count to compare. The next HOME that ends counts one, however many failed before it."""
    m = in_the_well_homed()
    m.x_jammed = True
    for _ in range(3):
        expect_refusal(m, "HOME", "No trigger on stepper_x")
    idle(m)
    assert slips(m) == 0 and m.homed == set()
    m.x_jammed = False
    m.send("HOME")
    assert slips(m) == 1
    m.send("HOME")
    assert slips(m) == 1


def test_a_column_change_longer_than_the_idle_timeout_ends_in_home_and_a_count():
    """ADR-0027 section 6 (T-0369): parked, the end cap off, and the 600 s pass. The motors let go, nothing is refused by
    the timeout itself (PARK would be, with the loop open), and once the loop is closed nothing moves until HOME, nor past
    the starter until MEASURE_WALL. Without the timeout the same two are asked for: holding on would save nothing."""
    for waits in (True, False):
        m = wall_machine(2)
        m.send("HOME"); m.send("MEASURE_WALL"); m.send("GOTO_POCKET POCKET=9"); m.send("PARK")
        assert m.in_well() and m.phys("z") == -1.0
        m.open_cover()
        if waits:
            idle(m)
            assert m.homed == set(), "the motors are off"
            m.err["z"] -= 141.0                             # the lift sank to the bottom of the empty well
            idle(m)                                         # and firing again does nothing
        expect_refusal(m, "HOME", "E_COVER_OPEN")
        m.cover_open = False
        m.striker += 216.0                                  # the new column
        for cmd in ("PARK", "GOTO_POCKET POCKET=9", "MEASURE_WALL"):
            expect_refusal(m, cmd, "E_NOT_HOMED")
        m.send("HOME")
        assert m.c["wall_columns"] == 0
        m.send("MEASURE_WALL")
        assert m.c["wall_columns"] == 3 and slips(m) == 0


def test_set_level_offset_leaves_a_head_elsewhere_and_go_to_pocket_then_wants_a_lift():
    """ICD-03 section 1: SET_LEVEL_OFFSET moves a head waiting at the level's old travel height only in the well or over
    a pocket (at 1 or 2). After TRAY_RELEASE (at 0) it stays, so a raised level finds it low: the next GOTO_POCKET
    refuses E_HEAD_DOWN until a LIFT (T-0210)."""
    m = Machine()                                                       # the level is as drawn; the new DZ only raises
    m.send("HOME"); m.send("TRAY_RELEASE POCKET=%d" % m.c["tray_first"])  # the firmware's idea of its travel height
    assert m.c["at"] == 0 and m.c["level"] == 1 and abs(m.pos["z"] + 1.0) < 1e-9
    m.send("SET_LEVEL_OFFSET LEVEL=1 DZ=0.5")
    assert abs(m.pos["z"] + 1.0) < 1e-9, "at 0 the head stays where it is"
    expect_refusal(m, "GOTO_POCKET POCKET=33", "E_HEAD_DOWN")
    m.send("LIFT")
    assert abs(m.pos["z"] + 0.5) < 1e-9
    m.send("GOTO_POCKET POCKET=33")
    assert m.c["at"] == 2


def test_every_travel_command_may_follow_cal_touch_and_touch_may_not():
    """ICD-03 section 1 (T-0210): after CAL_TOUCH (at 4, down at the trip) CAL_TOUCH, LIFT, GOTO_POCKET, PARK,
    GOTO_STATION, TRAY_RELEASE and MEASURE_WALL all rise first and run; TOUCH is refused until a GOTO_POCKET."""
    for line in ("CAL_TOUCH POCKET=32 DX=27.2 DY=0", "LIFT", "GOTO_POCKET POCKET=5", "PARK", "GOTO_STATION",
                 "TRAY_RELEASE POCKET=%d" % Machine().c["tray_first"], "MEASURE_WALL"):
        m = Machine()
        m.send("HOME"); m.send("CAL_TOUCH POCKET=32 DX=0 DY=0")
        assert m.c["at"] == 4
        expect_refusal(m, "TOUCH", "E_NOT_AT_POCKET")
        m.send(line)                                                    # refuses nothing; the model checks every move
        c = m.c
        travel = 0 - c["trip"] - c["pitch_z"] * (c["levels"] - 1 - c["level"])
        assert line.startswith("CAL_TOUCH") or abs(m.pos["z"] - travel) < 0.01, "%s left the head down" % line


def test_cal_touch_refuses_the_camera_bay():
    """The bay under the photo station (ICD-01 section 3) has no floor, and the camera is below it (T-0210; the twin
    refuses both station positions, finding T-0131)."""
    m = Machine()
    m.send("HOME")
    expect_refusal(m, "CAL_TOUCH POCKET=%d DX=0 DY=0" % m.c["bay_pocket"], "E_UNKNOWN_POCKET the camera bay")


def test_smoke_gcode_runs_clean_on_a_calibrated_model():
    """run.sh needs smoke.gcode accepted line for line by Klipper, which has no walls; the model has them. Every
    pocket holds a stack, as Klipper's batch-mode probe always trips; the levels sit where smoke.gcode says. Batch mode
    cannot count the wall, so neither does the model here: every pocket is on the starter (T-0223)."""
    m = Machine(level_err={0: -0.4, 1: 0.3})
    m.service_measures = False
    m.saved = {"l0_dz": -0.4, "l1_dz": 0.3}
    m.surface = {p: 10.0 for p in range(1, 37)}
    for line in (HERE / "smoke.gcode").read_text().splitlines():
        if line.split(";")[0].strip():
            m.send(line)
    assert m.in_well() and m.c["at"] == 1



# ---- T-0169: the rack drive, MEASURE_WALL and the cover loop (ADR-0027 sections 1 and 6, ICD-03) ----------------------

def wall_machine(n, off=0.0):
    """A homed model of an n-column wall whose striker is met `off` mm from its nominal (seams, backlash, print)."""
    m = Machine()
    m.service_measures = False
    m.striker = PARAMS["Wall"](n).striker_travel_mm + off
    m.send("HOME")
    return m


def watch_arrivals(m):
    """Every X move that took the wall-end lever from open to pressed, as (start, end)."""
    seen, move = [], m.move

    def watched(target):
        before, x0 = m.wall_pressed(), m.phys("x")
        move(target)
        if not before and m.wall_pressed():
            seen.append((x0, m.phys("x")))
    m.move = watched
    return seen


def test_measure_wall_counts_two_three_and_four_columns():
    """Each width, with the striker anywhere the seams and backlash can put it (ADR-0027: up to 0.45 mm a joint, backlash
    0.20 to 0.70): the count is right, the travel is the trip to within one step and never short of it, the lever is
    met moving right in one step, never pushed more than WALL_LEVER_OVERTRAVEL (the model crashes), and the cart ends in
    the well at travel height, homed."""
    c = Machine().c
    sent = 0
    for n in (2, 3, 4):
        worst = n * PARAMS["SEAM_TOLERANCE_MM"] + 0.70
        for off in (-worst, -1.0, 0.0, 0.2, 0.45, 1.3, worst, 9.9, -9.9):
            m = wall_machine(n, off)
            arrivals = watch_arrivals(m)
            m.send("MEASURE_WALL")
            sent += 1
            assert m.c["wall_columns"] == n, (n, off, m.c["wall_columns"])
            t = m.c["wall_travel"]
            assert m.striker - 1e-9 <= t <= m.striker + c["wall_step"] + 1e-9, (n, off, t, m.striker)
            assert len(arrivals) == 1 and arrivals[0][1] > arrivals[0][0], "the switch is met moving right, once"
            assert arrivals[0][1] - arrivals[0][0] <= c["wall_step"] + 1e-9, "met by a step, not by a run"
            assert (m.phys("x"), m.phys("y")) == (0.0, 0.0) and m.c["at"] == 0 and m.homed == set("xyz")
            assert abs(m.phys("z") - m.travel(m.c["level"])) < 1e-9
            assert m.info[-1] == "MEASURE_WALL travel %.2f mm: %d columns" % (t, n)
    return sent, 0


def test_measure_wall_counts_from_anywhere_and_at_either_level():
    sent = 0
    for start in ("PARK", "GOTO_POCKET POCKET=9", "GOTO_POCKET POCKET=28", "GOTO_STATION", "CAL_TOUCH POCKET=20 DX=0 DY=0"):
        m = wall_machine(3, 0.25)
        m.send("MEASURE_WALL")                              # the third column is beyond the starter until measured
        m.send(start)
        m.send("MEASURE_WALL")
        sent += 3
        assert m.c["wall_columns"] == 3 and m.phys("x") == 0.0
        m.send("GOTO_POCKET POCKET=9")                      # and it goes on working
        sent += 1
    return sent, 0


def test_a_trip_outside_every_window_is_e_wall_count():
    """The fault ADR-0027 names: the travel fits no whole column count. A striker just short of a window is met by the
    run to that window (inside the lever's over-travel) and seen pressed at the window's first point."""
    sent = 0
    for n in (2, 3, 4):
        m = wall_machine(n, -10.6)
        expect_failure(m, "MEASURE_WALL", "E_WALL_COUNT tripped outside every window")
        sent += 1
        assert m.c["wall_columns"] == 0 and m.phys("x") == 0.0 and m.homed == set("xyz")
    return sent, sent


def test_no_cap_and_a_stuck_switch_are_e_wall_count():
    m = wall_machine(4)
    m.striker = float("inf")                                # the cap is off (the cover loop would have refused first)
    xs = []
    move = m.move
    m.move = lambda t: (move(t), xs.append(m.phys("x")))
    expect_failure(m, "MEASURE_WALL", "E_WALL_COUNT no trip")
    assert max(xs) == m.lim["x"][1] == 880.0 and m.phys("x") == 0.0     # searched to the last window's end, then home
    m = wall_machine(3)
    m.wire_broken.add("wall")                               # normally closed: a broken wire reads pressed (T-0244)
    expect_failure(m, "MEASURE_WALL", "E_WALL_COUNT wall-end switch pressed before the cart moved")
    assert m.phys("x") == 0.0
    return 2, 2


def dead_switch_search(n, off, contact, cfg=None):
    """MEASURE_WALL on an n-column wall whose striker is `off` mm from nominal, with a wall-end switch that never trips
    (its contact stays closed: welded, or the lever broken off; a broken wire reads pressed since T-0244 and is refused
    before the cart moves) and something hard `contact` mm past where the lever meets the striker.
    Returns the model after the search."""
    m = Machine(cfg)
    m.service_measures = False
    m.striker = PARAMS["Wall"](n).striker_travel_mm + off
    m.send("HOME")
    m.wall_switch_dead = True
    m.cap = m.striker + contact
    expect_failure(m, "MEASURE_WALL", "E_WALL_COUNT no trip")
    return m


def test_a_dead_switch_meets_the_cap_no_faster_than_the_search_speed():
    """T-0223. A wall-end switch that never trips (contact stuck closed; T-0244 made a broken wire read pressed, which
    MEASURE_WALL refuses before moving), so MEASURE_WALL never sees a trip and searches every
    window to the last possible striker's (880), ending E_WALL_COUNT no trip. On a shorter wall the cart meets the cap
    on the way. For every width, the striker anywhere in its window and the hard stop anywhere from the switch bottoming
    out to the motor meeting the cap's wall (CAP_CONTACT_MM): the cart meets it no faster than the search speed, every
    move commanded into it is at the search speed or slower (never travel speed), and the cart is back in the well,
    homed, with its X right (by HOME: a plain move from the lost X would hit the tower end). Prints the worst case."""
    c = Machine().c
    f_wall = c["f_wall"] / 60
    worst = {"v": (0.0, None), "stalled": (0.0, None)}
    sent = 0
    for n in (2, 3, 4):
        for off in (-9.9, -5.0, -1.15, 0.0, 0.45, 1.0, 5.0, 7.0, 8.5, 9.45, 9.9):
            for contact in CAP_CONTACT_MM:
                m = dead_switch_search(n, off, contact)
                sent += 2
                assert m.homed == set("xyz") and abs(m.phys("x")) < 1e-9 and m.err["x"] == 0.0, (n, off, contact)
                assert m.c["wall_columns"] == 0 and m.c["at"] == 1
                for v, commanded in m.cap_hits:
                    assert v <= f_wall + 1e-9 and commanded <= f_wall + 1e-9, (n, off, contact, v, commanded)
                if n < 4 or m.cap < m.lim["x"][1] - 1e-6:
                    assert m.cap_hits, "the model never met the cap on a %d-column wall" % n
                v = max((h[0] for h in m.cap_hits), default=0.0)
                if v > worst["v"][0]:
                    worst["v"] = (v, (n, off, contact))
                if m.stalled_mm > worst["stalled"][0]:
                    worst["stalled"] = (m.stalled_mm, (n, off, contact))
    print("    dead wall-end switch: met the cap at up to %.1f mm/s %s; up to %.1f mm of travel commanded against it %s"
          % (worst["v"][0], worst["v"][1], worst["stalled"][0], worst["stalled"][1]))
    return sent, sent // 2


def test_the_t0169_search_would_have_met_the_cap_at_travel_speed():
    """The same dead switch on T-0169's search (runs between windows at travel speed, back to the well by a plain move):
    the check above must catch it, so it is not passing by accident."""
    cfg = parse_cfg(HERE / "config" / "machine.cfg")
    old = cfg["gcode_macro MEASURE_WALL"]["gcode"].replace("F={ c.f_xy if n == c.wall_min else c.f_wall }", "F={ c.f_xy }")
    assert old != cfg["gcode_macro MEASURE_WALL"]["gcode"]
    cfg["gcode_macro MEASURE_WALL"]["gcode"] = old
    m = dead_switch_search(2, 9.9, CAP_CONTACT_MM[1], cfg)
    assert max(h[0] for h in m.cap_hits) > m.c["f_wall"] / 60 + 1, "travel speed did not show at the cap"
    assert max(h[1] for h in m.cap_hits) == m.c["f_xy"] / 60
    end = cfg["gcode_macro _WALL_END"]["gcode"]
    cfg["gcode_macro _WALL_END"]["gcode"] = end.replace("G28\n", "G90\nG1 X0 F{ c.f_xy }\n")
    assert cfg["gcode_macro _WALL_END"]["gcode"] != end
    try:
        dead_switch_search(2, 0.0, CAP_CONTACT_MM[0], cfg)
    except Crash as e:
        assert "tower end" in str(e)
        return 2, 1
    raise AssertionError("a plain move home from a lost X did not reach the tower end in the model")


def test_measure_wall_refusals_move_nothing():
    m = Machine()
    expect_refusal(m, "MEASURE_WALL", "E_NOT_HOMED")
    m.send("HOME")
    m.send("GRIP")
    expect_refusal(m, "MEASURE_WALL", "E_CARD_HELD")
    m.send("RELEASE")
    m.send("GOTO_POCKET POCKET=20")
    m.send("TOUCH")
    expect_refusal(m, "MEASURE_WALL", "E_HEAD_DOWN")
    m.send("LIFT")
    m.open_cover()
    expect_refusal(m, "MEASURE_WALL", "E_COVER_OPEN")
    return 4, 4


def test_the_measured_wall_limits_every_move():
    """Before a MEASURE_WALL (start-up, or the cover loop opened) every X move is held to the two-column starter, the
    shortest wall there is, whatever the wall really is (T-0223): a two-column wall can no longer reach its cap. After
    one, the measured wall: at two columns the third column's pockets are refused; at three and four they are reached.
    The fourth column's ids (37 to 48) follow the measured wall too (T-0224): `test_the_fourth_columns_ids_...`."""
    sent = refused = 0
    third = (25, 26, 27, 28, 34)                            # pocket columns 6 to 8: column 3, ids by column (T-0177)
    for n in (2, 3, 4):
        m = wall_machine(n)
        assert m.c["wall_columns"] == 0
        for pocket in third:
            expect_refusal(m, "GOTO_POCKET POCKET=%d" % pocket, "E_UNKNOWN_POCKET beyond the starter")
        expect_refusal(m, "CAL_TOUCH POCKET=15 DX=27.2 DY=0", "E_BAD_PARAMETER outside the reach")
        expect_refusal(m, "CAL_TOUCH POCKET=25 DX=0 DY=0", "E_UNKNOWN_POCKET beyond the starter")
        m.send("GOTO_POCKET POCKET=15")                     # the starter's last pocket column is reached
        m.send("SET_POCKET_OFFSET POCKET=15 DX=3.0 DY=0")
        m.send("GOTO_POCKET POCKET=15")                     # plus a full offset: 2 mm short of the striker
        assert abs(m.phys("x") - (433.0 + 3.0)) < 1e-9 and m.phys("x") < m.striker if n == 2 else True
        sent += 5 + len(third)
        refused += 2 + len(third)
        m.send("MEASURE_WALL")
        sent += 1
        assert m.c["wall_columns"] == n
        if n == 2:
            for pocket in third:
                expect_refusal(m, "GOTO_POCKET POCKET=%d" % pocket, "E_UNKNOWN_POCKET beyond the measured wall")
            expect_refusal(m, "CAL_TOUCH POCKET=15 DX=27.2 DY=0", "E_BAD_PARAMETER outside the reach")
            sent += len(third) + 1
            refused += len(third) + 1
        else:
            for pocket in third:
                m.send("GOTO_POCKET POCKET=%d" % pocket)
                sent += 1
        m.open_cover()                                      # the count is forgotten with the loop: held again after HOME
        m.cover_open = False
        m.send("HOME")
        expect_refusal(m, "GOTO_POCKET POCKET=27", "E_UNKNOWN_POCKET beyond the starter")
        sent += 2
        refused += 1
    return sent, refused


def test_an_unmeasured_two_column_wall_would_have_reached_its_cap_under_t0169():
    """T-0169 held an unmeasured wall to `cols` (the MVP's three columns; gone since T-0263): on a two-column wall the
    third column's pocket drove the cart past the striker. The check must catch that macro."""
    cfg = parse_cfg(HERE / "config" / "machine.cfg")
    body = cfg["gcode_macro _GOTO"]["gcode"]
    cfg["gcode_macro _GOTO"]["gcode"] = body.replace("else c.wall_min", "else 3")
    assert cfg["gcode_macro _GOTO"]["gcode"] != body
    m = Machine(cfg)
    m.service_measures = False
    m.striker = PARAMS["Wall"](2).striker_travel_mm
    m.send("HOME")
    try:
        m.send("GOTO_POCKET POCKET=27")
    except Crash as e:
        assert "past the striker" in str(e)
        return 2, 0
    raise AssertionError("the old limit did not reach the cap in the model")


def test_with_the_cover_loop_open_no_move_starts():
    """ICD-03 section 4: every command that moves a motor refuses E_COVER_OPEN, first, and moves nothing; the ones that
    move none still work. After it closes, nothing moves until HOME, and the measured wall is forgotten."""
    m = wall_machine(3)
    m.send("MEASURE_WALL")
    m.send("GOTO_POCKET POCKET=8")
    assert m.c["wall_columns"] == 3 and m.c["wall_travel"] > 0.0
    m.open_cover()
    assert m.c["wall_columns"] == 0 and m.c["level"] == -1
    assert m.c["wall_travel"] == 0.0                        # as after a restart, not the old wall's travel (T-0299)
    moving = ("HOME", "PARK", "LIFT", "TOUCH", "GOTO_POCKET POCKET=4", "GOTO_STATION", "TRAY_RELEASE POCKET=10",
              "CAL_TOUCH POCKET=4 DX=0 DY=0", "MEASURE_WALL")
    for line in moving:
        expect_refusal(m, line, "E_COVER_OPEN")
    # Checked before anything else (review of T-0169, defect 4; T-0224): TRAY_RELEASE with a card held or a pocket that
    # is not a tray still answers E_COVER_OPEN, as GOTO_POCKET with an unknown id does.
    m.send("GRIP")
    for line in ("TRAY_RELEASE POCKET=10", "TRAY_RELEASE POCKET=4", "GOTO_POCKET POCKET=99", "CAL_TOUCH POCKET=99 DX=0 DY=0"):
        expect_refusal(m, line, "E_COVER_OPEN")
    m.send("RELEASE")
    for line in ("GRIP", "RELEASE", "LIGHTS ON=1", "SET_POCKET_OFFSET POCKET=4 DX=0.1 DY=0.1",
                 "SET_LEVEL_OFFSET LEVEL=0 DZ=0.1"):
        before = (dict(m.pos), dict(m.err))
        m.send(line)
        assert (m.pos, m.err) == before, line
    m.cover_open = False
    expect_refusal(m, "GOTO_POCKET POCKET=4", "E_NOT_HOMED")
    m.send("HOME")
    m.send("MEASURE_WALL")
    m.send("GOTO_POCKET POCKET=4")
    return len(moving) + 15, len(moving) + 5


def test_a_running_move_finishes_then_holds():
    """The loop opens part-way through a carried GOTO (after its second G1): the command still ends over its pocket,
    then press_gcode runs and the next command is refused."""
    m = wall_machine(3)
    m.send("GOTO_POCKET POCKET=4")
    m.send("GRIP")
    m.cover_opens_after = 1
    m.send("GOTO_POCKET POCKET=23")
    assert m.cover_open and m.c["pocket"] == 23 and m.c["at"] == 2
    assert (round(m.phys("x"), 6), round(m.phys("y"), 6)) == (361.0, 107.0)
    m.open_cover()                                          # Klipper now runs the button's script
    expect_refusal(m, "TOUCH", "E_COVER_OPEN")
    assert m.pins["pump"] == 1.0, "the held card stays held"
    return 3, 1


def test_the_cover_loop_opening_mid_search_stops_the_cart_where_it_is():
    m = wall_machine(4)
    m.cover_opens_after = 6
    xs = []
    move = m.move
    m.move = lambda t: (move(t), xs.append(m.phys("x")))
    expect_failure(m, "MEASURE_WALL", "E_COVER_OPEN during MEASURE_WALL")
    assert m.phys("x") == xs[-1] > 0, "nothing more moved, not even back to the well"
    assert len(xs) <= 7
    return 1, 1


def test_both_switches_are_on_icd02s_pins():
    """ICD-02 section 2 (T-0071, T-0244): the cover loop on `^PA0` (pressed = open), the wall-end switch normally closed
    on `^PA1`, no invert, as the home switches."""
    cfg = Machine().cfg
    assert cfg["gcode_button cover_loop"]["pin"] == "^COVER" and cfg["gcode_button wall_end"]["pin"] == "^WALL_END"
    pins = parse_cfg(HERE / "config" / "mcu-skr-mini-e3-v3.cfg")["board_pins"]["aliases"]
    assert "COVER=PA0" in pins and "WALL_END=PA1" in pins


def test_the_switches_read_normally_closed_without_inversion():
    """ICD-02 section 2 and ADR-0019 decision 11 (T-0244): the five switches and the cover loop read `^PIN`, pull-up and
    no `!`. Then a broken wire on any of them stops what reads it before that part moves: HOME on the axis's switch,
    TOUCH before the probe moves, MEASURE_WALL before the cart moves. The model reads every switch through its wiring
    (`reads`), so the same file with `^!` must fail at rest: one case per switch shows it."""
    cfg = Machine().cfg
    for sw, (sec, opt) in SWITCH_PINS.items():
        assert cfg[sec][opt].startswith("^") and "!" not in cfg[sec][opt], (sw, cfg[sec][opt])
    sent = 0
    for a in "zyx":                                         # HOME's order: the broken switch's axis refuses
        m = Machine()
        m.wire_broken.add(a)
        expect_failure(m, "HOME", "Endstop stepper_%s still triggered after retract" % a)
        assert a not in m.homed
        sent += 1
    m = Machine()
    m.surface[14] = 30.5
    m.send("HOME"); m.send("GOTO_POCKET POCKET=14")
    z = m.phys("z")
    m.wire_broken.add("cup")
    expect_failure(m, "TOUCH", "Probe triggered prior to movement")
    assert m.phys("z") == z and not m.strikes
    m = wall_machine(3)
    m.wire_broken.add("wall")
    expect_failure(m, "MEASURE_WALL", "E_WALL_COUNT wall-end switch pressed before the cart moved")
    assert m.phys("x") == 0.0
    m = Machine()
    m.service_measures = False
    m.send("HOME")
    m.wire_broken.add("cover")
    expect_failure(m, "GOTO_POCKET POCKET=14", "E_COVER_OPEN")
    sent += 5

    # The old polarity, `^!`: each switch reads pressed at rest. The model must see it, or the checks above prove nothing.
    text = (HERE / "config" / "machine.cfg").read_text()
    for sw, (sec, opt) in SWITCH_PINS.items():
        if sw == "cover":
            continue
        old = cfg[sec][opt]
        broken = dict((s, dict(o)) for s, o in cfg.items())
        broken[sec][opt] = old.replace("^", "^!")
        assert ("%s: %s" % (opt, old)) in text
        m = Machine(broken)
        m.service_measures = False
        if sw in "xyz":
            expect_failure(m, "HOME", "Endstop stepper_%s still triggered after retract" % sw)
            m = Machine(broken)
            m.wire_broken.add(sw)                           # `^!` and a broken wire: never triggers
            try:
                m.send("HOME")
            except Crash:
                pass
            else:
                raise AssertionError("`^!` on %s with a broken wire was not a crash" % sw)
        elif sw == "cup":
            m.send("HOME"); m.send("GOTO_POCKET POCKET=14")
            expect_failure(m, "TOUCH", "Probe triggered prior to movement")
        else:
            m.send("HOME")
            expect_failure(m, "MEASURE_WALL", "E_WALL_COUNT wall-end switch pressed before the cart moved")
        sent += 1
    return sent, sent



# ---- T-0224: one-sided arrival on the rack, the fourth column's ids --------------------------------------------------

def track_moves(pts):
    """The track moves among a path's corners, as (from x, to x)."""
    return [(a[0], b[0]) for a, b in zip(pts, pts[1:]) if abs(b[0] - a[0]) > 1e-9]


def test_every_pocket_is_arrived_at_moving_right():
    """ADR-0027 Amendment 1 (T-0224): the last track move into a pocket is to the right, whichever side the cart came
    from, with the pump on and off, so the rack's backlash is the same at every arrival. A pocket left of the cart is
    passed by `arrive_over` and come back to; one to its right is reached directly; the well is reached moving left.
    Every pocket to every pocket on the measured four-column wall (47 x 47: the camera bay is none, T-0313), the station and CAL_TOUCH included, and
    the corners stay the twin's (`movetime.travel_path`)."""
    n = 0
    over = Machine().c["arrive_over"]
    for pump in (False, True):
        m = wall_machine(4)
        m.send("MEASURE_WALL")
        if pump:
            m.send("GRIP")
        ids = [p for p in range(1, 2 * 3 * 4 * m.c["levels"] + 1) if p != NO_FLOOR[1]]
        for a in ids:
            for b in ids:
                m.send(goto(a))
                start = where(m)
                got = path_of(m, goto(b))
                moves = track_moves(got)
                assert not moves or moves[-1][1] > moves[-1][0], (pump, a, b, got)
                left = got[-1][0] < start[0] - 1e-6 and start[2] == got[-1][2]
                assert left == any(abs(x1 - (got[-1][0] - over)) < 1e-9 for _, x1 in moves), (pump, a, b, got)
                assert same(got, MT.travel_path(start, where(m), carrying=pump)), (pump, a, b, got)
                n += 1
            m.send(goto(a))
            moves = track_moves(path_of(m, "PARK"))
            assert not moves or moves[-1][1] < moves[-1][0], (pump, a, "park")       # the well: no overshoot into the tower
            n += 1
        if not pump:
            for a, x in ((16, 269.0), (4, 53.0)):               # CAL_TOUCH at DX -20 from the far side: ends moving right
                m.send("GOTO_POCKET POCKET=42")
                moves = track_moves(path_of(m, "CAL_TOUCH POCKET=%d DX=-20.0 DY=0" % a))
                assert moves[-1] == (x - over, x) and abs(m.phys("x") - x) < 1e-9, (a, moves)
                m.send("LIFT")
                n += 2
    return n, 0


def test_a_pocket_reached_from_each_side_ends_moving_right():
    """The macro test the task asks for: pocket 16 (column 1's first pocket column, x 289, front row, bottom level) from
    the well side (pocket 4, x 73) and from the far side (pocket 42, x 865), empty and with a card held. From the left: one move, ending right.
    From the right: past it to 288, then back to 289. With a card held and the target in the front row, the return is
    made before the reach goes out, behind the rule's line."""
    m = wall_machine(4)
    m.send("MEASURE_WALL")
    over = m.c["arrive_over"]
    m.send("GOTO_POCKET POCKET=4")
    assert track_moves(path_of(m, "GOTO_POCKET POCKET=16")) == [(73.0, 289.0)]
    m.send("GOTO_POCKET POCKET=42")
    assert track_moves(path_of(m, "GOTO_POCKET POCKET=16")) == [(865.0, 289.0 - over), (289.0 - over, 289.0)]
    m.send("GOTO_POCKET POCKET=42")                             # front row, x 865
    m.send("GRIP")
    got = path_of(m, "GOTO_POCKET POCKET=16")                   # front row, x 289
    assert got == [(865.0, 107.0, 0), (865.0, 10.0, 0), (288.0, 10.0, 0), (289.0, 10.0, 0), (289.0, 107.0, 0)], got
    m.send("RELEASE")
    return 6, 0


def test_without_one_sided_arrival_the_check_fails():
    """The check bites: with `arrive_over` 0 (the macro of before T-0224) a pocket left of the cart is reached moving
    left, and the twin's paths of before T-0224 (`over=0`) are what the macro makes."""
    m = wall_machine(4)
    m.send("MEASURE_WALL")
    m.c["arrive_over"] = 0.0
    m.send("GOTO_POCKET POCKET=42")
    start = where(m)
    got = path_of(m, "GOTO_POCKET POCKET=16")
    assert track_moves(got) == [(865.0, 289.0)], got
    assert same(got, MT.travel_path(start, where(m), over=0.0))
    return 2, 0


def test_a_target_a_hair_to_the_left_is_a_ruled_move():
    """T-0263: one threshold (`eps`, the twin's movetime.ARRIVE_EPS_MM) decides both the travel rule (`ruled`) and the
    overshoot (`over`). With a card held in the front row and the target 0.0005 mm to the left (pocket 4's own offset
    moved by -0.0005), the reach is drawn back to the rear row before the track moves, the track passes the target by
    `arrive_over` and comes back, and the reach goes out last: movetime.travel_path's corners. Under T-0224's two
    thresholds (`ruled` at 0.001, `over` at 1e-6) the same command ran the 1 mm overshoot with the reach out."""
    def run(cfg=None):
        m = Machine(cfg)
        m.send("HOME")
        m.send("GOTO_POCKET POCKET=4")                              # front row, x 73, y 107
        m.send("GRIP")
        m.send("SET_POCKET_OFFSET POCKET=4 DX=-0.0005 DY=0")
        start = where(m)
        got = path_of(m, "GOTO_POCKET POCKET=4")
        return m, start, got
    m, start, got = run()
    x, over = 73.0 - 0.0005, m.c["arrive_over"]
    assert same(got, [(73.0, 107.0, 0), (73.0, 10.0, 0), (x - over, 10.0, 0), (x, 10.0, 0), (x, 107.0, 0)]), got
    assert same(got, MT.travel_path(start, where(m), carrying=True)), got
    # Under the threshold neither moves the track first (T-0279: the twin tested `ruled` exactly until then).
    m = Machine()
    for line in ("HOME", "GOTO_POCKET POCKET=4", "GRIP", "SET_POCKET_OFFSET POCKET=4 DX=-0.0000005 DY=0"):
        m.send(line)
    start = where(m)
    got = path_of(m, "GOTO_POCKET POCKET=4")
    assert all(abs(p[1] - 107.0) < 1e-9 for p in got) and same(got, MT.travel_path(start, where(m), carrying=True)), got
    assert MT.ARRIVE_EPS_MM == 0.000001 and "{% set eps = 0.000001 %}" in m.cfg["gcode_macro _GOTO"]["gcode"]
    # The check bites: the macro of before T-0263 moves the track 1 mm with the held card forward of the line.
    cfg = parse_cfg(HERE / "config" / "machine.cfg")
    body = cfg["gcode_macro _GOTO"]["gcode"]
    old = "(x - printer.toolhead.position.x)|abs > eps)"
    assert body.count(old) == 1
    cfg["gcode_macro _GOTO"]["gcode"] = body.replace(old, "(x - printer.toolhead.position.x)|abs > 0.001)")
    try:
        run(cfg)
    except Crash as e:
        assert "forward of the rule's line" in str(e), e
        return 11, 0
    raise AssertionError("T-0224's two thresholds went unnoticed")


def test_arrive_over_takes_up_the_most_backlash():
    """`arrive_over` is the twin's (movetime reads it from this file) and longer than the rack's most backlash, 0.70 mm
    (params.RACK_BACKLASH_RANGE_MM; ADR-0027 Amendment 1), so the return move always turns the pinion through it."""
    c = Machine().c
    assert c["arrive_over"] == MT.LIMITS.arrive_over == 1.0
    assert c["arrive_over"] > PARAMS["RACK_BACKLASH_RANGE_MM"][1]


def test_the_fourth_columns_ids_follow_the_measured_wall():
    """Review of T-0169, defect 7 (T-0224): the id bound followed `cols` (the MVP's nine pocket columns), so a measured
    four-column wall refused its fourth column's ids. Now every id of a four-column wall is a pocket id and the X limit
    holds it to the measured wall: on four columns 37 to 48 are reached, calibrated and given offsets, 49 is not a
    pocket; on three, 37 is "beyond the measured wall"; before a MEASURE_WALL, "beyond the starter"."""
    sent = refused = 0
    m = wall_machine(4)
    expect_refusal(m, "GOTO_POCKET POCKET=40", "E_UNKNOWN_POCKET beyond the starter")
    expect_refusal(m, "GOTO_POCKET POCKET=49", "E_UNKNOWN_POCKET")
    m.send("MEASURE_WALL")
    for pid in range(37, 49):
        m.send("GOTO_POCKET POCKET=%d" % pid)
        assert abs(m.phys("x") - (m.c["x0"] + m.c["pitch_x"] * (9 + (pid - 1) % 3))) < 1e-9, pid
    m.send("SET_POCKET_OFFSET POCKET=48 DX=1.0 DY=-1.0")
    m.send("GOTO_POCKET POCKET=48")
    assert abs(m.phys("x") - 866.0) < 1e-9
    m.send("CAL_TOUCH POCKET=37 DX=0 DY=0")
    m.send("LIFT")
    for line in ("GOTO_POCKET POCKET=49", "SET_POCKET_OFFSET POCKET=49 DX=0 DY=0", "CAL_TOUCH POCKET=49 DX=0 DY=0"):
        expect_refusal(m, line, "E_UNKNOWN_POCKET")
    sent += 2 + 1 + 12 + 4 + 3
    refused += 2 + 3
    m = wall_machine(3)
    m.send("MEASURE_WALL")
    expect_refusal(m, "GOTO_POCKET POCKET=37", "E_UNKNOWN_POCKET beyond the measured wall")
    expect_refusal(m, "CAL_TOUCH POCKET=37 DX=0 DY=0", "E_UNKNOWN_POCKET beyond the measured wall")
    m.send("GOTO_POCKET POCKET=36")
    return sent + 4, refused + 2


# ---- T-0249: HOME's first approach against the over-travel budget (ICD-03 sections 4 and 5) ---------------------

def _home_overtravel():
    import importlib.util
    spec = importlib.util.spec_from_file_location("fw_home_overtravel", ROOT / "lanes" / "fw" / "home_overtravel.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_homes_first_approach_is_under_the_overtravel_ceiling():
    """machine.cfg's [stepper_z] homing_speed may not exceed the speed `home_overtravel.py` allows with mech's relief
    (T-0198, read from lanes/mech/lift_tolerance.py), and ICD-03 section 5 quotes that same ceiling (T-0249)."""
    import tempfile
    H = _home_overtravel()
    mech = ast.parse((ROOT / "lanes" / "mech" / "lift_tolerance.py").read_text())
    assert any(isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "RELIEF_BIN" for t in n.targets) for n in mech.body)
    assert H.RANGES["relief"][1] == H.mech_relief() > 0.3, "the relief is mech's (0.37), not fw's old 0.3"
    ceiling = H.speed_ceiling()
    cfg = HERE / "config" / "machine.cfg"
    first = H.machine_speeds(cfg)["first approach"]
    assert first == float(Machine().cfg["stepper_z"]["homing_speed"])
    assert first <= ceiling and H.first_approach_ok(cfg), f"machine.cfg homes the lift at {first:g} mm/s, over the {ceiling} mm/s ceiling"
    icd = (ROOT / "docs" / "interfaces" / "ICD-03-motion.md").read_text()
    said = re.search(r"Z first approach at most (\d+) mm/s", icd)
    assert said and int(said.group(1)) == ceiling, f"ICD-03 section 5 says {said and said.group(1)}; the budget gives {ceiling}"
    # The check must catch a first approach one step over the ceiling.
    text = cfg.read_text()
    old = "homing_speed: %g\nsecond_homing_speed" % first
    assert text.count(old) == 1
    with tempfile.TemporaryDirectory() as tmp:
        fast = Path(tmp) / "machine.cfg"
        fast.write_text(text.replace(old, "homing_speed: %d\nsecond_homing_speed" % (ceiling + 1)))
        assert not H.first_approach_ok(fast), "a first approach over the ceiling must be caught"


# ---- T-0293: HOME begun with the ceiling switch already pressed (ICD-03 section 4; T-0255's ask) -------------------

LEVER_OVER, LEVER_MD = 0.55, 0.50       # mm: the hinge lever's over-travel and movement differential (home_overtravel.py)


def pressed_home(over, lets_go, at="in a column", cfg=None):
    """HOME with the lift `over` mm short of the trip (0 or less than the differential) and the switch pressed, so that
    it lets go after `lets_go` mm down. Returns the machine; a refusal is raised."""
    m = Machine(cfg)
    m.service_measures = False
    m.send("HOME")
    if at == "in a column":
        m.surface[4] = 10.0
        m.send("GOTO_POCKET POCKET=4")                  # the front row, the bottom level
    m.power_cut()
    top = m.ceiling(m.c["levels"] - 1, well=True) if m.in_well() else m.ceiling(m.phys_level())
    m.err["z"] = top - over - m.pos["z"]
    m.z_lets_go_mm = lets_go
    m.trace.clear()
    m.send("HOME")
    return m


def test_home_begun_with_the_ceiling_switch_pressed():
    """A working switch pressed at the start, in the well or in a column: HOME goes on and ends where it always does. A
    lever that 2 mm down does not release: `Endstop stepper_z still triggered after retract`, before anything moves sideways. A
    retract shorter than the lever needs is caught."""
    H = _home_overtravel()
    assert (LEVER_OVER, LEVER_MD) == (H.OT_MIN, H.MD_MAX)
    for at in ("in the well", "in a column"):
        for over in (0.0, 0.25, LEVER_MD):
            m = pressed_home(over, LEVER_MD - over, at)
            assert max(abs(v) for v in m.err.values()) < 1e-9, "after HOME the firmware knows where it is"
            assert (m.phys("x"), m.phys("y"), m.phys("z")) == (0.0, 0.0, -1.0) and m.c["at"] == 1
            assert m.homed == set("xyz")
        try:
            m = pressed_home(0.0, 2.01, at)
        except Refused as e:
            assert str(e) == "Endstop stepper_z still triggered after retract"
        else:
            raise AssertionError("a lever 2 mm does not release must end HOME")
    # ICD-03 section 4: homing_retract_dist stays at 1.05 mm or more, the lever's over-travel and its differential.
    icd = (ROOT / "docs" / "interfaces" / "ICD-03-motion.md").read_text()
    least = float(re.search(r"`homing_retract_dist` \(2\) stays at \*\*([\d.]+) mm or more\*\*", icd).group(1))
    assert abs(least - (LEVER_OVER + LEVER_MD)) < 1e-9
    assert float(Machine().cfg["stepper_z"]["homing_retract_dist"]) >= least
    short = parse_cfg(HERE / "config" / "machine.cfg")
    short["stepper_z"]["homing_retract_dist"] = "0.4"
    try:
        pressed_home(0.0, LEVER_MD, cfg=short)
    except Refused as e:
        assert "still triggered after retract" in str(e)
    else:
        raise AssertionError("a retract shorter than the differential must be caught")


class _KlipperRig:
    """One stepper, its switch and a toolhead, as klippy/extras/homing.py calls them. `lift` is where the lift really is,
    up positive, with the switch's trip point at 0; the lever lets go `md` mm below it."""

    STEP = 8.0 / (200 * 16)                             # rotation_distance over full steps and microsteps, as machine.cfg

    class Error(Exception):
        pass

    def __init__(self, lift, md, pressed):
        self.lift, self.md, self.pressed, self.pos, self.approaches = lift, md, pressed, [0.0] * 4, []
        self.command_error = self.Error

    # printer
    def lookup_object(self, name): return self
    def send_event(self, *a): pass
    def get_start_args(self): return {}                 # a real run: with `debuginput` Klipper skips the check
    # toolhead and kinematics
    def get_position(self): return list(self.pos)
    def set_position(self, pos, homing_axes=""): self.pos = list(pos)
    def get_kinematics(self): return self
    def flush_step_generation(self): pass
    def get_last_move_time(self): return 1.0
    def dwell(self, t): pass
    def calc_position(self, spos): return [None, None, spos["stepper_z"]]

    def shift(self, dz):
        self.lift += dz
        self.pressed = self.lift >= -1e-9 or (self.pressed and self.lift > -self.md + 1e-9)

    def move(self, pos, speed):
        self.shift(pos[2] - self.pos[2])
        self.pos = list(pos)

    def drip_move(self, pos, speed, trigger):
        start, n = self.lift, round((pos[2] - self.pos[2]) / self.STEP)
        while n and not self.pressed:
            self.shift(self.STEP)
            n -= 1
        self.approaches.append((speed, self.lift - start))
        self.pos = list(pos)

    # stepper
    def get_steppers(self): return [self]
    def get_name(self, short=False): return "z" if short else "stepper_z"
    def get_step_dist(self): return self.STEP
    def get_mcu_position(self, cmd_pos=None): return round(self.lift / self.STEP)
    def get_past_mcu_position(self, t): return self.get_mcu_position()
    def mcu_to_commanded_position(self, p): return self.pos[2]
    def get_commanded_position(self): return self.pos[2]
    def calc_position_from_coord(self, c): return c[2]
    # endstop
    def home_start(self, *a, **k): return self
    def wait(self): return 1
    def home_wait(self, t): return 1.0 if self.pressed else 0.0


def test_klippers_own_homing_with_the_switch_pressed():
    """The claim the model above rests on, run on Klipper's own code: `klippy/extras/homing.py` of the pinned checkout
    (run.sh fetches it and sets CC_KLIPPER, so there it may not be skipped), with machine.cfg's speeds and retract."""
    import importlib.util
    from types import SimpleNamespace
    src = Path(os.environ.get("CC_KLIPPER") or HERE / ".work" / "klipper") / "klippy" / "extras" / "homing.py"
    if not src.exists():
        assert not os.environ.get("CC_KLIPPER"), "no %s" % src
        if "pytest" in sys.modules:
            sys.modules["pytest"].skip("needs the Klipper checkout run.sh fetches")
        return "skipped: needs the Klipper checkout run.sh fetches"
    spec = importlib.util.spec_from_file_location("klipper_homing", src)
    homing = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(homing)
    z = Machine().cfg["stepper_z"]

    def home(lift, md=LEVER_MD, retract=float(z["homing_retract_dist"]), pressed=True):
        rig = _KlipperRig(lift, md, pressed)
        info = SimpleNamespace(speed=float(z["homing_speed"]), second_homing_speed=float(z["second_homing_speed"]),
                               retract_speed=float(z["homing_speed"]), retract_dist=retract)
        rail = SimpleNamespace(get_endstops=lambda: [(rig, rig.get_name())], get_homing_info=lambda: info)
        end, low = float(z["position_endstop"]), float(z["position_min"])
        homing.Homing(rig).home_rails([rail], [None, None, end - 1.5 * (end - low), None], [None, None, end, None])
        return rig

    first, second = float(z["homing_speed"]), float(z["second_homing_speed"])
    for lift in (-0.45, 0.0, 0.3, LEVER_OVER):          # anywhere the lever can stand pressed, to the end of its travel
        rig = home(lift)
        assert [v for v, _ in rig.approaches] == [first, second]
        assert rig.approaches[0][1] == 0.0 and rig.approaches[1][1] > 0, "the first ends at once, the second moves"
        assert abs(rig.lift) <= rig.STEP + 1e-9 and rig.pos[2] == float(z["position_endstop"]), "homed at the trip"
    rig = home(-30.0, pressed=False)                    # the ordinary start, for comparison
    assert rig.approaches[0][1] > 29.9 and abs(rig.lift) <= rig.STEP + 1e-9
    home(LEVER_OVER, retract=LEVER_OVER + LEVER_MD + 0.01)                              # just over ICD-03's 1.05 mm
    for bad in (dict(lift=0.0, md=2.1), dict(lift=LEVER_OVER, retract=LEVER_OVER + LEVER_MD - 0.05)):
        try:
            home(**bad)
        except _KlipperRig.Error as e:
            assert str(e) == "Endstop stepper_z still triggered after retract", e
        else:
            raise AssertionError("Klipper homed with a switch that never let go: %s" % bad)


def test_how_far_klipper_drives_the_lift_before_it_gives_up():
    """ADR-0020 Amendment 1, item 3: with nothing over the switch Klipper pushes on for 1.5 times the axis's range. Run on
    Klipper's own `home_axis` (klippy/kinematics/cartesian.py) and `homing.py`, with machine.cfg's range and speed (T-0466);
    `live_track.py` runs the whole HOME."""
    import importlib
    from types import SimpleNamespace
    klippy = Path(os.environ.get("CC_KLIPPER") or HERE / ".work" / "klipper") / "klippy"
    try:
        sys.path.insert(0, str(klippy))
        cartesian, homing = importlib.import_module("kinematics.cartesian"), importlib.import_module("extras.homing")
    except ImportError as e:                            # no checkout, or not Klipper's own Python (its C helper needs cffi)
        assert not os.environ.get("CC_KLIPPER"), e
        if "pytest" in sys.modules:
            sys.modules["pytest"].skip("needs the Klipper checkout run.sh fetches, and its Python")
        return "skipped: needs the Klipper checkout run.sh fetches, and its Python"
    finally:
        sys.path.remove(str(klippy))
    z = Machine().cfg["stepper_z"]
    low, end, speed = float(z["position_min"]), float(z["position_endstop"]), float(z["homing_speed"])
    rig = _KlipperRig(-1000.0, LEVER_MD, False)         # the switch is out of reach
    info = SimpleNamespace(speed=speed, second_homing_speed=float(z["second_homing_speed"]), retract_speed=speed, positive_dir=True,
                           retract_dist=float(z["homing_retract_dist"]), position_endstop=end)
    rail = SimpleNamespace(get_endstops=lambda: [(rig, "stepper_z")], get_homing_info=lambda: info,
                           get_range=lambda: (low, float(z["position_max"])))
    try:
        cartesian.CartKinematics.home_axis(None, homing.Homing(rig), 2, rail)
    except _KlipperRig.Error as e:
        assert str(e) == NO_TRIGGER_Z, e
    else:
        raise AssertionError("Klipper homed on a switch that never tripped")
    (first, driven), = rig.approaches                   # one approach, no second
    assert first == speed == 10.0 and abs(driven - 1.5 * (end - low)) < 0.01 and abs(driven - 216.45) < 0.01, driven
    assert 21.6 < driven / speed < 21.7, "the ADR says about 22 s"


# ---- T-0367: E_REACH_LIMIT, every way to ask for it, on the twin, the model and Klipper ---------------------------------

REACH = "E_REACH_LIMIT a held card would meet the front wall"
FAR = 29                                                # a front-row pocket of the third column: beyond the starter


def reach_cases():
    """(line, the whole refusal or "ok"), in the order they are sent to one machine with a three-column wall. `_GOTO` is
    the only macro of machine.cfg that raises E_REACH_LIMIT; it has four callers. The limit is `held_y_max` from the row's
    drawn centre plus `DY`, with the pump on. `HELD` stands for setting `held_y_max` lower, the only way a public
    command can meet the refusal."""
    def goto(pid, dy):
        return "_GOTO POCKET=%d DY=%g AT=2" % (pid, dy)
    starter = "E_UNKNOWN_POCKET beyond the starter: the wall is not measured, MEASURE_WALL first"
    return [
        (goto(17, 2.0), "E_NOT_HOMED"),
        ("HOME", "ok"),
        (goto(17, 3.0), "ok"),                           # pump off: the whole travel is clear
        ("GRIP", "ok"),
        ("GOTO_POCKET POCKET=17", "ok"),                 # held, both rows and the station are inside the limit
        ("GOTO_POCKET POCKET=14", "ok"), ("GOTO_STATION", "ok"),
        (goto(17, 1.2), "ok"), (goto(17, 1.3), REACH),   # the limit itself, front row
        (goto(14, 98.2), "ok"), (goto(14, 98.3), REACH),  # and from the rear row: the same place on the beam
        (goto(17, 1.2005), "ok"), (goto(17, 1.2015), REACH),              # its 0.001 mm of slack
        ("SET_POCKET_OFFSET POCKET=17 DX=0.5 DY=3", "ok"),
        ("GOTO_POCKET POCKET=17", "ok"), (goto(17, 1.2), "ok"), (goto(17, 1.3), REACH),    # a stored offset moves it
        (goto(99, 2.0), "E_UNKNOWN_POCKET"), (goto(7, 99.0), "E_UNKNOWN_POCKET"),        # the id comes before it
        (goto(FAR, 1.3), REACH), (goto(FAR, 1.2), starter),                                 # and the wall's end after it
        ("TRAY_RELEASE POCKET=10", "E_CARD_HELD"), ("CAL_TOUCH POCKET=17 DX=0 DY=2", "E_CARD_HELD"),
        ("RELEASE", "ok"), (goto(17, 1.3), "ok"), (goto(14, 98.3), "ok"),
        ("GOTO_POCKET POCKET=14", "ok"), ("TOUCH", "ok"), ("GRIP", "ok"),
        (goto(17, 1.3), "E_HEAD_DOWN"), ("LIFT", "ok"), (goto(17, 1.3), REACH),               # the head down before it
        ("HELD 50", "ok"),                                # a limit between the rows: GOTO_POCKET meets it itself
        ("GOTO_POCKET POCKET=17", REACH), ("GOTO_POCKET POCKET=%d" % FAR, REACH),
        ("GOTO_POCKET POCKET=15", "ok"), ("GOTO_STATION", "ok"),
        ("HELD 9", "ok"),                                 # and one behind both: GOTO_STATION too, never the other two
        ("GOTO_POCKET POCKET=14", REACH), ("GOTO_STATION", REACH),
        ("TRAY_RELEASE POCKET=10", "E_CARD_HELD"), ("CAL_TOUCH POCKET=14 DX=0 DY=0", "E_CARD_HELD"),
        ("RELEASE", "ok"),
        ("GOTO_POCKET POCKET=17", "ok"), ("GOTO_STATION", "ok"), ("TRAY_RELEASE POCKET=10", "ok"),
        ("GRIP", "ok"), ("COVER", "ok"), (goto(17, 1.3), "E_COVER_OPEN"), ("GOTO_POCKET POCKET=17", "E_COVER_OPEN"),
    ]


def twin_answers(lines):
    """Each line sent to the twin: (its answer in machine.cfg's words, (x, y, z) after it, None while it is not homed
    or a touch is down). A refusal must change nothing."""
    import twin as T
    t = T.Twin(layout=T.P.ENCLOSED_LAYOUT, params=T.P.Params(faults=T.P.FaultRates()))
    calls = {"_GOTO": lambda a: t._goto(int(a["POCKET"]), float(a["DY"])), "HOME": lambda a: t.home(),
             "GOTO_POCKET": lambda a: t.goto_pocket(int(a["POCKET"])), "GOTO_STATION": lambda a: t.goto_station(),
             "GRIP": lambda a: t.grip(), "RELEASE": lambda a: t.release(), "TOUCH": lambda a: t.touch(), "LIFT": lambda a: t.lift(),
             "TRAY_RELEASE": lambda a: t.tray_release(int(a["POCKET"])),
             "SET_POCKET_OFFSET": lambda a: t.set_pocket_offset(int(a["POCKET"]), float(a["DX"]), float(a["DY"])),
             "CAL_TOUCH": lambda a: t.cal_touch(int(a["POCKET"]), float(a["DX"]), float(a["DY"])), "COVER": lambda a: t.open_cover()}

    def state():
        return (t.x_mm, t.y_mm, t.z_mm, t.level, t.at, t.at_station, t.down, t.pump, t.clock_s, len(t.events))
    out = []
    for line in lines:
        word, *args = line.split()
        before = state()
        try:
            if word == "HELD":
                t.held_y_max_mm = float(args[0])
            else:
                calls[word](dict(a.split("=") for a in args))
            answer = "ok"
        except T.MotionError as e:
            answer = str(e).replace(": ", " ", 1)
            assert state() == before, "the twin refused %s but something changed" % line
        out.append((answer, None if t.down or not t.homed else (t.x_mm, t.y_mm, t.z_mm)))
    return out


def as_gcode(line):
    """A line of `reach_cases` as Klipper (and the model) takes it."""
    if line.startswith("HELD"):
        return "SET_GCODE_VARIABLE MACRO=_CC VARIABLE=held_y_max VALUE=" + line.split()[1]
    return "_SIM_BUTTON BUTTON=cover_loop STATE=1" if line == "COVER" else line


def model_answers(lines):
    """The same lines through machine.cfg rendered on the model."""
    m, out = Machine(), []
    m.service_measures = False
    for line in lines:
        before = (dict(m.pos), dict(m.err), dict(m.c))
        try:
            m.open_cover() if line == "COVER" else m.send(as_gcode(line))
            answer = "ok"
        except Refused as e:
            answer = str(e)
            assert (m.pos, m.err, m.c) == before, "%s was refused but something changed" % line
        out.append((answer, (m.pos["x"], m.pos["y"], m.pos["z"])))
    return out


def klipper_answers(lines):
    """The same lines through the pinned Klipper (replay.py's batch run), its toolhead position read back after each.
    Batch mode has no cup switch: a TOUCH runs to its bound, so the height while down is not compared."""
    import tempfile
    sys.path.insert(0, str(HERE))
    import replay
    text = "".join("_SIM_STEP N=%d\n%s\nM400\nGET_POSITION\n" % (n, as_gcode(line)) for n, line in enumerate(lines, 1))
    with tempfile.TemporaryDirectory() as tmp:
        stream = Path(tmp) / "reach.gcode"
        stream.write_text(text)
        log, code, _ = replay.run_klippy(stream)
    per, before, seen = replay.klipper_errors(log)
    assert code == 0 and not before and seen == len(lines), "klippy exit %s, %d of %d steps, %r" % (code, seen, len(lines), before)
    at = re.findall(r"^toolhead: X:(\S+) Y:(\S+) Z:(\S+)", log, re.M)
    assert len(at) == len(lines), "Klipper reported %d positions for %d lines" % (len(at), len(lines))
    out, last = [], (0.0, 0.0, 0.0)                     # where Klipper starts, unhomed
    for n, (line, pos) in enumerate(zip(lines, at), 1):
        errs, pos = per.get(n, []), tuple(map(float, pos))
        assert len(errs) <= 1, (line, errs)
        assert not errs or pos == last, "Klipper refused %s but moved from %s to %s" % (line, last, pos)
        out.append((errs[0] if errs else "ok", pos))
        last = pos
    return out


def compare(who, answers, cases, twin):
    for (line, want), (said, pos), (twin_said, twin_pos) in zip(cases, answers, twin):
        assert said == twin_said == want, "%s: %s says %r, the twin %r, expected %r" % (line, who, said, twin_said, want)
        if twin_pos:
            assert all(abs(a - b) < 1e-3 for a, b in zip(pos, twin_pos)), "%s: %s at %s, the twin at %s" % (line, who, pos, twin_pos)


def test_only_goto_raises_the_reach_limit_and_these_call_it():
    """The list `reach_cases` covers is the whole list: one macro raises the name, four others call that macro, and only
    CAL_TOUCH and TRAY_RELEASE hand it a DY, both after refusing a held card."""
    code = {n.split()[1]: s["gcode"] for n, s in Machine().cfg.items() if n.startswith("gcode_macro ")}
    assert [n for n, g in code.items() if "E_REACH_LIMIT" in g] == ["_GOTO"]
    callers = {n: re.findall(r"^\s*_GOTO .*$", g, re.M) for n, g in code.items()}
    callers = {n: calls for n, calls in callers.items() if calls}
    assert set(callers) == {"GOTO_POCKET", "GOTO_STATION", "TRAY_RELEASE", "CAL_TOUCH"}
    for name, calls in callers.items():
        assert len(calls) == 1 and (" DY=" in calls[0]) == (name in ("TRAY_RELEASE", "CAL_TOUCH")), (name, calls)
        if " DY=" in calls[0]:
            assert 0 <= code[name].find("E_CARD_HELD") < code[name].find(calls[0].strip()), name


def test_the_reach_limit_is_refused_alike_by_the_twin_and_machine_cfg():
    cases = reach_cases()
    lines = [line for line, _ in cases]
    compare("machine.cfg", model_answers(lines), cases, twin_answers(lines))
    return len(cases), sum(want != "ok" for _, want in cases)


def test_the_reach_limit_is_refused_alike_by_the_twin_and_klipper():
    """The same cases on the real Klipper. run.sh sets CC_KLIPPER, so there it may not be skipped."""
    sys.path.insert(0, str(HERE))
    import replay
    if not replay.built():
        assert not os.environ.get("CC_KLIPPER"), "no built Klipper in %s" % replay.WORK
        if "pytest" in sys.modules:
            sys.modules["pytest"].skip("needs the Klipper run.sh builds")
        return "skipped: needs the Klipper run.sh builds"
    cases = reach_cases()
    lines = [line for line, _ in cases]
    compare("Klipper", klipper_answers(lines), cases, twin_answers(lines))
    return len(cases), sum(want != "ok" for _, want in cases)


# ---- T-0448: the setup guide's check of the motors, before the first HOME ---------------------------------------------

def test_check_motor_moves_one_axis_a_little_away_from_its_switch():
    """CHECK_MOTOR on a machine never homed, covers off: 5 mm away from the axis's home switch, at no more than the motor's
    own current, which it puts back; then the motor off, and nothing but HOME moves the machine. The setup guide leaves room
    for the same move the wrong way."""
    assert sorted(BOARD_CURRENTS) == ["tmc2209 stepper_" + a for a in "xyz"], BOARD_CURRENTS
    away = {}
    for a in "xyz":                                     # Klipper homes toward position_endstop's end unless told otherwise
        up = parse_cfg(HERE / "config" / "machine.cfg")["stepper_" + a].get("homing_positive_dir", "false") == "true"
        away[a] = -1 if up else 1
    n = 0
    for has_tmc in (True, False):
        for a in "xyz":
            m = Machine()
            m.has_tmc = has_tmc
            m.cover_open = True
            m.err = {"x": 40.0, "y": 20.0, "z": -16.0}
            before = dict(m.err)
            m.run("CHECK_MOTOR AXIS=" + a.upper())
            moved = {b: m.err[b] - before[b] for b in "xyz"}
            assert moved == {b: (5.0 * away[a] if b == a else 0.0) for b in "xyz"}, (a, moved)
            force = [ln for ln in m.trace if ln.startswith("FORCE_MOVE")]
            assert len(force) == 1 and "VELOCITY=5.0" in force[0], force
            currents = [dict(w.split("=") for w in ln.split()[1:]) for ln in m.trace if ln.startswith("SET_TMC_CURRENT")]
            if has_tmc:
                own = BOARD_CURRENTS["tmc2209 stepper_" + a]
                low, back = currents
                assert float(low["CURRENT"]) <= own["run_current"] and low["STEPPER"] == "stepper_" + a, low
                assert (float(back["CURRENT"]), float(back["HOLDCURRENT"])) == (own["run_current"], own["hold_current"]), back
                assert m.trace.index(force[0]) > [i for i, ln in enumerate(m.trace) if "SET_TMC" in ln][0]
            else:
                assert currents == []
            assert "SET_STEPPER_ENABLE STEPPER=stepper_%s ENABLE=0" % a in m.trace
            m.cover_open = False
            for line in ("PARK", "GOTO_POCKET POCKET=9", "MEASURE_WALL", "LIFT", "TOUCH"):
                expect_refusal(m, line, "E_NOT_HOMED")
            n += 6
    m = Machine()
    m.send("HOME")
    m.run("CHECK_MOTOR AXIS=Z")                         # sent to a homed machine: it counts as not homed after it
    expect_refusal(m, "PARK", "E_NOT_HOMED")
    m.send("HOME"); m.send("PARK")
    for line, why in (("CHECK_MOTOR", "E_BAD_PARAMETER"), ("CHECK_MOTOR AXIS=E", "E_BAD_PARAMETER")):
        expect_refusal(m, line, why)
    m.send("GRIP")
    expect_refusal(m, "CHECK_MOTOR AXIS=X", "E_CARD_HELD")
    return n + 9, 34


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    if sys.argv[1:]:                                    # run only the named checks
        tests = [(n, f) for n, f in tests if n in sys.argv[1:]]
        assert len(tests) == len(sys.argv[1:]), "no such check: %s" % sys.argv[1:]
    skipped = 0
    for name, fn in tests:
        out = fn()
        if isinstance(out, str):
            print("--  %s  (%s)" % (name, out))
            skipped += 1
            continue
        print("ok  %s%s" % (name, "  (%d commands sent, %d refused)" % out if out else ""))
    print("%d checks passed against the model%s" % (len(tests) - skipped, ", %d skipped" % skipped if skipped else ""))
