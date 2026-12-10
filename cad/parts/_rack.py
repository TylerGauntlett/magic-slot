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
THICKNESS = PITCH / 2                 # 1.565 mm at the pitch line: full size, no backlash in the teeth
BACKLASH = S.BACKLASH_NOM             # 0.45 mm, in the centre distance
AXIS_Y_FOR_BACKLASH = S.TM_Y          # 203.62: ICD-01 section 6, section_check.py (T-0189)
assert abs(AXIS_Y_FOR_BACKLASH - (PITCH_Y + S.PIN_R + BACKLASH / (2 * math.tan(math.radians(PRESSURE_DEG))))) < 1e-9, \
    "section_check.py's track motor axis does not give its own backlash on this rack"


def tooth_half_width(y):
    """Half the tooth's width along the wall at height y across the rack (between root and tip)."""
    return THICKNESS / 2 - (y - PITCH_Y) * math.tan(math.radians(PRESSURE_DEG))


def rack(length=None, teeth=TEETH, base_h=70.0, shell=3.0):
    """The curb with its teeth in the base frame: x 0 to teeth * PITCH, a gap centred on each end."""
    length = teeth * PITCH if length is None else length
    z0, z1 = FLOOR_Z_BIN + base_h, CURB_Z1_BIN + base_h            # 3 and 16 in the base frame
    assert abs(z0 - shell) < 1e-9, "the trough floor is not where section_check.py has it"
    hw_root, hw_tip = tooth_half_width(ROOT_Y), tooth_half_width(TIP_Y)
    pts = [(0.0, CURB_Y0), (length, CURB_Y0), (length, ROOT_Y)]
    for k in reversed(range(teeth)):                                  # the rear face, right to left, one tooth at a time
        xc = (k + 0.5) * PITCH
        pts += [(xc + hw_root, ROOT_Y), (xc + hw_tip, TIP_Y), (xc - hw_tip, TIP_Y), (xc - hw_root, ROOT_Y)]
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
    pin_tip_y = AXIS_Y_FOR_BACKLASH - S.PIN_OD / 2
    assert pin_tip_y - ROOT_Y >= 0.25 * MODULE, "the pinion's tips reach the rack's roots"
    out.update(rack_teeth=TEETH, rack_pitch_mm=round(PITCH, 4), tooth_tip_width_mm=round(2 * hw_tip, 2),
               tooth_root_gap_mm=round(PITCH - 2 * tooth_half_width(ROOT_Y), 2), gap_at_tips_mm=round(gap_at_tip, 2),
               curb_behind_roots_mm=round(ROOT_Y - CURB_Y0, 2), pinion_axis_y_for_0_45_backlash=round(AXIS_Y_FOR_BACKLASH, 2),
               pinion_tip_to_rack_root_mm=round(pin_tip_y - ROOT_Y, 2))
    return out
