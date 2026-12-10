"""T8 anti-backlash nut, brass, spring loaded, as bought (ADR-0026). Register row S-021 (ZYLtech HW-SC-ANTB-NUT-P).

Frame: the screw's axis on z, centred on x, y and z (the component box's centre). The flange is at -z, the threaded
barrel above it, then the spring and the second (preload) nut. Turned over (rotation 180 about x) the flange is on top
and the body hangs below it. The seller's page gives its outline only in a drawing no session or runner could read
(its host refuses both, T-0151), so the outline is the usual one for this nut, all [assumed]; it weighs 44 g [verified].
"""
from build123d import Align, Cylinder, Pos

PAGE = "https://www.zyltech.com/8mm-lead-screw-trapezoidal-acme-brass-anti-backlash-nut-t8x8-or-t8x2/"
FLANGE_D, FLANGE_T = 22.0, 3.5     # mm  [assumed] the common T8 flange nut's flange
HOLES_D, HOLE = 16.0, 3.5          # mm  four holes on this circle  [assumed]
BARREL_D, BARREL_L = 10.2, 11.5    # mm  threaded barrel above the flange  [assumed]
SPRING_D, SPRING_L = 10.0, 5.0     # mm  the preload spring between the two nuts  [assumed]
TOP_D, TOP_L = 10.2, 5.0           # mm  the second nut  [assumed]
BORE = 8.0                          # mm  T8                                [verified: PAGE (title), 2026-12-05]
LENGTH = FLANGE_T + BARREL_L + SPRING_L + TOP_L    # 25.0 mm
COLOUR = (0.80, 0.65, 0.30, 1.0)   # brass [verified: PAGE] "360 Brass and steel spring"
EVIDENCE = (f"T8, brass with a steel preload spring, 44 g [verified: {PAGE}, 2026-12-09 (search snapshot)]; flange {FLANGE_D:g} x "
            f"{FLANGE_T:g} mm, barrel {BARREL_D:g} mm, {LENGTH:g} mm overall [assumed]: the page's drawing could not be read")
ENVELOPE = (FLANGE_D, FLANGE_D, LENGTH)


def build():
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    z0 = -LENGTH / 2
    n = Pos(0, 0, z0) * Cylinder(FLANGE_D / 2, FLANGE_T, align=c)
    for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n -= Pos(x * HOLES_D / 2, y * HOLES_D / 2, z0 - 0.01) * Cylinder(HOLE / 2, FLANGE_T + 0.02, align=c)
    z = z0 + FLANGE_T
    n += Pos(0, 0, z) * Cylinder(BARREL_D / 2, BARREL_L, align=c)
    z += BARREL_L
    n += Pos(0, 0, z) * (Cylinder(SPRING_D / 2, SPRING_L, align=c) - Cylinder(SPRING_D / 2 - 0.8, SPRING_L, align=c))
    z += SPRING_L
    n += Pos(0, 0, z) * Cylinder(TOP_D / 2, TOP_L, align=c)
    return n - Pos(0, 0, z0 - 0.01) * Cylinder(BORE / 2, LENGTH + 0.02, align=c)
