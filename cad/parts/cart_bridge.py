"""The cart bridge (P-030; ADR-0016 Amendment 3 C6 item 3 and C7 items 3 and 4, drawn by T-0248): one print that holds the
mast and the lift motor on the bought cart plate and leaves the lift a window to come down behind it.

Frame: retriever_envelope.py's cart frame: x from the mast centre (+ toward the cap), y the bin frame, z absolute (0 at the
underside of the bottom bins). It rides the track. The bought plate ends at y 197.5; nothing may stand on it in front of
y 196 (its top, z -2, is 2 mm under the bins), and nothing of the cart may be above z -35.2 behind y 208 within x +-34.5
(the lift plate and its wheels come down there at the lowest pick).

  ledge    x +-32.5, y 196.0 to 198.55, z -2 to +8: over the plate's last 1.5 mm
  tongue   x +-8.5, y 177.0 to 198.55, z -20 to -8: under the plate, between the rear track wheels; 2 x M3 x 12 ISO 10642
           go down flush through the plate (drilled and countersunk with the tongue as the jig) into nuts pushed up into
           hex pockets from the tongue's underside
  web      x +-32.5, y 198.55 to 208.0, z -64 to +8: 2 mm behind the rear wheels, 2 mm in front of the root block's lip
  foot     x +-32.5, y 198.55 to 239, z -64 to -35.2: the mast stands in a socket open at the back, held by two M5 along y
           from the web's front into T-nuts in the column's front slot (judgment call in finding T-0248: C6's M5 into the
           column's end bore needs a floor under the column, and the trough floor is 3 mm under it)
  shelf    x -76.8 to -34.5, y 196.35 to 238.65, z -16 to -10: on the lift motor's face, 4 x M3 x 10 ISO 4762 into it, a
           22.4 mm hole for the pilot and the coupler
  rib      x -76.8 to -32.5, y 198.55 to 205.5, z -16 to +8: the shelf's front, tied into the web (C7 item 3)
  lug      x 32.5 to 46.5, y 198.55 to 224.77, z -64 to -50: under the track motor mount's arm, two M3 x 16 down through
           the arm into nuts slid in from its far face (track_motor_mount.py ARM_SCREWS)

Every figure is imported from lanes/mech/section_check.py (block "T-0203" and "T-0246") through retriever_envelope.py,
whose "cart bridge, *" envelopes are these pieces; what this file adds is named with its tag. `check()` proves: the bridge
is one solid inside those envelopes; it touches the bought plate only where it grips it (ledge on top, tongue under) and
the mast only in its socket; it clears the rear wheels as drawn, the track rail, the lift motor, coupler and screw, and the
lift at its lowest pick by the passing gap; the track motor mount's arm lies on the lug; and it states the figures of the
arm's joint and sag that the amendment of T-0248 asks for.
"""
import math
import sys
from pathlib import Path

from build123d import Align, Cone, Cylinder, Pos, RegularPolygon, Rot, extrude

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import retriever_envelope as R   # noqa: E402

S, B = R.S, R.B
from bought import nema17  # noqa: E402

_C = (Align.CENTER, Align.CENTER, Align.MIN)
PIECES = ("ledge", "tongue", "web", "foot", "shelf", "rib", "lug")
ENV = {k: R.CART[f"cart bridge, {k}"] for k in PIECES}              # the boxes retriever_envelope.py sweeps

# --- from section_check.py, through retriever_envelope.py ----------------------------------------------------------
PLATE_TOP, PLATE_BOT = R.CART_Z[1], R.CART_Z[0]                     # -2, -8: the bought plate
PLATE_Y1 = S.CART_PLATE_Y1                                          # 197.5
BR_SCREWS = S.BR_SCREWS                                             # (+-4.0, 181.0)
LM_AXIS, LM_FACE = S.LM_AXIS, S.LM_FACE_Z                           # (-55.65, 217.5), -16
SHELF_HOLE = S.SHELF_HOLE                                           # 22.4
MAST = R.CART["mast"]                                               # x +-10, y 219 to 239, from z -64
FIT = B.FIT                                                         # 0.2 a side [assumed] until B-003

