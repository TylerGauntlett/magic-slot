"""The lift's homing over-travel against the headroom over the beam (T-0129).

`HOME` (ADR-0020, machine.cfg `[homing_override]`) raises the lift until the home switch on top of the beam trips on
the ceiling above, then Klipper halts the lift stepper. This works out how far the lift goes past the trip, and how
much of the 0.9 mm left at the trip (ADR-0016 Amendment 4 D4) that uses, at each homing speed, swept across the
values nobody has measured. Run: python3 lanes/fw/home_overtravel.py   (stdlib only; exits 1 if the budget fails, or
if machine.cfg's first approach is over the speed ceiling it prints)

Read, not retyped (T-0249): the homing speeds from machine.cfg's [stepper_z], and the relief under a bin above from
mech's `RELIEF_BIN` in lanes/mech/lift_tolerance.py (T-0198), the one place that states it.

The two limits, both measured from the moment the switch trips:
  switch   the lift may go at most OT_MIN past the trip before the lever bottoms on the case and the switch becomes
           the thing that stops a screw drive (D2F-01FL: OT min 0.55 mm)
  band     the beam band's top may not reach the ceiling: GAP_AT_TRIP, less a set-up error, less how much lower the
           ceiling is over the band's highest point than over the lever, less the stop distance

Stop distance, from Klipper v0.14.0's source (read this session; a homing move is halted, not decelerated):
  detect   the MCU samples the pin once per step period (rest_time = move time / steps, homing.py
           `_calc_endstop_rate`), then 3 more times 15 us apart before `trsync_do_trigger` (src/endstop.c,
           ENDSTOP_SAMPLE_COUNT 4); a bounce restarts the count, so a contact that settles within 1 ms adds 1 ms
  halt     `stepper_stop` (src/stepper.c) drops the step timer in the same interrupt: no deceleration, no steps after
  rotor    the rotor runs on past its last step by less than 2 full steps without slipping; a slip is a whole
           electrical cycle, 4 full steps
  elastic  the lift and beam, stopped dead at speed v, ring up by v / omega about where they were moving to
"""
import ast
import itertools
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MACHINE_CFG = ROOT / "simulation" / "klipper" / "config" / "machine.cfg"
LIFT_TOLERANCE = ROOT / "lanes" / "mech" / "lift_tolerance.py"

# ---- figures -----------------------------------------------------------------------------------------------------
SHEET = "https://www.farnell.com/datasheets/659393.pdf"            # Omron B036-E1-08, D2F series
SHEET_RS = "https://docs.rs-online.com/0a7e/0900766b816cba97.pdf"  # Omron's Japanese D2F sheet
KLIPPER = "https://github.com/Klipper3d/klipper/tree/v0.14.0"

OT_MIN = 0.55            # mm past the trip before the lever bottoms   [verified: SHEET, 2026-12-09] hinge lever "OT min. 0.55"
MD_MAX = 0.50            # mm between operate and release              [verified: SHEET, 2026-12-09] hinge lever "MD max. 0.5"
OP_TOL = 1.5             # mm, operating position                      [verified: SHEET, 2026-12-09] "OP 6.8±1.5"; taken out by the slots
LEVER_SPEED = (5, 500)   # mm/s, the lever models' rated operating speed  [verified: SHEET_RS, 2026-12-09] lever 5 to 500 (pin 1 to 500)
BOUNCE_S = 1e-3          # contact opens or closes within 1 ms          [verified: SHEET_RS, 2026-12-09]

SAMPLE_S, SAMPLES = 15e-6, 4         # [verified: KLIPPER klippy/extras/homing.py ENDSTOP_SAMPLE_TIME, _COUNT, 2026-12-09]
STEPS_PER_MM = 200 * 16 / 8          # 400 microsteps per mm   [derived: machine.cfg stepper_z microsteps 16, rotation_distance 8]
FULL_STEP_MM = 8 / 200               # 0.04 mm                 [derived: same]


def machine_speeds(cfg: Path = MACHINE_CFG) -> dict:
    """[stepper_z] homing_speed and second_homing_speed, read from machine.cfg (T-0249: not retyped)."""
    sec = re.search(r"^\[stepper_z\]\n(.*?)(?=^\[)", cfg.read_text(), re.M | re.S).group(1)
    get = lambda k: float(re.search(rf"^{k}:\s*([\d.]+)", sec, re.M).group(1))   # noqa: E731
    return {"first approach": get("homing_speed"), "second approach": get("second_homing_speed")}


