"""B-003 coupon TC-07: the 18-tooth pinion that rolls on mesh_rack. Printed flat."""
import sys
from pathlib import Path

from build123d import Align, Cylinder, Polygon, extrude

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _gear as G  # noqa: E402

_MIN = (Align.CENTER, Align.CENTER, Align.MIN)


def build():
    gear = extrude(Polygon(*G.pinion_profile(), align=None), G.FACE)
    return gear - Cylinder(G.PINION_BORE / 2, G.FACE, align=_MIN)
