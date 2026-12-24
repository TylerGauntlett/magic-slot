"""NEMA 17 stepper 17HS19-2004S1, as bought (ADR-0026). Register row S-026 (S-040 reserved by T-0077).

Two bodies, because one of them turns: the motor (frame, pilot, mounting holes) and its shaft with the flat.
Frame of both: the mounting face is z = 0, the motor's axis is the z axis, the body is below, the shaft above.
"""
from build123d import Align, Axis, Box, Cylinder, Pos, chamfer

SHEET = "https://static.maritex.eu/file/display/5sXxpHH1SP-JwnhJEZ0lhfX-xdYKZRi3/17HS19-2004S1_Full_Datasheet.pdf"

FLANGE = 42.3        # mm square                      [verified: SHEET, 2026-12-05] "42.3MAX"
BODY = 48.0          # mm mounting face to rear       [verified: SHEET, 2026-12-05] "48MAX"
HOLE_PITCH = 31.0    # mm between mounting holes      [verified: SHEET, 2026-12-05] "31±0.2"
HOLE_D = 3.0         # mm, M3                         [verified: SHEET, 2026-12-05] "4-M3 DEPTH 4.5MIN"
HOLE_DEPTH = 4.5     # mm                             [verified: SHEET, 2026-12-05] as above
PILOT_D = 22.0       # mm raised ring round the shaft [verified: SHEET, 2026-12-05] "Ø22 0/-0.05"
PILOT_H = 2.0        # mm                             [assumed] a "2" stands beside the shaft callouts in the sheet's text; NEMA 17 custom
SHAFT_D = 5.0        # mm                             [verified: SHEET, 2026-12-05] "Ø5 0/-0.012"
SHAFT_L = 24.0       # mm from the mounting face      [verified: SHEET, 2026-12-05] "24±1"
FLAT_L = 15.0        # mm of flat from the shaft end  [verified: SHEET, 2026-12-05] "15±0.25"
FLAT_ACROSS = 4.5    # mm flat to the far side        [verified: SHEET, 2026-12-05] "4.5±0.1"
CORNER = 4.0         # mm chamfer on the four long edges   [assumed] the sheet's text gives none
COLOUR = (0.13, 0.13, 0.14, 1.0)         # black frame [assumed] the usual finish; the sheet states none
SHAFT_COLOUR = (0.80, 0.81, 0.83, 1.0)   # steel
STEP_ANGLE_DEG = 1.8                     # [verified: SHEET, 2026-12-05] "1.80"

EVIDENCE = (f"{FLANGE:g} mm square, {BODY:g} mm long, 4 x M3 on {HOLE_PITCH:g} mm, pilot {PILOT_D:g} mm, shaft {SHAFT_D:g} x "
            f"{SHAFT_L:g} mm with a {FLAT_L:g} mm flat [verified: {SHEET}, 2026-12-05]; pilot height {PILOT_H:g} mm and the "
            f"{CORNER:g} mm corner chamfer [assumed]. Not drawn because no page read places them: the lead exit, the end caps' seams")
ENVELOPE = (FLANGE, FLANGE, BODY)        # the box a parts list quotes: body only


def body():
    """Frame, pilot and the four M3 holes. Bounding box: FLANGE square, z from -BODY to PILOT_H."""
    b = Box(FLANGE, FLANGE, BODY, align=(Align.CENTER, Align.CENTER, Align.MAX))
    b = chamfer(b.edges().filter_by(Axis.Z), CORNER)
    b += Cylinder(PILOT_D / 2, PILOT_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for sx in (-1, 1):
        for sy in (-1, 1):
            b -= Pos(sx * HOLE_PITCH / 2, sy * HOLE_PITCH / 2, 0) * Cylinder(HOLE_D / 2, HOLE_DEPTH, align=(Align.CENTER, Align.CENTER, Align.MAX))
    return b


def shaft(length=SHAFT_L, flat_from=SHAFT_L - FLAT_L):
    """What turns: the shaft from the top of the pilot to its end, with the flat. `length` (from the mounting face) for a shaft
    the builder cuts, `flat_from` where its flat then starts (the lift motor's, ADR-0016 Amendment 3 C8)."""
    s = Pos(0, 0, PILOT_H) * Cylinder(SHAFT_D / 2, length - PILOT_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    cut = Box(SHAFT_D, SHAFT_D, length - flat_from, align=(Align.MIN, Align.CENTER, Align.MIN))
    return s - Pos(FLAT_ACROSS - SHAFT_D / 2, 0, flat_from) * cut
