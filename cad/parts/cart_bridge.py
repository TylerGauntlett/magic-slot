"""The cart bridge (P-030; ADR-0016 Amendment 3 C7 items 3, 4, 5, 8 and 9; T-0248, redrawn by T-0319): one print that holds the
mast and the lift motor on the bought cart plate and leaves the lift a window to come down behind it.

Frame: retriever_envelope.py's cart frame: x from the mast centre (+ toward the cap), y the bin frame, z absolute (0 at the
underside of the bottom bins). It rides the track. The bought plate is 3 mm thick on its kit's own spacers, z -9.5 to -6.5, and
ends at y 197.75; nothing of the cart may be above z -35.7 behind y 208 within x +-34.5 (the lift plate and its wheels come down
there at the lowest pick).

  ledge    x +-32.5, y 196.0 to 198.55, z -6.4 to +8: over the plate's last 1.75 mm
  pads     the back of the plate's slot (z -9.5 to -6.4): at y 197.75 over |x| 20 to 29, where they stand against the plate's rear
           edge and square the bridge, and at y 198.05 elsewhere
  stem     x +-6, y 177.0 to 198.55, z -29 to -9.5: under the plate, between the rear track wheels. One M5 x 20 ISO 7380 goes down
           through the plate's own middle hole into a nut pushed up a hex pocket from the stem's underside; nothing is drilled
  haunch   x +-6, y 186.0 to 198.55, z -35.7 to -29: the stem's root; without it the stem breaks at the web in a lift stall
  web      x +-32.5, y 198.55 to 208.0, z -64 to +8: 2 mm behind the rear wheels, 2 mm in front of the root block's lip
  foot     x +-32.5, y 198.55 to 239, z -64 to -35.7: the mast stands in a socket open at the back, held by two M5 x 20 on 10 mm
           washers along y from the web's front into T-nuts in the column's front slot
  shelf    x -76.8 to -34.5, y 196.35 to 238.65, z -16 to -10: on the lift motor's face, 3 x M3 x 10 ISO 4762 on washers into it, a
           22.4 mm hole for the pilot and the coupler
  rib      x -76.8 to -32.5, y 198.55 to 205.5, z -16 to +8: the shelf's front, tied into the web (C7 item 3). It is notched down to
           the shelf over the outer front motor screw and whole over the inner one, which is left out (a notch there would break)
  lug      x 32.5 to 46.5, y 198.55 to 224.77, z -64 to -50: under the track motor mount's arm, two M3 x 16 down through
           the arm into nuts slid in from its far face (track_motor_mount.py ARM_SCREWS)

Every figure is imported from lanes/mech/section_check.py (blocks "T-0203", "T-0246" and "T-0286") through
retriever_envelope.py, whose "cart bridge, *" envelopes are these pieces; what this file adds is named with its tag. `check()`
proves: the bridge is one solid inside those envelopes; the bought plate goes into its slot and is held above, below and at the
pads and nowhere else; the M5 reaches through its nut; it holds the mast only in its socket; it clears the rear wheels as drawn,
the track rail, the lift motor, coupler and screw, and the lift at its lowest pick by the passing gap; the track motor mount's
arm lies on the lug; and it states the figures of the arm's joint and sag that the amendment of T-0248 asks for.
"""
import math
import sys
from pathlib import Path

from build123d import Align, Cylinder, Pos, RegularPolygon, Rot, extrude

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import retriever_envelope as R   # noqa: E402

S, B = R.S, R.B
from bought import nema17  # noqa: E402

_C = (Align.CENTER, Align.CENTER, Align.MIN)
PIECES = ("ledge", "pads", "stem", "haunch", "web", "foot", "shelf", "rib", "lug")
ENV = {k: R.CART[f"cart bridge, {k}"] for k in PIECES}              # the boxes retriever_envelope.py sweeps

