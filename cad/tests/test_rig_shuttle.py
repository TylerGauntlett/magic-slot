"""P-009, the shuttle of B-002's lift rig (T-0619): at both stops a pocket's middle is under the cup, its floor as high as in the machine, the lift clear of
all of it; and a wrong drawing fails by name."""
import sys
from pathlib import Path

import pytest
from build123d import Pos

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "cad" / "parts"), str(ROOT / "cad")]
import _rig_column as C  # noqa: E402
import _rig_shuttle as T  # noqa: E402
import rig_pocket as RP  # noqa: E402

box = C.box


@pytest.fixture(scope="module")
def got():
    return T.verify()


def test_every_piece_fits_the_printer(got):
    for name, size in got["sizes_mm"].items():
        assert max(size) <= 250.0, name


def test_the_spacers_are_b002s_and_need_no_other(got):
    """Every shift of step 22 has its strip, and what is left of the place has one too."""
    thick = [t for t, _ in T.STRIPS.values()]
    assert set(T.SHIFTS) == {1.0, 1.5, 2.0, 2.5} == set(RP.SPACERS)
    assert all(s in thick and T.FILL - s in thick for s in T.SHIFTS) and T.FILL in thick
    assert sorted(n for _, n in T.STRIPS.values()) == [0, 1, 2, 3, 4]                       # told apart by their notches


def _longer_key():
    return T.key() + box(T.KEY_L / 2 - 1, T.KEY_L / 2 + 0.5, *T.KEY_Y, T.KEY_Z0, C.DECK_TOP)


def _tall_rear_fence():
    return T.shuttle() + box(*T.REAR_B, T.Y1, T.Y1 + T.FENCE_T, 0, T.FENCE_H) + box(*T.REAR_A, T.Y1, T.Y1 + T.FENCE_T, 0, T.FENCE_H)


def _fence_at_the_motor():
    return T.shuttle() + box(T.REAR_A[1] - 1, T.REAR_B[0] + 1, T.PLATE_REAR - 1, T.Y1 + T.FENCE_T, C.DECK_TOP, 0)


@pytest.mark.parametrize("piece, drawn, says", [
    ("rig_key", _longer_key, "before pocket A is under the cup"),                                   # the travel is 0.5 short
    ("rig_key", lambda: T.key() - box(T.KEY_L / 2 - 0.5, 99, 0, 200, -20, 0), "no stop where pocket A"),
    ("rig_shuttle", lambda: Pos(0, 0, 0.3) * T.shuttle(), "the key does not lie|does not lie on the deck"),       # the floor too high
    ("rig_shuttle", lambda: T.shuttle() - box(T.A_X[0] - 0.3, T.A_X[0] + 0.1, 0, 300, 0, 50), "pocket A is loose"),
    ("rig_shuttle", lambda: T.shuttle() + box(T.A_X[0], T.A_X[0] + 0.5, 100, 190, -0.1, 5), "pocket A has no room"),
    ("rig_shuttle", lambda: T.shuttle() - box(*T.A_X, T.FRONT, T.Y1, -0.3, 0), "pocket A does not stand"),        # a place sunk 0.3 into the plate
    ("rig_shuttle", _tall_rear_fence, "comes within|meets the strip behind B|the strip behind B meets"),
    ("rig_shuttle", _fence_at_the_motor, "the reach motor comes within")])
def test_a_wrong_drawing_fails_by_name(piece, drawn, says):
    with pytest.raises(AssertionError, match=says):
        T.verify({piece: drawn()})


def test_a_slot_of_the_wrong_length_fails_by_name():
    (x0, x1), y = C.DECK_SLOT
    with pytest.raises(AssertionError, match="no stop where pocket A"):
        T.verify(deck=C.pieces()["rig_deck"] - box(x1 - 1, x1 + 0.5, *y, -20, 0))


def test_a_whole_tray_does_not_go_under_the_cup():
    """Why rig_tray is drawn: on the way from one stop to the other the machine's runners would sweep through the rig's column."""
    whole = T.on_shuttle(T.tray(tails=True))
    col = C.bought()["column"]
    assert any(C.common(Pos(x, 0, 0) * whole, col) > 1.0 for x in range(-37, 38, 5))
    short = T.on_shuttle(T.tray())
    assert all(C.common(Pos(x, 0, 0) * short, col) < 1e-3 for x in range(-37, 38, 5))
