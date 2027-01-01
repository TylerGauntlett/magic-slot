"""P-008 and P-010, B-002's lift rig (T-0580): head, column, screw and home switch stand to each other as in the machine, and a wrong drawing fails by name."""
import sys
from pathlib import Path

import pytest
from build123d import Pos

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "cad" / "parts"), str(ROOT / "cad")]
import _rig_column as C  # noqa: E402
import retriever_envelope as R  # noqa: E402


@pytest.fixture(scope="module")
def got():
    return C.verify()


def test_the_rig_is_the_machine_but_for_what_it_says(got):
    """Every other place is proved by verify() on the solids; these are the only ones that differ, as B-002's stage 2 states them."""
    assert got["differs_mm"] == {"lift motor lower": 8.5, "lift screw's top higher": 25.0, "lift screw's foot": 0.0, "shaft in the coupler": 13.2}
    assert got["hard_stop_mm2"] == 97
    assert C.CUP_Y == R.ROW_REAR and C.CEILING == R.NZ * R.H


def test_every_piece_fits_the_printer(got):
    for name, size in got["sizes_mm"].items():
        assert max(size) <= 250.0, name


@pytest.mark.parametrize("piece, move, says", [
    ("rig_bracket", (0, 0, -0.2), "share volume"),                                  # too low on the column
    ("rig_bracket", (0, 0, 0.2), "does not stand on the column"),
    ("rig_bracket", (0, -0.3, 0), "against its front"),
    ("rig_foot", (0.4, 0, 0), "the foot and the column share volume"),
    ("rig_foot", (0, 0, -0.3), "the column does not stand on the foot"),
    ("rig_deck", (0, -0.3, 0), "the deck does not stand against the foot"),
    ("rig_deck", (0, 0, 1.0), "stand on different tables"),
    ("rig_stop", (0, 0, -1.0), "comes within|does not find|does not meet"),         # home would trip 1 mm early
    ("rig_stop", (0, 0, 0.5), "does not meet the stop"),
    ("rig_stop", (10.0, 0, 0), "does not find the stop|comes within")])
def test_a_piece_out_of_place_fails_by_name(piece, move, says):
    with pytest.raises(AssertionError, match=says):
        C.verify({piece: Pos(*move) * C.pieces()[piece]})
