"""The loop arm (P-034, T-0406): the cart's arm that pulls the track loop's moving end along its lane (ICD-02 section 4, "the cart's
arm at X +44"; ICD-01 section 6). One print of one outline, 17 mm along the wall, post and foot 14.

Frame: retriever_envelope.py's cart frame: x from the mast (+ toward the cap), y the bin frame, z absolute.

  foot   on the track motor mount's arm (z -42), two M3 x 16 (F-004) down through both into thin nuts (F-005) in the arm's underside
  post   y 183 to 191, up in front of the corridor, so the reach motor comes down behind it
         post and foot end 3 mm short of the beam on the cap side (T-0443): the cables go back through the 7.7 mm between them and the track
         motor, and behind the post two cable ties (S-076) hold them down to the foot, each through a slot and a groove under the foot's edge
  beam   z -9 to -2: 2 mm over the track rail, 2 mm under the bins' floor, beside the cart plate
  leg    y 141 to 147, down in front of the rail
  sole   0.2 mm over the lying chain: two cable ties (S-076) go round chain and sole, through the two windows in the leg. No seller
         gives the end connectors' holes, so no screw is drawn into the chain

`check()` proves it is one solid inside its envelopes, clear of the cart, that its screws reach, and what the chain's drag does to it.
"""
import math
import sys
from pathlib import Path

from build123d import Align, Cylinder, Plane, Polygon, Pos, Rot, extrude

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import retriever_envelope as R   # noqa: E402

S, B = R.S, R.B
X = R.LOOP_ARM_X
TOP = S.TM_FACE_Z                                       # -42: the mount's arm's top
WINDOWS = ((46.0, 49.2), (53.8, 57.0))                  # mm x of the ties' windows [assumed design value]
WINDOW_H = 2.0                                          # mm over the sole [assumed design value]
SCREW_L = 16.0                                          # F-004
CABLE_TIES = ((195.0, 198.0), (209.5, 212.5))           # mm y of the two ties that hold the cables behind the post [assumed design value]:
                                                        # one before the first screw's head, one between the two heads
SLOT_X = (52.5, 54.5)                                   # mm x of their slots down through the foot
GROOVE_H = 2.0                                          # mm of groove from there under the foot's edge: a 1.1 mm tie lies in it
PRINT_NOTE = ("Print lying on its tower-side face, the outline flat on the bed: no supports; the chain ties' two windows, the cable ties' two slots and "
              "their grooves are 2 mm wide. PETG")


def outline():
    """(y, z) corners of the arm's outline."""
    (c0, c1), (b0, b1), (l0, l1) = R.LA_COL_Y, R.LA_BEAM_Z, R.LA_LEG_Y
    (s0, s1), (z0, z1), f1 = R.LA_SOLE_Y, R.LA_SOLE_Z, TOP + R.LA_FOOT_T
    return [(s0, z0), (s1, z0), (s1, z1), (l1, z1), (l1, b0), (c0, b0), (c0, TOP), (R.LA_FOOT_Y1, TOP), (R.LA_FOOT_Y1, f1), (c1, f1),
            (c1, b1), (l0, b1), (l0, z1), (s0, z1)]


