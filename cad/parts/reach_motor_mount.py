"""The reach motor mount (P-029; ADR-0016 Amendment 3 C7 item 1, drawn by T-0248): one print, a plate on the NEMA 11's face
and a flange down the root block's side face.

Frame: retriever_envelope.py's lift frame: x from the mast centre (+ toward the cap), y the bin frame, z from b (the
underside of the beam band). It rides the lift.

  plate    4.5 mm, b - 12 to b - 7.5, x 32.5 to 64.2 and y 196.0 to 225.7: the motor hangs under it on four M2.5, the
           front pair socket heads standing on the plate (ISO 4762), the back pair countersunk (ISO 7046); a blind recess
           22.4 x 2.0 from the underside takes the motor's pilot and an 8 mm hole lets the shaft through to the pulley
           A notch in its inner edge, 1.25 deep over y 213.5 to 218.5, passes the bought lift plate's corner, which stands to
           x 32.75 and b - 10 (T-0338)
  tongue   x 64.0 to 66.0, y 202.5 to 215.5, b - 31.7 up to the plate's top: the mast loop's moving end link is tied to it by two
           cable ties in its nicks (T-0406); 1.3 mm beside the motor, so a tie passes behind it. A 5 mm
           hole below the ties lets the driver through to the flange's rear screw
  tab      x 64.2 to 74, y 196.0 to 201.5, as thick as the plate, in front of the chain: the tube and the six wires that go on to the beam's root
           lie on it and on the plate, one cable tie round tab and cables, flush in its two nicks (T-0443)
  flange   x 28.0 to 32.5, y 196.0 to 209.5, b - 30 up to the plate's top, against the root block's side face (x 28):
           2 x M2.5 x 10 ISO 7046 countersunk along -x at y 199.5 and 206.0, b - 25.5, into nuts in slots from the root
           block's underside (beam_root.py). The root block is not extended (C6's lap is gone)

Every figure is imported from lanes/mech/section_check.py block "T-0246" through retriever_envelope.py (`S`); what this file
adds is named with its tag. The belt pulls the motor toward -x, so the flange is pressed onto the block and the screws take
only the moment (section_check.py "T-0246 mount joint"). Assembly order: the flange goes onto the root block first (the
motor, once on, stands 2 mm in front of the flange's screw heads), then the motor onto the plate from below.

`check()` proves: the mount sits inside its two envelopes, shares no volume with the root block, the motor, its shaft or the
pulley; its flange lies on the block's side face and the motor's face on its underside; its holes line up with the motor's
and with the block's; the pilot fits the recess. `build()` gives it in print orientation.
"""
import math
import sys
from pathlib import Path

from build123d import Align, Cone, Cylinder, Pos, Rot

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import retriever_envelope as R   # noqa: E402

S, B = R.S, R.B
from bought import gt2_16t, nema11  # noqa: E402

# --- from section_check.py (block T-0246) -------------------------------------------------------------------------
X0, X_FACE, X1 = S.MOUNT_LAP[0], S.MOUNT_LAP[1], S.MOUNT_X1        # 28.0 flange's back, 32.5 its face, 64.2 the plate's far side
Y0, Y_FL, Y1 = S.MOUNT_LAP[2], S.MOUNT_LAP[3], S.MOUNT_Y1          # 196.0, 209.5 the flange's back edge, 225.7 the plate's
Z_FACE, Z_TOP, Z_FL = S.R11_FACE, S.mount_top, S.FLANGE_Z0         # b - 12 the motor's face, b - 7.5, b - 30
MOT = (S.mot_xc, S.mot_yc)                                         # (48.6, 210.1) the NEMA 11's axis
FACE_HOLES = S.mount_holes                                         # (37.1, 198.6), (37.1, 221.6), (60.1, 198.6), (60.1, 221.6)
REC_D, REC_H = S.PILOT_REC                                         # 22.4 x 2.0
SHAFT_HOLE = S.SHAFT_HOLE                                          # 8.0
FL_Y, FL_Z = S.FL_SCREW_Y, S.FL_SCREW_Z                            # (199.5, 206.0), b - 25.5
CLEAR = S.M25_CLEAR                                                # 2.7
CSK_D = S.M25_CSK_DK + S.CSK_CLEAR                                 # 5.0: the countersink's rim, 0.3 over ISO 7046's dk 4.7
FRONT_Y = min(y for _, y in FACE_HOLES)                            # 198.6: the front pair take socket heads (C7 item 2)
SHCS_K = S.HEAD_M25_SHCS                                           # 2.5 mm ISO 4762 M2.5 head height [verified, section_check.py]
TIE_W, TIE_NICK, TIE_DZ = 3.0, 1.0, (9.3, 13.1)                    # mm a tie's nick along z, its depth, and the two ties' heights over the tongue's end [assumed design value]
DRIVER_D = 5.0                                                     # mm the hole in the tongue a No. 1 driver reaches the flange's rear screw through [assumed]
TAB_TIE_X, TAB_NICK = (68.0, 71.0), 1.2                            # mm the cables' tie round the tab: along x, and the nicks' depth, a tie's 1.1 and a little [assumed design value]
CSK_ANGLE = 90.0                                                   # degrees ISO 7046 [assumed: the standard's nominal]

