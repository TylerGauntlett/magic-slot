"""Mean Well GST90A24-P1M, the 24 V desktop adapter, as bought (ADR-0026, T-0535): register row S-018.

Frame of the model: the case centred on the origin, lying flat, 145 mm along x with the mains inlet at -x and the output cord's
sleeve at +x. The cord is the page's run `w-brick-lead`. From the maker's sheet GST90A-SPEC 2024-10-30, "Mechanical
Specification", read in CI (`demo-datasheets`, T-0535). Not drawn: lettering, the seam, the cord's ferrite.
"""
from build123d import Axis, Box, Compound, Cone, Pos, Rot, fillet

SHEET = "https://www.meanwellaustralia.com.au/sites/default/files/2024-12/MEAN%20WELL%20GST90A%20DATA%20SHEET.pdf"

LENGTH, WIDTH, HEIGHT = 145.0, 60.0, 32.0   # mm    [verified: SHEET, 2026-12-30] "145*60*32mm (L*W*H)"
CORNER_R = 4.0                  # mm [scaled off the drawing]
INLET = (24.0, 15.5, 5.5, 12.0) # mm the IEC320-C14 opening: width, height, its cut corners, depth [scaled off the drawing; depth assumed]
FRAME = (30.5, 24.0, 0.5)       # mm the inlet's frame, and how far it stands out [scaled off the drawing]
PRONG = (4.0, 2.0, 7.0, 3.0)    # mm width, thickness, pitch, how far the middle one stands off the line [assumed]
SLEEVE = (23.0, 6.8, 4.6, 7.8)  # mm length, radius at the case and at its end, off the case's middle line [scaled off the drawing]
LED = (6.0, 2.5, 26.5, -21.5)   # mm size, in from the cord's end, y [scaled off the drawing]
COLOUR = (0.07, 0.07, 0.08, 1.0)       # black [assumed]
METAL = (0.75, 0.76, 0.78, 1.0)
GLOW = (0.20, 0.75, 0.30, 1.0)         # the light, green [assumed]

ENVELOPE = (LENGTH, WIDTH, HEIGHT)
EVIDENCE = (f"case {LENGTH:g} x {WIDTH:g} x {HEIGHT:g} mm, an IEC320-C14 inlet in one end, the cord out of the other [verified: {SHEET}, 2026-12-30]; the inlet's "
            "outline, the cord's sleeve and the light scaled off the same drawing; the inlet's depth and prongs, colours [assumed]. Not drawn: lettering, the seam, the ferrite")


def body():
    b = fillet(Box(LENGTH, WIDTH, HEIGHT).edges().filter_by(Axis.Z), CORNER_R)
    w, h, cut, deep = INLET
    fw, fh, out = FRAME
    b += Pos(-LENGTH / 2 - out / 2 + 0.01, 0, 0) * Box(out + 0.02, fw, fh)
    hole = Pos(-LENGTH / 2 - out + deep / 2 - 0.5, 0, 0) * Box(deep + 1, w, h)
    for s in (-1, 1):                                  # the two corners a C14 has cut
        hole -= Pos(-LENGTH / 2 + deep / 2, s * w / 2, h / 2) * Rot(45, 0, 0) * Box(deep + 4, cut * 2 ** 0.5, cut * 2 ** 0.5)
    b -= hole
    long, r0, r1, off = SLEEVE
    return b + Pos(LENGTH / 2 + long / 2 - 0.01, off, 0) * Rot(0, 90, 0) * Cone(r0, r1, long)


def prongs():
    w, t, pitch, up = PRONG
    deep = INLET[3]
    return Compound([Pos(-LENGTH / 2 + deep / 2 + 1.0, k * pitch, -up / 2 + (up if k == 0 else 0)) * Box(deep - 2.0, t, w) for k in (-1, 0, 1)])


def light():
    a, b, end, y = LED
    return Pos(LENGTH / 2 - end, y, HEIGHT / 2) * Box(a, b, 0.4)


def bodies():
    return {"body": (body(), COLOUR), "prongs": (prongs(), METAL), "light": (light(), GLOW)}
