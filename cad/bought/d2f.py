"""Omron D2F-01FL hinge-lever micro switch, as bought (ADR-0026). Register row S-015 (D2F-01FL-D: the same switch with
gold contacts and solder lugs).

Two bodies, because one of them moves: the switch (case, two mounting holes, plunger, three lugs) and its lever.
Frame of the switch: the case is centred on the origin, 12.8 mm along x, 5.8 mm through y (the mounting holes run
along y), 6.5 mm in z with the plunger and lever on the +z face and the lugs on the -z face. The lever's hinge is
at the -x end. Frame of the lever: hinge axis along y through the origin, the lever lying along +x from it; the page
turns it about that axis (positive angles raise the tip, about the model's -y) to the angle the switch's state gives.

The maker's operating figures (OP, FP) are heights of the lever's actuating point A above the mounting holes' centre
line, which sits 1.5 mm above the case's base. A is the lever's tip: the drawing's "(10.8)" runs level from the left
mounting hole's centre to A, so A stands 3.15 + 10.8 = 13.95 mm from the case's hinge end, 1.15 mm past its far end.
All read from the hinge-lever drawing on page 5 of the sheet (rendered on a CI runner, T-0151; the "(10.8)" re-read in
review, R-20261210-1249-synth: the worker had taken it as a distance along the lever from the hinge). The case stays centred on the origin, so
the datum is at z = HOLE_Z = -1.75 here. Not drawn because no page read gives them: the lever's roller-less tip bend, the
case's seam and lettering, the lug holes.
"""
import math

from build123d import Align, Box, Cylinder, Pos, Rot

SHEET = "https://www.farnell.com/datasheets/659393.pdf"   # Omron Cat. No. B036-E1-08, D2F series

LENGTH = 12.8        # mm, case along x              [verified: SHEET, 2026-12-05] "12.8×6.5×5.8 (W×H×D)", "12.8±0.15"
HEIGHT = 6.5         # mm, case along z              [verified: SHEET, 2026-12-05] "6.5±0.1"
DEPTH = 5.8          # mm, case along y              [verified: SHEET, 2026-12-05] "5.8±0.15"
HOLE_D = 2.0         # mm, two mounting holes        [verified: SHEET, 2026-12-05] "Two, 2-dia. mounting holes"; the drawing gives the left (hinge-end) hole 2.2 wide by 2 tall: drawn round at 2.0
HOLE_PITCH = 6.5     # mm between the holes          [verified: SHEET p. 5 drawing, 2026-12-09] "6.5±0.1", centred on the case (3.15 from each end)
HOLE_Z = 1.5 - 6.5 / 2   # mm, -1.75: the holes' centres 1.5 above the case's base  [verified: SHEET p. 5 drawing, 2026-12-09] "5" over "1.5" beside the holes; OP and FP are dimensioned to this line
LEVER_T = 0.3        # mm, stainless lever           [verified: SHEET, 2026-12-05] "t = 0.3", "Stainless-steel lever"
LEVER_L = 12.8       # mm, hinge to tip              [verified: SHEET p. 5 drawing, 2026-12-09] the "12.8" laid along the lever
HOLE_TO_A = 10.8     # mm, level distance from the left mounting hole's centre to the actuating point A  [verified: SHEET p. 5 drawing, 2026-12-10] "(10.8)", a reference dimension: its left extension line is the hole's centre line, its right one ends at the arrow A on the lever's tip
A_FROM_END = (LENGTH - HOLE_PITCH) / 2 + HOLE_TO_A   # 13.95 mm: A level from the case's hinge end, 1.15 past its far end  [derived from verified]
ACT = LEVER_L        # mm, hinge to A along the lever: A is the tip, where OP and FP are measured  [verified: same drawing, 2026-12-10] the OP and FP lines leave the lever's end under the arrow A
LEVER_W = 3.0        # mm                            [verified: SHEET p. 5 drawing, 2026-12-09] "3" across the lever in the side view
HINGE_UP = 1.25      # mm, hinge axis above the case top  [assumed] no page read places the hinge. T-0255 swept it
                     # (lanes/mech/section_check.py "hinge swept"): the tray seat breaks under 0.64 up. Drawn at 1.25 (T-0254), from
                     # which a hinge 0.5 mm off either way, in or up, still seats (least margin 0.04 mm; no higher hinge does
                     # better). Was 0.5, which the verified OT rules out: the lever's back would reach the case at the nose

