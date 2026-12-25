"""The track drive that rides the cart (ADR-0027 Amendment 1, ICD-01 section 6; T-0190): the printed motor mount, and
with it the 17HS15-1504S1 track motor and the KHK SS1-20A pinion placed as bought.

What it is, in retriever_envelope.py's frame (x from the mast centre, + toward the cap; y the bin frame; z absolute,
0 at the underside of the bottom bins), moving with the cart:

  track_motor        17HS15-1504S1 (cad/bought/nema17_39.py), shaft DOWN, axis x +85.85, y 203.62; body z -42 to -3,
                     under the rear pocket row; placed by its envelope and dressed by cad/bought/__init__.py
  track_pinion       KHK SS1-20A (cad/bought/khk_ss1_20a.py) on the shaft, teeth z -65 to -55, hub above to -45;
                     meshes with the rack `_rack.py` draws on every base's trough floor (pitch line y 193)
  track_motor_mount  printed (no P-number yet: T-0202 allocates): an 8 mm plate under the motor's face, the motor on
                     four M3 screws from below in counterbores, a 25 mm hole round the pilot that the pinion passes
                     through; and an arm from the plate back to the cart bridge's cap-side face (x 32.5), as deep,
                     under the lift plate's lowest reach so the lift comes down past it. The arm lies on the
                     bridge's lug (cart_bridge.py, T-0248) and two M3 go down through it into nuts in the lug

  wall-end web       part of that print (T-0305): a 3 mm wall behind the motor (y 227.1 to 230.1) up to z -2, stiffened by a
                     rib, with two M2 slots along x and a groove for their nuts
  wall_end_switch,   the D2F of register row S-015 (cad/bought/d2f.py) on that web, on edge, hinge at the top, lever toward the
  wall_end_lever     cap; the cap's striker leaf (bin_shell.py STRIKER) trips it 5 mm past the last column. `wall_end()` works
                     the pair out from the last column to the hard stop, for every switch the sheet allows

Every place comes from lanes/mech/section_check.py block "T-0166" and T-0189 (through retriever_envelope.py as `S`);
the rack from `_rack.py`. What this file adds is named below with its tag. `check()` proves: the pinion meshes with
the drawn rack at the stated backlash, the pieces share no volume and stay inside the envelopes retriever_envelope.py
sweeps, and the mount clears the lift at its lowest pick, the cart's rear wheels and the rack's curb.
"""
import math
import sys
from pathlib import Path

from build123d import Align, Box, Cylinder, Plane, Polygon, Pos, RegularPolygon, Rot, extrude

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import _rack as RK                # noqa: E402  the rack, drawn on every base (T-0167)
import retriever_envelope as R    # noqa: E402

S, B = R.S, R.B
from bought import d2f, khk_ss1_20a as KHK, nema17_39 as M  # noqa: E402

# --- from section_check.py (T-0166, T-0189) --------------------------------------------------------------------
AXIS_X, AXIS_Y = S.TM_XC, S.TM_Y          # 85.85, 203.62: the motor's and pinion's axis [derived from assumed design values]
FACE_Z, TOP_Z, TIP_Z = S.TM_FACE_Z, S.TM_TOP_Z, S.TM_TIP_Z   # -42, -3, -66: motor face, top, shaft end
MOT_X = (S.TM_X0, S.TM_X1)                # 64.7 to 107.0: the motor's sides; 107 is the retriever's overhang on the cap side
SQ = S.MOTOR_SQ                           # 42.3 [assumed] the frame's maximum
PIN_Z = (TIP_Z + 1.0, TIP_Z + 1.0 + S.PIN_LEN)   # -65 to -45: section_check.py "teeth -65 to -55, hub above"
PIN_TEETH_Z = (PIN_Z[0], PIN_Z[0] + S.PIN_FACE)  # -65 to -55
GAP = S.GAP                               # 2.0 passing gap [assumed]

