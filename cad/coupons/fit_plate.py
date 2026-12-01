"""B-003 coupon TC-03: graded holes and slots, to find the clearance a pin, a tongue and a screw need.

Every row grows from the marked end (the corner that is cut off) in steps of STEP. Rows, from the front:
  1. six vertical holes for a 5 mm pin (also M5 screws, used on V-slot rail)
  2. six vertical holes for an M3 screw
  3. six slots for a 4 mm tongue
  4. on the rear wall, six horizontal holes for a 5 mm pin: blocks join sideways, so their pin holes print like this
On the face that prints on the bed, vertical holes have a 0.5 mm chamfer and slots a 0.5 mm wide, one-layer-deep
relief, so first-layer squash ("elephant foot") does not decide the result. Later parts should copy this.
"""
from build123d import Align, Box, Cone, Cylinder, Pos, Rot, chamfer, Axis

N = 6
STEP = 0.1                 # mm increase per position [assumed] resolution
PIN_D0 = 5.0               # mm first pin hole; last is 5.5
SCREW_D0 = 3.0             # mm first M3 hole; last is 3.5
SLOT_W0, SLOT_L = 4.0, 10.0  # mm first slot width; last is 4.5
X0, PITCH = 8.0, 10.0      # mm first centre and spacing along X
PLATE_T = 3.0              # mm [assumed]
WALL_T, WALL_H = 4.0, 10.0 # mm rear wall thickness and height above the plate [assumed]
ROW_Y = (7.0, 17.0, 28.0)  # mm centre line of rows 1 to 3
LENGTH = 2 * X0 + (N - 1) * PITCH
WIDTH = 35.0 + WALL_T
CHAMFER = 0.5              # mm relief around each opening on the bed face
MARK = 4.0                 # mm cut off the marked corner

_MIN = (Align.MIN, Align.MIN, Align.MIN)
_CMIN = (Align.CENTER, Align.CENTER, Align.MIN)


def _hole(d):
    return Cylinder(d / 2, PLATE_T, align=_CMIN) + Cone(d / 2 + CHAMFER, d / 2, CHAMFER, align=_CMIN)


def build():
    part = Box(LENGTH, WIDTH, PLATE_T, align=_MIN)
    part += Pos(0, WIDTH - WALL_T, 0) * Box(LENGTH, WALL_T, PLATE_T + WALL_H, align=_MIN)
    corner = part.edges().filter_by(Axis.Z).sort_by(lambda e: e.center().X + e.center().Y)[0]
    part = chamfer(corner, MARK)
    for i in range(N):
        x, grow = X0 + i * PITCH, i * STEP
        part -= Pos(x, ROW_Y[0], 0) * _hole(PIN_D0 + grow)
        part -= Pos(x, ROW_Y[1], 0) * _hole(SCREW_D0 + grow)
        w = SLOT_W0 + grow
        part -= Pos(x, ROW_Y[2], 0) * Box(w, SLOT_L, PLATE_T, align=_CMIN)
        part -= Pos(x, ROW_Y[2], 0) * Box(w + 2 * CHAMFER, SLOT_L + 2 * CHAMFER, 0.2, align=_CMIN)
        part -= Pos(x, WIDTH - WALL_T / 2, PLATE_T + WALL_H / 2) * Rot(90, 0, 0) * Cylinder((PIN_D0 + grow) / 2, WALL_T)
    return part
