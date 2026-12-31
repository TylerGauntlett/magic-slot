"""The beam root block (P-028; T-0202), and with it the whole reach guide and drive of ADR-0016 Amendment 3 as corrected by T-0164, drawn as parts (T-0168).

What hangs from the lift carriage and moves the head along the beam:

  beam            3/32 x 1-1/4 in ground O-1 steel flat (bought), y 18.5 to 210, its underside at b + 8.5
  reach_shim      0.5 mm steel strip between rail and flat (bought, cut to the rail)
  reach_rail      MGN7H rail, 150 mm, hung upside down at x -4.5 (bought: cad/bought/mgn7.py)
  reach_carriage  its carriage, face at b; the head is bolted to it and it rides along y with the head
  beam_root       printed root block (P-028): two columns up into the band carry the flat from y 180 back;
                  its body below b stands from y 196 back to its seat on the lift plate (y 214.5) and hooks over the
                  plate's top; a lip goes on down the plate's face to b - 37.5, to two of the plate's own holes (M4),
                  and two M3 go into the plate above; two bosses carry the corner idlers (T-0338, ADR-0016 C7 item 8).
                  Toward the tower the same print goes on past the plate's edge as the lift nut's arm (T-0365, C8 "The arm")
  root_washer_*   an M3 washer under the head of each of those two M3 (bought: cad/bought/washer_m3.py, T-0358)
  reach_idler_*   three idlers, each two F623ZZ back to back on a 3 mm pin (bought: cad/bought/f623zz.py)
  reach_pin_*     their pins: the tip's pressed through the flat, the corners' into the root block's bosses
  reach_pulley    GT2 16T on the NEMA 11's shaft (bought: cad/bought/gt2_16t.py)
  reach_belt      6 mm GT2 belt, the L-shaped loop: along the beam at x 6.81 and 18.19, round the tip idler, each
                  strand turned 90 degrees at the root toward the pulley (bought)
  reach motor     NEMA 11 (cad/bought/nema11.py), placed by its envelope in retriever_envelope.py and dressed by
                  cad/bought/__init__.py like the other motors

Every place comes from lanes/mech/section_check.py part 13 (through retriever_envelope.py as `S`), which already holds
the arithmetic; what this file adds is named below with its tag. Frame: retriever_envelope.py's, x from the mast
centre (the cup's x), y in the bin frame, z above b (the underside of the beam band, the head's top).
`check()` proves the pieces do not share volume, stay inside the envelopes retriever_envelope.py sweeps through the
whole machine, and clear the drawn head (pick_head.py) at both ends of the reach.
"""
import math
import sys
from pathlib import Path

from build123d import Align, Box, Cylinder, GeomType, Plane, Polygon, Pos, RegularPolygon, Rot, extrude

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import retriever_envelope as R   # noqa: E402

S, B = R.S, R.B
from bought import d2f, dowel, f623zz, gt2_16t, mgn7, washer_m3  # noqa: E402

# --- from section_check.py part 13 (T-0055, T-0164) ---------------------------------------------------------------
RAIL_X = S.RAIL_X                                    # -4.5 rail centre [assumed design value]
UNDER_FLAT = S.RG_H + S.RAIL_SHIM                    # 8.5: the flat's underside above b
FLAT_T, FLAT_W = S.FLAT_T, S.FLAT_W                  # 2.381 x 31.75 [verified via section_check.py]
FLAT_Y = (S.FLAT_Y0, S.FLAT_Y1)                      # 18.5 to 210
RAIL_Y0 = S.rail_y0                                  # 21.5: the 150 mm rail's front end, 3.0 from the flat's (C9 item 2)
ROOT_Y0 = S.ROOT_Y0                                  # 180 [assumed design value]
COL_L, COL_R = S.ROOT_COL_L, S.ROOT_COL_R            # (-15.9, 4.0) and (9.5, 15.5, 201) [assumed design values]
TIP, C_OUT, C_IN = S.TIP, S.C_OUT, S.C_IN            # idler centres [derived] section_check.py
X_IN, X_OUT = S.x_in, S.x_out                        # 6.81, 18.19 the strands along the beam
IDL_Z0 = S.idl_z0                                    # 0.0: an idler's underside above b
WASHER = S.IDL_WASHER                                # 0.5 spacer between an idler and what carries it [assumed]
BELT_T, BELT_W = S.BELT_T, S.BELT_W                  # 1.38 [assumed], 6.0
BELT_Z = (1.0, 1.0 + BELT_W)                         # b + 1 to b + 7 (Amendment 3, C3)
MOT = (S.mot_xc, S.mot_yc)                           # (48.6, 210.1) the NEMA 11's axis [derived]
MOT_FACE = S.R11_FACE                                # -12 [assumed design value]
PITCH_R = S.PULLEY_PITCH_R                           # 5.093 [derived]
BOSS_R = S.BOSS_R                                    # 3.0 [assumed design value]

# --- what this file adds, all [assumed design value] unless tagged ---------------------------------------------------
PLATE_TOP = -10.0      # mm the lift plate's top edge below b: Amendment 3 C2 asks "at most b - 2"; at -10 the root block
                       # hooks over it with 9 mm of plastic; the inner corner idler's boss (to y 212.5) stands wholly on the
                       # body in front of the plate since the seat went back to y 214.5 (T-0338)
ROOT_Z0 = S.FLANGE_Z0  # b - 30: the body's underside; only the lip goes lower
ROOT_TOP = -1.0        # the block's top under the idlers (they stand on 0.5 mm bosses over it, then the 0.5 spacer)
ROOT_X = (-20.0, S.MOUNT_LAP[0])   # -20 to 28: the body below b, across x, past the outer corner idler's boss (x 26.88); its
                                   # side face at x 28 carries the reach motor mount's flange (ADR-0016 Amendment 3 C7, T-0248)
ROOT_Y_FRONT = 196.0   # nothing of the root lower than b in front of y 196 (Amendment 3, C2)
SADDLE_X = (-20.0, 20.0)   # the hook over the plate's top edge
PLATE_Y = R.PLATE_Y    # (214.5, 217.5) the lift plate as bought (retriever_envelope.py, from section_check.py)
SADDLE_Y1 = S.LC_SADDLE_Y1 # 217.0: the hook ends 0.5 short of the plate's back
LIP = S.LC_LIP         # (-27, 28, 210, -37.5): x0, x1, front y, underside of the lip down the plate's face, up to PLATE_TOP
# How the flat is held and how it slides (T-0408, ADR-0016 Amendment 3 C9 item 2 as corrected; section_check.py block T-0391 has the arithmetic).
# Two M3 x 10 socket heads (F-003) on M3 washers (F-022) go down through round 4.5 mm holes in the flat into thin nuts (F-005) in the left column.
# Both stand between the air tube's two legs (x -10.5 to 10.5), so their heads may stand on top; the right column only carries the flat.
FLAT_SCREWS = S.FS_XY           # (-1, 186), (-1, 206): the screws' axes in the root block. They stay put; the flat slides under the washers
M3_CLEAR = 3.4                  # mm
FLAT_SCREW_D, FLAT_SCREW_L = 3.0, S.FS_L          # M3 x 10 [verified: release/bom/bom.csv F-003]
FLAT_WASHER_D, FLAT_WASHER_T = washer_m3.OD, washer_m3.T   # 7.0 x 0.5 [verified: washer_m3.py]
FLAT_HOLE = S.FS_HOLE           # 4.5 in the flat, one drill and no file: 0.75 of play every way round the screw
BEAM_BACK = S.BEAM_BACK         # 1.1: how far back from its drawn place the flat slides
FLAT_HOLE_DY = -BEAM_BACK / 2   # the holes' middles stand half of that in front of the screws, so both ends of the slide are inside the play
FLAT_NUT_AF, FLAT_NUT_T = S.M3_NUT_AF, 1.8        # mm thin nut DIN 439B [verified: release/bom/bom.csv F-005]
FLAT_NUT_Z = S.FS_NUT_Z         # (1.7, 3.7): the slots the nuts slide into, the front one from the column's front face, the rear one from its back
FLAT_NUT_W = FLAT_NUT_AF + 0.1  # 5.6 across the slot, so the nut cannot turn, as pick_head.py's pockets [assumed]
FLAT_BORE_Z0 = 1.0              # the bores' floor: the tips end at b + 1.38, so nothing opens through the column's underside [assumed design value]
# The reach motor mount's flange (P-029, parts/reach_motor_mount.py): 2 x M2.5 x 10 ISO 7046 along -x through it into this
# side face, nuts in slots from the underside (section_check.py block T-0246: FL_SCREW_*, NUT_POCKET_X, M25_*)
FL_Y, FL_Z, FL_L = S.FL_SCREW_Y, S.FL_SCREW_Z, S.FL_SCREW_L         # (199.5, 206.0), b - 25.5, 10 mm overall
FL_TIP_X = S.MOUNT_LAP[1] - FL_L                                    # 22.5: the screw's tip, the flange's face at x 32.5 less 10
NUT_X = S.NUT_POCKET_X                                              # (22.8, 25.0): 3.0 mm of block to the face at x 28
NUT_SLOT_W = S.M25_NUT_AF + 0.2                                     # 5.2: across flats and 0.1 a side [assumed]
NUT_SLOT_TOP = FL_Z + S.M25_NUT_AF / math.sqrt(3) + 0.1             # the nut's upper corner, 0.1 over [assumed]
PLATE_BOLTS = [(-S.LC_M3[0], S.LC_M3[1]), S.LC_M3]   # (+-10, b - 15.5): (x, z) 2 x M3 x 16 through the block into the plate, tapped M3
PLATE_BOLT_L = 16.0               # mm F-004: its tip is flush with the plate's back (section_check.py "M3 x 16's tip")
BOLT_SEAT = S.LC_M3_CB            # 5.5: the head's seat behind y 196, on the washer
M3_HEAD_D, M3_HEAD_H = 5.5, 3.0   # mm ISO 4762 M3 socket head [assumed] standard sizes, not looked up
BOLT_CBORE = S.PLATE_BOLT_CB      # (7.5, 6.0) mm counterbore for an M3's head on its 7 mm washer (T-0358), from the block's front face (y 196), so nothing stands
                                  # forward of y 196, where the bins' backs (y 194) pass as the lift moves (T-0202)
