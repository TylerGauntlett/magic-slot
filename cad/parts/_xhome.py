"""The X home switch's bending stem and the stop post, printed in the lift tower's base (T-0379; places and sizes: mech, T-0373).
A helper, not a part: `bin_shell.base_fit("tower")` adds `stem()` and `post()`, `retriever_envelope.verify()` runs `check()`.

Every size is `lanes/mech/section_check.py` block "T-0373" (`XH_*`), read through `_rack.S`, never retyped. Frame: the bin frame
(tower base: x + 120, z + 70). The bought cart plate's left edge comes from the right (+x), presses the lever's tip, and 0.3 mm
later meets the nib, so from there it pushes the stem and not the lever; if the switch never trips the post stops the plate.

What this file decides (T-0379 judgment calls), all [assumed design value]:
  * the undersides rise at 45 degrees: the head behind the legs from z -20.9, the nib from z -15.6, the post's face from z -48;
  * the roots' 1 mm fillets are on the legs' x faces, the two that bending loads, so the groove between the legs stays open;
  * over the nib the web's edge stands back 1.6 mm, so the nib is the only thing the plate can meet;
  * the screws' slots are 2.4 mm high and a 1 mm groove behind them keeps the nuts from turning, as in the wall-end switch's web;
  * the pair leaves the legs' gap under the head and goes up behind it (`WIRE_PATH`).
"""
import math
import sys
from pathlib import Path

from build123d import Axis, Box, Circle, Cylinder, Plane, Polygon, Pos, Rot, Sphere, Vector, extrude

import _rack

if str(Path(__file__).resolve().parents[1]) not in sys.path:
    sys.path.append(str(Path(__file__).resolve().parents[1]))    # cad/, at the END: see bin_shell._d2f()
from bought import d2f  # noqa: E402

S = _rack.S
SLOT_H = 2.4                          # mm the slots' height: an M2's clearance [assumed], as track_motor_mount.py M2_CLEAR
NUT_GROOVE = (1.0, 4.2)               # mm deep in the web's back, and high: an M2 nut's 4 mm flats [assumed design value], as track_motor_mount.py WE_GROOVE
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
M2 = {"d": 2.0, "length": 10.0, "head_d": 3.8, "head_k": 2.0, "nut_k": 1.6, "nut_af": 4.0}   # DIN 912 and 934 [verified: lanes/bom F-008, F-009, via base_layout.py]
DRIVER_D = 4.0                        # mm a 1.5 mm hex driver's shaft, at most [assumed]
NUT_WAY = (12.0, 5.0)                 # mm from the tower's side along the groove, and behind its floor: a nut held in tweezers goes in [assumed]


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
            s -= _cyl_y(x, z, S.XH_WEB_Y[0] - 0.01, S.XH_WEB_Y[1] + 0.01, SLOT_H)
        s -= _box(S.XH_DATUM_X - S.XH_SLOT, S.XH_DATUM_X + S.XH_SLOT, S.XH_WEB_Y[0] - 0.01, S.XH_WEB_Y[1] + 0.01, z - SLOT_H / 2, z + SLOT_H / 2)
        s -= _box(WEB_X0 - 1.0, WEB_X1 + 0.01, S.XH_WEB_Y[1] - NUT_GROOVE[0], S.XH_WEB_Y[1] + 0.01, z - NUT_GROOVE[1] / 2, z + NUT_GROOVE[1] / 2)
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
    front, back = S.XH_CASE_Y[0], S.XH_WEB_Y[1] - NUT_GROOVE[0]
    for n, z in zip(("upper", "lower"), HOLES_Z):
        out[f"{n} screw"] = _cyl_y(x, z, front - M2["head_k"], front, M2["head_d"]) + _cyl_y(x, z, front - 0.01, front + M2["length"], M2["d"] - 0.02)
        out[f"{n} nut"] = _nut(x, z, back) - _cyl_y(x, z, back - 0.01, back + M2["nut_k"] + 0.01, M2["d"])
    return out


def _nut(x, z, y0):
    """An M2 nut's hexagon with two flats level, in the groove from y0 back."""
    e = M2["nut_af"] / 2 / math.cos(math.radians(30))
    return _prism([(x + e * math.cos(math.radians(60 * k)), z + e * math.sin(math.radians(60 * k))) for k in range(6)], y0, y0 + M2["nut_k"])


def wires():
    """The pair from the groove's end to the lugs, as one round run with a ball at each corner."""
    run = None
    for p, q in zip(WIRE_PATH, WIRE_PATH[1:]):
        d = Vector(*q) - Vector(*p)
        leg = extrude(Plane(origin=p, z_dir=d) * Circle(WIRE_R), amount=d.length)
        run = leg if run is None else run + leg
        if q != WIRE_PATH[-1]:
            run += Pos(*q) * Sphere(WIRE_R)
    return run


