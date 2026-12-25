"""The reach's home switch (T-0417): pressed with the head home and only there, never past its overtravel, met by nothing else.
Each test spoils one drawn thing and expects `beam_root.y_home_check()` to name it."""
import sys
from pathlib import Path

import pytest
from build123d import Polygon, Plane, Pos, extrude

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "parts"))
import beam_root as BR   # noqa: E402
import pick_head as PH   # noqa: E402

S = BR.S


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