LIP_BOLTS = [(-S.LC_M4[0], S.LC_M4[1]), S.LC_M4]     # (+-19.85, b - 32.75): 2 x M4 x 10 button heads through the plate's own holes, nuts behind it
LIP_BORE = S.LC_M4_BORE           # 8.0: the heads' bore, 2.2 deep in the lip, and on forward as a groove in the body's underside so that
                                  # the head can be brought in (it stands 1.05 mm above that underside, T-0338)
AXLES = [(-S.KP_COL, S.LC_AXLE[0]), (S.KP_COL, S.LC_AXLE[0])]        # (+-19.85, b - 22.75): the upper wheels' axle heads, pocketed in the seat
HEAD_POCKET = S.LC_HEAD           # (11.0, 2.0) diameter, depth
KEY_WAY_D = S.LC_KEY              # 4.0: a 3 mm key's way in from the front to the tower-side one, half open in the body's side (x -20)
TIP_PIN_L = 10.0       # mm tip idler's pin: from the idler's underside to 0.88 under the flat's top [assumed: size not looked up]
CORNER_PIN_L = 16.0    # mm corner pins: 8 mm in the idler, 8 into the boss [assumed: size not looked up]
PIN_D = f623zz.BORE    # 3.0
RAIL_SCREW_L = 5.0     # mm M2 into the flat from the rail's counterbores: the catalogue's M2 x 6 (mgn7.RAIL_BOLT) stands 0.62 mm
                       # above the flat, where the tube lies. Head on the counterbore's floor, 2.3 deep [verified: mgn7.CBORE_H]
M2_HEAD_D, M2_HEAD_H = 3.8, 2.0   # mm ISO 4762 M2 socket head [assumed] standard sizes, as pick_head.py
# The lift nut's arm, neck and root (ADR-0016 Amendment 3 C8 "The arm"; section_check.py blocks T-0357, T-0374 hold the arithmetic)
NUT_XY = S.LM_AXIS                # (-55.65, 217.5): the lift screw's axis
ARM_Z, NECK_Z, ROOT_Z = S.ARM_Z, S.NA_NECK_Z, S.NA_ROOT_Z           # b - 28 to - 18, b - 30 to - 18, b - 30 to - 10
NUT_SCREWS = S.na_screws          # 4 x M3 x 10 up into the nut's flange, at 45 degrees
NUT_HOLE_D, NUT_CB = S.NUT_HOLE, (S.NA_CB_D, S.NUT_CB)              # 10.6 through; their counterbores 6.2 x 3.5 from below
SHAFT_TOP = MOT_FACE + 20.0   # b + 8: the NEMA 11's 20 mm shaft [verified via nema11.py]

# What the cables that ride the lift are tied to (T-0443), all [assumed design value]: a post between the belt's two strands, and a slot through the
# block's top corner on the tower side. The post carries the tube and six wires over the belt, before the beam's flat; the four wires of the two home
# switches go on behind the flat's end and over the left column to the corner.
CP_X, CP_Y, CP_TOP = (21.5, 28.0), (207.2, 213.0), 9.5               # 1.5 mm to each strand; its top 2.5 over the belt: a 4 mm tube and a tie on it end at b + 14.6
CP_TIE_X, CP_WINDOW_Z, CP_GROOVE = (23.3, 26.3), (3.5, 5.5), 1.2     # the tie: through the window, up the grooves in the post's two sides
CC_Y, CC_TOP_X, CC_SIDE_Z, CC_W = (204.0, 207.0), -17.0, -7.0, 1.8   # the corner slot, straight from the top (its middle at x -17) to the side face at x -20 (b - 7)

_C = (Align.CENTER, Align.CENTER, Align.MIN)


def box(x0, x1, y0, y1, z0, z1):
    return B.box(x0, x1, y0, y1, z0, z1)


def flat():
    f = box(-FLAT_W / 2, FLAT_W / 2, *FLAT_Y, UNDER_FLAT, UNDER_FLAT + FLAT_T)
    f -= Pos(*TIP, UNDER_FLAT - 0.01) * Cylinder(PIN_D / 2, FLAT_T + 0.02, align=_C)
    for x, y in FLAT_SCREWS:
        f -= Pos(x, y + FLAT_HOLE_DY, UNDER_FLAT - 0.01) * Cylinder(FLAT_HOLE / 2, FLAT_T + 0.02, align=_C)
    for y in rail_holes():
        f -= Pos(RAIL_X, y, UNDER_FLAT - 0.01) * Cylinder(1.6 / 2, FLAT_T + 0.02, align=_C)   # M2 tapping drill [assumed]
    return f