def arm():
    """In place, mast at x = 0."""
    a = extrude(Polygon(*outline(), align=None), X[1] - X[0])            # y, z in the sketch's x, y
    a = Plane(origin=(X[0], 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)).location * a
    for x0, x1 in WINDOWS:
        a -= B.box(x0, x1, R.LA_LEG_Y[0] - 1, R.LA_LEG_Y[1] + 1, R.LA_SOLE_Z[1], R.LA_SOLE_Z[1] + WINDOW_H)
    a -= B.box(R.LA_X1, X[1] + 1, R.LA_COL_Y[0] - 1, R.LA_FOOT_Y1 + 1, TOP - 1, R.LA_BEAM_Z[0])      # post and foot, narrower (T-0443)
    for y0, y1 in CABLE_TIES:
        a -= B.box(*SLOT_X, y0, y1, TOP - 1, TOP + R.LA_FOOT_T + 1)
        a -= B.box(SLOT_X[0], R.LA_X1 + 1, y0, y1, TOP - 1, TOP + GROOVE_H)
    for x, y in R.LA_SCREWS:
        a -= Pos(x, y, TOP - 1) * Cylinder(S.M3_CLEAR / 2, R.LA_FOOT_T + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return a


def in_place(x):
    return {"loop_arm": Pos(x, 0, 0) * arm()}


def check(eps=1e-3):
    import cart_bridge as CB
    import track_motor_mount as TM
    out, a = {}, arm()
    env = None
    for n, bx in R.CART.items():
        if n.startswith("loop arm") and n != "loop arm, nuts":
            env = R.solid(bx) if env is None else env + R.solid(bx)
    assert len(a.solids()) == 1 and B._vol(a - env) < eps, "the loop arm is not one solid inside its envelopes"
    m = TM.mount()
    for name, other in (("track motor mount", m), ("cart bridge", CB.bridge()), ("cart plate", R.cart_plate()), ("track rail", B.track_rail_body()),
                        ("track motor", TM.motor()[0])):
        assert B._common(a, other) < eps, f"the loop arm shares volume with the {name}"
    assert B._common(Pos(0, 0, -0.05) * a, m) > eps, "the foot does not lie on the mount's arm"
    out["to_the_cart_plate_mm"] = round(a.distance_to(R.cart_plate()), 2)
    # each M3: clear through both, its nut wholly on the thread
    for x, y in R.LA_SCREWS:
        pin = Pos(x, y, TOP - 20) * Cylinder(1.5, 40, align=(Align.CENTER, Align.CENTER, Align.MIN))
        assert B._common(pin, a) < eps and B._common(pin, m) < eps, "a screw of the loop arm is not clear through foot and mount"
    tip = TOP + R.LA_FOOT_T - SCREW_L
    nut = (TM.PLATE_Z0 + TM.LA_NUT_H - 1.8, TM.PLATE_Z0 + TM.LA_NUT_H)
    assert tip <= nut[0] and tip >= R.CART["loop arm, nuts"][4], "the loop arm's M3 x 16 is not through its nut, or hangs too low"
    out["screw_past_nut_mm"], out["mount_under_the_head_mm"] = round(nut[0] - tip, 2), round(R.LA_FOOT_T + TM.PLATE_T - TM.LA_NUT_H, 2)
    out["slot_beside_the_track_motor_mm"] = round(S.TM_X0 - R.LA_X1, 2)
    for y0, y1 in CABLE_TIES:                                            # a tie's way: down its slot, out under the foot, up beside the cables
        for bx in ((SLOT_X[0], SLOT_X[1], y0, y1, TOP, 0.0), (SLOT_X[0], S.TM_X0, y0, y1, TOP, TOP + GROOVE_H), (R.LA_X1, S.TM_X0, y0, y1, TOP, 0.0)):
            for name, other in (("loop arm", a), ("track motor", TM.motor()[0]), ("track motor mount", m)):
                assert B._common(B.box(*bx), other) < eps, f"the {name} stands in the way of the cable tie at y {y0:g}"
        for x, y in R.LA_SCREWS:
            assert abs((y0 + y1) / 2 - y) >= (y1 - y0) / 2 + TM.M3_HEAD_D / 2, "a cable tie's slot is under a screw's head"
    # the chain's drag at the sole, all of section_check.py's track drag though the wheels take some: leg, beam and post in series,
    # each a bar bent and twisted; PETG taken as soft as PLA creeps
    f, w, wp = S.TRACK_DRAG_N, X[1] - X[0], R.LA_X1 - X[0]                # the post is `wp` wide
    drop, span, up = R.LA_BEAM_Z[0] - R.LA_SOLE_Z[0], R.LA_COL_Y[0] - R.LA_LEG_Y[0], R.LA_BEAM_Z[0] - TOP
    t_leg, t_beam, t_post = R.LA_LEG_Y[1] - R.LA_LEG_Y[0], R.LA_BEAM_Z[1] - R.LA_BEAM_Z[0], R.LA_COL_Y[1] - R.LA_COL_Y[0]
    e = S.E_PLA / S.CREEP
    g = e / 2.7
    ib = lambda t, w=w: t * w ** 3 / 12                                  # noqa: E731  bending along the wall
    jt = lambda t, w=w: w * t ** 3 / 3                                        # noqa: E731  twist of a flat bar
    sway = f * (drop ** 3 / (3 * e * ib(t_leg)) + span ** 3 / (3 * e * ib(t_beam)) + drop ** 2 * span / (g * jt(t_beam))
                + up ** 3 / (3 * e * ib(t_post, wp)) + span ** 2 * up / (g * jt(t_post, wp)))
    out["sway_at_the_sole_mm"], out["drag_n"] = round(sway, 2), f
    assert sway < 1.0, f"the loop arm gives {sway:.2f} mm under the chain's drag"
    out["twist_mpa"] = round(3 * f * max(drop, span) / (w * min(t_beam, t_leg) ** 2), 2)
    bb = a.bounding_box().size
    out["arm_mm"], out["arm_cm3"] = [round(v, 2) for v in (bb.X, bb.Y, bb.Z)], round(a.volume / 1000, 2)
    return out


def build():
    """In print orientation: lying on its tower-side face, which is flat all over (T-0443; the cap side until then)."""
    a = Rot(0, -90, 0) * arm()
    lo = a.bounding_box().min
    return Pos(-lo.X, -lo.Y, -lo.Z) * a


if __name__ == "__main__":
    print(check())
