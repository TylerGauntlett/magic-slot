"""Flexible shaft coupler, 5 mm to 8 mm, as bought (ADR-0026). Register row S-025 (Adafruit 1176).

Frame: the bores' axis on z, centred on x = y = 0, the 5 mm (motor) end on z = 0. Drawn as the aluminium body with
its helical relief stood in by three grooves. It is held by set screws, two an end (2 mm key), not by clamp screws: they are not drawn.
"""
from build123d import Align, Cylinder, Pos

PAGE = "https://www.adafruit.com/product/1176"
D = 18.0              # mm  [verified: PAGE, 2026-12-04] "18 mm diameter" (demo/components.json lift-coupler)
LENGTH = 25.0         # mm  [verified: PAGE, 2026-12-04] "25 mm long"
SET_SCREWS = 2        # at each end, 2 mm hex key  [verified: PAGE, 2026-12-23, stored copy of 2026-10-22, read by T-0374]
BORES = (5.0, 8.0)    # mm  [verified: PAGE, 2026-12-04] 5 mm to 8 mm
GROOVE_D, GROOVE_W = 15.0, 1.0   # mm  the flexible section's cuts  [assumed] look only
COLOUR = (0.78, 0.79, 0.81, 1.0)  # aluminium [assumed]
EVIDENCE = (f"{D:g} mm across, {LENGTH:g} mm long, bores {BORES[0]:g} and {BORES[1]:g} mm [verified: {PAGE}, 2026-12-04]; "
            f"the flexible section's grooves [assumed]; set screws, {SET_SCREWS} an end [verified: {PAGE}, 2026-12-23], not drawn")
ENVELOPE = (D, D, LENGTH)


def build():
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    b = Cylinder(D / 2, LENGTH, align=c)
    for z in (LENGTH / 2 - 3.0, LENGTH / 2, LENGTH / 2 + 3.0):
        b -= Pos(0, 0, z - GROOVE_W / 2) * (Cylinder(D / 2 + 1, GROOVE_W, align=c) - Cylinder(GROOVE_D / 2, GROOVE_W, align=c))
    b -= Pos(0, 0, -0.01) * Cylinder(BORES[0] / 2, LENGTH / 2 + 0.01, align=c)
    b -= Pos(0, 0, LENGTH / 2) * Cylinder(BORES[1] / 2, LENGTH / 2 + 0.01, align=c)
    return b
