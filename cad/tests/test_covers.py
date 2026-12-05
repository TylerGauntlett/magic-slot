"""The magnetic covers (ADR-0018, T-0124): the checks in bin_shell.verify() must be able to fail, and the magnet pairs
as drawn must hold what lanes/cad/magnet_pull.py says they hold."""
import importlib.util
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "parts"))
import bin_shell as B  # noqa: E402


@pytest.fixture(scope="module")
def wall():
    return B.wall_assembly()


def _back_area(pieces):
    lo_y = B.LIP_Y0 - 0.1
    hi = [B.P.BLOCKS_WIDE * B.W + B.CAP, B.Y_BACK + B.SHELL, B.NZ * B.H + B.LID_T]
    depths = (0.1 + B.LIP_T / 2,) + tuple(B.Y_BACK - lo_y + d for d in B.WALL_DEPTHS)
    area = 0.0
    for c in range(B.P.BLOCKS_WIDE):
        area += B.see_through([c * B.W, lo_y, -B.BASE_H], [(c + 1) * B.W, hi[1], hi[2]], 1, pieces, depths)
    return area


def test_a_missing_back_cover_opens_the_back(wall):
    solids = [s for _, _, s in wall]
    assert _back_area(solids) < 2.0
    without = [s for t, _, s in wall if t != "back1"]
    assert _back_area(without) > 1000.0


def test_every_cover_has_two_pairs_on_one_axis(wall):
    pairs = B.cover_pairs()
    assert len(pairs) == 16                                       # two pairs on each of eight covers (ADR-0018)
    assert all(coaxial for *_, coaxial in pairs)
    holders = {h for _, _, h, _ in B.cover_magnets()}
    tags = {t for t, _, _ in wall}
    assert holders <= tags
    covers = {h for n, _, h, _ in B.cover_magnets()[0::2]}
    assert covers == {"lid0", "lid1", "lid2", "back0", "back1", "back2", "tower_lid", "cap_lid"}


def test_the_drawn_gaps_are_the_ones_the_pull_model_checks():
    spec = importlib.util.spec_from_file_location("magnet_pull", ROOT / "lanes" / "cad" / "magnet_pull.py")
    mp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mp)
    drawn = sorted({gap for *_, gap, _ in B.cover_pairs()})
    assert drawn == sorted(set(mp.GAPS_DRAWN.values()))
    mp.main()                                                     # raises if a pair holds less than its cover needs
