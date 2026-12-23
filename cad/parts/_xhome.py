"""The X home switch's bending stem and the stop post, printed in the lift tower's base (T-0379; places and sizes: mech, T-0373).
A helper, not a part: `bin_shell.base_fit("tower")` adds `stem()` and `post()`, `retriever_envelope.verify()` runs `check()`.

Every size is `lanes/mech/section_check.py` block "T-0373" (`XH_*`), read through `_rack.S`, never retyped. Frame: the bin frame
(tower base: x + 120, z + 70). The bought cart plate's left edge comes from the right (+x), presses the lever's tip, and 0.3 mm
later meets the nib, so from there it pushes the stem and not the lever; if the switch never trips the post stops the plate.

What this file decides (T-0379 judgment calls), all [assumed design value]:
  * the undersides rise at 45 degrees: the head behind the legs from z -20.9, the nib from z -15.6, the post's face from z -48;
  * the roots' 1 mm fillets are on the legs' x faces, the two that bending loads, so the groove between the legs stays open;
  * over the nib the web's edge stands back 1.6 mm, so the nib is the only thing the plate can meet;
  * the pair leaves the legs' gap under the head and goes up behind it (`WIRE_PATH`).
"""
import math
import sys
from pathlib import Path

from build123d import Axis, Box, Compound, Cylinder, Plane, Polygon, Pos, Rot, extrude

import _rack

if str(Path(__file__).resolve().parents[1]) not in sys.path:
    sys.path.append(str(Path(__file__).resolve().parents[1]))    # cad/, at the END: see bin_shell._d2f()
from bought import d2f  # noqa: E402

S = _rack.S
WEB_MARGIN = 2.0                      # mm of web past each slot's far end (mech's base_layout.py has the same 2)
HEAD_Z0 = -16.0                       # mm the head's underside across the legs' gap: "about z -16" (finding T-0373)
WEB_TOP = S.XH_CASE_Z[1] + 1.0        # 7.65: 1 mm over the case
WEB_X0 = S.XH_DATUM_X - S.XH_SLOT - S.HS_HOLE / 2 - WEB_MARGIN    # -80.995
WEB_X1 = S.XH_DATUM_X + S.XH_SLOT + S.HS_HOLE / 2 + WEB_MARGIN    # -71.395, over the nib
LEG_X = (S.XH_STEM_X - S.XH_LEG_T / 2, S.XH_STEM_X + S.XH_LEG_T / 2)   # -76.2 to -73.8
HOLES_Z = tuple(sum(S.XH_CASE_Z) / 2 + k * d2f.HOLE_PITCH / 2 for k in (1, -1))    # 3.5 and -3.0
FILLET = 1.0                          # mm at the legs' roots
POST_STEP = (-76.0, -48.0)            # x, z: under this height the post's face stands back out of the cable loop's room (mech's base_layout.py)
POST_TOP = S.CART_PLATE_Z[1] + 0.5    # -6: over the plate's top, under a driver on the lower screw
WIRE_R = 1.6                          # mm half the pair's width: two 24 AWG leads side by side [assumed]
WIRE_PATH = [(-78.2, S.XH_Y, -65.0), (-78.2, S.XH_Y, -26.0), (-83.5, S.XH_Y, -19.0), (-83.5, 181.1, -9.0), (-83.5, 181.1, 0.25), (-79.0, 181.1, 0.25)]
                                      # out of the groove's end, up between and behind the legs, round the head's back, to the lugs
M2 = {"d": 2.0, "length": 10.0, "head_d": 3.8, "head_k": 2.0, "nut_k": 1.6, "nut_e": 4.62}   # DIN 912 and 934 [verified: lanes/bom F-008, F-009, via base_layout.py; e = 4 / cos 30]
DRIVER_D = 4.0                        # mm a 1.5 mm hex driver's shaft, at most [assumed]
NUT_ROOM = 5.0                        # mm behind the web a nut on a fingertip or in a 4 mm spanner needs [assumed]


def _box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def _prism(points_xz, y0, y1):
    """A polygon in x, z drawn along y from y0 to y1."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points_xz, points_xz[1:] + points_xz[:1]))
    pts = points_xz if area > 0 else points_xz[::-1]
    return Pos(0, y1, 0) * extrude(Plane.XZ * Polygon(*pts, align=None), amount=y1 - y0)


def _cyl_y(x, z, y0, y1, d):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, y1 - y0)


def _leg(y0, y1):
    """A leg from the floor to the head, its root filleted on the faces that bend, its back leaning out at 45 degrees under the head."""
    a, b = LEG_X
    z0, r = S.FLOOR_Z, FILLET
    arc = [(r * (1 - math.sin(t)), r * (1 - math.cos(t))) for t in (math.radians(15 * k) for k in range(7))]   # out from the face, up from the floor
    left = [(a - out, z0 + up) for out, up in arc]                      # floor to face
    right = [(b + out, z0 + up) for out, up in arc[::-1]]               # face to floor
    slope = HEAD_Z0 - (a - WEB_X0)                                      # -20.795: where the back leaves the leg
    return _prism([(a - r, z0 - 0.01)] + left + [(a, slope), (WEB_X0, HEAD_Z0), (WEB_X0, HEAD_Z0 + 0.5), (b, HEAD_Z0 + 0.5)] + right + [(b + r, z0 - 0.01)], y0, y1)


def nib():
    """What the plate pushes: the web's edge beside the lever, and the 45 degrees it is printed on."""
    b, (z0, z1) = LEG_X[1], S.XH_NIB_Z
    return _prism([(b, z0 - (S.XH_NIB_X - b)), (S.XH_NIB_X, z0), (S.XH_NIB_X, z1), (b, z1)], *S.XH_WEB_Y)


