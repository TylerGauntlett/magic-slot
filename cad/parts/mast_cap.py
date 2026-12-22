"""The mast cap (P-027; T-0202 moved it off P-012, the docs lane's first shell piece): what rides the top guide rail (ADR-0016 Amendment 2, B2 and B5; drawn by T-0147).

A printed cap pressed onto the top of the mast's 2020 column. It carries a 2 x 10 mm steel pin, and on the pin two
MR52ZZ bearings (2 x 5 x 2.5 mm) stacked into a 5 mm roller that stands in the top guide rail's downward slot and bears
on the slot's rear lip. Nothing preloads it: the mast always leans backward (2.74 to 3.68 N with the
track motor riding the cart, section_check.py T-0180 and T-0203; 1.98 to 3.14 N without it, part 11).
Beside the roller a backstop tongue stands 0.3 mm in front of the lip, so in a crash the pin gives 0.3 mm and the
tongue takes the load. Two T-shaped prongs slide into the column's front and rear slots from its end, a firm push fit;
the left and right slots are left free for the lift wheels.

Frame: the bin frame with the mast at x = 0 (the cap travels with the cart; the assembly places it at the well).
`in_place(x)` gives the cap, the pin and the two bearings there; `build()` gives the cap turned to print: on its front
face, so the front prong lies on the bed and the prongs' 45 degree flanks and the pin hole print bare. Two undersides hang:
the tongue's front face, 5 mm out from the body, which prints bare within the assumed limit and carries nothing; and the rear
prong's inner face, 5.4 mm wide, 14.7 mm above the bed and held at the body end only, 15 mm out. That one needs support
(lanes/qa/supports.md); clean it flat, because it slides into the column 0.2 mm above the slot's floor. Every number comes from lanes/mech/section_check.py through retriever_envelope.py, or is named here.
"""
import sys
from pathlib import Path

from build123d import Align, Axis, Cylinder, Polygon, Pos, extrude

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent):                     # cad/parts, and cad/ for the bought-part models
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import retriever_envelope as R   # noqa: E402  the mast, the section check (R.S) and the shell (R.B)

B, S = R.B, R.S
MAST_Y, TOP = R.MAST_Y, R.MAST_Z1                    # 229 the column's axis; 172 its top (236 mm column) [derived]
BODY_TOP = S.CAP_BODY_TOP                            # 177.8: the cap's body, and the foot of the roller [derived] section_check.py
HALF = 7.5                                           # mm half the body along the wall: narrower than the column (B5)
TONGUE_HALF = R.CAP_HALF                             # 8.0 mm: the tongue along the wall, 16 mm (section_check.py TONGUE)
PIN_Y = MAST_Y + 0.5                                 # 229.5: the pin 0.5 mm behind the axis, so the roller meets the rear lip (B5)
PIN_D, PIN_L = S.PIN_D, S.PIN_L                      # 2 x 10 mm [verified, section_check.py]
PIN_Z0 = BODY_TOP - (PIN_L - S.BRG_N * S.BRG_W)      # 172.8: pressed 5 mm into the cap, its top flush with the upper bearing
BRG_OD, BRG_ID, BRG_W, BRG_N = S.BRG_OD, S.BRG_ID, S.BRG_W, S.BRG_N   # MR52ZZ 5 x 2 x 2.5 mm [verified, section_check.py]
LIP_Y = MAST_Y + B.RAIL_SLOT / 2                     # 232: the rear lip's edge, where the roller runs
BACKSTOP = 0.3                                       # mm the tongue's rear face stands in front of the lip (B2; 0.2 until T-0248):
                                                     # 0.15 left at the ends of travel after the lip beds in 0.15 (ADR-0016 C6 item 5)
TONGUE_Y = (MAST_Y - S.TONGUE[1] / 2 + 0.5, LIP_Y - BACKSTOP)   # 227.2 to 231.7 (B5)
WELL_D = 5.6                                         # mm the well in the tongue round the roller (B5)
_C, _MIN = Align.CENTER, Align.MIN
RELIEF = (3.0, 0.3)                                  # mm a boss under the lower bearing's inner ring, and how high: the outer ring
                                                     # turns 0.3 mm clear of the cap [assumed]
PRONG_Z0 = TOP - 15.0                                # 157: the prongs reach 15 mm into the column (B5)
FIT = B.FIT                                          # 0.2 mm a side [assumed] until B-003
HOLE_D = PIN_D                                       # the pin's hole is drawn at the pin's size; a press fit relies on the A1
                                                     # printing small holes about 0.1 mm under size [assumed], B-003 checks it

