"""The retriever as simple solids, and proof that it clears the printed shell wherever it travels (T-0068).

Not a printed part and not a design: every solid here is an *envelope*, a box that the real cart, mast, lift
carriage, beam, head and held card must stay inside. ADR-0016 showed by arithmetic that the retriever fits the
enclosed bins; this file draws that arithmetic, moves it through every position the machine uses, and intersects
it with the shell drawn in `bin_shell.py`. `build()` returns the part that travels through the bins (lift carriage,
beam and head) so the envelope is built, size-checked and locked by CI like a part; CI therefore re-runs `verify()`
whenever the shell, the twin's numbers or this file change. `python3 cad/parts/retriever_envelope.py` prints the
clearances the finding quotes.

Sizes are not typed here. They come from `simulation/twin/params.py` (through `bin_shell.py`), from the constants
of `lanes/mech/section_check.py`, and from `bin_shell.py` where `cad` set them. The few that those files hold only
as bare numbers inside a formula are repeated below with the place they come from.

Frame: the bin frame of `bin_shell.py` and ICD-01 (x along the wall, 0 at the first bin's left edge; y front to
back, 0 at the front of the pocket block; z up, 0 at the underside of the bottom bins).

The lift position is named `b`: the height of the underside of the beam band. The relaxed cup lip is
`HEAD_DROP` below it. On level n the retriever travels at b = n * 100 + 83.1 (the lip at `TRAVEL_LIP`) and reaches down to b = n * 100 + 41.8.

What the geometry says that ADR-0016 did not (lanes/cad/findings/T-0068.md):

  * A pulley on the reach motor's shaft cannot be in the beam band: on the top level the band is at the height of
    the top guide rail, and the motor fills the corridor from front to back, so its shaft is under that rail.
  * Nothing that is rigid on the head and wider than a pocket may hang below the beam: the beam comes down to
    1 mm above the pocket walls on every pick. The tray "release finger" 34 mm off centre is such a thing.
  * A held card cannot go to the front end of the reach travel: it would pass through the front wall.

Each of those is asserted below as a collision that must be found, so the file fails if someone "fixes" one
without noticing.
"""
import contextlib
import importlib.util
import io
import math
import sys
from pathlib import Path

from build123d import Cylinder, Plane, Pos, Rot

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))
import bin_shell as B   # noqa: E402  the printed shell: frame, pieces, wall_assembly()

P, PS = B.P, B.PS       # simulation/twin/params.py and cad/parts/pocket_study.py, as bin_shell imports them
_SECTION = _HERE.parents[1] / "lanes" / "mech" / "section_check.py"


def _load_section():
    """Import lanes/mech/section_check.py for its constants. It prints and checks on import: keep it quiet, keep its verdict."""
    spec = importlib.util.spec_from_file_location("mech_section_check", _SECTION)
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            spec.loader.exec_module(mod)
        except SystemExit as exc:
            raise AssertionError(f"lanes/mech/section_check.py does not pass: {exc}") from None
    return mod


S = B.section()           # the same module object bin_shell loaded (or loads now): one import of section_check.py a process

# --- taken from the twin, the section check and the shell (change them there, not here) -----------------------
NX_BINS, NZ = P.BLOCKS_WIDE, P.BLOCKS_HIGH                   # 3 x 2 bins [assumed] params.py
H, WALL_H, FLOOR = B.H, B.WALL_H, B.FLOOR                    # 100 level pitch, 40.81 wall top, 3.0 floor (bin_shell.py)
D, Y_BACK, SHELL = B.D, B.Y_BACK, B.SHELL                    # 194 back of the pockets, 241 inner face of the back panel, 3
CARD_W, CARD_L, CARD_T = S.CARD_W, S.CARD_L, B.CARD_T        # 63.5 x 88.9 design card [assumed, ADR-0012]; 0.305 [verified, params.py]
CARD_GAP = P.CARD_CLEARANCE_MM                               # 2.0 under a travelling card [assumed]
TRAVEL_LIP = round(P.POCKET_WALL_TOP_MM + CARD_GAP + P.CARD_THICKNESS_MM, 1)   # 43.1: the cup lip over a level's underside when travelling, from the
                                                             # twin's numbers and to ICD-01 section 5's 0.1 mm, not from the drawn wall (40.81, T-0197) [derived]
HEAD_DROP, BAND = P.HEAD_DROP_MM, P.BEAM_BAND_MM             # 40 cup lip below the beam, 15 beam band [assumed] ADR-0016
HEAD_HALF = B.HEAD_HALF                                      # 20: half the head, across and along the beam [assumed] finding T-0067
BEAM_TIP_Y = B.BEAM_TIP_Y                                    # 18.5: nothing of beam or head comes further forward [derived] T-0067
PLACE_ERR = B.PLACE_ERR                                      # 0.75 placing budget [assumed] ADR-0003
ROW_FRONT, ROW_REAR = P.FRONT_ROW_Y_BIN_MM, P.REAR_ROW_Y_BIN_MM   # 48.5 and 145.5: row centres [derived] ICD-01
OVER = (P.TRAVEL_Y_MM - P.PITCH_Y_MM) / 2                    # 10: reach travel beyond each row centre [derived] ICD-01
RAIL, PLATE, GAP = S.RAIL, S.PLATE, S.GAP                    # 20 rail [verified by name]; 65 plate, 2.0 passing gap [assumed] section_check.py
MOTOR_SQ, MOTOR_LEN = S.MOTOR_SQ, S.MOTOR_LEN                # 42.3 flange [assumed]; 48 long [verified: ADR-0005]
WHEEL_REACH = S.WHEEL_OFF + S.WHEEL_OD / 2                   # 21.55: rail face to the outside of a V-wheel [assumed] section_check.py
OVERHANG = S.half                                            # 76.8: mast centre to the outside of a motor [derived from assumed]
X_WELL = -S.well_from_edge                                   # -37: mast centre with the head in the well [derived] ADR-0016
X_LAST = S.last_col                                          # 612: mast centre at the last column [derived]
X_HOME, X_STOP = S.x_lo, S.x_hi                              # -40 and 619.5: homing's farthest and the hard stop, the ends of the cart's sweep [derived]
MAST_Z0 = -S.trough + 3.0                                    # -64: foot of the mast and of the lift motor (section_check.py part 6)
PASS_Z1 = MAST_Z0 + S.lift[NZ]["mast"]                       # 176: what may stand behind the socket's web, over the screw's top, as section_check.py's
                                                             # socket ledge check has them (`passing_top`) [derived]
MAST_Z1 = MAST_Z0 + S.MAST_CUT[NZ]                           # 172: top of the column, cut to 236 mm for the cap (ADR-0016 Amendment 2)
SCREW_Z0 = S.LM_FACE_Z + S.SHAFT_CUT                         # -0.5: the lift screw stands on the lift motor's cut shaft, inside the coupler (C8, T-0374) [derived]
SCREW_Z1 = SCREW_Z0 + S.SCREW_CUT                            # 174.5: a 175 mm screw [derived]
MAST_Y = B.GUIDE_Y                                           # 229: mast centre, under the top guide rail (ADR-0016: 219 to 239)
TRACK_Y, TRACK_TOP = B.TRACK_Y, -B.BASE_H + B.TRACK_Z0 + RAIL    # 165 rail centre; -11 rail top (bin_shell.py, T-0067)
BASE_FLOOR = -B.BASE_H + SHELL                               # -67: inside floor of the base

# --- bare numbers inside section_check.py and ADR-0016, repeated here; and what this file adds. All [assumed] --
TRIP = 1.5            # mm plunger travel when the switch has tripped and the lift has stopped (section_check.py part 3)
ROOT_Y0 = D           # beam root clamp and reach belt: from the back of the pockets to the lift plate (ADR-0016 section table)
NUT_BELOW = 28.0      # mm the lift nut arm's underside below the beam band (ADR-0016 Amendment 3 C8; section_check.py block T-0290 compares)
COUPLER_L = 25.0      # mm coupler above the lift motor (section_check.py part 6)
SCREW_D = 8.0         # mm T8 [verified by name, ADR-0003]
NUT_ARM_T = 10.0      # mm height of that arm round the nut (C8, T-0374); the neck behind it keeps 12
COUPLER_D = 20.0      # mm [assumed] 5 to 8 mm flexible coupler
WHEEL_T = 10.2        # mm V-wheel thickness [assumed, not looked up]
CAP_HALF = 8.0        # mm half of the mast cap and its follower along the wall (ADR-0016 Amendment 2, B5: x X +/- 8)
# The cable loops' ends on the cart and the lift (T-0406; the loops: _loops.py; x from the mast). All [assumed design value]:
LOOP_ARM_X = (43.0, 60.0)      # the loop arm (P-034, loop_arm.py) along the wall: clear of the cart plate and wheels (32.75) and the track motor (64.7)
LOOP_MOUTH_X = 61.0            # the track loop's moving mouth, 1 mm past the arm: with the lane's shift it keeps the bend at home 1 mm off the X home stop post's foot (T-0445)
LOOP_LANE_Y = 143.4            # the track loop's moving run: 2.1 mm in front of the rail's saddles (y 153), 1.0 with a tie round the chain (T-0445; was 144)
ML_X, ML_Y = (71.0, 101.0), 209.0   # the mast loop's legs (moving, fixed) and its plane: beside the reach motor, over the track motor
ML_H, ML_W, ML_PITCH, ML_FLEX = 10.0, 13.0, 16.7, 11   # the 7 x 7 chain's outside, pitch and links between its ends: held to drag_chain.py by verify()
ML_FOOT_Z, ML_LIFT_Z = 36.0, -15.0   # the two pivots the end links stop at: absolute, and from b. Under each, 16.7 mm of end link, then room for
                               # the tube (R10) to turn: 22 mm over the track motor, 13.1 with the lift at its lowest. The fixed one may stand from z 32.7 (the
                               # chain is too short with the lift on its home switch) to 40.3 (the bend's room, ML_ROUND, is as near the end cap's gusset as it may be, 0.2): T-0445 took about the middle
ML_OVER = 1.2                  # the lift's home switch stops it this far over travel height (collide.py LIFT_TRIP 1.199)
PULLEY_D, SHAFT_D = 2 * S.PULLEY_FLANGE_R, 5.0   # mm the 16-tooth pulley's flange (13, section_check.py [assumed]); NEMA 17 shaft [assumed]
FINGER = (34.0, 4.0)  # mm tray release finger: off the cup centre along the wall (ADR-0016), and its width [assumed]
TAB_T0065 = 6.0       # mm the tray's rear push tab of T-0065 stood this far above the pocket walls (finding T-0065)
AXLE_HEAD_D = 10.0    # mm the kit's low profile M5 head across [assumed, not looked up; its height, 1.5, is section_check.py LOW_HEAD_K [verified there]]
M2_NUT = 1.6           # mm an M2 nut's height [assumed: track_motor_mount.py M2_NUT_T]
TM_MOUNT_DEPTH = 8.0   # mm the track motor's mount below the motor's face, plate and arm (T-0190): 4 mm over the rack's curb