# --- from section_check.py, through retriever_envelope.py ----------------------------------------------------------
PLATE_TOP, PLATE_BOT = R.CART_Z[1], R.CART_Z[0]                     # -6.5, -9.5: the bought plate
PLATE_EDGE = S.GR_EDGE                                              # 197.75: its rear edge
GRIP = S.GR_SCREW                                                   # (0, 184.85): the grip's M5, in the plate's own hole
LM_AXIS, LM_FACE = S.LM_AXIS, S.LM_FACE_Z                           # (-55.65, 217.5), -16
SHELF_HOLE = S.SHELF_HOLE                                           # 22.4
MAST = R.CART["mast"]                                               # x +-10, y 219 to 239, from z -64
FIT = B.FIT                                                         # 0.2 a side [assumed] until B-003

# --- what this file adds [assumed design value] unless tagged -------------------------------------------------------
M3_CLEAR, M5_CLEAR = S.M3_CLEAR, S.M5_HOLE                          # mm clearance holes [assumed]
M3_NUT_AF = S.M3_NUT_AF                                             # mm ISO 4032 M3 nut [assumed, not looked up]
NUT_FIT = 0.2                                                       # mm a nut's pocket is wider across flats, 0.1 a side [assumed]
M5_HEAD_D, M5_CB_DEPTH = S.M5_CB                                    # 10.5 x 6.5: counterbore for an M5 ISO 4762 head on its 10 mm washer
M5_Z = S.M5_MAST_Z                                                  # z of the two M5 into the mast's front slot
M5_L = 20.0                                                         # mm M5 x 20 (F-020): 4.95 to 5.15 past the column's front face into a T-nut
LM_SCREW_PITCH = nema17.HOLE_PITCH                                  # 31 [verified: nema17.py]
RIB_NOTCH = S.RIB_NOTCH                                             # 8: the rib cut away over the outer front motor screw, for its 7 mm washer
LM_SCREWS = [(-1, -1), (-1, 1), (1, 1)]                             # the motor's corners that get a screw: the inner front one, under the rib, does not
BRIDGE_MIN = 8.5                                                    # mm a roof this narrow bridges without support on the A1 [assumed; qa's strict limit is 10.5]: the M5 nut's is 8.2
ARM_SCREWS_Z_NUT = (-57.2, -54.6)                                   # z of the lug's nut slots: M3 x 16 from the arm's top (-42) ends at -58

PRINT_NOTE = ("Print standing on the foot's underside (z -64), web and rib up, in PETG. Supports from the build plate under "
              "three faces: the stem (12 x 9 mm, 35 mm up, round its nut pocket), its haunch (12 x 12.6 mm, 28.3 mm up) and the shelf "
              "(42.3 x 42.3 mm with its hole, 48 mm up). Keep them out of the nut pocket. The ledge's 2 mm and the pockets' roofs print without them.")
SUPPORTED = 3


def _hex_pocket(x, y, z0, z1, axis="z", af=M3_NUT_AF):
    """A hexagonal pocket for a nut `af` across flats: along z from z0 to z1, its flats toward +-x, or (axis 'x') a slot from x to
    +x 100 at z0..z1, its flats across y."""
    w = af + NUT_FIT
    if axis == "z":
        return Pos(x, y, z0) * extrude(Rot(0, 0, 30) * RegularPolygon(w / math.sqrt(3), 6), z1 - z0)
    return B.box(x - w / math.sqrt(3) - 0.1, x + 100.0, y - w / 2, y + w / 2, z0, z1)


