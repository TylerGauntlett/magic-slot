"""T-0392, T-0408: the screws that hold the pick head's cage to its plate and the beam to the root block, the belt clamp, and the gap under the
tip idler. Each screw is drawn at a length in the parts list that reaches its nut and stands in nothing's way; the old ones are shown to fail."""
import sys
from pathlib import Path

import pytest

CAD = Path(__file__).resolve().parents[1]
for p in (CAD, CAD / "parts"):
    sys.path.insert(0, str(p))
import beam_root as BR  # noqa: E402
import pick_head as PH  # noqa: E402
import retriever_envelope as R  # noqa: E402

LIP = {3: PH.LIP_Z[0], 2: PH.LIP_Z[0]}   # where the heads sat until T-0392: under the lip


def test_the_cage_screws_as_drawn():
    assert PH.cage_screw_check() == {2: (0.2, 0.0), 3: (0.0, 0.4)}


@pytest.mark.parametrize("m2", [10.0, 12.0])              # the one bought (F-008) and the one drawn until T-0392
def test_an_m2_from_the_lips_underside_is_short_of_its_nut(m2):
    with pytest.raises(AssertionError, match="M2 x .* short of its nut"):
        PH.cage_screw_check({3: 10.0, 2: m2}, {**PH.CAGE_SCREW_SEAT, 2: LIP[2]})


def test_the_old_m3_x_16_ran_into_the_tip_idler():
    """At the front of the reach the front right screw is under the tip idler, whose underside is at b."""
    with pytest.raises(AssertionError, match="M3 x 16 stands 2.0 mm above b"):
        PH.cage_screw_check({3: 16.0, 2: 10.0}, {**PH.CAGE_SCREW_SEAT, 3: LIP[3]})
    idler = BR.idler(BR.TIP)
    front = PH.CAGE_SCREWS.index((15.0, -15.0, 3))
    at = BR.Pos(0, R.HEAD_Y[0], -PH.HEAD_DROP)
    old = PH.cage_screws({3: 16.0, 2: 10.0}, LIP)[front]
    assert R.B._common(at * old, idler) > 5.0
    assert R.B._common(at * PH.cage_screws()[front], idler) < 0.01


def test_the_flats_screws_as_drawn():
    assert BR.flat_screw_check() == (0.52, 0.38, 6.0, 0.62, 0.2)


@pytest.mark.parametrize("kw, why", [
    ({"length": 8.0}, "past its nut"),                                # F-021, the shorter M3 socket head in the parts list
    ({"length": 12.0}, "on its bore's floor"),
    ({"at": [(12.5, 190.0)]}, "from the air tube's leg"),             # the third place C2 had, on the right column
    ({"hole": 3.4}, "the flat cannot go 1.1 mm"),                     # a plain clearance hole
    ({"hole": 5.5}, "the washer laps"),
])
def test_a_flat_screw_of_the_wrong_length_place_or_hole_fails(kw, why):
    with pytest.raises(AssertionError, match=why):
        BR.flat_screw_check(**kw)


def test_a_head_on_the_right_column_stands_in_the_tube():
    """Why there is no third screw: over the right column the tube's leg lies on the flat."""
    leg = BR.tube_legs()[1]
    there = BR.Pos(12.5 - BR.FLAT_SCREWS[0][0], 190.0 - BR.FLAT_SCREWS[0][1], 0)
    assert R.B._common(there * BR.flat_screws()[0], leg) > 1.0
    assert R.B._common(BR.flat_screws()[0], leg) < 0.01


def test_the_rail_covers_the_carriage_wherever_the_beam_stands():
    for back in (0.0, BR.BEAM_BACK):
        assert min(BR.rail_past_carriage(back)) >= 0.5 - 1e-6
    assert min(BR.rail_past_carriage(BR.BEAM_BACK + 0.5)) < 0.4       # 3.5 mm from the beam's front end, as drawn until T-0408


def test_the_loop_is_measured_on_the_pitch_line():
    assert abs(BR.belt_length() - 473.4) < 0.05
    assert abs(BR.belt_length() - BR.belt_length(BR.BEAM_BACK) - 2 * BR.BEAM_BACK) < 0.05


def test_the_plate_passes_under_the_tip_idler_with_its_gap():
    assert BR.head_gap() == PH.IDLER_GAP
    flat_plate = PH.mount() + PH.box(5.0, PH.CAGE_HALF, -PH.CAGE_HALF, -6.0, PH.HEAD_DROP - 0.5, PH.HEAD_DROP)      # as drawn until T-0408
    with pytest.raises(AssertionError, match="passes 0.00 mm under the tip idler"):
        BR.head_gap(mount=flat_plate)
    with pytest.raises(AssertionError, match="passes 0.20 mm under the tip idler"):                                    # and the M3's tip
        BR.head_gap(screws=PH.cage_screws(seat={**PH.CAGE_SCREW_SEAT, 3: 29.8}))


def test_the_belt_clamp_as_drawn():
    tip, root, high, post, jaw = PH.clamp_check()
    assert tip >= 0.7 and root >= 1.27 and high >= 0.74 and post == 1.6 and jaw == 1.45


MID = sum(PH.LUG_Y) / 2
Z = (PH.HEAD_DROP + PH.CLAMP_FLOOR, PH.HEAD_DROP + PH.FLAT_Z)


@pytest.mark.parametrize("cut, why", [
    ((PH.RIB_X - 0.1, PH.GROOVE_X, MID + 2.8, MID + 3.0), "a rib's tip"),
    ((PH.GROOVE_X - 0.05, PH.GROOVE_X, MID + 2.2, MID + 2.5), "a rib's root"),
    ((PH.RIB_X - 0.1, PH.RIB_X + 0.1, MID - 5.5, MID - 4.5), "a rib's"),
    ((PH.JAW_X - 0.1, PH.RIB_X + 0.1, MID + 0.7, MID + 0.9), "the post"),
    ((PH.LUG_X[0] - 0.1, PH.LUG_X[0] + 0.1, *PH.LUG_Y), "the thin jaw"),
    ((PH.JAW_X - 0.1, PH.RIB_X + 0.1, MID - 0.9, MID + 0.9, Z[0] + 3.0), "the post"),       # as wide as it was, but only half as high
])
def test_a_thinner_rib_post_or_jaw_fails(cut, why):
    x0, x1, y0, y1 = cut[:4]
    with pytest.raises(AssertionError, match=why):
        PH.clamp_check(PH.mount() - PH.box(x0, x1, y0, y1, cut[4] if len(cut) > 4 else Z[0], Z[1]))