# --- derived ----------------------------------------------------------------------------------------------------
COL_X = [B.PX / 2 + i * B.PX for i in range(NX_BINS * B.NX)]          # nine pocket columns
CORR_Y = ((D + Y_BACK) / 2 - MOTOR_SQ / 2, (D + Y_BACK) / 2 + MOTOR_SQ / 2)   # a motor centred in the clear corridor: 196.35 to 238.65
SCREW_X = -(OVERHANG - MOTOR_SQ / 2)                                 # -55.65: lift motor and screw, left of the mast
PLATE_Y = (S.LIFT_PLATE_Y0, S.LC_BACK)                               # 214.5 to 217.5: the bought lift plate on the kit's own spacers (ADR-0016
                                                                     # C7 item 8, T-0318), 1.5 in front of the mast
LIFT_SIDE = S.KP_SIDE                                                # 65.5: its side
WHEELS_X = (RAIL / 2, S.KP_COL + S.WHEEL_OD / 2)                     # 10 to 31.8: the lift wheels' outside, axles at x +-19.85
WHEELS_Z = (S.LC_AXLE[1] - S.WHEEL_OD / 2, S.LC_AXLE[0] + S.WHEEL_OD / 2)     # b - 74.7 to b - 10.8, axles at b - 22.75 and b - 62.75
B_MIN = FLOOR + CARD_T + HEAD_DROP - TRIP                            # 41.8: lowest lift position, cup on the last card of a bottom pocket
MID_HOLE_X = 10.0     # mm the two more 5.1 mm holes of the plate's middle row, either side of its centre [assumed: read off the seller's pictures; B-002 step 45]
PLATE_ROWS = (-S.KP_ROW, -S.KP_ROW / 2, 0.0, S.KP_ROW / 2, S.KP_ROW)     # mm its rows of holes along the rail
CART_Z = S.CART_PLATE_Z                                              # -9.5 to -6.5: the bought cart plate on the kit's own spacers (T-0286, T-0319)


def b_travel(level):
    """Lift position (underside of the beam band) for travelling on a level with a card held."""
    return level * H + TRAVEL_LIP + HEAD_DROP


def b_down(surface_z):
    """Lift position with the cup on a card lying at surface_z and the switch tripped."""
    return surface_z + CARD_T + HEAD_DROP - TRIP


B_MAX = b_travel(NZ - 1)                                             # 183.1

# Envelopes. x is measured from the mast centre, which is also the cup's x. Left is toward the tower.
# Fixed to the cart (z is absolute):
# The cart bridge (P-030, ADR-0016 Amendment 3 C7, drawn by parts/cart_bridge.py, T-0248, T-0319) grips the bought plate's rear
# edge at y 197.75 (a ledge over it, a stem under it between the rear wheels, one M5; C7 item 9), rises as a web 2 mm in front of
# the lift's lip, holds the mast in a foot under the lift's lowest reach and the lift motor under a shelf. Each piece is a box of
# its own so the window behind y 208 (C6 item 3) stays open for the lift.
BRIDGE_Y0, BRIDGE_Y1 = S.BRIDGE_WEB_Y                                # 198.55 to 208: the web
TM_ARM_Y1 = S.TM_Y + MOTOR_SQ / 2                                    # 224.77: the track motor mount's arm, the lug's length
LUG = (PLATE / 2 + 14.0, MAST_Z0)                                    # mm [assumed design value] the lug under that arm: to x 46.5, down to the foot's underside
CART = {
    "cart plate":           (-LIFT_SIDE / 2, LIFT_SIDE / 2, S.GR_EDGE - LIFT_SIDE, S.GR_EDGE, *CART_Z),   # bought, 65.5 square, y 132.25 to 197.75
    "track wheels, front":  (-PLATE / 2, PLATE / 2, TRACK_Y - RAIL / 2 - WHEEL_REACH, TRACK_Y - RAIL / 2, TRACK_TOP - RAIL / 2 - WHEEL_T / 2, CART_Z[0]),
    "track wheels, rear":   (-PLATE / 2, PLATE / 2, TRACK_Y + RAIL / 2, TRACK_Y + RAIL / 2 + WHEEL_REACH, TRACK_TOP - RAIL / 2 - WHEEL_T / 2, CART_Z[0]),
    # what stands on the plate under the bins: the kit's low axle heads, a pair front and rear, and the head of the grip's M5
    "cart axle heads, front": (-S.WHEEL_X - AXLE_HEAD_D / 2, S.WHEEL_X + AXLE_HEAD_D / 2, TRACK_Y - S.KP_COL - AXLE_HEAD_D / 2, TRACK_Y - S.KP_COL + AXLE_HEAD_D / 2,
                               CART_Z[1], CART_Z[1] + S.LOW_HEAD_K),
    "cart axle heads, rear": (-S.WHEEL_X - AXLE_HEAD_D / 2, S.WHEEL_X + AXLE_HEAD_D / 2, TRACK_Y + S.KP_COL - AXLE_HEAD_D / 2, TRACK_Y + S.KP_COL + AXLE_HEAD_D / 2,
                              CART_Z[1], CART_Z[1] + S.LOW_HEAD_K),
    "cart bridge's screw head": (S.GR_SCREW[0] - S.M5B_DK / 2, S.GR_SCREW[0] + S.M5B_DK / 2, S.GR_SCREW[1] - S.M5B_DK / 2, S.GR_SCREW[1] + S.M5B_DK / 2,
                                 CART_Z[1], CART_Z[1] + S.M5B_K),
    "cart bridge, ledge":   (-PLATE / 2, PLATE / 2, S.LEDGE_Y0, BRIDGE_Y0, CART_Z[0] + S.GR_SLOT, S.WEB_TOP),   # over the plate's last 1.75 mm, from z -6.4
    "cart bridge, pads":    (-PLATE / 2, PLATE / 2, S.GR_EDGE, BRIDGE_Y0, CART_Z[0], CART_Z[0] + S.GR_SLOT),    # the slot's back: two pads on the plate's edge
    "cart bridge, stem":    (-S.GR_X, S.GR_X, S.GR_Y0, BRIDGE_Y0, S.GR_Z0, CART_Z[0]),                     # under the plate, between the rear wheels
    "cart bridge, haunch":  (-S.GR_X, S.GR_X, S.GR_HAUNCH_Y0, BRIDGE_Y0, S.FOOT_TOP, S.GR_Z0),              # the stem's root, down to the foot's top
    "cart bridge, web":     (-PLATE / 2, PLATE / 2, BRIDGE_Y0, BRIDGE_Y1, MAST_Z0, S.WEB_TOP),
    "cart bridge, foot":    (-PLATE / 2, PLATE / 2, BRIDGE_Y0, MAST_Y + RAIL / 2, MAST_Z0, S.FOOT_TOP),    # the mast's socket, under the lift
    "cart bridge, shelf":   (-OVERHANG, -S.WINDOW_HALF, *CORR_Y, S.LM_FACE_Z, S.LM_FACE_Z + S.SHELF_T),     # on the lift motor's face
    "cart bridge, rib":     (-OVERHANG, -PLATE / 2, *S.RIB_Y, S.LM_FACE_Z, S.WEB_TOP),                     # the shelf's front, up to the web's top
    "cart bridge, lug":     (PLATE / 2, LUG[0], BRIDGE_Y0, TM_ARM_Y1, LUG[1], S.TM_FACE_Z - TM_MOUNT_DEPTH),   # under the track motor mount's arm
    "lift motor":           (-OVERHANG, -OVERHANG + MOTOR_SQ, *CORR_Y, MAST_Z0, MAST_Z0 + MOTOR_LEN),
    "coupler":              (SCREW_X - COUPLER_D / 2, SCREW_X + COUPLER_D / 2, sum(CORR_Y) / 2 - COUPLER_D / 2, sum(CORR_Y) / 2 + COUPLER_D / 2,
                             S.COUPLER_TOP - COUPLER_L, S.COUPLER_TOP),       # -13.7 to 11.3: a card over the motor's ring (C8, T-0374)
    "lift screw":           (SCREW_X - SCREW_D / 2, SCREW_X + SCREW_D / 2, sum(CORR_Y) / 2 - SCREW_D / 2, sum(CORR_Y) / 2 + SCREW_D / 2, SCREW_Z0, SCREW_Z1),
    "mast":                 (-RAIL / 2, RAIL / 2, MAST_Y - RAIL / 2, MAST_Y + RAIL / 2, MAST_Z0, MAST_Z1),
    # The track drive riding the cart (ADR-0027 Amendment 1, ICD-01 section 6; drawn by parts/track_motor_mount.py, T-0190):
    # the 17HS15-1504S1 shaft down under the rear pocket row, beyond the reach motor on the cap side; the pinion on its
    # shaft, meshing with the rack on the trough floor; the printed mount from the cart bridge's cap-side face (x 32.5).
    "track motor":          (S.TM_X0, S.TM_X1, S.TM_Y - MOTOR_SQ / 2, S.TM_Y + MOTOR_SQ / 2, S.TM_FACE_Z, S.TM_TOP_Z),
    "track pinion":         (S.TM_XC - S.PIN_OD / 2, S.TM_XC + S.PIN_OD / 2, S.TM_Y - S.PIN_OD / 2, S.TM_Y + S.PIN_OD / 2, S.TM_TIP_Z, S.TM_FACE_Z),
    "track motor mount":    (PLATE / 2, S.TM_X1, S.TM_Y - MOTOR_SQ / 2, S.TM_Y + MOTOR_SQ / 2, S.TM_FACE_Z - TM_MOUNT_DEPTH, S.TM_FACE_Z),
}
# The wall-end switch (S-015, ICD-01 section 6; drawn by parts/track_motor_mount.py, T-0305), nominally set: the web on the
# track motor's mount that carries it, and the D2F on edge behind the motor with its lever toward the cap, at rest. The web
# is two boxes: its widened head shuts the slots' far ends over the relieved corner of the cap's striker leaf.
WE_X0 = 87.5              # mm [assumed design value] the web's tower-side edge: 0.15 past the pinion's set-screw key way (87.35)
WE_WEB_X1 = 97.0          # mm [assumed design value] its cap-side edge below the head: 1.0 short of the unbent leaf at the hard stop (98.0)
WE_HEAD_X1 = 99.6         # mm [assumed design value] the head's: 1.5 past the slots' ends
WE_HEAD_Z0 = -14.2        # mm [assumed design value] the head's underside: 0.8 over the leaf's shoulder (bin_shell.py LEAF_RELIEF)
WE_RIB = (91.5, 234.1, -17.0)   # mm [assumed design value] the stiffening rib behind the web: to x, to y, up to z (1.05 under the lever's tip)
WE_WEB_Y = (S.WE_Y - S.SW[2] / 2 - 3.0, S.WE_Y - S.SW[2] / 2)        # 227.1 to 230.1: ICD-01 section 6's 3 mm web
WE_LEVER_X0 = S.WE_RD_DATUM_X + S.SW_TOP + S.SW_HINGE_UP             # 99.95: the lever's hinge line
WE_FREE_X1 = S.WE_RD_DATUM_X + 8.0 + S.SW_LEVER_T                    # 102.0: its outer face at rest (cad/bought/d2f.py FREE_TIP 8.0 [assumed])
CART.update({
    "wall-end web":         (WE_X0, WE_WEB_X1, TM_ARM_Y1, WE_RIB[1], S.TM_FACE_Z - TM_MOUNT_DEPTH, S.WE_TOP_Z),
    "wall-end web, head":   (WE_X0, WE_HEAD_X1, *WE_WEB_Y, WE_HEAD_Z0, S.WE_TOP_Z),
    "wall-end switch":      (S.WE_RD_DATUM_X - 1.5 - S.SW_LUG_L, S.WE_RD_DATUM_X + S.SW_TOP + 0.6, S.WE_Y - S.SW[2] / 2, S.WE_Y + S.SW[2] / 2,
                             S.WE_TOP_Z - S.SW[0], S.WE_TOP_Z),      # lugs to plunger (0.6 proud, d2f.py PLUNGER [assumed])
    "wall-end lever":       (WE_LEVER_X0, WE_FREE_X1, S.WE_Y - S.SW_LEVER_W / 2, S.WE_Y + S.SW_LEVER_W / 2,
                             S.WE_TOP_Z - S.SW_HINGE_IN - S.SW_LEVER_L, S.WE_TOP_Z - S.SW_HINGE_IN + S.SW_LEVER_T),
})
# The tab on that web the cables behind the track motor are tied to (T-0443): the web goes on toward the tower, its lower edge rising at 45 degrees
# from `WT_Z0` at the web, so it prints bare. All [assumed design value].
WT_X0, WT_Z0, WT_Z1 = 76.5, -38.0, -6.0
CART["wall-end web, tab"] = (WT_X0, WE_X0, *WE_WEB_Y, WT_Z0, WT_Z1)
MEETS_LEAF = ("wall-end switch", "wall-end lever")   # they meet the cap's striker by design, past the last column only: 4f

