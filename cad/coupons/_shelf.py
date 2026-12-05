"""B-005 shelf-joint coupon (T-0095): one pocket column of two real storage bins, joined the way the machine joins them.

Why one column and not two whole bins: the upper bin stands on the lower bin's front lintel and three wedge clips
(finding T-0067), and since ADR-0016 Amendment 1 a 3 mm web on each land between front pockets stiffens the neck
under the lintel (finding T-0093). Cut along the land at x = 72, a bin's first third holds one whole pocket column,
one whole clip and half of the web on that land. That third is the softest of the three (the middle third has a whole
web, the end thirds half of one each), so a pass here is a pass for the bin. Loaded with 100 real cards in each of its
two pockets it carries the same moment per millimetre of width as a full bin (see `load_report()`), so no weights
and no lever have to be improvised, and it fits one A1 plate.

The pieces are cut from `bin_shell.build_shell()` itself, so the coupon follows the bin's geometry when it changes.
Two things are added that the bin does not have:

  * the land web, until T-0121 draws it in `bin_shell._lintel()`; `_web()` checks whether the bin already has it
    and adds nothing if so (T-0121 then only re-locks `cad/coupons/manifest.lock.json`);
  * measuring pads on the outside of the x = 0 side: one under the upper piece and one on the lower piece at the
    rear-row centre (y = 145.5) and at the back edge (y = 192). The gap between a pair is read with the inside jaws
    of calipers. They stand outside the joint and carry nothing but the calipers' push.

Frame: the bin frame of `bin_shell.py` (x along the front, y back from the pocket block, z up from the underside).
"""
import sys
from pathlib import Path

_PARTS = Path(__file__).resolve().parents[1] / "parts"
if str(_PARTS) not in sys.path:
    sys.path.insert(0, str(_PARTS))
import bin_shell as B  # noqa: E402

from build123d import Pos  # noqa: E402

CELL_X = (0.0, B.PX)          # mm the first pocket column, cut along the centre of the land at x = 72
WEB_T = 3.0                   # mm land web thickness (finding T-0093, ADR-0016 Amendment 1) [assumed]
WEB_X = B.PX                  # mm the land the coupon cuts through; its web is halved by the cut
PAD_Y = (B.POCKET_Y[1], B.D - 2.0)   # mm rear-row centre 145.5 and the back edge (2 mm in from 194, so the pad is whole)
PAD_OUT, PAD_LEN, PAD_T = 9.0, 10.0, 3.0   # mm how far a pad stands out from the side, its length along y, its thickness
GAP_NOMINAL = B.H - B.WALL_H  # 59.19 mm between the pads when nothing bends


def _web():
    """The 3 mm web on the land at x = WEB_X, from the pocket walls' top up into the lintel's sloped underside."""
    rise = B.LINTEL_Y - B.MOUTH_Y
    web = B.prism_x([(B.MOUTH_Y, B.WALL_H), (B.LINTEL_Y, B.WALL_H), (B.LINTEL_Y, B.NECK_TOP + rise),
                     (B.MOUTH_Y, B.NECK_TOP)], WEB_X - WEB_T / 2, WEB_X + WEB_T / 2)
    probe = B.box(WEB_X - WEB_T / 2, WEB_X + WEB_T / 2, B.MOUTH_Y + 1.0, B.LINTEL_Y - 1.0, B.WALL_H + 0.5, B.NECK_TOP - 0.5)
    has_web = B._vol(B._lintel() & probe) > 0.9 * B._vol(probe)
    return None if has_web else web


def _cell(z0, z1):
    return B.box(CELL_X[0], CELL_X[1], -B.SHELL, B.D, z0, z1)


def _corbel(y, z_top):
    """A pad on the lower piece's side wall, standing out in -x, with a 45 degree gusset under it so it prints."""
    pts = [(-PAD_OUT, z_top), (0.0, z_top), (0.0, z_top - PAD_T - PAD_OUT), (-PAD_OUT, z_top - PAD_T)]
    return B.prism_y([(x, z) for x, z in pts], y - PAD_LEN / 2, y + PAD_LEN / 2)


def lower_in_place():
    """The lower bin's first column: pocket block, front wall, neck, web and lintel, as it sits in the wall."""
    body = B.build_shell() & _cell(0.0, B.H + B.TONGUE_H)
    web = _web()
    if web is not None:
        body += web & _cell(0.0, B.H)
    for y in PAD_Y:
        body += _corbel(y, B.WALL_H)
    return body


def upper_in_place():
    """The upper bin's first column up to its pocket walls' top (its own lintel carries nothing here), seated at z = H."""
    body = B.build_shell() & _cell(0.0, B.WALL_H)
    for y in PAD_Y:
        body += B.box(-PAD_OUT, 0.0, y - PAD_LEN / 2, y + PAD_LEN / 2, 0.0, PAD_T)
    return Pos(0, 0, B.H) * body


def clip_in_place():
    return Pos(B.CLIP_X[0], 0, B.H) * B.build_clip()


def load_report():
    """Moments about the middle of the front wall: the coupon with 0, 100 and 200 cards against a third of a full bin."""
    g = 9.81
    upper = upper_in_place()
    pads = sum(B._vol(B.box(-PAD_OUT, 0.0, y - PAD_LEN / 2, y + PAD_LEN / 2, B.H, B.H + PAD_T)) for y in PAD_Y)
    up_n = (upper.volume - pads) / 1000 * B.PLA_G_CM3 / 1000 * g
    up_arm = upper.center().Y + B.SHELL / 2
    card_n = 100 * B.CARD_G / 1000 * g
    front_arm, rear_arm = B.POCKET_Y[0] + B.SHELL / 2, B.POCKET_Y[1] + B.SHELL / 2
    m = {"empty": up_n * up_arm, "front pocket full": up_n * up_arm + card_n * front_arm,
         "both pockets full": up_n * up_arm + card_n * (front_arm + rear_arm)}
    whole = B.build_shell()
    bin_n = whole.volume / 1000 * B.PLA_G_CM3 / 1000 * g
    bin_arm = whole.center().Y + B.SHELL / 2
    third_full = (bin_n * bin_arm + 3 * card_n * (front_arm + rear_arm)) / 3
    third_empty = bin_n * bin_arm / 3
    return {"coupon_upper_g": round(up_n / g * 1000, 1), "coupon_upper_arm_mm": round(up_arm, 1),
            "coupon_moment_Nm": {k: round(v / 1000, 3) for k, v in m.items()},
            "third_of_bin_moment_Nm": {"empty": round(third_empty / 1000, 3), "full": round(third_full / 1000, 3)},
            "full_ratio_coupon_to_bin": round(m["both pockets full"] / third_full, 3)}


def _on_plate(shape):
    b = shape.bounding_box()
    return Pos(-b.min.X, -b.min.Y, -b.min.Z) * shape


if __name__ == "__main__":
    lo, up = lower_in_place(), upper_in_place()
    print("web added here:", _web() is not None)
    print("lower", B._bb(lo), f"{lo.volume / 1000:.1f} cm3")
    print("upper", B._bb(up), f"{up.volume / 1000:.1f} cm3")
    print("overlap lower/upper mm3:", round(B._common(lo, up), 3))
    print("overlap clip/lower, clip/upper mm3:", round(B._common(clip_in_place(), lo), 3), round(B._common(clip_in_place(), up), 3))
    for k, v in load_report().items():
        print(k, v)
