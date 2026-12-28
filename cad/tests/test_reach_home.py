"""The reach's home switch (T-0417): pressed with the head home and only there, never past its overtravel, met by nothing else.
Each test spoils one drawn thing and expects `beam_root.y_home_check()` to name it."""
import sys
from pathlib import Path

import pytest
from build123d import Polygon, Plane, Pos, extrude

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "parts"))
import beam_root as BR   # noqa: E402
import pick_head as PH   # noqa: E402

S, B, R = BR.S, BR.B, BR.R


@pytest.fixture(scope="module")
def block():
    return BR.root_block()


@pytest.fixture(scope="module")
def plate():
    return PH.mount()


def head_of(solid, dx=0.0, dy=0.0):
    return lambda cup_y: Pos(dx, cup_y + dy, -PH.HEAD_DROP) * solid


def test_as_drawn(block, plate):
    out = BR.y_home_check(seat=block, head=head_of(plate))
    assert out["y_home_case_xyz_mm"][2:] == pytest.approx([*S.YH_CASE_Y, *S.YH_CASE_Z], abs=0.01)
    assert out["y_home_stop_on_mm2"] >= 7.0


def test_a_plate_without_its_striker_does_not_press_it(block, plate):
    bare = plate - BR.box(-20.0, -13.0, 11.0, 19.6, PH.HEAD_DROP, PH.HEAD_DROP + 3.0)
    with pytest.raises(AssertionError, match="not pressed with the head home"):
        BR.y_home_check(seat=block, head=head_of(bare))


@pytest.mark.parametrize("dy, says", [(-0.3, "not pressed with the head home"), (0.3, "trips before the head is home")])
def test_a_striker_out_of_place_along_the_reach_is_seen(block, plate, dy, says):
    with pytest.raises(AssertionError, match=says):
        BR.y_home_check(seat=block, head=head_of(plate, dy=dy))


def test_a_flat_that_stands_too_far_out_presses_it_past_its_overtravel(block, plate):
    k = 0.4                                                               # the ramp goes on 0.4 mm before the flat
    pts = [(S.YH_ST_FLAT_X - k, S.YH_ST_FRONT), (S.YH_ST_FLAT_X - k, S.YH_ST_FLAT_Y - k), (S.YH_ST_LOW_X, S.YH_ST_BACK), (S.YH_ST_INNER, S.YH_ST_FRONT)]
    far = plate + extrude(Plane.XY.offset(PH.STRIKER_Z[0]) * Polygon(*pts, align=None), S.YH_ST_Z[1], dir=(0, 0, 1))
    with pytest.raises(AssertionError, match="past its overtravel"):
        BR.y_home_check(seat=block, head=head_of(far))


def test_a_striker_as_high_as_the_case_meets_it(block, plate):
    tall = plate + Pos(0, 0, 1.0) * PH.striker()
    with pytest.raises(AssertionError, match="case or screws"):
        BR.y_home_check(seat=block, head=head_of(tall))


def test_a_switch_set_lower_meets_the_plate(block, plate):
    low = lambda dx=0.0, tip=0.0: tuple(Pos(0, 0, -1.0) * v for v in BR.y_home_switch(dx, tip))   # noqa: E731
    with pytest.raises(AssertionError):
        BR.y_home_check(seat=block, head=head_of(plate), switch=low)


def test_without_the_nose_there_is_no_hard_stop(block, plate):
    cut = block - BR.box(1.9, 6.0, S.YH_NOSE_Y - 0.1, BR.ROOT_Y0, 0.0, 8.4)
    with pytest.raises(AssertionError, match="hard stop"):
        BR.y_home_check(seat=cut, head=head_of(plate))


def test_the_zero_does_not_move_when_the_belt_is_tightened(block):
    """The switch, its seat and the stop are on the block; only the beam and what is fixed to it slide (C9 item 2)."""
    body, _ = BR.y_home_switch()
    assert BR.B._common(Pos(0, 0.05, 0) * body, block) > 0.0
    for back in (0.0, BR.BEAM_BACK):
        assert BR.B._common(body, Pos(0, back, 0) * BR.flat()) == pytest.approx(0.0, abs=1e-6)


# --- what lies beside the ear, and what a ruler finds there (T-0456, from T-0419 and T-0442) ------------------------------
WIRE = 1.51                                             # mm the switch wire's outside [verified: register S-068, lanes/elec/scripts/chain_fill.py]


def _wire(*points, d=WIRE):
    """A round wire along a polyline, a ball at each corner."""
    from build123d import Cylinder, Plane, Sphere, Vector
    out = None
    for a, b in zip(points, points[1:]):
        v = Vector(*b) - Vector(*a)
        leg = Plane((Vector(*a) + Vector(*b)) * 0.5, z_dir=v) * Cylinder(d / 2, v.length) + Pos(*b) * Sphere(d / 2)
        out = leg if out is None else out + leg
    return out


def _front_wire(z, y=BR.S.ROOT_Y0 + 0.5 - WIRE / 2 - 0.01):
    """The lift switch's front wire, its middle at height z over the block's underside: along the ear's foot, across in front of the ear at y, up beside the
    reach switch's foot and back over the cradle's floor to the front lug."""
    x_out, x_in, z_in = BR.HS_EAR_X[0] - WIRE / 2 - 0.01, BR.YH_FOOT[0] - WIRE / 2 - 0.01, BR.HS_FLOOR_TOP + WIRE / 2 + 0.01
    return _wire((x_out, 192.0, z), (x_out, y, z), (x_in, y, z), (x_in, y, z_in), (x_in, 182.3, z_in))