def mech_relief(path: Path = LIFT_TOLERANCE) -> float:
    """Mech's worst relief under a bin above: the sum of `RELIEF_BIN` in lanes/mech/lift_tolerance.py (T-0198).

    Read from that file's own assignments (`BAND_Y` and `RELIEF_BIN`, literals and arithmetic only) without importing
    it: lift_tolerance imports this module, so an import here would go round in a circle (T-0249)."""
    tree = ast.parse(path.read_text())
    ns: dict = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) in ("BAND_Y", "RELIEF_BIN") for t in node.targets):
            exec(compile(ast.Module([node], []), str(path), "exec"), {"__builtins__": {}}, ns)
    return sum(v for _, v, _ in ns["RELIEF_BIN"])


SPEEDS = machine_speeds()  # mm/s [assumed] machine.cfg stepper_z homing_speed, second_homing_speed (read, not copied)

GAP_AT_TRIP = 0.9        # mm, band top to ceiling when the switch trips  [derived: ADR-0016 Amendment 4 D4: 1.9 at travel less the 1.0 trip]

# The unmeasured values, each a range [assumed]; the sweep takes every corner.
RANGES = {
    "set_error": (0.0, 0.2),     # mm the trip ends up higher than the 1.0 mm feeler set it: feeler tolerance, the
                                 # slot screws shifting as they are tightened  [assumed]
    "relief": (0.0, mech_relief()),  # mm the ceiling over the band's highest point sits lower than over the lever's
                                 # tip: 0.37 from mech (T-0198: floor not flat 0.10, bin tilted 0.07, floor full against
                                 # empty 0.15, beam roll 0.05) [derived from assumed: lanes/mech/lift_tolerance.py
                                 # RELIEF_BIN]; was 0 to 0.3 [assumed] (T-0129)
    "mode_hz": (15.0, 150.0),    # lowest vertical mode of the lift and beam, as stopped dead  [assumed]
    "rotor_steps": (0.0, 2.0),   # full steps the rotor runs on without slipping  [assumed: under the 2-step pull-out limit]
}
MD_MISSET = MD_MAX               # the set-up done from the tripped side: the feeler then marks the release point, and
                                 # the trip comes MD later (higher)  [derived from verified MD]
MARGIN_WANTED = 0.10             # mm kept at the worst corner  [assumed: a tenth of a millimetre, a fifth of the switch's OT]


def stop_distance(v: float, mode_hz: float, rotor_steps: float, bounce: bool = True) -> dict:
    """mm the beam band goes past the trip at speed v (mm/s), by part."""
    step_s = 1 / (STEPS_PER_MM * v)
    detect_s = step_s + (SAMPLES - 1) * SAMPLE_S + (BOUNCE_S if bounce else 0.0)
    parts = {"detect": v * detect_s, "rotor": rotor_steps * FULL_STEP_MM, "elastic": v / (2 * math.pi * mode_hz)}
    parts["total"] = sum(parts.values())
    return parts


def margins(v: float, set_error: float, relief: float, mode_hz: float, rotor_steps: float, misset: float = 0.0) -> tuple:
    d = stop_distance(v, mode_hz, rotor_steps)["total"]
    return OT_MIN - d, GAP_AT_TRIP - set_error - misset - relief - d


def worst(v: float, misset: float = 0.0) -> tuple:
    corners = [dict(zip(RANGES, c)) for c in itertools.product(*RANGES.values())]
    sw = min(margins(v, misset=misset, **c)[0] for c in corners)
    band = min(margins(v, misset=misset, **c)[1] for c in corners)
    return sw, band


def worst_corner() -> dict:
    return {"set_error": RANGES["set_error"][1], "relief": RANGES["relief"][1], "mode_hz": RANGES["mode_hz"][0],
            "rotor_steps": RANGES["rotor_steps"][1]}


