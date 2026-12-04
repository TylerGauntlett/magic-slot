"""B-003 coupon TC-06: a 20-tooth rack segment. Printed flat, teeth in the XY plane (as a real rack would be).

Used with mesh_pinion on mesh_jig. Its length over 20 pitches (94.25 mm) is also a scale measurement.
"""
import sys
from pathlib import Path

from build123d import Polygon, extrude

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _gear as G  # noqa: E402


def build():
    return extrude(Polygon(*G.rack_profile(), align=None), G.FACE)