def leaned(shape, push):
    """The head and all it carries with the nib pushed `push` mm toward the tower at the plate's lower edge (mech's load, the shortest
    arm). Past its load a cantilever is straight and turns by 1.5 push / L, about a point a third of L over its root."""
    turn = math.degrees(1.5 * push / S.xh_low)
    pivot = Axis((S.XH_STEM_X, 0, S.FLOOR_Z + S.xh_low / 3), (0, -1, 0))
    return shape.rotate(pivot, turn)


def rides(R, mast, lift=True):
    """[(name, its left edge from the mast, box)] of everything on the cart and on the lift, the mast at x = `mast`: cad's envelopes, the lift
    swept over all of its travel."""
    out = [(n, b[0], R._shift(b, mast)) for n, b in R.CART.items()]
    if lift:
        out += [(n, b[0], R._span(b, mast, mast, R.B_MIN, R.B_MAX)) for n, b in {**R.LIFT, **R.BAND_PARTS}.items()]
    return out


def check(base=None):
    """The drawn stem, switch, screws, nuts and wires against the drawn base and everything that rides, with the cart in the well and with
    its plate on the post. `base` is the tower base in its own frame. Raises AssertionError; returns the numbers for the finding."""
    import bin_shell as B
    import retriever_envelope as R
    eps, out = 1e-3, {}
    put = Pos(-B.TOWER, 0, -B.BASE_H)
    base = put * (B.build_base_fit("tower") if base is None else base)
    around = {"tower base": base, "tower segment": Pos(-B.TOWER, 0, 0) * B.build_end(B.TOWER, screen=True),
              "track rail": R.rail(B.TRACK_Y, R.TRACK_TOP - R.RAIL, 1)}
    st, po, held = stem(), post(), {**hardware(), "wires": wires()}

    # 1. The base has them as drawn here, in one piece, and everything fixed on the stem has its room at every setting of the slots.
    for n, s in (("stem", st), ("stop post", po)):
        assert B._vol(s - base) < 0.01, f"the tower base does not hold the whole {n}"
        assert B._common(s, around["track rail"]) < eps and B._common(s, around["tower segment"]) < eps, f"the {n} stands in the rail or the tower"
    assert B.XHOME[3] == S.XH_Y, "the wires' groove does not run to between the legs"
    groove = B.box(-B.TOWER + B.XHOME[0], B.XHOME_SWITCH_X + 1.5, S.XH_Y - 1.5, S.XH_Y + 1.5, S.FLOOR_Z - B.XHOME[2] + 0.01, S.FLOOR_Z + 1.0)
    assert B._common(base, groove) < eps, "a leg or its fillet covers the wires' groove"
    for shift in (-S.XH_SLOT, 0.0, S.XH_SLOT):
        for n, s in {**hardware(shift), "wires": held["wires"]}.items():
            for a, solid in around.items():
                assert B._common(s, solid) < eps, f"the {n} does not fit: it stands in the {a} with the switch {shift:+} mm along its slots"
    parts = list(held.items())
    for i, (n, s) in enumerate(parts):
        for m, t in parts[i + 1:]:
            if {n, m} not in ({"switch", "wires"}, {"switch", "lever"}):                     # soldered to its lugs; hinged on it
                assert "screw" in n + m and ("switch" in (n, m) or "nut" in n + m) or B._common(s, t) < eps, f"the {n} stands in the {m}"

    # 2. The plate, the lever and the nib. The nib is measured on the drawn base, in the band of the plate's edge.
    band = base & B.box(LEG_X[1] + 0.01, 0.0, S.XH_WEB_Y[0], S.XH_WEB_Y[1], *S.CART_PLATE_Z)
    face = band.bounding_box().max.X
    tip = S.XH_DATUM_X + d2f.OP                                                               # A as the switch trips, the stem unbent
    past = tip - face
    out["lever_past_its_trip_at_the_nib_mm"] = round(past, 3)
    assert past + S.XH_SET_TOL <= d2f.OT_MIN - 0.1 + 1e-9, f"the plate pushes the lever {past:.2f} mm past its trip before the nib takes it (at most {d2f.OT_MIN})"
    assert past - S.XH_SET_TOL >= 0.1 - 1e-9, f"the nib takes the plate {past:.2f} mm after the trip: the lever may never trip"
    stop = (base & B.box(-100.0, 0.0, *S.XH_POST_Y, *S.CART_PLATE_Z)).bounding_box().max.X
    room = tip - S.xh_pre[1] - stop - S.XH_PRINT                                               # softest stem, stiffest switch
    out["trip_to_the_stop_post_least_mm"] = round(room, 2)
    assert room >= S.xh_run[S.XH_SPEED] + 0.2, f"the post stops the plate {room:.2f} mm after the trip, before the cart has run on"

    # 3. What rides, with the cart in the well and with the plate's edge on the post, against the stem as it then leans. Whatever begins
    #    right of the plate's edge follows the plate: it must not touch, and is not asked for the passing gap.
    edge = R.CART["cart plate"][0]
    at_well, at_post = R.X_WELL, stop - edge
    near = {}
    for where, mast in (("in the well", at_well), ("on the post", at_post)):
        push = max(0.0, face - (mast + edge))
        rest = st - B.box(LEG_X[1] + 0.01, 0.0, *S.XH_WEB_Y, HEAD_Z0 - 5.0, S.XH_NIB_Z[1])      # the stem less its nib
        bent = hardware(tip=max(d2f.OP - past, min(d2f.FREE_TIP, mast + edge - S.XH_DATUM_X)))
        items = {"stem": leaned(rest, push), **{n: leaned(s, push) for n, s in bent.items() if n != "lever"}, "wires": held["wires"]}
        legs = _box(*LEG_X, S.XH_LEGS_Y[0][0], S.XH_LEGS_Y[1][1], S.FLOOR_Z, HEAD_Z0)             # as if they had not bent at all
        for r, left, bx in rides(R, mast):
            body = R.solid(bx)
            behind = left >= edge
            for n, s in {**items, "legs": legs, "stop post": po}.items():
                if n == "stop post" and behind and where == "on the post":
                    continue                                                                  # the plate's edge is what the post meets
                assert B._common(body, s) < eps, f"the {r} hits the {n} with the cart {where}"
                gap = body.distance_to(s)
                floor = 0.3 if behind else S.GAP
                assert gap >= floor - 1e-6, f"the {r} passes the {n} by {gap:.2f} mm with the cart {where}"
                if gap < near.get((where, n), (9e9,))[0]:
                    near[(where, n)] = (round(gap, 2), r)
    # The nib leans just ahead of the rear wheels, which follow the plate's edge: their box (32.5 a side) and the wheels themselves (mech's 31.95).
    for where, mast in (("in the well", at_well), ("on the post", at_post)):
        tip_ = leaned(nib(), max(0.0, face - (mast + edge)))
        b = R._shift(R.CART["track wheels, rear"], mast)
        gaps = [round(R.solid((mast - half, *b[1:])).distance_to(tip_), 2) for half in (-R.CART["track wheels, rear"][0], S.xh_wheel)]
        assert B._common(R.solid(b), tip_) < eps and gaps[1] >= 0.3, f"the rear wheels pass the nib by {gaps[1]} mm with the cart {where}"
        out[f"rear_wheels_to_the_nib_{where.replace(' ', '_')}_mm"] = {"their box": gaps[0], "the wheels": gaps[1]}
    out["nearest_that_rides"] = {f"{n}, cart {w}": v for (w, n), v in near.items()}
    plate = R.solid(R._shift(R.CART["cart plate"], at_post))
    assert B._common(Pos(-0.05, 0, 0) * plate, po) > eps and B._common(plate, po) < eps, "the plate's edge does not meet the post"

    bare = base - st - po
    for r, _, bx in rides(R, at_post, lift=False):
        if "wheels" not in r:                                                                 # they run on the rail, over the saddles
            assert B._common(R.solid(bx), bare) < eps, f"the {r} hits the tower base before the post stops the plate"

    # 4. A driver from the front and a nut from the tower's side reach both screws, the cart in the well, at both ends of the slots.
    fixed = {**around, **{r: R.solid(bx) for r, _, bx in rides(R, at_well, lift=False)}}
    for shift in (-S.XH_SLOT, S.XH_SLOT):
        x, mine = S.XH_DATUM_X + shift, hardware(shift)
        for z in HOLES_Z:
            driver = _cyl_y(x, z, 60.0, S.XH_CASE_Y[0] - M2["head_k"], DRIVER_D)
            y0 = S.XH_WEB_Y[1] - NUT_GROOVE[0]
            way = B.box(WEB_X0 - NUT_WAY[0], x, y0 + 0.01, y0 + M2["nut_k"], z - M2["nut_af"] / 2, z + M2["nut_af"] / 2)
            way += B.box(WEB_X0 - NUT_WAY[0], x, S.XH_WEB_Y[1] + 0.01, y0 + NUT_WAY[1], z - M2["nut_af"] / 2, z + M2["nut_af"] / 2)
            for what, tool in (("driver", driver), ("nut", way)):
                for n, s in {**fixed, "wires": held["wires"], "lever": mine["lever"]}.items():
                    assert B._common(tool, s) < eps, f"no way for the {what} to the screw at z {z:g}: the {n} is there"
    out["screw_past_its_nut_mm"] = round(S.XH_CASE_Y[0] + M2["length"] - (S.XH_WEB_Y[1] - NUT_GROOVE[0] + M2["nut_k"]), 2)
    assert out["screw_past_its_nut_mm"] >= 0.4, "the screw does not go through its nut"
    return out


if __name__ == "__main__":
    for key, value in check().items():
        print(f"{key}: {value}")