# --- what this file adds [assumed design value] unless tagged -----------------------------------------------------
HOLE_R = 12.5           # mm the hole round the pilot (22) and the pinion (22 across): 1.5 mm round the pinion's tips
M3_CLEAR, M3_HEAD_D, M3_HEAD_H = 3.4, 6.5, 3.2   # mm clearance hole, counterbore for an M3 socket head (5.5 x 3 [assumed])
ARM_X0 = R.PLATE / 2                      # 32.5: the cart bridge's cap-side face (P-030, parts/cart_bridge.py, T-0248)
ARM_Y0 = R.CORR_Y[0]                      # 196.35: as T-0190 drew it; the bridge's web and lug start at 198.55 behind it
PLATE_T = FACE_Z - R.CART["track motor mount"][4]   # 8 mm, plate and arm alike (retriever_envelope.py TM_MOUNT_DEPTH): z -50 to -42
ARM_Z0 = FACE_Z - PLATE_T                 # -50; the arm is 28.4 mm wide across the mesh's push (section_check.py's worst case is 15 x 6)
MOT_Y = (AXIS_Y - SQ / 2, AXIS_Y + SQ / 2)   # 182.47 to 224.77
PLATE_Z0 = ARM_Z0
# Fixings to the cart bridge (T-0248): two M3 x 16 ISO 4762 down through the arm into nuts in the bridge's lug, whose top
# is the arm's underside (retriever_envelope.py "cart bridge, lug"). Heads stand on the arm's top: nothing is over it
# there but the reach motor, 20.8 mm up at the lowest pick.
# The pinion's set screw (review of #286, T-0248): the SS1-20A has one M4 set screw in its 10 mm hub [verified:
# https://www.zoro.com/khk-usa-steel-spur-gears-ss1-20a/i/G604669976, 2026-12-13, "Number of Set Screws 1", "M4", "Hub
# Projection 10 mm"]; its height on the hub is not stated there: 4 mm from the hub's end as KHK's catalogue gives for the
# brass BSS1-20A [assumed]. The hub ends at z -45, so the screw is at z -49, 1 mm under the plate's underside (z -50) and
# inside the plate's hole: a 2 mm hex key [assumed for M4] reaching it radially meets the plate. A notch in the plate's
# underside along +y from the hole lets the key in with the set screw turned to face the plate's back edge.
SET_SCREW_Z = -45.0 - 4.0             # z [assumed] see above
KEY_W = 3.0                           # mm a 2 mm hex key's way, 0.5 a side [assumed]
NOTCH = (SET_SCREW_Z - KEY_W / 2, SET_SCREW_Z + KEY_W / 2)   # z -50.5 to -47.5: the notch's floor and roof (only the roof cuts the plate)
ARM_SCREWS = [(39.5, 205.0), (39.5, 218.0)]   # mm [assumed design value] (x, y) with the mast at 0: mid-lug in x, 13 mm apart

# The wall-end switch's web (T-0305): place and size from ICD-01 section 6 and section_check.py's WE_RD_* (T-0255), its outline
# in retriever_envelope.py (WE_*). What is added here:
WE_X = S.WE_RD_DATUM_X                # 93.7: the holes' line, nominal
WE_HOLE_Z = [S.WE_TOP_Z - d2f.LENGTH / 2 + s * d2f.HOLE_PITCH / 2 for s in (-1, 1)]   # -11.65, -5.15: hinge up, holes centred on the case
M2_CLEAR, M2_NUT_AF, M2_NUT_T = 2.4, 4.0, 1.6   # mm [assumed] standard sizes, as pick_head.py
M2_HEAD = (3.8, 2.0)                  # mm ISO 4762 M2 head, across and high [assumed]
LA_NUT_H = 2.6                        # mm deep the pockets for the loop arm's two thin M3 nuts (F-005, 1.8 high) [assumed design value]
WE_SCREW_L = 10.0                     # mm M2 x 10 (F-008), its head on the case's rear face, its nut (F-009) in the web's groove
WE_GROOVE = (1.0, M2_NUT_AF + 0.2)    # mm [assumed design value] deep and high: holds each nut from turning behind the motor; 2 mm of web is left
# Setting it: with the cart in the wall the screws' heads stand 3.1 mm in front of the rear wall and no key gets in, and a
# window there would open the enclosure (bin_shell.py verify() refuses it). So it is set on the bench, before the cart goes
# in: measure the cap base's leaf face to its stop face (9.0 drawn) with calipers, take off the 2.5 mm the stop stands past the trip,
# and slide the switch until it clicks with the lever that far (WE_SET, 6.5) behind the plate's far edge, which is the bumper.
WE_SET = MOT_X[1] - S.WE_RD_TRIP_X    # 6.5 mm nominal [derived from assumed]