# The two cable loops on the cart (T-0406). The loop arm (P-034): a foot on the track motor mount's arm, a post up in front of the
# corridor, a beam over the track rail and under the bins, a leg down to the sole the track loop's moving end is tied under.
LA_FOOT_T = 6.5                # mm [assumed design value] the foot: M3 x 16 (F-004) through it and the mount's 8 mm arm into nuts in the arm's underside
LA_COL_Y, LA_BEAM_Z = (183.0, 191.0), (-9.0, -2.0)   # mm the post; the beam, 2 over the track rail and 2 under the bins' floor
LA_LEG_Y = (LOOP_LANE_Y - 3.0, LOOP_LANE_Y + 3.0)
LA_SOLE_Y, LA_SOLE_Z = (LOOP_LANE_Y - 7.5, LOOP_LANE_Y + 7.5), (-49.4, -44.4)   # as wide as the chain is high; 0.2 over the lying chain (T-0445)
LA_FOOT_Y1 = 223.0
LA_X1 = 57.0                   # mm [assumed design value] post and foot end here, 3 short of the beam: 7.7 mm to the track motor, for the cables with a tie round them (T-0443)
LA_SCREWS = ((53.0, 205.0), (53.0, 217.0))   # mm x, y of its two M3 (x 55 until T-0443)
TIE = 1.1                      # mm a 3/32 in cable tie's thickness (S-076) [assumed]
_FZ = S.TM_FACE_Z              # -42: the mount's arm's top
CART.update({
    "loop arm, foot":       (LOOP_ARM_X[0], LA_X1, LA_COL_Y[0], LA_FOOT_Y1, _FZ, _FZ + LA_FOOT_T + 3.0),     # with its screws' heads
    "loop arm, nuts":       (LA_SCREWS[0][0] - 3.5, LA_SCREWS[0][0] + 3.5, LA_SCREWS[0][1] - 3.5, LA_SCREWS[1][1] + 3.5, _FZ - 10.0, _FZ - TM_MOUNT_DEPTH),
    "loop arm, post":       (LOOP_ARM_X[0], LA_X1, *LA_COL_Y, _FZ, LA_BEAM_Z[1]),
    "loop arm, beam":       (*LOOP_ARM_X, LA_LEG_Y[0], LA_COL_Y[1], *LA_BEAM_Z),
    "loop arm, leg":        (*LOOP_ARM_X, *LA_LEG_Y, LA_SOLE_Z[1], LA_BEAM_Z[1]),
    "loop arm, sole":       (*LOOP_ARM_X, LA_SOLE_Y[0] - TIE, LA_SOLE_Y[1] + TIE, LA_SOLE_Z[0], LA_SOLE_Z[1] + TIE),   # with the ties round it
})
# The mast loop's foot (P-035, mast_loop_foot.py): an angle on the wall-end web's top, its plate between the loop's legs.
MF_Z1, MF_T = 12.0, 3.0        # mm [assumed design value] the web's raised top; the angle's two plates
MF_PLATE_X = (ML_X[1] - ML_H / 2 - MF_T, ML_X[1] - ML_H / 2)          # 93 to 96: against the fixed leg's inner side
MF_Z0 = S.TM_TOP_Z + GAP       # -1: 2 over the track motor
CART.update({
    "wall-end web, post":   (WE_X0, WE_WEB_X1, WE_WEB_Y[0], WE_WEB_Y[1] + M2_NUT, S.WE_TOP_Z, MF_Z1),
    "mast loop foot, flange": (WE_X0, WE_WEB_X1, WE_WEB_Y[0] - MF_T - 2.0, WE_WEB_Y[0], MF_Z0, MF_Z1),    # with its two M2 heads
    "mast loop foot, plate": (*MF_PLATE_X, ML_Y - ML_W / 2, WE_WEB_Y[0], MF_Z0, ML_FOOT_Z),
})
# The mast loop itself, everywhere it goes as the lift does: straight up to `ML_ROUND`[0] over the bend's highest centre, then in steps
# that follow the bend, because the end cap has a gusset in its top corner that a square top would meet at the hard stop.
ML_R = (ML_X[1] - ML_X[0]) / 2
ML_TOP_C = ML_FOOT_Z + (ML_FLEX * ML_PITCH - math.pi * ML_R + (b_travel(NZ - 1) + ML_OVER + ML_LIFT_Z - ML_FOOT_Z)) / 2   # 173.1: the bend's centre, highest
ML_ROUND = (6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, ML_R + ML_H / 2)
_mlx, _mly = sum(ML_X) / 2, (ML_Y - ML_W / 2, ML_Y + ML_W / 2)
CART["mast umbilical"] = (_mlx - ML_ROUND[-1], _mlx + ML_ROUND[-1], *_mly, min(ML_FOOT_Z, B_MIN + ML_LIFT_Z) - ML_PITCH, ML_TOP_C + ML_ROUND[0])
ML_BEND = tuple(f"mast umbilical, bend {k}" for k in range(1, len(ML_ROUND)))
for _n, _lo, _hi in zip(ML_BEND, ML_ROUND, ML_ROUND[1:]):
    _half = math.sqrt(ML_ROUND[-1] ** 2 - _lo ** 2)
    CART[_n] = (_mlx - _half, _mlx + _half, *_mly, ML_TOP_C + _lo, ML_TOP_C + _hi)
TRACK_DRIVE = ("track motor", "track pinion", "track motor mount")
# What rides the top guide rail (ADR-0016 Amendment 2, B2 and B5): a printed cap on the column's top (parts/mast_cap.py)
# and, standing on it, a roller of two MR52ZZ bearings on a pin, beside a backstop tongue. "top follower" is the part in
# the rail's bottom slot: it touches the slot's rear lip (y = 232) by design and nothing else. The drawn cap, pin and
# bearings must stay inside these two boxes (checked in verify()).
FOLLOWER = {
    "mast cap":             (-CAP_HALF, CAP_HALF, MAST_Y - RAIL / 2, MAST_Y + RAIL / 2, MAST_Z1, S.CAP_BODY_TOP),
    "top follower":         (-CAP_HALF, CAP_HALF, MAST_Y - B.RAIL_SLOT / 2 + 1.0, MAST_Y + B.RAIL_SLOT / 2, *S.ROLLER_Z),
}
# Riding the lift, in the corridor (z is measured from b). The reach drive is ADR-0016 Amendment 3 as corrected by T-0164,
# drawn by T-0168 (parts/beam_root.py, which checks its pieces inside these boxes): a NEMA 11, shaft up, beside the
# plate on the cap side; its pulley in the band; a printed root block in front of the plate that hooks over its top.
R11 = (S.mot_xc, S.mot_yc, S.R11_SQ, S.R11_LEN, S.R11_FACE)          # NEMA 11 axis x, y; flange; body; face below b
CT_X1, CT_Y = 74.0, (196.0, 201.5)   # mm [assumed design value] the reach motor mount's cable tab (T-0443): as far front as the lift may stand, 1.0 in front of the chain
PLATE_TOP = -10.0     # mm the lift plate's top below b (Amendment 3, C2: at most b - 2; T-0168 puts it level with the wheels)
LIFT = {
    "lift plate":           (-LIFT_SIDE / 2, LIFT_SIDE / 2, *PLATE_Y, PLATE_TOP - LIFT_SIDE, PLATE_TOP),   # the bought plate, its top at b - 10
    "lift wheels, left":    (-WHEELS_X[1], -WHEELS_X[0], PLATE_Y[1], MAST_Y + RAIL / 2, *WHEELS_Z),
    "lift wheels, right":   (*WHEELS_X, PLATE_Y[1], MAST_Y + RAIL / 2, *WHEELS_Z),
    "reach motor":          (R11[0] - R11[2] / 2, R11[0] + R11[2] / 2, R11[1] - R11[2] / 2, R11[1] + R11[2] / 2, R11[4] - R11[3], R11[4]),
    # the reach motor mount (P-029, C7 item 1, parts/reach_motor_mount.py): a plate on the motor's face and a flange down
    # the root block's side face; the root block is not extended
    "reach motor mount":    (S.MOUNT_LAP[1], S.MOUNT_X1, S.MOUNT_LAP[2], S.MOUNT_Y1, S.R11_FACE, S.mount_top),
    "reach motor mount, flange": (S.MOUNT_LAP[0], S.MOUNT_LAP[1], S.MOUNT_LAP[2], S.MOUNT_LAP[3], S.FLANGE_Z0, S.mount_top),
    # the mast loop's moving end is tied to a tongue hanging from the plate's edge (T-0406)
    "reach motor mount, tongue": (ML_X[0] - ML_H / 2 - 2.0, ML_X[0] - ML_H / 2, ML_Y - ML_W / 2, ML_Y + ML_W / 2, ML_LIFT_Z - ML_PITCH, S.mount_top),
    # the tab the cables that ride the lift are tied to, in front of the chain (T-0443)
    "reach motor mount, tab": (S.MOUNT_X1, CT_X1, *CT_Y, S.R11_FACE, S.mount_top),
    "reach pulley":         (R11[0] - S.PULLEY_FLANGE_R, R11[0] + S.PULLEY_FLANGE_R, R11[1] - S.PULLEY_FLANGE_R, R11[1] + S.PULLEY_FLANGE_R,
                             R11[4], 1.0 + S.BELT_W + 1.0),          # shaft, hub and pulley, from the motor's face to b + 8
    # the root block below b (parts/beam_root.py): the body behind y 196 (Amendment 3, C2) back to its seat on the plate, the hook
    # over the plate's top edge, and the lip down the plate's face (C7 item 8, T-0338)
    "beam root block":      (-20.0, S.MOUNT_LAP[0], 196.0, PLATE_Y[0], S.FLANGE_Z0, 0.0),
    "beam root block, hook": (-20.0, 20.0, PLATE_Y[0], S.LC_SADDLE_Y1, PLATE_TOP, 0.0),
    "beam root block, lip": (S.LC_LIP[0], S.LC_LIP[1], S.LC_LIP[2], PLATE_Y[0], S.LC_LIP[3], PLATE_TOP),
    # the lift nut's arm is the same print (C8 "The arm", T-0357, drawn by T-0365): the arm round the nut over the coupler, the
    # neck beside the plate's edge (its front box, and the box behind y 217.5 its back slope stays in) and the root with its gusset
    "beam root block, arm": (S.NA_X0, S.NA_STEP_X, S.na_span(S.NA_STEP_X)[0], S.NA_Y[1], -NUT_BELOW, -NUT_BELOW + NUT_ARM_T),
    "beam root block, neck": (S.NA_STEP_X, S.NA_EDGE_X, S.NA_FRONT[1][1], S.LC_BACK, *S.NA_NECK_Z),
    "beam root block, neck's back": (S.NA_STEP_X, S.NA_BACK[1][0], S.LC_BACK, S.na_span(S.NA_STEP_X)[1], *S.NA_NECK_Z),
    "beam root block, root": (S.NA_GUSSET_X, -20.0, S.NA_FRONT[1][1], PLATE_Y[0], *S.NA_ROOT_Z),
}
# Gaps under the passing gap that are known: (lift envelope, cart envelope) -> mm as drawn. The checks that hold
# the 2 mm (cart_bridge.check(), tests/test_reach.py) take exactly these and nothing else, and fail once one is gone.
OPEN_GAPS = {}
ACCEPTED_GAPS = {("lift plate", "cart bridge, shelf"): 1.75,   # C7 item 8 accepts it: 0.25 less than beside a 65 mm plate, both hang on the one bridge
                 **{("reach motor mount", n): 1.8 for n in ("mast umbilical",)},   # the loop's near leg rides the lift itself (T-0406)
                 ("reach motor mount, tongue", "mast umbilical"): 0.0,    # it is tied to it
                 ("reach motor mount, tab", "mast umbilical"): 1.0,       # beside the same leg (T-0443)
                 ("reach motor", "cart plate"): 1.75}          # the same 0.25, the cart's plate this time (T-0319): the lift stands on that plate