# --- what this file adds [assumed design value] unless tagged -------------------------------------------------------
M3_CLEAR, M5_CLEAR = S.M3_CLEAR, 5.5                                # mm clearance holes [assumed]
M3_NUT_AF, M3_NUT_M = S.M3_NUT_AF, 2.4                              # mm ISO 4032 M3 nut [assumed, not looked up]
NUT_POCKET = M3_NUT_AF + 0.2                                        # 5.7 across flats, 0.1 a side [assumed]
TONGUE_NUT_TOP = -10.5                                              # z: the nut's top, 2.5 mm under the plate's underside
BR_SCREW_L = 12.0                                                   # mm M3 x 12 ISO 10642 overall, head flush with the plate's top
M5_HEAD_D, M5_CB_DEPTH = 9.0, 5.5                                   # mm counterbore for an M5 ISO 4762 head (8.5 x 5 [assumed])
M5_Z = (-57.0, -42.0)                                               # z of the two M5 into the mast's front slot
M5_L = 20.0                                                         # mm M5 x 20: 5.05 mm past the column's front face into a T-nut
LM_SCREW_PITCH = nema17.HOLE_PITCH                                  # 31 [verified: nema17.py]
RIB_NOTCH = 7.0                                                     # mm the rib cut away over each front motor screw: an M3
                                                                    # head (5.5 [assumed]) and a hex key beside it, down to the shelf
BRIDGE_MIN = 6.0                                                    # mm a roof this narrow bridges without support on the A1 [assumed]
ARM_SCREWS_Z_NUT = (-57.2, -54.6)                                   # z of the lug's nut slots: M3 x 16 from the arm's top (-42) ends at -58

PRINT_NOTE = ("Print standing on the foot's underside (z -64), web and rib up, in PETG. Supports from the build plate under "
              "two faces: the tongue (21.6 x 17 mm, 44 mm up) and the shelf (42.3 x 42.3 mm with its hole, 48 mm up). "
              "The ledge's 2.45 mm and the nut pockets' 5.7 mm roofs bridge without them.")
SUPPORTED = 2


def _hex_pocket(x, y, z0, z1, axis="z"):
    """A hexagonal nut pocket, flats across y; along z from z0 to z1, or (axis 'x') a slot from x to +x 100 at z0..z1."""
    if axis == "z":
        return Pos(x, y, z0) * extrude(Rot(0, 0, 30) * RegularPolygon(NUT_POCKET / math.sqrt(3), 6), z1 - z0)
    return B.box(x - NUT_POCKET / math.sqrt(3) - 0.1, x + 100.0, y - NUT_POCKET / 2, y + NUT_POCKET / 2, z0, z1)


