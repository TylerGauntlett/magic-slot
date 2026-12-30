"""Envelopes that ride together are compared against each other's drawn parts (T-0202, from T-0168's review; T-0248).

retriever_envelope.verify() sweeps each group of envelopes against the machine, and beam_root.check() keeps the drawn
reach inside its envelopes, but neither compares two things that move together: the root block with the lift plate it
hooks over, or what rides the lift with what rides the cart when the lift is at its lowest pick.
"""
import sys
from pathlib import Path

import pytest

CAD = Path(__file__).resolve().parents[1]
for p in (CAD, CAD / "parts"):
    sys.path.insert(0, str(p))
import beam_root  # noqa: E402
import retriever_envelope as R  # noqa: E402

EPS = 0.01


def _common(a, b):
    return R.B._common(a, b)


def _lifted(bx, b):
    return (bx[0], bx[1], bx[2], bx[3], bx[4] + b, bx[5] + b)


def test_the_root_block_only_touches_the_lift_plate():
    """The drawn root block against every lift envelope but its own: it hooks over the plate's top edge and bolts to its
    face, so it may touch the plate but not enter it. Lift-relative, so one lift height stands for all."""
    blk = beam_root.root_block()
    for name, bx in R.LIFT.items():
        if name.startswith("beam root block"):
            continue                                                      # its own boxes, the nut arm's included
        assert _common(blk, R.solid(bx)) < EPS, f"the root block enters the {name}"


def test_the_reach_motor_mount_passes_the_lift_plates_corner(monkeypatch):
    """T-0338: the bought plate is 65.5 mm wide, 0.25 a side more than the mount was drawn beside, and shares its height."""
    import reach_motor_mount as RM
    plate = R.solid(R.LIFT["lift plate"])
    assert _common(RM.mount(), plate) < EPS
    monkeypatch.setattr(R.S, "MOUNT_NOTCH", (R.S.MOUNT_LAP[1], *R.S.MOUNT_NOTCH[1:]))          # no notch
    assert _common(RM.mount(), plate) > EPS


def test_the_lips_m4_heads_can_be_brought_in():
    """T-0338: the heads stand 1.05 mm higher than the underside of the block's body, so each needs its groove."""
    blk = beam_root.root_block()
    for x, z in beam_root.LIP_BOLTS:
        way = beam_root.lip_head_way(x, z)
        assert _common(blk, way) < EPS
        flat = blk + R.B.box(max(x - 4.0, beam_root.ROOT_X[0]), x + 4.0, beam_root.ROOT_Y_FRONT, beam_root.LIP[2], beam_root.ROOT_Z0, beam_root.ROOT_Z0 + 2.0)
        assert _common(flat, way) > EPS


def _there(blk, x, y, z):
    """Is there print at this point (a 0.1 mm cube of it)?"""
    return _common(blk, R.B.box(x - 0.05, x + 0.05, y - 0.05, y + 0.05, z - 0.05, z + 0.05)) > 5e-4