# The beam over the pockets and its root (z from b). Both stay inside a level's headroom except in the well: the root
# clamp starts at the plane of the bins' backs, so it passes 1 mm over the pocket block like the beam does.
BELT_FRONT = S.TIP[1] - S.off - S.BELT_T / 2                         # 18.12: the reach belt's back round the tip idler (T-0168)
BEAM = (-HEAD_HALF, HEAD_HALF, min(BEAM_TIP_Y, BELT_FRONT), D, 0.0, BAND)   # section_check.py places the tip idler by its flange
                                                                     # (18.75), so the belt round it stands 0.38 mm in front of
                                                                     # the beam-tip line; finding T-0168 proposes moving it back
ROOT = (-PLATE / 2, PLATE / 2, ROOT_Y0 - 0.5, PLATE_Y[0], 0.0, BAND)   # from 193.5: the outer corner idler's flange reaches
                                                                     # y 193.57 (Amendment 3, C5), 0.43 over the pockets' back
DRIVE = (5.0, 56.0, D + GAP, 217.0, 0.0, BAND)  # the drive at band height: belt turns, pulley (Amendment 3, C5 says from y 193.5:
                                                # that sliver is the outer corner idler's flange, inside ROOT; past the plate's
                                                # edge (x 32.5) nothing stands in front of y 204, and a box to 56 in front of
                                                # 194 would pass through the first bin's pockets as the lift changes level)
# The Z home switch's cradle on the root block's left column (ADR-0020, placed by T-0165, drawn by T-0182): the switch
# beside the flat at x -23.7 to -17.9, over the rear row (y 181 to 193.8), and the outboard ear its screws' heads sit on (T-0418; the
# nuts sat there until then, and the heads where no key reaches them). In the band, like the beam, so it passes over the pockets as the
# beam does; 8.4 mm wider than the beam on the tower side.
ZH_EAR, ZH_CLR = 2.5, 0.1                                            # mm ear, clearances [assumed design values]
ZH_HEAD = 2.0                                                        # mm M2 socket head, height [verified: https://accu-components.com/us/metric-cap-head-screws/3794-SSCF-M2-10-A2, 2026-12-24]
ZHOME = (round(S.HS_X[0] - ZH_CLR - ZH_EAR - ZH_HEAD - ZH_CLR, 2), S.ROOT_COL_L[0], S.ROOT_Y0, D, 0.0, BAND)   # x -28.4 to -15.9
# The reach's home switch on the root block, in front of that cradle (T-0417): its screws' heads in front, the web's nuts and screw ends behind;
# on the tower side as far as the lugs of a switch at the end of its slots, with 1.7 mm for the two wires
YHOME = (round(S.YH_DATUM_X - S.YH_SLOT - 1.5 - S.SW_LUG_L - 1.7, 2), -HEAD_HALF, S.YH_CASE_Y[0] - 2.1, S.ROOT_Y0, 0.0, BAND)   # x -31.55 to -20, y 166.6 to 180
BAND_PARTS = {"beam band": BEAM, "beam root clamp": ROOT, "reach drive": DRIVE, "z home switch": ZHOME, "y home switch": YHOME}
HEAD_Y = (ROW_FRONT - OVER, ROW_REAR + OVER)                         # 38.5 to 155.5: where the cup centre can be
CARD_Y = (ROW_FRONT - PLACE_ERR, ROW_REAR + OVER)                    # with a card held: not in front of the front row (see what-if 4)
CARD_Y_ALONG = (ROW_REAR - PLACE_ERR, ROW_REAR + OVER)               # travel rule (ADR-0016 Amendment 1): with a card held, the
                                                                     # track moves only with the head over the rear row


def _shift(bx, dx=0.0, dz=0.0):
    return (bx[0] + dx, bx[1] + dx, bx[2], bx[3], bx[4] + dz, bx[5] + dz)


def _span(bx, x0, x1, z0=0.0, z1=0.0):
    """A box swept from mast position x0 to x1 and, if it rides the lift, from lift position z0 to z1."""
    return (bx[0] + x0, bx[1] + x1, bx[2], bx[3], bx[4] + z0, bx[5] + z1)


def head_box(cup_y0, cup_y1, z0, z1):
    """The head between two cup positions along the beam, from z0 up to z1 (absolute)."""
    return (-HEAD_HALF, HEAD_HALF, cup_y0 - HEAD_HALF, cup_y1 + HEAD_HALF, z0, z1)


def card_box(cup_y0, cup_y1, z0, z1, err=0.0):
    """A held card between two cup positions, its underside at z0 and its top at z1 (absolute), `err` wider all round."""
    return (-CARD_W / 2 - err, CARD_W / 2 + err, cup_y0 - CARD_L / 2 - err, cup_y1 + CARD_L / 2 + err, z0, z1)


def solid(bx):
    return B.box(*bx)


def plate_holes():
    """[(across the rail, along it, diameter)] of the bought gantry plate's 15 round holes, from its middle: twelve of 5.1 mm and three
    of 7.2 for the eccentrics. Two columns of five; between them one hole in each of the rows at +-10 and three in the middle row.
    Places and sizes off the sheet section_check.py cites (block "T-0318"); that S-024's plate has them is [assumed: read off the
    seller's pictures, finding T-0539; B-002 step 45]. An outer row has a slot (KP_SLOT) between its wheel holes, no hole."""
    out = [(-S.KP_COL, row, S.KP_ECC if row in (-S.KP_ROW, 0.0, S.KP_ROW) else S.KP_HOLE) for row in PLATE_ROWS]
    out += [(S.KP_COL, row, S.KP_HOLE) for row in PLATE_ROWS] + [(0.0, row, S.KP_HOLE) for row in PLATE_ROWS[1:4]]
    return out + [(x, 0.0, S.KP_HOLE) for x in (-MID_HOLE_X, MID_HOLE_X)]


def lift_plate(tapped=True):
    """The bought lift plate with its holes, in the lift's frame (z from b): what the root block must meet (T-0338). Outline and R3
    corners off the same sheet as `plate_holes()`. The three 7.2 mm holes for the eccentrics stand on the tower side. The two
    M3 are drilled 2.5 and tapped by the builder and are drawn at 2.5 (`tapped`); the six 3 mm slots along two edges, which the
    sheet and the seller's pictures both show, are left out."""
    x1, zc = LIFT_SIDE / 2, PLATE_TOP - LIFT_SIDE / 2
    y0, t, r3 = PLATE_Y[0], PLATE_Y[1] - PLATE_Y[0], 3.0
    across = lambda x, z, d: Pos(x, y0 + t / 2, z) * (Rot(90, 0, 0) * Cylinder(d / 2, t + 0.02))
    p = B.box(-x1 + r3, x1 - r3, *PLATE_Y, zc - x1, zc + x1) + B.box(-x1, x1, *PLATE_Y, zc - x1 + r3, zc + x1 - r3)
    for sx in (-1, 1):
        for sz in (-1, 1):
            p += Pos(sx * (x1 - r3), y0 + t / 2, zc + sz * (x1 - r3)) * (Rot(90, 0, 0) * Cylinder(r3, t))
    for x, row, d in plate_holes():
        p -= across(x, zc + row, d)
    half, w = S.KP_SLOT
    for row in (-S.KP_ROW, S.KP_ROW):
        p -= B.box(-half, half, y0 - 0.01, y0 + t + 0.01, zc + row - w / 2, zc + row + w / 2)
    for sx in (-1, 1) if tapped else ():
        p -= across(sx * S.LC_M3[0], S.LC_M3[1], 2.5)
    return p


