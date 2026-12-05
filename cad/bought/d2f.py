"""Omron D2F-01FL hinge-lever micro switch, as bought (ADR-0026). Register row S-015 (D2F-01FL-D: the same switch with
gold contacts and solder lugs).

Two bodies, because one of them moves: the switch (case, two mounting holes, plunger, three lugs) and its lever.
Frame of the switch: the case is centred on the origin, 12.8 mm along x, 5.8 mm through y (the mounting holes run
along y), 6.5 mm in z with the plunger and lever on the +z face and the lugs on the -z face. The lever's hinge is
at the -x end. Frame of the lever: hinge axis along y through the origin, the lever lying along +x from it; the page
turns it about that axis (positive angles raise the tip, about the model's -y) to the angle the switch's state gives.

The maker's operating figures are measured as a distance from a datum to the lever's tip; the sheet's text does not
say which datum. This model takes the mounting holes' centre line (z = 0 here), which is Omron's usual practice for
its basic switches [assumed]. Not drawn because no page read gives them: the lever's roller-less tip bend, the
case's seam and lettering, the lug holes.
"""
import math

from build123d import Align, Box, Cylinder, Pos, Rot

SHEET = "https://www.farnell.com/datasheets/659393.pdf"   # Omron Cat. No. B036-E1-08, D2F series

LENGTH = 12.8        # mm, case along x              [verified: SHEET, 2026-12-05] "12.8×6.5×5.8 (W×H×D)", "12.8±0.15"
HEIGHT = 6.5         # mm, case along z              [verified: SHEET, 2026-12-05] "6.5±0.1"
DEPTH = 5.8          # mm, case along y              [verified: SHEET, 2026-12-05] "5.8±0.15"
HOLE_D = 2.0         # mm, two mounting holes        [verified: SHEET, 2026-12-05] "Two, 2-dia. mounting holes"
HOLE_PITCH = 6.5     # mm between the holes          [assumed] the sheet's text gives no pitch; Omron's D2F family drawing is usually read as 6.5
HOLE_Z = 0.0         # mm, holes on the case's mid-height  [assumed] see the docstring
LEVER_T = 0.3        # mm, stainless lever           [verified: SHEET, 2026-12-05] "t = 0.3", "Stainless-steel lever"
LEVER_L = 10.8       # mm, hinge to tip              [assumed] the hinge-lever drawing carries a "(10.8)" reference callout whose feature the text does not name
LEVER_W = 3.0        # mm                            [assumed] an unlabelled "3" on the same drawing
HINGE_IN = 1.0       # mm, hinge in from the -x end  [assumed] no page read places it
HINGE_UP = 0.5       # mm, hinge axis above the case top  [assumed]
PLUNGER = (1.5, 1.5, 0.6)  # mm, the pin under the lever, at the case's centre  [assumed] hidden under the lever when drawn
OP = 6.8             # mm, datum to tip when it trips    [verified: SHEET, 2026-12-05] "OP 6.8±1.5" (hinge lever)
FP_MAX = 10.0        # mm, datum to tip at rest, at most [verified: SHEET, 2026-12-05] "FP max. 10"
OT_MIN = 0.55        # mm of travel past the trip        [verified: SHEET, 2026-12-05] "OT min. 0.55"
FREE_TIP = 8.0       # mm, datum to tip as drawn at rest     [assumed] between OP and FP max.
PRESSED_TIP = OP - OT_MIN   # mm, as drawn pressed: tripped and over-travelled by the least the sheet allows [derived]
LUG = (0.4, 1.6, 3.5)       # mm (x, y, z) solder lug below the case  [assumed] the sheet's terminal callouts are not assigned in its text
LUG_PITCH = 5.08     # mm                            [verified: SHEET, 2026-12-05] "5.08" between the terminals
COLOUR = (0.12, 0.12, 0.13, 1.0)        # black case [assumed] the usual finish; the sheet states none
LEVER_COLOUR = (0.80, 0.81, 0.83, 1.0)  # stainless

ENVELOPE = (LENGTH, DEPTH, HEIGHT)      # the case: the box a parts list quotes
HINGE = (-LENGTH / 2 + HINGE_IN, 0.0, HEIGHT / 2 + HINGE_UP)   # in the switch's frame


def _angle(tip_above_datum):
    """Degrees the lever stands above the case top for its tip to be this far above the datum."""
    return round(math.degrees(math.asin((tip_above_datum - HOLE_Z - HINGE[2]) / LEVER_L)), 2)


FREE_DEG, PRESSED_DEG = _angle(FREE_TIP), _angle(PRESSED_TIP)
EVIDENCE = (f"case {LENGTH:g} x {HEIGHT:g} x {DEPTH:g} mm, two {HOLE_D:g} mm holes, stainless lever {LEVER_T:g} mm thick, "
            f"lug pitch {LUG_PITCH:g} mm, OP {OP:g} mm, FP at most {FP_MAX:g} mm, OT at least {OT_MIN:g} mm "
            f"[verified: {SHEET}, 2026-12-05]; lever {LEVER_L:g} x {LEVER_W:g} mm, hole pitch {HOLE_PITCH:g} mm, the hinge's place, "
            f"the datum (the holes' centre line), the lugs' size and the rest angle [assumed]. Not drawn: the lever's tip bend, seams, lettering")


def body():
    """The case with its holes, the plunger and the three lugs. Bounding box: case x and y; z from the lugs' ends to the plunger's top."""
    b = Box(LENGTH, DEPTH, HEIGHT)
    for sx in (-1, 1):
        b -= Pos(sx * HOLE_PITCH / 2, 0, HOLE_Z) * Rot(90, 0, 0) * Cylinder(HOLE_D / 2, DEPTH)
    b += Pos(0, 0, HEIGHT / 2) * Box(*PLUNGER, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for k in (-1, 0, 1):
        b += Pos(k * LUG_PITCH, 0, -HEIGHT / 2) * Box(*LUG, align=(Align.CENTER, Align.CENTER, Align.MAX))
    return b


def lever():
    """The lever in its own frame: hinge on the y axis through the origin, lying flat along +x."""
    return Box(LEVER_L, LEVER_W, LEVER_T, align=(Align.MIN, Align.CENTER, Align.MIN))


if __name__ == "__main__":
    bb = body().bounding_box()
    print(f"D2F-01FL: case {ENVELOPE}, body box {[round(v, 2) for v in (bb.size.X, bb.size.Y, bb.size.Z)]}, "
          f"lever {FREE_DEG} deg at rest, {PRESSED_DEG} deg pressed")
