"""T-0392: the screws that hold the pick head's cage to its plate and the beam to the root block. Each is drawn at a length in the
parts list that reaches its nut or its thread and stands in nothing's way; the old ones are shown to fail."""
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
    assert PH.cage_screw_check() == {2: (0.2, 0.0), 3: (0.0, 0.2)}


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
    assert BR.flat_screw_check() == (7.87, 0.63, 0.25)


@pytest.mark.parametrize("length, head_top, why", [
    (6.0, -0.25, "of thread in its column"),              # F-011, the shorter countersunk M2.5 in the parts list
    (12.0, -0.25, "comes out under its column"),
    (10.4, 2.4, "the air tube's leg lies there"),         # F-006, 8 mm under a pan head about 2.4 mm high
])
def test_a_flat_screw_of_the_wrong_length_or_head_fails(length, head_top, why):
    with pytest.raises(AssertionError, match=why):
        BR.flat_screw_check(length, head_top)


def test_a_head_on_top_of_the_flat_stands_in_the_tube():
    """The right-hand screw is under the tube's right leg; sunk as drawn it is clear, standing 1 mm over the flat it is not."""
    right = BR.FLAT_SCREWS.index((12.5, 190.0))
    leg = BR.tube_legs()[1]
    assert R.B._common(BR.flat_screws()[right], leg) < 0.01
    assert R.B._common(BR.flat_screws(sink=-1.0)[right], leg) > 1.0
