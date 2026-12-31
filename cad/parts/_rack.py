"""The track rack: a printed curb with module-1 teeth on the trough floor of every bin base (ADR-0027 section 1 and
Amendment 1, ICD-01 section 6; T-0167, first piece). A helper, not a part: `bin_shell.build_base()` adds it.

Every figure comes from `lanes/mech/section_check.py` block "T-0166", read here, never retyped. Frame: the base's own
(x along the wall from the base's left face, y the bin frame, z up from the base's underside, so the trough floor's
top is z = SHELL = 3, which is z_bin -67).

What this file decides (T-0167 judgment calls):
  * **Teeth are full size.** Tooth thickness at the pitch line is half the rack's own pitch (1.565 mm). The 0.45 mm of
    backlash is in the centre distance, as section_check.py has it: drawing it into the teeth instead would leave tips
    0.39 mm wide, under one line of a 0.4 mm nozzle. ICD-01 section 6 puts the motor's axis at y 203.62 (T-0189), the
    pitch line + the pitch radius + 0.62 mm; this file reads it as `S.TM_Y` and checks it gives that backlash. The
    mount that holds the axis there is `track_motor_mount.py` (T-0190).
  * Pressure angle 20 degrees, addendum 1.0 m, dedendum 1.25 m: the standard basic rack of a module-1 spur gear
    [assumed: KHK's SS series is cut to the standard 20 degree rack; the page read gives module, teeth and sizes only].
  * The curb runs the full 216 mm and each end is the middle of a tooth gap, so two bases meet gap to gap.
  * **Roots are rounded, ROOT_R = 0.3 mm (T-0561)**, on every rack: this file draws them all. The gap is 0.65 mm wide at its
    bottom and the two roundings take 0.21 mm of it each, so 0.23 mm stays flat and two bases may close by 0.15 mm
    (`S.SEAM_TOL`) before their roundings meet. A 0.4 mm nozzle prints it: the hollow side of a corner is air, and the line
    beside it is laid on a radius of ROOT_R + half a line, about 0.5 mm. It is an outline within the layer, so it needs no support.
"""
import contextlib
import importlib.util
import io
import math
from pathlib import Path

from build123d import Plane, Polygon, Pos, extrude

_SECTION = Path(__file__).resolve().parents[2] / "lanes" / "mech" / "section_check.py"


def _load_section():
    spec = importlib.util.spec_from_file_location("mech_section_check_rack", _SECTION)
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            spec.loader.exec_module(mod)
        except SystemExit as exc:
            raise AssertionError(f"lanes/mech/section_check.py does not pass: {exc}") from None
    return mod


S = _load_section()

MODULE = S.MODULE                     # 1.0
TEETH = S.RACK_TEETH                  # 69 in one base
PITCH = S.RACK_PITCH                  # 3.1304 mm (216 / 69)
TIP_Y = S.RACK_TIP_Y                  # 194.0: tooth tips, facing the corridor
PITCH_Y = S.PITCH_LINE_Y              # 193.0
CURB_Y0 = S.CURB_Y0                   # 180.0: the curb's front face
CURB_Z1_BIN = S.CURB_TOP              # -54: top, bin frame
FLOOR_Z_BIN = S.FLOOR_Z               # -67: the trough floor, bin frame
PRESSURE_DEG = 20.0                   # [assumed] standard basic rack, see above
ADDENDUM, DEDENDUM = 1.0 * MODULE, 1.25 * MODULE
ROOT_Y = PITCH_Y - DEDENDUM           # 191.75
ROOT_R = 0.3                          # mm [assumed design value] rounding where a tooth meets the curb (T-0561)
ROOT_CHORDS = 3                       # drawn as this many straight pieces: off the arc by under 0.007 mm, and the bases build faster
THICKNESS = PITCH / 2                 # 1.565 mm at the pitch line: full size, no backlash in the teeth
ROOT_CLEAR_MIN = 0.1                  # mm [assumed design value] pinion to rounded root at the closest centre distance: shavings and print roughness
BACKLASH = S.BACKLASH_NOM             # 0.45 mm, in the centre distance
AXIS_Y_FOR_BACKLASH = S.TM_Y          # 203.62: ICD-01 section 6, section_check.py (T-0189)
assert abs(AXIS_Y_FOR_BACKLASH - (PITCH_Y + S.PIN_R + BACKLASH / (2 * math.tan(math.radians(PRESSURE_DEG))))) < 1e-9, \
    "section_check.py's track motor axis does not give its own backlash on this rack"


