"""P-006, B-002's lip inserts, and their seat in P-005 (T-0579): the 0.5 mm one is the machine's lip, the plain one leaves the machine's pocket."""
import sys
from pathlib import Path

import pytest
from build123d import Align, Box, Pos

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "cad" / "parts"))
import _rig_lip as RL  # noqa: E402
import pick_head as PH  # noqa: E402
import pocket_study as PS  # noqa: E402
import rig_pocket as RP  # noqa: E402


def vol(shape):
    return 0.0 if shape is None else sum(s.volume for s in shape.solids())


@pytest.fixture(scope="module")
def pocket():
    return RP.build()


@pytest.fixture(scope="module")
def inserts():
    return {name: RL.place(RL.piece(name)) for name in RL.OVERHANG}


def test_what_stands_in_the_pocket_is_the_lip_and_nothing_else(inserts):
    """The machine's own lip for the 0.5 mm one; the plain one is flush with the wall and with the lead-in's slope."""
    inside = {name: part & PS._cavity() for name, part in inserts.items()}
    assert vol(inside["rig_lip_0"]) == pytest.approx(0, abs=1e-3)
    lip = PS._lip()
    assert vol(inside["rig_lip_0_5"]) == pytest.approx(lip.volume, rel=1e-4) and vol(inside["rig_lip_0_5"] & lip) == pytest.approx(lip.volume, rel=1e-4)
    box = inside["rig_lip_1"].bounding_box()
    assert RL.WALL - box.min.Y == pytest.approx(1.0, abs=1e-3) and box.max.Z == pytest.approx(PS.THROAT_Z, abs=1e-3)


def test_an_insert_fills_its_seat_but_for_the_seams(pocket, inserts):
    """No overlap, and looked at from inside the wall is whole: every column of wall just behind its face is plastic, from just over the floor to the rim,
    but for the two upright seams."""
    for name, part in inserts.items():
        assert vol(pocket & part) < 1e-3, f"{name} does not fit its seat"
    plain = inserts["rig_lip_0"]
    half, low = RL.NECK / 2, PS.FLOOR + RL.FOOT        # below it the insert's foot is broken at its two ends
    for x0, x1, holes in ((-32, -half - RL.GAP, False), (-half - RL.GAP, -half, True), (-half, half, False), (half, half + RL.GAP, True), (half + RL.GAP, 32, False)):
        skin = Pos((x0 + x1) / 2, RL.WALL, low) * Box(x1 - x0, 0.3, PS.THROAT_Z - low, align=(Align.CENTER, Align.MIN, Align.MIN))
        rim = Pos((x0 + x1) / 2, RL.BACK - 0.5, PS.THROAT_Z) * Box(x1 - x0, 0.5, PS.LEAD_H, align=(Align.CENTER, Align.MIN, Align.MIN))
        for probe in (skin, rim):
            there = vol(pocket & probe) + vol(plain & probe)
            assert there == pytest.approx(0 if holes else probe.volume, rel=1e-4, abs=1e-3), f"x {x0} to {x1}"


def test_it_goes_in_from_outside_and_stops_on_its_shoulders(pocket, inserts):
    for name, part in inserts.items():
        for out in (0.5, 2.0, 4.0, 8.0):
            assert vol(pocket & (Pos(0, out, 0) * part)) < 1e-3, f"{name} catches {out} mm from home"
        assert vol(pocket & (Pos(0, -0.1, 0) * part)) > 5, f"{name} can go on into the pocket"
        assert vol(pocket & (Pos(0, 0, 0.5) * part)) > 0.5, f"a card could lift {name} out of its seat"


def test_with_one_in_place_the_pockets_outside_is_what_it_was(pocket, inserts):
    """Side by side at the machine's pitch, and the outer peel post's way past the long side (B-002 step 11b)."""
    for name, part in inserts.items():
        box = part.bounding_box()
        assert max(-box.min.X, box.max.X) <= PH.RIG_OUT_X and box.max.Y <= RP.OUT_Y / 2 + 1e-6 and box.max.Z <= PS.HEIGHT + 1e-6
        both = [pocket, part]
        assert all(vol(a & (Pos(PS.PITCH_X, 0, 0) * b)) < 1e-6 for a in both for b in both), name
    seat = RL.seat().bounding_box()
    assert seat.max.X < PS.POCKET_W / 2 - 10, "the seat comes near the long walls, whose slope step 11b touches"


def test_the_back_says_which_one_it_is(inserts):
    full = Pos(0, RL.BACK - 0.3, RL.DENT_Z) * Box(RL.NECK, 0.3, 8, align=(Align.CENTER, Align.MIN, Align.CENTER))
    dents = {name: len((full - part).solids()) if vol(full - part) > 1e-3 else 0 for name, part in inserts.items()}
    assert dents == {"rig_lip_0": 0, "rig_lip_0_5": 1, "rig_lip_1": 2}


@pytest.mark.parametrize("name, value, says", [("GAP", 0.35, "goes into the 0.35 mm seam"), ("EAR_T", 2.5, "for the ears to lie on"),
                                               ("OVERHANG", {"rig_lip_1": 1.5}, "a card does not pass the lip|over a full stack")])
def test_a_bad_figure_fails_by_name(monkeypatch, name, value, says):
    monkeypatch.setattr(RL, name, value)
    with pytest.raises(AssertionError, match=says):
        RL.verify()
