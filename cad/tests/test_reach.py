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
            continue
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


def test_the_block_meets_holes_the_plate_has():
    """beam_root.check() puts the M4s through the plate's own holes; 1 mm off them it must fail."""
    off = [(x + 1.0, z) for x, z in beam_root.LIP_BOLTS]
    plate = R.lift_plate()
    for good, moved in zip(beam_root.LIP_BOLTS, off):
        assert _common(beam_root.along_y(*good, 4.0, 210.0, 222.0), plate) < EPS < _common(beam_root.along_y(*moved, 4.0, 210.0, 222.0), plate)


def test_the_check_bites_when_the_saddle_drops_into_the_plate(monkeypatch):
    monkeypatch.setattr(beam_root, "PLATE_TOP", R.PLATE_TOP - 1.0)       # the hook's underside 1 mm into the plate
    assert _common(beam_root.root_block(), R.solid(R.LIFT["lift plate"])) > EPS


# What rides the lift against what rides the cart at the lowest pick (b = B_MIN = 41.8). Until T-0248 the cart plate's
# envelope ran to the mast's back (y 239) and a drop bracket filled the trough under it: the lift plate (top at b - 10,
# down to z -33.2) and its wheels went through both, six interferences held here as strict xfails (T-0202). ADR-0016
# Amendment 3 C6 and C7 (mech, T-0203, T-0246, T-0336) end the bought plate at y 197.75 and bridge it to the mast's socket in a
# foot under the lift's lowest reach (parts/cart_bridge.py), so every pair now clears.
BY_DESIGN = {("lift nut arm", "lift screw")}                              # the nut runs on the screw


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
            assert _common(ds, R.solid(cb)) < EPS, f"the drawn {dn} enters the {cn} at the lowest pick"


def too_near(cart=None):
    """(lift envelope, cart envelope, mm) for every pair closer than the passing gap at the lowest pick: the cart's plate, its
    screws' heads and the bridge's pieces."""
    cart = R.CART if cart is None else cart
    near = []
    for ln, lb in R.LIFT.items():
        ls = R.solid(_lifted(lb, R.B_MIN))
        for cn, cb in cart.items():
            if cn.startswith("cart "):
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
