"""B-003 coupon TC-01: an L with 100 mm arms along X and Y and a 20 mm tower, to measure print scale per axis.

ADR-0003 quotes owner reports of about 0.4 % size error on the A1, unconfirmed. This part measures it.
The tower stands on the corner that sits at the plate's X = 0, Y = 0 side as modelled, so the arms can be told apart:
the arm with one notch in its end runs along X, the arm with two runs along Y.
"""
from build123d import Align, Box, Pos

ARM = 100.0      # mm outside length of each arm; 0.4 % of this is 0.4 mm, easy to read on calipers
ARM_W = 8.0      # mm arm width, a second, short length to measure
ARM_H = 3.0      # mm; measure with the caliper jaws on the upper half, above the first layers
TOWER_H = 20.0   # mm total height at the corner, for Z scale
NOTCH = 1.5      # mm

_MIN = (Align.MIN, Align.MIN, Align.MIN)


def build():
    part = Box(ARM, ARM_W, ARM_H, align=_MIN) + Box(ARM_W, ARM, ARM_H, align=_MIN)
    part += Box(ARM_W, ARM_W, TOWER_H, align=_MIN)
    # Notches in the top face near the arm ends, clear of the end faces the calipers touch.
    part -= Pos(ARM - 8, ARM_W / 2 - NOTCH / 2, ARM_H - 1) * Box(NOTCH, NOTCH, 1, align=_MIN)
    for dy in (8, 12):
        part -= Pos(ARM_W / 2 - NOTCH / 2, ARM - dy, ARM_H - 1) * Box(NOTCH, NOTCH, 1, align=_MIN)
    return part