def breaking_value(name: str, v: float) -> float:
    """The value of one input at which the band margin reaches zero, the others at their worst."""
    c = worst_corner()
    if name == "mode_hz":                        # band margin = 0 -> elastic part takes what is left
        rest = GAP_AT_TRIP - c["set_error"] - c["relief"] - stop_distance(v, 1e12, c["rotor_steps"])["total"]
        return v / (2 * math.pi * rest)
    c[name] = 0.0
    m = margins(v, **c)[1]
    per_unit = FULL_STEP_MM if name == "rotor_steps" else 1.0
    return m / per_unit


def max_speed(margin: float = MARGIN_WANTED) -> float:
    """Fastest first approach that keeps `margin` on both limits at the worst corner (bisection)."""
    lo, hi = 0.5, 500.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if min(worst(mid)) >= margin else (lo, mid)
    return lo


def speed_ceiling() -> int:
    """The first approach's ceiling in whole mm/s, rounded down (ICD-03 section 5 quotes it)."""
    return math.floor(max_speed())


def first_approach_ok(cfg: Path = MACHINE_CFG) -> bool:
    """machine.cfg's first approach is at or under the ceiling (test_macros.py holds this, T-0249)."""
    return machine_speeds(cfg)["first approach"] <= speed_ceiling()


def report() -> bool:
    print("Stop distance past the trip, mm (worst corner: mode 15 Hz, rotor 2 full steps, 1 ms bounce)")
    print(f"{'approach':18} {'v mm/s':>7} {'detect':>7} {'rotor':>7} {'elastic':>8} {'total':>7}")
    for name, v in SPEEDS.items():
        d = stop_distance(v, RANGES["mode_hz"][0], RANGES["rotor_steps"][1])
        print(f"{name:18} {v:7g} {d['detect']:7.4f} {d['rotor']:7.3f} {d['elastic']:8.4f} {d['total']:7.3f}")
    d_nom = stop_distance(10.0, 50.0, 0.0, bounce=False)["total"]
    print(f"first approach, mid values (50 Hz, no run-on, no bounce): {d_nom:.3f}")
    print()
    print("Margins at the worst corner of the sweep, mm (switch: OT 0.55 less stop; band: 0.9 less set-up, relief, stop)")
    ok = True
    for name, v in SPEEDS.items():
        sw, band = worst(v)
        sw_m, band_m = worst(v, misset=MD_MISSET)
        print(f"{name:18} switch {sw:6.3f}  band {band:6.3f}   | set from the tripped side: band {band_m:6.3f}")
        ok &= min(sw, band) >= MARGIN_WANTED
    print()
    v = SPEEDS["first approach"]
    print("Each input alone, the others at their worst: the value that closes the band's gap at the first approach")
    print(f"  set-up error   {breaking_value('set_error', v):.3f} mm (range {RANGES['set_error']})")
    print(f"  ceiling relief {breaking_value('relief', v):.3f} mm (range 0 to {RANGES['relief'][1]:.3f}, mech's T-0198)")
    print(f"  lowest mode    {breaking_value('mode_hz', v):.1f} Hz (range {RANGES['mode_hz']})")
    print(f"  rotor run-on   {breaking_value('rotor_steps', v):.1f} full steps (range {RANGES['rotor_steps']}; a slip is 4)")
    vmax = max_speed()   # rounded DOWN (T-0210): a ceiling, never rounded up past the margin
    ceiling = speed_ceiling()
    print(f"  first-approach speed keeping {MARGIN_WANTED} mm at the worst corner: up to {ceiling:d} mm/s "
          f"({vmax:.2f}; relief up to {RANGES['relief'][1]:.3f} from lanes/mech/lift_tolerance.py)")
    fast = not first_approach_ok()
    print(f"  machine.cfg [stepper_z] homing_speed {SPEEDS['first approach']:g} mm/s: "
          f"{'OVER the ceiling' if fast else 'within the ceiling'}")
    ok &= not fast
    for lo_hi, sp in (("below", SPEEDS["second approach"]),):
        if sp < LEVER_SPEED[0]:
            print(f"  note: the second approach ({sp:g} mm/s) is {lo_hi} the lever's rated {LEVER_SPEED[0]}-{LEVER_SPEED[1]} mm/s")
    print()
    print("PASS: the budget closes with margin at the worst corner" if ok else "FAIL: the budget does not close")
    return ok


if __name__ == "__main__":
    sys.exit(0 if report() else 1)
