"""Mean Well DDR-15G-5, 24 V to 5 V converter in a DIN-rail case, as bought (ADR-0026, T-0535): register row S-057.

Frame of the model: laid flat. The case's 90 mm run along x with the input end at -x, its printed face looks to +y and its back,
with the DIN rail's seat, to -y; base 1 has it turned half round about x, face to the front (T-0552). **The case is 58.4 mm deep in
all:** behind the 54.5 of the parts list (the rail's own plane) stand two feet, 3.9 mm more, either side of the rail's seat. The box
90 x 58.4 x 17.5 is centred on the origin; the rail's spring tab stands out of it, past the input end.

From the maker's sheet DDR-15-SPEC 2022-09-20, "Mechanical Specification", read in CI (`demo-datasheets`, T-0535). Not drawn: the
wires' holes, the slits, lettering, the light and the voltage screw's scale.
"""
from build123d import Box, Cylinder, Plane, Polyline, Pos, Rot, extrude, make_face

SHEET = "https://www.power-supplies-australia.com.au/sites/default/files/specifications/MEAN%20WELL%20DDR-15%20DATA%20SHEET.pdf"

HEIGHT, DEPTH, WIDTH = 90.0, 54.5, 17.5   # mm        [verified: SHEET, 2026-12-30] "17.5*90*54.5mm (W*H*D)"
OVERALL_D = 58.4                # mm face to the feet's end   [verified: SHEET, 2026-12-30] "58.4", over the "54.5"
STEP_1, STEP_2 = 63.65, 45.15   # mm the case's length in front of each step  [verified: SHEET, 2026-12-30] "63.65", "45.15"
STEP_1_AT, STEP_2_AT = 27.2, 11.7   # mm from the face to each step [scaled off the drawing]
FACE_CHAMFER = 3.0              # mm [scaled off the drawing]
RAIL = 35.0                     # mm the DIN rail between the feet  [verified: SHEET, 2026-12-30] "35", TS35
TAB = (2.2, 15.0)               # mm the spring tab past the input end; its width [scaled off the drawing]
SCREW_IN = 8.9                  # mm the screws' middle from the case's end [scaled off the drawing]
SCREW = (4.0, 4.6, 2.0)         # mm a screw's hole, the pair's pitch, depth drawn [scaled off the drawing; depth assumed]
KNOB_D = 5.0                    # mm the output voltage's screw [scaled off the drawing]
COLOUR = (0.80, 0.81, 0.80, 1.0)       # light grey [assumed]
DARK = (0.12, 0.12, 0.13, 1.0)

ENVELOPE = (HEIGHT, OVERALL_D, WIDTH)
EVIDENCE = (f"case {WIDTH:g} x {HEIGHT:g} x {DEPTH:g} mm, {OVERALL_D:g} mm deep with the feet either side of the {RAIL:g} mm rail, stepped to {STEP_1:g} and "
            f"{STEP_2:g} mm toward the face [verified: {SHEET}, 2026-12-30]; where the steps stand, the spring tab {TAB[0]:g} mm past the input end and the "
            "screws scaled off the same drawing; colour [assumed]. Not drawn: the wires' holes, slits, lettering")
FACE_Y = OVERALL_D / 2
FEET_Y = -FACE_Y


def body():
    h, a, b, c = HEIGHT / 2, STEP_1 / 2, STEP_2 / 2, FACE_CHAMFER
    y1, y2, yr, r = FACE_Y - STEP_1_AT, FACE_Y - STEP_2_AT, FACE_Y - DEPTH, RAIL / 2 + 1.0
    right = [(r, yr), (r, FEET_Y), (h, FEET_Y), (h, y1), (a, y1), (a, y2), (b, y2), (b, FACE_Y - c), (b - c, FACE_Y)]
    s = extrude(Plane.XY.offset(-WIDTH / 2) * make_face(Polyline(*right, *[(-x, y) for x, y in reversed(right)], close=True)), WIDTH)
    d, pitch, deep = SCREW
    for x in (SCREW_IN - h, h - SCREW_IN):
        for z in (-pitch / 2, pitch / 2):
            s -= Pos(x, y1, z) * Rot(90, 0, 0) * Cylinder(d / 2, 2 * deep)
    return s


def dark():
    """The rail's spring tab at the input end, and the output voltage's screw in the face."""
    tab, w = TAB
    foot = OVERALL_D - DEPTH
    t = Pos(-HEIGHT / 2 - tab / 2, FEET_Y + foot / 2, 0) * Box(tab, foot, w)
    return t + Pos(STEP_2 / 2 - 8.0, FACE_Y, 0) * Rot(90, 0, 0) * Cylinder(KNOB_D / 2, 0.6)


def bodies():
    return {"body": (body(), COLOUR), "dark": (dark(), DARK)}
