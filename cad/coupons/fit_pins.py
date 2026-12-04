"""B-003 coupon TC-04: the gauges that go into fit_plate. One handle carrying three test features:

  - a 5.00 mm pin printed standing up (round in the XY plane)
  - a 5.00 mm pin printed lying down, with a FLAT mm flat on the plate so it prints without support
  - a 4.00 mm tongue printed standing up
"""
from build123d import Align, Box, Cone, Cylinder, Pos, Rot

PIN_D = 5.0        # mm, both pins
PIN_LEN = 12.0     # mm of pin beyond the handle
TONGUE_T, TONGUE_W, TONGUE_H = 4.0, 8.0, 10.0
HANDLE = (44.0, 10.0, 5.0)
FLAT = 0.4         # mm removed from the lying pin where it meets the plate [assumed]
TIP = 0.5          # mm chamfer on pin tips

_MIN = (Align.MIN, Align.MIN, Align.MIN)
_CMIN = (Align.CENTER, Align.CENTER, Align.MIN)


def _pin(length):
    """Pin along +Z from Z = 0 with a chamfered tip."""
    r = PIN_D / 2
    return Cylinder(r, length - TIP, align=_CMIN) + Pos(0, 0, length - TIP) * Cone(r, r - TIP, TIP, align=_CMIN)


def build():
    hx, hy, hz = HANDLE
    part = Box(hx, hy, hz, align=_MIN)
    part += Pos(5, hy / 2, 0) * _pin(hz + PIN_LEN)
    part += Pos(hx / 2, hy / 2, hz) * Box(TONGUE_W, TONGUE_T, TONGUE_H, align=_CMIN)
    lying = Pos(hx - 1, hy / 2, PIN_D / 2 - FLAT) * Rot(0, 90, 0) * _pin(PIN_LEN + 1)
    part += lying & Box(hx + PIN_LEN, hy, hz, align=_MIN)
    return part
