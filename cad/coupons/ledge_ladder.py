"""B-003 coupon TC-09: a wall with graded shelves on one side and graded slopes on the other, all printed without support.

Shelves (at the back, +y): flat undersides held at the wall only, 2 to 10 mm out, shortest at the left. They settle `REACH_MM` in
`lanes/qa/overhang_scan.py`; the machine relies on 6 mm (the bases' pins and latch arm, `lanes/qa/supports.md`).
Slopes (at the front, -y): undersides that lean 40 to 70 degrees from upright, the tallest and steepest-standing at the left.
They settle `LIMIT_DEG`; the machine's sloped undersides are drawn at 45. Each reaches 8 mm out, past the present shelf limit, so
a slope that fails is not carried by being short.
"""
from build123d import Align, Box, Plane, Polygon, Pos, extrude
from math import radians, tan

SHELVES = (2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 10.0)      # mm out from the wall
SLOPES = (40.0, 45.0, 50.0, 55.0, 60.0, 65.0, 70.0)      # degrees from upright
WIDTH, GAP = 6.0, 1.5    # mm along the wall, and between neighbours [assumed: about a latch arm's width, and clear of its neighbour]
SHELF_T = 2.0            # mm, ten layers: read with calipers at the tip
SLOPE_OUT = 8.0          # mm each slope reaches out
SLOPE_TIP = 1.0          # mm upright edge at its end
WALL_T, HEIGHT = 4.0, 12.0

_MIN = (Align.MIN, Align.MIN, Align.MIN)


def build():
    pitch = WIDTH + GAP
    part = Box(len(SHELVES) * pitch - GAP, WALL_T, HEIGHT, align=_MIN)
    for i, out in enumerate(SHELVES):
        part += Pos(i * pitch, WALL_T, HEIGHT - SHELF_T) * Box(WIDTH, out, SHELF_T, align=_MIN)
    for i, deg in enumerate(SLOPES):
        foot = HEIGHT - SLOPE_TIP - SLOPE_OUT / tan(radians(deg))
        side = Polygon((0, foot), (0, HEIGHT), (-SLOPE_OUT, HEIGHT), (-SLOPE_OUT, HEIGHT - SLOPE_TIP), align=None)
        part += Pos(i * pitch, 0, 0) * extrude(Plane.YZ * side, WIDTH)
    return part
