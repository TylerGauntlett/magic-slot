"""Rubber bumper foot, Adafruit 550 (a pack of 4), as bought (ADR-0026): register row S-072. Four stand under the pump in
printed collars (cad/parts/bin_shell.py PUMP_FEET, FOOT_SEAT).

Frame of the model: the sticky side on z = 0, centred on x = y = 0.
"""
from build123d import Align, Cylinder, fillet

PAGE = "https://www.adafruit.com/products/550"
D, H = 8.0, 4.0           # mm across and tall         [verified: PAGE, 2026-12-11] "about 8 mm across and 4 mm tall" (register S-072, T-0205)
ROUND = 1.0               # mm round-off at the top    [assumed]: the page gives no profile
COLOUR = (0.16, 0.16, 0.17, 1.0)    # dark rubber [assumed]
ENVELOPE = (D, D, H)
EVIDENCE = f"about {D:g} mm across and {H:g} mm tall [verified: {PAGE}, 2026-12-11]; round, with a {ROUND:g} mm round-off at the top [assumed]"


def build():
    f = Cylinder(D / 2, H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return fillet(f.edges().group_by()[-1], ROUND)
