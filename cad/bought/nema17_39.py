"""NEMA 17 stepper 17HS15-1504S1, as bought (ADR-0026): the track motor of ADR-0027 Amendment 1, register row S-047. It
rides the cart, shaft down, and turns the KHK SS1-20A pinion on the printed rack (T-0190).

The same maker's frame as `nema17.py` (the 17HS19-2004S1, S-026) with a 39 mm body: two bodies, as there; frame of
both: the mounting face is z = 0, the motor's axis is the z axis, the body below, the shaft above.
"""
from build123d import Align, Axis, Box, Cylinder, Pos, chamfer

from . import nema17 as _frame

PAGE = ("https://www.omc-stepperonline.com/nema-17-bipolar-45ncm-63-74oz-in-1-5a-42x42x39mm-4-wires-w-1m-cable-connector-"
        "17hs15-1504s1")

FLANGE = _frame.FLANGE         # 42.3 mm square  [assumed] the page gives "42x42"; 42.3 is the frame's maximum on the 17HS19 sheet (section_check.py MOTOR_SQ)
BODY = 39.0                    # mm mounting face to rear  [verified: PAGE, 2026-12-05, via lanes/mech/section_check.py TM_LEN] "42x42x39mm"
HOLE_PITCH = _frame.HOLE_PITCH  # 31 mm  [assumed] the NEMA 17 pattern, as on the 17HS19 sheet; this motor's drawing was not read
HOLE_D = _frame.HOLE_D          # M3     [assumed] as above
HOLE_DEPTH = _frame.HOLE_DEPTH  # 4.5 mm [assumed] as above
PILOT_D = _frame.PILOT_D        # 22 mm  [assumed] as above
PILOT_H = _frame.PILOT_H        # 2 mm   [assumed] as above
SHAFT_D = 5.0                  # mm  [verified: PAGE, 2026-12-05, via section_check.py] "5 x 24 with a 15 mm flat"
SHAFT_L = 24.0                 # mm from the mounting face  [verified: same]
FLAT_L = 15.0                  # mm  [verified: same]
FLAT_ACROSS = _frame.FLAT_ACROSS  # 4.5 mm  [assumed] as on the 17HS19 sheet
CORNER = _frame.CORNER         # 4 mm  [assumed]
COLOUR, SHAFT_COLOUR = _frame.COLOUR, _frame.SHAFT_COLOUR
STEP_ANGLE_DEG = 1.8           # [verified: PAGE, 2026-12-05, via section_check.py: 200 steps a turn]
HOLDING_NM, MASS_KG = 0.45, 0.28   # [verified: PAGE, 2026-12-05, via section_check.py TM_NM, TM_KG]

EVIDENCE = (f"{BODY:g} mm long, 42 mm frame, shaft {SHAFT_D:g} x {SHAFT_L:g} mm with a {FLAT_L:g} mm flat, {HOLDING_NM} N m, "
            f"{MASS_KG} kg [verified: {PAGE}, 2026-12-05, via lanes/mech/section_check.py]; flange {FLANGE:g}, 4 x M3 on "
            f"{HOLE_PITCH:g}, pilot {PILOT_D:g} x {PILOT_H:g}, the flat's depth and the {CORNER:g} mm chamfer [assumed] as on the same "
            "maker's 17HS19-2004S1 sheet (cad/bought/nema17.py): this motor's drawing was not read")
ENVELOPE = (FLANGE, FLANGE, BODY)


def body():
    """Frame, pilot and the four M3 holes. Bounding box: FLANGE square, z from -BODY to PILOT_H."""
    b = Box(FLANGE, FLANGE, BODY, align=(Align.CENTER, Align.CENTER, Align.MAX))
    b = chamfer(b.edges().filter_by(Axis.Z), CORNER)
    b += Cylinder(PILOT_D / 2, PILOT_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for sx in (-1, 1):
        for sy in (-1, 1):
            b -= Pos(sx * HOLE_PITCH / 2, sy * HOLE_PITCH / 2, 0) * Cylinder(HOLE_D / 2, HOLE_DEPTH, align=(Align.CENTER, Align.CENTER, Align.MAX))
    return b


def shaft():
    """What turns: the shaft from the top of the pilot to its end, with the flat."""
    s = Pos(0, 0, PILOT_H) * Cylinder(SHAFT_D / 2, SHAFT_L - PILOT_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    cut = Box(SHAFT_D, SHAFT_D, FLAT_L, align=(Align.MIN, Align.CENTER, Align.MIN))
    return s - Pos(FLAT_ACROSS - SHAFT_D / 2, 0, SHAFT_L - FLAT_L) * cut
