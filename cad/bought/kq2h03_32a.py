"""SMC KQ2H03-32A push-in fitting, #10-32 male to 5/32 in (4 mm) tube, as bought (ADR-0026, T-0555): register row S-090.

The number has no "1" at its end, so this is the maker's round type (catalogue p. 137), not the oval one (KQ2H03-32A1, p. 33).

Frame of the model: the axis is z, the release button's face at z = +7.3 and the shoulder that lands on the part at z = -7.3, so the
origin is the middle of the 14.6 mm that stand out; the 3 mm of thread go on below that, into the part. The nut's corners point along y:
turned a quarter about y into the valve's side, a flat lies down. A corner may stop there as well: the board deck has a pocket under it
(T-0562, `bin_shell.NUT_POCKET`).
Not drawn: the thread, the insides.
"""
from build123d import Cylinder, Pos, Rot, RegularPolygon, extrude

from .kq2 import CATALOGUE, TUBE_D, WHITE

AF = 8.0             # mm across flats         [verified: CATALOGUE, 2026-12-30] p. 137, KQ2H03-32: "H 8"
BODY_D = 7.7         # mm round part           [verified: CATALOGUE, 2026-12-30] "øD 7.7"
ABOVE = 14.6         # mm over the thread      [verified: CATALOGUE, 2026-12-30] "A 14.6"
OVERALL = 17.6       # mm                      [verified: CATALOGUE, 2026-12-30] "L 17.6"
THREAD_D = 4.83      # mm #10-32 UNF           [verified: CATALOGUE, 2026-12-30] for the thread; its width is the standard's 0.190 in
PORT = 2.3           # mm                      [verified: CATALOGUE, 2026-12-30] "Min. port size 2.3"
# scaled off p. 137's drawing, about 0.1 mm: the button's and its neck's diameter and height; the nut's height; the seal's ring under it
BUTTON, NECK, HEX_H, GASKET = (7.3, 1.5), (4.9, 0.5), 8.0, (6.8, 1.6)
COLOUR = (0.80, 0.68, 0.38, 1.0)     # brass: "A (Brass)"

CORNERS = AF * 2 / 3 ** 0.5
KEEP = (AF / 2, round(CORNERS / 2, 2))   # mm from the axis down to a flat, and to a corner: the valve's ports are 4.4 over the deck, whose pockets are 0.8 deep
ENVELOPE = (AF, round(CORNERS, 2), ABOVE)
EVIDENCE = (f"{AF:g} mm across flats, {ABOVE:g} mm over the thread, {OVERALL:g} overall, round part {BODY_D:g}, port {PORT:g} "
            f"[verified: {CATALOGUE}, 2026-12-30] p. 137; the heights of nut and button scaled off the drawing there. Not drawn: the thread")


def body():
    (ring_d, ring_h), z = GASKET, -ABOVE / 2
    b = Pos(0, 0, z + ring_h / 2) * Cylinder(ring_d / 2, ring_h)
    b += Pos(0, 0, z + ring_h) * Rot(0, 0, 90) * extrude(RegularPolygon(AF / 2, 6, major_radius=False), HEX_H)
    foot, top = z + ring_h + HEX_H, ABOVE / 2 - BUTTON[1] - NECK[1]
    b += Pos(0, 0, (foot + top) / 2) * Cylinder(BODY_D / 2, top - foot)
    b += Pos(0, 0, z - (OVERALL - ABOVE) / 2) * Cylinder(THREAD_D / 2, OVERALL - ABOVE)
    b -= Pos(0, 0, ABOVE / 2 - 5) * Cylinder(TUBE_D / 2, 10)
    return b - Cylinder(PORT / 2, 40)


def button():
    (d, t), (neck_d, neck_h), top = BUTTON, NECK, ABOVE / 2
    b = Pos(0, 0, top - t / 2) * Cylinder(d / 2, t) + Pos(0, 0, top - t - neck_h / 2) * Cylinder(neck_d / 2, neck_h)
    return b - Pos(0, 0, top - 2) * Cylinder(TUBE_D / 2, 6)


def bodies():
    return {"body": (body(), COLOUR), "button": (button(), WHITE)}