def cart_plate():
    """The bought cart plate with its holes, in the cart's frame: the same plate (`lift_plate`, whose evidence it shares) lying down,
    nothing drilled in it. Its rows of wheel holes run along the wall and the column with the 7.2 mm holes is the front one (C7 item 9)."""
    flat = Plane(origin=(0, TRACK_Y, CART_Z[0]), x_dir=(0, 1, 0), z_dir=(1, 0, 0))     # the lift's x to y, its z to x, its y to z
    p = flat.location * (Pos(0, -PLATE_Y[0], -(PLATE_TOP - LIFT_SIDE / 2)) * lift_plate(tapped=False))
    # B-002 step 45 may read another distance from the middle hole to the rear edge: the holes stay, the edge goes to GR_EDGE
    edge, half = TRACK_Y + LIFT_SIDE / 2, LIFT_SIDE / 2
    if S.GR_EDGE > edge + 1e-6:
        p += B.box(-half + 3.0, half - 3.0, edge - 1.0, S.GR_EDGE, *CART_Z)
    elif S.GR_EDGE < edge - 1e-6:
        p &= B.box(-half, half, 0.0, S.GR_EDGE, *CART_Z)
    return p


# --- the retriever at one position (for build() and for anyone who wants to draw it) ------------------------------
def retriever(x, b, cup_y, card=True):
    """Every envelope with the mast at x, the lift at b and the cup at cup_y: a list of (name, group, box)."""
    out = [(n, "cart", _shift(bx, x)) for n, bx in CART.items()]
    out += [(n, "cart", _shift(bx, x)) for n, bx in FOLLOWER.items()]
    out += [(n, "lift", _shift(bx, x, b)) for n, bx in LIFT.items()]
    out += [(n, "lift", _shift(bx, x, b)) for n, bx in BAND_PARTS.items()]
    out.append(("head", "head", _shift(head_box(cup_y, cup_y, b - HEAD_DROP, b), x)))
    if card:
        out.append(("held card", "card", _shift(card_box(cup_y, cup_y, b - HEAD_DROP - CARD_T, b - HEAD_DROP), x)))
    return out


CART_WHERE = "track travel, homing's farthest to the hard stop"


# --- everywhere it goes ---------------------------------------------------------------------------------------------
def sweeps(card):
    """The volumes the retriever passes through, with or without a held card: a list of (name, where, box).

    Supersets on purpose, so that one box stands for many positions:
      * cart parts: from homing's farthest (3 mm past the well) to the hard stop (7.5 mm past the last column);
      * what rides the lift (lift parts, beam, head, held card) along the wall: from homing's farthest too, because it is on
        the cart when the cart homes (T-0319, T-0197);
      * lift parts in the corridor: every column and the well, over the whole lift travel at once;
      * beam and its root: along the whole wall, from 1 mm over a level's pocket walls to its travel height;
      * head over the pockets: along the whole wall at each level's travel height;
      * a held card: along the whole wall only over the rear row (the travel rule), and along the beam at each column;
      * down to the floor and back at every pocket and tray, and over the whole lift travel in the well.
    """
    out = []
    for n, bx in CART.items():
        out.append((n, CART_WHERE, _span(bx, X_HOME, X_STOP)))
    for n, bx in LIFT.items():
        out.append((n, "track travel, any lift height", _span(bx, X_HOME, X_LAST, B_MIN, B_MAX)))
    cy0, cy1 = CARD_Y if card else HEAD_Y
    for lv in range(NZ):
        bt = b_travel(lv)
        where = f"track travel, level {lv}"
        for n, bx in BAND_PARTS.items():      # the band comes down to 1 mm over the walls at any pocket of the level
            out.append((n, where, _span(bx, X_HOME, X_LAST, lv * H + B_MIN, bt)))
        out.append(("head", where, _span(head_box(*HEAD_Y, bt - HEAD_DROP, bt), X_HOME, X_LAST)))
        if card:
            out.append(("held card", where + ", over the rear row",
                        _span(card_box(*CARD_Y_ALONG, bt - HEAD_DROP - CARD_T, bt - HEAD_DROP), X_HOME, X_LAST + PLACE_ERR)))
            for col, x in enumerate(COL_X):
                out.append(("held card", f"along the beam at column {col}, level {lv}",
                            _shift(card_box(cy0, cy1, bt - HEAD_DROP - CARD_T, bt - HEAD_DROP, PLACE_ERR), x)))
    for pocket in pockets():
        lv, bt = pocket["level"], b_travel(pocket["level"])
        x, y, surface = pocket["x"], pocket["y"], pocket["surface"]
        where = f"down and up at {pocket['name']}"
        out.append(("beam band", where, _span(BEAM, x, x, b_down(surface), bt)))
        out.append(("head", where, _shift(head_box(y, y, surface, bt), x)))
        if card:
            out.append(("held card", where, _shift(card_box(y, y, surface, bt - HEAD_DROP), x)))
    where = "lift travel in the well"
    for n, bx in BAND_PARTS.items():
        out.append((n, where, _span(bx, X_WELL, X_WELL, B_MIN, B_MAX)))
    out.append(("head", where, _shift(head_box(*HEAD_Y, B_MIN - HEAD_DROP, B_MAX), X_WELL)))
    if card:
        out.append(("held card", where, _shift(card_box(cy0, cy1, B_MIN - HEAD_DROP - CARD_T, B_MAX - HEAD_DROP, PLACE_ERR), X_WELL)))
    return out


def pockets():
    """Every place the cup goes down: 36 grid positions less the photo station's two, three of them trays. `surface` is where
    the bottom card lies. The station's positions are not pockets: the twin has none to address there and the cup never
    goes down into them (ADR-0013 Amendment 1); bay 1 holds the camera and strip seats (T-0217)."""
    trays = {(c * B.NX + i, lv) for _, c, lv, i, _ in B.tray_pockets()}
    station = {(c * B.NX + i, lv, "front" if j == 0 else "rear") for c, lv, i, j in B.station_pockets()}
    out = []
    for lv in range(NZ):
        for col, x in enumerate(COL_X):
            for row, y in (("front", ROW_FRONT), ("rear", ROW_REAR)):
                if (col, lv, row) in station:
                    continue
                tray = row == "front" and (col, lv) in trays
                out.append({"name": f"{'tray' if tray else 'pocket'} column {col}, {row} row, level {lv}", "level": lv, "x": x, "y": y,
                            "tray": tray, "surface": lv * H + (B.TRAY_DATUM if tray else FLOOR)})
    return out


def rail(yc, z_slot, up):
    """A bought 2020 rail in its pieces (ADR-0027: 543 + 216 mm per add-on; T-0187 the track, T-0252 the top), with the
    slots something uses (bin_shell.py)."""
    return B.top_rail_body() if up < 0 else B.track_rail_body()


# The top rail's seams (ADR-0027 section 2, T-0252)
FOLLOWER_ROLLER_D = S.BRG_OD   # 5.0 mm the follower's roller, MR52ZZ [verified: section_check.py part 11's source, 2026-12-05]
SEAM_STEP_LIMIT = 0.2     # mm step across a seam [assumed] ADR-0027 section 2; B-006 measures it with a feeler gauge
SEAM_GAP_LIMIT = 1.0      # mm gap along the wall at a seam [derived] ADR-0027 section 2: the roller dips 0.05 mm


# --- checks ---------------------------------------------------------------------------------------------------------
NEAR = 8.0            # mm: clearances are measured to every piece whose bounding box comes this close
REST = 1.0            # mm: going down into a pocket, the clearance of head and card (not the overlap check) is measured from
                      # this far above the floor they come to rest on, to what stands beside them: resting there is the purpose
ROUND = 0.02          # mm: the travel lip is stated to 0.1 mm (TRAVEL_LIP); from the drawn wall (40.81) and card (0.305) it would be 43.115
FLOORS = {            # the least clearance each envelope may have to anything printed or bought, by design
    "held card": 0.15,        # inside a pocket: 0.7 a side, 0.2 past the separator lip (finding T-0057). Guided, so contact is the lead-in's job
    "beam band": 1.0,         # over the pocket walls with the cup on the last card (ADR-0016 headroom table)
    "beam root clamp": 1.0,   # the same, over the back edge of the pocket block
    "reach drive": 1.0,       # a band part: under the lid by the band's 1.9 less what the lid's bosses take (T-0168)
    "z home switch": 1.0,     # a band part: over the rear row's walls as the beam is (T-0182)
    "y home switch": 1.0,     # the same, in front of it (T-0417)
    "loop arm, sole": 1.0,    # its ties past the track rail's saddles (T-0406)
}
FLOORS["track pinion"] = 0.25 * S.MODULE   # its tips over the rack's roots: the standard tip clearance (T-0190; 0.87 drawn)
FLOORS["mast cap"] = 2.0                    # its top is 2.2 mm under the rail (section_check.py part 11): the rail may come down 1.9
FLOORS["cart plate"] = 1.0                  # 1.5 over the track rail its own wheels run on (section_check.py, T-0286)
FLOOR_DEFAULT = S.GAP     # 2.0: everything else that passes something
# Past the travel (well to last column) the cart goes on to homing's farthest and to the hard stop. There these may come nearer
# than their floor, as near as this and no nearer: (cart envelope, obstacle piece) -> mm. `verify()` still holds the floor inside the travel.
_AT_HOME = 0.2                               # the lift motor to the tower's outer wall at 3 mm of homing overtravel (section_check.py, T-0286)
END_FLOORS = {"lift motor": _AT_HOME, "cart bridge, shelf": _AT_HOME, "cart bridge, rib": _AT_HOME,
              "track motor": 0.0,            # its flange ends level with its mount, over the same stop face; 4f holds STOP_CLEAR to the cap's wall
              "track motor mount": 0.0,      # it is what meets the cap base's stop face
              "track wheels, rear": 1.3,     # to the X home stem's legs (T-0379): their box is 32.5 wide and goes to 3 mm past the well; the wheels' 31.95 and
                                             # the stop post, which ends the cart 2.75 past it, leave 2.1 (section_check.py "a rear wheel clear of the legs")
              "wall-end web": 1.0, "wall-end web, head": 0.8,   # to the striker's leaf at the hard stop: WE_WEB_X1 and WE_HEAD_Z0 below (T-0305)
              "mast umbilical": 1.5, **{n: 0.2 for n in ML_BEND},      # to the end cap's wall and the gusset in its top corner (T-0406)
              "wall-end switch": 0.0, "wall-end lever": 0.0}   # they meet the striker's leaf: track_motor_mount.wall_end() works it out


def _near(a, b, grow=0.0):
    return all(a[i] < b[i + 3] + grow and b[i] < a[i + 3] + grow for i in range(3))


def _bbt(bx):
    return (bx[0], bx[2], bx[4], bx[1], bx[3], bx[5])