# The column's slot as cad/bought/vslot2020.py draws it, as depth from the face and half width: opening 3.0 [verified],
# lip 1.8, cavity 5.5 for 1.6 mm then 45 degrees to the floor at 5.5 [assumed there]. The prong stays FIT inside it.
_SLOT_HALF, _LIP, _CAV_HALF, _CAV_WALL, _DEPTH = 3.0, 1.8, 5.5, 1.6, 5.5


def prong_profile():
    """(depth from the column face, half width) of a prong's T section, all 45 degree flanks: prints on either face."""
    d1 = _LIP + FIT                                  # 2.0: past the lip
    w0 = _SLOT_HALF - FIT                            # 2.8: through the slot's opening
    w1 = 4.4                                         # flange: reaches 1.4 mm under each lip
    d2 = d1 + (w1 - w0)                              # 3.6: widened at 45 degrees
    floor = _DEPTH - FIT                             # 5.3: and narrowed at 45 degrees to 0.2 above the slot's floor
    return [(0.0, w0), (d1, w0), (d2, w1), (floor, w1 - (floor - d2))]


def _prong(face_y, inward):
    """A prong in the column slot whose face is the plane y = face_y; `inward` is +1 or -1 (toward the column's axis)."""
    prof = prong_profile()
    pts = [(w, face_y + inward * d) for d, w in prof] + [(-w, face_y + inward * d) for d, w in reversed(prof)]
    return Pos(0, 0, PRONG_Z0) * extrude(Polygon(*B._ccw(pts), align=None), TOP - PRONG_Z0)


def cap():
    """The printed cap in place, mast at x = 0."""
    y0, y1 = MAST_Y - B.RAIL / 2, MAST_Y + B.RAIL / 2
    c = B.box(-HALF, HALF, y0, y1, TOP, BODY_TOP)
    c += _prong(y0, +1) + _prong(y1, -1)
    tongue = B.box(-TONGUE_HALF, TONGUE_HALF, *TONGUE_Y, BODY_TOP, BODY_TOP + BRG_N * BRG_W)
    tongue -= Pos(0, PIN_Y, BODY_TOP) * Cylinder(WELL_D / 2, BRG_N * BRG_W, align=(_C, _C, _MIN))
    c += tongue
    c -= Pos(0, PIN_Y, BODY_TOP - RELIEF[1]) * Cylinder(WELL_D / 2, RELIEF[1], align=(_C, _C, _MIN))
    c += Pos(0, PIN_Y, BODY_TOP - RELIEF[1]) * Cylinder(RELIEF[0] / 2, RELIEF[1], align=(_C, _C, _MIN))
    c -= Pos(0, PIN_Y, PIN_Z0) * Cylinder(HOLE_D / 2, BODY_TOP - PIN_Z0 + 0.01, align=(_C, _C, _MIN))
    return c


def pin():
    """The 2 x 10 mm dowel pin in place: cad/bought/dowel.py."""
    from bought import dowel
    return Pos(0, PIN_Y, PIN_Z0) * dowel.build(PIN_D, PIN_L)


def bearings():
    """The two MR52ZZ bearings in place, lower first: cad/bought/mr52zz.py."""
    from bought import mr52zz
    return [Pos(0, PIN_Y, BODY_TOP + k * BRG_W) * mr52zz.build() for k in range(BRG_N)]


def in_place(x=0.0):
    """{"mast_cap", "follower_pin", "follower_bearing_lower", "follower_bearing_upper"}: each solid with the mast at x."""
    out = {"mast_cap": cap(), "follower_pin": pin()}
    out.update(zip(("follower_bearing_lower", "follower_bearing_upper"), bearings()))
    return {k: Pos(x, 0, 0) * v for k, v in out.items()}


def build():
    """Turned to print: lying on its front face (y = 219 down), lowest face on z = 0."""
    c = cap().rotate(Axis.X, 90)                     # y becomes z: the front face (y = 219) goes down
    b = c.bounding_box()
    return Pos(-b.center().X, -b.center().Y, -b.min.Z) * c


if __name__ == "__main__":
    for k, v in in_place().items():
        bb = v.bounding_box()
        print(f"{k}: x {bb.min.X:.2f} to {bb.max.X:.2f}, y {bb.min.Y:.2f} to {bb.max.Y:.2f}, z {bb.min.Z:.2f} to {bb.max.Z:.2f}, "
              f"{v.volume:.1f} mm3")
    p = build().bounding_box().size
    print(f"as printed: {p.X:.1f} x {p.Y:.1f} x {p.Z:.1f} mm")
