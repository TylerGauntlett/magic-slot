"""How long the machine takes: one function, `move_s`, and the commands built from it (T-0082).

Before this the twin charged a flat 12 s per card move. Now a move's time comes from how far each axis goes and
the speed and acceleration limits the firmware is configured with. Those limits are not copied here: they are
read from `simulation/klipper/config/machine.cfg`, the file the real Klipper loads, so the twin's clock, the demo
and any planner price a move with the numbers the machine would run at.

    move_s(dx, dy, dz)        one straight move, stop to stop: THE function. Everything below is sums of it
    travel_path(a, b, carrying)   the corners of a GOTO: level change in the well, the carried-card rule (T-0123),
                              one-sided arrival on the rack (T-0224)
    travel_s(a, b, carrying)  GOTO_POCKET / GOTO_STATION / PARK from position a to b
    touch_s(drop), touch_travel_s(drop), find_s(drop), lift_s(rise), grip_s(), release_s(), photo_s(), press_s(), home_s(...)
    card_move_s(...)          one card picked and placed, for a planner that has no twin

`move_s` reproduces Klipper's own trapezoid planner for a single move (klippy/toolhead.py): accelerate, cruise,
decelerate, with the cruise speed capped so that a short move is not all acceleration (`minimum_cruise_ratio`).
`check_klipper_clock.py` compares it in CI with the clock of the real Klipper running `simulation/klipper/timing.gcode`:
26 single moves agree to 0.1 ms; a command of several moves is 10 to 12 ms a corner slower here than in Klipper
[measured: CI job 145297628555].

What this is not: evidence that the machine can run at these limits. Every limit is a placeholder typed into the
config until B-002 stage 2 (see LIMIT_TAGS). Dwell times (vacuum building, the picture, identification) are in
`params.py` and are [assumed]. Positions are in the motion frame of ICD-01 section 1: (x_mm, y_mm, level).
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field, fields
from pathlib import Path

import params as P

MACHINE_CFG = Path(__file__).resolve().parents[1] / "klipper" / "config" / "machine.cfg"


def read_cfg(path: Path = MACHINE_CFG) -> dict[str, dict[str, str]]:
    """Klipper's config as {section: {option: text}}. A macro's indented G-code is kept under the option "gcode"."""
    out: dict[str, dict[str, str]] = {}
    section = key = None
    for line in path.read_text().splitlines():
        if line.startswith("#") or not line.strip():
            continue
        if line.startswith("["):
            section, key = line.strip()[1:-1], None
            out[section] = {}
        elif line[0] in " \t" and key:
            out[section][key] += "\n" + line.strip()
        elif section and (m := re.match(r"(\w+)\s*[:=]\s*(.*)", line)):
            key = m.group(1)
            out[section][key] = m.group(2).strip()
    return out


@dataclass(frozen=True)
class Limits:
    """What the firmware is configured to do. Units: mm, s. Read from machine.cfg by `limits()`; tags in LIMIT_TAGS."""

    max_velocity: float          # [printer] max_velocity: track and reach
    max_accel: float             # [printer] max_accel
    max_z_velocity: float        # [printer] max_z_velocity: the lift
    max_z_accel: float           # [printer] max_z_accel
    minimum_cruise_ratio: float  # [printer] minimum_cruise_ratio: not set in machine.cfg, so Klipper's default
    feed_xy: float               # _CC f_xy, the speed the commands ask for on track and reach (mm/min in the file)
    feed_z: float                # _CC f_z, the same for the lift
    touch_speed: float           # [probe] speed: the cup going down until its switch trips
    position_max_x: float        # [stepper_x] position_max: Klipper looks for the track's switch over 1.5 times this
    homing_speed_x: float        # [stepper_x] homing_speed
    homing_speed_y: float        # [stepper_y] homing_speed
    homing_speed_z: float        # [stepper_z] homing_speed
    second_homing_speed_z: float # [stepper_z] second_homing_speed
    homing_retract_z: float      # [stepper_z] homing_retract_dist
    homing_retract_xy: float     # [stepper_x/y] homing_retract_dist: not set in machine.cfg, so Klipper's default
    second_homing_speed_ratio_xy: float   # Klipper's default second approach, as a fraction of homing_speed
    release_dwell: float         # RELEASE: G4 after venting, waiting for the cup to let go
    press_depth: float           # _CC tray_press: how far the head pushes a tray's latch release
    press_speed: float           # TRAY_RELEASE: the push (F300 in the file)
    press_dwell: float           # TRAY_RELEASE: G4 at the bottom of the push
    trip: float                  # _CC trip: travel height below the ceiling switch
    plunge: float                # _CC plunge: travel height down to an empty storage floor
    pitch_z: float               # _CC pitch_z: one level
    touch_over: float            # _CC touch_over: TOUCH never goes further than this below the level's empty storage floor
    touch_fast: float            # _CC touch_fast: TOUCH from travel height finds the surface at this speed, switch live (T-0137)
    touch_back: float            # _CC touch_back: then rises this much (never above travel height) and measures at touch_speed
    touch_below: float           # _CC touch_below: TOUCH EXPECT= probes at most this far below EXPECT
    arrive_over: float           # _CC arrive_over: a pocket left of the cart is passed by this much and come back to (T-0224)
    held_y_max: float            # _CC held_y_max: with the pump on no move goes further forward than this (E_REACH_LIMIT, T-0109)


# Where each limit comes from. "config" = read from machine.cfg at import; "default" = Klipper's own default,
# because machine.cfg does not set it. None of the machine's own limits is measured: finding T-0015 typed placeholders into the
# config and ICD-03 section 5 lists them as [assumed] until B-002 stage 2 runs the lift and the track.
LIMIT_TAGS = {
    "max_velocity": "[assumed] finding T-0015 via ICD-03 section 5; machine.cfg [printer]",
    "max_accel": "[assumed] finding T-0015 via ICD-03 section 5; machine.cfg [printer]",
    "max_z_velocity": "[assumed] finding T-0015 via ICD-03 section 5; machine.cfg [printer]",
    "max_z_accel": "[assumed] finding T-0015 via ICD-03 section 5; machine.cfg [printer]",
    "minimum_cruise_ratio": "[measured: CI job 145297628555, read from Klipper v0.14.0's source by check_klipper_clock.py on every run] Klipper default 0.5",
    "feed_xy": "[assumed] finding T-0072; machine.cfg _CC f_xy (12000 mm/min)",
    "feed_z": "[assumed] finding T-0072; machine.cfg _CC f_z (3000 mm/min)",
    "touch_speed": "[assumed] finding T-0015 via ICD-03 section 5; machine.cfg [probe] speed. B-002 sets it against touch repeatability (TH-H2)",
    "position_max_x": "[derived] ADR-0027 section 6: the four-column wall's striker; machine.cfg [stepper_x]",
    "homing_speed_x": "[assumed] ICD-03 section 5; machine.cfg [stepper_x]",
    "homing_speed_y": "[assumed] ICD-03 section 5; machine.cfg [stepper_y]",
    "homing_speed_z": "[assumed] ICD-03 section 5; machine.cfg [stepper_z]",
    "second_homing_speed_z": "[assumed] ICD-03 section 5; machine.cfg [stepper_z]",
    "homing_retract_z": "[assumed] finding T-0072; machine.cfg [stepper_z]",
    "homing_retract_xy": "[measured: CI job 145297628555, read from Klipper v0.14.0's source by check_klipper_clock.py on every run] Klipper default 5 mm",
    "second_homing_speed_ratio_xy": "[measured: CI job 145297628555, read from Klipper v0.14.0's source by check_klipper_clock.py on every run] Klipper default homing_speed / 2",
    "release_dwell": "[assumed] ICD-03 section 2 (300 ms); machine.cfg RELEASE. B-002 measures how long a card takes to drop",
    "press_depth": "[assumed] machine.cfg _CC tray_press; waits for the latch drawing (T-0069) and bench step 26",
    "press_speed": "[assumed] machine.cfg TRAY_RELEASE",
    "press_dwell": "[assumed] machine.cfg TRAY_RELEASE",
    "trip": "[assumed] finding T-0072; machine.cfg _CC",
    "plunge": "[derived] lanes/mech/section_check.py part 6 via params.LIFT_REACH_ABOVE_LEVEL_MM; machine.cfg _CC",
    "pitch_z": "[assumed] ADR-0016; machine.cfg _CC",
    "touch_over": "[assumed] finding T-0109 via ICD-03 section 5: the overtravel of position_min; machine.cfg _CC",
    "touch_fast": "[assumed] finding T-0137 via ICD-03 section 5: the fastest touch speed B-002 step 11 tries; machine.cfg _CC",
    "touch_back": "[assumed] finding T-0137 via ICD-03 section 5: equal to [probe] sample_retract_dist; machine.cfg _CC",
    "touch_below": "[assumed] finding T-0109 via ICD-03 section 5 (16 cards); machine.cfg _CC",
    "arrive_over": "[derived from assumed] finding T-0224: longer than the rack's most backlash, 0.70 (params.RACK_BACKLASH_RANGE_MM); ADR-0027 Amendment 1's 1 mm; machine.cfg _CC",
    "held_y_max": "[derived] finding T-0109 via ICD-03 section 1: cad/parts/retriever_envelope.py what-if 4, a held card at the bin's front wall; machine.cfg _CC",
}

KLIPPER_DEFAULT_CRUISE_RATIO = 0.5      # see LIMIT_TAGS["minimum_cruise_ratio"]
KLIPPER_DEFAULT_RETRACT_MM = 5.0        # see LIMIT_TAGS["homing_retract_xy"]
KLIPPER_DEFAULT_SECOND_HOMING = 0.5     # see LIMIT_TAGS["second_homing_speed_ratio_xy"]


def limits(path: Path = MACHINE_CFG) -> Limits:
    c = read_cfg(path)
    cc = {k.removeprefix("variable_"): v for k, v in c["gcode_macro _CC"].items()}

    def g4(macro: str) -> float:          # the dwell a macro waits, G4 P<ms>
        return sum(int(ms) for ms in re.findall(r"^G4 P(\d+)", c[f"gcode_macro {macro}"]["gcode"], re.M)) / 1000

    press = re.search(r"G1 Z\{ 0 - c\.tray_press \} F(\d+)", c["gcode_macro TRAY_RELEASE"]["gcode"])
    pr = c["printer"]
    return Limits(
        max_velocity=float(pr["max_velocity"]), max_accel=float(pr["max_accel"]),
        max_z_velocity=float(pr["max_z_velocity"]), max_z_accel=float(pr["max_z_accel"]),
        minimum_cruise_ratio=float(pr.get("minimum_cruise_ratio", KLIPPER_DEFAULT_CRUISE_RATIO)),
        feed_xy=float(cc["f_xy"]) / 60, feed_z=float(cc["f_z"]) / 60,
        touch_speed=float(c["probe"]["speed"]),
        position_max_x=float(c["stepper_x"]["position_max"]), homing_speed_x=float(c["stepper_x"]["homing_speed"]), homing_speed_y=float(c["stepper_y"]["homing_speed"]),
        homing_speed_z=float(c["stepper_z"]["homing_speed"]),
        second_homing_speed_z=float(c["stepper_z"]["second_homing_speed"]),
        homing_retract_z=float(c["stepper_z"]["homing_retract_dist"]),
        homing_retract_xy=float(c["stepper_x"].get("homing_retract_dist", KLIPPER_DEFAULT_RETRACT_MM)),
        second_homing_speed_ratio_xy=KLIPPER_DEFAULT_SECOND_HOMING,
        release_dwell=g4("RELEASE"), press_depth=float(cc["tray_press"]), press_speed=float(press.group(1)) / 60,
        press_dwell=g4("TRAY_RELEASE"), trip=float(cc["trip"]), plunge=float(cc["plunge"]), pitch_z=float(cc["pitch_z"]),
        touch_over=float(cc["touch_over"]), touch_fast=float(cc["touch_fast"]), touch_back=float(cc["touch_back"]), touch_below=float(cc["touch_below"]),
        arrive_over=float(cc["arrive_over"]), held_y_max=float(cc["held_y_max"]))


LIMITS = limits()
assert set(LIMIT_TAGS) == {f.name for f in fields(Limits)}, "every limit needs an evidence tag"

Position = tuple[float, float, int]     # x_mm along the track from the well, y_mm along the beam, level (0 = bottom)
WELL: Position = (0.0, 0.0, -1)         # x = 0; the level is whatever the caller is on (see travel_s)


# ---- the one function ---------------------------------------------------------------------------------------------

def move_s(dx: float = 0.0, dy: float = 0.0, dz: float = 0.0, *, feed: float | None = None, lim: Limits = LIMITS) -> float:
    """Seconds for one straight move of (dx, dy, dz) mm that starts and ends at rest.

    `feed` is the speed asked for in mm/s; left out, it is the speed the commands use (f_xy, or f_z for a pure lift
    move). The firmware limits then apply as Klipper applies them: `max_velocity` and `max_accel` along the path,
    and a move with a lift component is slowed until the lift's share respects `max_z_velocity` and `max_z_accel`.
    """
    d = math.sqrt(dx * dx + dy * dy + dz * dz)
    if d == 0:
        return 0.0
    if feed is None:
        feed = lim.feed_xy if (dx or dy) else lim.feed_z
    v, a = min(feed, lim.max_velocity), lim.max_accel
    smooth_a = lim.max_accel * (1.0 - lim.minimum_cruise_ratio)
    if dz:
        ratio = d / abs(dz)
        v, a = min(v, lim.max_z_velocity * ratio), min(a, lim.max_z_accel * ratio)
    smooth_a = min(smooth_a, a)
    cruise_v = min(v, math.sqrt(d * smooth_a))          # a short move never reaches the asked speed
    accel_d = cruise_v * cruise_v / (2 * a)
    return 2 * cruise_v / a + (d - 2 * accel_d) / cruise_v


# ---- commands, as machine.cfg's macros make them -------------------------------------------------------------------

# The carried-card travel rule (ADR-0016 Amendment 1, A2; finding T-0093). The front shelf of every upper bin has a
# web on each land between two front pockets, so a card carried sideways along the front row would hit them. While
# the pump is on, the track (and the lift, in the well) moves only with the cup at or behind RULE_LINE_Y_MM: the
# rear-row centre plus the 0.75 mm placing budget (motion Y grows toward the front). The same line is in cad's
# `verify()` and the collision sweep (finding T-0121: bin-frame y >= 144.75). A held card forward of it is first
# drawn back to the rear-row centre; after the track move the head reaches forward again.
REAR_ROW_Y_MM = P.REACH_HOME_TO_REAR_ROW_MM          # [derived] ICD-01: motion Y of the rear-row centre
RULE_SLACK_MM = 0.75                                  # [assumed] ADR-0003 placing budget; the line T-0121 drew
RULE_LINE_Y_MM = REAR_ROW_Y_MM + RULE_SLACK_MM


ARRIVE_EPS_MM = 0.000001     # _GOTO's `eps`, the same here: both "the track moves" (the travel rule) and "left of the cart"


def travel_path(a: Position, b: Position, carrying: bool = False, *, over: float | None = None) -> list[Position]:
    """The corners of one GOTO from `a` to `b` at travel height, `a` first and `b` last, as machine.cfg's `_GOTO`
    makes it. A level change goes by way of the well: track to x = 0, lift, then out (ADR-0016). With `carrying`
    (the pump on) and the track or lift about to move, the head first draws back to the rear row if it is forward of
    RULE_LINE_Y_MM, the track and lift move with Y held, and a target forward of the line is reached last, along the
    beam. Without `carrying`, or with neither the column nor the level changing, it is the path it always was.

    One-sided arrival (ADR-0027 Amendment 1, T-0224): the last track move to any target off the well is to the right.
    A target left of where the track move starts is passed by `over` (the firmware's `arrive_over`, 1 mm) and come
    back to: on the diagonal, or before the reach goes out when the travel rule holds the head back. `over=0` is the
    path before T-0224. The well itself (PARK, MEASURE_WALL's return) is reached moving left, as before."""
    over = LIMITS.arrive_over if over is None else over
    (x0, y0, l0), (x1, y1, l1) = a, b
    pts: list[Position] = [a]
    ruled = carrying and (abs(x1 - x0) > ARRIVE_EPS_MM or l1 != l0)
    if ruled and y0 > RULE_LINE_Y_MM:
        y0 = REAR_ROW_Y_MM
        pts.append((x0, y0, l0))
    if l1 != l0:
        if x0 != 0.0:
            pts.append((0.0, y0, l0))
        pts.append((0.0, y0, l1))
        x0 = 0.0
    back = over > 0 and x1 > 0.0 and x1 < x0 - ARRIVE_EPS_MM
    if ruled and y1 > RULE_LINE_Y_MM:
        if x1 != x0:
            if back:
                pts.append((x1 - over, y0, l1))
            pts.append((x1, y0, l1))
        x0 = x1
    elif back:
        pts.append((x1 - over, y1, l1))
    if (x1, y1) != (x0, y0) or pts[-1] != b:
        pts.append(b)
    return [p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]


def travel_segments(a: Position, b: Position, lim: Limits = LIMITS, carrying: bool = False,
                     over: float | None = None) -> list[tuple[str, float]]:
    """The straight moves of one GOTO from `a` to `b`, as (axis, seconds): consecutive corners of `travel_path`.
    A move named "track" or "reach" by its larger component; "lift" for a level change in the well."""
    out = []
    pts = travel_path(a, b, carrying, over=lim.arrive_over if over is None else over)
    for (x0, y0, l0), (x1, y1, l1) in zip(pts, pts[1:]):
        if l1 != l0:
            out.append(("lift", move_s(dz=abs(l1 - l0) * lim.pitch_z, lim=lim)))
        else:
            out.append(("track" if abs(x1 - x0) >= abs(y1 - y0) else "reach", move_s(dx=x1 - x0, dy=y1 - y0, lim=lim)))
    return out


def travel_s(a: Position, b: Position, lim: Limits = LIMITS, carrying: bool = False, over: float | None = None) -> float:
    return sum(s for _, s in travel_segments(a, b, lim, carrying, over))


def touch_s(drop_mm: float, lim: Limits = LIMITS) -> float:
    """A slow probe: the cup goes down `drop_mm` at the touch speed until its switch trips. This is the measuring part
    of every touch, a second touch (head already down) and each further sample. A touch from travel height first
    finds the surface faster: see `touch_travel_s`."""
    return max(drop_mm, 0.0) / lim.touch_speed


def find_s(drop_mm: float, lim: Limits = LIMITS) -> float:
    """The finding probe of a touch from travel height (machine.cfg `TOUCH`, finding T-0137): `PROBE PROBE_SPEED=`
    touch_fast, switch live. Klipper accelerates it at max_z_accel and stops it dead on the trip, so it is the first
    half of a planned move: v/(2a) + d/v once it reaches its speed, sqrt(2d/a) before."""
    d, v, a = max(drop_mm, 0.0), min(lim.touch_fast, lim.max_z_velocity), lim.max_z_accel
    return d / v + v / (2 * a) if d >= v * v / (2 * a) else (2 * d / a) ** 0.5


def touch_rise_mm(drop_mm: float, lim: Limits = LIMITS) -> float:
    """How far the lift rises between the finding probe and the measuring one: touch_back, never above travel height
    (`_TOUCH_MEASURE` caps it at where the touch started)."""
    return min(lim.touch_back, max(drop_mm, 0.0))


def touch_travel_s(drop_mm: float, lim: Limits = LIMITS) -> float:
    """TOUCH from travel height down `drop_mm` to where the switch trips (finding T-0137): find at touch_fast, rise
    touch_back, measure at the touch speed. 8.26 s onto an empty floor becomes 2.67 s, and nothing is met with the
    switch ignored. `EXPECT` changes nothing here: it only bounds how far the probes may go."""
    rise = touch_rise_mm(drop_mm, lim)
    return find_s(drop_mm, lim) + move_s(dz=rise, lim=lim) + touch_s(rise, lim)


def lift_s(rise_mm: float, lim: Limits = LIMITS) -> float:
    """LIFT: back up to travel height."""
    return move_s(dz=rise_mm, lim=lim)


def grip_s() -> float:
    """GRIP switches the pump and valve and returns at once; the wait is for vacuum to build before lifting."""
    return P.GRIP_DWELL_S


def release_s(lim: Limits = LIMITS) -> float:
    return lim.release_dwell


def photo_s() -> float:
    """At the station: let the card stop swinging, take the picture, and identify it. The card waits on the cup for
    the answer, because the answer decides where it goes."""
    return P.PHOTO_SETTLE_S + P.PHOTO_CAPTURE_S + P.IDENTIFY_S


def camera_waits_s(again: bool, lens_moved: bool) -> float:
    """What a picture takes beside `photo_s`, which has the first one of a visit in it: nothing, unless it is another one of the same card or
    the lens was sent somewhere else for it (T-0608)."""
    return (P.PICTURE_AGAIN_S if again else 0.0) + (P.LENS_MOVE_S if lens_moved else 0.0)


def press_s(lim: Limits = LIMITS) -> float:
    """TRAY_RELEASE after its travel: push the latch release, wait, come back."""
    return lim.press_depth / lim.press_speed + lim.press_dwell + move_s(dz=lim.press_depth, lim=lim)


def home_s(x_mm: float = 0.0, y_mm: float = 0.0, depth_mm: float = 0.0, levels_below_top: int = 0, lim: Limits = LIMITS) -> float:
    """HOME from where the head really is (machine.cfg `[homing_override]`, ADR-0020): lift up to the ceiling switch,
    reach home, track home, then up the tower to the lift's true zero. `depth_mm` is how far the cup is below travel
    height; `levels_below_top` how many levels the lift climbs in the well."""
    def z_home(rise: float) -> float:
        return ((rise + lim.trip) / lim.homing_speed_z + lim.homing_retract_z / lim.homing_speed_z
                + lim.homing_retract_z / lim.second_homing_speed_z + move_s(dz=lim.trip, lim=lim))

    return (z_home(depth_mm) + _xy_home_s(y_mm, lim.homing_speed_y, lim) + _xy_home_s(x_mm, lim.homing_speed_x, lim)
            + z_home(levels_below_top * lim.pitch_z))


def _xy_home_s(dist: float, speed: float, lim: Limits = LIMITS) -> float:
    """Track or reach onto its switch from `dist` away, back off, and onto it again at the second speed."""
    r = lim.homing_retract_xy
    return dist / speed + r / speed + r / (speed * lim.second_homing_speed_ratio_xy)


def look_s(lim: Limits = LIMITS) -> float:
    """The firmware's look at the track on a level change (machine.cfg `_TRACK_LOOK`, T-0520): the track homed alone from the well."""
    return _xy_home_s(0.0, lim.homing_speed_x, lim) + P.TRACK_LOOK_EXTRA_S


def track_search_s(lim: Limits = LIMITS) -> float:
    """The same when the switch never trips: Klipper looks for it over 1.5 times the track's travel (`homing.py`), then gives up."""
    return 1.5 * lim.position_max_x / lim.homing_speed_x


def drop_mm(height_mm: float, floor_rise_mm: float = 0.0, lim: Limits = LIMITS) -> float:
    """How far the cup goes down from travel height to something `height_mm` above a pocket's floor. A tray's floor
    is `floor_rise_mm` higher than a storage pocket's."""
    return max(lim.plunge - floor_rise_mm - height_mm, 0.0)


def card_move_s(src: Position, dst: Position, src_height_mm: float, dst_height_mm: float, *,
                start: Position | None = None, station: Position | None = None,
                src_floor_rise_mm: float = 0.0, dst_floor_rise_mm: float = 0.0, lim: Limits = LIMITS) -> float:
    """One card picked from `src` and placed on `dst`, for a planner with no twin to ask.

    Heights are the stacks' heights before the move, in mm above their floors (cards x 0.305). `start` is where the
    head is before the move (left out: already over `src`). `station`: go by way of the photo station and wait for
    the picture and the identification. No retries, no faults. `test_movetime.py` holds this equal to the twin's clock.
    """
    t = travel_s(start, src, lim) if start else 0.0          # the head comes empty
    held = dict(lim=lim, carrying=True)                     # from here to the release the pump is on: the travel rule applies
    down = drop_mm(src_height_mm, src_floor_rise_mm, lim)
    t += touch_travel_s(down, lim) + grip_s() + lift_s(down, lim)
    at = src
    if station:
        t += travel_s(at, station, **held) + photo_s()
        at = station
    down = drop_mm(dst_height_mm + P.CARD_THICKNESS_MM, dst_floor_rise_mm, lim)
    return t + travel_s(at, dst, **held) + touch_travel_s(down, lim) + release_s(lim) + lift_s(down, lim)


if __name__ == "__main__":
    print("| Limit | Value | Evidence |\n| --- | --- | --- |")
    for f in fields(Limits):
        print(f"| `{f.name}` | {getattr(LIMITS, f.name):g} | {LIMIT_TAGS[f.name]} |")


# ---- MEASURE_WALL as machine.cfg runs it (T-0229) -------------------------------------------------------------------
#
# Until T-0229 the twin charged MEASURE_WALL as one run out at the track's homing speed and one back (13 / 20 / 26 s).
# The firmware's macro (T-0169, T-0223) is a stepped search: a run to 10 mm short of each width's striker, then 0.5 mm
# steps through a 20 mm window, every move followed by `_WALL_SETTLE` (M400, G4 P20, M400) before the switch is read.
# `measure_wall_plan` walks the macro's own loops against a striker the twin places, so the moves, the reading that
# first sees the switch pressed, the fault and the way back are the macro's.
#
# Two clocks:
#   `klipper_s`  what Klipper's planner queues (toolhead.print_time): the moves (move_s) and the G4 dwells. Batch-mode
#                Klipper reports exactly this, so replay.py holds it against the real macro (stream `_SIM_CLOCK` lines).
#   `wall_s`     what it takes on a running machine. Every M400 empties the queue and every command after it restarts
#                the planner `BUFFER_TIME_START` (0.25 s) ahead of the MCU's clock; M400 itself checks for the queue to
#                have run out only every `WAIT_POLL_S` (0.100 s) from the moment it is called. So a restarted command
#                of planned length d, followed by an M400, takes POLL x (floor((BUFFER + d) / POLL) + 1) seconds.
#                Batch mode has no MCU clock (est_print_time is the host's wall clock, far behind print_time), so this
#                part is read from the source, not measured.
BUFFER_TIME_START_S = 0.250   # [verified: Klipper v0.14.0 c9559fa klippy/toolhead.py line 196 BUFFER_TIME_START, _calc_print_time lines 260-268, read 2026-12-11]
WAIT_POLL_S = 0.100           # [verified: Klipper v0.14.0 c9559fa klippy/toolhead.py wait_moves, `self.reactor.pause(eventtime + 0.100)`, read 2026-12-11]
SWITCH_EPS_MM = 0.000001      # the striker is met when the commanded X is within this of it (replay.py's `_SIM_STRIKER` uses the same)


@dataclass(frozen=True)
class WallSearch:
    """MEASURE_WALL's own settings, read from machine.cfg's `_CC` (tags in machine.cfg's comments and ICD-03 section 5)."""

    x0: float              # _CC x0: X of the first pocket column
    pitch_x: float         # _CC pitch_x
    col_pockets: int       # _CC col_pockets: pocket columns in one bin column
    striker_gap: float     # _CC striker_gap: last pocket column to the striker
    window: float          # _CC wall_window: the search looks this far either side of each width's striker
    step: float            # _CC wall_step
    settle_s: float        # _CC wall_settle (ms in the file): the G4 before each reading
    wall_min: int          # _CC wall_min
    wall_max: int          # _CC wall_max
    f_wall: float          # _CC f_wall (mm/min in the file): steps and the runs between later windows

    def striker(self, columns: int) -> float:
        """The nominal striker travel of a wall of `columns`: 438, 654, 870."""
        return self.x0 + self.pitch_x * (columns * self.col_pockets - 1) + self.striker_gap

    @property
    def steps(self) -> int:
        return round(2 * self.window / self.step)


def wall_search(path: Path = MACHINE_CFG) -> WallSearch:
    cc = {k.removeprefix("variable_"): v for k, v in read_cfg(path)["gcode_macro _CC"].items()}
    return WallSearch(x0=float(cc["x0"]), pitch_x=float(cc["pitch_x"]), col_pockets=int(cc["col_pockets"]),
                      striker_gap=float(cc["striker_gap"]), window=float(cc["wall_window"]), step=float(cc["wall_step"]),
                      settle_s=int(cc["wall_settle"]) / 1000, wall_min=int(cc["wall_min"]), wall_max=int(cc["wall_max"]),
                      f_wall=float(cc["f_wall"]) / 60)


WALL_SEARCH = wall_search()


def restarted_s(planned_s: float) -> float:
    """A command restarted after an M400 and followed by one, `planned_s` of it queued: its time on a running machine."""
    return WAIT_POLL_S * (math.floor((BUFFER_TIME_START_S + planned_s) / WAIT_POLL_S + 1e-9) + 1)


@dataclass
class WallPlan:
    """One MEASURE_WALL, as machine.cfg's macro makes it against a striker at `striker` (None: no cap, or a switch that
    never trips). `blocks` are the queued pieces between M400s, each (kind, planned seconds); `fault` is the macro's
    `wall_fault` (0, 1 pressed before moving, 2 tripped outside every window); `hit` is `wall_hit` (0: no trip)."""

    blocks: list[tuple[str, float]] = field(default_factory=list)
    hit: float = 0.0
    fault: int = 0
    readings: int = 0
    steps: int = 0
    home_s: float = 0.0          # the way back by HOME (no trip, or a trip outside every window): Klipper's homing, not planned moves
    x_end: float = 0.0

    @property
    def klipper_s(self) -> float:
        """Planned moves and dwells: what batch-mode Klipper's print_time advances by (the way back by HOME excluded)."""
        return sum(s for _, s in self.blocks)

    @property
    def wall_s(self) -> float:
        """On a running machine: each block restarted after an M400 (`restarted_s`), plus a HOME back if there was one."""
        return sum(restarted_s(s) for _, s in self.blocks) + self.home_s

    def by_kind(self) -> dict[str, float]:
        out: dict[str, float] = {}
        for kind, s in self.blocks:
            out[kind] = out.get(kind, 0.0) + restarted_s(s)
        if self.home_s:
            out["home"] = out.get("home", 0.0) + self.home_s
        return out


def measure_wall_plan(striker: float | None, x: float = 0.0, y: float = 0.0, rise_mm: float = 0.0,
                      levels_below_top: int = 0, lim: Limits = LIMITS, ws: WallSearch = WALL_SEARCH) -> WallPlan:
    """MEASURE_WALL from track position `x`, head at `y` along the beam and `rise_mm` below travel height, with the
    wall-end switch met at commanded X `striker` (ground truth: the nominal striker plus what the joints and the
    backlash add); `levels_below_top` for the HOME back. Follows machine.cfg line by line: G1 Z, G1 Y0, `_WALL_SETTLE`, `_WALL_LOOK`, then for each width
    `_WALL_TO` and its `_WALL_STEP`s, then `_WALL_END` (G1 X0 after a trip, HOME otherwise)."""
    plan = WallPlan()
    pos = {"x": x}

    def pressed() -> bool:
        plan.readings += 1
        return striker is not None and pos["x"] >= striker - SWITCH_EPS_MM

    def settle(kind: str, planned: float) -> None:      # the move just queued, then M400, G4 P<settle>, M400
        if planned > 0:
            plan.blocks.append((kind, planned))
        plan.blocks.append(("settle", ws.settle_s))

    pre = (move_s(dz=rise_mm, feed=lim.feed_z, lim=lim) if rise_mm else 0.0) + (move_s(dy=y, lim=lim) if y else 0.0)
    settle("lift" if rise_mm and not y else "reach", pre)
    if pressed():                                          # _WALL_LOOK
        plan.fault = 1
    for n in range(ws.wall_min, ws.wall_max + 1):
        t = ws.striker(n)
        if not plan.hit and not plan.fault:                # _WALL_TO
            if pressed():
                plan.hit = pos["x"]
            else:
                feed = lim.feed_xy if n == ws.wall_min else ws.f_wall
                d = move_s(dx=t - ws.window - pos["x"], feed=feed, lim=lim)
                pos["x"] = t - ws.window
                settle("track", d)
        for i in range(ws.steps + 1):                      # _WALL_STEP
            if plan.hit or plan.fault:
                continue
            to = t - ws.window + i * ws.step
            if pressed():
                if i == 0:
                    plan.fault = 2
                else:
                    plan.hit = pos["x"]
            elif to > pos["x"] + SWITCH_EPS_MM:
                d = move_s(dx=to - pos["x"], feed=ws.f_wall, lim=lim)
                pos["x"] = to
                plan.steps += 1
                settle("track", d)
    if not plan.hit and not plan.fault and pressed():      # _WALL_END: the last step's reading
        plan.hit = pos["x"]
    if plan.hit or plan.fault == 1:                        # a plain move back to the well
        plan.blocks.append(("track", move_s(dx=pos["x"], lim=lim)))
    else:                                                  # HOME: X may be wrong after a stall against a cap (T-0223)
        plan.home_s = home_s(pos["x"], 0.0, 0.0, levels_below_top, lim)
    plan.x_end = 0.0
    return plan