def verify():
    """Raise AssertionError if the retriever touches the shell anywhere it travels. Returns the numbers for the finding."""
    eps = 1e-3
    out = {}

    # 0. This file, the section check and the twin describe the same retriever.
    assert abs(B_MIN - S.low) < 0.02 and abs((B_MAX - B_MIN) - S.lift[NZ]["travel"]) < 0.02, "lift range differs from section_check.py"
    assert abs((B_MAX - B_MIN) - P.TRAVEL_Z_MM) < 0.02, "lift travel differs from the twin"
    assert abs((X_LAST - X_WELL) - P.TRAVEL_X_MM) < 1e-6 and abs(X_WELL - (P.WELL_X_MM + COL_X[0])) < 1e-6, "track travel differs from the twin"
    assert abs((HEAD_Y[1] - HEAD_Y[0]) - P.TRAVEL_Y_MM) < 1e-6, "reach travel differs from the twin"
    assert abs(PLATE_Y[0] - S.lift_front) < 0.05 and abs(PLATE_Y[1] - PLATE_Y[0] - S.PLATE_READ_T) < 1e-6, "the lift plate is not where the bought kit's spacers put it (C7 item 8)"
    assert MAST_Y - RAIL / 2 - PLATE_Y[1] >= 1.0, "the lift plate comes within 1 mm of the column its wheels run on"
    assert abs(b_travel(0) + BAND + P.LID_CLEARANCE_MM - H) < 0.02, "headroom stack differs from the twin"
    out["lift_positions_mm"] = {"lowest": round(B_MIN, 2), "travel_level_0": round(b_travel(0), 2), "highest": round(B_MAX, 2)}
    # ADR-0016 Amendment 2 (T-0126, drawn by T-0147): the mast and the top guide's lever as section_check.py has them
    assert abs((MAST_Z1 - MAST_Z0) - S.MAST_CUT[NZ]) < 1e-6 and abs(MAST_Z1 - S.mast_top) < 1e-6, "the mast column differs from section_check.py's MAST_CUT"
    assert abs((PASS_Z1 - MAST_Z0) - S.lift[NZ]["mast"]) < 1e-6 and abs(PASS_Z1 - (S.SOCKET_Z0 - S.GAP)) < 1e-6, \
        "the screw's room no longer tops out where section_check.py's socket ledge check has them"
    assert abs(FOLLOWER["mast cap"][5] - S.CAP_BODY_TOP) < 1e-6 and FOLLOWER["top follower"][4:] == S.ROLLER_Z, "the cap or the roller differs from section_check.py"
    contact_z = S.RAIL_Z0 + S.LIP_T - S.LIP_LAND / 2                     # 181.625: where the roller meets the rear lip
    lever = contact_z - (TRACK_TOP - RAIL / 2)                            # from the track rail's centre, about which the cart tips
    assert abs(lever - S.GUIDE_H) < 0.05, f"section_check.py's GUIDE_H is {S.GUIDE_H}, the drawn lever of the top guide {lever:.3f}"
    # ADR-0027 (T-0252): both rails start on the tower's stop at section_check.py's datum and are cut where its part 0027
    # cuts them; the tower socket is its SOCKET_L long. (Its part 12 seats the cut rail, T-0297.)
    assert abs(B.top_rail_span()[0] - S.rail_x0) < 1e-6 and abs(B.END_SEAT_L - S.SOCKET_L) < 1e-6, "the rails' datum or the socket differ from section_check.py"
    assert abs(B.top_rail_pieces()[0][1] - B.top_rail_pieces()[0][0] - S.RAIL_STARTER) < 1e-6, "the starter's rail piece differs from section_check.py"
    out["top_guide_lever_mm"] = round(lever, 3)
    # the moment on an upper bin's shelf: shelf_sag() and section_check.py (ADR-0016 Amendment 2, B4: 1.49 N m)
    moment = B.shelf_sag(B.build_shell())[1]
    assert abs(moment - S.m_full) / S.m_full < 0.02, f"shelf_sag() takes {moment:.0f} N mm, section_check.py {S.m_full:.0f}"
    out["shelf_moment_Nmm"] = {"shelf_sag()": round(moment), "section_check.py": round(S.m_full)}

    wall = B.wall_assembly()
    obstacles = [(tag, piece, s, B._bb(s)) for tag, piece, s in wall]
    top_rail, track_rail = rail(MAST_Y, NZ * H, -1), rail(TRACK_Y, TRACK_TOP - RAIL, 1)
    obstacles += [("top guide rail", "rail", top_rail, B._bb(top_rail)), ("track rail", "rail", track_rail, B._bb(track_rail))]
    runs_on = {"track wheels, front": "track rail", "track wheels, rear": "track rail"}   # wheels touch their rail by design
    # The pinion meshes with the rack on every base's trough floor (T-0190): against a base it is checked with the band of
    # the teeth (rack roots to tips) taken out; parts/track_motor_mount.py checks the mesh itself.
    mesh_band = B.box(-1e4, 1e4, S.PITCH_LINE_Y - 1.25 * S.MODULE - 1e-3, S.RACK_TIP_Y + 1e-3, S.FLOOR_Z - 1.0, S.CURB_TOP + 1e-3)
    bases = ("base", "base_pi", "base_board", "cap_base")   # the cap's base carries the rack's 22-tooth stub (T-0191)
    cap_pieces = ("cap_base", "cap", "cap_top", "cap_lid")   # ADR-0027's 82 mm cap (T-0191): checked like any piece, and in 4f to the hard stop

    # The cart plate's left edge pushes the X home switch's stem and ends on the stop post, by design (T-0379): step 4i has both. What
    # begins right of that edge follows it and can meet neither the nib, which leans ahead of it, nor the post.
    import _xhome
    x_home = {"stem": _xhome.stem(), "nib": _xhome.nib(), "post": _xhome.post()}

    # 1. Zero overlap, with and without a held card, everywhere; and the smallest clearance of each envelope.
    closest = {}                                  # envelope name -> (clearance, where, piece)
    seen = set()
    checked = 0
    past_travel = {}                              # cart envelope -> (clearance, piece) where it passes nearer than its floor beyond the travel
    for card in (False, True):
        for name, where, bx in sweeps(card):
            if (name, where, bx) in seen:         # the cart and the corridor parts do not change with a card
                continue
            seen.add((name, where, bx))
            body, bb = solid(bx), _bbt(bx)
            for tag, piece, s, sb in obstacles:
                if runs_on.get(name) == tag or not _near(bb, sb, NEAR):
                    continue
                checked += 1
                if name in MEETS_LEAF and piece == "cap_base":      # the leaf bends out of their way past the last column (4f)
                    s = s - B.striker_box(NX_BINS * B.W)
                if piece == "tower_base" and where == CART_WHERE and bx[0] - X_HOME >= CART["cart plate"][0] - 1e-9:
                    s = s - (x_home["stem"] if name == "cart plate" else x_home["nib"]) - x_home["post"]   # the plate's edge ends on them (4i)
                if name == "track pinion" and piece in bases:
                    rest = body - mesh_band
                    assert B._common(rest, s) < eps, f"{name} hits {tag} outside the rack's teeth ({where})"
                    gap = rest.distance_to(s - mesh_band)
                    if gap < closest.get(name, (1e9,))[0]:
                        closest[name] = (gap, where + ", outside the teeth", tag)
                    continue
                if _near(bb, sb):
                    assert B._common(body, s) < eps, f"{name} hits {tag} ({where}{', card held' if card else ''})"
                if where.startswith("down and up") and name != "beam band":
                    above = s & B.box(bx[0] - NEAR, bx[1] + NEAR, bx[2] - NEAR, bx[3] + NEAR, bx[4] + REST, bx[5] + NEAR)
                    if B._vol(above) < eps:
                        continue
                    gap = solid(bx[:4] + (bx[4] + REST, bx[5])).distance_to(above)
                else:
                    gap = body.distance_to(s)
                if where == CART_WHERE and name in END_FLOORS and gap < FLOORS.get(name, FLOOR_DEFAULT) - ROUND:
                    assert gap >= END_FLOORS[name] - ROUND, f"{name} comes within {gap:.2f} mm of {tag} between homing's farthest and the hard stop"
                    if gap < past_travel.get(name, (1e9,))[0]:
                        past_travel[name] = (gap, tag)
                    gap, where_ = solid(_span(CART[name], X_WELL, X_LAST)).distance_to(s), "track travel, well to last column"
                else:
                    where_ = where
                if gap < closest.get(name, (1e9,))[0]:
                    closest[name] = (gap, where_, tag)
    out["past_the_travel_mm"] = {n: (round(g, 2), tag) for n, (g, tag) in sorted(past_travel.items())}
    # 1c. What rides the top guide rail (Amendment 2, B5), swept over the whole track travel: the cap clears everything by
    #     the default floor; the follower touches the rear lip of the rail's bottom slot and nothing else, and stays
    #     clear of both sockets.
    lip_y = MAST_Y + B.RAIL_SLOT / 2
    for name, bx in FOLLOWER.items():
        swept = _span(bx, X_WELL, X_LAST)
        body, bb = solid(swept), _bbt(swept)
        for tag, piece, s, sb in obstacles:
            if not _near(bb, sb, NEAR):
                continue
            assert B._common(body, s) < eps, f"{name} hits {tag} somewhere along the track"
            gap = body.distance_to(s)
            if name == "top follower" and tag == "top guide rail":
                assert gap < 1e-6, "the follower does not reach the top guide rail's rear lip"
                continue
            if gap < closest.get(name, (1e9,))[0]:
                closest[name] = (gap, "track travel", tag)
    for x in (X_WELL, (X_WELL + X_LAST) / 2, X_LAST):
        f = solid(_shift(FOLLOWER["top follower"], x))
        assert B._common(Pos(0, 0.05, 0) * f, top_rail) > eps, "the follower does not bear on the slot's rear lip"
        assert B._common(Pos(0, -(S.SLOT_W - S.BRG_OD) + 0.05, 0) * f, top_rail) < eps, "the follower has less play forward than the slot gives"
    lv = (NZ - 1) * H
    sockets = [("tower socket", Pos(-B.TOWER, 0, lv) * B._rail_socket("tower"))]      # the cap has none since T-0252
    foll = solid(_span(FOLLOWER["top follower"], X_WELL, X_LAST))
    out["follower_to_sockets_mm"] = {t: round(foll.distance_to(s), 2) for t, s in sockets}
    assert min(out["follower_to_sockets_mm"].values()) >= 20.0, "the follower comes within 20 mm of a socket (section_check.py part 12)"
    # 1c'. The seams of the top rail (ADR-0027 section 2, T-0252). The follower crosses every seam between two pieces that
    #      lies inside its travel, on the rear lip of both: just short of the seam it bears on the left piece, just past it
    #      on the right. The last piece's right end (the last column's face) lies outside the travel. As drawn the ends
    #      touch and line up; the step a seam may have is ADR-0027's [assumed] 0.2 mm (B-006 measures it), and a gap
    #      lowers the 5 mm roller by its sagitta: SEAM_GAP_LIMIT's dip is what ADR-0027 accepts.
    pieces = B.top_rail_pieces()
    half = (FOLLOWER["top follower"][1] - FOLLOWER["top follower"][0]) / 2
    crossed = []
    for (a0, a1), (b0, b1) in zip(pieces, pieces[1:]):
        seam = a1
        assert X_WELL + half < seam < X_LAST - half, f"the seam at x {seam:g} is not crossed by the follower's travel"
        for x, (p0, p1) in ((seam - half - 0.5, (a0, a1)), (seam + half + 0.5, (b0, b1))):
            piece = B.rail_body(p0, p1, MAST_Y, NZ * H, up=-1, far_slot=True)
            f = solid(_shift(FOLLOWER["top follower"], x))
            assert B._common(f, piece) < eps and B._common(Pos(0, 0.05, 0) * f, piece) > eps, \
                f"the follower does not run on the rear lip of the piece x {p0:g} to {p1:g} at the seam x {seam:g}"
        crossed.append(seam)
    assert pieces[-1][1] > X_LAST + half, "the follower runs off the last piece's end"
    roller_r = FOLLOWER_ROLLER_D / 2
    dip = lambda g: roller_r - math.sqrt(roller_r ** 2 - (g / 2) ** 2)
    out["top_rail_seams_crossed"] = crossed
    out["top_rail_seam"] = {"step_limit_mm [assumed] ADR-0027": SEAM_STEP_LIMIT, "gap as drawn": 0.0,
                            f"roller dip at a {SEAM_GAP_LIMIT:g} mm gap [derived]": round(dip(SEAM_GAP_LIMIT), 3),
                            "roller dip at a 0.3 mm gap [derived]": round(dip(0.3), 4)}
    assert dip(SEAM_GAP_LIMIT) < 0.06, "a 1 mm gap at a seam lowers the roller more than ADR-0027 says (0.05 mm)"

    # 1d. The drawn cap, pin and roller (parts/mast_cap.py) inside their envelopes, on the real column, and doing their jobs.
    import mast_cap as MC
    sys.path.insert(0, str(_HERE.parent))
    from bought import vslot2020
    drawn = MC.in_place(X_WELL)
    column = Pos(X_WELL - RAIL / 2, MAST_Y - RAIL / 2, MAST_Z0) * vslot2020.build(MAST_Z1 - MAST_Z0, "z")
    room = solid(_shift(FOLLOWER["mast cap"], X_WELL)) + solid(_shift(FOLLOWER["top follower"], X_WELL)) + solid(_shift(CART["mast"], X_WELL))
    for name, shape in drawn.items():
        assert B._vol(shape - room) < eps, f"{name} stands outside the follower's envelopes"
        assert B._common(shape, top_rail) < eps, f"{name} hits the top guide rail"
        assert B._common(shape, column) < eps, f"{name} does not fit the column's slots"
    cap_, pin_ = drawn["mast_cap"], drawn["follower_pin"]
    assert B._common(cap_, pin_) < eps and B._common(Pos(0.05, 0, 0) * pin_, cap_) > eps, "the pin is not in its hole"
    for k in ("follower_bearing_lower", "follower_bearing_upper"):
        brg = drawn[k]
        assert B._common(brg, cap_) < eps and B._common(brg, pin_) < eps, f"{k} does not sit free on the pin"
        assert B._common(Pos(0, 0.05, 0) * brg, top_rail) > eps, f"{k} does not touch the rear lip"
    tongue_gap = cap_.distance_to(top_rail)
    assert abs(tongue_gap - MC.BACKSTOP) < 1e-3, f"the backstop tongue is {tongue_gap:.3f} mm from the lip, not {MC.BACKSTOP}"
    left = MC.BACKSTOP - S.bed_in_drawn                                   # where the tongue overhangs the roller's track (C6 item 5)
    assert left >= 0.1, f"after the lip beds in {S.bed_in_drawn:.2f} mm the tongue keeps {left:.2f} mm at the ends of travel"
    out["backstop_after_bedding_in_mm"] = round(left, 3)
    down = Pos(0, 0, -S.rail_down) * top_rail                             # the rail may come down 1.9 mm (section_check.py part 11)
    assert all(B._common(v, down) < eps for v in drawn.values()), f"the rail cannot come down {S.rail_down:.1f} mm onto the follower"
    out["mast_cap_mm3"] = round(cap_.volume, 1)
    out["backstop_to_lip_mm"] = round(tongue_gap, 3)

    # 1e. The tower socket's printing gusset (B5) and the lift screw: the screw passes under the front web with the mast in
    #     the well. The drawn gusset must clear it by the default floor; a gusset along the whole web deeper than 3.5 mm
    #     would hit it (review of #129; 2 mm until the screw was cut to 175, T-0374), and this file must keep finding that.
    gusset = Pos(-B.TOWER, 0, (NZ - 1) * H) * B.socket_gusset()
    screw = solid(_shift(CART["lift screw"], X_WELL))
    out["gusset_to_lift_screw_mm"] = round(gusset.distance_to(screw), 2)
    assert out["gusset_to_lift_screw_mm"] >= FLOOR_DEFAULT, "the tower socket's gusset comes too near the lift screw"
    web_y = MAST_Y - RAIL / 2
    ledge_z0 = NZ * H - RAIL - B.SOCKET_WALL
    deep = B.box(-B.TOWER + SHELL, -B.TOWER + SHELL + B.END_SEAT_L, web_y - B.SOCKET_WALL, web_y, ledge_z0 - 4.0, ledge_z0)
    assert B._common(deep, screw) > eps, "what-if: a gusset the whole length of the web, 4 mm deep, now clears the lift screw; re-read the review of #129"
    out["pairs_checked"] = checked
    tight = [f"{name} comes within {gap:.2f} mm of {tag} ({where}); at least {FLOORS.get(name, FLOOR_DEFAULT)} mm is wanted"
             for name, (gap, where, tag) in closest.items() if gap < FLOORS.get(name, FLOOR_DEFAULT) - ROUND]
    assert not tight, "; ".join(tight)
    out["closest_mm"] = {n: (round(g, 2), tag, where) for n, (g, where, tag) in sorted(closest.items(), key=lambda kv: kv[1][0])}
    smallest = min(closest.items(), key=lambda kv: kv[1][0])
    out["smallest_clearance"] = (smallest[0], round(smallest[1][0], 2), smallest[1][2], smallest[1][1])

    # 1b. The room over the beam on a lower level, less how far the bin above hangs as a shelf (finding T-0067).
    over_beam = H - (b_travel(0) + BAND)
    shell = B.build_shell()
    sag, sag_slow = B.shelf_sag(shell)[0], B.shelf_sag(shell, modulus=B.E_PLA / 2)[0]
    assert over_beam - sag_slow >= 1.0, "a full upper bin hangs to within 1 mm of the beam band below it"
    out["beam_band_to_bin_above_mm"] = {"as drawn": round(over_beam, 2), "bin above full": round(over_beam - sag, 2),
                                        "bin above full, PLA at half stiffness": round(over_beam - sag_slow, 2)}

    # 2. The tray, explicitly. As drawn it stays under a travelling card; T-0065's rear tab would not.
    tp = B.tray_pockets()
    lv = tp[0][2]
    trays = [s for tag, piece, s, _ in obstacles if piece == "tray"]
    card_z0 = b_travel(lv) - HEAD_DROP - CARD_T
    behind_face = B.box(-1e4, 1e4, B.CARD_Y_MIN - CARD_GAP, D, -1e3, 1e3)   # the lip and the nose's boss stand in front of where a card
                                                                     # can come, in the face and the lintel's switch pocket (T-0182)
    tray_top = max(B._bb(s & behind_face)[5] for s in trays)
    out["tray_top_under_travelling_card_mm"] = round(card_z0 - tray_top, 2)
    assert card_z0 - tray_top >= CARD_GAP - (B.FACE_TOP - WALL_H) - ROUND, "a shut tray stands closer to a travelling card than its face allows"
    rear_wall_y = B.POCKET_Y[0] + B.POCKET_L / 2
    for _, c, _, i, _ in tp:
        cx = c * B.W + B.POCKET_X[i]
        card_path = solid(_shift(card_box(*CARD_Y, card_z0, card_z0 + CARD_T), cx))      # along the beam at the tray's column
        tab = B.box(cx - 10.0, cx + 10.0, rear_wall_y, rear_wall_y + B.TRAY_WALL, lv * H + WALL_H, lv * H + WALL_H + TAB_T0065)
        assert B._common(tab, card_path) > eps, "what-if 1: T-0065's rear tab no longer collides with a travelling card; re-read finding T-0068"
    out["tab_of_T0065_would_enter_the_card_path_by_mm"] = round(WALL_H + TAB_T0065 - (card_z0 - lv * H), 2)

    # 3. The ends: the overhang that sets the tower and cap widths.
    left = min(bx[0] for bx in list(CART.values()) + list(LIFT.values()))
    right = max(bx[1] for bx in list(CART.values()) + list(LIFT.values()))
    left_above_base = min(min(bx[0] for bx in LIFT.values()), min(bx[0] for n, bx in CART.items() if bx[5] > 0))
    assert abs(-left - OVERHANG) < 1e-6, "the drawn retriever is not 76.8 mm to the left"
    assert abs(right - S.TM_X1) < 1e-6, "the right overhang is not the track motor's (ADR-0027 Amendment 1: 107)"
    right_lift = max(bx[1] for bx in LIFT.values())
    # ADR-0016 Amendment 3 C7 (T-0246): the reach motor mount's plate runs 1.5 mm past the motor, to x 64.2; ICD-01 section 5
    # still states C5's 62.7 above z -2 (finding T-0248 asks sys to restate it)
    assert abs(right_lift - LIFT["reach motor mount, tab"][1]) < 1e-6 and right_lift < right, "the lift's right overhang is not the reach motor mount's cable tab (T-0443: 74; the cables on it go to 92)"
    tower_need = -(X_WELL + left) + GAP + SHELL
    cap_need = X_LAST + right - NX_BINS * B.W + GAP + SHELL
    assert tower_need <= B.TOWER + 1e-6, "the tower is too narrow for the retriever"
    # ADR-0027's 82 mm cap holds the track drive at the hard stop (section_check.py: the striker 5 mm past the last column,
    # the stop 2.5 mm past the trip, 0.5 mm to the cap's inner wall); the cap drawn now is checked in 4f.
    assert S.cap_need_0027 <= S.CAP_W_0027 + 1e-6, "ADR-0027's end cap is too narrow for the track drive"
    out["overhang_mm"] = {"left, in the base (lift motor)": round(-left, 2), "left, above the base (nut arm)": round(-left_above_base, 2),
                          "right, in the base (track motor, ADR-0027)": round(right, 2), "right, on the lift (reach motor mount's cable tab, T-0443)": round(right_lift, 2)}
    out["tower_width_mm"] = {"drawn": B.TOWER, "needed": round(tower_need, 1), "spare": round(B.TOWER - tower_need, 1)}
    out["cap_width_mm"] = {"drawn": B.CAP, "needed at the last column": round(cap_need, 1),
                           "ADR-0027 (to the hard stop)": S.CAP_W_0027, "needed to the hard stop": round(S.cap_need_0027, 1)}
    card_to_bin = -(X_WELL + CARD_W / 2 + PLACE_ERR)
    assert card_to_bin >= GAP, "a held card in the well is too close to the first bin"
    out["card_in_well_to_first_bin_mm"] = round(card_to_bin, 2)

    # 4. What-ifs: collisions this file must keep finding (see the module docstring and the finding).
    bins = [(tag, s) for tag, piece, s, _ in obstacles if piece in ("bin", "io", "bin_cam")]
    # 4a. ADR-0016's NEMA 17 in the corridor: a pulley, or even the bare shaft, on top of it inside the beam band, on the top
    #     level. Kept as the reason for Amendment 3's NEMA 11 (the drawn one stands in front of the rail).
    #     Since T-0252 the top rail ends at the last column's face, so the what-if stands one column in, where it runs on.
    mx, my = X_LAST - B.W + OVERHANG - MOTOR_SQ / 2, sum(CORR_Y) / 2
    for what, dia in (("pulley", PULLEY_D), ("shaft", SHAFT_D)):
        stub = Pos(mx, my, B_MAX + BAND / 2) * Cylinder(dia / 2, BAND)
        assert B._common(stub, top_rail) > eps, f"what-if 2: a {what} on the reach motor in the beam band now clears the top guide rail; re-read finding T-0068"
    out["band_parts_must_stay_in_front_of_y_mm"] = round(MAST_Y - RAIL / 2 - GAP, 1)
    out["reach_motor_shaft_y_mm"] = round(my, 2)
    # 4b. A release finger rigid on the head, 34 mm off centre, reaching down to the cup lip: with the cup on the floor of a pocket.
    fx = COL_X[0] + FINGER[0]
    finger = B.box(fx - FINGER[1] / 2, fx + FINGER[1] / 2, ROW_REAR - FINGER[1] / 2, ROW_REAR + FINGER[1] / 2, FLOOR + CARD_T, B_MIN)
    assert any(B._common(finger, s) > eps for _, s in bins), "what-if 3: a release finger at lip height now clears the pocket walls; re-read finding T-0068"
    out["rigid_head_parts_wider_than_a_pocket_may_hang_below_the_beam_mm"] = max(0.0, round(B_MIN - WALL_H - FLOORS["beam band"], 1))
    out["pocket_half_width_mm"] = round(B.POCKET_W / 2, 2)
    # 4c. A held card at the front end of the reach travel.
    bt = b_travel(0)
    front = solid(_shift(card_box(HEAD_Y[0], HEAD_Y[0], bt - HEAD_DROP - CARD_T, bt - HEAD_DROP), COL_X[0]))
    assert any(B._common(front, s) > eps for _, s in bins), "what-if 4: a held card at the front end of the reach travel now clears the front wall; re-read finding T-0068"
    out["cup_y_limit_with_a_card_held_mm"] = round(B.MOUTH_Y + GAP + CARD_L / 2, 2)
    # 4d. A held card carried along the wall over the front row: the move the travel rule forbids meets the land webs.
    forbidden = solid(_span(card_box(*CARD_Y, bt - HEAD_DROP - CARD_T, bt - HEAD_DROP), X_WELL, X_LAST))
    assert any(B._common(forbidden, s) > eps for _, s in bins), "what-if 5: a card carried along the front row now clears the land webs; is the travel rule still needed?"
    out["held_card_along_the_wall_only_with_cup_y_from_mm"] = CARD_Y_ALONG[0]

    # 4e. The reach guide and drive as drawn (parts/beam_root.py, T-0168): inside these envelopes, clear of each other and
    #     of the drawn head at both ends of the reach.
    import beam_root as reach_drive
    out["reach_drive"] = reach_drive.check()

    # 4f. The track drive (T-0190): drawn inside its envelopes, meshing at the stated backlash, clear of the lift; and in
    #     ADR-0027's 82 mm cap (T-0191) the whole cart, swept on past the last column through the striker's trip to the
    #     hard stop (ICD-01 section 6), clears every cap piece, the pinion outside the stub's teeth (the cart in step 1, the lift here); at the hard stop the
    #     mount's far side meets the cap base's stop face, and the motor stands STOP_CLEAR off the cap's inner wall.
    import track_motor_mount as TD
    out["track_drive"] = TD.check()
    x_stop = X_STOP
    cap = [(tag, piece, s) for tag, piece, s, _ in obstacles if piece in cap_pieces]
    on_lift = [(n, _span(bx, X_LAST, x_stop, B_MIN, B_MAX)) for n, bx in LIFT.items()]   # MEASURE_WALL at any lift height
    for lv in range(NZ):
        bt = b_travel(lv)
        on_lift += [(n, _span(bx, X_LAST, x_stop, lv * H + B_MIN, bt)) for n, bx in BAND_PARTS.items()]
        on_lift.append(("head", _span(head_box(*HEAD_Y, bt - HEAD_DROP, bt), X_LAST, x_stop)))
    for n, bx in on_lift:
        body = solid(bx)
        for tag, piece, s in cap:
            assert B._common(body, s) < eps, f"{n} hits {tag} between the last column and the hard stop"
    mount_far = solid(_shift(CART["track motor mount"], x_stop))
    cap_base = next(s for tag, piece, s in cap if piece == "cap_base")
    assert B._common(Pos(0.01, 0, 0) * mount_far, cap_base) > 1e-4, "at the hard stop the motor's mount does not meet the cap base's stop face"
    inner = NX_BINS * B.W + B.CAP - SHELL
    out["cap_at_the_hard_stop_mm"] = {"mast x": round(x_stop, 2), "motor to the cap's inner wall": round(inner - (x_stop + S.TM_X1), 2),
                                      "cap drawn": B.CAP}
    assert abs(inner - (x_stop + S.TM_X1) - S.STOP_CLEAR) < 1e-6, "the motor is not STOP_CLEAR off the cap's wall at the hard stop"

    # 4h. The cart bridge (P-030) and the reach motor mount (P-029) as drawn (ADR-0016 Amendment 3 C7, T-0248): inside their
    #     envelopes, gripping the bought plate, clear of the lift at its lowest pick, carrying the track motor mount's arm.
    import cart_bridge as CB
    import reach_motor_mount as RM
    out["cart_bridge"] = CB.check()
    out["reach_motor_mount"] = RM.check()

    # 4j. The two cable loops (T-0406): long enough, in their rooms, and what holds their ends.
    import _loops
    import loop_arm
    import mast_loop_foot
    c7 = _loops.C7
    assert (ML_H, ML_W, ML_PITCH) == (c7["h"], c7["w"], c7["pitch"]), "the mast loop's room is not cut for drag_chain.py's 7 x 7 chain"
    out["loops"], out["loop_arm"], out["mast_loop_foot"] = _loops.check(), loop_arm.check(), mast_loop_foot.check()

    # 4g. The heads on the bought cart plate: the kit's four low axle heads and the grip's M5 (C7 item 9, T-0319). Step 1 swept them
    #     under every bin; nothing of the cart or of the lift at its lowest stands over them, so a key reaches them on the bench. A
    #     button head on an axle would pass too, with the plate where the kit's spacers put it (T-0248 reported 0.5 mm under the old one).
    heads = {n: CART[n] for n in ("cart axle heads, front", "cart axle heads, rear", "cart bridge's screw head")}
    for h, bx in heads.items():
        col = _bbt(bx[:5] + (CART_Z[1] + 50.0,))
        over = [n for n, o in CART.items() if n not in heads and n != "cart plate" and _near(col, _bbt(o))]
        over += [n for n, o in LIFT.items() if _near(col, _bbt(_shift(o, 0.0, B_MIN)))]
        assert not over, f"{over} stand over the {h}"
        assert closest[h][0] >= GAP - ROUND, f"the {h} pass the bins by {closest[h][0]:.2f} mm"
    out["heads_under_the_bins_mm"] = {h: round(closest[h][0], 2) for h in heads}

    # 4i. Homing X: the switch on its bending stem, its wires, and the stop post, the cart in the well and on the post (T-0379).
    out["x_home"] = _xhome.check()

    # 5. The envelope CI locks is one solid and fits the printer's limit like any part.
    part = build_envelope()
    size = part.bounding_box().size
    assert len(part.solids()) == 1 and max(size.X, size.Y, size.Z) <= 250.0, "the travelling envelope is not one solid under 250 mm"
    out["travelling_envelope_mm"] = tuple(round(v, 2) for v in (size.X, size.Y, size.Z))
    return out