def rail_holes():
    n = int(mgn7.RAIL_L // mgn7.HOLE_PITCH)
    y0 = RAIL_Y0 + (mgn7.RAIL_L - (n - 1) * mgn7.HOLE_PITCH) / 2
    return [y0 + k * mgn7.HOLE_PITCH for k in range(n)]


def shim():
    return box(RAIL_X - mgn7.RAIL_W / 2, RAIL_X + mgn7.RAIL_W / 2, RAIL_Y0, RAIL_Y0 + mgn7.RAIL_L, S.RG_H, UNDER_FLAT)


def _upside_down(shape):
    """A catalogue-upright mgn7 body hung under the beam: its foot (z = 0) against the shim at b + 8."""
    return Pos(RAIL_X, 0, S.RG_H) * (Rot(0, 180, 0) * shape)


def rail():
    return Pos(0, RAIL_Y0, 0) * _upside_down(mgn7.rail())


def carriage(cup_y):
    """The carriage centred on the cup's y (the head is bolted on its centre, pick_head.py)."""
    return Pos(0, cup_y, 0) * _upside_down(mgn7.carriage())


def along_y(x, z, d, y0, y1):
    """A cylinder of diameter d along y, from y0 to y1."""
    return Pos(x, y0, z) * (Rot(-90, 0, 0) * Cylinder(d / 2, y1 - y0, align=_C))


def _plan(points, z0, z1):
    """A prism from z0 to z1 over (x, y) points given in order."""
    return extrude(Plane.XY.offset(z0) * Polygon(*points, align=None), z1 - z0, dir=(0, 0, 1))


def nut_arm():
    """What the block's print carries toward the tower: the arm round the lift nut, the neck beside the plate's edge, the root
    in front of it and the gusset over the neck (C8 "The arm"). Before the cuts it shares with the block."""
    (fx0, fy0), (fx1, fy1) = S.NA_FRONT
    (bx0, by0), (bx1, by1) = S.NA_BACK
    edge, step, seat = -S.KP_SIDE / 2, S.NA_STEP_X, PLATE_Y[0]
    f, k = S.na_span(step)
    arm = _plan([(S.NA_X0, fy0), (fx0, fy0), (step, f), (step, k), (bx0, by0), (S.NA_X0, by0)], *ARM_Z)
    neck_plan = [(step, f), (fx1, fy1), (edge, fy1), (edge, seat), (S.NA_EDGE_X, seat), (S.NA_EDGE_X, by1), (bx1, by1), (step, k)]
    neck = _plan(neck_plan, *NECK_Z)
    root = box(edge, ROOT_X[0], fy1, seat, *ROOT_Z)
    # 45 degrees from the neck's top at NA_GUSSET_X up to the root's top at the plate's edge, cut to the neck's own front slope
    gusset = _plan(neck_plan, NECK_Z[1], ROOT_Z[1]) & box(S.NA_GUSSET_X, edge, fy1, seat, NECK_Z[1], ROOT_Z[1])
    rise = extrude(Plane.XZ.offset(-fy1) * Polygon((S.NA_GUSSET_X, NECK_Z[1]), (edge, NECK_Z[1]), (edge, ROOT_Z[1]), align=None), seat - fy1, dir=(0, 1, 0))
    return arm + neck + root + (gusset & rise)


def nut_screw_ways():
    """The four nut screws' heads and shanks in the arm (M3 x 10, 5.5 x 3 heads on their counterbores' floors)."""
    out = None
    for x, y in NUT_SCREWS:
        seat = ARM_Z[0] + NUT_CB[1]
        s = Pos(x, y, seat - M3_HEAD_H) * Cylinder(M3_HEAD_D / 2, M3_HEAD_H, align=_C) + Pos(x, y, seat) * Cylinder(1.5, S.NUT_SCREW_L, align=_C)
        out = s if out is None else out + s
    return out


def lift_nut():
    """The bought nut where it sits: flange on the arm's top, barrel down in its hole."""
    from bought import t8_nut
    return Pos(*NUT_XY, ARM_Z[1] - t8_nut.BARREL_L + t8_nut.LENGTH / 2) * Rot(180, 0, 0) * t8_nut.build()


def root_block():
    c0, c1 = COL_L, COL_R
    blk = box(*ROOT_X, ROOT_Y_FRONT, PLATE_Y[0], ROOT_Z0, ROOT_TOP)                     # in front of the plate
    blk += box(LIP[0], LIP[1], LIP[2], PLATE_Y[0], LIP[3], PLATE_TOP)                    # the lip down its face
    blk += box(*SADDLE_X, PLATE_Y[0], SADDLE_Y1, PLATE_TOP, ROOT_TOP)                   # hooked over its top edge
    blk += box(c0[0], c0[1], ROOT_Y0, PLATE_Y[0], 0.0, UNDER_FLAT)                       # left column, b and above in front of 196
    blk += box(c1[0], c1[1], ROOT_Y0, c1[2], 0.0, UNDER_FLAT)                            # right column, ends at y 201
    blk += box(c0[0], c0[1], ROOT_Y_FRONT, PLATE_Y[0], ROOT_TOP, 0.0)                    # columns joined to the body behind 196
    blk += box(c1[0], c1[1], ROOT_Y_FRONT, c1[2], ROOT_TOP, 0.0)
    blk += z_home_cradle()
    blk += y_home_seat()
    blk += nut_arm()
    for cx, cy in (C_OUT, C_IN):                                                         # bosses under the corner idlers
        blk += Pos(cx, cy, ROOT_TOP) * Cylinder(BOSS_R, IDL_Z0 - WASHER - ROOT_TOP, align=_C)
        blk -= Pos(cx, cy, IDL_Z0 - CORNER_PIN_L / 2) * Cylinder(PIN_D / 2, CORNER_PIN_L / 2 + 0.01, align=_C)
    blk += cable_post()
    blk -= corner_slot()
    for (x, y), slot in zip(FLAT_SCREWS, flat_nut_slots()):
        blk -= Pos(x, y, FLAT_BORE_Z0) * Cylinder(M3_CLEAR / 2, UNDER_FLAT - FLAT_BORE_Z0 + 0.01, align=_C)
        blk -= slot
    for x, z in PLATE_BOLTS:
        blk -= Pos(x, (ROOT_Y_FRONT + PLATE_Y[0]) / 2, z) * (Rot(90, 0, 0) * Cylinder(M3_CLEAR / 2, PLATE_Y[0] - ROOT_Y_FRONT + 0.02))
        blk -= Pos(x, ROOT_Y_FRONT - 0.01, z) * (Rot(-90, 0, 0) * Cylinder(BOLT_CBORE[0] / 2, BOLT_CBORE[1] + 0.01, align=_C))
    for x, z in LIP_BOLTS:                                                               # the M4s, their heads' bores and grooves
        blk -= along_y(x, z, S.M4_CLEAR, LIP[2] - 0.01, PLATE_Y[0] + 0.01)
        blk -= along_y(x, z, LIP_BORE, ROOT_Y_FRONT - 0.01, LIP[2] + S.M4_K)
    for x, z in AXLES:                                                                   # the upper wheels' axle heads
        blk -= along_y(x, z, HEAD_POCKET[0], PLATE_Y[0] - HEAD_POCKET[1], PLATE_Y[0] + 0.01)
    blk -= along_y(*AXLES[0], KEY_WAY_D, ROOT_Y_FRONT - 0.01, PLATE_Y[0] - HEAD_POCKET[1] + 0.01)     # and the key's way to the eccentric one
    blk -= Pos(*NUT_XY, ARM_Z[0] - 0.01) * Cylinder(NUT_HOLE_D / 2, ARM_Z[1] - ARM_Z[0] + 0.02, align=_C)     # the nut's barrel
    for x, y in NUT_SCREWS:                                                              # and its four screws, from below
        blk -= Pos(x, y, ARM_Z[0] - 0.01) * Cylinder(M3_CLEAR / 2, ARM_Z[1] - ARM_Z[0] + 0.02, align=_C)
        blk -= Pos(x, y, ARM_Z[0] - 0.01) * Cylinder(NUT_CB[0] / 2, NUT_CB[1] + 0.01, align=_C)
    for y in FL_Y:                                                                       # the mount's flange screws and nuts
        blk -= Pos(ROOT_X[1] + 0.01, y, FL_Z) * (Rot(0, -90, 0) * Cylinder(S.M25_CLEAR / 2, ROOT_X[1] - FL_TIP_X + 1.0, align=_C))
        blk -= box(NUT_X[0], NUT_X[1], y - NUT_SLOT_W / 2, y + NUT_SLOT_W / 2, ROOT_Z0 - 0.01, NUT_SLOT_TOP)
    return blk


def cable_post():
    """The post between the belt's strands, windowed and grooved for one cable tie (T-0443)."""
    p = box(*CP_X, *CP_Y, ROOT_TOP - 0.01, CP_TOP) - box(*CP_TIE_X, CP_Y[0] - 0.01, CP_Y[1] + 0.01, *CP_WINDOW_Z)
    for ya, yb in ((CP_Y[0] - 0.01, CP_Y[0] + CP_GROOVE), (CP_Y[1] - CP_GROOVE, CP_Y[1] + 0.01)):
        p -= box(*CP_TIE_X, ya, yb, CP_WINDOW_Z[0], CP_TOP + 0.01)
    return p


def corner_slot(far=3.0):
    """The slanted slot through the top corner at x -20, `far` mm on over the top, where it bites into the left column's foot, and 1 mm out of the side (T-0443)."""
    (x0, z0), (x1, z1) = (CC_TOP_X, ROOT_TOP), (ROOT_X[0], CC_SIDE_Z)
    n = math.hypot(x1 - x0, z1 - z0)
    ux, uz = (x1 - x0) / n, (z1 - z0) / n
    px, pz = -uz * CC_W / 2, ux * CC_W / 2
    a, b = (x0 - ux * far, z0 - uz * far), (x1 + ux, z1 + uz)
    pts = [(a[0] + px, a[1] + pz), (b[0] + px, b[1] + pz), (b[0] - px, b[1] - pz), (a[0] - px, a[1] - pz)]
    return extrude(Plane.XZ.offset(-CC_Y[0]) * Polygon(*pts, align=None), CC_Y[1] - CC_Y[0], dir=(0, 1, 0))


def cables():
    """What lies on the two holders, as boxes: the tube and six wires with their tie on the post and over the belt (8.5 wide, two wires or one tube high),
    the four wires of the home switches behind the flat, down the column's side and forward past the corner, and the reach switch's pair on along
    the ear's foot. Where a hand should lay them; nothing but the two ties holds them there."""
    y = sum(CP_Y) / 2
    return {"tube and wires on the post": box(19.0, 42.0, y - 4.3, y + 4.3, CP_TOP, CP_TOP + 5.1),
            "wires behind the flat": box(-20.0, 19.0, FLAT_Y[1] + BEAM_BACK + 0.1, PLATE_Y[0] + 1.9, UNDER_FLAT, UNDER_FLAT + 3.1),
            "wires on the corner": box(-20.0, -16.4, 195.0, PLATE_Y[0], ROOT_TOP, ROOT_TOP + 3.1),
            "reach switch's pair": box(-29.9, HS_EAR_X[0], 181.2, 195.0, 0.5, 3.6),
            "that pair, on its way there": box(-29.9, -16.4, 194.2, 196.5, 0.5, 3.6)}


def cable_ties():
    """The two cable ties' ways as boxes and one slanted strip, 1.1 mm thick and more: what must stay open round post and corner."""
    a, b = CP_TIE_X
    y0, y1, out = CP_Y[0], CP_Y[1], sum(CP_Y) / 2
    up = [box(a, b, y0 + CP_GROOVE - R.TIE, y0 + CP_GROOVE, CP_WINDOW_Z[0], CP_TOP), box(a, b, y1 - CP_GROOVE, y1 - CP_GROOVE + R.TIE, CP_WINDOW_Z[0], CP_TOP)]
    return {"post tie, through": box(a, b, y0, y1, *CP_WINDOW_Z), "post tie, front": up[0], "post tie, back": up[1],
            "post tie, over the cables": box(a, b, out - 4.3 - R.TIE, out + 4.3 + R.TIE, CP_TOP + 4.0, CP_TOP + 4.0 + R.TIE),
            "corner tie, through": corner_slot(2.0), "corner tie, over the wires": box(ROOT_X[0] - R.TIE, -16.0, *CC_Y, ROOT_TOP + 3.1, ROOT_TOP + 3.1 + R.TIE)}


def cable_check(eps=0.01, more=None):
    """The cables and their ties on the root block (T-0443) share no volume with the block or anything else that stands in the band, wherever the two home
    switches are set, nor with the keys that set them. `more`: extra solids that must stay clear too. Returns the smallest gaps, mm."""
    things = {k: v for k, v in in_place(0.0, 0.0, R.HEAD_Y[1]).items()}
    things["beam slid back"] = Pos(0, BEAM_BACK, 0) * flat()
    for i, sc in enumerate(flat_screws()):
        things[f"flat screw {i}"] = sc
    for dz in (-HS_SLOT, 0.0, HS_SLOT):
        body, lever = z_home_switch(dz)
        things[f"lift's home switch set {dz:+}"], things[f"its lever set {dz:+}"] = body, lever
        for y, (sc, nut) in zip(HS_HOLES_Y, z_home_screws(dz)):
            things[f"its screw at y {y:g} set {dz:+}"], things[f"its nut at y {y:g} set {dz:+}"] = sc, nut
            for arm, k in zip(("long", "short"), z_home_key(y, dz)):
                things[f"key's {arm} arm at y {y:g} set {dz:+}"] = k
    for dx in (-S.YH_SLOT, 0.0, S.YH_SLOT):
        things[f"reach's home switch set {dx:+}"], things[f"its lever set {dx:+} "] = y_home_switch(dx)
    things.update(more or {})
    lay = {**cables(), **cable_ties()}
    for n, c in lay.items():
        for k, v in things.items():
            common = B._common(c, v)
            assert common < eps, f"{n}: {k} stands in the way ({common:.2f} mm3)"
        assert c.bounding_box().max.Z <= R.BAND + 1e-6, f"{n}: stands over the beam band"
    post = box(*CP_X, *CP_Y, ROOT_TOP, CP_TOP)
    keys = [v for k, v in things.items() if k.startswith("key's")]
    return {"post_to_belt": round(post.distance_to(things["reach_belt"]), 2),
            "cables_over_belt": round(cables()["tube and wires on the post"].distance_to(things["reach_belt"]), 2),
            "reach_pair_under_the_keys": round(min(cables()["reach switch's pair"].distance_to(k) for k in keys), 2)}


def flat_nut_slots():
    """The two nuts' slots in the left column, each as deep as the nut's far corner: pushed home, the nut is under its bore."""
    past = FLAT_NUT_AF / math.sqrt(3) + 0.1
    (x0, y0), (x1, y1) = FLAT_SCREWS
    return [box(x0 - FLAT_NUT_W / 2, x0 + FLAT_NUT_W / 2, ROOT_Y0 - 0.01, y0 + past, *FLAT_NUT_Z),
            box(x1 - FLAT_NUT_W / 2, x1 + FLAT_NUT_W / 2, y1 - past, PLATE_Y[0] + 0.01, *FLAT_NUT_Z)]


def flat_screws():
    """The two screws that hold the flat, each with its washer and its nut, as they sit."""
    top, out = UNDER_FLAT + FLAT_T, []
    for x, y in FLAT_SCREWS:
        s = Pos(x, y, top + FLAT_WASHER_T - FLAT_SCREW_L) * Cylinder(FLAT_SCREW_D / 2, FLAT_SCREW_L, align=_C)
        s += Pos(x, y, top + FLAT_WASHER_T) * Cylinder(M3_HEAD_D / 2, M3_HEAD_H, align=_C)
        s += Pos(x, y, top) * Cylinder(FLAT_WASHER_D / 2, FLAT_WASHER_T, align=_C)
        s += Pos(x, y, FLAT_NUT_Z[1] - FLAT_NUT_T) * extrude(Rot(0, 0, 30) * RegularPolygon(FLAT_NUT_AF / math.sqrt(3), 6), FLAT_NUT_T)
        out.append(s)
    return out


def tube_legs():
    """The air tube's two legs where they lie on the flat (section_check.py "beam tube loop"), over the flat's whole length."""
    return [along_y(sx * S.BEND_R["y"], UNDER_FLAT + FLAT_T + S.TUBE_OD / 2, S.TUBE_OD, *FLAT_Y) for sx in (-1, 1)]


def flat_screw_check(length=FLAT_SCREW_L, at=None, hole=FLAT_HOLE):
    """The screws that hold the flat: through their nuts, short of the column's underside, heads beside the air tube and inside the band,
    and free of the flat's holes over the whole slide. Returns (mm past the nut, mm of floor under the tip, mm from washer to tube,
    mm of head under the band's top, mm of play left at the slide's ends)."""
    tip = UNDER_FLAT + FLAT_T + FLAT_WASHER_T - length
    past, floor = FLAT_NUT_Z[1] - FLAT_NUT_T - tip, tip - FLAT_BORE_Z0
    assert past >= 0.3, f"a flat screw {length:g} mm long ends {past:.2f} mm past its nut"
    assert floor >= 0.3, f"a flat screw {length:g} mm long ends at b + {tip:.2f}, on its bore's floor"
    tube = min(S.BEND_R["y"] - S.TUBE_OD / 2 - abs(x) - FLAT_WASHER_D / 2 for x, _ in at or FLAT_SCREWS)
    assert tube >= S.GAP, f"a flat screw's washer stands {tube:.2f} mm from the air tube's leg"
    head = R.BAND - (UNDER_FLAT + FLAT_T + FLAT_WASHER_T + M3_HEAD_H)
    assert head >= 0.5, f"a flat screw's head ends {head:.2f} mm under the band's top"
    play = (hole - FLAT_SCREW_D) / 2 - max(abs(FLAT_HOLE_DY), abs(FLAT_HOLE_DY + BEAM_BACK))
    assert play >= 0.15, f"a {hole:g} mm hole leaves {play:.2f} mm round the screw at the ends of the slide: the flat cannot go {BEAM_BACK:g} mm"
    lap = FLAT_WASHER_D / 2 - (hole / 2 + (hole - FLAT_SCREW_D) / 2)
    assert lap >= 0.4, f"the washer laps a {hole:g} mm hole by {lap:.2f} mm when the screw stands at its side"
    return tuple(round(v, 2) for v in (past, floor, tube, head, play))


def rail_past_carriage(back=0.0):
    """mm of rail past the carriage's front end at the front of the reach and past its rear end at the back, the flat `back` mm further back."""
    f, r = (carriage(y).bounding_box() for y in R.HEAD_Y)
    rl = rail().bounding_box()
    return f.min.Y - (rl.min.Y + back), (rl.max.Y + back) - r.max.Y


def lip_head_way(x, z):
    """An M4's button head where it seats in the lip, and all along its way in from the front."""
    return along_y(x, z, S.M4_DK, ROOT_Y_FRONT - 20.0, LIP[2] + S.M4_K)


def plate_bolt_heads():
    """The two M3 heads on their washers (block frame, z from b): what check() keeps out of the bins' plane.
    The two M4 heads stand 14 mm further back, sunk in the lip."""
    heads = None
    for x, z in PLATE_BOLTS:
        h = Pos(x, ROOT_Y_FRONT + BOLT_SEAT - M3_HEAD_H, z) * (Rot(-90, 0, 0) * Cylinder(M3_HEAD_D / 2, M3_HEAD_H, align=_C))
        heads = h if heads is None else heads + h
    return heads


def plate_washers():
    """The two M3 washers on their counterbores' floors (T-0358), tower side first."""
    return [Pos(x, ROOT_Y_FRONT + BOLT_CBORE[1], z) * Rot(90, 0, 0) * washer_m3.build() for x, z in PLATE_BOLTS]


# The Z home switch's cradle (ADR-0020; placed by section_check.py part 14, T-0165; drawn by T-0182). The switch lies on its
# side beside the flat, lever up, holes across x; the cradle is a floor under it from the left column out, and an outboard ear
# with two upright slots. Two M2 x 10 socket heads (F-008) go in from the tower's side, heads on the ear, through the slots and
# the switch into nuts (F-009) in the 2 mm between the switch and the flat. There each nut stands in an upright channel that keeps it
# from turning and lets it slide with the switch: loosen, slide +-1.5 mm in z until it trips 1.0 mm above travel height, tighten
# (section_check.py "Z home" rows). T-0418 turned the screws round: with the heads on the flat's side no key went in.
# The ear's top is the beam band's top, b + 15: the highest hard thing on the lift and the face the feelers touch (ADR-0016 D4).
# The switch as T-0228 read the sheet (drawn by T-0254): the slots are on the holes' line (OP's datum, HS_MID), and the case's
# mid stands 1.75 mm above it (the holes are 1.5 over the case's base), so the case is 1.75 higher than T-0182 drew it and the
# floor rises with it. The hinge is at the rear end (y 193.8), so the lever's tip A is at y 179.85, over the bins.
HS_X, HS_Y, HS_MID, HS_SLOT = S.HS_X, S.HS_Y, S.case_mid, S.HS_SLOT    # -23.7..-17.9, 181..193.8, b + 9.1, +-1.5 [section_check.py]
HS_CASE_MID = HS_MID - S.SW_DATUM                                    # b + 10.85: the case's mid over the holes' line [verified: section_check.py SW_DATUM]
HS_CASE_LOW = HS_CASE_MID - S.SW[1] / 2 - HS_SLOT                    # 6.1: the case's underside at its lowest setting (T-0182: 4.35)
HS_EAR_X = (HS_X[0] - R.ZH_CLR - R.ZH_EAR, HS_X[0] - R.ZH_CLR)       # -26.3 to -23.8: the ear, outside the switch
HS_SLOT_W = 2.4                                                      # mm M2 clearance [assumed: pick_head.py M2_CLEAR]
HS_EAR_TOP = R.BAND                                                  # 15.0: the feelers' face, 1.9 under a lid at travel height; 3.2 mm of ear over the slots
HS_FLOOR_TOP = 4.05                                                  # mm [assumed design value, T-0182] the floor under the switch, where
                                                                     # T-0182 drew it; with the read case it leaves room under the lugs
HS_LUG_ROOM = HS_CASE_LOW - d2f.LUG[2] - HS_FLOOR_TOP                # 1.15: under the lugs at the lowest setting, for their solder

HS_HOLES_Y = tuple(sum(HS_Y) / 2 + d * d2f.HOLE_PITCH / 2 for d in (-1, 1))      # (184.15, 190.65): the two screws
HS_SCREW_L, HS_HEAD_D, HS_HEAD_H = 10.0, 3.8, R.ZH_HEAD              # mm M2 x 10 DIN 912 [verified: https://accu-components.com/us/metric-cap-head-screws/3794-SSCF-M2-10-A2, 2026-12-24]
HS_SCREW_TOL = 0.29                                                  # mm either way on a 10 mm screw's length [assumed: ISO 4759-1 js15, not looked up]
HS_NUT_AF, HS_NUT_T = 4.0, 1.6                                       # mm M2 nut, F-009 [verified height: release/bom/bom.csv; across flats assumed: pick_head.py]
HS_NUT_W = HS_NUT_AF + 0.2                                           # 4.2: the channels, 0.1 a side: a nut slides up and down and cannot turn [assumed design value]
HS_NUT_REST = HS_MID - HS_SLOT - HS_NUT_AF / math.sqrt(3) - 0.05     # 5.24: a channel's floor. A nut dropped in stands with its hole at the lowest setting's screw
HS_RIB_X = (HS_X[1] + 0.2, -FLAT_W / 2 - 0.4)                        # -17.7 to -16.28 over the column's top, beside the flat; under it back to the column
HS_RIB_TOP = HS_MID + HS_SLOT + 0.4                                  # 11.0: over the middle of a nut at the highest setting, where its corner meets the wall
HS_KEY = (1.5, 46.5, 15.5)                                           # mm the 1.5 mm hex key: size, long and short arm [verified: https://fasten.it/en/norms/norm/din_iso_2936, 2026-12-24]
HS_KEY_IN = 1.0                                                      # mm it goes into the head [verified: the accu page above, "drive depth"]
HS_KEY_ROOM = 0.25                                                   # mm kept free all round it [assumed design value]

def z_home_slots():
    """The two upright slots through the ear, at the D2F's hole pitch along y about the case's centre."""
    return [box(HS_EAR_X[0] - 0.01, HS_EAR_X[1] + 0.01, y - HS_SLOT_W / 2, y + HS_SLOT_W / 2,
                HS_MID - HS_SLOT - HS_SLOT_W / 2, HS_MID + HS_SLOT + HS_SLOT_W / 2) for y in HS_HOLES_Y]


def z_home_cradle():
    y0, y1 = S.ROOT_Y0 + 0.5, R.D
    c = box(HS_EAR_X[0], COL_L[0], y0, y1, 0.0, HS_FLOOR_TOP)                          # floor, from the left column out
    c += box(HS_EAR_X[0], HS_EAR_X[1], y0, y1, 0.0, HS_EAR_TOP)                        # ear
    for slot in z_home_slots():
        c -= slot
    c += box(HS_RIB_X[0], COL_L[0], y0, y1, HS_FLOOR_TOP, UNDER_FLAT)                  # the nuts' channels: a wall before the column,
    c += box(*HS_RIB_X, y0, y1, UNDER_FLAT, HS_RIB_TOP)                                # on up beside the flat,
    for y in HS_HOLES_Y:                                                               # open to the switch and at the top
        c -= box(HS_RIB_X[0] - 0.01, COL_L[0], y - HS_NUT_W / 2, y + HS_NUT_W / 2, HS_NUT_REST, HS_RIB_TOP + 0.01)
    return c


def z_home_nut(y, z, turn=0.0):
    """A nut with its hole at (y, z), against the switch's side, two flats upright; `turn` degrees round its screw."""
    return Pos(HS_X[1], y, z) * (Rot(0, 90, 0) * extrude(Rot(0, 0, turn) * RegularPolygon(HS_NUT_AF / math.sqrt(3), 6), HS_NUT_T))


def z_home_screws(dz=0.0, length=HS_SCREW_L):
    """The two screws and their nuts with the switch set dz in its slots: [(screw, nut)], heads on the ear's outer face."""
    out = []
    for y in HS_HOLES_Y:
        sc = Pos(HS_EAR_X[0] - HS_HEAD_H, y, HS_MID + dz) * (Rot(0, 90, 0) * Cylinder(HS_HEAD_D / 2, HS_HEAD_H, align=_C))
        sc += Pos(HS_EAR_X[0], y, HS_MID + dz) * (Rot(0, 90, 0) * Cylinder(1.0, length, align=_C))
        out.append((sc, z_home_nut(y, HS_MID + dz)))
    return out


def z_home_key(y, dz=0.0):
    """What the 1.5 mm hex key sweeps on the screw at y, long arm in its head and turned right round by the short one, HS_KEY_ROOM
    fatter all round: (long arm outside the head, short arm's disc)."""
    size, long_arm, short_arm = HS_KEY
    r, face, z = size / math.sqrt(3) + HS_KEY_ROOM, HS_EAR_X[0] - HS_HEAD_H, HS_MID + dz
    end = face + HS_KEY_IN - long_arm
    return (Pos(end, y, z) * (Rot(0, 90, 0) * Cylinder(r, face - end, align=_C)),
            Pos(end - HS_KEY_ROOM, y, z) * (Rot(0, 90, 0) * Cylinder(short_arm + HS_KEY_ROOM, size + 2 * HS_KEY_ROOM, align=_C)))


def z_home_screw_check(length=HS_SCREW_L, others=None):
    """The switch can be screwed on and set (T-0418): at both ends of its slots the screws pass the ear, the nuts stand free in their
    channels and cannot turn, the key reaches both heads and turns right round, and a nut dropped in waits at the lowest setting's
    screw. `others`: what else rides the lift. Returns (mm of thread in the nut with the shortest screw, mm from the longest one's tip
    to the flat, mm from nut or tip to the air tube)."""
    tip = HS_EAR_X[0] + length
    thread = min(HS_NUT_T, tip - HS_SCREW_TOL - HS_X[1])
    assert thread >= 1.2, f"a Z home screw {length:g} mm long has {thread:.2f} mm of thread in its nut"
    to_flat = -FLAT_W / 2 - (tip + HS_SCREW_TOL)
    assert to_flat >= 0.1, f"a Z home screw {length:g} mm long ends {to_flat:.2f} mm from the flat"
    blk, fl, tube = root_block(), flat(), 99.0
    for dz in (-HS_SLOT, 0.0, HS_SLOT):
        for y, (sc, nut) in zip(HS_HOLES_Y, z_home_screws(dz, length)):
            for k, v in (("screw", sc), ("nut", nut)):
                assert B._common(v, blk) < 0.01 and B._common(v, fl) < 0.01, f"the Z home {k} at y {y:g}, set {dz:+}, hits the root block or the flat"
                tube = min(tube, *(v.distance_to(leg) for leg in tube_legs()))
            assert B._common(z_home_nut(y, HS_MID + dz, 15.0), blk) > 0.01, f"the Z home nut at y {y:g}, set {dz:+}, turns in its channel"
            for arm, v in zip(("long", "short"), z_home_key(y, dz)):
                for k, o in {"root block": blk, "flat": fl, **(others or {})}.items():
                    assert B._common(v, o) < 0.01, f"the {k} blocks the key's {arm} arm on the Z home screw at y {y:g}, set {dz:+}"
    assert tube >= 1.5, f"a Z home nut or screw comes within {tube:.2f} mm of the air tube"   # both ride the lift; the leg only rolls along y
    drop = HS_MID - HS_SLOT - (HS_NUT_REST + HS_NUT_AF / math.sqrt(3))
    assert 0.0 <= drop <= 0.1, f"a nut dropped in its channel waits {drop:.2f} mm under the screw at the lowest setting"
    return tuple(round(v, 2) for v in (thread, to_flat, tube))


def z_home_switch(dz=0.0, tip_above_datum=None):
    """The Z home switch (Omron D2F-01FL, cad/bought/d2f.py) in its cradle, set dz in its slots: (case, lever), root block
    frame (z above b, the lift at travel height). Lever up, hinge at the rear end (y HS_Y[1]), so A, the lever's tip, is at
    S.ZH_A_Y. The lever is drawn as it is at travel height (T-0228: it rides the ceiling): pressed down to the ceiling 1.0 mm
    over the trip the switch is set to, unless `tip_above_datum` (A over the holes' line) says otherwise."""
    if tip_above_datum is None:
        tip_above_datum = min(d2f.FREE_TIP, ZH_CEILING - HS_MID - dz - d2f.LEVER_T)     # the lever's top face on the ceiling
    at = Pos(sum(HS_X) / 2, sum(HS_Y) / 2, HS_CASE_MID + dz) * Rot(0, 0, -90)    # the switch's +x (hinge to tip) along -y
    lever = at * Pos(*d2f.HINGE) * Rot(0, -d2f._angle(tip_above_datum), 0) * d2f.lever()
    return at * d2f.body(), lever


ZH_CEILING = S.ceil_trip + 1.0                                       # b + 16.9: the ceiling over the lever at travel height (the trip is 1.0 under it)


# The reach's home switch (T-0417; placed by section_check.py block "T-0417", YH_*). It stands on edge in front of a web on this block's
# tower side, hinge up, lever toward the head; M2 x 10 (F-008) from the front through the switch and two slots along x into nuts (F-009) in grooves in
# the web's back. The web hangs on a foot that joins the left column's front face. The head's striker (pick_head.py) presses the lever's tip
# sideways. The hard stop is a nose on the same column, 1.5 mm behind the belt clamp's end when the head is at zero: set the switch with
# its own 1.5 mm hex key in that gap. Block, not beam: the beam slides when the belt is tightened, and the zero must not.
YH_WEB_X = (-30.0, -19.6)                                            # mm [assumed design value] the web, up to where the striker passes
YH_FOOT = (-21.3, -10.0, 177.5, 181.0)                               # mm [assumed design value] the foot: x, y; right of the nuts, into the column
YH_FOOT_Z = S.YH_NOSE_Z                                              # b + 0.5 to b + 8.3: over the head's plate, under the flat
YH_STRIKER_ROOM = 2.2                                                # mm over b: under this nothing stands in front of the foot beside the web, where the striker comes
YH_SLOT_W, YH_NUT_W = 2.4, 4.2                                       # mm M2 clearance, the nut's groove [assumed: pick_head.py M2_CLEAR, M2_NUT_AF + 0.2]


def y_home_seat():
    """Web, foot and nose, with the slots and the nuts' grooves cut."""
    (y0, y1), (fx0, fx1, fy0, fy1), (z0, z1) = S.YH_WEB_Y, YH_FOOT, YH_FOOT_Z
    top = S.YH_TOP_Z
    over = -FLAT_W / 2 - 0.5                                                             # -16.4: beside the flat
    # the web seen from the front: over the foot it leans away from the beam at 45 degrees, so it prints without support
    w = extrude(Plane.XZ.offset(-y0) * Polygon((YH_WEB_X[0], z0), (over, z0), (over, z1), (over - (top - z1), top), (YH_WEB_X[0], top), align=None), y1 - y0, dir=(0, 1, 0))
    step = y1 - y0
    w -= _plan([(YH_WEB_X[1], y0 - 0.01), (YH_WEB_X[1] + step, y1), (fx1, y1), (fx1, y0 - 0.01)], z0 - 0.01, top + 0.01)   # its end, 45 degrees back to the foot
    w -= box(YH_WEB_X[1], fx1, y0 - 0.01, y1 - 0.5, z0 - 0.01, YH_STRIKER_ROOM)
    foot = _plan([(fx0, fy0), (fx1 - (ROOT_Y0 - fy0), fy0), (fx1, ROOT_Y0), (COL_L[0], ROOT_Y0), (COL_L[0], ROOT_Y0 + 0.5), (fx0, ROOT_Y0 + 0.5)], z0, z1)
    seat = w + foot + box(COL_L[0], fx1, ROOT_Y0 - 0.01, fy1, z0, z1)
    seat += box(*S.YH_NOSE_X, S.YH_NOSE_Y, ROOT_Y0 + 0.01, *S.YH_NOSE_Z)
    for z in S.YH_HOLES_Z:
        a, b = S.YH_DATUM_X - S.YH_SLOT, S.YH_DATUM_X + S.YH_SLOT
        r = YH_SLOT_W / 2
        seat -= box(a, b, y0 - 0.01, y1 + 0.01, z - r, z + r) + along_y(a, z, YH_SLOT_W, y0 - 0.01, y1 + 0.01) + along_y(b, z, YH_SLOT_W, y0 - 0.01, y1 + 0.01)
        seat -= box(YH_WEB_X[0] - 0.01, b + 2.5, y1 - S.YH_NUT_DEEP, y1 + 0.01, z - YH_NUT_W / 2, z + YH_NUT_W / 2)
    return seat


def y_home_switch(dx=0.0, tip_above_datum=d2f.FREE_TIP):
    """The reach's home switch on its seat, set dx in its slots: (case, lever), root block frame. At rest unless `tip_above_datum` says how far A stands
    over the holes' line."""
    at = Pos(S.YH_DATUM_X - d2f.HOLE_Z + dx, sum(S.YH_CASE_Y) / 2, sum(S.YH_CASE_Z) / 2) * Rot(0, 90, 0)     # the switch's +x down, its lever side to +x
    lever = at * Pos(*d2f.HINGE) * Rot(0, -d2f._angle(tip_above_datum), 0) * d2f.lever()
    return at * d2f.body(), lever


def y_home_screws(dx=0.0):
    """Its two screws with their nuts, as they sit."""
    out = None
    for z in S.YH_HOLES_Z:
        x, y = S.YH_DATUM_X + dx, S.YH_CASE_Y[0]
        s = along_y(x, z, M2_HEAD_D, y - M2_HEAD_H, y) + along_y(x, z, 2.0, y, y + 10.0)
        nut = extrude(RegularPolygon(4.0 / math.sqrt(3), 6), 1.6)                                          # flats up and down, as the groove holds it
        s += Pos(x, S.YH_WEB_Y[1] - S.YH_NUT_DEEP, z) * Rot(-90, 0, 0) * nut
        out = s if out is None else out + s
    return out


def y_home_head(cup_y):
    """What of the drawn head passes the switch, with the cup at cup_y, root block frame."""
    import pick_head as PH
    return Pos(0, cup_y, -PH.HEAD_DROP) * PH.mount()


def y_home_check(seat=None, head=None, switch=y_home_switch):
    """The reach's home switch against the drawn head, on the solids (T-0417): not pressed until the head is home, pressed there, never past its
    overtravel up to the hard stop, met by nothing else on the way, and the seat clear of head, beam, rail and belt. `seat`, `head(cup_y)` and
    `switch(dx, tip)` let the tests spoil one of them. Raises; returns figures."""
    head = head or y_home_head
    blk, zero, stop = seat if seat is not None else root_block(), S.YH_CUP, S.YH_CUP + S.YH_GAUGE
    eps, near = 1e-3, box(-40.0, -10.0, 100.0, 190.0, -1.0, 16.0)
    corner = {d: head(zero + d) & near for d in (-20.0, -5.0, -0.1, 0.1, S.YH_GAUGE / 2, S.YH_GAUGE)}
    meets = lambda a, b: B._common(a, b) > eps   # noqa: E731
    push = lambda d, tip: meets(switch(0.0, tip)[1], corner[d])   # noqa: E731  would a lever with its tip there stand in the head?
    # the lever's outer face is what the striker meets, as the ceiling meets the Z home lever's: it stands LEVER_T over the line `tip` places
    assert push(0.1, d2f.OP - d2f.LEVER_T), "the reach's home switch is not pressed with the head home"
    assert not push(-0.1, d2f.OP - d2f.LEVER_T), "the reach's home switch trips before the head is home"
    trip = {d: push(d, d2f.OP - d2f.LEVER_T) for d in corner}
    assert all(trip[d] == (d > 0) for d in corner), f"the reach's home switch is not pressed at home and only there: {trip}"
    for d in corner:
        assert not push(d, d2f.OP - d2f.LEVER_T - d2f.OT_MIN), f"the head {d:g} mm past the reach's zero presses its switch past its overtravel"
    # nothing but the lever's face and the striker ever meet, the switch anywhere in its slots, the lever at rest while the head is away
    for dx in (-S.YH_SLOT, 0.0, S.YH_SLOT):
        body, lever = switch(dx, d2f.FREE_TIP)
        screws = y_home_screws(dx)
        assert not meets(body, blk) and not meets(screws, blk) and not meets(lever, blk), f"the reach's home switch, its screws or its lever at {dx:+g} mm meets its seat"
        assert meets(Pos(0, 0.05, 0) * body, blk), f"the reach's home switch at {dx:+g} mm has no seat behind it"
        assert meets(Pos(0, -0.05, 0) * screws, blk), f"the nuts of the reach's home switch at {dx:+g} mm have no seat"
        for k, v in {"flat": flat(), "rail": rail(), "belt": belt(), "z home switch": sum(z_home_switch()[1:], z_home_switch()[0])}.items():
            assert not meets(body, v) and not meets(lever, v) and not meets(screws, v), f"the reach's home switch at {dx:+g} mm meets the {k}"
        for d, c in corner.items():
            assert not meets(body, c) and not meets(screws, c), f"the head at {d:+g} mm meets the reach's home switch's case or screws"
    worst = switch(S.SW_OP_TOL, d2f.FP_MAX)[1]
    for k, v in {"flat": flat(), "carriage": carriage(stop), "head's plate": corner[-20.0]}.items():
        assert not meets(worst, v), f"the highest lever the sheet allows meets the {k}"
    # the seat and the hard stop: the head right up to the stop meets nothing, 0.1 mm more meets the nose
    parts = {"beam": flat(), "beam right back": Pos(0, BEAM_BACK, 0) * flat(), "rail right back": Pos(0, BEAM_BACK, 0) * rail(), "belt": belt(), "carriage": carriage(stop)}
    for k, v in parts.items():
        assert not meets(blk, v), f"the root block meets the {k}"
    for d in (0.0, S.YH_GAUGE - 0.01):
        assert not meets(blk, head(zero + d)), f"the head meets the root block {d:g} mm past the reach's zero"
    on = B._common(blk, head(stop + 0.1)) / 0.1
    assert on >= 6.0, f"the hard stop bears on {on:.1f} mm2"
    way = head(stop + 0.1) & blk
    assert way.bounding_box().min.X > 0, "past the stop the head meets the switch's seat, not the nose"
    # the 1.5 mm key goes up into the gap from under the plate's level; the cup switch's wires have their way behind the head
    import pick_head as PH
    x, y = sum((max(S.YH_NOSE_X[0], S.CL_LUG_X[0]), S.YH_NOSE_X[1])) / 2, (S.YH_LUG_Y + S.YH_NOSE_Y) / 2
    key = Pos(x, y, -30.0) * extrude(RegularPolygon(1.49 / math.sqrt(3), 6), 34.0)                             # its flats against clamp and nose
    assert not meets(key, blk) and not meets(key, head(zero)), "the 1.5 mm key does not go into the hard stop's gap"
    for x0, x1, y0, y1, z0, z1 in PH.PAIR_WAY:                                                                          # they go round the head's rear, below b (T-0558)
        wires = box(x0, x1, stop + y0, stop + y1, z0 - PH.HEAD_DROP, z1 - PH.HEAD_DROP)
        assert not any(meets(wires, v) for v in (blk, switch(0.0, d2f.OP)[0], switch(0.0, d2f.OP)[1], y_home_screws(S.YH_SLOT))), \
            "the cup switch's wires, going round the head's rear, meet the root block or the reach's home switch"
    bb = switch(0.0, d2f.FREE_TIP)[0].bounding_box()
    return {"y_home_case_xyz_mm": [round(v, 2) for v in (bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z, bb.max.Z)], "y_home_stop_on_mm2": round(on, 1)}


STRIKER_TOP = S.YH_ST_Z[1]


def idler(at):
    return Pos(at[0], at[1], IDL_Z0) * f623zz.build()


def pin(at, corner):
    z0 = IDL_Z0 - (CORNER_PIN_L / 2 if corner else 0.0)
    return Pos(at[0], at[1], z0) * dowel.build(PIN_D, CORNER_PIN_L if corner else TIP_PIN_L)


def pulley():
    """Its teeth b + 1 to b + 7, so its hub's end is at b - 3; the shaft's top (b + 8) is flush with the upper flange."""
    z0 = BELT_Z[0] - gt2_16t.FLANGE_T - gt2_16t.HUB_H
    return Pos(*MOT, z0) * gt2_16t.build()


def _arc(c, r, quadrants):
    """A belt's quarter-arcs round centre c at centre-line radius r: quadrants from 0 (+x +y) counter-clockwise."""
    ring = Pos(c[0], c[1], BELT_Z[0]) * (Cylinder(r + BELT_T / 2, BELT_W, align=_C) - Cylinder(r - BELT_T / 2, BELT_W + 0.02, align=_C).moved(Pos(0, 0, -0.01)))
    big = r + BELT_T
    out = None
    for q in quadrants:
        sx, sy = (1 if q in (0, 3) else -1), (1 if q in (0, 1) else -1)
        quad = box(c[0] + min(0, sx * big), c[0] + max(0, sx * big), c[1] + min(0, sy * big), c[1] + max(0, sy * big), BELT_Z[0] - 1, BELT_Z[1] + 1)
        piece = ring & quad
        out = piece if out is None else out + piece
    return out


def belt():
    """The closed L loop as a 1.38 mm ribbon on its centre line (section_check.py's tangents and wraps)."""
    h = BELT_T / 2
    off = S.off                                                                   # idler centre to a strand's centre line
    y_near, y_far = S.y_near, S.y_far
    b = box(X_IN - h, X_IN + h, TIP[1], C_IN[1], *BELT_Z)                         # inner strand, along the beam
    b += _arc(C_IN, off, (1,))                                                    # round the inner corner idler, on its teeth
    b += box(C_IN[0], MOT[0], y_far - h, y_far + h, *BELT_Z)                      # to the pulley's far tangent
    b += _arc(MOT, PITCH_R, (0, 3))                                               # round the pulley
    b += box(C_OUT[0], MOT[0], y_near - h, y_near + h, *BELT_Z)                   # back on the near tangent
    b += _arc(C_OUT, off, (1,))                                                   # round the outer corner idler, on its back
    b += box(X_OUT - h, X_OUT + h, TIP[1], C_OUT[1], *BELT_Z)                     # outer strand, back to the tip
    b += _arc(TIP, off, (2, 3))                                                   # round the tip idler
    return b


def belt_length(back=0.0):
    """The loop's length on the belt's pitch line, mm [derived], the flat `back` mm further back than drawn (C9 item 2). That line, not the
    middle of the drawn ribbon, is what counts teeth: the ribbon's middle is 1 mm shorter."""
    return S.loop_mm(back)


def head_gap(mount=None, screws=None):
    """Least height (mm) between what the tip idler and its pin sweep over the head and the plate, its nuts and its screws' tips under it,
    at the front of the reach, where the head is furthest under the idler, with the flat anywhere in its slide and 0.5 mm to every side.
    Raises under PH.IDLER_GAP. An overlap check cannot see this: two faces that touch share no volume."""
    import pick_head as PH
    y0, y1 = (TIP[1] + d - R.HEAD_Y[0] for d in (0.0, BEAM_BACK))
    r, top = S.IDL_FL_D / 2 + 0.5, PH.HEAD_DROP + 0.5
    way = Pos(TIP[0], y0, 0) * Cylinder(r, top, align=_C) + Pos(TIP[0], y1, 0) * Cylinder(r, top, align=_C)
    way += box(TIP[0] - r, TIP[0] + r, -PH.HALF - 1.0, y1, 0.0, top)                      # and off over its front edge as it goes back
    under = [v & way for v in [mount or PH.mount()] + (screws or PH.cage_screws()) + PH.cage_nuts()]
    gap = PH.HEAD_DROP + IDL_Z0 - max(v.bounding_box().max.Z for v in under if v.solids())
    assert gap >= PH.IDLER_GAP - 1e-6, f"the head passes {gap:.2f} mm under the tip idler, not {PH.IDLER_GAP}"
    return round(gap, 2)


def in_place(x, b, cup_y):
    """{piece: solid} in the wall frame with the mast at x, the lift at b and the cup at cup_y."""
    pieces = {
        "beam": flat(), "reach_shim": shim(), "reach_rail": rail(), "beam_root": root_block(),
        "reach_idler_tip": idler(TIP), "reach_idler_corner_outer": idler(C_OUT), "reach_idler_corner_inner": idler(C_IN),
        "reach_pin_tip": pin(TIP, False), "reach_pin_corner_outer": pin(C_OUT, True), "reach_pin_corner_inner": pin(C_IN, True),
        "reach_pulley": pulley(), "reach_belt": belt(), "reach_carriage": carriage(cup_y),
        **dict(zip(("root_washer_left", "root_washer_right"), plate_washers())),
    }
    return {k: Pos(x, 0, b) * v for k, v in pieces.items()}


RIDES_HEAD = {"reach_carriage"}
# The one pair check() lets share volume: the belt's ribbon is drawn on its pitch line, so it runs into the pulley's teeth.
# Everything else that touches by design (a pin in its bore, the stack rail/shim/flat/columns, the belt on its idlers'
# faces) is drawn face to face and shares no volume, so it needs no entry here.
MESH = {("reach_belt", "reach_pulley")}


PRINT_NOTE = ("Print on the cap side (the flat face at x 28 that the reach motor mount bolts to), the lift nut's arm pointing up, in PLA, with a "
              "brim: 95 mm tall on 5.6 cm2. The lip then bends along its layers, and the arm needs no support. Supports are needed at three places: under "
              "the outer column (12.5 mm up), under the inner column and the stop nose on its front (24 and 22 mm up) and under the Z home cradle's ear (52 mm up); the last two stand "
              "partly or wholly on the print, so allow that. Keep them out of the bores, the two grooves in the body's underside and the four "
              "nut slots: those print without. Clear them out of the Z home nuts' two channels, under the ear. Keep the first layer's squash off the face on the plate, "
              "the mount must lie flat on it.")
SUPPORTED = 3   # the faces PRINT_NOTE names: check() fails if the drawing gains or loses one
PRINT_TURN = (0, 90, 0)   # the block's x 28 face down, its tower side up


def overhangs(reach=6.25):
    """Flat downward faces above the bed in print orientation, longer both ways than the 6.25 mm lanes/qa/overhang_scan.py takes to
    print bare from one side: [(area, bbox)]. That scan measures them; this only holds their number to PRINT_NOTE."""
    blk = build()
    out = []
    for f in blk.faces().filter_by(GeomType.PLANE):
        if f.normal_at(f.center()).Z < -0.75 and f.center().Z > 0.01:
            bb = f.bounding_box()
            if min(bb.size.X, bb.size.Y) > reach:
                out.append((round(f.area, 1), [round(v, 1) for v in (bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z)]))
    return out


def build():
    """The root block as it prints: on its cap side, the nut arm up (PRINT_NOTE: supports under three faces)."""
    blk = Rot(*PRINT_TURN) * root_block()
    bb = blk.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * blk


def check(eps=0.01):
    """Raise if the drawn reach is not the reach the envelopes and the section check describe. Returns figures."""
    out = {}
    b0 = 0.0
    fronts = (R.HEAD_Y[0], R.HEAD_Y[1])
    room = None
    for name in ("beam band", "beam root clamp", "reach drive", "z home switch", "y home switch"):
        bx = R.BAND_PARTS[name]
        room = R.solid(bx) if room is None else room + R.solid(bx)
    for name in ("beam root block", "beam root block, hook", "beam root block, lip", "beam root block, arm", "beam root block, neck",
                 "beam root block, neck's back", "beam root block, root", "reach pulley", "reach motor"):
        room += R.solid(R.LIFT[name])
    for cup_y in fronts:
        drawn = in_place(0.0, b0, cup_y)
        names = sorted(drawn)
        # 1. nothing shares volume, but what is meant to mesh
        for i, a in enumerate(names):
            for bname in names[i + 1:]:
                if (a, bname) in MESH or (bname, a) in MESH:
                    continue
                common = B._common(drawn[a], drawn[bname])
                assert common < eps, f"{a} and {bname} share {common:.3f} mm3 (cup at y {cup_y})"
        # 2. inside the envelopes the sweep moves through the machine
        head_room = R.solid(R.head_box(cup_y, cup_y, -R.HEAD_DROP, 0.0)) + R.solid(R.BEAM)
        for k, v in drawn.items():
            where = head_room if k in RIDES_HEAD else room
            left = B._vol(v - where)
            assert left < eps, f"{k} stands {left:.2f} mm3 outside its envelopes (cup at y {cup_y})"
        # 3. the drawn head clears every piece but the strand its clamp grips
        import pick_head as PH
        head = PH.in_place(0.0, cup_y, b0)
        head.update({f"cage screw {i}": Pos(0, cup_y, b0 - PH.HEAD_DROP) * sc for i, sc in enumerate(PH.cage_screws())})   # T-0392
        for hk, hv in head.items():
            for k, v in drawn.items():
                if hk == "pick_head_mount" and k == "reach_belt":
                    continue
                common = B._common(hv, v)
                assert common < eps, f"the head's {hk} and {k} share {common:.3f} mm3 (cup at y {cup_y})"
        out[f"carriage_y_at_cup_{cup_y:g}"] = round(drawn["reach_carriage"].bounding_box().min.Y, 2)
    # 4. the pulley meshes: the belt's centre line on its pitch circle and the belt's teeth reach under the tips
    assert (gt2_16t.TIP_D / 2) > PITCH_R - BELT_T / 2, "the belt does not reach the pulley's teeth"
    assert abs(gt2_16t.PITCH_D / 2 - PITCH_R) < 1e-6, "the pulley model's pitch differs from section_check.py's"
    # 5. the screws: an M2 x 5 into the flat stays under its top, where the tube lies (review of T-0164)
    m2_top = (S.RG_H - (mgn7.RAIL_H - mgn7.CBORE_H)) + RAIL_SCREW_L        # z above b of the screw's tip
    assert m2_top < UNDER_FLAT + FLAT_T, "the rail's screws stand above the flat"
    out["m2_screw_tip_below_flat_top_mm"] = round(UNDER_FLAT + FLAT_T - m2_top, 3)
    out["m2x6_would_stand_above_flat_mm"] = round(m2_top + 1.0 - (UNDER_FLAT + FLAT_T), 3)
    thread_in_flat = m2_top - UNDER_FLAT
    assert thread_in_flat >= 1.5, "an M2 rail screw has under 1.5 mm of thread in the flat"
    out["m2_thread_in_flat_mm"] = round(thread_in_flat, 3)
    # its head sinks in the counterbore, under the rail's top face (which faces down, toward the carriage's channel)
    assert M2_HEAD_D < mgn7.CBORE_D and M2_HEAD_H <= mgn7.CBORE_H - 0.2, "the rail screws' heads stand out of their counterbores"
    out["m2_head_below_rail_face_mm"] = round(mgn7.CBORE_H - M2_HEAD_H, 2)
    # 5b. the flat's own two screws (T-0408): lengths and room; each solid clear of print, tube and flat at both ends of the slide, its nut on a seat
    out["flat_screw_past_nut_floor_to_tube_to_band_top_and_play_mm"] = flat_screw_check()
    fl, blk = flat(), root_block()
    for (x, y), sc in zip(FLAT_SCREWS, flat_screws()):
        assert B._common(sc, blk) < eps, f"the flat screw at ({x:g}, {y:g}), its washer or its nut meets the root block"
        assert B._common(Pos(0, 0, 0.05) * sc, blk) > 0.5, f"the nut at ({x:g}, {y:g}) has no seat over it"
        assert all(B._common(sc, leg) < eps for leg in tube_legs()), f"the flat screw at ({x:g}, {y:g}) stands in the air tube"
        for back in (0.0, BEAM_BACK):
            assert B._common(sc, Pos(0, back, 0) * fl) < eps, f"the flat slid {back:g} mm back runs into its screw at ({x:g}, {y:g})"
            assert B._common(Pos(0, 0, -0.05) * sc, Pos(0, back, 0) * fl) > 0.5, f"the washer at ({x:g}, {y:g}) does not lie on the flat slid {back:g} mm back"
    # 5c. right back, what slides with the flat still clears what does not, and the rail is past the carriage's ends wherever the flat stands
    fixed = {k: v for k, v in in_place(0.0, 0.0, fronts[0]).items() if k in ("beam_root", "reach_idler_corner_outer", "reach_idler_corner_inner", "reach_carriage")}
    fixed["lift plate"] = R.lift_plate()
    fixed["pick_head_mount"] = PH.in_place(0.0, fronts[0], 0.0)["pick_head_mount"]
    for k, v in {"beam": fl, "rail": rail(), "tip idler": idler(TIP), "tip pin": pin(TIP, False)}.items():
        for fk, fv in fixed.items():
            assert B._common(Pos(0, BEAM_BACK, 0) * v, fv) < eps, f"with the flat right back its {k} runs into {fk}"
    over = [v for back in (0.0, BEAM_BACK) for v in rail_past_carriage(back)]
    assert min(over) >= 0.4, f"the rail ends {min(over):.2f} mm past the carriage"
    out["rail_past_carriage_front_rear_and_right_back_mm"] = [round(v, 2) for v in over]
    # 5d. the head's plate passes under the tip idler and its pin with a stated gap, flat right back too (T-0408; both stood at b until then)
    out["plate_and_its_nut_under_tip_idler_mm"] = head_gap()
    # 6. pins: the tip's ends inside the idler and the flat; the corner's 8 mm in its boss
    assert TIP_PIN_L <= UNDER_FLAT + FLAT_T - IDL_Z0 and TIP_PIN_L >= UNDER_FLAT + 0.5 - IDL_Z0, "the tip pin does not sit in the flat"
    # 7. the plate: under the band by at least Amendment 3's 2 mm, and the inner corner idler's boss on the body in front of it
    assert PLATE_TOP <= -2.0
    boss_y = (C_IN[1] - BOSS_R, C_IN[1] + BOSS_R)
    assert boss_y[1] <= PLATE_Y[0], "the inner corner idler's boss stands over the plate's edge again: hold the hook's 9 mm under it"
    out["inner_boss_y"] = [round(v, 2) for v in boss_y]
    # 7b. the bought plate (T-0338, ADR-0016 C7 item 8): the block sits flat on it, every fixing meets a hole that is there, and
    #     what stands proud of the plate's face finds room
    plate = R.lift_plate()
    blk0 = root_block()
    assert B._common(blk0, plate) < eps, "the root block enters the lift plate"
    seat = B._common(Pos(0, 0.05, 0) * blk0, plate) / 0.05
    out["seat_on_plate_mm2"] = round(seat)
    for x, z in PLATE_BOLTS:
        way = along_y(x, z, 3.0, ROOT_Y_FRONT + BOLT_SEAT - M3_HEAD_H, PLATE_Y[0])
        assert B._common(way, blk0) < eps, f"the M3 at x {x:g} does not pass the block"
        assert ROOT_Y_FRONT + BOLT_SEAT + PLATE_BOLT_L <= PLATE_Y[1] + 0.2, "the M3 x 16 stands out behind the plate"
    for x, z in LIP_BOLTS:
        way = along_y(x, z, 4.0, LIP[2], PLATE_Y[1] + 5.0)
        assert B._common(way, blk0) < eps and B._common(way, plate) < eps, f"the M4 at x {x:g} does not pass the lip and the plate's own hole"
        head = lip_head_way(x, z)
        assert B._common(head, blk0) < eps, f"the M4's head at x {x:g} cannot be brought to its bore"
        assert B._common(Pos(0, 0.05, 0) * head, blk0) > eps, f"the M4's head at x {x:g} has no seat"
    for x, z in AXLES:
        head = along_y(x, z, HEAD_POCKET[0] - 1.0, PLATE_Y[0] - S.LOW_HEAD_K, PLATE_Y[0])   # 10 mm [assumed]: no page read gives the low head's diameter
        assert B._common(head, blk0) < eps, f"the wheel's axle head at x {x:g} meets the block"
    key = along_y(*AXLES[0], 3.0 / math.cos(math.pi / 6), ROOT_Y_FRONT - 40.0, PLATE_Y[0] - S.LOW_HEAD_K)
    assert B._common(key, blk0) < eps, "a 3 mm key does not reach the tower-side upper axle"
    # 7c. the lift nut's arm (T-0365, C8): one solid with the block; the nut, its screws, the lift screw and a head's way up from below fit
    assert len(blk0.solids()) == 1 and blk0.is_valid, "the root block with its arm is not one solid"
    nut, ways = lift_nut(), nut_screw_ways()
    assert B._common(nut, blk0) < eps, "the lift nut enters its arm"
    assert B._common(Pos(0, 0, -0.05) * nut, blk0) > eps, "the lift nut's flange has no seat on the arm"
    assert B._common(ways, blk0) < eps and B._common(Pos(0, 0, 0.05) * ways, blk0) > eps, "a nut screw does not fit, or has no seat"
    assert ways.bounding_box().min.Z >= ARM_Z[0] and ways.bounding_box().max.Z <= ARM_Z[1] + S.NUT_FL_T + 1e-6, "a nut screw stands out of arm or flange"
    # 8. the shaft's top is in the pulley's bore, under its upper flange's top
    pz1 = BELT_Z[1] + gt2_16t.FLANGE_T
    assert SHAFT_TOP <= pz1 + 1e-6 and SHAFT_TOP >= BELT_Z[1], "the shaft does not carry the pulley's teeth"
    out["belt_loop_mm"] = round(belt_length(), 1)
    # 9. the Z home switch's cradle: the switch fits between floor, ear and the flat's edge at both ends of its slots, its holes
    #    always inside the slots; its screws, their nuts and the key that turns them (T-0418)
    for dz in (-HS_SLOT, HS_SLOT):
        case = box(HS_X[0], HS_X[1], HS_Y[0], HS_Y[1], HS_CASE_MID + dz - d2f.HEIGHT / 2, HS_CASE_MID + dz + d2f.HEIGHT / 2)
        assert B._common(case, root_block()) < eps and B._common(case, flat()) < eps, f"the Z home switch at {dz:+} mm hits its cradle or the flat"
        body, lever = z_home_switch(dz)
        assert B._common(body, root_block()) < eps and B._common(lever, root_block()) < eps, f"the drawn Z home switch at {dz:+} mm hits its cradle"
        for y in HS_HOLES_Y:
            hole = Pos(HS_EAR_X[0] - 1.0, y, HS_MID + dz) * (Rot(0, 90, 0) * Cylinder(d2f.HOLE_D / 2, HS_X[1] - HS_EAR_X[0] + 1.0, align=_C))
            assert B._common(hole, root_block()) < eps, f"a Z home screw at {dz:+} mm is not in its slot"
    rides = {k: v for k, v in in_place(0.0, 0.0, fronts[1]).items() if k not in ("beam_root", "beam")}
    out["z_home_thread_tip_to_flat_and_nut_to_tube_mm"] = z_home_screw_check(others=rides)
    out["cables_mm"] = cable_check()
    # the feelers' face (ADR-0016 D4): the ear's top is the band's top, and no other hard thing of the reach stands as high
    assert abs(HS_EAR_TOP - R.BAND) < 1e-9, "the ear's top is not the beam band's top: the feelers would set another height"
    hard = max(v.bounding_box().max.Z for v in [*rides.values(), fl, *flat_screws()])
    assert HS_EAR_TOP - hard >= 0.5, f"something hard stands at b + {hard:.2f}, less than 0.5 under the feelers' face"
    out["z_home_feeler_face_and_next_hard_thing_above_b_mm"] = [HS_EAR_TOP, round(hard, 2)]
    out["z_home_cradle_x_mm"] = [round(HS_EAR_X[0], 2), COL_L[0]]
    # 9b. the read switch (T-0228, T-0254): the case's base 1.5 under the holes' line; A at y 179.85 with the hinge at the rear;
    #     at travel height the lever is pressed to the ceiling over its line and stays short of its trip (it rides, never trips)
    body, lever = z_home_switch()
    bb, lb = body.bounding_box(), lever.bounding_box()
    assert abs((bb.min.Z + d2f.LUG[2]) - (HS_MID - 1.5)) < 1e-6, "the Z home case's base is not 1.5 mm under its holes' line"
    a_y = z_home_switch(tip_above_datum=d2f.OP)[1].bounding_box().min.Y                        # A where it trips
    assert abs(a_y - S.ZH_A_Y) < 0.02 and abs(lb.min.Y - S.ZH_A_Y) < 0.15 and lb.max.Y <= HS_Y[1], f"the Z home lever's tip is at y {a_y:.2f}, not A's {S.ZH_A_Y:.2f}"
    assert HS_LUG_ROOM >= 1.0, f"the Z home switch's lugs come within {HS_LUG_ROOM:.2f} mm of the floor at its lowest setting"
    assert lb.max.Z <= ZH_CEILING + 0.02 and lb.max.Z >= ZH_CEILING - 0.35, f"the Z home lever at travel height stands at b + {lb.max.Z:.2f}, not on the ceiling"
    assert ZH_CEILING - HS_MID > d2f.OP, "the Z home lever at travel height is drawn tripped"
    out["z_home_case_z_above_b_mm"] = [round(HS_CASE_MID - d2f.HEIGHT / 2, 2), round(HS_CASE_MID + d2f.HEIGHT / 2, 2)]
    out["z_home_lever_tip_y_and_top_z_mm"] = [round(lb.min.Y, 2), round(lb.max.Z, 2)]
    out["z_home_slots_z_above_b_mm"] = [round(HS_MID - HS_SLOT - HS_SLOT_W / 2, 2), round(HS_MID + HS_SLOT + HS_SLOT_W / 2, 2)]
    # 9c. the reach's home switch, its striker on the head and the hard stop (T-0417)
    out.update(y_home_check())
    # 10. the plate bolts' heads sit in their counterbores, behind y 196, and never cross the bins' back plane (y 194) at any
    #     lift height: the block moves only in z with the lift, so this is checked at both ends of the lift's travel (T-0202)
    heads = plate_bolt_heads()
    assert B._common(heads, root_block()) < eps, "a plate bolt's head does not fit its counterbore"
    for b in (R.B_MIN, R.B_MAX):
        hb = Pos(0, 0, b) * heads
        bins = box(-1000.0, 1000.0, -1000.0, R.D, b - 100.0, b + 100.0)            # everything in front of the bins' backs
        assert B._common(hb, bins) < eps, f"a plate bolt's head enters the bins' plane (y {R.D:g}) at b {b:.1f}"
        assert hb.bounding_box().min.Y >= ROOT_Y_FRONT - 1e-6, f"a plate bolt's head stands forward of y {ROOT_Y_FRONT:g}"
    out["plate_bolt_heads_front_y"] = round(heads.bounding_box().min.Y, 2)
    # 11. the print note names every face that needs support (T-0202)
    oh = overhangs()
    assert len(oh) == SUPPORTED, f"the root block has {len(oh)} faces to support in print, PRINT_NOTE names {SUPPORTED}: {oh}"
    out["print_supported_faces_mm2"] = [a for a, _ in oh]
    rb = root_block()
    out["root_block_mm"] = [round(v, 2) for v in (rb.bounding_box().size.X, rb.bounding_box().size.Y, rb.bounding_box().size.Z)]
    out["root_block_cm3"] = round(rb.volume / 1000, 2)
    return out


if __name__ == "__main__":
    for k, v in check().items():
        print(f"{k}: {v}")
