"""T-0558: the air tube from the pick head's fitting onto the beam's flat (cad/parts/_head_tube.py): never bent under its maker's 10 mm, clear of head, belt,
root and every pocket at every place the head goes, and held by a guide's clip (T-0586), which also takes a silicone link on a barb (T-0600)."""
import math
import sys
from pathlib import Path

import pytest

CAD = Path(__file__).resolve().parents[1]
for p in (CAD, CAD / "parts"):
    sys.path.insert(0, str(p))
sys.path.insert(0, str(CAD.parent / "lanes" / "cad"))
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
    assert out["least_bend_mm"] >= 10.05                     # at rest, where the clip's slope costs it room (T-0600); from the trip on over 10.5
    # what cup and bow push on a card with when the switch trips stays inside the 1.5 N section_check.py takes for a touch
    assert PH.verify()["push_at_trip_n"] + out["push_on_the_plunger_n"][PH.TRIP] <= 1.5


@pytest.mark.parametrize("length, says", [(38.0, "bends at"), (39.5, "bends at|lifts the plunger")])
def test_a_shorter_bow_is_refused(length, says):
    with pytest.raises(AssertionError, match=says):
        H.check_bow(length)


def test_the_length_found_by_feel_works():
    """The length is set by hand: the tube is drawn back until the plunger just stops falling (the bow lifts with the 0.40 N that spring and weight hold it down
    with), then given 0.5 mm. T-0558's bow pushed 0.67 N at the trip and 2.13 at the hard stop, T-0586's 0.29 and 1.29."""
    lifts = next(L / 100 for L in range(3900, 4100, 5) if H.push_n(0.0, L / 100) > -(PH.PRELOAD_N + PH.PLUNGER_N_B002))
    assert abs(lifts + 0.5 - H.FREE_L) <= 0.3, f"feel finds {lifts + 0.5:.2f} mm, the drawing says {H.FREE_L:g}"
    for length in (lifts + 0.5, H.FREE_L + 0.5):
        assert min(H.bow(u, length)[1] for u in (0.0, PH.TRIP, PH.TRAVEL)) >= H.BEND and H.push_n(PH.TRIP, length) < 0.67
    out = H.check_bow()["push_on_the_plunger_n"]
    assert out[PH.TRIP] < 0.42 and out[PH.TRAVEL] < 1.65


def test_a_silicone_links_joint_at_the_fitting_takes_the_room_of_the_bend():
    """Why a link of S-013 needs the barb (finding T-0594): behind the bought fitting its joint pushes the soft tube into a pocket's wall; it counts again if the
    fitting gets shorter or the wall moves. A rod said to be equally stiff all along is the plain one."""
    import numpy as np
    import tube_ways as W
    args = (H.MOUTH, (1, 0, 0), H.TIED, H.HEADING, H.FREE_L)
    assert abs(H._rod(*args)[2] - H._rod(*args, None, np.ones(H.N + 1))[2]) < 1e-6
    air = {name: W.link(*rest)["air"] for name, *rest in W.LINKS}
    assert air["best place, joints of 3"] < -0.5 and air["best place, joints of 5"] < -0.5
    assert air["drawn clip, behind the bought fitting"] < 0.0                                  # in the wall, where 0.3 of air is wanted
    assert air["drawn clip, on the barb"] > 2.0


def test_the_same_clip_takes_a_silicone_link_on_a_barb():
    """T-0600: barb, joints, silicone, band and clip on the solids, over the plunger's travel; with it the head passes B-002's TH-P10 (80 g, 150 g) by calculation."""
    import tube_ways as W
    out = W.check_barb()
    head = PH.verify()
    assert (head["push_at_trip_n"] + out["push_n"][1]) / 9.81e-3 <= 80.0
    assert (head["push_at_full_travel_n"] + out["push_n"][2]) / 9.81e-3 <= 150.0
    assert max(abs(W.link(W.LINK_L + d, 5.0, W.BARB_X, W.DRAWN, None, W.BARE)["push"][1]) for d in (-0.5, 0.5)) < 0.15      # it is cut by hand


def test_the_link_clears_the_wall_everywhere():
    """In one pass, all of it taken as thick as its joint; `tube_ways.py --barb` has each stretch at its own thickness."""
    import tube_ways as W
    shape = W.link(W.LINK_L, 5.0, W.BARB_X, W.DRAWN, None, W.BARE)["shape"]
    H.check_wall(down=[tuple(map(float, q)) for q in shape], od=W.OD_JOINT)


def test_a_joint_right_at_the_clip_would_stand_over_the_band(monkeypatch):
    """Why 1 mm of the 4 mm tube stays bare there, and why the clip slopes at all."""
    import tube_ways as W
    monkeypatch.setattr(W, "BARE", 0.0)
    with pytest.raises(AssertionError, match="rises to b|from the clip"):
        W.check_barb()


def test_a_level_clip_would_not_take_the_link():
    """Silicone or joint, at the flat's height either stands over the band."""
    import tube_ways as W
    assert PH.TG_Z + W.S_OD / 2 > PH.HEAD_DROP + PH.BAND and PH.TG_Z + W.OD_JOINT / 2 > PH.HEAD_DROP + PH.BAND


def test_a_longer_bow_presses_on_the_plunger():
    """Why its length is set by hand: 3 mm more is over 0.8 N at the trip."""
    assert H.push_n(PH.TRIP, H.FREE_L + 3.0) > 0.8


def test_the_guides_clip_holds_the_tube():
    H.check_guide()
    g = PH.tube_guide()
    assert g.is_valid and len(g.solids()) == 1


def test_a_clip_that_is_too_wide_is_refused(monkeypatch):
    monkeypatch.setattr(PH, "TG_WAY", (4.2, 3.9, 54.0))
    with pytest.raises(AssertionError, match="squeezes"):
        H.check_guide()


def test_the_cup_switchs_wires_pass_inside_the_clip():
    H.check_pair()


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
