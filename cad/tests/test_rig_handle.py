"""P-007, B-002's hand handle (T-0568): it stops the plunger where the reach carriage does, and stands clear of all that is on the plate."""
import sys
from pathlib import Path

import pytest
from build123d import Pos, Rot

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "cad" / "parts"), str(ROOT / "cad")]
import _head_tube as HT  # noqa: E402
import pick_head as PH  # noqa: E402
import rig_handle as H  # noqa: E402


@pytest.fixture(scope="module")
def handle():
    return H.handle()


def test_it_stops_the_plunger_as_the_carriage_does(handle):
    got = H.verify(handle)
    assert got["hard_stop_mm2"] == round(PH.stop_check()), "the hub meets less of the handle than of the carriage"


@pytest.mark.parametrize("up, says", [(-0.2, "before its full travel"), (0.2, "the hard stop is only 0 mm2")])
def test_a_face_at_another_height_fails_by_name(handle, up, says):
    with pytest.raises(AssertionError, match=says):
        PH.stop_check(face=Pos(0, 0, up) * H.place(handle))


@pytest.mark.parametrize("name, value, says", [
    ("X", (PH.CAR_X[0], PH.CAR_X[1] + 0.3), "beside what stands on the plate"),      # toward the belt clamp
    ("X", (PH.CAR_X[0] - 0.3, PH.CAR_X[1]), "beside what stands on the plate"),      # toward the spring's boss
    ("SCREW_L", 8.0, "may end inside its nut")])
def test_a_wrong_handle_fails_by_name(monkeypatch, name, value, says):
    monkeypatch.setattr(H, name, value)
    with pytest.raises(AssertionError, match=says):
        H.verify()


def test_it_goes_on_either_way_round(handle):
    turned = Pos(2 * PH.RAIL_X, 0, 0) * Rot(0, 0, 180) * handle
    assert (handle & turned).volume == pytest.approx(handle.volume, rel=1e-6)


def test_the_tube_has_room_beside_it_and_reaches_its_left_side(handle):
    h = H.place(handle)
    bow = min(HT.air(HT.bow(u)[0], {"handle": h})[0] for u in (0.0, PH.TRAVEL))
    assert bow >= 5.0 and HT.air(HT.pair_line(), {"handle": h})[0] >= 5.0                # the free bow, and the switch's wires beside it
    way = H.tube_way()
    assert HT.least_bend(way) >= HT.BEND
    gap = HT.air(way, {"handle": h})[0]
    assert -0.05 <= gap <= 0.05, f"the tube lies {gap:.2f} mm off the handle's side"
    to_tape = HT.length(way[:-1])
    assert 40.0 <= to_tape <= 46.0, f"B-002 setup H says to tape it 45 to 55 mm after the clip; it reaches the side after {to_tape:.0f}"
