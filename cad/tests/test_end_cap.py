"""The end cap as ADR-0027 Amendments 1 and 2 have it (T-0191): 82 mm wide, the rack's 22-tooth stub, the striker leaf and
the stop face in its base, no rail in it; and the checks in bin_shell.verify() that hold it must be able to fail."""
import re
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "parts"))
import bin_shell as B  # noqa: E402


@pytest.fixture(scope="module")
def wall():
    w = B.wall_assembly()
    return {t: s for t, _, s in w}, {t: B.SAME_KIND.get(p, p) for t, p, _ in w}


def test_the_cap_is_the_width_icd01_and_adr0027_state():
    icd = (ROOT / "docs" / "interfaces" / "ICD-01-mechanical.md").read_text()
    row = re.search(r"^\| End cap \| \*\*(\d+(?:\.\d+)?) mm wide\*\*", icd, re.M)
    adr = (ROOT / "docs" / "decisions" / "ADR-0027-wall-grows-by-columns.md").read_text()
    assert row and float(row.group(1)) == B.CAP == B._S.CAP_W_0027
    assert f"the end cap is **{B.CAP:.0f} mm wide**" in adr
    # the twin still says ADR-0016's 50 until sim takes the proposed change; when it does, it must say 82
    assert B.P.ENCLOSURE_ENDCAP_MM in (50.0, B.CAP)
    assert B.OUTSIDE[0] == B.TOWER + B.P.BLOCKS_WIDE * B.W + B.CAP == 850.0


def test_the_cap_checks_pass_and_report(wall):
    at, kind = wall
    out = B._cap_checks(at, kind)
    assert out["cap_stub_teeth"] == 22 and abs(out["cap_stub_mm"] - 68.87) < 0.01
    assert abs(out["cap_leaf_face_into_cap_mm"] - 69.5) < 1e-6 and abs(out["cap_stop_face_x"] - 726.5) < 1e-6   # leaf face 69.5 for the read lever (T-0255, T-0254)


@pytest.mark.parametrize("broken, message", [
    ("no_leaf", "striker leaf"),
    ("saddle", "saddle or a stop"),
    ("stub_short", "no stub tooth"),
    ("no_stop", "no stop face"),
    ("in_keep_out", "only the leaf"),
])
def test_the_cap_checks_fail_when_broken(wall, broken, message):
    at, kind = wall
    face = B.P.BLOCKS_WIDE * B.W
    cap = at["cap_base"]
    u0, u1, y0, y1, z0, z1 = B.STRIKER
    s0, _, sy0, sy1, sz0, sz1 = B.STOP_FACE
    inner = face + B.CAP - B.SHELL
    if broken == "no_leaf":
        cap = cap - B.box(face + u0 - 0.1, face + u1 + 0.1, y0 - 0.1, y1 + 0.1, z0 + 0.01, z1 + 0.1)
    elif broken == "saddle":
        cap = cap + B.box(inner - 20.0, inner, B.TRACK_Y - 10.0, B.TRACK_Y + 10.0, -B.BASE_H + B.SHELL - 0.01, -B.BASE_H + B.TRACK_Z0)
    elif broken == "stub_short":
        cap = cap - B.box(face + 60.0, face + 70.0, B._rack.ROOT_Y, B._rack.TIP_Y + 0.1, -B.BASE_H, 0)
    elif broken == "no_stop":
        cap = cap - B.box(face + s0 - 0.01, inner + 0.001, sy0 - 0.1, sy1 + 0.1, sz0 - 0.1, sz1 + 0.1)
    elif broken == "in_keep_out":
        cap = cap + B.box(face + 40.0, face + 45.0, 230.0, 235.0, -B.BASE_H + B.SHELL - 0.01, -30.0)
    with pytest.raises(AssertionError, match=message):
        B._cap_checks({**at, "cap_base": cap}, kind)


def test_the_cap_base_prints_flat_and_under_the_bed():
    size = B.PIECES["bin_cap_base"]().bounding_box().size
    assert max(size.X, size.Y, size.Z) <= 250.0