def test_the_nut_arm_is_drawn_as_c8_says():
    """ADR-0016 Amendment 3 C8 "The arm" (T-0357, T-0374), figure by figure, typed here on purpose and probed 0.15 mm either side of each
    face: section_check.py's na_section() computes the stress on these outlines."""
    blk, d = beam_root.root_block(), 0.15
    faces = [((-66.65, 217.5 - 8.5, -20.0), (1, 0, 0)), ((-60.0, 206.5, -20.0), (0, 1, 0)), ((-60.0, 228.5, -20.0), (0, -1, 0)),   # the arm's end, front, back
             ((-64.5, 209.0, -28.0), (0, 0, 1)), ((-64.5, 209.0, -18.0), (0, 0, -1)),                                           # its underside and top
             ((-42.0, 212.0, -30.0), (0, 0, 1)), ((-43.5, 212.0, -29.0), (1, 0, 0)),                                          # the neck's underside, and the step
             ((-41.75, 201.25, -20.0), (0.7071, 0.7071, 0)), ((-43.65, 223.0, -20.0), (-0.7071, -0.7071, 0)),                 # the 45 degree slopes
             ((-34.0, 196.0, -20.0), (0, 1, 0)), ((-33.0, 216.0, -20.0), (-1, 0, 0)), ((-35.0, 217.5, -20.0), (0, -1, 0)),    # beside the plate
             ((-30.0, 205.0, -10.0), (0, 0, -1)), ((-30.0, 205.0, -30.0), (0, 0, 1)), ((-36.75, 205.0, -14.0), (0.7071, 0, -0.7071))]     # the root, the gusset
    for at, inward in faces:
        inside, outside = [[p + s * d * v for p, v in zip(at, inward)] for s in (1, -1)]
        assert _there(blk, *inside) and not _there(blk, *outside), f"the face at {at} is not where C8 has it"
    assert max(blk.bounding_box().size) < 250.0 and len(blk.solids()) == 1
    # the nut's hole 10.6, its four 3.4 mm holes on 16 mm at 45 degrees, counterbores 6.2 x 3.5 from below
    for r, there in ((5.15, False), (5.45, True)):
        assert _there(blk, -55.65, 217.5 - r, -20.0) == there
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = -55.65 + sx * 5.657, 217.5 + sy * 5.657
            assert not _there(blk, x, y, -20.0) and _there(blk, x + sx * 1.9, y, -20.0) and not _there(blk, x + sx * 2.9, y, -24.65)
            assert _there(blk, x + sx * 2.9, y, -24.35) and _there(blk, x + sx * 3.3, y, -26.0)


def test_the_nut_arm_and_the_section_check_use_the_same_outline():
    """section_check.py's stresses stand on na_span() and its Z figures: the drawn arm's section at each cut has that area."""
    blk = beam_root.root_block()
    for x in (-46.5, -45.0, -42.0, -37.0):                                   # clear of the nut's screws, which na_section() counts apart
        y0, y1 = R.S.na_span(x)
        z0, z1 = R.S.ARM_Z if x <= R.S.NA_STEP_X else R.S.NA_NECK_Z
        got = _common(blk, R.B.box(x - 0.005, x + 0.005, 190.0, 235.0, z0 - 5.0, z1)) / 0.01
        assert got == pytest.approx((y1 - y0) * (z1 - z0), rel=0.002), x


@pytest.mark.parametrize("name, value, says", [
    ("NUT_HOLE_D", 10.0, "enters its arm"),                      # tighter than the barrel
    ("NUT_CB", (6.2, 4.5), "nut screw"),                         # the heads sit too deep: the tips pass the flange
])
def test_the_nut_arms_check_bites(monkeypatch, name, value, says):
    monkeypatch.setattr(beam_root, name, value)
    with pytest.raises(AssertionError, match=says):
        beam_root.check()


def test_the_shaft_and_the_lift_screw_meet_inside_the_coupler():
    """C8 (T-0374): the coupler a card over the motor's ring, z -13.7 to 11.3; the shaft cut to 15.5 and the 175 mm screw standing on it."""
    assert R.CART["coupler"][4:] == pytest.approx((-13.7, 11.3))
    assert R.CART["lift screw"][4:] == pytest.approx((-0.5, 174.5))
    import assembly
    manifest, solids = assembly.build()
    at = {i["id"]: i for i in manifest["instances"]}
    shaft, screw = (manifest["parts"][at[n]["part"]]["bbox_mm"] for n in ("lift_motor_shaft", "lift_screw"))
    top = at["lift_motor_shaft"]["position_mm"][2] + shaft[1][2]
    assert (top, at["lift_screw"]["position_mm"][2] + screw[0][2]) == pytest.approx((-0.5, -0.5))
    assert "lift_nut_arm" not in manifest["parts"]
    assert [i["part"] for i in manifest["instances"]].count("root_washer") == 2


def test_the_block_meets_holes_the_plate_has():
    """beam_root.check() puts the M4s through the plate's own holes; 1 mm off them it must fail."""
    off = [(x + 1.0, z) for x, z in beam_root.LIP_BOLTS]
    plate = R.lift_plate()
    for good, moved in zip(beam_root.LIP_BOLTS, off):
        assert _common(beam_root.along_y(*good, 4.0, 210.0, 222.0), plate) < EPS < _common(beam_root.along_y(*moved, 4.0, 210.0, 222.0), plate)


