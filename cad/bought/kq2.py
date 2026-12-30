"""SMC KQ2 push-in fittings, as bought (ADR-0026, T-0536): what the straight fitting and the tee share.

SMC's drawings are to scale but print few heights along the axis; those are scaled off them, about 0.2 mm.
"""
from build123d import Cylinder, Pos, SlotOverall, extrude

CATALOGUE = "https://docs.rs-online.com/35f3/A700000013284524.pdf"

BUTTON = (7.7, 10.0)     # mm the oval release button     [verified: CATALOGUE, 2026-12-30] pp. 9, 19: "X 7.7", "Y 10"
TUBE_D = 4.0             # mm                             [verified: CATALOGUE, 2026-12-30] "Applicable tubing O.D. ø4"
TUBE_IN = 13.3           # mm the tube goes in            [verified: CATALOGUE, 2026-12-30] "M 13.3"
BUTTON_T, NECK = 1.5, (6.4, 0.6)     # mm the button's plate; the neck under it: diameter, height    scaled off the drawing
WHITE = (0.93, 0.93, 0.91, 1.0)      # as the catalogue's picture shows


def button():
    """The release button and its neck: axis z, its face on z = 0, everything below; the long way along y."""
    d, h = NECK
    b = Pos(0, 0, -BUTTON_T) * extrude(SlotOverall(BUTTON[1], BUTTON[0], rotation=90), BUTTON_T)
    b += Pos(0, 0, -BUTTON_T - h / 2) * Cylinder(d / 2, h)
    return b - Pos(0, 0, -2) * Cylinder(TUBE_D / 2, 6)