def bridge():
    """The printed bridge in place, cart frame (mast at x = 0)."""
    br = None
    for k in PIECES:
        bx = ENV[k]
        if k == "lug":
            bx = (bx[0] - 0.01, *bx[1:])                            # fused into the foot's face
        br = B.box(*bx) if br is None else br + B.box(*bx)
    # the mast's socket: open at the top, the bottom and the back (the back cover is 2 mm behind the column)
    br -= B.box(MAST[0] - FIT, MAST[1] + FIT, MAST[2] - FIT, MAST[3] + 1.0, R.MAST_Z0 - 1.0, S.FOOT_TOP + 1.0)
    # two M5 along y from the web's front into the column's front slot, counterbored
    for z in M5_Z:
        br -= Pos(0, ENV["web"][2] - 0.01, z) * (Rot(-90, 0, 0) * Cylinder(M5_HEAD_D / 2, M5_CB_DEPTH + 0.01, align=_C))
        br -= Pos(0, ENV["web"][2] - 0.01, z) * (Rot(-90, 0, 0) * Cylinder(M5_CLEAR / 2, MAST[2] - ENV["web"][2] + 0.02, align=_C))
    # the tongue's two M3 and their nut pockets from below
    for x, y in BR_SCREWS:
        br -= Pos(x, y, ENV["tongue"][4] - 0.01) * Cylinder(M3_CLEAR / 2, PLATE_BOT - ENV["tongue"][4] + 0.02, align=_C)
        br -= _hex_pocket(x, y, ENV["tongue"][4] - 0.01, TONGUE_NUT_TOP)
    # the shelf: pilot and coupler, four M3 into the lift motor's face
    br -= Pos(*LM_AXIS, LM_FACE - 0.01) * Cylinder(SHELF_HOLE / 2, S.SHELF_T + 0.02, align=_C)
    for sx in (-1, 1):
        for sy in (-1, 1):
            at = (LM_AXIS[0] + sx * LM_SCREW_PITCH / 2, LM_AXIS[1] + sy * LM_SCREW_PITCH / 2)
            br -= Pos(*at, LM_FACE - 0.01) * Cylinder(M3_CLEAR / 2, S.SHELF_T + 0.02, align=_C)
            if sy < 0:      # the front pair stand under C7's rib (y 198.55 to 205.5): notch it down to the shelf (finding T-0248)
                br -= B.box(at[0] - RIB_NOTCH / 2, at[0] + RIB_NOTCH / 2, ENV["rib"][2] - 0.01, ENV["rib"][3] + 0.01,
                            LM_FACE + S.SHELF_T, ENV["rib"][5] + 0.01)
    # the lug: two M3 from the track motor mount's arm, nuts slid in from the lug's far face
    import track_motor_mount as TM
    for x, y in TM.ARM_SCREWS:
        br -= Pos(x, y, ENV["lug"][4] - 0.01) * Cylinder(M3_CLEAR / 2, ENV["lug"][5] - ENV["lug"][4] + 0.02, align=_C)
        br -= _hex_pocket(x, y, *ARM_SCREWS_Z_NUT, axis="x")
    return br


def in_place(x):
    return {"cart_bridge": Pos(x, 0, 0) * bridge()}


def wheels():
    """The cart plate's two rear V-wheels as discs, where section_check.py puts them (x +-22.5 [assumed], on the rail's rear face)."""
    y = R.TRACK_Y + R.RAIL / 2 + S.WHEEL_OFF
    zc = R.TRACK_TOP - R.RAIL / 2
    return [Pos(sx * S.WHEEL_X, y, zc - R.WHEEL_T / 2) * Cylinder(S.WHEEL_OD / 2, R.WHEEL_T, align=_C) for sx in (-1, 1)]


def arm_joint():
    """The track motor mount's arm on the lug: its sag under the motor and what its two screws carry (T-0248's amendment).
    The arm is a cantilever from the bridge's face (x 32.5) carrying the motor (0.28 kg [verified: section_check.py TM_KG])
    at its axis; a stall (0.45 N m on a 10 mm pitch radius, 45 N along x [derived]) acts at the pinion's teeth (z -60)."""
    import track_motor_mount as TM
    g = 9.81
    w = S.TM_KG * g                                                  # 2.75 N
    lever = TM.AXIS_X - TM.ARM_X0                                    # 53.35 mm
    width = TM.MOT_Y[1] - TM.ARM_Y0                                  # 28.4 mm: the arm across y
    t = TM.PLATE_T                                                   # 8 mm
    inertia = width * t ** 3 / 12
    sag = w * lever ** 3 / (3 * S.E_PLA * inertia)                   # the arm alone to the motor's axis, a lower bound on stiffness
    bend = w * lever / (width * t ** 2 / 6)
    lug_x1 = ENV["lug"][1]
    sx = TM.ARM_SCREWS[0][0]
    tip_lever = lug_x1 - sx                                          # the arm tips about the lug's far edge; the screws hold it
    weight_pull = w * (TM.AXIS_X - lug_x1) / tip_lever / 2           # a screw
    stall_n = S.TM_NM * 1000 / S.PIN_R                               # 45 N
    stall_arm = ENV["lug"][5] - (TM.PIN_Z[0] + S.PIN_FACE / 2)       # 10 mm: teeth's mid-height under the joint
    stall_pull = stall_n * stall_arm / tip_lever / 2                 # worst case, all on the screws, none on the face
    cap = min(S.nut_bearing_n(M3_NUT_AF, M3_CLEAR), S.head_pull_n(S.M3_SHCS_DK, M3_CLEAR))
    return {"sag_mm": sag, "bend_mpa": bend, "weight_pull_n": weight_pull, "stall_pull_n": stall_pull, "screw_cap_n": cap,
            "stall_n": stall_n}


