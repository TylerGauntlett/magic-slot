"""SMC KQ2 push-in fittings for 4 mm tube, as bought (ADR-0026, T-0536): what the two straight fittings and the tee share.

SMC sells two types under almost the same number: with a "1" at its end the release button is oval (KQ2H04-M5A1, catalogue pp. 9, 19, 33),
without it the button is round (pp. 105, 120, 137). The order has the round one three times: S-012, S-014, S-090 (T-0555, T-0563).

The round type's pages print no size of the button. It is taken as the round type's øD, because the two round buttons that the catalogue does
print equal it: 5.5 for ø2 tube and 13 for ø8 (p. 9, "øX") against øD 5.5 and 13 (p. 105). Scaled off the round drawings it is 7.3 to 7.6.
SMC's drawings print few heights along the axis; those are scaled off them, about 0.2 mm.
"""
from build123d import Cylinder, Pos

CATALOGUE = "https://docs.rs-online.com/35f3/A700000013284524.pdf"

BUTTON_D = 7.7           # mm the round release button    [derived from verified: CATALOGUE, 2026-12-31] above
OVAL = (7.7, 10.0)       # mm the other type's, not bought: the pick head's slot has room for it   [verified: CATALOGUE, 2026-12-30] pp. 9, 19: "X 7.7", "Y 10"
TUBE_D = 4.0             # mm                             [verified: CATALOGUE, 2026-12-31] pp. 105, 120: "Applicable tubing O.D. ø4"
TUBE_IN = 13.3           # mm the tube goes in            [verified: CATALOGUE, 2026-12-31] pp. 105, 120: "M 13.3"
BUTTON_T, NECK = 1.5, (4.9, 0.5)     # mm the button's plate; the neck under it: diameter, height    scaled off the drawings
WHITE = (0.93, 0.93, 0.91, 1.0)      # as the catalogue's picture shows


def button():
    """The release button and its neck: axis z, its face on z = 0, everything below."""
    d, h = NECK
    b = Pos(0, 0, -BUTTON_T / 2) * Cylinder(BUTTON_D / 2, BUTTON_T)
    b += Pos(0, 0, -BUTTON_T - h / 2) * Cylinder(d / 2, h)
    return b - Pos(0, 0, -2) * Cylinder(TUBE_D / 2, 6)