def tooth_half_width(y):
    """Half the tooth's width along the wall at height y across the rack (between root and tip)."""
    return THICKNESS / 2 - (y - PITCH_Y) * math.tan(math.radians(PRESSURE_DEG))


def root_arc(n=ROOT_CHORDS, r=None):
    """The rounding at a tooth's foot, floor to flank: (u, y), u measured from the sharp corner out into the gap. Points on
    the arc, drawn as chords: with 3 of them the outline is within 0.007 mm of the arc."""
    r = ROOT_R if r is None else r
    a = math.radians(PRESSURE_DEG)
    u0 = r * math.tan((math.pi / 2 - a) / 2)                           # where it leaves the floor
    return [(u0 - r * math.sin(t), ROOT_Y + r * (1 - math.cos(t))) for t in ((math.pi / 2 - a) * k / n for k in range(n + 1))]


def pinion_tooth(n=60):
    """One tooth of the bought pinion, true involute flanks and tip arc, about the pinion's axis with the tooth pointing at
    the rack: (x, y) points. The model in cad/bought/ has straight flanks, so the clearance is not read from it."""
    a, ra = math.radians(PRESSURE_DEG), S.PIN_OD / 2
    rb = S.PIN_R * math.cos(a)
    inv = lambda x: math.tan(x) - x
    half = lambda r: math.pi / (2 * S.PIN_T) + inv(a) - inv(math.acos(min(1.0, rb / r)))
    polar = [(r, half(r)) for r in (rb + (ra - rb) * k / n for k in range(n + 1))]
    polar += [(ra, half(ra) * (1 - k / 10)) for k in range(1, 11)]     # the tip, corner to middle
    return [(s * r * math.sin(h), -r * math.cos(h)) for r, h in polar for s in (1, -1)]


def root_clearance(centre_err=None, r=None):
    """The least distance (mm) from the pinion's teeth to a rounded root, with the axis `centre_err` nearer the rack than
    drawn (default: the closest section_check.py allows). Negative or 0: a tooth touches the rounding.

    At every angle a tooth passes at, it is pushed along the wall until it touches the flank beside that root, whatever the
    rest of the mesh would allow. That is the furthest it can ever go toward the root, so the answer holds for any backlash,
    for the pinion's longer pitch, and at a joint between two bases, where the next root stands up to SEAM_TOL out of step."""
    centre_err = S.centre_err if centre_err is None else centre_err
    r = ROOT_R if r is None else r
    axis = AXIS_Y_FOR_BACKLASH - centre_err
    tan = math.tan(math.radians(PRESSURE_DEG))
    arc, tooth, worst = root_arc(40, r), pinion_tooth(), math.inf
    y_top = arc[-1][1]
    for step in range(-120, 121):                                      # a whole tooth's pitch each side of straight down
        t = math.pi / S.PIN_T * step / 60
        pts = [(x * math.cos(t) - y * math.sin(t), axis + x * math.sin(t) + y * math.cos(t)) for x, y in tooth]
        pts = [(x, y) for x, y in pts if y < TIP_Y]                    # what is down among the rack's teeth
        if not pts:
            continue
        if min(y for _, y in pts) <= ROOT_Y:
            return min(y for _, y in pts) - ROOT_Y
        # u = distance into the gap from the sharp corner; the flank stands at u = -(y - ROOT_Y) * tan and the gap is at larger u
        push = min(x + (y - ROOT_Y) * tan for x, y in pts)
        for x, y in pts:
            u = x - push
            if y < y_top and u < arc[0][0]:                            # over or in the rounding: inside its circle, or in the plastic
                if math.hypot(u - arc[0][0], y - ROOT_Y - r) >= r:
                    return -1.0
            worst = min(worst, min(math.hypot(u - au, y - ay) for au, ay in arc))
    return worst


