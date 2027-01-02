"""B-003's rack-tooth test (T-0599): TC-10 carries the base's own teeth, the hook loads the top one where the pinion does, and the page asks for
the weights section_check.py gives today."""
import math
import re
import sys
from pathlib import Path

import pytest
from build123d import Pos

ROOT = Path(__file__).resolve().parents[2]
for _p in ("cad/coupons", "cad/parts"):
    sys.path.insert(0, str(ROOT / _p))
import _rack_teeth as T  # noqa: E402
import bin_shell as B  # noqa: E402

K = T.K
PAGE = ROOT / "human" / "bench" / "B-003-tolerance-coupon.md"


@pytest.fixture(scope="module")
def pieces():
    return T.coupon(), T.hook()


def _along(part, d):
    """`part` moved `d` mm the way the weight pulls."""
    return Pos(-d * T._c, -d * T._s, 0) * part


def test_the_coupon_is_a_piece_of_the_drawn_base(pieces):
    """Floor, curb and teeth against bin_shell's base 1, at three teeth in its middle: nothing more, nothing less."""
    assert T.FLOOR == B.SHELL
    first = 33                                                         # the piece's lowest tooth, counted in the base
    x0 = first * K.PITCH
    at = Pos(x0 + T.X_TIP, K.TIP_Y, 0) * pieces[0]
    zone = B.box(x0, x0 + T.N_TEETH * K.PITCH, K.CURB_Y0, K.TIP_Y, 0, T.FACE_TOP)
    base = B.build_base() & zone
    mine = at & zone
    assert B._vol(mine) == pytest.approx(B._vol(base), abs=0.01)
    assert B._vol(mine & base) == pytest.approx(B._vol(base), abs=0.01)


def test_the_weight_hangs_on_the_tip_corner_and_nowhere_else(pieces):
    coupon, hook = pieces
    for x, y in (T.HOLE_UP, T.HOLE_DOWN):                              # both cords on one line through the corner, which is at 0, 0
        assert x * T._s - y * T._c == pytest.approx(0, abs=1e-9)
    assert B._vol(coupon & hook) < 1e-6
    sunk = _along(hook, 0.02) & coupon                                 # 0.02 mm down: what touches first
    b = sunk.bounding_box()
    assert B._vol(sunk) > 0
    assert b.max.Y < 1e-6 and b.min.Y > -0.35 and b.min.X > -0.05      # the top tooth's tip, no other tooth
    assert b.size.Z == pytest.approx(K.S.PIN_FACE, abs=0.1)            # as wide as the pinion
    assert (b.min.Z + b.max.Z) / 2 == pytest.approx(T.MID_Z, abs=0.01)
    for d in (0.6, -0.9):                                              # seated further in or out by eye: it still meets the corner only
        seated = Pos(d * T._s, -d * T._c, 0) * hook
        assert B._vol(coupon & seated) < 1e-6, d
        b = (_along(seated, 0.02) & coupon).bounding_box()
        assert b.max.Y < 1e-6 and b.min.Y > -0.35 and b.min.X > -0.05, d


def test_the_weight_strains_the_root_as_the_pinion_does():
    push = 33.0
    assert T.stress(push / math.cos(math.radians(K.PRESSURE_DEG)), K.PRESSURE_DEG) == pytest.approx(T.S.rk_mpa(push))    # at the pinion's own angle
    assert T.stress(T.weight_n(push)) == pytest.approx(T.S.rk_mpa(push))
    assert T.LEAN - K.PRESSURE_DEG >= 4.0                              # or the nose can land further in than the tip


def test_the_page_asks_for_todays_weights_and_the_pieces_carry_them():
    page = PAGE.read_text(encoding="utf-8")
    for what, minutes in (("steady", "10 minutes"), ("blow", "1 minute")):
        push, kg = T.weights()[what]
        ask = math.ceil(kg * 10 - 1e-6) / 10
        assert f"{ask:.1f} kg ({ask * 2.20462:.1f} lb)" in page, f"{what}: section_check.py now gives {ask:.1f} kg; B-003 says otherwise"
        assert f"**{ask:.1f} kg for {minutes}**" in page
        assert re.search(rf"\b{push:.0f} N \({push / 9.81:.1f} kg\)", page), f"{what}: the push is {push:.0f} N"
        for where, mpa in T.skin_mpa((ask + 0.5) * 9.81).items():      # the page lets the heavy one be 0.5 kg over
            assert mpa <= 1.05 * T.S.PRINT_MPA, f"{where} carries {mpa:.1f} MPa with its skin alone"
    assert f"design {2 * K.PITCH + 2 * T.TIP:.2f} mm" in page


def test_the_pages_drawing_is_of_these_pieces(pieces):
    num = lambda t: [float(n) for n in re.findall(r"-?\d+\.\d", t)]
    old, new = (ROOT / "cad" / "coupons" / "rack_teeth.svg").read_text(encoding="utf-8"), T.picture(pieces)
    assert len(num(old)) == len(num(new)) and num(old) == pytest.approx(num(new), abs=0.3), "run python3 cad/coupons/_rack_teeth.py --picture"
