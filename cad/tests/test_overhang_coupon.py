"""B-003's overhang coupons (T-0312) ask the printer exactly what `lanes/qa/overhang_scan.py` assumes, and the two print files T-0312
put right stay right."""
import sys
from pathlib import Path

import numpy as np
import pytest
from build123d import Axis, Pos, Box, export_stl

ROOT = Path(__file__).resolve().parents[2]
for _p in ("lanes/qa", "cad/coupons", "cad/parts"):
    sys.path.insert(0, str(ROOT / _p))
import bridge_ladder  # noqa: E402
import ledge_ladder  # noqa: E402
import overhang_scan as scan  # noqa: E402
import photo_station  # noqa: E402
import pick_head  # noqa: E402


def _scan(part, tmp_path):
    f = tmp_path / "coupon.stl"
    export_stl(part, str(f))
    return scan.scan("coupon", tri=scan.read_stl(str(f)))


def test_the_bridges_past_the_limit_are_the_ones_the_scan_would_support(tmp_path):
    r = _scan(bridge_ladder.build(), tmp_path)
    assert sorted(round(g["x"][1] - g["x"][0]) for g in r["groups"]) == list(bridge_ladder.SPANS)      # one free bar a rung
    need = sorted(round(g["x"][1] - g["x"][0]) for g in scan.needs(r))
    assert need == [s for s in bridge_ladder.SPANS if s + 0.5 > scan.BRIDGE_MM]
    assert 0 < len(need) < len(bridge_ladder.SPANS), "the limit lies outside the rungs: the coupon cannot settle it"


def test_the_shelves_and_slopes_past_the_limits_are_the_ones_the_scan_would_support(tmp_path):
    r, w = _scan(ledge_ladder.build(), tmp_path), ledge_ladder.WALL_T
    out = lambda gs: sorted(round(g["y"][1] - w) for g in gs if g["y"][1] > w + 0.5)                    # noqa: E731
    assert out(r["groups"]) == list(ledge_ladder.SHELVES)
    need = out(scan.needs(r))
    assert need == [s for s in ledge_ladder.SHELVES if s + 0.25 > scan.REACH_MM] and 0 < len(need) < len(ledge_ladder.SHELVES)
    pitch = ledge_ladder.WIDTH + ledge_ladder.GAP
    slopes = sorted(ledge_ladder.SLOPES[int(np.mean(g["x"]) // pitch)] for g in scan.needs(r) if g["y"][1] < 0.5)
    assert slopes == [d for d in ledge_ladder.SLOPES if d > scan.LIMIT_DEG] and 0 < len(slopes) < len(ledge_ladder.SLOPES)


def test_a_skin_over_the_card_rests_mouth_is_caught():
    rest = photo_station.frame(in_place=True)                      # raises itself if the mouth is closed
    with pytest.raises(AssertionError, match="mouth"):             # the skin as it was drawn until T-0312
        photo_station.mouth_check(rest + Pos(0, 0, photo_station.CARD_Z + 0.005) * Box(66, 91, 0.01))


def test_the_head_mount_the_wrong_way_up_is_caught():
    assert pick_head.mount_bed_check(pick_head.PIECES["pick_head_mount"]()) > 1000
    with pytest.raises(AssertionError, match="in the air"):
        pick_head.mount_bed_check(pick_head._on_bed(pick_head.mount().rotate(Axis.X, 180)))