def stem():
    """The two legs, the head on them, and the web with its two slots and its nib: one solid, unbent."""
    s = _leg(*S.XH_LEGS_Y[0]) + _leg(*S.XH_LEGS_Y[1])
    s += _box(WEB_X0, LEG_X[1], S.XH_LEGS_Y[0][0], S.XH_LEGS_Y[1][1], HEAD_Z0, S.XH_NIB_Z[0])
    s += _box(WEB_X0, WEB_X1, *S.XH_WEB_Y, S.XH_NIB_Z[0] - 0.01, WEB_TOP)
    s += nib()
    for z in HOLES_Z:
        for x in (S.XH_DATUM_X - S.XH_SLOT, S.XH_DATUM_X + S.XH_SLOT):
            s -= _cyl_y(x, z, S.XH_WEB_Y[0] - 0.01, S.XH_WEB_Y[1] + 0.01, S.HS_HOLE)
        s -= _box(S.XH_DATUM_X - S.XH_SLOT, S.XH_DATUM_X + S.XH_SLOT, S.XH_WEB_Y[0] - 0.01, S.XH_WEB_Y[1] + 0.01, z - S.HS_HOLE / 2, z + S.HS_HOLE / 2)
    return s


def post():
    """The stop post in front of the rail: its face where the plate's edge ends, its foot back out of the cable loop's room."""
    (fx, fz), px = POST_STEP, S.XH_POST_X
    back = fx - S.XH_POST_D
    return _prism([(back, S.FLOOR_Z - 0.01), (fx, S.FLOOR_Z - 0.01), (fx, fz), (px, fz + px - fx), (px, POST_TOP), (back, POST_TOP)], *S.XH_POST_Y)


def hardware(shift=0.0, tip=None):
    """What is fixed on the stem, `shift` mm along the slots from the nominal place: {name: solid}. The lever's tip A stands `tip` mm
    over the holes' line (at rest if not given)."""
    x = S.XH_DATUM_X + shift
    at = Pos(x - d2f.HOLE_Z, sum(S.XH_CASE_Y) / 2, sum(S.XH_CASE_Z) / 2) * Rot(0, 90, 0)      # hinge up, lever toward the cart
    out = {"switch": at * d2f.body(),
           "lever": at * Pos(*d2f.HINGE) * Rot(0, -d2f._angle(d2f.FREE_TIP if tip is None else tip), 0) * d2f.lever()}
    front, back = S.XH_CASE_Y[0], S.XH_WEB_Y[1]
    for n, z in zip(("upper", "lower"), HOLES_Z):
        out[f"{n} screw"] = _cyl_y(x, z, front - M2["head_k"], front, M2["head_d"]) + _cyl_y(x, z, front - 0.01, front + M2["length"], M2["d"] - 0.02)
        out[f"{n} nut"] = _cyl_y(x, z, back, back + M2["nut_k"], M2["nut_e"]) - _cyl_y(x, z, back - 0.01, back + M2["nut_k"] + 0.01, M2["d"])
    return out


def wires():
    """The pair from the groove's end to the lugs, as one round run with a ball at each corner."""
    from build123d import Sphere, Vector
    run = None
    for p, q in zip(WIRE_PATH, WIRE_PATH[1:]):
        d = Vector(*q) - Vector(*p)
        leg = extrude(Plane(origin=p, z_dir=d) * _circle(WIRE_R), amount=d.length)
        run = leg if run is None else run + leg
        if q != WIRE_PATH[-1]:
            run += Pos(*q) * Sphere(WIRE_R)
    return run


def _circle(r):
    from build123d import Circle
    return Circle(r)


def leaned(shape, push):
    """The head and all it carries with the nib pushed `push` mm toward the tower at the plate's lower edge (mech's load, the shortest
    arm). Past its load a cantilever is straight and turns by 1.5 push / L, about a point a third of L over its root."""
    turn = math.degrees(1.5 * push / S.xh_low)
    pivot = Axis((S.XH_STEM_X, 0, S.FLOOR_Z + S.xh_low / 3), (0, -1, 0))
    return shape.rotate(pivot, turn)
