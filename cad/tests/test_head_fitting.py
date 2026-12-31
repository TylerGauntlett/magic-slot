"""T-0557: the pick head against the cup and the fitting as bought (cad/bought/fsga11.py, kq2h04_m5a.py): the lip is where the twin wants it with the
cup screwed home, the fitting clears cage, plate and carriage at every height however far it was turned, and the plunger has a hard stop."""
import sys
from pathlib import Path

import pytest

CAD = Path(__file__).resolve().parents[1]
for p in (CAD, CAD / "parts"):
    sys.path.insert(0, str(p))
import pick_head as PH  # noqa: E402
from bought import fsga11, kq2, kq2h04_m5a  # noqa: E402

HEIGHTS = [i * PH.TRAVEL / 4 for i in range(5)]
TURNS = range(0, 180, 15)            # nut and button look the same half a turn on
LEAST = 0.28                         # mm: CLEAR (0.3) as measured between solids


@pytest.fixture(scope="module")
def fixed():
    return {"cage": PH.cage(), "plate": PH.mount(), "carriage": PH.carriage_face()}


def least(fixed, heights=HEIGHTS, turns=TURNS):
    """(mm, what, height, turn): the fitting's smallest gap to anything that stands still; 0 where it meets it."""
    return min((solid.distance_to(other), name, u, turn) for u in heights for turn in turns
               for solid in PH.fitting_as_bought(u, turn) for name, other in fixed.items())


def test_the_lip_is_at_zero_with_the_cup_screwed_home():
    nipple = PH.cup_as_bought()
    bb = nipple.bounding_box()
    assert abs(bb.max.Z - PH.CUP_H) < 1e-6 and abs(PH.CUP_TOP - fsga11.H) < 1e-9     # so the relaxed lip is at 0, HEAD_DROP under b
    pl = PH.plunger()
    assert abs(pl.bounding_box().max.Z - PH.STOP_TOP) < 1e-6
    sunk = PH._vol(PH.Pos(0, 0, 0.05) * nipple, pl) - PH._vol(nipple, pl)       # the nut's face lies on the neck's foot
    assert sunk > 0.05 * 10.0, "the cup's nut has nothing to seal against"
    core = PH.cyl_z(0, 0, PH.M5_TAP / 2 - 0.05, PH.CUP_TOP, PH.CUP_H + PH.CUP_TAP_OVER - 0.05)
    assert PH._vol(core, pl) < 1e-3, "the port is too shallow for the cup's thread and the tap's end"


def test_the_fitting_clears_everything_at_every_height_and_turn(fixed):
    gap, *where = least(fixed)
    assert gap >= LEAST, f"{gap:.2f} mm between the fitting and {where}"
    button = min(PH.fitting_as_bought(u, t)[1].distance_to(fixed[k]) for u in HEIGHTS for t in TURNS for k in ("cage", "plate"))
    assert button >= PH.BUTTON_GAP - 0.02


@pytest.fixture
def oval(monkeypatch):
    """The same fitting with the oval button of SMC's other type, KQ2H04-M5A1: not on the order (T-0563), but one digit away from it."""
    from build123d import Pos, SlotOverall, extrude

    def bodies(real=kq2h04_m5a.bodies):
        plate = Pos(0, 0, kq2h04_m5a.ABOVE / 2 - kq2.BUTTON_T) * extrude(SlotOverall(kq2.OVAL[1], kq2.OVAL[0], rotation=90), kq2.BUTTON_T)
        return {**real(), "button": (plate, kq2.WHITE)}
    monkeypatch.setattr(kq2h04_m5a, "bodies", bodies)


def test_the_oval_type_fits_the_slot_as_well(fixed, oval):
    gap, *where = least(fixed)
    assert gap >= LEAST, f"{gap:.2f} mm between the oval type and {where}"


def test_the_slot_drawn_for_the_nut_alone_let_an_oval_button_touch(monkeypatch, oval):
    """The counter-example: the head as it was until T-0557, its slot 9.84 mm wide all along, and the oval button it was found with."""
    monkeypatch.setattr(PH, "BUTTON_GAP", kq2h04_m5a.CORNERS / 2 + PH.CLEAR - PH.FIT_BUTTON_R)
    old = {"cage": PH.cage(), "plate": PH.mount()}
    assert least(old, turns=[0])[0] < 0.01


def test_the_hard_stop():
    assert PH.stop_check() > 60.0


def test_nothing_else_stops_the_plunger_first_and_the_cups_nut_never_did(fixed):
    """The cup's nut slips through the lip's hole at any height: the old stop was none."""
    for u in (PH.TRAVEL, PH.TRAVEL + 1.0, PH.TRAVEL + 3.0):
        assert PH._vol(PH.cup_as_bought(u), fixed["cage"]) < 1e-3
    assert PH._vol(PH.Pos(0, 0, PH.TRAVEL) * PH.plunger(), fixed["cage"] + fixed["plate"]) < 1e-3


def test_a_hub_as_low_as_it_was_stops_too_late(monkeypatch):
    monkeypatch.setattr(PH, "STOP_TOP", PH.RISER_TOP)
    with pytest.raises(AssertionError, match="hard stop is only 0 mm2"):
        PH.stop_check()
