"""The cart's wall-end switch on its web, against the end cap's striker leaf (T-0305, ICD-01 section 6): where the manifest puts
it, that its slots hold every switch the datasheet allows, and that the checks which hold the pair can fail."""
import sys
from pathlib import Path

import pytest

CAD = Path(__file__).resolve().parents[1]
for p in (CAD, CAD / "parts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import assembly  # noqa: E402
import bin_shell as B  # noqa: E402
import retriever_envelope as R  # noqa: E402
import track_motor_mount as TM  # noqa: E402
from bought import d2f  # noqa: E402

S = TM.S


def test_the_switch_its_lever_and_the_web_are_in_the_manifest_and_ride_the_cart():
    parts, instances, solids = assembly._retriever(B.P)
    inst = {i["id"]: i for i in instances}
    for name in ("wall_end_switch", "wall_end_lever"):
        assert inst[name]["moves_with"] == ["X"] and inst[name]["module"] == "retriever"
        assert parts[name]["kind"] == "bought" and parts[name]["model"]["bom_id"] == "S-015"
    lo, hi = parts["wall_end_switch"]["bbox_mm"]
    at = inst["wall_end_switch"]["position_mm"]
    case = [at[k] + lo[k] for k in range(3)] + [at[k] + hi[k] for k in range(3)]
    assert case[1] == pytest.approx(230.1) and case[4] == pytest.approx(235.9)            # ICD-01 section 6: y, z of the case
    assert case[2] == pytest.approx(-14.8) and case[5] == pytest.approx(-2.0)
    assert case[0] == pytest.approx(R.X_WELL + 93.7 - 1.5 - d2f.LUG[2])                   # the holes' line at X +93.7, lugs toward the tower
    mount = parts["track_motor_mount"]
    y0, y1 = R.WE_WEB_Y
    assert B._vol(TM.mount() & B.box(R.WE_X0, R.WE_WEB_X1, y0, y1, S.WE_TOP_Z - 0.5, S.WE_TOP_Z)) > 0.9 * (R.WE_WEB_X1 - R.WE_X0) * (y1 - y0) * 0.5   # the web reaches the case's top
    assert inst["track_motor_mount"]["position_mm"][2] + mount["bbox_mm"][1][2] == pytest.approx(R.MF_Z1)   # and goes on up as the mast loop's foot's post (T-0406)
    assert max(b - a for a, b in zip(*mount["bbox_mm"])) <= 250.0


def test_the_striker_works_the_lever_inside_its_travel():
    out = TM.wall_end()
    assert out["lever_to_leaf_at_last_column_mm"] > 0                                     # not touched where a pocket is served
    assert out["lever_met_before_trip_mm"] > 0
    assert out["lever_past_trip_at_measure_wall_stop_mm"] <= d2f.OT_MIN
    assert out["leaf_bend_at_hard_stop_mm"] == pytest.approx(S.WE_RD_STOP_PAST - d2f.OT_MIN)
    assert min(out["leaf_to_web_at_hard_stop_mm"].values()) >= 0.5
    # a switch at the very bottom of the sheet's OP lets the leaf reach its case, 0.2 mm early at most: the leaf bends
    assert min(v for row in out["switch_spread"].values() for v in row["leaf_to_case_mm"].values()) == pytest.approx(-0.2, abs=0.01)


def test_the_check_fails_when_the_leafs_corner_is_not_relieved(monkeypatch):
    monkeypatch.setattr(B, "LEAF_RELIEF", (B.STRIKER[2], -15.0))                          # the leaf as T-0254 drew it: full width to its top
    with pytest.raises(AssertionError, match="0.5 mm of the web"):
        TM.wall_end()


def test_the_check_fails_when_the_slots_are_too_short(monkeypatch):
    monkeypatch.setattr(S, "WE_RD_SLOT", 2.5)
    with pytest.raises(AssertionError, match="cannot be set"):
        TM.wall_end()


def test_the_check_fails_with_a_screw_that_reaches_the_motor(monkeypatch):
    monkeypatch.setattr(TM, "WE_SCREW_L", 12.0)
    with pytest.raises(AssertionError, match="screw meets the motor|screw_end_to_motor|assert"):
        TM.wall_end()


def test_the_relief_leaves_the_leaf_whole_where_the_lever_pushes_it():
    assert B.LEAF_RELIEF[1] > S.rd_we_tip_z + 0.5                                         # everything cut is over A
    leaf = B.striker_box()
    below = leaf & B.box(-1e3, 1e3, 0, 300, B.STRIKER[4], B.LEAF_RELIEF[1])
    assert B._vol(below) == pytest.approx(1.8 * 8.0 * (B.LEAF_RELIEF[1] - B.STRIKER[4]), rel=1e-6)
    assert leaf.bounding_box().max.Z == pytest.approx(S.LEAF_TOP)