def test_what_lies_on_the_plates_two_middle_row_holes():
    """The two 5.1 mm holes 10 mm either side of the bought plate's centre (T-0539) are open in both plates. On the lift nothing printed
    lies over them; on the cart the bridge's stem covers the edge of the rear one, by the area section_check.py takes out of its seat."""
    import cart_bridge
    from build123d import Cylinder, Pos
    assert sorted(d for _, _, d in R.plate_holes()) == [R.S.KP_HOLE] * 12 + [R.S.KP_ECC] * 3
    lift, cart, block = R.lift_plate(), R.cart_plate(), beam_root.root_block()
    zc, r = R.PLATE_TOP - R.LIFT_SIDE / 2, R.S.KP_HOLE / 2
    on_cart = [Pos(0, R.TRACK_Y + dy, sum(R.CART_Z) / 2) * Cylinder(r - 0.01, 3.0) for dy in (-R.MID_HOLE_X, R.MID_HOLE_X)]
    for x, bore in zip((-R.MID_HOLE_X, R.MID_HOLE_X), on_cart):
        assert _common(beam_root.along_y(x, zc, 2 * r - 0.02, *R.PLATE_Y), lift) < EPS and _common(bore, cart) < EPS
        assert block.distance_to(beam_root.along_y(x, zc, 2 * r, *R.PLATE_Y)) >= 2.5
    up = Pos(0, 0, 0.05) * cart_bridge.bridge()
    front, rear = (_common(up, bore) / 0.05 for bore in on_cart)
    assert front < EPS and 2 * R.S.GR_X * R.S.seat_y - rear == pytest.approx(R.S.seat_mm2, abs=0.05)


def test_the_check_bites_when_the_saddle_drops_into_the_plate(monkeypatch):
    monkeypatch.setattr(beam_root, "PLATE_TOP", R.PLATE_TOP - 1.0)       # the hook's underside 1 mm into the plate
    assert _common(beam_root.root_block(), R.solid(R.LIFT["lift plate"])) > EPS


# What rides the lift against what rides the cart at the lowest pick (b = B_MIN = 41.8). Until T-0248 the cart plate's
# envelope ran to the mast's back (y 239) and a drop bracket filled the trough under it: the lift plate (top at b - 10,
# down to z -33.2) and its wheels went through both, six interferences held here as strict xfails (T-0202). ADR-0016
# Amendment 3 C6 and C7 (mech, T-0203, T-0246, T-0336) end the bought plate at y 197.75 and bridge it to the mast's socket in a
# foot under the lift's lowest reach (parts/cart_bridge.py), so every pair now clears.
BY_DESIGN = {("beam root block, arm", "lift screw")}                      # the box round the nut: the drawn arm has the nut's hole there (T-0365)


def interferences(cart=None, b=None):
    """(lift envelope, cart envelope, mm3) for every pair that shares volume at lift position b (default the lowest pick)."""
    cart = R.CART if cart is None else cart
    b = R.B_MIN if b is None else b
    out = []
    for ln, lb in R.LIFT.items():
        ls = R.solid(_lifted(lb, b))
        for cn, cb in cart.items():
            if (ln, cn) in BY_DESIGN:
                continue
            v = _common(ls, R.solid(cb))
            if v >= EPS:
                out.append((ln, cn, round(v, 1)))
    return out


def test_the_lift_clears_the_cart_at_the_lowest_pick():
    """Every lift envelope and the drawn root block and reach motor mount against every cart envelope, at the lowest pick."""
    assert interferences() == []
    import reach_motor_mount
    drawn = {"root block": beam_root.in_place(0.0, R.B_MIN, R.HEAD_Y[1])["beam_root"],
             "reach motor mount": reach_motor_mount.in_place(0.0, R.B_MIN)["reach_motor_mount"]}
    for dn, ds in drawn.items():
        for cn, cb in R.CART.items():
            there = R.solid(cb)
            if cn == "lift screw":                                         # round, as bought: its box's corners reach past the nut's hole
                there = there & (beam_root.Pos(R.SCREW_X, R.S.LM_AXIS[1], cb[4]) * beam_root.Cylinder(R.SCREW_D / 2, cb[5] - cb[4], align=beam_root._C))
            assert _common(ds, there) < EPS, f"the drawn {dn} enters the {cn} at the lowest pick"


