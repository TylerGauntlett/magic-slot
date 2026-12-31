"""SMC KQ2H04-M5A push-in fitting, M5 male to 4 mm tube, as bought (ADR-0026, T-0536): register row S-012.

The number has no "1" at its end, so this is the maker's round type (catalogue p. 105), not the oval one (KQ2H04-M5A1, p. 9), as drawn until T-0563.

Frame of the model: the axis is z, the release button's face at z = +7.35 and the shoulder that lands on the part at z = -7.35, so the
origin is the middle of the 14.7 mm that stand out; the 3 mm of thread go on below that, into the part. The nut's corners point along x.
Not drawn: the thread, the insides.
"""
from build123d import Cylinder, Pos, RegularPolygon, extrude

from .kq2 import BUTTON_D, BUTTON_T, CATALOGUE, NECK, TUBE_D, WHITE, button

AF = 8.0             # mm across flats         [verified: CATALOGUE, 2026-12-31] p. 105, KQ2H04-M5: "H 8"
BODY_D = 7.7         # mm round part           [verified: CATALOGUE, 2026-12-31] "øD 7.7"
ABOVE = 14.7         # mm over the thread      [verified: CATALOGUE, 2026-12-31] "A 14.7"
OVERALL = 17.7       # mm                      [verified: CATALOGUE, 2026-12-31] "L 17.7"
THREAD_D = 5.0       # mm M5 x 0.8             [verified: CATALOGUE, 2026-12-31]
PORT = 2.5           # mm                      [verified: CATALOGUE, 2026-12-31] "Min. port size 2.5"
HEX_H, GASKET = 8.4, (6.6, 1.3)      # mm the nut's height; the seal's ring under it: diameter, height     scaled off the drawing
COLOUR = (0.80, 0.68, 0.38, 1.0)     # brass: "A (Brass)"

CORNERS = AF * 2 / 3 ** 0.5
ENVELOPE = (round(CORNERS, 2), AF, ABOVE)
EVIDENCE = (f"{AF:g} mm across flats, {ABOVE:g} mm over the thread, {OVERALL:g} overall, round part {BODY_D:g}, port {PORT:g} "
            f"[verified: {CATALOGUE}, 2026-12-31] p. 105; the release button {BUTTON_D:g} by that maker's other round buttons, the heights of nut and button scaled off the drawing there. Not drawn: the thread")


def body():
    ring_d, ring_h = GASKET
    z = -ABOVE / 2
    b = Pos(0, 0, z + ring_h / 2) * Cylinder(ring_d / 2, ring_h)
    b += Pos(0, 0, z + ring_h) * extrude(RegularPolygon(AF / 2, 6, major_radius=False), HEX_H)
    top = ABOVE / 2 - BUTTON_T - NECK[1]
    b += Pos(0, 0, (z + ring_h + HEX_H + top) / 2) * Cylinder(BODY_D / 2, top - z - ring_h - HEX_H)
    b += Pos(0, 0, z - (OVERALL - ABOVE) / 2) * Cylinder(THREAD_D / 2, OVERALL - ABOVE)
    b -= Pos(0, 0, ABOVE / 2 - 5) * Cylinder(TUBE_D / 2, 10)
    return b - Cylinder(PORT / 2, 40)


def bodies():
    return {"body": (body(), COLOUR), "button": (Pos(0, 0, ABOVE / 2) * button(), WHITE)}