def lm_screw(sx, sy):
    """(x, y) of the lift motor's screw hole on side sx (-1 away from the mast) and sy (-1 front)."""
    return LM_AXIS[0] + sx * LM_SCREW_PITCH / 2, LM_AXIS[1] + sy * LM_SCREW_PITCH / 2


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
    # the slot's back stands GR_PAD_T behind the plate's edge but for the two pads
    y0, z0, z1 = ENV["pads"][2], ENV["pads"][4], ENV["pads"][5]
    p0, p1 = S.GR_PADS
    for x0, x1 in ((ENV["pads"][0] - 0.01, -p1), (-p0, p0), (p1, ENV["pads"][1] + 0.01)):
        br -= B.box(x0, x1, y0 - 0.01, y0 + S.GR_PAD_T, z0, z1)
    # the grip: the M5's hole down the stem and its nut's pocket from below, flats toward the wheels
    br -= Pos(*GRIP, ENV["stem"][4] - 0.01) * Cylinder(S.GR_HOLE / 2, PLATE_BOT - ENV["stem"][4] + 0.02, align=_C)
    br -= _hex_pocket(*GRIP, ENV["stem"][4] - 0.01, S.GR_NUT_TOP, af=S.M5_AF)
    # the shelf: pilot and coupler, three M3 into the lift motor's face
    br -= Pos(*LM_AXIS, LM_FACE - 0.01) * Cylinder(SHELF_HOLE / 2, S.SHELF_T + 0.02, align=_C)
    for sx, sy in LM_SCREWS:
        at = lm_screw(sx, sy)
        br -= Pos(*at, LM_FACE - 0.01) * Cylinder(M3_CLEAR / 2, S.SHELF_T + 0.02, align=_C)
        if sy < 0:          # it stands under C7's rib (y 198.55 to 205.5): notch that down to the shelf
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
    """The cart plate's two rear V-wheels as discs, where section_check.py puts them (x +-20.0, on the rail's rear face)."""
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
    # 1. it grips the bought plate: stem under it, both pads on its rear edge, ledge over it with the slot's 0.1 of play
    plate = R.cart_plate()
    assert B._common(br, plate) < eps, "the bridge enters the bought plate"
    play = S.GR_SLOT - (PLATE_TOP - PLATE_BOT)
    assert B._common(Pos(0, 0, 0.05) * br, plate) > eps, "the stem does not stand against the plate's underside"
    assert B._common(Pos(0, 0, -play + 0.01) * br, plate) < eps < B._common(Pos(0, 0, -play - 0.05) * br, plate), "the ledge is not the slot's play over the plate"
    push = Pos(0, -0.05, 0) * br & plate
    touch = [f.bounding_box() for f in push.solids()]
    assert sorted((round(b.min.X, 2), round(b.max.X, 2)) for b in touch) == [(-S.GR_PADS[1], -S.GR_PADS[0]), S.GR_PADS], "the bridge does not meet the plate's edge at its two pads alone"
    out["ledge_over_plate_mm"] = round(PLATE_EDGE - ENV["ledge"][2], 2)
    out["stem_under_plate_mm"] = round(PLATE_EDGE - ENV["stem"][2], 2)
    #    the grip's M5: through the plate's own hole and the stem's, through its nut, its tip inside the stem
    screw = Pos(*GRIP, PLATE_TOP - S.M5B_L) * Cylinder(2.5, S.M5B_L, align=_C) + Pos(*GRIP, PLATE_TOP) * Cylinder(S.M5B_DK / 2, S.M5B_K, align=_C)
    nut = Pos(*GRIP, S.GR_NUT_TOP - S.M5_M) * extrude(Rot(0, 0, 30) * RegularPolygon(S.M5_AF / math.sqrt(3), 6), S.M5_M)
    assert B._common(screw, plate) < eps and B._common(screw, br) < eps, "the grip's M5 does not pass the plate's own hole and the stem's"
    assert B._common(nut, br) < eps and B._common(Pos(0, 0, 0.05) * nut, br) > eps, "the grip's nut does not go up to its seat"
    assert B._common(Pos(0.2, 0, 0) * nut, br) > eps, "the grip's nut is loose in its pocket"
    tip = PLATE_TOP - S.M5B_L
    out["grip_screw_past_nut_mm"], out["grip_screw_tip_inside_mm"] = round(S.GR_NUT_TOP - S.M5_M - tip, 2), round(tip - ENV["stem"][4], 2)
    assert min(out["grip_screw_past_nut_mm"], out["grip_screw_tip_inside_mm"]) >= 1.0, "the grip's M5 x 20 is not through its nut, or comes out of the stem"
    out["print_beside_the_nut_mm"] = round(S.GR_X - (S.M5_AF + NUT_FIT) / 2, 2)
    pocket = _hex_pocket(0.0, 0.0, 0.0, 1.0, af=S.M5_AF).bounding_box().size
    assert abs(pocket.X - S.M5_AF - NUT_FIT) < 1e-3 and pocket.Y > pocket.X + 1.0, "the nut's flats are not toward the wheels"
    # 2. the mast in its socket: no shared volume, held on both sides and in front
    mast = R.solid(MAST)
    assert B._common(br, mast) < eps, "the bridge enters the mast"
    held = S.FOOT_TOP - R.MAST_Z0
    out["mast_held_mm"] = round(held, 2)
    m5_past = [ENV["web"][2] + M5_CB_DEPTH - w + M5_L - MAST[2] for w in S.M5_WASHER_T]   # the head on its washer on the counterbore's floor
    assert 4.0 <= min(m5_past) and max(m5_past) <= 6.0, f"an M5 x {M5_L:g} goes {m5_past} mm past the column's face (a T-nut wants 4 to 6 [assumed])"
    out["m5_into_slot_mm"] = sorted(round(v, 2) for v in m5_past)
    # 3. clear of what passes it: the rear wheels as discs, the rail, the lift motor's body, coupler and screw
    rail = B.box(-200.0, 200.0, R.TRACK_Y - R.RAIL / 2, R.TRACK_Y + R.RAIL / 2, R.TRACK_TOP - R.RAIL, R.TRACK_TOP)
    gaps = {"rear wheel": min(br.distance_to(w) for w in wheels()), "track rail": br.distance_to(rail)}
    lm = R.CART["lift motor"]
    gaps["lift motor body"] = br.distance_to(R.solid(lm))
    coupler = Pos(*LM_AXIS, S.COUPLER_TOP - R.COUPLER_L) * Cylinder(R.COUPLER_D / 2, R.COUPLER_L, align=_C)
    screw = Pos(*LM_AXIS, R.SCREW_Z0) * Cylinder(R.SCREW_D / 2, R.SCREW_Z1 - R.SCREW_Z0, align=_C)
    gaps["coupler"], gaps["lift screw"] = br.distance_to(coupler), br.distance_to(screw)
    assert B._common(Pos(0, 0, -0.05) * br, R.solid(lm)) > eps, "the shelf does not sit on the lift motor's face"
    for sx, sy in LM_SCREWS:            # each of the three screws' washers and a key's way down to it are open from above
        at = lm_screw(sx, sy)
        way = Pos(*at, LM_FACE + S.SHELF_T) * Cylinder(S.M3_WASHER / 2, 40.0, align=_C)
        assert B._common(br, way) < eps, f"the lift motor's screw at {at} cannot be reached from above"
    whole = B.box(S.out_edge, ENV["rib"][1], *ENV["rib"][2:])        # and the rib is whole from the outer notch to the web (C7 item 3)
    assert B._vol(whole - br) < eps, "the rib is cut between its notch and the web"
    floors = {"coupler": (SHELF_HOLE - R.COUPLER_D) / 2 - 1e-6, "lift motor body": 0.0}
    tight = {k: round(v, 2) for k, v in gaps.items() if v < floors.get(k, S.GAP) - 1e-6}
    assert not tight, f"the bridge comes too near {tight}"
    out["clearance_mm"] = {k: round(v, 2) for k, v in gaps.items()}
    # 4. the lift at its lowest pick, as drawn and as envelopes: the passing gap everywhere
    import beam_root as BR
    import reach_motor_mount as RM
    low = {n: R.solid(R._shift(bx, 0.0, R.B_MIN)) for n, bx in R.LIFT.items()}
    known = {}                                                      # per lift piece, the smallest gap named there; exactly as drawn
    for (ln, cn), mm in {**R.OPEN_GAPS, **R.ACCEPTED_GAPS}.items():
        if cn.startswith("cart bridge"):
            known[ln] = min(mm, known.get(ln, mm))
    low["root block, drawn"] = Pos(0, 0, R.B_MIN) * BR.root_block()
    low["reach motor mount, drawn"] = Pos(0, 0, R.B_MIN) * RM.mount()
    lift = {n: round(br.distance_to(s), 2) for n, s in low.items()}
    tight = {n: v for n, v in lift.items() if v < S.GAP - 0.01 and abs(v - known.get(n, -1.0)) > 0.02}
    out["known_gaps_mm"] = {n: lift[n] for n in known}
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
