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

Every place comes from lanes/mech/section_check.py block "T-0166" and T-0189 (through retriever_envelope.py as `S`);
the rack from `_rack.py`. What this file adds is named below with its tag. `check()` proves: the pinion meshes with
the drawn rack at the stated backlash, the pieces share no volume and stay inside the envelopes retriever_envelope.py
sweeps, and the mount clears the lift at its lowest pick, the cart's rear wheels and the rack's curb.
"""
import math
import sys
from pathlib import Path

from build123d import Align, Box, Cylinder, Pos, Rot

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import _rack as RK                # noqa: E402  the rack, drawn on every base (T-0167)
import retriever_envelope as R    # noqa: E402

S, B = R.S, R.B
from bought import khk_ss1_20a as KHK, nema17_39 as M  # noqa: E402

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
    return m


def pinion():
    """The bought pinion on the shaft, hub up toward the motor, teeth down on the rack (mast at x = 0)."""
    mid = (PIN_Z[0] + PIN_Z[1]) / 2
    return Pos(AXIS_X, AXIS_Y, mid) * Rot(180, 0, 0) * KHK.build()


def motor():
    """(body, shaft) of the motor as cad/bought/__init__.py dresses it: face at z -42, shaft down (mast at x = 0)."""
    at = Pos(AXIS_X, AXIS_Y, FACE_Z) * Rot(180, 0, 0)
    return at * M.body(), at * M.shaft()


def in_place(x):
    """The drawn pieces with the mast at x (the pinion and the printed mount; the motor is the manifest's envelope, dressed)."""
    return {"track_motor_mount": Pos(x, 0, 0) * mount(), "track_pinion": Pos(x, 0, 0) * pinion()}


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
    assert B._vol(m - env["track motor mount"]) < eps, "the mount is outside its envelope"
    assert B._vol(g - env["track pinion"]) < eps and B._vol(shaft - env["track pinion"]) < eps, "the pinion or shaft is outside its envelope"
    assert B._vol(body - env["track motor"] - env["track pinion"]) < eps, "the motor is outside its envelopes"
    # 3. clear of the rest of the cart, of the lift at its lowest pick and of the rack's curb
    clear = {}
    for n in ("track wheels, rear", "lift motor", "mast", "cart plate"):
        clear[n] = round(m.distance_to(env[n]), 2)
    for n in ("lift plate", "reach motor", "reach motor mount", "reach motor mount, flange", "lift wheels, right", "beam root block"):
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
    """The mount in print orientation: upside down, the face's plane (z -42, flat across plate and arm) on the bed; the
    counterbores open upward, so nothing overhangs."""
    m = Rot(180, 0, 0) * mount()
    lo = m.bounding_box().min
    return Pos(-lo.X, -lo.Y, -lo.Z) * m


if __name__ == "__main__":
    for k, v in check().items():
        print(f"{k}: {v}")
