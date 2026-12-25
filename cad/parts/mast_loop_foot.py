"""The mast loop's foot (P-035, T-0406): an angle that holds the mast loop's fixed end over the track motor.

Frame: retriever_envelope.py's cart frame: x from the mast (+ toward the cap), y the bin frame, z absolute.

  flange  against the front of the wall-end web's post on the track motor mount (track_motor_mount.py), two M2 x 10 (F-008) from
          the front into nuts (F-009) behind the web. It goes on after the motor, which comes down into its mount from above
  plate   x 93 to 96, forward between the loop's two legs: the fixed leg's end link stands against its cap side, z 19.3 to 36, held
          by two cable ties (S-076) round the plate's front edge and through two windows. The chain's screw holes are not published

          behind the chain a third tie holds the cables that come forward to the chain's mouth: under the plate's lower edge and through
          a window (T-0443)

It prints standing, as one outline: no supports. `check()` proves the fits.
"""
import sys
from pathlib import Path

from build123d import Align, Cylinder, Pos, Rot

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import retriever_envelope as R   # noqa: E402

B = R.B
SCREWS = ((90.0, 2.0), (90.0, 8.0))                     # mm x, z of the two M2 [assumed design value]
M2_CLEAR, M2_L, M2_HEAD_D = 2.4, 10.0, 3.8              # mm [assumed] standard sizes, as track_motor_mount.py
TIE_Z = (22.0, 29.5)                                    # mm the two ties' lower edges [assumed design value]
TIE_W, TIE_NICK = 3.0, 1.0                              # mm along z; how deep the front edge's nicks are
WINDOW = (R.ML_Y + R.ML_W / 2, R.ML_Y + R.ML_W / 2 + 2.0)   # mm y of the windows, behind the chain
CABLE_TIE_Y, CABLE_WINDOW_Z, CABLE_NICK = (217.8, 220.8), (9.5, 11.5), 1.0    # mm [assumed design value] the cables' tie (T-0443): over the 8.5 mm bundle at z 4
PRINT_NOTE = "Print standing on its lower edge, the outline flat on the bed: no supports. PETG"


def foot():
    """In place, mast at x = 0."""
    y0, y1 = R.WE_WEB_Y[0] - R.MF_T, R.WE_WEB_Y[0]
    f = B.box(R.WE_X0, R.WE_WEB_X1, y0, y1, R.MF_Z0, R.MF_Z1)
    f += B.box(*R.CART["mast loop foot, plate"])
    for x, z in SCREWS:
        f -= Pos(x, y0 - 1, z) * (Rot(-90, 0, 0) * Cylinder(M2_CLEAR / 2, R.MF_T + 2, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    front = R.ML_Y - R.ML_W / 2
    for z in TIE_Z:
        f -= B.box(R.MF_PLATE_X[0] - 1, R.MF_PLATE_X[1] + 1, front - 1, front + TIE_NICK, z, z + TIE_W)
        f -= B.box(R.MF_PLATE_X[0] - 1, R.MF_PLATE_X[1] + 1, *WINDOW, z, z + TIE_W)
    px = (R.MF_PLATE_X[0] - 1, R.MF_PLATE_X[1] + 1)
    f -= B.box(*px, *CABLE_TIE_Y, *CABLE_WINDOW_Z)
    f -= B.box(*px, *CABLE_TIE_Y, R.MF_Z0 - 1, R.MF_Z0 + CABLE_NICK)
    return f


def in_place(x):
    return {"mast_loop_foot": Pos(x, 0, 0) * foot()}


def check(eps=1e-3):
    import _loops
    import track_motor_mount as TM
    out, f = {}, foot()
    env = R.solid(R.CART["mast loop foot, flange"]) + R.solid(R.CART["mast loop foot, plate"])
    assert len(f.solids()) == 1 and B._vol(f - env) < eps, "the foot is not one solid inside its envelopes"
    m, motor = TM.mount(), TM.motor()[0]
    chain = _loops.solid(_loops.mast(0.0, R.B_MIN))
    for name, other in (("track motor mount", m), ("track motor", motor), ("chain, lift lowest", chain), ("wall-end switch", TM.wall_end_switch()[0])):
        assert B._common(f, other) < eps, f"the foot shares volume with the {name}"
    assert B._common(Pos(0, 0.05, 0) * f, m) > eps, "the flange does not lie on the web"
    assert B._common(Pos(0.05, 0, 0) * f, chain) > eps, "the end link does not stand against the plate"
    for x, z in SCREWS:
        pin = Pos(x, R.WE_WEB_Y[0] - 10, z) * (Rot(-90, 0, 0) * Cylinder(1.0, 20, align=(Align.CENTER, Align.CENTER, Align.MIN)))
        assert B._common(pin, f) < eps and B._common(pin, m) < eps, "a screw of the foot is not clear through flange and web"
        assert R.MF_PLATE_X[0] - x >= M2_HEAD_D / 2 + 0.5, "a screw's head stands in the plate"
    for bx in ((*(R.MF_PLATE_X[0] - R.TIE, R.MF_PLATE_X[1]), *CABLE_TIE_Y, *CABLE_WINDOW_Z), (R.MF_PLATE_X[0] - R.TIE, R.MF_PLATE_X[0], *CABLE_TIE_Y, R.S.TM_TOP_Z + 0.5, CABLE_WINDOW_Z[1]),
               (*R.MF_PLATE_X, *CABLE_TIE_Y, R.S.TM_TOP_Z + 0.5, R.MF_Z0)):
        assert B._common(B.box(*bx), f) < eps and B._common(B.box(*bx), motor) < eps and B._common(B.box(*bx), chain) < eps, "the cables' tie has no way round the plate"
    out["screw_past_nut_mm"] = round(M2_L - 2 * R.MF_T - R.M2_NUT, 2)
    # with the lift at its lowest the bend must still be over the plate, which stands between the legs
    lf = _loops.legs(_loops.mast(0.0, R.B_MIN))[0]
    out["bend_over_the_plate_mm"] = round(lf + R.ML_R - R.ML_H / 2, 1)
    assert out["bend_over_the_plate_mm"] >= R.GAP, "the bend comes down on the plate"
    out["to_the_motor_mm"] = round(f.distance_to(motor), 2)
    out["tie_past_the_track_motor_mm"] = round(R.ML_X[1] + R.ML_H / 2 + R.TIE - TM.MOT_X[1], 2)      # 0.1: the ties' heads go inside
    assert out["tie_past_the_track_motor_mm"] < R.S.STOP_CLEAR, "a tie round the fixed leg meets the cap's wall at the hard stop"
    bb = f.bounding_box().size
    out["foot_mm"], out["foot_cm3"] = [round(v, 2) for v in (bb.X, bb.Y, bb.Z)], round(f.volume / 1000, 2)
    return out


def build():
    f = foot()
    lo = f.bounding_box().min
    return Pos(-lo.X, -lo.Y, -lo.Z) * f


if __name__ == "__main__":
    print(check())
