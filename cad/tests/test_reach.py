"""Envelopes that ride together are compared against each other's drawn parts (T-0202, from T-0168's review).

retriever_envelope.verify() sweeps each group of envelopes against the machine, and beam_root.check() keeps the drawn
reach inside its envelopes, but neither compares two things that move together: the root block with the lift plate it
hooks over, or the lift plate (riding the lift) with the cart plate (riding the track) when the lift is at its lowest.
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
        if name == "beam root block":
            continue
        assert _common(blk, R.solid(bx)) < EPS, f"the root block enters the {name}"


def test_the_check_bites_when_the_saddle_drops_into_the_plate(monkeypatch):
    monkeypatch.setattr(beam_root, "PLATE_TOP", R.PLATE_TOP - 1.0)       # the hook's underside 1 mm into the plate
    assert _common(beam_root.root_block(), R.solid(R.LIFT["lift plate"])) > EPS


# What rides the lift meets what rides the cart at the lowest pick (b = B_MIN = 41.8): the lift plate (65 mm, top at b - 10)
# reaches z -33.2 and its wheels z -16.2, down through the cart plate's envelope (z -8 to -2, y 133 to 239) and into the
# drop bracket's (y 196 to 239, under the cart plate). Found by T-0168, given to mech as T-0203; ADR-0016 Amendment 3 C6
# cuts the cart plate to y 208 and bridges it to a mast socket (cad's T-0248). Each pair is a strict xfail: when a
# redesign clears it, the test turns red and that run deletes its line here.
KNOWN = [("lift plate", "cart plate"), ("lift plate", "drop bracket"),
         ("lift wheels, left", "cart plate"), ("lift wheels, left", "drop bracket"),
         ("lift wheels, right", "cart plate"), ("lift wheels, right", "drop bracket")]
BY_DESIGN = {("lift nut arm", "lift screw")}                              # the nut runs on the screw


def _lift_vs_cart(lift_name, cart_name):
    return _common(R.solid(_lifted(R.LIFT[lift_name], R.B_MIN)), R.solid(R.CART[cart_name]))


def test_the_lifted_parts_clear_the_cart_at_the_lowest_pick():
    """Every other pair: the drawn root block and each lift envelope against each cart envelope, at the lowest pick."""
    blk = beam_root.in_place(0.0, R.B_MIN, R.HEAD_Y[1])["beam_root"]
    for cn, cb in R.CART.items():
        assert _common(blk, R.solid(cb)) < EPS, f"the drawn root block enters the {cn} at the lowest pick"
        for ln in R.LIFT:
            if (ln, cn) in KNOWN or (ln, cn) in BY_DESIGN:
                continue
            assert _lift_vs_cart(ln, cn) < EPS, f"the {ln} enters the {cn} at the lowest pick"


@pytest.mark.parametrize("pair", KNOWN, ids=[f"{a} x {b}" for a, b in KNOWN])
@pytest.mark.xfail(strict=True, reason="known interference at the lowest pick, mech's T-0203 / ADR-0016 C6, drawn by T-0248")
def test_the_known_interferences_at_the_lowest_pick(pair):
    assert _lift_vs_cart(*pair) < EPS