def rack(length=None, teeth=TEETH, base_h=70.0, shell=3.0):
    """The curb with its teeth in the base frame: x 0 to teeth * PITCH, a gap centred on each end."""
    length = teeth * PITCH if length is None else length
    z0, z1 = FLOOR_Z_BIN + base_h, CURB_Z1_BIN + base_h            # 3 and 16 in the base frame
    assert abs(z0 - shell) < 1e-9, "the trough floor is not where section_check.py has it"
    hw_root, hw_tip = tooth_half_width(ROOT_Y), tooth_half_width(TIP_Y)
    pts = [(0.0, CURB_Y0), (length, CURB_Y0), (length, ROOT_Y)]
    fillet = root_arc()
    for k in reversed(range(teeth)):                                  # the rear face, right to left, one tooth at a time
        xc = (k + 0.5) * PITCH
        pts += [(xc + hw_root + u, y) for u, y in fillet] + [(xc + hw_tip, TIP_Y), (xc - hw_tip, TIP_Y)]
        pts += [(xc - hw_root - u, y) for u, y in reversed(fillet)]
    pts.append((0.0, ROOT_Y))
    return extrude(Plane.XY.offset(z0) * Polygon(*pts, align=None), z1 - z0)


def verify(base_w):
    """The rack against ADR-0027 and section_check.py. Returns the figures; raises on the first that fails."""
    out = {}
    assert abs(TEETH * PITCH - base_w) < 1e-9, "69 teeth do not fill the base"
    assert abs(TIP_Y - PITCH_Y - ADDENDUM) < 1e-9
    hw_tip = tooth_half_width(TIP_Y)
    gap_at_tip = PITCH - 2 * hw_tip
    assert 2 * hw_tip >= 0.8, f"tooth tips {2 * hw_tip:.2f} mm wide: under two lines of a 0.4 mm nozzle"
    assert PITCH / 2 - tooth_half_width(ROOT_Y) > 0, "teeth merge at the root"
    assert ROOT_Y - CURB_Y0 >= 8.0, "under 8 mm of curb behind the roots (section_check.py)"
    flat = PITCH - 2 * tooth_half_width(ROOT_Y) - 2 * root_arc()[0][0]
    assert flat >= S.SEAM_TOL, f"{flat:.2f} mm of flat between two roundings: a joint {S.SEAM_TOL} mm out of step closes it"
    root_clear = root_clearance()
    assert root_clear >= ROOT_CLEAR_MIN, f"the pinion comes within {root_clear:.2f} mm of a rounded root at the closest the axis comes"
    pin_tip_y = AXIS_Y_FOR_BACKLASH - S.PIN_OD / 2
    assert pin_tip_y - ROOT_Y >= 0.25 * MODULE, "the pinion's tips reach the rack's roots"
    out.update(rack_teeth=TEETH, rack_pitch_mm=round(PITCH, 4), tooth_tip_width_mm=round(2 * hw_tip, 2),
               tooth_root_gap_mm=round(PITCH - 2 * tooth_half_width(ROOT_Y), 2), gap_at_tips_mm=round(gap_at_tip, 2),
               curb_behind_roots_mm=round(ROOT_Y - CURB_Y0, 2), pinion_axis_y_for_0_45_backlash=round(AXIS_Y_FOR_BACKLASH, 2),
               root_radius_mm=ROOT_R, flat_between_roundings_mm=round(flat, 2), pinion_to_rounded_root_at_closest_mm=round(root_clear, 2),
               pinion_tip_to_rack_root_mm=round(pin_tip_y - ROOT_Y, 2))
    return out