def too_near(cart=None):
    """(lift envelope, cart envelope, mm) for every pair closer than the passing gap at the lowest pick: the cart's plate, its
    screws' heads, the bridge's pieces, and since T-0406 the cable loops with what holds them on the cart."""
    cart = R.CART if cart is None else cart
    near = []
    for ln, lb in R.LIFT.items():
        ls = R.solid(_lifted(lb, R.B_MIN))
        for cn, cb in cart.items():
            if cn.startswith(("cart ", "loop arm", "mast loop foot", "mast umbilical", "wall-end web, post")):
                d = ls.distance_to(R.solid(cb))
                if d < R.GAP - 0.01:
                    near.append((ln, cn, round(d, 2)))
    return near


def test_the_cart_keeps_the_passing_gap_to_the_lift_at_the_lowest_pick():
    """Touching is not enough where they pass: the plate and the bridge's pieces keep 2 mm to every lift envelope (C6 item 3,
    C7 item 3), but for the gaps R.ACCEPTED_GAPS names, exactly as it says. None is open (T-0319)."""
    assert R.OPEN_GAPS == {}
    assert {(ln, cn): mm for ln, cn, mm in too_near()} == pytest.approx({**R.OPEN_GAPS, **R.ACCEPTED_GAPS}, abs=0.02)


def test_the_check_finds_the_old_cart_plate():
    """The geometry before C6: the cart plate's envelope to the mast's back (y 239). The lift plate and both wheel boxes
    go through it at the lowest pick, and the check above must say so (T-0248 acceptance criterion 2)."""
    old = dict(R.CART)
    bx = old["cart plate"]
    old["cart plate"] = (bx[0], bx[1], bx[2], R.MAST_Y + R.RAIL / 2, bx[4], bx[5])
    found = {(ln, cn) for ln, cn, _ in interferences(old)}
    assert {("lift plate", "cart plate"), ("lift wheels, left", "cart plate"), ("lift wheels, right", "cart plate")} <= found


def test_the_gap_check_finds_a_web_one_mm_too_far_back():
    """A web reaching to y 209 (1 mm behind C6's 208) does not touch the root block's lip (210), but the gap check must find it."""
    moved = dict(R.CART)
    bx = moved["cart bridge, web"]
    moved["cart bridge, web"] = (bx[0], bx[1], bx[2], bx[3] + 1.0, bx[4], bx[5])
    assert interferences(moved) == []
    assert ("beam root block, lip", "cart bridge, web", 1.0) in too_near(moved)


def test_the_carts_sweep_runs_from_homing_to_the_hard_stop():
    """Every cart envelope is swept over x -40 to 619.5, not from the well to the last column (T-0319)."""
    assert (R.X_HOME, R.X_STOP) == pytest.approx((-40.0, 619.5))
    spans = {n: bx for n, where, bx in R.sweeps(card=False) if where == R.CART_WHERE}
    assert set(spans) == set(R.CART)
    for n, bx in R.CART.items():
        assert (spans[n][0] - bx[0], spans[n][1] - bx[1]) == pytest.approx((-40.0, 619.5)), n


@pytest.mark.parametrize("name, value, says", [
    ("GR_X", 8.5, "rear wheel"),                      # the old tongue's width, between wheels at x +-20
    ("GR_NUT_TOP", -24.0, "through its nut"),         # the nut seated too low for an M5 x 20
])
def test_the_bridges_check_bites(monkeypatch, name, value, says):
    import cart_bridge
    monkeypatch.setattr(cart_bridge.S, name, value)
    if name == "GR_X":
        for k in ("stem", "haunch"):
            monkeypatch.setitem(cart_bridge.ENV, k, (-value, value, *cart_bridge.ENV[k][2:]))
    with pytest.raises(AssertionError, match=says):
        cart_bridge.check()


def test_a_notch_over_the_inner_motor_screw_is_found(monkeypatch):
    """The bridge as T-0248 drew it: four screws and a notch over both front ones. The rib must be whole up to the web (C7 item 3)."""
    import cart_bridge
    monkeypatch.setattr(cart_bridge, "LM_SCREWS", [(-1, -1), (-1, 1), (1, -1), (1, 1)])
    with pytest.raises(AssertionError, match="the rib is cut"):
        cart_bridge.check()