def _in_its_way(block):
    """Everything drawn that the wire could meet, the two switches anywhere in their slots."""
    out = {"root block": block, "flat": BR.flat()}
    for dx in (-BR.S.YH_SLOT, 0.0, BR.S.YH_SLOT):
        out[f"reach's switch {dx:+}"], out[f"its lever {dx:+}"] = BR.y_home_switch(dx)
        out[f"its screws {dx:+}"] = BR.y_home_screws(dx)
    for dz in (-BR.HS_SLOT, 0.0, BR.HS_SLOT):
        for k, pair in enumerate(BR.z_home_screws(dz)):
            out[f"lift switch's screw {k} {dz:+}"], out[f"its nut {k} {dz:+}"] = pair
    x = BR.HS_EAR_X[0] - 1.5 * WIRE - 0.03               # the reach switch's own pair, one on the other beside this wire, and round the web's left end
    for k, z in enumerate((1.3, 1.3 + WIRE + 0.01)):
        web = BR.YH_WEB_X[0] - WIRE / 2 - 0.05
        out[f"reach's pair {k}"] = _wire((x, 192.0, z), (x, 180.0, z), (web, 178.4, z), (web, 172.0, z))
    return out


def test_the_lift_switchs_front_wire_passes_round_the_ear(block):
    """`W12`'s front wire goes round the ear's front end with the reach's switch, its nuts, screws and two wires in place, and has air when it lies at the
    ear's foot: 1 mm further forward it still meets nothing. Up at the lower screw it has only the 1.8 mm it needs, hard against the ear."""
    things = _in_its_way(block)
    low = _front_wire(1.3)
    met = {k: round(B._common(low, v), 3) for k, v in things.items() if B._common(low, v) > 1e-3}
    assert not met, met
    x0, x1 = BR.HS_EAR_X[0] - WIRE, BR.HS_EAR_X[1]
    front = BR.box(x0, x1, BR.S.YH_WEB_Y[1] + 0.02, BR.S.ROOT_Y0 + 0.48, 0.55, 3.1)      # the whole gap at the ear's foot, between the web and the ear
    assert front.bounding_box().size.Y >= 2.9
    assert all(B._common(front, v) < 1e-3 for k, v in things.items() if "pair" not in k)
    screw = BR.y_home_screws(0.0)
    high = _wire((x0, 178.9, BR.S.YH_HOLES_Z[0]), (x1, 178.9, BR.S.YH_HOLES_Z[0]))        # not against the ear: pinched (guide step 14.9 says press it down)
    assert B._common(high, screw) > 0.01


def test_what_a_ruler_finds_beside_the_beam(block):
    """How the beam is set square (ADR-0016 C9, guide step 14.7): behind the cradle a ruler touches the left column and the beam's edge together over 16 mm only.
    In front the cradle's thin wall stands 0.4 mm beside the beam's edge, so a strip that thick at its front end makes the base 29 mm long."""
    x, edge = BR.COL_L[0], -BR.FLAT_W / 2
    face = lambda ya, yb: B._vol(block & BR.box(x, x + 0.1, ya, yb, 2.0, 8.0)) / (0.6 * (yb - ya))   # noqa: E731  share of the column's face that is there
    out = lambda ya, yb: B._vol(block & BR.box(x - 12, x - 0.02, ya, yb, 2.0, 12.0))                   # noqa: E731  what stands in front of it
    assert out(R.D + 0.05, BR.PLATE_Y[0]) < 1e-3 and out(R.D - 0.5, R.D) > 1.0                          # the cradle ends at y 194
    assert face(R.D, BR.PLATE_Y[0] - 0.1) == pytest.approx(1.0, abs=1e-3)
    assert BR.PLATE_Y[0] - R.D == pytest.approx(20.5) and BR.FLAT_Y[1] - R.D == pytest.approx(16.0)
    assert abs(x - edge) < 0.03                                                                           # level, but for 0.025
    y0 = BR.S.ROOT_Y0 + 0.5
    wall = BR.box(BR.HS_RIB_X[0], BR.HS_RIB_X[1], y0, y0 + 1.5, BR.UNDER_FLAT, BR.UNDER_FLAT + BR.FLAT_T)
    assert B._vol(block & wall) == pytest.approx(wall.volume, rel=1e-6)                                 # the wall's front end, before the first nut's channel
    gap = BR.box(BR.HS_RIB_X[1] + 0.001, edge - 0.001, y0, y0 + 1.5, BR.UNDER_FLAT + 0.01, R.BAND)
    assert edge - BR.HS_RIB_X[1] == pytest.approx(0.4) and B._vol(block & gap) < 1e-6
    assert all(B._common(sc, gap) < 1e-6 for dz in (-BR.HS_SLOT, BR.HS_SLOT) for sc in BR.z_home_screws(dz)[0])
    base = BR.FLAT_Y[1] - (y0 + 0.75)
    assert base == pytest.approx(28.75) and (BR.FLAT_Y[1] - base / 2 - BR.FLAT_Y[0]) / base * 0.1 < 0.65   # 0.1 mm there, mm at the beam's tip
