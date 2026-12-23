"""T8 x 8 plain flange nut, brass, no spring, as bought (ADR-0026; ADR-0016 Amendment 3 C8). Register row S-021,
Pololu 2688.

Frame: the screw's axis on z, centred on x, y and z (the component box's centre). The barrel's short end is at -z, then
the flange, then the barrel's long end up to +z. Turned over (rotation 180 about x) the flange is near the top and the
long end hangs down: that is how it sits in the root block's arm, flange on the arm's top. Its four holes are drawn at 45 degrees to
x and y, as it is turned to meet the arm's four (C8, "The arm"). Pololu's own drawing is an image no
session could read, so that its outline is the common one below is [assumed] until the nut is calipered (B-002, T-0290).
"""
from build123d import Align, Cylinder, Pos

PAGE = "https://www.pololu.com/product/2688"
OUTLINE = "https://www.hta3d.com/en/t8-8-brass-flange-nut-for-8-mm-trapezoidal-lead-screw"
OVERALL = "https://start3dprint.si/Trapezna-Matica-T8-TR8x8-Medeninasta-prirobnico"
FLANGE_D, FLANGE_T = 22.0, 3.5     # mm                                         [verified: OUTLINE, 2026-12-22]
BARREL_D, BARREL_L = 10.2, 10.0    # mm  the long end, from the flange          [verified: OUTLINE, 2026-12-22]
LENGTH = 15.0                       # mm  overall                                [verified: OVERALL, 2026-12-22]
STUB_L = LENGTH - FLANGE_T - BARREL_L    # 1.5 mm, the short end, on the flange's other side  [derived]
HOLES_D = 16.0                      # mm  four holes on this circle              [verified: OUTLINE, 2026-12-22]
HOLE = 3.0                          # mm  M3 threads, drawn at their nominal size [verified: PAGE, 2026-12-22]
BORE = 8.0                          # mm  T8, 8 mm lead                          [verified: PAGE, 2026-12-22]
COLOUR = (0.80, 0.65, 0.30, 1.0)   # brass
EVIDENCE = (f"T8 x 8 mm lead, not spring loaded, M3 threads in four flange holes, 12 g [verified: {PAGE}, 2026-12-22]; "
            f"flange {FLANGE_D:g} x {FLANGE_T:g} mm, barrel {BARREL_D:g} mm, {BARREL_L:g} mm from the flange, holes on {HOLES_D:g} mm "
            f"[verified: {OUTLINE}, 2026-12-22]; {LENGTH:g} mm overall [verified: {OVERALL}, 2026-12-22]; that Pololu's nut "
            "has this outline is [assumed]: its drawing could not be read")
ENVELOPE = (FLANGE_D, FLANGE_D, LENGTH)


def build():
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    z0 = -LENGTH / 2
    n = Pos(0, 0, z0) * Cylinder(BARREL_D / 2, LENGTH, align=c) + Pos(0, 0, z0 + STUB_L) * Cylinder(FLANGE_D / 2, FLANGE_T, align=c)
    o = HOLES_D / 2 / 2 ** 0.5
    for x, y in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        n -= Pos(x * o, y * o, z0 + STUB_L - 0.01) * Cylinder(HOLE / 2, FLANGE_T + 0.02, align=c)
    return n - Pos(0, 0, z0 - 0.01) * Cylinder(BORE / 2, LENGTH + 0.02, align=c)