CT_TIE_Z = ((-25.0, -22.0), (-12.0, -9.0))   # mm z of the two ties round the cable tab (T-0443) [assumed design value]
CT_WINDOW_X = (84.5, 86.5)            # mm x of their windows, beside the web; the other way round is a nick in the tab's edge
CT_NICK = 1.0


def cable_tab():
    """The web's tab toward the tower (T-0443): the cables stand against its back, tied through two windows, 5 mm off the wall-end switch's lugs."""
    y0, y1 = R.WE_WEB_Y
    t = extrude(Plane.XZ.offset(-y0) * Polygon((R.WE_X0 + 0.01, R.WT_Z0), (R.WE_X0 + 0.01, R.WT_Z1), (R.WT_X0, R.WT_Z1),
                                               (R.WT_X0, R.WT_Z0 + R.WE_X0 - R.WT_X0), align=None), y1 - y0, dir=(0, 1, 0))
    for z0, z1 in CT_TIE_Z:
        t -= B.box(*CT_WINDOW_X, y0 - 1, y1 + 1, z0, z1)
        t -= B.box(R.WT_X0 - 1, R.WT_X0 + CT_NICK, y0 - 1, y1 + 1, z0, z1)
    return t


def wall_end_web():
    """The web, its head, rib and foot (mast at x = 0), slotted and grooved; joined to the plate by mount()."""
    x0, x1, z0, z1 = R.WE_X0, R.WE_WEB_X1, PLATE_Z0, S.WE_TOP_Z
    y0, y1 = R.WE_WEB_Y
    w = B.box(x0, x1, y0, y1, z0, z1) + B.box(x0, R.WE_HEAD_X1, y0, y1, R.WE_HEAD_Z0, z1)
    w += B.box(x0, x1, MOT_Y[1] - 1.0, y1, z0, FACE_Z)                         # the foot, as thick as the plate
    w += B.box(x0, R.WE_RIB[0], y1 - 0.01, R.WE_RIB[1], z0, R.WE_RIB[2])       # the rib, under the case
    w += B.box(x0, x1, y0, y1, z1 - 0.01, R.MF_Z1)                             # its post: the mast loop's foot is screwed to it (T-0406)
    w += cable_tab()
    import mast_loop_foot as MF
    for x, z in MF.SCREWS:
        w -= Pos(x, y0 - 1, z) * Rot(-90, 0, 0) * Cylinder(M2_CLEAR / 2, y1 - y0 + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for z in WE_HOLE_Z:
        for dx in (-S.WE_RD_SLOT, S.WE_RD_SLOT):
            w -= Pos(WE_X + dx, y0 - 1, z) * Rot(-90, 0, 0) * Cylinder(M2_CLEAR / 2, y1 - y0 + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
        w -= B.box(WE_X - S.WE_RD_SLOT, WE_X + S.WE_RD_SLOT, y0 - 1, y1 + 1, z - M2_CLEAR / 2, z + M2_CLEAR / 2)
        w -= B.box(x0, R.WE_HEAD_X1 + 1, y0 - 1, y0 + WE_GROOVE[0], z - WE_GROOVE[1] / 2, z + WE_GROOVE[1] / 2)
    return w


def wall_end_switch(dx=0.0, outer=None):
    """(case, lever) of the wall-end switch with its holes' line dx from nominal in the slots (mast at x = 0). `outer` is how
    far the lever's outer face stands from the holes' line at its tip A; at rest when not given."""
    at = Pos(WE_X + dx - d2f.HOLE_Z, S.WE_Y, S.WE_TOP_Z - d2f.LENGTH / 2) * Rot(0, 90, 0)     # hinge end up, lever face toward the cap
    tip = d2f.FREE_TIP if outer is None else outer - d2f.LEVER_T
    return at * d2f.body(), at * Pos(*d2f.HINGE) * Rot(0, -d2f._angle(tip), 0) * d2f.lever()


def mount():
    """The printed mount in place with the mast at x = 0."""
    plate = B.box(MOT_X[0], MOT_X[1], *MOT_Y, PLATE_Z0, FACE_Z)
    arm = B.box(ARM_X0, MOT_X[0], ARM_Y0, MOT_Y[1], ARM_Z0, FACE_Z)
    m = plate + arm
    m -= Pos(AXIS_X, AXIS_Y, PLATE_Z0 - 1) * Cylinder(HOLE_R, PLATE_T + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    m -= B.box(AXIS_X - KEY_W / 2, AXIS_X + KEY_W / 2, AXIS_Y, MOT_Y[1] + 0.01, PLATE_Z0 - 0.01, NOTCH[1])   # the set screw's key
    for at in ARM_SCREWS:
        m -= Pos(*at, PLATE_Z0 - 1) * Cylinder(M3_CLEAR / 2, PLATE_T + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for sx in (-1, 1):
        for sy in (-1, 1):
            at = (AXIS_X + sx * M.HOLE_PITCH / 2, AXIS_Y + sy * M.HOLE_PITCH / 2)
            m -= Pos(*at, PLATE_Z0 - 1) * Cylinder(M3_CLEAR / 2, PLATE_T + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
            m -= Pos(*at, PLATE_Z0 - 1) * Cylinder(M3_HEAD_D / 2, M3_HEAD_H + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for x, y in R.LA_SCREWS:                                                   # the loop arm's two M3, nuts up into the arm's underside (T-0406)
        m -= Pos(x, y, PLATE_Z0 - 1) * Cylinder(M3_CLEAR / 2, PLATE_T + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
        m -= Pos(x, y, PLATE_Z0 - 1) * extrude(RegularPolygon((S.M3_NUT_AF + 0.2) / math.sqrt(3), 6), LA_NUT_H + 1)
    return m + wall_end_web()


def pinion():
    """The bought pinion on the shaft, hub up toward the motor, teeth down on the rack (mast at x = 0)."""
    mid = (PIN_Z[0] + PIN_Z[1]) / 2
    return Pos(AXIS_X, AXIS_Y, mid) * Rot(180, 0, 0) * KHK.build()


def motor():
    """(body, shaft) of the motor as cad/bought/__init__.py dresses it: face at z -42, shaft down (mast at x = 0)."""
    at = Pos(AXIS_X, AXIS_Y, FACE_Z) * Rot(180, 0, 0)
    return at * M.body(), at * M.shaft()


def in_place(x):
    """The drawn pieces with the mast at x (the pinion, the printed mount and the wall-end switch with its lever at rest; the
    motor is the manifest's envelope, dressed)."""
    case, lever = wall_end_switch()
    return {n: Pos(x, 0, 0) * s for n, s in (("track_motor_mount", mount()), ("track_pinion", pinion()),
                                             ("wall_end_switch", case), ("wall_end_lever", lever))}


CONTACT_MIN = 1.1      # the least transverse contact ratio this file accepts at the drawn axis [assumed: 1.2 is the usual
                       # design floor for spur gears, 1.0 is where one pair of teeth stops before the next takes over]


def contact_ratio(centre):
    """Transverse contact ratio of the pinion on a rack whose pitch line is `centre` from the pinion's axis. The rack's
    addendum counts from the pinion's pitch circle, so opening the centre distance (to give backlash) shortens it."""
    a = math.radians(RK.PRESSURE_DEG)
    r, ra, rb = S.PIN_R, KHK.OD / 2, S.PIN_R * math.cos(a)
    rack_add = RK.ADDENDUM - (centre - r)
    return (math.sqrt(ra ** 2 - rb ** 2) - r * math.sin(a) + rack_add / math.sin(a)) / (math.pi * RK.MODULE * math.cos(a))


def mesh():
    """The pinion against the rack: figures, from section_check.py's axis and `_rack.py`'s teeth. Raises on a failure."""
    out = {}
    centre = AXIS_Y - RK.PITCH_Y
    lash = 2 * (centre - S.PIN_R) * math.tan(math.radians(RK.PRESSURE_DEG))
    assert abs(KHK.PITCH_D / 2 - S.PIN_R) < 1e-9 and KHK.MODULE == RK.MODULE == S.MODULE, "the pinion is not section_check.py's"
    assert abs(lash - S.BACKLASH_NOM) < 1e-6, f"the drawn axis gives {lash:.3f} mm of backlash, not {S.BACKLASH_NOM}"
    assert abs(AXIS_Y - RK.AXIS_Y_FOR_BACKLASH) < 1e-9, "_rack.py and section_check.py put the axis in different places"
    tip_to_root = (AXIS_Y - KHK.OD / 2) - RK.ROOT_Y
    root_to_tip = (AXIS_Y - KHK.ROOT_D / 2) - RK.TIP_Y
    assert tip_to_root >= 0.25 * RK.MODULE and root_to_tip >= 0.25 * RK.MODULE, "tips reach roots: the mesh bottoms out"
    lo = (AXIS_Y - S.centre_err - KHK.OD / 2) - RK.ROOT_Y
    assert lo >= 0.25 * RK.MODULE, "the pinion's tips reach the rack's roots at the closest centre distance section_check.py allows"
    depth = RK.TIP_Y - (AXIS_Y - KHK.OD / 2)
    ratio = {k: round(contact_ratio(centre + d), 3) for k, d in (("nominal", 0.0), ("closest", -S.centre_err), ("farthest", S.centre_err))}
    assert ratio["nominal"] >= CONTACT_MIN, f"contact ratio {ratio['nominal']} at the drawn axis: under {CONTACT_MIN}"
    z_rack = (RK.FLOOR_Z_BIN, RK.CURB_Z1_BIN)
    assert z_rack[0] < PIN_TEETH_Z[0] and PIN_TEETH_Z[1] < z_rack[1], "the pinion's teeth are not within the rack's height"
    out.update(centre_distance_mm=round(centre, 3), backlash_mm=round(lash, 3),
               backlash_range_mm=(round(S.lash_lo, 2), round(S.lash_hi, 2)),
               pinion_tips_to_rack_roots_mm=round(tip_to_root, 3), rack_tips_to_pinion_roots_mm=round(root_to_tip, 3),
               working_depth_mm=round(depth, 3), contact_ratio=ratio, teeth_z=PIN_TEETH_Z, rack_z=z_rack,
               rack_face_above_and_below_teeth_mm=(round(PIN_TEETH_Z[0] - z_rack[0], 2), round(z_rack[1] - PIN_TEETH_Z[1], 2)))
    # the drawn solids: the pinion meets a base's rack only in the band between the rack's roots and tips
    rack = Pos(0, 0, -B.BASE_H) * RK.rack()            # the first base's rack, bin frame; the mast in the well at x X_WELL
    gear = Pos(R.X_WELL, 0, 0) * pinion()
    band = B.box(-1e3, 1e3, RK.ROOT_Y - 1e-6, RK.TIP_Y + 1e-6, -1e3, 1e3)
    shared = gear & rack
    assert B._vol(shared - band) < 1e-3, "the pinion meets the rack outside the band of the teeth"
    assert B._common(gear, rack - band) < 1e-3
    out["pinion_axis_over_base_1_at_home_x_mm"] = round(R.X_WELL + AXIS_X, 2)
    return out


def _leaf(bend):
    """The cap's striker leaf (mast at 0 when the cart is at the trip) bent `bend` at A, as a stack of slices along its height:
    a cantilever from the cap's floor loaded at A, straight above it (section_check.py, T-0287)."""
    face = -B.TRIP_U                                             # the cap's joint face from the mast at the trip
    u0, u1, y0, y1, z0, z1 = B.STRIKER
    a = S.rd_we_tip_z - z0                                       # 51.05
    def at(h):
        return bend * (h * h * (3 * a - h) / (2 * a ** 3) if h <= a else 1 + 1.5 * (h - a) / a)
    n, out = 57, []
    for k in range(n):
        lo, hi = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
        front = B.LEAF_RELIEF[0] if (lo + hi) / 2 > B.LEAF_RELIEF[1] else y0
        out.append((face + u0 + at((lo + hi) / 2 - z0), face + u1 + at((lo + hi) / 2 - z0), front, y1, lo, hi))
    return out


def wall_end():
    """The wall-end switch against the cap's striker as both are drawn (T-0305). Raises on a failure; returns figures.

    `past` is how far the cart has gone past the trip: -5 at the last pocket column, 0.5 where MEASURE_WALL stops at the
    latest, 2.5 on the hard stop. All x are from the mast."""
    eps, out = 1e-3, {}
    m = mount()
    motor_body = motor()[0]
    leaf_x = -B.TRIP_U + B.STRIKER[0]                            # the unbent leaf's face from the mast at the trip
    assert abs(leaf_x - S.WE_RD_TRIP_X) < 1e-9, "the drawn leaf is not where the switch trips"
    case, rest = wall_end_switch()
    bb = case.bounding_box()
    assert abs(bb.min.Y - R.WE_WEB_Y[1]) < 1e-6, "the case does not lie on the web"
    assert abs(rest.bounding_box().min.Z - S.rd_we_tip_z) < 0.35, "A is not where ICD-01 section 6 puts it"

    # 1. every setting: case and lever clear of the print, the screws and nuts in their slots, clear of motor and rear wall
    for dx in (-S.WE_RD_SLOT, 0.0, S.WE_RD_SLOT):
        c, lv = wall_end_switch(dx)
        assert B._common(c, m) < eps and B._common(lv, m) < eps, f"the switch set {dx:+} mm shares volume with its mount"
        assert B._common(c, motor_body) < eps
        for z in WE_HOLE_Z:
            shank = Pos(WE_X + dx, R.WE_WEB_Y[1] + d2f.DEPTH, z) * Rot(90, 0, 0) * Cylinder(1.0, WE_SCREW_L, align=(Align.CENTER, Align.CENTER, Align.MIN))
            seat = R.WE_WEB_Y[0] + WE_GROOVE[0]
            nut = B.box(WE_X + dx - M2_NUT_AF / 2, WE_X + dx + M2_NUT_AF / 2, seat - M2_NUT_T, seat, z - M2_NUT_AF / 2, z + M2_NUT_AF / 2)
            head = Pos(WE_X + dx, R.WE_WEB_Y[1] + d2f.DEPTH + M2_HEAD[1], z) * Rot(90, 0, 0) * Cylinder(M2_HEAD[0] / 2, M2_HEAD[1], align=(Align.CENTER, Align.CENTER, Align.MIN))
            for n, s in (("screw", shank), ("nut", nut), ("head", head)):
                assert B._common(s, m) < eps, f"the switch's {n} does not fit its slot at {dx:+} mm"
                assert B._common(s, motor_body) < eps, f"the switch's {n} meets the motor at {dx:+} mm"
            out["screw_end_to_motor_mm"] = round(shank.distance_to(motor_body), 2)
            out["screw_past_nut_mm"] = round(seat - M2_NUT_T - shank.bounding_box().min.Y, 2)
            out["head_to_rear_wall_mm"] = round(B.Y_BACK - head.bounding_box().max.Y, 2)
    assert out["screw_past_nut_mm"] >= 0.0 and out["screw_end_to_motor_mm"] >= 1.0 and out["head_to_rear_wall_mm"] >= GAP
    out["web_to_motor_mm"] = round((wall_end_web() & B.box(0, 200, MOT_Y[1] + 0.01, 300, FACE_Z + 0.01, 0)).distance_to(motor_body), 2)
    assert out["web_to_motor_mm"] >= GAP - 1e-6, "the web is under the passing gap from the motor"

    assert abs((B.STOP_U - B.STRIKER[0] - S.WE_RD_STOP_PAST) - WE_SET) < 1e-9, "the bench setting is not the cap's leaf to stop less the stop's 2.5"
    out["set_lever_behind_bumper_mm"] = round(WE_SET, 2)

    # 2. the drawn (nominal) switch along the cart's last 7.5 mm. The leaf's face from the mast is leaf_x - past until it bends.
    lever_rest = d2f.FREE_TIP + d2f.LEVER_T                      # 8.3: the lever's outer face at rest, from the holes' line
    out["lever_to_leaf_at_last_column_mm"] = round(leaf_x + S.STRIKER_GAP - WE_X - lever_rest, 2)
    assert out["lever_to_leaf_at_last_column_mm"] > 0, "the lever touches the striker at the last pocket column"
    met = leaf_x - WE_X - lever_rest                             # the leaf reaches the resting lever this far past the trip (< 0: before it)
    assert met < 0, "the striker never reaches the lever before the trip"
    out["lever_met_before_trip_mm"] = round(-met, 2)
    trip = S.SW_OP                                               # the outer face from the holes' line where the switch trips
    out["lever_past_trip_at_measure_wall_stop_mm"] = S.MW_STEP   # the unbent leaf: all of the search's last step goes into the lever
    assert S.MW_STEP <= S.SW_OT, "a search's last step is more than the lever's overtravel"
    past = S.WE_RD_STOP_PAST                                     # 2.5: the cart's last position
    bend = past - S.SW_OT                                        # 1.95: what the leaf must bend for the lever to stay in its travel
    out["leaf_bend_at_hard_stop_mm"] = round(bend, 2)
    c, pressed = wall_end_switch(outer=trip - S.SW_OT)
    assert B._common(pressed, c) < 0.5, "the lever is drawn into its case at the hard stop"      # the plunger, drawn unpressed, is all it may meet
    leaf = [Pos(-past, 0, 0) * B.box(*b) for b in _leaf(bend)]
    face_at_a = leaf_x - past + bend
    assert abs(face_at_a - (WE_X + trip - S.SW_OT)) < 1e-9
    straight = [Pos(-past, 0, 0) * B.box(*b) for b in _leaf(0.0)]
    out["leaf_to_web_at_hard_stop_mm"] = {k: round(min(s.distance_to(m) for s in ls), 2) for k, ls in (("bent", leaf), ("unbent", straight))}
    assert min(out["leaf_to_web_at_hard_stop_mm"].values()) >= 0.5, "the striker comes within 0.5 mm of the web"
    out["leaf_to_case_at_hard_stop_mm"] = round(min(s.distance_to(c) for s in leaf), 2)
    assert out["leaf_to_case_at_hard_stop_mm"] > 0

    # 3. the switches the sheet allows (OP 5.3, 6.8, 8.3), each set in its slots so it trips where the nominal one does, on a leaf that
    #    bends `pre` first: is the setting inside the slot, and does the case (5.0 from the holes' line) meet the leaf first?
    rows = {}
    for op in (S.SW_OP - S.SW_OP_TOL, S.SW_OP, S.SW_OP + S.SW_OP_TOL):
        for pre in (0.0, S.we_rd["pre"]):
            dx = leaf_x + pre - op - WE_X
            assert abs(dx) <= S.WE_RD_SLOT, f"a switch of OP {op} cannot be set in its slots"
            row = {}
            for name, p in (("search", S.MW_STEP), ("stop", past)):
                b = pre + max(0.0, p - S.SW_OT)
                near = min(x0 - p for x0, _, _, _, lo, hi in _leaf(b) if hi > S.WE_TOP_Z - d2f.LENGTH)
                row[name] = round(near - (WE_X + dx + d2f.LEVER_FACE), 2)
            rows[f"OP {op:.1f}, leaf bent {pre:.2f} at the trip"] = {"set_mm": round(dx, 2), "leaf_to_case_mm": row}
    out["switch_spread"] = rows
    return out


def check():
    """Raise AssertionError on the first failure; return the figures the finding quotes."""
    eps = 1e-3
    out = {"mesh": mesh()}
    body, shaft = motor()
    m, g = mount(), pinion()
    pieces = {"track_motor": body, "track_motor_shaft": shaft, "track_motor_mount": m, "track_pinion": g}
    names = list(pieces)
    for i, a in enumerate(names):          # 1. nothing shares volume (the shaft passes through the pinion's bore)
        for b in names[i + 1:]:
            assert B._common(pieces[a], pieces[b]) < eps, f"{a} and {b} share volume"
    assert B._common(Pos(0, 0, 0.05) * m, body) > eps, "the motor's face does not sit on the plate"
    # 2. inside the envelopes retriever_envelope.py sweeps
    env = {n: B.box(*bx) for n, bx in R.CART.items()}
    assert B._vol(m - env["track motor mount"] - env["wall-end web"] - env["wall-end web, head"] - env["wall-end web, post"] - env["wall-end web, tab"]) < eps, "the mount is outside its envelopes"
    for n, s in zip(("wall-end switch", "wall-end lever"), wall_end_switch()):
        assert B._vol(s - env[n]) < eps, f"the {n} is outside its envelope"
        assert B._common(s, m) < eps and B._common(s, body) < eps, f"the {n} meets the mount or the motor"
    out["wall_end"] = wall_end()
    assert B._vol(g - env["track pinion"]) < eps and B._vol(shaft - env["track pinion"]) < eps, "the pinion or shaft is outside its envelope"
    assert B._vol(body - env["track motor"] - env["track pinion"]) < eps, "the motor is outside its envelopes"
    # 3. clear of the rest of the cart, of the lift at its lowest pick and of the rack's curb
    clear = {}
    for n in ("track wheels, rear", "lift motor", "mast", "cart plate"):
        clear[n] = round(m.distance_to(env[n]), 2)
    for n in ("lift plate", "reach motor", "reach motor mount", "reach motor mount, flange", "lift wheels, right", "beam root block", "beam root block, lip"):
        low = B.box(*R._shift(R.LIFT[n], 0.0, R.B_MIN))
        clear[n + " (lowest pick)"] = round(min(m.distance_to(low), body.distance_to(low)), 2)
    clear["rack curb (mount)"] = round(PLATE_Z0 - RK.CURB_Z1_BIN, 2)
    tight = {k: v for k, v in clear.items() if v < GAP - 1e-6}
    assert not tight, f"the track drive comes within {GAP} mm of {tight}"
    assert m.distance_to(env["cart bridge, foot"]) < 1e-6 and m.distance_to(env["cart bridge, lug"]) < 1e-6, "the arm does not reach the bridge's face and lug"
    out["clearance_mm"] = clear
    out["pinion_hub_to_plate_hole_mm"] = round(HOLE_R - KHK.HUB_D / 2, 2)
    # the set screw: a key's way along +y from the hub to the plate's back edge is open; where it bears on the shaft
    way = B.box(AXIS_X - KEY_W / 2 + 0.01, AXIS_X + KEY_W / 2 - 0.01, AXIS_Y + KHK.HUB_D / 2, MOT_Y[1] + 5.0, NOTCH[0], NOTCH[1] - 0.01)
    assert B._common(way, m) < eps, "a hex key cannot reach the pinion's set screw"
    flat_top = TIP_Z + M.FLAT_L                                   # z -51: the flat runs 15 mm up from the shaft's end
    out["set_screw_z"] = SET_SCREW_Z
    out["set_screw_above_shaft_flat_mm"] = round(SET_SCREW_Z - flat_top, 2)   # > 0: it bears on the round, not the flat (finding T-0248)
    out["pinion_to_plate_underside_mm"] = round(PLATE_Z0 - PIN_TEETH_Z[1], 2)
    out["overhang_cap_side_mm"] = MOT_X[1]
    bb = m.bounding_box().size
    out["mount_mm"] = (round(bb.X, 2), round(bb.Y, 2), round(bb.Z, 2))
    out["mount_mm3"] = round(m.volume, 0)
    return out


def build():
    """The mount in print orientation: as it stands in the machine, the plate's underside (z -50) on the bed, so the
    wall-end web grows straight up (T-0305; it was printed face down before). The four counterbores and the key's notch open
    onto the bed: rings 1.55 mm wide and a 3 mm bridge print bare (lanes/qa/supports.md)."""
    m = mount()
    lo = m.bounding_box().min
    return Pos(-lo.X, -lo.Y, -lo.Z) * m


if __name__ == "__main__":
    for k, v in check().items():
        print(f"{k}: {v}")
