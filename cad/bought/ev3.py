"""Clippard EV-3-24 three-way valve, in-line mount, wire leads at the side, as bought (ADR-0026, T-0536): register row S-089.

EVERY SIZE OF THE VALVE THAT THE PAGE DRAWS IS IN THIS FILE: when B-002 has measured it, correct it here.

Frame of the model: the 22.2 x 22.2 x 39.6 mm box, centred on the origin, upright. IN is at -x, OUT at +x, the block the two leads leave
from is over OUT, the vent holes are in the top, and the two #6-32 mounting holes are in the underside, one each side of the ports' line.

The maker prints the sizes quoted below; the steps of the outline are scaled off its elevation (21.5 px a mm), about 0.2 mm.
Not drawn: threads, the knurl, the leads, lettering, the insides. The two screws are T-0541's.
"""
from build123d import Box, Cylinder, Pos, Rot

SHEET = ("https://www.clippard.com/downloads/PDF_Documents/Clippard%20Full%20Line%20Catalog/"
         "Clippard%20Catalog%20by%20Section/electronic-valves.pdf")

DIA, HEIGHT = 22.2, 39.6         # mm                          [verified: SHEET, 2026-12-30] pp. 10, 16: "0.875", "1.560" in
MOUNT = (12.7, 2.8, 5.56)        # mm two #6-32 holes: apart [verified: SHEET, 2026-12-30] "0.500"; drawn width [assumed]; deep [verified: SHEET, 2026-12-30] "7/32 deep"
PORT = (4.1, 4.5)                # mm a #10-32 port            [verified: SHEET, 2026-12-30] for the thread; drawn width and depth [assumed]
PORT_Z = 4.4                     # mm its middle over the underside     scaled off p. 10's section
BASE = (20.0, 18.8, 9.65)        # mm diameter, across the two flats the ports are in, top      scaled off pp. 10, 16
KNURL_TOP = 18.2                 # mm the knurled nut, DIA across       scaled off p. 16
COIL = (18.6, 26.9)              # mm the steel can: diameter, top      scaled off p. 16
CAP = (20.8, 38.8)               # mm the yellow cap: diameter, top     scaled off p. 16
CROWN = 13.0                     # mm the raised disc on it             scaled off p. 16
VENTS = (6, 4.3, 1.0)            # how many, on what radius, width      scaled off p. 16's plan
BLOCK = (9.6, 11.3, 26.9, 36.5)  # mm the leads' block: from this x out to the box's side, wide, from and to this height     scaled off p. 16

COLOUR = (0.93, 0.80, 0.10, 1.0)       # yellow cap, as the photograph shows
METAL = (0.70, 0.70, 0.68, 1.0)

ENVELOPE = (DIA, DIA, HEIGHT)
EVIDENCE = (f"{DIA:g} mm across, {HEIGHT:g} tall, two #6-32 holes {MOUNT[0]:g} apart and {MOUNT[2]:g} deep underneath, #10-32 ports in two sides "
            f"[verified: {SHEET}, 2026-12-30] pp. 10, 16; the outline's steps scaled off the drawings there, about 0.2 mm. Not drawn: threads, knurl, leads")
Z0 = -HEIGHT / 2


def _z(z0, z1, d, x=0.0, y=0.0):
    return Pos(x, y, Z0 + (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)


def body():
    """The cap over the coil, with the vent holes in its crown and the block the leads leave from."""
    d, top = CAP
    b = _z(COIL[1], top, d) + _z(top - 0.01, HEIGHT, CROWN)
    x0, wide, z0, z1 = BLOCK
    b += Pos((x0 + DIA / 2) / 2, 0, Z0 + (z0 + z1) / 2) * Box(DIA / 2 - x0, wide, z1 - z0)
    n, r, hole = VENTS
    for k in range(n):
        b -= Rot(0, 0, 360 * k / n) * _z(HEIGHT - 2, HEIGHT + 1, hole, r)
    for y in (-1.5, 1.5):                                # where the two leads come out
        b -= Pos(DIA / 2, y, Z0 + z0 + 4.8) * Rot(0, 90, 0) * Cylinder(0.7, 2)
    return b


def metal():
    d, flats, top = BASE
    m = _z(0, top, d) & Pos(0, 0, Z0 + top / 2) * Box(flats, d + 1, top)
    m += _z(top, KNURL_TOP, DIA) + _z(KNURL_TOP, COIL[1], COIL[0])
    pd, deep = PORT
    for s in (-1, 1):
        m -= Pos(s * (flats / 2 - deep / 2), 0, Z0 + PORT_Z) * Rot(0, 90, 0) * Cylinder(pd / 2, deep)
        m -= _z(-0.01, MOUNT[2], MOUNT[1], 0, s * MOUNT[0] / 2)
    return m


def bodies():
    return {"body": (body(), COLOUR), "metal": (metal(), METAL)}
