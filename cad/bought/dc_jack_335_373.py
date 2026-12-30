"""DC jack 2.5 x 5.5 mm to screw terminals, Parts Express 335-373, as bought (ADR-0026, T-0535): register row S-033.

Frame of the model: the 38 x 14 x 12 mm box the parts list keeps for the body, centred on the origin; the socket at -x, the two
screw terminals at +x, their screws on +z. The round socket end is drawn 3 mm longer than that box: that much of it stands in the
tower's wall, where cad has an 11.4 mm hole with three ribs, 10.0 mm between them, for it (cad/parts/bin_shell.py JACK, JACK_RIBS).

No page read gives the body's size, so every size but the socket's own is [assumed]. The form is as the seller's
two pictures show it: a round black end with a plated ring, four ribs growing to a square block, a green two-pole terminal.
Judged from the picture against the 5.5 mm bore, the round end is 10 to 11 mm across, so the hole takes both (T-0552).
Not drawn: lettering.
"""
from build123d import Box, Compound, Cylinder, Pos, Rot

PAGE = "https://www.soundimports.eu/en/335-373.html"

BORE_D, PIN_D, BORE_L = 5.5, 2.5, 9.0   # mm     [verified: PAGE, 2026-12-30] "The barrel dimensions are common 2.5mm x 5.5mm x 9mm"
BODY = (38.0, 14.0, 12.0)       # mm [assumed] as cad/parts/bin_shell.py JACK_BODY
IN_WALL = 3.0                   # mm of the socket's end in the wall [assumed] the wall's thickness
NOSE = (10.0, 14.0)             # mm the round end: diameter, length inside the box [assumed]
RIBS = (4, 8.0)                 # how many, their length together [assumed]
TERMINAL = (9.0, 10.6, 12.0)    # mm the green block, x y z [assumed]
SCREW = (3.8, 5.0)              # mm a screw's hole, the pair's pitch [assumed]
RING = (6.9, 0.3)               # mm the plated ring round the bore: diameter, how far it stands out [assumed]
COLOUR = (0.07, 0.07, 0.08, 1.0)       # black, as the seller's picture shows
GREEN = (0.22, 0.55, 0.36, 1.0)        # green, the same
METAL = (0.78, 0.78, 0.76, 1.0)

ENVELOPE = BODY
EVIDENCE = (f"socket {PIN_D:g} x {BORE_D:g} x {BORE_L:g} mm [verified: {PAGE}, 2026-12-30]; body {BODY[0]:g} x {BODY[1]:g} x {BODY[2]:g} mm and every other size [assumed]: no page "
            "read gives them; its form as the same page's pictures show it. Not drawn: lettering")
OUTER = -BODY[0] / 2 - IN_WALL


def _x(x0, x1, d):
    return Pos((x0 + x1) / 2, 0, 0) * Rot(0, 90, 0) * Cylinder(d / 2, x1 - x0)


def body():
    d, long = NOSE
    x = -BODY[0] / 2 + long
    b = _x(OUTER, x + 0.01, d) - _x(OUTER - 1, OUTER + BORE_L, BORE_D)
    n, span = RIBS
    for k in range(n):                                 # each rib a little squarer and larger than the last
        t = (k + 1) / (n + 1)
        b += Pos(x + (k + 0.4) * span / n, 0, 0) * Box(span / n * 0.8, d + t * (BODY[1] - d), d + t * (BODY[2] - d))
    b += _x(x, x + span + 0.01, d - 1.0)
    end = BODY[0] / 2 - TERMINAL[0]
    return b + Pos((x + span + end) / 2, 0, 0) * Box(end - x - span, BODY[1], BODY[2])


def terminal():
    lx, ly, lz = TERMINAL
    c = BODY[0] / 2 - lx / 2
    t = Pos(c, 0, 0) * Box(lx, ly, lz)
    d, pitch = SCREW
    for s in (-1, 1):
        t -= Pos(c, s * pitch / 2, lz / 2) * Cylinder(d / 2, 5.0)                      # the screw
        t -= Pos(c + lx / 2, s * pitch / 2, -2.0) * Box(7.0, 3.6, 5.0)                 # the wire
    return t


def metal():
    d, out = RING
    ring = _x(OUTER - out, OUTER + 1.0, d) - _x(OUTER - 1, OUTER + 2, BORE_D)
    pin = _x(OUTER + 1.0, OUTER + BORE_L, PIN_D)
    c = BODY[0] / 2 - TERMINAL[0] / 2
    screws = [Pos(c, s * SCREW[1] / 2, TERMINAL[2] / 2 - 2.0) * Box(2.4, 2.4, 1.0) for s in (-1, 1)]
    return Compound([ring, pin, *screws])


def bodies():
    return {"body": (body(), COLOUR), "terminal": (terminal(), GREEN), "metal": (metal(), METAL)}
