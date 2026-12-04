"""B-003 coupon TC-05: jig that holds mesh_pinion at three distances from mesh_rack.

A fence along the front edge backs the rack; three posts carry the pinion. Station 1 puts the pinion at the
textbook distance (pitch line on pitch circle); stations 2 and 3 move it away by EXTRA[1] and EXTRA[2].
Stations are marked by 1, 2 and 3 notches in the rear edge.
"""
import sys
from pathlib import Path

from build123d import Align, Box, Cylinder, Pos

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _gear as G  # noqa: E402

EXTRA = (0.0, 0.2, 0.4)   # mm added centre distance per station [assumed] range
PLATE = 1.2               # mm, six 0.2 mm layers [assumed]
FENCE_W = 4.0             # mm [assumed]
POST_X = (18.0, 52.0, 86.0)
LENGTH, WIDTH = 104.0, 42.0
POST_H = G.FACE + 1.0     # post stands 1 mm proud of the pinion
NOTCH = 1.5               # mm notch width and depth

_MIN = (Align.MIN, Align.MIN, Align.MIN)
_CMIN = (Align.CENTER, Align.CENTER, Align.MIN)


def build():
    jig = Box(LENGTH, WIDTH, PLATE, align=_MIN)
    jig += Box(LENGTH, FENCE_W, PLATE + G.FACE, align=_MIN)
    for n, (x, extra) in enumerate(zip(POST_X, EXTRA), start=1):
        jig += Pos(x, FENCE_W + G.NOMINAL_CENTRE + extra, 0) * Cylinder(G.POST_D / 2, PLATE + POST_H, align=_CMIN)
        for k in range(n):
            jig -= Pos(x + (k - (n - 1) / 2) * 2 * NOTCH, WIDTH - NOTCH / 2, 0) * Box(NOTCH, NOTCH, PLATE, align=_CMIN)
    return jig
