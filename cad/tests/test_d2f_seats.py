"""Both D2F seats as T-0228 read the sheet, drawn by T-0254: the Z home switch's case on its holes' line (1.75 mm higher
than T-0182 drew it) with its hinge at the rear, the trays' noses M2 x 8, the tray lever drawn free or on the nose, the
lever's hinge drawn where a hinge 0.5 mm off still seats, and the wall-end leaf for the read lever (T-0255). The figures
come from one place: cad/bought/d2f.py for the switch, lanes/mech/section_check.py part 14 for the seats."""
import math
import sys
from pathlib import Path

import pytest

CAD = Path(__file__).resolve().parents[1]
ROOT = CAD.parent
for p in (CAD, CAD / "parts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import beam_root as BR  # noqa: E402
import bin_shell as B  # noqa: E402
from bought import d2f  # noqa: E402

S = BR.S


def test_section_check_has_no_t0182_name_left():
    src = (ROOT / "lanes" / "mech" / "section_check.py").read_text()
    assert "T0182_" not in src
    assert not [n for n in vars(S) if n.startswith("T0182_")]
    assert not S.fails


def test_the_switch_and_the_seats_read_the_same_figures():
    """d2f.py draws the switch, section_check.py places it: one set of figures, held equal here."""
    assert S.SW_HINGE_UP == pytest.approx(d2f.HINGE_UP) and S.SW_HINGE_IN == pytest.approx(d2f.HINGE_IN)
    assert S.SW_A == pytest.approx(d2f.A_FROM_END) and S.SW_LEVER_L == pytest.approx(d2f.LEVER_L)
    assert S.SW_OP == pytest.approx(d2f.OP) and S.SW_FP == pytest.approx(d2f.FP_MAX) and S.SW_OT == pytest.approx(d2f.OT_MIN)
    assert S.SW_DATUM == pytest.approx(d2f.HOLE_Z) and S.SW_TOP == pytest.approx(d2f.LEVER_FACE)
    assert (S.SW[0], S.SW[1], S.SW[2]) == pytest.approx((d2f.LENGTH, d2f.HEIGHT, d2f.DEPTH))
    # the hinge makes the 12.8 mm lever, straight, reach A (13.95 from the case's hinge end) where the switch trips
    assert d2f.HINGE_IN + d2f.LEVER_L * math.cos(math.radians(d2f._angle(d2f.OP))) == pytest.approx(d2f.A_FROM_END, abs=0.01)
    # the cad side reads the seats' room from section_check.py, not from its own arithmetic
    assert B._switch_room() == (S.pocket_x_rd, S.rd_shaft_x)


def test_a_hinge_half_a_millimetre_off_still_seats():
    """No page places the hinge: the drawn one, and every hinge 0.5 mm from it in and up, keeps every tray seat row."""
    for di in (-0.5, 0.0, 0.5):
        for du in (-0.5, 0.0, 0.5):
            assert min(S.rd_seat(d2f.HINGE_IN + di, d2f.HINGE_UP + du).values()) >= 0.0, (di, du)
    assert S.seat_drawn_least >= 0.0
    assert min(S.rd_seat(1.0, 0.5).values()) < 0.0          # T-0182's assumed hinge does not hold (T-0255)


def test_the_z_home_case_stands_on_its_holes_line():
    """The slots are on the holes' line (OP's datum); the case's base is 1.5 under it, its mid 1.75 over it. Fails if the case
    is put back where T-0182 drew it, centred on the slots."""
    assert BR.HS_MID == pytest.approx(S.case_mid)
    assert BR.HS_CASE_MID - BR.HS_MID == pytest.approx(1.75)
    body, _ = BR.z_home_switch()
    case_base = body.bounding_box().min.Z + d2f.LUG[2]
    assert case_base == pytest.approx(BR.HS_MID - 1.5, abs=1e-6)
    out = BR.check()
    assert out["z_home_case_z_above_b_mm"] == pytest.approx([S.case_mid + 1.75 - 3.25, S.case_mid + 1.75 + 3.25], abs=0.01)


def test_the_z_home_lever_points_forward_and_rides_the_ceiling_at_travel_height():
    _, at_trip = BR.z_home_switch(tip_above_datum=d2f.OP)
    assert at_trip.bounding_box().min.Y == pytest.approx(S.ZH_A_Y, abs=0.02)          # A at y 179.85: hinge at the rear
    _, travel = BR.z_home_switch()
    lb = travel.bounding_box()
    assert lb.max.Z == pytest.approx(BR.ZH_CEILING, abs=0.02)                          # pressed to the ceiling at travel height
    assert BR.ZH_CEILING - BR.HS_MID - d2f.LEVER_T > d2f.OP                            # and short of its trip there
    assert S.ZH_LINE[0] <= lb.min.Y <= S.ZH_LINE[1]                                    # on the strip with lead-ins


def test_the_nose_is_an_m2_x_8_at_the_read_lever():
    screw = B.nose().bounding_box()
    assert S.NOSE_RD == (2.0, 8.0)
    assert screw.size.Y == pytest.approx(8.0)                                          # fails with the M2 x 6 back
    assert screw.max.Y == pytest.approx(S.rd_tip[0])                                   # its point where the read lever is met


def test_the_tray_lever_is_free_at_rest_and_on_the_nose_when_shut():
    case, pressed = B.seated_switch()
    assert pressed.distance_to(B.nose()) < 0.05
    _, rest = B.seated_switch(slide=S.FLANGE_T + 10.0)
    assert rest.distance_to(B.build_plug()) >= S.rd_free_y - S.PLUG_IN - 1e-6            # never on the plug (T-0228)


def test_the_wall_end_leaf_is_drawn_for_the_read_lever():
    u0, u1 = B.STRIKER[0], B.STRIKER[1]
    assert u1 - u0 == pytest.approx(S.WE_RD_LEAF_T) == pytest.approx(1.8)
    assert u0 == pytest.approx(B.TRIP_U + S.WE_RD_TRIP_X) == pytest.approx(69.5)


def test_the_z_home_screws_can_be_turned_and_the_check_says_when_not(monkeypatch):
    """T-0418: heads on the tower's side for a 1.5 mm key, nuts held from turning. Each thing that would undo it fails the check."""
    BR.z_home_screw_check()
    with pytest.raises(AssertionError, match="to the flat|from the flat"):
        BR.z_home_screw_check(length=12.0)
    with pytest.raises(AssertionError, match="thread in its nut"):
        BR.z_home_screw_check(length=8.0)
    post = BR.box(-45.0, -44.0, 189.0, 194.0, 0.0, 15.0)                      # something beside the ear, in the key's way
    with pytest.raises(AssertionError, match="the post blocks the key's long arm"):
        BR.z_home_screw_check(others={"post": post})
    whole = BR.root_block()
    ribs = BR.box(BR.HS_RIB_X[0] - 0.1, BR.COL_L[0], 180.0, 194.0, BR.HS_FLOOR_TOP, 15.0)
    monkeypatch.setattr(BR, "root_block", lambda: whole - ribs)
    with pytest.raises(AssertionError, match="turns in its channel"):
        BR.z_home_screw_check()


def test_the_feelers_touch_the_ears_top():
    """ADR-0016 Amendment 4 D4: the 1.0 + 0.9 mm feelers lie on a hard face at the beam band's top, 1.9 mm under the lid."""
    assert BR.HS_EAR_TOP == pytest.approx(S.P.BEAM_BAND_MM)
    ear = BR.root_block() & BR.box(*BR.HS_EAR_X, *BR.HS_Y, BR.HS_EAR_TOP - 0.1, BR.HS_EAR_TOP + 5.0)
    bb = ear.bounding_box()
    assert bb.max.Z == pytest.approx(15.0) and bb.size.X == pytest.approx(2.5) and bb.size.Y == pytest.approx(12.8)
