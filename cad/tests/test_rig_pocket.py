"""P-005, B-002's test pocket (T-0528): inside it is the machine's pocket, outside it suits the peel post and the shuttle."""
import sys
from pathlib import Path

import pytest
from build123d import Align, Box, Pos

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "cad" / "parts"))
import _rig_lip as RL  # noqa: E402
import bin_shell as BS  # noqa: E402
import pick_head as PH  # noqa: E402
import pocket_study as PS  # noqa: E402
import rig_pocket as RP  # noqa: E402

_CMIN = (Align.CENTER, Align.CENTER, Align.MIN)


@pytest.fixture(scope="module")
def pocket():
    return RP.build()


def test_the_inside_is_the_machines_pocket_and_nothing_else(pocket):
    """Everything between the outside and the plastic is the shape the bins are cut with and the lip insert's seat (T-0579), which lies wholly in the rear
    wall: so no wall, lip or rounding of its own. That an insert makes the wall whole again is test_rig_lip.py's."""
    block = Box(RP.OUT_X, RP.OUT_Y, PS.HEIGHT, align=_CMIN)
    above_the_foot = Pos(0, 0, RP.FOOT) * Box(200, 200, 100, align=_CMIN)
    want, seat = PS._cavity(), RL.seat()
    assert seat.bounding_box().min.Y >= PS.POCKET_L / 2 - 1e-6, "the seat reaches into the pocket"
    empty = ((block - pocket) - seat) & above_the_foot
    want -= seat                       # above the throat the open slot takes the slope with it
    assert empty.volume == pytest.approx(want.volume, rel=1e-6)
    assert (want & pocket).volume == pytest.approx(0, abs=1e-3)
    assert (BS.POCKET_W, BS.POCKET_L, BS.FLOOR, BS.WALL_H) == (PS.POCKET_W, PS.POCKET_L, PS.FLOOR, PS.HEIGHT), "the bins left the study's pocket"


def test_the_outer_peel_post_passes_outside_it(pocket):
    """B-002 step 11b, on the solid itself."""
    box = pocket.bounding_box()
    assert max(-box.min.X, box.max.X) <= PH.RIG_OUT_X


def test_two_stand_side_by_side_at_the_machines_pitch(pocket):
    second = Pos(PS.PITCH_X, 0, 0) * pocket
    assert (pocket & second) is None or (pocket & second).volume == 0
    assert second.bounding_box().min.X - pocket.bounding_box().max.X == pytest.approx(RP.gap()) and RP.gap() > 0.3


@pytest.mark.parametrize("width, says", [(80.1, "the outer peel post may land on it"), (71.8, "two pockets at 72 mm have 0.20 mm")])
def test_a_wider_pocket_fails_by_name(monkeypatch, width, says):
    monkeypatch.setattr(RP, "OUT_X", width)
    with pytest.raises(AssertionError, match=says):
        RP.verify()