PLUNGER = (1.5, 1.5, 0.6)  # mm, the pin under the lever, at the case's centre  [assumed] hidden under the lever when drawn
OP = 6.8             # mm, datum to tip when it trips    [verified: SHEET, 2026-12-05] "OP 6.8±1.5" (hinge lever)
FP_MAX = 10.0        # mm, datum to tip at rest, at most [verified: SHEET, 2026-12-05] "FP max. 10"
OT_MIN = 0.55        # mm of travel past the trip        [verified: SHEET, 2026-12-05] "OT min. 0.55"
FREE_TIP = 8.0       # mm, datum to A as drawn at rest       [assumed] between OP and FP max. (names kept: "tip" is the point A)
PRESSED_TIP = OP - OT_MIN   # mm, as drawn pressed: tripped and over-travelled by the least the sheet allows [derived]
LUG = (1.6, 0.4, 0.9)       # mm (x, y, z) solder lug below the case  [verified: SHEET p. 4 "Compact Solder Terminals", 2026-12-10] S-015 is the -D
                            # (compact solder) terminal: 1.6 wide, 0.4 thick, ending 2.4 below the holes' line, so 0.9 below the case's base;
                            # each has a 0.8 mm hole for the wire (not drawn). Page 5's 3.5 mm lugs are the PCB terminal (T-0151 rework)
LUG_PITCH = 5.08     # mm                            [verified: SHEET, 2026-12-05] "5.08" between the terminals
COLOUR = (0.12, 0.12, 0.13, 1.0)        # black case [assumed] the usual finish; the sheet states none
LEVER_COLOUR = (0.80, 0.81, 0.83, 1.0)  # stainless

LEVER_FACE = HEIGHT / 2 - HOLE_Z        # 5.0 mm: the case's lever face above the datum  [derived from verified]
HINGE_IN = A_FROM_END - math.sqrt(LEVER_L ** 2 - (LEVER_FACE + HINGE_UP - OP) ** 2)   # 1.162 [derived]: A at OP sits A_FROM_END level from the case's hinge end
ENVELOPE = (LENGTH, DEPTH, HEIGHT)      # the case: the box a parts list quotes
HINGE = (-LENGTH / 2 + HINGE_IN, 0.0, HEIGHT / 2 + HINGE_UP)   # in the switch's frame


def _angle(tip_above_datum):
    """Degrees the lever stands above the case top for its actuating point A to be this far above the datum."""
    return round(math.degrees(math.asin((tip_above_datum + HOLE_Z - HINGE[2]) / ACT)), 2)


FREE_DEG, PRESSED_DEG = _angle(FREE_TIP), _angle(PRESSED_TIP)
EVIDENCE = (f"case {LENGTH:g} x {HEIGHT:g} x {DEPTH:g} mm, two {HOLE_D:g} mm holes, stainless lever {LEVER_T:g} mm thick, "
            f"lug pitch {LUG_PITCH:g} mm, OP {OP:g} mm, FP at most {FP_MAX:g} mm, OT at least {OT_MIN:g} mm "
            f"[verified: {SHEET}, 2026-12-05]; lever {LEVER_L:g} x {LEVER_W:g} mm, actuating point A at its tip, {HOLE_TO_A:g} mm level from the left hole's centre, hole pitch "
            f"{HOLE_PITCH:g} mm, holes 1.5 mm above the base and OP/FP measured from their centre line [verified: same, page 5 drawing, 2026-12-09]; "
            f"the hinge's place, the lugs' width and the rest angle [assumed]. Not drawn: the lever's tip bend, seams, lettering")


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


def bodies():
    """The two bodies the page draws (cad/bought/__init__.py `loose()`)."""
    return {"body": (body(), COLOUR), "lever": (lever(), LEVER_COLOUR)}


def moves():
    """The lever turns about its hinge between its free and pressed angles, as the twin's state says."""
    return {"lever": {"hinge_mm": [round(v + 0.0, 3) for v in HINGE], "about": [0, -1, 0], "free_deg": FREE_DEG, "pressed_deg": PRESSED_DEG,
                      "why": f"A {FREE_TIP:g} mm above the datum at rest [assumed], {PRESSED_TIP:g} mm pressed: "
                             f"OP {OP:g} less OT {OT_MIN:g} [derived from verified]"}}


def room_to_stay_free(op=OP):
    """mm above the case's top that a flat surface over the lever must leave for the switch not to have tripped: the
    lever's tip (the actuating point A) touching the surface exactly at the operating point `op` (OP is 6.8 +/- 1.5 mm).
    The case's top is HEIGHT / 2 - HOLE_Z = 5.0 mm above the datum, so this is op - 5.0 whatever the hinge's place:
    1.8 mm at nominal OP, 3.3 at OP + 1.5, 0.3 at OP - 1.5  [derived from verified: SHEET p. 5 drawing, 2026-12-10]."""
    return round(op + HOLE_Z - HEIGHT / 2, 2)


if __name__ == "__main__":
    bb = body().bounding_box()
    print(f"D2F-01FL: case {ENVELOPE}, body box {[round(v, 2) for v in (bb.size.X, bb.size.Y, bb.size.Z)]}, "
          f"lever {FREE_DEG} deg at rest, {PRESSED_DEG} deg pressed; room over the case to stay untripped: "
          f"{room_to_stay_free()} mm at OP {OP:g}, {room_to_stay_free(OP + 1.5)} mm at OP + 1.5, {room_to_stay_free(OP - 1.5)} mm at OP - 1.5")
