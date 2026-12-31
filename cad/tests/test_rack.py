"""The track rack's rounded roots (T-0561): on every base that carries teeth, and clear of the bought pinion at the closest
its axis comes, joints between bases included. `_rack.verify()` holds the clearance in every build; here it must be able to fail."""
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "parts"))
import bin_shell as B  # noqa: E402

K = B._rack


def test_the_pinion_clears_the_rounded_root_at_the_closest_axis():
    out = K.verify(B.W)
    assert out["root_radius_mm"] == K.ROOT_R == 0.3
    assert K.ROOT_CLEAR_MIN < out["pinion_to_rounded_root_at_closest_mm"] < K.root_clearance(0.0)
    assert K.root_clearance() < K.root_clearance(r=0.05)              # the rounding is what the tooth comes near


def test_the_check_fails_when_the_axis_comes_too_near(monkeypatch):
    assert K.root_clearance(0.6) < K.ROOT_CLEAR_MIN                   # 0.34 mm is what section_check.py allows
    assert K.root_clearance(0.95) <= 0                                # the tip is on the floor
    monkeypatch.setattr(K.S, "centre_err", 0.6)
    with pytest.raises(AssertionError, match="of a rounded root"):
        K.verify(B.W)


def test_two_roundings_keep_a_flat_the_joint_cannot_close(monkeypatch):
    monkeypatch.setattr(K, "ROOT_R", 0.38)
    with pytest.raises(AssertionError, match="between two roundings"):
        K.verify(B.W)


@pytest.mark.parametrize("width, end, first, teeth", [(B.W, None, 0.0, K.TEETH), (B.CAP, "cap", B.CAP - B.STUB_L, B.STUB_TEETH)])
def test_every_base_with_teeth_has_them_rounded(width, end, first, teeth):
    base = B.build_base(width=width, end=end) if end else B.build_base()
    z = (B.SHELL + 6.0, B.SHELL + 7.0)
    half = K.tooth_half_width(K.ROOT_Y)
    for k in (0, teeth // 2, teeth - 1):
        for side in (-1, 1):
            corner = first + (k + 0.5) * K.PITCH + side * half        # the sharp corner; 0.05 mm out into the gap must be plastic
            x0, x1 = sorted((corner, corner + side * 0.05))
            assert B._vol(base & B.box(x0, x1, K.ROOT_Y, K.ROOT_Y + 0.02, *z)) == pytest.approx(0.05 * 0.02, rel=0.01), (k, side)
