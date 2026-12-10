"""KHK SS1-20A steel spur gear, module 1, 20 teeth, 5 mm bore, as bought (ADR-0026). Register row S-044: the track
pinion of ADR-0027, meshing with the printed rack in the bases.

Frame: the bore's axis on z, centred on x, y and z (the component box's centre); the hub at -z, the teeth at +z.
Teeth drawn as straight-sided trapezoids at module 1 (not involute): right count, pitch and depth, not the flank.
"""
import math

from build123d import Align, Cylinder, Polygon, Pos, extrude

PAGE = "https://www.zoro.com/khk-usa-steel-spur-gears-ss1-20a/i/G604669976"
MODULE, TEETH = 1.0, 20           # [verified: PAGE, 2026-12-09] register row S-044
OD = 22.0                         # mm  [verified: PAGE, 2026-12-09] outside diameter (demo/components.json track-pinion)
FACE = 10.0                       # mm  [verified: same] face width
HUB_D = 16.0                      # mm  [verified: same] hub
LENGTH = 20.0                     # mm  [verified: same] overall length
BORE = 5.0                        # mm  [verified: same]
PITCH_D = MODULE * TEETH          # 20 mm [derived]
ROOT_D = PITCH_D - 2.5 * MODULE   # 17.5 mm [derived] the standard dedendum 1.25 m
COLOUR = (0.45, 0.46, 0.48, 1.0)  # bare steel [assumed]
EVIDENCE = (f"module {MODULE:g}, {TEETH} teeth, {OD:g} mm outside, {FACE:g} mm face, {HUB_D:g} mm hub, {LENGTH:g} mm long, "
            f"{BORE:g} mm bore [verified: {PAGE}, 2026-12-09]; teeth straight-sided, not involute (a drawing choice)")
ENVELOPE = (OD, OD, LENGTH)


def _profile():
    pts, step = [], 2 * math.pi / TEETH
    for k in range(TEETH):
        a = k * step
        for r, da in ((ROOT_D / 2, -0.30), (OD / 2, -0.13), (OD / 2, 0.13), (ROOT_D / 2, 0.30)):
            pts.append((r * math.cos(a + da * step), r * math.sin(a + da * step)))
    return Polygon(*pts, align=None)


def build():
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    z0 = -LENGTH / 2
    g = Pos(0, 0, z0) * Cylinder(HUB_D / 2, LENGTH - FACE, align=c)
    g += Pos(0, 0, z0 + LENGTH - FACE) * extrude(_profile(), FACE)
    return g - Pos(0, 0, z0 - 0.01) * Cylinder(BORE / 2, LENGTH + 0.02, align=c)
