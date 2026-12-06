"""NEMA 11 stepper 11HS20-0674S, as bought (ADR-0026): the reach motor of ADR-0016 Amendment 3 (C3). No register row
yet (bom, T-0102: the reach motor's row is still S-026, the NEMA 17 it replaces).

Two bodies, as `nema17.py`: the motor (frame, pilot, mounting holes) and its shaft. Frame of both: the mounting face is
z = 0, the motor's axis is the z axis, the body below, the shaft above.
"""
from build123d import Align, Axis, Box, Cylinder, Pos, chamfer

PAGE = "https://omc-stepperonline.com/nema-11-bipolar-1-8deg-12ncm-17oz-in-0-67a-6-2v-28x28x51mm-4-wires.html"

FLANGE = 28.2        # mm square                      [assumed] the page gives "28 x 28"; 28.2 is the usual maximum (section_check.py R11_SQ)
BODY = 51.0          # mm mounting face to rear       [verified: PAGE, 2026-12-05] "28x28x51mm"
HOLE_PITCH = 23.0    # mm between mounting holes      [assumed] the NEMA 11 pattern; the page's drawing was not read
HOLE_D = 2.5         # mm, M2.5                       [assumed] as above
HOLE_DEPTH = 2.5     # mm                             [assumed]
PILOT_D = 22.0       # mm raised ring round the shaft [assumed] the NEMA 11 pilot
PILOT_H = 1.5        # mm                             [assumed]
SHAFT_D = 5.0        # mm                             [verified: PAGE, 2026-12-05] "5 x 20 mm shaft" (via ADR-0016 Amendment 3)
SHAFT_L = 20.0       # mm from the mounting face      [verified: PAGE, 2026-12-05] as above
FLAT_L = 15.0        # mm of flat from the shaft end  [assumed]
FLAT_ACROSS = 4.5    # mm flat to the far side        [assumed]
CORNER = 2.5         # mm chamfer on the four long edges [assumed]
COLOUR = (0.13, 0.13, 0.14, 1.0)
SHAFT_COLOUR = (0.80, 0.81, 0.83, 1.0)

EVIDENCE = (f"{FLANGE:g} mm square, {BODY:g} mm long, shaft {SHAFT_D:g} x {SHAFT_L:g} mm, 12 N cm, 0.67 A, 190 g "
            f"[verified: {PAGE}, 2026-12-05]; flange 28.2 (page: 28), pilot {PILOT_D:g} x {PILOT_H:g}, M2.5 holes on {HOLE_PITCH:g}, "
            f"the flat and the {CORNER:g} mm chamfer [assumed]: the page's drawing was not read")
ENVELOPE = (FLANGE, FLANGE, BODY)


def body():
    """Frame, pilot and the four holes. Bounding box: FLANGE square, z from -BODY to PILOT_H."""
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
