"""T-0558: the air tube from the pick head's fitting onto the beam's flat (cad/parts/_head_tube.py): never bent under its maker's 10 mm, clear of head, belt,
root and every pocket at every place the head goes, and held by a guide with a way for its tie."""
import math
import sys
from pathlib import Path

import pytest

CAD = Path(__file__).resolve().parents[1]
for p in (CAD, CAD / "parts"):
    sys.path.insert(0, str(p))
import _head_tube as H  # noqa: E402
import pick_head as PH  # noqa: E402


def test_the_rod_finds_a_circle_where_the_answer_is_one():
    """Clamped at both ends of a quarter circle, with its length, a rod keeps it: the shape of least bending."""
    r = 20.0
    pts, least, energy, _ = H._rod((0, 0, 0), (1, 0, 0), (r, r, 0), (0, 1, 0), math.pi / 2 * r)
    assert least == pytest.approx(r, rel=0.02) and energy == pytest.approx(math.pi / 2 / r / 2, rel=0.02)
    assert all(abs(math.dist(p, (0, r, 0)) - r) < 0.1 for p in pts)


def test_the_free_bow_bends_gently_and_clears_the_head_over_the_plungers_travel():
    out = H.check_bow()
    assert out["least_bend_mm"] >= 10.3                                                      # a margin of its own: the length is cut by hand
    # what cup and bow push on a card with when the switch trips stays inside the 1.5 N section_check.py takes for a touch
    assert PH.verify()["push_at_trip_n"] + out["push_on_the_plunger_n"][PH.TRIP] <= 1.5


@pytest.mark.parametrize("length, says", [(34.5, "bends at"), (36.5, "bends at|lifts the plunger")])
def test_a_shorter_bow_is_refused(length, says):
    with pytest.raises(AssertionError, match=says):
        H.check_bow(length)


def test_a_longer_bow_presses_on_the_plunger():
    """Why its length is set by hand at the tie: 2 mm more is over a newton at the trip."""
    assert H.push_n(PH.TRIP, H.FREE_L + 2.0) > 1.0


def test_the_guide_holds_the_tube_and_its_tie_goes_in():
    H.check_guide()
    g = PH.tube_guide()
    assert g.is_valid and len(g.solids()) == 1


def test_the_loop_on_the_flat_at_every_reach():
    H.check_flat()


def test_the_loop_would_meet_a_screw_if_it_crossed_elsewhere(monkeypatch):
    monkeypatch.setattr(H, "CROSS_Y", 201.0)
    with pytest.raises(AssertionError, match="flat screw"):
        H.check_flat(60.0)


def test_bow_and_guide_clear_the_wall_everywhere():
    H.check_wall()


def test_a_guide_further_out_would_put_the_tube_into_a_pockets_wall(monkeypatch):
    """The room beside the bow in a pocket is tenths: 1 mm further out it is gone."""
    monkeypatch.setattr(H, "MOUTH", (H.MOUTH[0] + 1.0, *H.MOUTH[1:]))
    monkeypatch.setattr(H, "TIED", (H.TIED[0] + 1.0, *H.TIED[1:]))
    H.bow.cache_clear()
    try:
        with pytest.raises(AssertionError, match="in a pocket"):
            H.check_wall()
    finally:
        H.bow.cache_clear()


def test_the_page_draws_this_tube():
    import json
    doc = json.loads((CAD.parent / "demo" / "components.json").read_text())
    path = next(p for p in doc["paths"] if p["id"] == "w-loop-beam")
    want = H.for_the_page()
    assert path["points_mm"] == want["points_mm"] and path["tail"] == want["tail"] and path["cad"]["points"] == want["cad"]["points"], \
        "demo/components.json does not draw this tube: python3 cad/parts/_head_tube.py --page"