def build_envelope():
    """Lift carriage, beam and head as one solid, cup over the front row, modelled standing on z = 0."""
    low = min(bx[4] for n, g, bx in retriever(0.0, 0.0, ROW_FRONT, card=False) if g in ("lift", "head"))
    b = -low                                          # puts the lowest of them (the NEMA 11's underside) on z = 0
    parts = [bx for n, g, bx in retriever(0.0, b, ROW_FRONT, card=False) if g in ("lift", "head")]
    shape = solid(parts[0])
    for bx in parts[1:]:
        shape += solid(bx)
    return shape


def _checked_once():
    """Run `verify()` unless these exact sources have already passed it on this machine (as bin_shell.py does)."""
    import hashlib
    import tempfile
    digest = hashlib.sha256()
    for path in (Path(__file__), Path(B.__file__), Path(PS.__file__), Path(P.__file__), Path(B.T.__file__), _SECTION,
                 _HERE / "mast_cap.py", _HERE.parent / "bought" / "mr52zz.py", _HERE.parent / "bought" / "dowel.py",
                 _HERE.parent / "bought" / "vslot2020.py", _HERE / "beam_root.py", _HERE / "pick_head.py",
                 _HERE / "track_motor_mount.py", _HERE / "_rack.py", _HERE / "_xhome.py", _HERE / "_loops.py", _HERE / "loop_arm.py", _HERE / "mast_loop_foot.py", _HERE / "cart_bridge.py", _HERE / "reach_motor_mount.py",
                 *[_HERE.parent / "bought" / f"{m}.py" for m in ("mgn7", "f623zz", "gt2_16t", "nema11", "nema17", "nema17_39", "khk_ss1_20a", "drag_chain")]):
        digest.update(path.read_bytes())
    marker = Path(tempfile.gettempdir()) / f"magic-slot-retriever-{digest.hexdigest()[:20]}.verified"
    if not marker.exists():
        verify()
        marker.write_text("verify() passed\n")


def build():
    _checked_once()      # CI builds this file, so CI runs the clearance checks
    return build_envelope()


if __name__ == "__main__":
    for key, value in verify().items():
        if isinstance(value, dict):
            print(f"{key}:")
            for k, v in value.items():
                print(f"    {k}: {v}")
        else:
            print(f"{key}: {value}")