PRINT_NOTE = ("Print upside down on the plate's top face (b - 7.5), the flange standing up from it; the pilot recess opens "
              "upward, the back pair's countersinks lie on the bed and the flange's are 45 degree cones on its side: no "
              "supports. PETG (C7: printed parts at 10 MPa sustained [assumed]).")


def _csk(at, axis):
    """A 90 degree countersink with its clearance hole, rim at `at` on a face whose outward normal is `axis` ('z+' or 'x+')."""
    depth = (CSK_D - CLEAR) / 2 / math.tan(math.radians(CSK_ANGLE / 2))
    cone = Cone(CSK_D / 2, CLEAR / 2, depth, align=(Align.CENTER, Align.CENTER, Align.MAX))   # wide end at z = 0, going down
    hole = Cylinder(CLEAR / 2, 30.0, align=(Align.CENTER, Align.CENTER, Align.MAX))
    cut = Pos(0, 0, 0.01) * (cone + hole) + Cylinder(CSK_D / 2, 1.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    if axis == "x+":
        cut = Rot(0, 90, 0) * cut                                  # +z to +x: the cone opens on the face at x = at[0]
    return Pos(*at) * cut


def mount():
    """The printed mount in place, lift frame (mast at x = 0, z from b)."""
    m = B.box(X_FACE, X1, Y0, Y1, Z_FACE, Z_TOP)                                         # plate
    m += B.box(X0, X_FACE, Y0, Y_FL, Z_FL, Z_TOP)                                        # flange
    tx0, tx1, ty0, ty1, tz0, _ = R.LIFT["reach motor mount, tongue"]
    m += B.box(tx0, tx1, ty0, ty1, tz0, Z_TOP)                                           # the mast loop's tongue (T-0406)
    for dz in TIE_DZ:                                                                    # nicks in its two edges keep the ties from sliding
        for ya, yb in ((ty0 - 0.01, ty0 + TIE_NICK), (ty1 - TIE_NICK, ty1 + 0.01)):
            m -= B.box(tx0 - 0.01, tx1 + 0.01, ya, yb, tz0 + dz, tz0 + dz + TIE_W)
    cx0, cx1, cy0, cy1, _, _ = R.LIFT["reach motor mount, tab"]
    m += B.box(cx0 - 0.5, cx1, cy0, cy1, Z_FACE, Z_TOP)                                  # the cables' tab, nicked front and back (T-0443)
    for ya, yb in ((cy0 - 0.01, cy0 + TAB_NICK), (cy1 - TAB_NICK, cy1 + 0.01)):
        m -= B.box(*TAB_TIE_X, ya, yb, Z_FACE - 0.01, Z_TOP + 0.01)
    m -= Pos(tx0 - 1.0, FL_Y[1], FL_Z) * (Rot(0, 90, 0) * Cylinder(DRIVER_D / 2, tx1 - tx0 + 2.0, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    m -= B.box(X_FACE - 1.0, S.MOUNT_NOTCH[0], *S.MOUNT_NOTCH[1:], Z_FACE - 0.01, Z_TOP + 0.01)   # round the lift plate's corner
    m -= Pos(*MOT, Z_FACE - 0.01) * Cylinder(REC_D / 2, REC_H + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))
    m -= Pos(*MOT, Z_FACE - 0.01) * Cylinder(SHAFT_HOLE / 2, Z_TOP - Z_FACE + 0.02, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for x, y in FACE_HOLES:
        if y == FRONT_Y:
            m -= Pos(x, y, Z_FACE - 0.01) * Cylinder(CLEAR / 2, Z_TOP - Z_FACE + 0.02, align=(Align.CENTER, Align.CENTER, Align.MIN))
        else:
            m -= _csk((x, y, Z_TOP), "z+")
    for y in FL_Y:
        m -= _csk((X_FACE, y, FL_Z), "x+")
    return m


def in_place(x, b):
    return {"reach_motor_mount": Pos(x, 0, b) * mount()}


def check(eps=1e-3):
    """Raise on the first failure; return the figures the finding quotes."""
    import beam_root as BR
    out = {}
    m = mount()
    env = R.solid(R.LIFT["reach motor mount"]) + R.solid(R.LIFT["reach motor mount, flange"]) + R.solid(R.LIFT["reach motor mount, tongue"]) + R.solid(R.LIFT["reach motor mount, tab"])
    assert B._vol(m - env) < eps, "the mount stands outside its envelopes"
    blk = BR.root_block()
    at = Pos(*MOT, Z_FACE)
    body, shaft, pulley = at * nema11.body(), at * nema11.shaft(), BR.pulley()
    for name, other in (("root block", blk), ("motor", body), ("shaft", shaft), ("pulley", pulley)):
        assert B._common(m, other) < eps, f"the mount shares volume with the {name}"
    lift_plate = R.solid(R.LIFT["lift plate"])                      # square corners: the sheet's R3 is not relied on
    assert B._common(m, lift_plate) < eps and m.distance_to(lift_plate) >= 0.5, "the mount meets the lift plate's corner"
    out["to_the_lift_plate_mm"] = round(m.distance_to(lift_plate), 2)
    assert B._common(Pos(-0.05, 0, 0) * m, blk) > eps, "the flange does not lie on the root block's side face"
    assert B._common(Pos(0, 0, -0.05) * m, body) > eps, "the motor's face does not meet the plate's underside"
    # the holes over the motor's and the block's
    for x, y in FACE_HOLES:
        assert abs(abs(x - MOT[0]) - nema11.HOLE_PITCH / 2) < 1e-6 and abs(abs(y - MOT[1]) - nema11.HOLE_PITCH / 2) < 1e-6, "a face hole is off the motor's pattern"
    assert REC_D - nema11.PILOT_D >= 0.2 and REC_H - nema11.PILOT_H >= 0.3, "the pilot does not fit its recess"
    for y in FL_Y:
        probe = Pos(X0 - 3.0, y, FL_Z) * (Rot(0, 90, 0) * Cylinder(0.5, X1 - X0 + 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN)))
        assert B._common(probe, blk) < eps and B._common(probe, m) < eps, f"the flange screw at y {y} is not clear through flange and block"
    # the front pair's socket heads stand on the plate: inside its front edge, and clear of the pulley's flange
    fx = [x for x, y in FACE_HOLES if y == FRONT_Y]
    head_front = FRONT_Y - S.M25_SHCS_DK / 2
    assert head_front >= Y0, "a front socket head overhangs the plate's front edge"
    heads = None
    for x in fx:
        h = Pos(x, FRONT_Y, Z_TOP) * Cylinder(S.M25_SHCS_DK / 2, SHCS_K, align=(Align.CENTER, Align.CENTER, Align.MIN))
        heads = h if heads is None else heads + h
    for name, other in (("pulley", pulley), ("root block", blk)):
        assert B._common(heads, other) < eps, f"a front socket head hits the {name}"
    out["front_heads_inside_front_edge_mm"] = round(head_front - Y0, 2)
    out["front_heads_to_pulley_mm"] = round(heads.distance_to(pulley), 2)
    out["plate_top_under_pulley_hub_mm"] = round(S.HUB_BOTTOM - Z_TOP, 2)
    out["shaft_hole_round_shaft_mm"] = round((SHAFT_HOLE - nema11.SHAFT_D) / 2, 2)
    out["flange_screw_tip_x"] = round(X_FACE - S.FL_SCREW_L, 2)
    bb = m.bounding_box().size
    out["mount_mm"] = [round(v, 2) for v in (bb.X, bb.Y, bb.Z)]
    out["mount_cm3"] = round(m.volume / 1000, 2)
    return out


def build():
    """In print orientation: upside down on the plate's top face (b - 7.5); recess and flange face up."""
    m = Rot(180, 0, 0) * mount()
    lo = m.bounding_box().min
    return Pos(-lo.X, -lo.Y, -lo.Z) * m


if __name__ == "__main__":
    for k, v in check().items():
        print(f"{k}: {v}")
