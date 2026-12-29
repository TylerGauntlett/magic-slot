"""The lip lands before the rest of the head at every place the calibration comes down (T-0517): `cad/parts/_head_scan.py`.

The places are those of the job itself (`simulation/twin/calibrate.py`), run on the twin with cad's solids for a head. The twin's own
test of this (`simulation/twin/test_calibration.py`, T-0516) uses boxes; this one fails here when a part of the head is redrawn.
About half a minute.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT / "cad", ROOT / "cad" / "parts", ROOT / "simulation" / "twin"):
    sys.path.insert(0, str(p))
import _head_scan as HS  # noqa: E402
import pick_head as PH  # noqa: E402
import pocket_study as PS  # noqa: E402
import as_built as B  # noqa: E402
import calibrate as C  # noqa: E402
import params as P  # noqa: E402

# Every place of ICD-03 section 6 (b): the two flat touches, then the walls each row reaches, each met on its land and on its slope
WALLS = {"rear": ("x-", "x+", "y+"), "front": ("x-", "x+", "y-")}
PLACES = {(touch, row, on) for row, walls in WALLS.items() for touch, ons in
          (("centre", ("floor", "pile")), ("wall top", ("land",)), *((w, ("land", "slope")) for w in walls)) for on in ons}


def faults(scan):
    return {k: v for k, v in scan.items() if v[0] < HS.SCAN_BAR}


def test_the_lip_lands_first_everywhere_the_calibration_comes_down():
    scan, stopped = HS.calibration_scan()
    assert set(scan) == PLACES, "the job goes somewhere new, or no longer goes where ICD-03 section 6 (b) says"
    assert not faults(scan), "a part of the head lands before the cup's lip, or within SCAN_BAR of it"
    assert not stopped


def test_the_pocket_under_the_scan_is_cads():
    """The twin's drawn walls, which the scan stands on, against pocket_study.py."""
    for (axis, _), w in B._exact_walls().items():
        half = (PS.POCKET_W if axis == "x" else PS.POCKET_L) / 2
        assert (w.edge, w.height) == pytest.approx((half + PS.LEAD_IN, PS.LEAD_H))
    assert P.POCKET_WALL_TOP_MM == pytest.approx(PS.HEIGHT, abs=0.02) and P.POCKET_FLOOR_MM == PS.FLOOR
    assert (P.PITCH_X_MM, P.PITCH_Y_MM) == (PS.PITCH_X, PS.PITCH_Y)


class BeforeT0516(C.Job):
    """Where the search went before T-0516, kept to show what this check is for: from the drawn mid-slope toward the wall."""

    def edge(self, pid, axis, side, top, floor=None):
        if axis == "x" and self.post_lands(pid, side):
            return None
        s = side * C.start(axis)
        for _ in range(8):
            z = self.touch(pid, s if axis == "x" else 0.0, s if axis == "y" else 0.0)
            kind = z is not None and self.kind(z, top, floor)
            if kind in (False, "slope"):
                return None
            s += side * C.STEP if kind == "floor" else -side * C.STEP
        return None


def test_it_fails_on_the_search_before_t_0516():
    """As drawn, no error anywhere: the first try goes down beside the wall, and in both rows a part of the head lands first."""
    bad = faults(HS.calibration_scan(BeforeT0516, drawn_only=True)[0])
    beside = {k for k in bad if k[2] in ("floor", "pile")}
    assert {(k[0], k[1]) for k in beside} >= {(w, row) for row, walls in WALLS.items() for w in walls}
    assert min(v[0] for v in bad.values()) < -10.0, "over an empty pocket the head's body or a post stands on the wall"


class TouchesEndWalls(C.Job):
    def post_lands(self, pid, side):
        return False


def test_it_fails_on_a_wall_with_no_pocket_beyond_it():
    """The first column's outer wall, which the job leaves alone: a peel post lands on the end wall's land (`scan_clearance()`). The
    last column's is out of the reach."""
    bad = faults(HS.calibration_scan(TouchesEndWalls, drawn_only=True)[0])
    assert bad and {k[0] for k in bad} == {"x-"}
    assert {P.Wall(3).position(at[0])[0] for _, _, at in bad.values()} == {0}


def test_a_lower_part_of_the_head_is_found(monkeypatch):
    """The scan reads the solids as they are now: the spring's tube drawn 4 mm longer lands first."""
    monkeypatch.setattr(PH, "TUBE_Z0", PH.TUBE_Z0 - 4.0)
    assert faults(HS.calibration_scan(drawn_only=True)[0])


def test_a_post_passes_outside_the_rigs_pocket():
    """B-002 step 11b touches the slopes of one pocket on its own (P-005): its long wall must end before a post comes down on it."""
    assert PH.rig_reach(PS.LEAD_H + 0.01) >= PH.RIG_OUT_X + 1.0
    assert PH.RIG_OUT_X >= PS.POCKET_W / 2 + PS.LEAD_IN + PS.MIN_OUTER_LAND, "no room left for a wall with a lead-in"
