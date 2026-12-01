"""Sample part: a one-pocket card tray. It exists to prove the pipeline, not as a design.

Every part file defines `build()` returning one build123d solid, modelled in the orientation it prints in
(Z up, bottom face on the plate). Dimensions are named constants in millimetres.
"""
from build123d import Align, Axis, BuildPart, Box, Cylinder, Locations, Mode, fillet

CARD_W, CARD_L = 63.0, 88.0  # card size, docs/REQUIREMENTS.md R1
CLEARANCE = 0.5              # per side [assumed] until the cad lane measures A1 tolerances
WALL, FLOOR = 3.0, 2.0       # [assumed] placeholders
DEPTH = 28.0                 # pocket depth [assumed] placeholder
HOLE_D = 3.2                 # M3 clearance hole [assumed] placeholder

_MIN = (Align.CENTER, Align.CENTER, Align.MIN)


def build():
    pocket_w, pocket_l = CARD_W + 2 * CLEARANCE, CARD_L + 2 * CLEARANCE
    with BuildPart() as p:
        Box(pocket_w + 2 * WALL, pocket_l + 2 * WALL, FLOOR + DEPTH, align=_MIN)
        fillet(p.edges().filter_by(Axis.Z), 2)
        with Locations((0, 0, FLOOR)):
            Box(pocket_w, pocket_l, DEPTH, align=_MIN, mode=Mode.SUBTRACT)
        with Locations(*[(x, y, 0) for x in (-25, 25) for y in (-38, 38)]):
            Cylinder(HOLE_D / 2, FLOOR, align=_MIN, mode=Mode.SUBTRACT)
    return p.part