def check(eps=1e-3):
    """Raise on the first failure; return the figures the finding quotes."""
    import track_motor_mount as TM
    out = {}
    br = bridge()
    assert len(br.solids()) == 1, "the bridge is not one solid"
    room = None
    for k in PIECES:
        room = R.solid(ENV[k]) if room is None else room + R.solid(ENV[k])
    assert B._vol(br - room) < eps, "the bridge stands outside its envelopes"
    # 1. it grips the bought plate and nothing else of it: ledge on the top, tongue under, nothing through it
    plate = R.solid(R.CART["cart plate"])
    assert B._common(br, plate) < eps, "the bridge enters the bought plate"
    assert B._common(Pos(0, 0, -0.05) * br, plate) > eps and B._common(Pos(0, 0, 0.05) * br, plate) > eps, "the bridge does not grip the plate top and bottom"
    assert ENV["ledge"][2] < PLATE_Y1 and ENV["tongue"][2] < PLATE_Y1, "the ledge or the tongue does not overlap the plate"
    out["ledge_over_plate_mm"] = round(PLATE_Y1 - ENV["ledge"][2], 2)
    out["tongue_under_plate_mm"] = round(PLATE_Y1 - ENV["tongue"][2], 2)
    # the tongue's screws: flush in the plate, through the nut
    tip = PLATE_TOP - BR_SCREW_L
    assert tip <= TONGUE_NUT_TOP - M3_NUT_M - 0.5, "the tongue's M3 x 12 does not pass through its nut"
    out["tongue_screw_past_nut_mm"] = round(TONGUE_NUT_TOP - M3_NUT_M - tip, 2)
    # 2. the mast in its socket: no shared volume, held on both sides and in front
    mast = R.solid(MAST)
    assert B._common(br, mast) < eps, "the bridge enters the mast"
    held = S.FOOT_TOP - R.MAST_Z0
    out["mast_held_mm"] = round(held, 2)
    m5_past = ENV["web"][2] + M5_CB_DEPTH + M5_L - MAST[2]   # the head on the counterbore's floor
    assert 4.0 <= m5_past <= 6.0, f"an M5 x {M5_L:g} goes {m5_past:.2f} mm past the column's face (a T-nut wants 4 to 6 [assumed])"
    out["m5_into_slot_mm"] = round(m5_past, 2)
    # 3. clear of what passes it: the rear wheels as discs, the rail, the lift motor's body, coupler and screw
    rail = B.box(-200.0, 200.0, R.TRACK_Y - R.RAIL / 2, R.TRACK_Y + R.RAIL / 2, R.TRACK_TOP - R.RAIL, R.TRACK_TOP)
    gaps = {"rear wheel": min(br.distance_to(w) for w in wheels()), "track rail": br.distance_to(rail)}
    lm = R.CART["lift motor"]
    gaps["lift motor body"] = br.distance_to(R.solid(lm))
    coupler = Pos(*LM_AXIS, LM_FACE) * Cylinder(R.COUPLER_D / 2, R.COUPLER_L, align=_C)
    screw = Pos(*LM_AXIS, R.SCREW_Z0) * Cylinder(R.SCREW_D / 2, R.SCREW_Z1 - R.SCREW_Z0, align=_C)
    gaps["coupler"], gaps["lift screw"] = br.distance_to(coupler), br.distance_to(screw)
    assert B._common(Pos(0, 0, -0.05) * br, R.solid(lm)) > eps, "the shelf does not sit on the lift motor's face"
    for sx in (-1, 1):                  # every motor screw's head and a key's way down to it are open from above
        for sy in (-1, 1):
            at = (LM_AXIS[0] + sx * LM_SCREW_PITCH / 2, LM_AXIS[1] + sy * LM_SCREW_PITCH / 2)
            way = Pos(*at, LM_FACE + S.SHELF_T) * Cylinder(S.M3_SHCS_DK / 2, 40.0, align=_C)
            assert B._common(br, way) < eps, f"the lift motor's screw at {at} cannot be reached from above"
    floors = {"coupler": (SHELF_HOLE - R.COUPLER_D) / 2 - 1e-6, "lift motor body": 0.0}
    tight = {k: round(v, 2) for k, v in gaps.items() if v < floors.get(k, S.GAP) - 1e-6}
    assert not tight, f"the bridge comes too near {tight}"
    out["clearance_mm"] = {k: round(v, 2) for k, v in gaps.items()}
    # 4. the lift at its lowest pick, as drawn and as envelopes: the passing gap everywhere
    import beam_root as BR
    import reach_motor_mount as RM
    low = {n: R.solid(R._shift(bx, 0.0, R.B_MIN)) for n, bx in R.LIFT.items()}
    open_ = {ln: mm for (ln, cn), mm in R.OPEN_GAPS.items() if cn.startswith("cart bridge")}      # named and owned; exactly as drawn
    low["root block, drawn"] = Pos(0, 0, R.B_MIN) * BR.root_block()
    low["reach motor mount, drawn"] = Pos(0, 0, R.B_MIN) * RM.mount()
    lift = {n: round(br.distance_to(s), 2) for n, s in low.items()}
    tight = {n: v for n, v in lift.items() if v < S.GAP - 0.01 and abs(v - open_.get(n, -1.0)) > 0.02}
    assert all(lift[n] < S.GAP - 0.01 for n in open_), "a gap in retriever_envelope.py OPEN_GAPS holds now: take it out"
    out["open_gaps_mm"] = {n: lift[n] for n in open_}
    assert not tight, f"the lift at its lowest pick comes within {S.GAP} mm of the bridge: {tight}"
    out["to_the_lift_at_the_lowest_pick_mm"] = dict(sorted(lift.items(), key=lambda kv: kv[1])[:5])
    # 5. the window behind y 208 within x +-34.5 above the foot (C6 item 3)
    window = B.box(-S.WINDOW_HALF, S.WINDOW_HALF, S.BRIDGE_WEB_Y[1], 300.0, S.FOOT_TOP, 300.0)
    assert B._common(br, window) < eps, "the bridge stands in the lift's window"
    # 6. the track motor mount's arm lies on the lug and against the foot's face
    arm = TM.mount()
    assert B._common(arm, br) < eps, "the track motor mount and the bridge share volume"
    assert B._common(Pos(0, 0, -0.05) * arm, br) > eps and B._common(Pos(-0.05, 0, 0) * arm, br) > eps, "the arm does not sit on the lug and the face"
    j = arm_joint()
    assert j["sag_mm"] < 0.1 and j["bend_mpa"] < S.PRINT_MPA, "the arm sags or bends too much under the motor"
    assert j["screw_cap_n"] / max(j["weight_pull_n"], j["stall_pull_n"]) >= 3.0, "the arm's screws carry a stall with under x3 to spare"
    out["track_arm"] = {k: round(v, 3) for k, v in j.items()}
    # 7. size, mass and the print note
    bb = br.bounding_box().size
    assert max(bb.X, bb.Y, bb.Z) <= 250.0
    out["bridge_mm"] = [round(v, 2) for v in (bb.X, bb.Y, bb.Z)]
    out["bridge_cm3"] = round(br.volume / 1000, 1)
    oh = overhangs()
    assert len(oh) == SUPPORTED, f"the bridge has {len(oh)} faces to support in print, PRINT_NOTE names {SUPPORTED}: {oh}"
    out["print_supported_faces_mm2"] = [a for a, _ in oh]
    return out


def overhangs(min_width=BRIDGE_MIN):
    """Downward faces above the bed in print orientation, wider than a bridge (min_width) both ways."""
    out = []
    for f in build().faces():
        if f.normal_at(f.center()).Z < -0.7 and f.center().Z > 0.01:
            bb = f.bounding_box()
            if min(bb.size.X, bb.size.Y) > min_width:
                out.append((round(f.area, 1), [round(v, 1) for v in (bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z)]))
    return out


def build():
    """In print orientation: standing on the foot's underside (z -64)."""
    br = bridge()
    lo = br.bounding_box().min
    return Pos(-lo.X, -lo.Y, -lo.Z) * br


if __name__ == "__main__":
    for k, v in check().items():
        print(f"{k}: {v}")
