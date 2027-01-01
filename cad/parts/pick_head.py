"""The pick head (P-003) and its peel-post inserts (P-004), from B-002's head-geometry table (T-0060).

Four printed pieces, one file, because they must fit each other (cad/README.md "Writing a part"):

  pick_head          the cage: holds the plunger on a 1.5 mm lip, carries the switch on a slotted shelf, guides it
  pick_head_plunger  the sprung plunger: the cup's M5 port, the tube's M5 port, the switch ramp, the spring's tube
                     and two legs that carry the peel posts on the x axis (posts ride on the plunger, B-002)
  pick_head_mount    the plate bolted to the reach carriage's face (b); the cage hangs from it on two M3 screws and one M2,
                     it clamps the reach belt's inner strand in the band above b, and a guide on its right rear corner holds the air tube
  peel_post_2/2_5/3  the three P-004 variants: tip 2, 2.5 or 3 mm behind the relaxed cup lip, pushed into a leg by hand. The tip
                     stands 2 mm outside its leg, so it goes in one way round (T-0482)

Frame of this file (the head frame): x across the wall and y along the beam (+y toward the lift plate), both 0 on the
cup's axis; z up, 0 at the relaxed cup lip, so b (the head's top, the carriage's face, ADR-0016 Amendment 3) is at
z = HEAD_DROP = 40. The plunger rises by u, 0 at rest (spring fully out, hub on the lip) to TRAVEL (the hub's top on the
carriage's face: the hard stop, T-0557). `in_place()` puts the pieces into the wall frame of cad/assembly.py.

What decides the layout (all checked in verify(), which build() runs):
  * Everything stays inside the head's envelope in retriever_envelope.py (40 x 40 mm, lip to b) at rest and at full
    travel, except the belt clamp, which stands in the beam's band beside the carriage, under the flat, and the air tube with its guide,
    which must go outside the belt's outer strand to reach the flat (T-0558): _head_tube.py holds those to the pockets, the wall and the root.
  * The cup (FSGA 11, M5 male) and the push-in fitting (KQ2H04-M5A, M5 male) both screw into the plunger: the plunger
    is the female-female joint the bought parts lack. The fitting points along +x, where nothing is above b but the
    belt, and its top stays under b at full travel. That caps the travel at 4.0 mm (B-002 allows 4 to 6).
  * The hard stop is the hub's top against the reach carriage's face, through the plate's window (T-0557). Until then it was to be
    the cup's shoulder under the cage's lip, but the cup's nut is 8.1 mm over its corners and goes through the lip's 8.6 mm hole. A collar
    on the neck cannot do it either: the plunger is lowered into the cage from above. So without plate and carriage nothing stops it.
  * The spring is 33.8 mm long fitted and the head is 40 mm tall, so it stands beside the cup, in a tube on the
    plunger whose foot is 5.7 mm above the lip, up to a seat 1 mm above b in a boss on the plate beside the carriage.
  * The switch is worked from the side: its lever lies along x and rests on the hub's +y face; a 30 degree ramp below
    the lever pushes it 0.58 mm by the trip (1.0 mm of rise) and 0.87 mm in all, then a flat, so the lever is never
    pushed more than 0.29 mm past the trip point however far the plunger goes (the sheet guarantees 0.55, OT_MIN).
  * Posts on the x axis (across the wall), tips 34 mm apart, on two legs hung 30 mm apart from arms under the lip: the
    spacing and set-back come from `lanes/mech/peel_posts.py` (T-0482), and 34 is the widest a 6 mm post can stand inside
    the envelope's 40. The legs stay at 30, inside the cage. ICD-03 section 6
    wants nothing but the lip lower than 5 mm above it where the calibration touch reaches; posts are 2 to 3 mm. The
    land between two pockets is only 2.1 mm across x, so a post 17 mm out drops into the next pocket (`scan_clearance()`:
    clear even if that pocket is full). It lands only on a wall with no pocket beyond it: across x that is the
    end walls beside the tower and the cap; across y it would have been every pocket's front or rear wall.
"""
import math
import sys
from pathlib import Path

from build123d import Align, Axis, Box, Circle, Cone, Cylinder, GeomType, Plane, Polygon, Pos, Rot, Sphere, extrude, loft

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent):                     # cad/parts, and cad/ for the bought-part models
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import retriever_envelope as R   # noqa: E402  the head's envelope, the section check (R.S)
from bought import d2f, fsga11, kq2, kq2h04_m5a, mgn7, s016   # noqa: E402  the switch, cup, fitting, carriage and spring as bought (ADR-0026)

S = R.S

# --- taken from elsewhere (change them there) ---------------------------------------------------------------------
HEAD_DROP = R.HEAD_DROP          # 40: relaxed lip below b [assumed] params.py
HALF = R.HEAD_HALF               # 20: the envelope, across and along the beam [assumed] finding T-0067
BAND = R.BAND                    # 15: the band above b [assumed] params.py
RAIL_X = S.RAIL_X                # -4.5: reach rail centre from the cup axis [assumed design value] section_check.py
CAR_X = (S.RAIL_X - S.RG_BLOCK_W / 2, S.RAIL_X + S.RG_BLOCK_W / 2)   # -13 to 4: the MGN7H carriage across x [verified W 17]
CAR_L = S.RG_BLOCK_L             # 30.8: carriage length [verified: HIWIN catalogue, section_check.py]
STRAND_X = S.x_in                # 6.81: the reach belt's inner strand, which the head clamps [derived] section_check.py part 13
BELT_T, BELT_W = S.BELT_T, S.BELT_W   # 1.38 [assumed], 6.0 mm
BELT_Z = (1.0, 1.0 + S.BELT_W)   # the belt's channel, b + 1 to b + 7 (ADR-0016 Amendment 3, C3)
FLAT_Z = S.RG_H + S.RAIL_SHIM    # 8.5: the flat's underside above b [derived] section_check.py
TIP_IDLER = S.TIP                # (12.5, 24.5): the tip idler's centre, x from the cup axis, y in the bin frame
IDLER_R = S.IDL_FL_D / 2         # 5.75: its flange
CUP_Y_FRONT = R.HEAD_Y[0]        # 38.5: the cup's frontmost y (the reach's front end); 10 mm too far back until T-0408

# --- bought parts ---------------------------------------------------------------------------------------------------
CUP_D = 13.0         # mm largest diameter of the cup [verified: finding T-0022, Schmalz datasheet 10.01.06.00086]
CUP_LIP_D = 10.4     # mm lip [verified: same]
CUP_THREAD = fsga11.THREAD[1]     # 5.0 mm of M5 male thread at the top [verified: fsga11.SHEET, 2026-12-30]; 4.0 [assumed] until T-0557
CUP_H = fsga11.H + CUP_THREAD     # 26.0 mm overall, thread included [verified: same]
CUP_STROKE = 4.0     # mm bellows stroke [verified: ADR-0002, cup C1]
CUP_G = 2.0          # g [verified: ADR-0002, cup C1]
FIT_AF = 8.0         # mm KQ2H04-M5A hex across flats [verified: finding T-0111, SMC table]
FIT_ABOVE = 14.7     # mm from the thread's shoulder to the collet's end [verified: same]
FIT_THREAD = 3.0     # mm: 17.7 overall less 14.7 [derived from verified]
FIT_BUTTON_R = max(kq2.OVAL) / 2     # 5.0: room for half the long way of an oval release button [verified: kq2.CATALOGUE, 2026-12-30]. The one bought is
                                     # round, 7.7 (T-0563); the slot stays, so the oval type (KQ2H04-M5A1) fits as well
FIT_G = 4.0          # g [assumed] a brass M5 push-in fitting
M5_TAP = 4.2         # mm tap drill for M5 x 0.8, cut with a tap after printing [assumed: judgment call, finding T-0060]
M2_CLEAR, M2_HEAD_D, M2_HEAD_H = 2.4, 3.8, 2.0   # mm ISO 4762 M2 [assumed] standard sizes, not looked up
M2_NUT_AF, M2_NUT_T = 4.0, 1.6                   # mm ISO 4032 M2 nut [assumed]
M3_CLEAR, M3_HEAD_D = 3.4, 5.5                   # mm [assumed]
M3_NUT_AF, M3_NUT_POCKET = 5.6, 2.2              # mm thin nut pocket (finding T-0136, C-220; 2.0 there) [assumed]: the nut's top is IDLER_GAP under b, and
                                                 # the 0.8 mm of plate under it is only squeezed, between the nut and the cage's boss (T-0408)
M3_HEAD_H, M3_NUT_T = 3.0, 1.8                   # mm ISO 4762 M3 head [assumed]; thin nut DIN 439B [verified: release/bom/bom.csv F-005]
CAR_HOLES = [(RAIL_X + sx * mgn7.CAR_B / 2, sy * mgn7.CAR_C / 2) for sx in (-1, 1) for sy in (-1, 1)]
# ^ the carriage's four M2 holes, B 12 across x by C 13 along y round its centre, M2 x 2.5 deep [verified: mgn7.CAT p. 88,
#   2026-12-11] (T-0202). ADR-0016 Amendment 3's "M2 holes at 15 mm" is the rail's pitch, not the carriage's.
CAR_SCREW_L = 5.0    # mm M2 x 5 up through the 3 mm plate: 2.0 mm into the carriage's 2.5 of thread. M2 x 6 (T-0060) bottomed out

# --- B-002 "Head geometry" (all [assumed] there; the range is what cad may use) --------------------------------------
TRAVEL = 4.0         # mm total plunger travel, to the hard stop      range 4 to 6: the fitting under b caps it (above)
TRIP = 1.0           # mm of rise when the switch trips               range 0.5 to 1.5
PRELOAD_N = 0.30     # N spring force with the plunger fully down      range 0.2 to 0.4
PLUNGER_N_B002 = 0.10   # N the plunger's weight in B-002's sum; verify() weighs the drawn one against it
SWITCH_N = 0.25      # N the lever's operating force at most [verified: d2f.SHEET via B-002]
SETBACKS = (2.0, 2.5, 3.0)   # mm post tip behind the relaxed lip, one per P-004 variant; the middle one is fitted (T-0482)   range 1 to 3
POST_SPACING = 34.0  # mm the tips, centre to centre (T-0482; 30 before)   range 24 to 40
LEG_SPACING = 30.0   # mm the plunger's legs, centre to centre [assumed design value]: at 34 they would stand outside the cage
POST_TIP_R = 3.0     # mm dome                                        range 2 to 4
SPRING_BORE = 3.5    # mm the bore the spring runs in                 "about 3.5"; the maker's hole is 3.18 (s016.HOLE)

# ICD-03 section 6 (finding T-0098): at the trip, nothing within 14 mm of the cup axis lower than 5 mm above the lip
RULE_R, RULE_Z = 14.0, 5.0

# --- design values (this file) [assumed design values unless tagged] --------------------------------------------
CLEAR = 0.3          # mm sliding clearance per side between plunger and cage; 0.2 to 0.3 is the usual A1 PLA fit [assumed]
GAP = 0.3            # mm smallest air gap between parts that never touch
FIT = 0.10           # mm per side, the post's peg in its leg: a hand push fit [assumed], B-003 tells
CUP_TOP = CUP_H - CUP_THREAD          # 21: the cup's shoulder, against the plunger's neck
CUP_TAP_OVER = 1.5                     # mm the tapped bore goes on past the cup's thread, for a hand tap's cut end [assumed design value]
LIP_Z = (26.0, 27.5)                   # the cage's lip, the hub's rest: 1 mm over the cup's shoulder at full travel [assumed design value]
STOP_X, STOP_TOP = (-8.0, 3.5), HEAD_DROP - TRAVEL   # 36: the hub's top under the carriage (which ends at x 4.0) meets its face after TRAVEL: the hard stop
NECK_D = 8.0                           # the neck through the lip, tapped for the cup
HUB_X = (-8.0, 5.3)                    # the hub: its +x face is the fitting's seat, so the fitting ends at x = 20.0
HUB_Y = (-7.0, None)                   # its +y face is the switch's low flat: HUB_FACE_Y, set below from the switch
HUB_BASE_Z = (LIP_Z[1], LIP_Z[1] + 3.0)   # 27.5 to 30.5: rests on the lip
HUB_NARROW_Y = 4.2                     # above the base the hub is +-4.2 in y: it rises past the carriage screws' heads
HUB_TOP = 34.2
PORT_Z = 30.9                          # the fitting's axis: its button (r 5.0) stays 0.1 under b at full travel whichever way it is turned, and its
                                       # 6.6 mm seal lies whole on the hub's side (27.5 to 34.2); 31.2 until T-0557
BUTTON_GAP = 0.5                       # mm beside the button in cage and plate: 0.3 and a lean of 0.8 degrees of a fitting screwed in by hand [assumed design value]
BUTTON_X = 10.0                        # from here out the slot is as wide as the button wants; further in, as the nut wants, for the guide wall and the clamp's lug
RISER_X = (-8.0, -1.0)                 # the hub's full-width riser on the switch side, up to the lever's top
RISER_TOP = 35.0
SW_C = (-8.5, 13.0, 33.5)              # switch case centre: x along its length, y its datum (lever side faces -y), z
RAMP_DEG = 30.0                        # from the direction of travel
RAMP_U = 1.5                           # mm of rise the ramp spans; a flat after it
FIN_X = (-5.0, -2.5)                   # the ramp's width along x, under the lever's tip
SPRING_XY = (-16.5, -12.0)             # spring axis: outboard of the carriage (x < -13), so its seat can stand in the band
SPRING_SEAT_TOP = HEAD_DROP + 1.0      # 41: the upper seat, in a boss on the plate beside the carriage, under the flat
SEAT_BOSS = (HEAD_DROP + 2.0, 1.2)     # the boss's top (b + 2) and wall
SPRING_FITTED = s016.FREE - PRELOAD_N / s016.RATE    # 33.8 at rest [derived: B-002]
TUBE_WALL = 1.45
TUBE_FLOOR = 1.5
TUBE_Z0 = SPRING_SEAT_TOP - SPRING_FITTED - TUBE_FLOOR   # 5.7: the tube's foot, the plunger's lowest point
SW_SCREW_TOP = SW_C[2] + d2f.DEPTH / 2 + M2_HEAD_H   # 38.4: the switch screws' heads on the case
LEG = 7.0                              # leg section, square; each carries a post on the x axis
ARM_Z = (CUP_TOP, CUP_TOP + 3.5)       # 21 to 24.5: the arms from the neck to the legs, under the lip; through slots in it
LEG_Z0 = 9.0                           # leg's foot; the post's peg goes 6 mm up into it
PEG = 4.0                              # post peg, square
PEG_L = 6.0
POST_OUT = (POST_SPACING - LEG_SPACING) / 2   # 2.0: the tip stands this far outside its leg's middle, on a 45 degree slant that prints without support
CAGE_HALF = 19.5                       # cage and plate stay 0.5 inside the envelope's 20
CAGE_TOP = HEAD_DROP - 3.0             # 37: the plate is 3 mm, 37 to 40
CAR_SCREW_HEAD_Z = CAGE_TOP - M2_HEAD_H   # 35: the carriage screws' heads hang under the plate from here
CAGE_SCREWS = [(15.0, 15.0, 3), (15.0, -15.0, 3), (-16.2, 6.8, 2)]
# ^ cage to plate, (x, y, M): two M3 x 10 (F-003) into thin nuts (F-005), one M2 x 10 (F-008) into a nut (F-009) where the -x leg, switch and
#   spring leave room. The heads sit in counterbores from below (T-0392): from the lip's underside an M2 x 10 ended 2.2 mm short of its nut,
#   and an M3 x 16 stood 2.0 mm above b, where the front one ran into the tip idler (underside at b) at the front of the reach
CAGE_SCREW_L = {3: 10.0, 2: 10.0}      # mm under the head [verified: release/bom/bom.csv F-003, F-008]
CAGE_SCREW_SEAT = {3: 29.6, 2: 30.0}   # z the heads' seats: the tips end at 39.6 and 40.0, level with or past the nuts and not above b [derived]
IDLER_GAP = 0.4                        # mm the tip idler passes over the plate, the front M3's nut and its tip (T-0408; all but the nut stood at b, 0.0) [assumed design value]
CAGE_CB_D = {3: 6.2, 2: 4.4}           # mm the counterbores, 0.35 and 0.3 a side round the heads [assumed design values]
CAGE_BOSS_R = {3: 4.3, 2: 3.1}         # mm the bosses round them, up to CAGE_BOSS_OVER above the seat; narrower above
CAGE_BOSS_OVER = 1.5
WALL = 1.6
SHELF_Z = (29.1, SW_C[2] - d2f.DEPTH / 2)   # 29.1 to 30.6: the switch sits on it
SW_SLOT = 1.0                          # mm each way the switch slides along y to set the trip (see finding T-0060)
# The belt clamp (ADR-0016 Amendment 3 C9 item 3, drawn by T-0408; the figures are section_check.py's CL_ names, block T-0391)
LUG_X, LUG_Y = S.CL_LUG_X, S.CL_Y      # (4.6, 9.6), (5.5, 19.5): behind the tip idler at the front of travel
JAW_X, RIB_X, GROOVE_X = S.CL_X        # 6.05 the smooth jaw's face, against the belt's back; 6.85 the ribs' tips; 7.6 the grooves' floor
POST_W = S.CL_POST                     # 1.6: left solid between the belt's two ends, from jaw to jaw
TOOTH_Y = [S.CL_FIRST + S.GT2_PITCH * k for k in range(S.CL_TEETH)]   # 2, 4, 6: the grooves' middles from the post's, each way
RIB_W = S.CL_RIB                       # (0.7, 1.3): a rib at its tip and its root
CLAMP_FLOOR = 0.5                      # mm of lug under the belt's lower edge, over the plate's top
_r = IDLER_R + 0.6                     # the tip idler's flange and 0.6 to a side
IDLER_RECESS = (TIP_IDLER[0] - _r, TIP_IDLER[1] + S.BEAM_BACK - CUP_Y_FRONT + _r)   # (6.15, -6.55): the plate's front right corner is IDLER_GAP lower from
                                       # this x to its side and from this y to its front: all the idler ever stands over, the flat right back too
WIRE_HOLE = (-12.0, 17.2, 4.6, 3.0)    # wire exit through the cage's rim beside the switch's lugs, behind the carriage: x, y, long across x, wide. The cup
                                       # switch's two wires are 3.02 mm side by side (T-0400). They leave to the rear and go round to the tube's guide
                                       # (PAIR_WAY); until T-0558 they went up through the plate here
WIRE_D = 1.51                          # mm over the insulation [verified: release/bom/bom.csv S-068]
# The striker of the reach's home switch (T-0417; section_check.py block "T-0417", YH_*): a low wall on the plate's rear corner, tower side
STRIKER_Z = (HEAD_DROP + S.YH_ST_Z[0], HEAD_DROP + S.YH_ST_Z[1])      # 40 to 41.6
STRIKER = [(S.YH_ST_FLAT_X, S.YH_ST_FRONT), (S.YH_ST_FLAT_X, S.YH_ST_FLAT_Y), (S.YH_ST_LOW_X, S.YH_ST_BACK), (S.YH_ST_LOW_X, S.YH_ST_BACK - 0.45),
           (S.YH_ST_INNER, S.YH_ST_BACK - 0.45 + S.YH_ST_INNER - S.YH_ST_LOW_X), (S.YH_ST_INNER, S.YH_ST_FRONT)]   # its flat, its 45 degree ramp, its inner side
# The air tube's guide (T-0558, T-0586; the tube itself, its bends and what it passes: _head_tube.py). A block on the plate's right rear corner, outside
# the belt's outer strand. The tube comes up out of the fitting in a free bow and is pressed from above into the block's clip, already at the
# height it has on the beam's flat, and turns there onto the flat. No tie: over the flat a tie would stand above the beam's band, and the tie of
# T-0558 lay so far out that the free bow was short and stiff. Before the turn the clip slopes down toward the bow (T-0600), so that it takes a second way
# as well: a link of silicone tube on a barb in the fitting's place, whose thick joint would stand over the band at a level clip
TG_C, TG_R = (12.4, 19.6), 10.5        # x, y the turn's centre; radius of the tube's middle: the tube's maker allows 10 [verified: finding T-0533]
TG_Z = HEAD_DROP + FLAT_Z + S.FLAT_T + S.TUBE_OD / 2     # 52.88: the tube's middle in the clip, as on the flat
TG_CLIP = (33.0, 55.0)                 # degrees round the turn: where the clip's slope goes over into it, where the clip ends (4.0 mm of tube, and 2.8 on the slope)
TG_SLOPE = (16.0, 10.2)                # degrees the clip's near end points down toward the bow, radius the tube bends at from there to the level turn [assumed design values]
TG_WAY = (S.TUBE_OD - 0.2, 3.0, 54.0)  # the clip's channel: its width, 0.1 a side less than the tube; the mouth's width; z the lips start [assumed design values]
TG_WALL = 1.6                          # the clip's two walls
TG_TOP = HEAD_DROP + BAND - 0.1        # 54.9: the walls' top
TG_FOOT = (19.6, 24.2, 8.5, 20.6, HEAD_DROP + 8.0)   # x0, x1, y0, y1, top of the block's foot: 0.7 beside the belt's outer strand, behind the fitting's slot
TG_OVER_BELT = HEAD_DROP + 7.8         # 47.8: from here up the clip may stand over the belt (its top b + 7) as it slopes in at 45 degrees
TG_HOLE = (20.8, 22.8, 12.0, 15.6)     # x0, x1, y0, y1: the cup switch's two wires, one behind the other, up through the foot
PAIR_WAY = [(-14.3, -9.7, 17.3, 21.1, 35.0, 36.8), (-14.3, 22.8, 19.55, 21.1, 33.6, 36.8), (20.8, 22.8, 12.1, 21.1, 33.6, 36.9),
            (20.8, 22.8, 12.1, 15.5, 36.8, 50.0)]   # x0, x1, y0, y1, z0, z1: those wires' room, out through the rim, along the head's rear face, under the
                                       # guide and up through it [assumed design value]
PLA_G_CM3 = 1.24                       # g/cm3 solid PLA [assumed]; a print with infill weighs less
MU_RAMP = 0.3                          # PLA on the stainless lever [assumed]
HARDWARE_G = 1.0 + 0.3 + 3 * 0.35 + 2 * 1.1 + 4 * 0.3   # switch, spring, 3 M2 + nuts, 2 M3 x 10 + nuts, 4 M2 x 5 into the carriage [assumed] g


def box(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN, Align.MIN, Align.MIN))


def cyl_z(x, y, r, z0, z1):
    return Pos(x, y, z0) * Cylinder(r, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def cyl_x(x0, x1, y, z, r):
    return Pos(x0, y, z) * Rot(0, 90, 0) * Cylinder(r, x1 - x0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def hexagon_z(x, y, af, z0, z1):
    from build123d import RegularPolygon, extrude
    return Pos(x, y, z0) * extrude(RegularPolygon(af / math.sqrt(3), 6), z1 - z0)


# --- the switch and its ramp ---------------------------------------------------------------------------------------
def lever_tip_y(tip_above_datum):
    """World y of the lever's tip for a tip this far above the switch's datum (the lever acts along -y)."""
    return SW_C[1] - tip_above_datum


def ramp_push(u):
    """How far the ramp has pushed the lever (toward the switch, +y) after the plunger has risen u."""
    k = math.tan(math.radians(RAMP_DEG))
    return k * min(max(u, 0.0), RAMP_U)


LEVER_Z = (SW_C[2] - d2f.LEVER_W / 2, SW_C[2] + d2f.LEVER_W / 2)   # 32.0 to 35.0: the lever's band at the switch's height
SW_TIP_REST = d2f.OP + ramp_push(TRIP)                              # 7.38: the lever's tip above its datum at rest, so it trips at TRIP
HUB_FACE_Y = lever_tip_y(SW_TIP_REST)                               # 5.62: where the lever rests on the hub
HUB_Y = (HUB_Y[0], HUB_FACE_Y)


def _fin():
    """The ramp under the lever's tip, on the hub's +y face: flat at HUB_FACE_Y from the lever's lower edge up, a
    RAMP_DEG ramp RAMP_U tall below it, then a flat as far down as full travel brings past the lever."""
    z_e = LEVER_Z[0]
    throw = ramp_push(RAMP_U)
    pts = [(HUB_FACE_Y - 1.0, z_e), (HUB_FACE_Y, z_e), (HUB_FACE_Y + throw, z_e - RAMP_U),
           (HUB_FACE_Y + throw, HUB_BASE_Z[0]), (HUB_FACE_Y - 1.0, HUB_BASE_Z[0])]
    prof = Polygon(*pts, align=None)
    fin = extrude(Plane.YZ * prof, FIN_X[1] - FIN_X[0])
    return Pos(FIN_X[0] - fin.bounding_box().min.X, 0, 0) * fin


# --- pieces in the head frame, plunger at rest ---------------------------------------------------------------------
def _leg_xy(sign):
    xc = sign * LEG_SPACING / 2
    return (xc - LEG / 2, xc + LEG / 2, -LEG / 2, LEG / 2)


def _leg(sign):
    x0, x1, y0, y1 = _leg_xy(sign)
    return box(x0, x1, y0, y1, LEG_Z0, ARM_Z[1])


def _leg_arm(sign):
    x0, x1, y0, y1 = _leg_xy(sign)
    return box(min(x0, 0.0), max(x1, 0.0), y0, y1, *ARM_Z)


def _spring_arm():
    sx, sy = SPRING_XY
    return box(sx, HUB_X[0] + 2.0, sy - 2.0, HUB_Y[0] + 2.0, *HUB_BASE_Z)


def plunger(u=0.0):
    """The plunger risen by u."""
    p = cyl_z(0, 0, NECK_D / 2, CUP_TOP, HUB_BASE_Z[0] + 0.5)
    p += box(HUB_X[0], HUB_X[1], HUB_Y[0], HUB_Y[1], *HUB_BASE_Z)
    p += box(HUB_X[0], HUB_X[1], -HUB_NARROW_Y, HUB_NARROW_Y, HUB_BASE_Z[1] - 0.5, HUB_TOP)
    p += box(STOP_X[0], STOP_X[1], -HUB_NARROW_Y, HUB_NARROW_Y, HUB_TOP - 0.5, STOP_TOP)                       # the hard stop
    p += box(RISER_X[0], RISER_X[1], 0.0, HUB_FACE_Y, HUB_BASE_Z[1] - 0.5, RISER_TOP)
    p += _fin()
    sx, sy = SPRING_XY
    p += cyl_z(sx, sy, SPRING_BORE / 2 + TUBE_WALL, TUBE_Z0, HUB_BASE_Z[1])
    p += _spring_arm()
    for sign in (-1, 1):
        p += _leg(sign) + _leg_arm(sign)
    # holes: the cup's tapped bore, the air passage, the fitting's tapped port, the spring's bore, the posts' sockets
    p -= cyl_z(0, 0, M5_TAP / 2, CUP_TOP - 0.01, CUP_TOP + CUP_THREAD + CUP_TAP_OVER)
    p -= cyl_z(0, 0, 1.25, CUP_TOP + CUP_THREAD + CUP_TAP_OVER - 0.1, PORT_Z + 1.0)
    p -= cyl_x(HUB_X[1] - FIT_THREAD - 1.0, HUB_X[1] + 0.01, 0.0, PORT_Z, M5_TAP / 2)
    p -= cyl_x(-0.5, HUB_X[1] - FIT_THREAD, 0.0, PORT_Z, 1.25)
    p -= cyl_z(sx, sy, SPRING_BORE / 2, TUBE_Z0 + TUBE_FLOOR, HUB_BASE_Z[1] + 0.01)
    for sign in (-1, 1):
        xc = sign * LEG_SPACING / 2
        p -= box(xc - PEG / 2 - FIT, xc + PEG / 2 + FIT, -PEG / 2 - FIT, PEG / 2 + FIT, LEG_Z0 - 0.01, LEG_Z0 + PEG_L + 0.5)
    return Pos(0, 0, u) * p


def _plunger_clearance():
    """The volume the plunger (with its posts and fitting) sweeps from rest to full travel, grown by CLEAR: what the
    cage must leave empty."""
    c, t = CLEAR, TRAVEL
    sx, sy = SPRING_XY
    r_out = SPRING_BORE / 2 + TUBE_WALL
    r_hex = FIT_AF / math.sqrt(3)
    parts = [
        cyl_z(0, 0, NECK_D / 2 + c, CUP_TOP - 1.0, HUB_BASE_Z[0] + 0.5 + t + c),
        box(HUB_X[0] - c, HUB_X[1] + c, HUB_Y[0] - c, HUB_Y[1] + c, HUB_BASE_Z[0], HUB_BASE_Z[1] + t + c),
        box(HUB_X[0] - c, HUB_X[1] + c, -HUB_NARROW_Y - c, HUB_NARROW_Y + c, HUB_BASE_Z[0], STOP_TOP + t + c),
        box(RISER_X[0] - c, RISER_X[1] + c, -HUB_NARROW_Y - c, HUB_FACE_Y + c, HUB_BASE_Z[0], RISER_TOP + t + c),
        box(FIN_X[0] - c, FIN_X[1] + c, HUB_FACE_Y - 1.0, HUB_FACE_Y + ramp_push(RAMP_U) + c, HUB_BASE_Z[0], LEVER_Z[0] + t + c),
        cyl_z(sx, sy, r_out + c, -1.0, HUB_BASE_Z[1] + t + c),
        cyl_z(sx, sy, s016.OD / 2 + 0.25, -1.0, SPRING_SEAT_TOP),          # the spring above its tube
        _spring_arm().bounding_box() and _grow(_spring_arm(), c, t),
        box(HUB_X[1], HALF + 1.0, -r_hex - c, r_hex + c, LIP_Z[0] - 0.1, PORT_Z + r_hex + t + c),   # the fitting
        box(BUTTON_X, HALF + 1.0, -FIT_BUTTON_R - BUTTON_GAP, FIT_BUTTON_R + BUTTON_GAP, LIP_Z[0] - 0.1, PORT_Z + FIT_BUTTON_R + t + c),   # its button, turned any way
    ]
    for sign in (-1, 1):
        parts.append(_grow(_leg(sign), c, t, z0=-1.0))
        parts.append(_grow(_leg_arm(sign), c, t))
    out = parts[0]
    for q in parts[1:]:
        out += q
    return out


def _grow(solid, c, t, z0=None):
    """The bounding box of `solid` grown by c on every side and stretched up by t (and down to z0 if given)."""
    bb = solid.bounding_box()
    return box(bb.min.X - c, bb.max.X + c, bb.min.Y - c, bb.max.Y + c, bb.min.Z - c if z0 is None else z0, bb.max.Z + t + c)


def cage():
    """The fixed body under the plate: lip, guide walls, switch shelf, screw bosses; everything the plunger sweeps cut out."""
    h, c = CAGE_HALF, CLEAR
    g = box(-h, h, -h, h, *LIP_Z)                                                       # the lip, the whole footprint
    g += box(HUB_X[0] - c - WALL, HUB_X[0] - c, -9.8, HUB_FACE_Y - GAP, LIP_Z[0], CAGE_TOP)   # -x guide wall, up to the lever
    g += box(HUB_X[1] + c, HUB_X[1] + c + WALL, -9.8, 9.8, LIP_Z[0], CAGE_TOP)          # +x guide wall, split by the fitting
    g += box(-9.8, 9.8, HUB_Y[0] - c - WALL, HUB_Y[0] - c, LIP_Z[0], CAGE_TOP)          # -y guide wall, split by the leg
    g += box(-1.0, HUB_X[1] + c + WALL, HUB_Y[1] + c, HUB_Y[1] + c + WALL, LIP_Z[0], CAR_SCREW_HEAD_Z - GAP)   # +y, under the heads
    g += box(-h, h, -h, h, CAGE_TOP - 2.0, CAGE_TOP) - box(-h + WALL, h - WALL, -h + WALL, h - WALL, CAGE_TOP - 2.1, CAGE_TOP + 0.1)
    for x, y, m in CAGE_SCREWS:
        g += cyl_z(x, y, 3.5 if m == 3 else 2.3, LIP_Z[0], CAGE_TOP)
        g += cyl_z(x, y, CAGE_BOSS_R[m], LIP_Z[0], CAGE_SCREW_SEAT[m] + CAGE_BOSS_OVER)
    sw_x = (SW_C[0] - d2f.LENGTH / 2 - 0.6, SW_C[0] + d2f.LENGTH / 2 + 0.4)
    case_y0 = SW_C[1] - d2f.HEIGHT / 2                                                 # the case's lever face
    g += box(sw_x[0], sw_x[1], case_y0 - 0.5, h, LIP_Z[0], SHELF_Z[1])                 # shelf on a block down to the lip
    # cut: what the plunger sweeps, the lever's swing, the carriage screws' heads, the spring, the neck, the screws
    g -= _plunger_clearance()
    hinge_x = SW_C[0] - d2f.LENGTH / 2 + d2f.HINGE_IN
    g -= box(hinge_x - 0.5, HUB_X[0] + 2.0, HUB_FACE_Y - 0.3, case_y0 + 0.01, LEVER_Z[0] - 0.4, LEVER_Z[1] + 0.4)
    wx, wy, wl, ww = WIRE_HOLE
    g -= box(wx - wl / 2, wx + wl / 2, wy - ww / 2, h + 0.1, CAGE_TOP - 2.0, CAGE_TOP + 0.1)             # the rim, open for the switch's wires (T-0408)
    for x, y in CAR_HOLES:
        g -= cyl_z(x, y, M2_HEAD_D / 2 + GAP + 0.1, CAR_SCREW_HEAD_Z - GAP, CAGE_TOP + 0.1)   # +0.1: not tangent to the -x wall
    g -= cyl_z(0, 0, NECK_D / 2 + c, LIP_Z[0] - 0.1, LIP_Z[1] + 0.1)
    for x, y, m in CAGE_SCREWS:
        g -= cyl_z(x, y, (M3_CLEAR if m == 3 else M2_CLEAR) / 2, LIP_Z[0] - 0.1, CAGE_TOP + 0.1)
        g -= cyl_z(x, y, CAGE_CB_D[m] / 2, LIP_Z[0] - 0.1, CAGE_SCREW_SEAT[m])                 # the head's counterbore, from below
    for dx in (-d2f.HOLE_PITCH / 2, d2f.HOLE_PITCH / 2):                               # slotted: the switch slides +-1 mm in y
        x = SW_C[0] + dx
        g -= box(x - M2_CLEAR / 2, x + M2_CLEAR / 2, SW_C[1] - SW_SLOT - M2_CLEAR / 2, SW_C[1] + SW_SLOT + M2_CLEAR / 2,
                 LIP_Z[0] - 0.1, SHELF_Z[1] + 0.1)
        g -= box(x - M2_NUT_AF / 2 - 0.2, x + M2_NUT_AF / 2 + 0.2, SW_C[1] - SW_SLOT - M2_NUT_AF / 2 - 0.2,
                 SW_C[1] + SW_SLOT + M2_NUT_AF / 2 + 0.2, LIP_Z[0] - 0.1, LIP_Z[0] + M2_NUT_T + 0.2)
    return g


def mount():
    """The plate between the carriage's face (z = 40) and the cage (z = 37), the spring's seat and the belt clamp above it."""
    h, c = CAGE_HALF, CLEAR
    r_hex = FIT_AF / math.sqrt(3)
    sx, sy = SPRING_XY
    m = box(-h, h, -h, h, CAGE_TOP, HEAD_DROP)
    m += cyl_z(sx, sy, SPRING_BORE / 2 + SEAT_BOSS[1], HEAD_DROP - 0.01, SEAT_BOSS[0])  # the seat boss, beside the carriage
    # windows the rising hub, riser and fitting pass into
    m -= box(HUB_X[0] - c, HUB_X[1] + c, -HUB_NARROW_Y - c, HUB_NARROW_Y + c, CAGE_TOP - 0.1, HEAD_DROP + 0.1)
    m -= box(RISER_X[0] - c, RISER_X[1] + c, -HUB_NARROW_Y - c, HUB_FACE_Y + ramp_push(RAMP_U) + c, CAGE_TOP - 0.1, HEAD_DROP + 0.1)
    m -= box(HUB_X[1], h + 0.1, -r_hex - c, r_hex + c, CAGE_TOP - 0.1, HEAD_DROP + 0.1)
    m -= box(BUTTON_X, h + 0.1, -FIT_BUTTON_R - BUTTON_GAP, FIT_BUTTON_R + BUTTON_GAP, CAGE_TOP - 0.1, HEAD_DROP + 0.1)
    for x, y in CAR_HOLES:                                                              # carriage screws, heads below the plate
        m -= cyl_z(x, y, M2_CLEAR / 2, CAGE_TOP - 0.1, HEAD_DROP + 0.1)
    for x, y, size in CAGE_SCREWS:                                                      # cage screws, nuts on top
        m -= cyl_z(x, y, (M3_CLEAR if size == 3 else M2_CLEAR) / 2, CAGE_TOP - 0.1, HEAD_DROP + 0.1)
        m -= hexagon_z(x, y, M3_NUT_AF if size == 3 else M2_NUT_AF + 0.2, HEAD_DROP - (M3_NUT_POCKET if size == 3 else M2_NUT_T + 0.2), HEAD_DROP + 0.1)
    for dx in (-d2f.HOLE_PITCH / 2, d2f.HOLE_PITCH / 2):                               # the switch screws' heads
        m -= box(SW_C[0] + dx - M2_HEAD_D / 2 - c, SW_C[0] + dx + M2_HEAD_D / 2 + c,
                 SW_C[1] - SW_SLOT - M2_HEAD_D / 2 - c, SW_C[1] + SW_SLOT + M2_HEAD_D / 2 + c, CAGE_TOP - 0.1, SW_SCREW_TOP + GAP)
    m -= cyl_z(sx, sy, SPRING_BORE / 2, CAGE_TOP - 0.1, SPRING_SEAT_TOP)               # the spring's upper bore and seat
    m -= box(IDLER_RECESS[0], h + 0.1, -h - 0.1, IDLER_RECESS[1], HEAD_DROP - IDLER_GAP, HEAD_DROP + 0.1)    # the tip idler's way (T-0408)
    return m + belt_clamp() + striker() + tube_guide()


def guide_room():
    """x0, x1, y0, y1, z0, z1 (head frame) of the box round the tube's guide."""
    r = TG_R + TG_WAY[0] / 2 + TG_WALL
    return 16.4, TG_C[0] + r, TG_FOOT[2], TG_C[1] + r, CAGE_TOP, TG_TOP


def guide_end():
    """(point, heading) where the clip takes the free tube, head frame: the near end of its slope, heading to the rear, already inward, and up."""
    a, f = math.radians(TG_CLIP[0]), math.radians(TG_SLOPE[0])
    hx, hy, back = -math.sin(a), math.cos(a), TG_SLOPE[1] * math.sin(f)
    return (TG_C[0] + TG_R * math.cos(a) - hx * back, TG_C[1] + TG_R * math.sin(a) - hy * back, TG_Z - TG_SLOPE[1] * (1 - math.cos(f))), \
        (hx * math.cos(f), hy * math.cos(f), math.sin(f))


def _clip_slope():
    """(walls, channel) of the clip's sloped end: side profiles in the upright plane along the turn's tangent, round the middle the tube bends about."""
    a, (wide, mouth, z_lip), q = math.radians(TG_CLIP[0]), TG_WAY, TG_SLOPE[1]
    f = math.radians(TG_SLOPE[0])
    back, z_end, lean = q * math.sin(f), TG_Z - q * (1 - math.cos(f)), math.tan(f)
    side = Plane(origin=(TG_C[0] + TG_R * math.cos(a), TG_C[1] + TG_R * math.sin(a), 0), x_dir=(-math.sin(a), math.cos(a), 0), z_dir=(math.cos(a), math.sin(a), 0))
    at = [0.05 - k * (back + 1.0) / 8 for k in range(9)]                                # from just inside the turn to before the end

    def over(off, x):                                                                   # the line `off` over the tube's middle
        return TG_Z - q + math.sqrt((q + off) ** 2 - min(x, 0.0) ** 2)

    def slab(pts, w):
        return extrude(side * Polygon(*pts, align=None), w / 2, both=True)
    floor = [(x, over(-S.TUBE_OD / 2, x)) for x in at]
    walls = slab([(0.02, CAGE_TOP), (0.02, TG_TOP), (-back - lean * (TG_TOP - z_end), TG_TOP), (-back + lean * 3.5, z_end - 3.5), (-back + lean * 3.5, CAGE_TOP)],
                 wide + 2 * TG_WALL)                                                    # its end is square to the tube: a link's joint begins 1 mm before it
    return walls, slab(floor + [(x, over(z_lip - TG_Z, x)) for x in at[::-1]], wide) + slab(floor + [(at[-1], TG_TOP + 1.0), (at[0], TG_TOP + 1.0)], mouth)


def tube_guide():
    """What holds the air tube on its way from the fitting onto the beam's flat (T-0558, T-0586): a foot beside the belt, a column behind it, and on top a clip,
    two walls round the tube's turn and the slope before it (T-0600), with lips over its middle. Prints standing on the plate's cage face, without supports."""
    (cx, cy), (x0, x1, y0, y1, z1), (wide, mouth, z_lip) = TG_C, TG_FOOT, TG_WAY
    here = lambda r, za, zb: cyl_z(cx, cy, r, za, zb)   # noqa: E731
    r_in, r_out = TG_R - wide / 2 - TG_WALL, TG_R + wide / 2 + TG_WALL
    a0, a1 = (math.radians(a) for a in TG_CLIP)
    ring = here(r_out, CAGE_TOP, TG_TOP) - here(r_in, CAGE_TOP - 1.0, TG_TOP + 1.0)
    wedge = extrude(Plane.XY.offset(CAGE_TOP) * Polygon((0, 0), (30 * math.cos(a0), 30 * math.sin(a0)), (30 * math.cos(a1), 30 * math.sin(a1)), align=None), TG_TOP - CAGE_TOP, dir=(0, 0, 1))
    clip = ring & (Pos(cx, cy, 0) * wedge)
    # beside the belt up to TG_OVER_BELT, then out over it at 45 degrees
    room = extrude(Plane.XZ * Polygon((x0, CAGE_TOP), (x0 + 20, CAGE_TOP), (x0 + 20, TG_TOP), (x0 - 5, TG_TOP), (x0 - 5, TG_OVER_BELT + 5), (x0, TG_OVER_BELT), align=None), 60.0, both=True)
    slope, way = _clip_slope()
    clip = (clip + slope) & room
    floor = TG_Z - S.TUBE_OD / 2
    clip -= here(TG_R + wide / 2, floor, z_lip) - here(TG_R - wide / 2, floor - 1.0, z_lip + 1.0)
    clip -= here(TG_R + mouth / 2, floor, TG_TOP + 1.0) - here(TG_R - mouth / 2, floor - 1.0, TG_TOP + 2.0)
    clip -= way
    g = box(CAGE_HALF - 0.5, x1, y0, y1, CAGE_TOP, HEAD_DROP) + box(x0, x1, y0, y1, HEAD_DROP - 0.01, z1)
    g += box(x0, x1, y1 - 0.1, cy + r_in * math.sin(a0) + 3.0, CAGE_TOP, z1)          # the foot goes on to the column
    return g + clip - box(*TG_HOLE, CAGE_TOP - 0.1, z1 + 0.1)


def striker():
    """What presses the reach's home switch (T-0417): the ramp pushes the lever's tip toward the tower as the head comes home, the flat holds it
    there. Low, so that it passes under the switch's case."""
    return extrude(Plane.XY.offset(STRIKER_Z[0] - 0.01) * Polygon(*STRIKER, align=None), STRIKER_Z[1] - STRIKER_Z[0] + 0.01, dir=(0, 0, 1))


def belt_clamp():
    """The lug that holds the belt's two cut ends on the inner strand (C9 item 3): a smooth jaw to the belt's back, a jaw with a groove for each
    of three teeth an end, and the post between the ends. The belt is pressed in from above."""
    z0, z1 = HEAD_DROP + CLAMP_FLOOR, HEAD_DROP + FLAT_Z - 0.5
    mid = sum(LUG_Y) / 2
    lug = box(*LUG_X, *LUG_Y, HEAD_DROP - 0.01, z1)
    for end in (-1, 1):
        y0, y1 = sorted((mid + end * POST_W / 2, mid + end * (LUG_Y[1] - mid + 0.1)))
        lug -= box(JAW_X, RIB_X, y0, y1, z0, z1 + 0.1)
        for t in TOOTH_Y:
            y, wide, deep = mid + end * t, (S.GT2_PITCH - RIB_W[0]) / 2, (S.GT2_PITCH - RIB_W[1]) / 2
            lug -= extrude(Plane.XY.offset(z0) * Polygon((RIB_X - 0.01, y - wide), (GROOVE_X, y - deep), (GROOVE_X, y + deep), (RIB_X - 0.01, y + wide), align=None),
                           z1 + 0.1 - z0, dir=(0, 0, 1))
    return lug


def clamp_check(m=None):
    """The clamp as drawn against C9 item 3, measured on the solid over the belt's whole height: raises if a rib, the post or the thin jaw is thinner.
    Returns (rib at its tip, rib at its root, rib's height, post, thin jaw) mm, the least of each."""
    m = m if m is not None else mount()
    z0, z1, mid, e = HEAD_DROP + CLAMP_FLOOR, HEAD_DROP + FLAT_Z - 0.5, sum(LUG_Y) / 2, 0.02

    def across_y(x, y0, y1):                                        # mm of print along y at x, the mean over the belt's height
        return _vol(m, box(x, x + e, y0, y1, z0, z1)) / e / (z1 - z0)

    def across_x(y, x0, x1):
        return _vol(m, box(x0, x1, y - e / 2, y + e / 2, z0, z1)) / e / (z1 - z0)
    ribs = [mid + end * (a + b) / 2 for end in (-1, 1) for a, b in zip(TOOTH_Y, TOOTH_Y[1:])]
    half = S.GT2_PITCH / 2
    tip = min(across_y(RIB_X, y - half, y + half) for y in ribs)
    root = min(across_y(GROOVE_X - e, y - half, y + half) for y in ribs)
    high = min(across_x(y, RIB_X - 0.5, GROOVE_X) for y in ribs)
    post = min(across_y(x, mid - 1.0, mid + 1.0) for x in (JAW_X, (JAW_X + RIB_X) / 2, RIB_X - e))
    jaw = min(across_x(mid + end * y, LUG_X[0] - 0.5, RIB_X - 0.1) for end in (-1, 1) for y in (1.0, 2.0, 4.0, 6.0, 6.9))
    got = (tip, root, high, post, jaw)
    for name, v, need in zip(("a rib's tip", "a rib's root", "a rib's height", "the post", "the thin jaw"), got,
                             (S.CL_RIB[0], S.CL_RIB[1], S.CL_X[2] - S.CL_X[1], S.CL_POST, S.CL_X[0] - S.CL_LUG_X[0])):
        assert v >= need - 0.03, f"belt clamp: {name} is {v:.2f} mm, C9 item 3 asks {need:.2f}"
    return tuple(round(v, 2) for v in got)


def peel_post(setback):
    """A P-004 insert as fitted in the -x leg: dome tip at z = setback, POST_OUT outside the leg's middle, peg up into the leg."""
    xc, xt, z_mid = -LEG_SPACING / 2, -POST_SPACING / 2, LEG_Z0 - POST_OUT
    assert z_mid >= setback + POST_TIP_R - 1e-9, f"no room for the slant between the leg's foot and a dome {setback:g} mm behind the lip"
    p = Pos(xt, 0, setback + POST_TIP_R) * Sphere(POST_TIP_R)
    p += cyl_z(xt, 0, POST_TIP_R, setback + POST_TIP_R, z_mid)
    p += loft([Pos(xt, 0, z_mid) * Circle(POST_TIP_R), Pos(xc, 0, LEG_Z0) * Circle(POST_TIP_R)], ruled=True)      # the slant
    p += box(xc - PEG / 2, xc + PEG / 2, -PEG / 2, PEG / 2, LEG_Z0 - 0.01, LEG_Z0 + PEG_L)
    return p


def both_posts(setback):
    """The pair as fitted: the same piece in both legs, turned half round, so that each tip stands outward."""
    p = peel_post(setback)
    return p + p.rotate(Axis.Z, 180)


def bought_parts(u=0.0):
    """The bought parts as solids in the head frame, plunger risen by u: what verify() checks the prints against."""
    cup = cyl_z(0, 0, CUP_D / 2, u, CUP_TOP + u) + cyl_z(0, 0, 2.5, CUP_TOP + u, CUP_H + u)
    r_hex = FIT_AF / math.sqrt(3)
    fitting = Pos(HUB_X[1], 0, PORT_Z + u) * Rot(0, 90, 0) * Cylinder(r_hex, FIT_ABOVE, align=(Align.CENTER, Align.CENTER, Align.MIN))
    fitting += cyl_x(HUB_X[1] + FIT_ABOVE - kq2.BUTTON_T, HUB_X[1] + FIT_ABOVE, 0.0, PORT_Z + u, FIT_BUTTON_R)     # nut and button as they sweep when turned
    sw = d2f.body()                                    # switch frame: x length, y depth (holes), z thickness (lever +z)
    # switch x -> world x, switch z -> world -y, switch y -> world z
    sw = Pos(*SW_C) * Rot(90, 0, 0) * sw
    heads = None
    for x, y in CAR_HOLES:
        hd = cyl_z(x, y, M2_HEAD_D / 2, CAR_SCREW_HEAD_Z, CAGE_TOP)
        heads = hd if heads is None else heads + hd
    return {"cup": cup, "fitting": fitting, "switch": sw, "carriage screw heads": heads}


def fitting_as_bought(u=0.0, turn=0.0):
    """The fitting's real shape (bought/kq2h04_m5a.py) in the hub's side, plunger risen by u, screwed home at `turn` degrees: where a hand-turned
    thread ends is not ours to choose."""
    at = Pos(HUB_X[1] + kq2h04_m5a.ABOVE / 2, 0, PORT_Z + u) * Rot(0, 90, 0) * Rot(0, 0, turn)
    return [at * solid for solid, _ in kq2h04_m5a.bodies().values()]


def cup_as_bought(u=0.0):
    """The cup's metal nipple (bought/fsga11.py), screwed home in the plunger risen by u."""
    return Pos(0, 0, CUP_TOP + u - fsga11.H - fsga11.Z0) * fsga11.nipple()


def carriage_face(up=1.0):
    """The reach carriage's underside, `up` mm of it: what the hub's top stops against."""
    return box(CAR_X[0], CAR_X[1], -CAR_L / 2, CAR_L / 2, HEAD_DROP, HEAD_DROP + up)


def stop_check(pl=None, face=None):
    """mm2 of the hub's top that meet the carriage's face at the hard stop. Raises unless it is met at TRAVEL, not before, round the cup's axis.
    `face`: what stands in the carriage's place (the pick rig's handle, rig_handle.py)."""
    pl, face, e = pl or plunger(), face or carriage_face(), 0.05
    assert _vol(Pos(0, 0, TRAVEL) * pl, face) < 1e-3, "the plunger meets the carriage before its full travel"
    area = _vol(Pos(0, 0, TRAVEL + e) * pl, face) / e
    assert area > 60.0, f"the hard stop is only {area:.0f} mm2"
    assert _vol(Pos(0, 0, TRAVEL + e) * pl, face & cyl_z(0, 0, 3.0, HEAD_DROP, HEAD_DROP + 1.0)) > 0.9 * e * math.pi * 9.0, "the stop does not stand over the cup"
    return area


def cage_nut_z(m):
    """(underside, top) of the nut on its pocket's floor in the plate."""
    z = HEAD_DROP - (M3_NUT_POCKET if m == 3 else M2_NUT_T + 0.2)
    return z, z + (M3_NUT_T if m == 3 else M2_NUT_T)


def cage_screws(length=CAGE_SCREW_L, seat=CAGE_SCREW_SEAT):
    """The three screws as solids where they sit, heads down, in the order of CAGE_SCREWS."""
    head = {3: (M3_HEAD_D, M3_HEAD_H), 2: (M2_HEAD_D, M2_HEAD_H)}
    return [cyl_z(x, y, head[m][0] / 2, seat[m] - head[m][1], seat[m]) + cyl_z(x, y, m / 2, seat[m], seat[m] + length[m]) for x, y, m in CAGE_SCREWS]


def cage_nuts():
    """The three nuts as solids on their pockets' floors, in the order of CAGE_SCREWS."""
    return [hexagon_z(x, y, (M3_NUT_AF - 0.1) if m == 3 else M2_NUT_AF, *cage_nut_z(m)) for x, y, m in CAGE_SCREWS]


def cage_screw_check(length=CAGE_SCREW_L, seat=CAGE_SCREW_SEAT):
    """T-0392: each cage screw goes right through its nut and no tip stands above b, where the tip idler passes. Returns
    {M: (mm past the nut's top, mm under b)}."""
    out = {}
    for m in sorted({m for _, _, m in CAGE_SCREWS}):
        tip, (n0, n1) = seat[m] + length[m], cage_nut_z(m)
        assert tip >= n1 - 1e-9, f"the cage's M{m} x {length[m]:g} ends at z {tip:.1f}, short of its nut's top (nut {n0:.1f} to {n1:.1f})"
        assert tip <= HEAD_DROP + 1e-9, f"the cage's M{m} x {length[m]:g} stands {tip - HEAD_DROP:.1f} mm above b, in the tip idler's way"
        out[m] = (round(tip - n1, 2), round(HEAD_DROP - tip, 2))
    return out


def _vol(a, b):
    try:
        return (a & b).volume
    except Exception:  # an empty intersection can come back as an empty compound
        return 0.0


def _min_z_within(solid, r, x=0.0, y=0.0):
    """Lowest z of `solid` inside the cylinder of radius r round the cup's axis (0 if nothing there)."""
    zone = cyl_z(x, y, r, -10.0, HEAD_DROP + 20.0)
    inter = solid & zone
    if not inter.solids() or inter.volume < 1e-6:
        return None
    return inter.bounding_box().min.Z


def scan_clearance(cg=None, mt=None, bin_mm=0.1):
    """Worst clearance (mm) between the head and the bin as the cup's lip is touched down on the lead-in of a pocket's
    wall, ICD-03 section 6 step 3, for each wall: along x or y, toward + or -, an interior wall (a pocket beyond, here
    full to its throat) or an end wall (the land goes on: the worst case for the walls beside the tower and the cap,
    and the front and rear walls of a bin). The lip's edge is put at every point of the lead-in from its foot to its
    top; the plunger and posts carry the lip, the cage and plate are TRIP lower. Negative: a part lands first.
    Profiles come from the meshes, each triangle taken at its lowest point across its whole width (conservative).
    It says which walls the job must leave alone. Where the job really goes, and what a try beside a lead-in meets, is
    _head_scan.py's question (T-0517)."""
    import pocket_study as PS
    cg, mt = cg or cage(), mt or mount()
    posts = both_posts(min(SETBACKS))                      # the lowest variant
    lip_r = CUP_LIP_D / 2
    n = int(2 * (HALF + 5) / bin_mm)
    out = {}
    for axis in ("x", "y"):
        for sign in (1, -1):
            prof = [math.inf] * n
            for solid, drop in ((plunger(), 0.0), (posts, 0.0), (cg, TRIP), (mt, TRIP)):
                verts, tris = solid.tessellate(0.05, 0.3)
                for tri in tris:
                    ts = [sign * (verts[i].X if axis == "x" else verts[i].Y) for i in tri]
                    z = min(verts[i].Z for i in tri) - drop
                    i0, i1 = int((min(ts) + HALF + 5) / bin_mm), int((max(ts) + HALF + 5) / bin_mm)
                    for i in range(max(i0, 0), min(i1, n - 1) + 1):
                        prof[i] = min(prof[i], z)
            half = (PS.POCKET_W if axis == "x" else PS.POCKET_L) / 2
            land = PS.LAND_X if axis == "x" else PS.LAND_Y
            full = -(PS.LEAD_H + PS.STACK_MARGIN)                  # a full neighbour's top, from the wall top
            for interior in (True, False):
                def ground(p):                                     # height of the bin at p from the pocket's centre, wall top 0
                    if p < half:
                        return -math.inf                           # the pocket being calibrated is empty
                    if p < half + PS.LEAD_IN:
                        return -(half + PS.LEAD_IN - p) * PS.LEAD_H / PS.LEAD_IN
                    if not interior or p < half + PS.LEAD_IN + land:
                        return 0.0
                    if p < half + 2 * PS.LEAD_IN + land:
                        return -(p - half - PS.LEAD_IN - land) * PS.LEAD_H / PS.LEAD_IN
                    return full
                worst = math.inf
                for k in range(26):
                    edge = half + PS.LEAD_IN * k / 25               # the lip's edge on the lead-in, foot to top
                    lip = ground(edge - 1e-9) if k else -PS.LEAD_H
                    axis_at = edge - lip_r
                    for i, z in enumerate(prof):
                        t0 = -HALF - 5 + i * bin_mm
                        if z == math.inf or t0 + bin_mm <= lip_r:
                            continue
                        g = max(ground(axis_at + t0), ground(axis_at + t0 + bin_mm))
                        worst = min(worst, lip + z - g)
                out[f"{axis}, {'interior' if interior else 'end'} wall, toward {'+' if sign > 0 else '-'}"] = worst
    return out


# --- the head from below, for calibration touches (T-0517; every place of the job: _head_scan.py) ---------------
SCAN_CELL = 0.2            # mm, the grid the head is looked at from below on; half of it moves no worst figure by over 0.2, and only up (finding T-0517)
RIG_OUT_X = 40.0           # mm: how far a test pocket's long side may reach from the pocket's middle, wall and land (P-005, rig_pocket.py;
                           # B-002 step 11b): 41.2 is where a post would meet it, less a millimetre for taping it down (rig_reach())


def underside(parts, cell=SCAN_CELL):
    """The head seen from below: a grid over its 40 x 40 mm (and 2 mm round it) of the lowest z of `parts`, (solid, lowered by)
    pairs, in the MOTION frame, whose y runs against this file's (ICD-01 section 1). inf where nothing is. Each triangle of the
    mesh is halved until it is no longer than a cell and then taken at its lowest point: never too high, by at most a cell's slope."""
    import numpy as np
    lo = -(HALF + 2.0)
    n = round(-2 * lo / cell)
    out = np.full((n, n), np.inf)
    for solid, drop in parts:
        verts, tris = solid.tessellate(0.05, 0.3)
        t = np.array([(v.X, -v.Y, v.Z - drop) for v in verts])[np.array(tris)]
        while len(t):
            side = np.linalg.norm(t[:, [1, 2, 0], :2] - t[:, :, :2], axis=2)
            done = side.max(axis=1) <= cell
            d = t[done]
            ij = np.clip(np.floor((np.stack([d[:, :, :2].min(axis=1), d[:, :, :2].max(axis=1)]) - lo) / cell).astype(int), 0, n - 1)
            z = d[:, :, 2].min(axis=1)
            for a in (0, 1):
                for b in (0, 1):
                    np.minimum.at(out, (ij[a, :, 0], ij[b, :, 1]), z)
            t, side = t[~done], side[~done]
            if not len(t):
                break
            k, row = side.argmax(axis=1), np.arange(len(t))          # halve the longest side
            p, q, r = t[row, k], t[row, (k + 1) % 3], t[row, (k + 2) % 3]
            m = (p + q) / 2
            t = np.concatenate([np.stack([p, m, r], 1), np.stack([m, q, r], 1)])
    return out


def rig_reach(lip_down, lip_from_wall=0.0, margin=0.0, cell=SCAN_CELL):
    """mm from a single test pocket's middle to where its long side must end so that the outer post and leg pass outside it, the cup
    offset toward that side: the lip `lip_down` mm under the wall top and `lip_from_wall` mm short of the slope's foot. A pocket on
    the rig has no neighbour to drop into, so its own wall and land are what the post could meet."""
    import numpy as np
    import pocket_study as PS
    low = underside([(plunger(), 0.0), (both_posts(min(SETBACKS)), 0.0)], cell).min(axis=1)     # the lowest point at each x
    x = -(HALF + 2.0) + cell * np.arange(len(low))
    meets = x[(x > CUP_LIP_D / 2) & (low < lip_down + margin)]
    return PS.POCKET_W / 2 - lip_from_wall - CUP_LIP_D / 2 + float(meets.min())


def verify():
    """Every check of T-0060's acceptance criteria. Returns the figures; raises AssertionError on the first failure."""
    out = {}
    # 1. B-002's ranges, and the forces they add up to with the drawn plunger
    assert 4.0 <= TRAVEL <= 6.0 and 0.5 <= TRIP <= 1.5 and 0.2 <= PRELOAD_N <= 0.4
    assert all(1.0 <= s <= 3.0 for s in SETBACKS) and 24.0 <= POST_SPACING <= 40.0 and 2.0 <= POST_TIP_R <= 4.0
    pl = plunger()
    post_g = max(peel_post(s).volume for s in SETBACKS) / 1000 * PLA_G_CM3
    plunger_g = pl.volume / 1000 * PLA_G_CM3 + 2 * post_g + CUP_G + FIT_G
    plunger_n = plunger_g * 9.81e-3
    ramp_n = SWITCH_N * math.tan(math.radians(RAMP_DEG) + math.atan(MU_RAMP))
    at_trip = plunger_n + PRELOAD_N + s016.RATE * TRIP + ramp_n
    at_full = plunger_n + PRELOAD_N + s016.RATE * TRAVEL + ramp_n
    out.update(plunger_g=round(plunger_g, 1), lever_push_through_ramp_n=round(ramp_n, 2),
               push_at_trip_n=round(at_trip, 2), push_at_full_travel_n=round(at_full, 2))
    assert 0.3 <= at_trip <= 0.8, f"push at the trip {at_trip:.2f} N is outside B-002's 0.3 to 0.8 N"
    assert at_full <= 1.5, f"push at full travel {at_full:.2f} N is over B-002's 1.5 N"
    # 2. the spring runs in bores: the plunger's tube below, the plate's bore above; fitted length gives the preload
    assert s016.HOLE <= SPRING_BORE <= s016.HOLE + 0.5
    assert abs((SPRING_SEAT_TOP - (TUBE_Z0 + TUBE_FLOOR)) - SPRING_FITTED) < 1e-9
    assert abs((s016.FREE - SPRING_FITTED) * s016.RATE - PRELOAD_N) < 1e-9
    assert SPRING_FITTED - TRAVEL > s016.SOLID + 1.0, "the spring goes solid before the hard stop"
    in_bores = (HUB_BASE_Z[1] - (TUBE_Z0 + TUBE_FLOOR)) + (SPRING_SEAT_TOP - CAGE_TOP)
    out.update(spring_fitted_mm=round(SPRING_FITTED, 2), spring_at_full_travel_mm=round(SPRING_FITTED - TRAVEL, 2),
               spring_unguided_at_rest_mm=round(SPRING_FITTED - in_bores, 2))
    assert SPRING_FITTED - in_bores <= 8.0, "too much of the spring runs free of a bore"
    sx, sy = SPRING_XY
    assert sx + SPRING_BORE / 2 + SEAT_BOSS[1] <= CAR_X[0] - 0.5, "the seat boss stands under the carriage"
    assert SEAT_BOSS[0] <= HEAD_DROP + FLAT_Z - 0.5, "the seat boss reaches the flat"
    # 3. the switch is worked from a side ramp, never end-on: at rest not tripped, tripped at TRIP, never far past it
    tip = lambda u: SW_TIP_REST - ramp_push(u)                      # noqa: E731  lever tip above the switch's datum
    assert d2f.OP < tip(0.0) <= d2f.FP_MAX, "the lever must rest between its free and operating positions"
    assert abs(tip(TRIP) - d2f.OP) < 0.02, f"trip at {TRIP} mm: tip {tip(TRIP):.2f} against OP {d2f.OP}"
    over = d2f.OP - min(tip(u / 10) for u in range(int(TRAVEL * 10) + 1))
    assert 0.0 < over <= d2f.OT_MIN, f"lever pushed {over:.2f} mm past the trip; the sheet guarantees {d2f.OT_MIN}"
    assert ramp_push(TRAVEL) == ramp_push(RAMP_U) and RAMP_U < TRAVEL, "no flat after the ramp"
    assert RAMP_DEG <= 40.0, "a steeper ramp drives the lever hard sideways"
    assert abs(HUB_FACE_Y - lever_tip_y(SW_TIP_REST)) < 1e-9
    assert FIN_X[0] <= SW_C[0] + d2f.LEVER_L - d2f.LENGTH / 2 + d2f.HINGE_IN - 1.0 <= FIN_X[1] + 1.0, "the ramp is not under the lever's tip"
    out.update(lever_past_trip_mm=round(over, 2), ramp_deg=RAMP_DEG)
    # 4. nothing collides: plunger and posts at rest, at the trip and at full travel against cage and plate; bought parts
    cg, mt = cage(), mount()
    posts = both_posts(SETBACKS[1])
    for u in (0.0, TRIP, TRAVEL):
        pu = plunger(u) + Pos(0, 0, u) * posts
        bp = bought_parts(u)
        for name, other in (("cage", cg), ("plate", mt)):
            v = _vol(pu, other)
            assert v < 1e-3, f"plunger at u = {u} meets the {name}: {v:.3f} mm3"
            for b in ("cup", "fitting", "switch", "carriage screw heads"):
                v = _vol(bp[b], other)
                assert v < 1e-3, f"the {b} at u = {u} meets the {name}: {v:.3f} mm3"
        for b in ("switch", "carriage screw heads"):
            v = _vol(bp[b], pu)
            assert v < 1e-3, f"the {b} meets the plunger at u = {u}: {v:.3f} mm3"
        v = _vol(bp["fitting"], pu)
        assert v < 1e-3, f"the fitting meets the plunger at u = {u}: {v:.3f} mm3"
    v = _vol(cg, mt)
    assert v < 1e-3, f"cage and plate overlap: {v:.3f} mm3"
    #    the stops: the hub rests on the lip; at TRAVEL its top meets the carriage's face, the cup's shoulder still under the lip (T-0557)
    assert abs(HUB_BASE_Z[0] - LIP_Z[1]) < 1e-9 and CUP_TOP + TRAVEL <= LIP_Z[0] - 0.5
    out["hard_stop_on_the_carriage_mm2"] = round(stop_check(pl))
    # 5. inside the envelope at rest and at full travel; the plate's parts above b stand in the band beside the carriage
    for u in (0.0, TRAVEL):
        bp = bought_parts(u)
        for name, sol in (("plunger", plunger(u)), ("cage", cg), ("cup", bp["cup"]), ("fitting", bp["fitting"]), ("switch", bp["switch"])):
            bb = sol.bounding_box()
            assert bb.min.X >= -HALF - 1e-6 and bb.max.X <= HALF + 1e-6 and bb.min.Y >= -HALF - 1e-6 and bb.max.Y <= HALF + 1e-6, \
                f"{name} at u = {u} leaves the head's 40 x 40 mm envelope: {bb}"
            assert bb.min.Z >= -1e-6 and bb.max.Z <= HEAD_DROP + 1e-6, f"{name} at u = {u} is outside lip..b: z {bb.min.Z:.2f} to {bb.max.Z:.2f}"
    mb = mt.bounding_box()
    gb = guide_room()                                     # the tube's guide alone stands outside the 40 x 40, in a box _head_tube.py holds to the machine
    assert mb.min.X >= -HALF - 1e-6 and mb.min.Y >= -HALF - 1e-6 and mb.max.X <= gb[1] + 1e-6 and mb.max.Y <= gb[3] + 1e-6 and mb.max.Z <= gb[5] + 1e-6
    out_there = mt - box(-HALF, HALF, -HALF, HALF, CAGE_TOP - 1.0, HEAD_DROP + FLAT_Z - 0.5)
    assert _vol(out_there, box(*gb)) > out_there.volume - 1e-3, "the plate reaches the flat, or leaves the head's 40 x 40 mm beside the tube's guide"
    above_b = mt & box(-HALF, HALF, -HALF, HALF, HEAD_DROP + 1e-3, HEAD_DROP + BAND)
    under_carriage = above_b & box(CAR_X[0] - 0.5, CAR_X[1] + 0.5, -CAR_L / 2, CAR_L / 2, HEAD_DROP, HEAD_DROP + BAND)
    assert under_carriage.volume < 1e-6 if under_carriage.solids() else True, "something on the plate stands in the carriage's place"
    out["clamp_rib_tip_root_height_post_and_thin_jaw_mm"] = clamp_check(mt)
    assert JAW_X <= STRAND_X - BELT_T / 2 and RIB_X < STRAND_X + BELT_T / 2 <= GROOVE_X, "the clamp misses the strand"
    assert mt.is_valid and len(mt.solids()) == 1, "the plate with its clamp is not one solid"
    # the cup switch's two wires leave to the rear, side by side, and go round to the tube's guide and up through it (T-0408, T-0558)
    pair = bought_parts()["switch"], cg, mt
    for k, bx in enumerate(PAIR_WAY):
        assert all(_vol(box(*bx), other) < 1e-3 for other in pair), f"the cup switch's wires have no room on leg {k + 1} of their way"
        assert min(b - a for a, b in zip(bx[::2], bx[1::2])) >= WIRE_D, f"leg {k + 1} is narrower than a wire"
    assert PAIR_WAY[0][1] - PAIR_WAY[0][0] >= 2 * WIRE_D + 0.6 and PAIR_WAY[0][2] >= CAR_L / 2 + 0.3, "the wires come out under the carriage, or not side by side"
    assert TG_FOOT[0] - (S.x_out + BELT_T / 2) >= 0.5, "the tube's guide stands in the belt's way"
    lug_front = CUP_Y_FRONT + LUG_Y[0] - S.BEAM_BACK                      # the flat right back
    assert lug_front >= TIP_IDLER[1] + IDLER_R + S.GAP, "the clamp meets the tip idler at the front of travel"
    out["clamp_behind_tip_idler_mm"] = round(lug_front - TIP_IDLER[1] - IDLER_R, 2)
    fit_top = PORT_Z + max(FIT_AF / math.sqrt(3), FIT_BUTTON_R) + TRAVEL
    assert fit_top <= HEAD_DROP, f"the fitting rises to z {fit_top:.2f}, above b"
    out["fitting_top_at_full_travel_below_b_mm"] = round(HEAD_DROP - fit_top, 2)
    # 6. ICD-03 section 6. Its words: at the trip nothing within 14 mm of the axis lower than 5 mm above the lip. The
    #    land a calibration touch reaches over is a strip along the wall, so radius alone does not protect a part on a
    #    diagonal; the stricter test here: nothing on the head but the cup and the posts lower than 5 mm above the lip
    #    anywhere (the cage and plate are TRIP lower against the lip at the trip). Then the scan itself, wall by wall.
    lows = {"plunger": pl.bounding_box().min.Z, "cage": cg.bounding_box().min.Z - TRIP, "plate": mt.bounding_box().min.Z - TRIP}
    for k, v in lows.items():
        assert v >= RULE_Z - 1e-6, f"{k}: {v:.2f} mm above the lip at the trip (ICD-03 section 6 needs {RULE_Z})"
    within = _min_z_within(pl, RULE_R)
    assert within is None or within >= RULE_Z - 1e-6
    out["lowest_point_at_trip_but_cup_and_posts_mm"] = round(min(lows.values()), 2)
    for sv in SETBACKS:                                          # the posts: on the x axis, inside the lip's radius across y
        bb = peel_post(sv).bounding_box()
        assert abs(bb.min.Y + bb.max.Y) < 1e-6 and bb.max.Y <= CUP_LIP_D / 2, "a post reaches past the lip across y"
        assert abs(bb.min.Z - sv) < 1e-6, f"post tip at {bb.min.Z:.3f}, not {sv}"
        assert bb.min.X >= -HALF - 1e-6, f"a post stands {-bb.min.X - HALF:.2f} mm outside the head's envelope"
        assert len(peel_post(sv).solids()) == 1 and peel_post(sv).is_valid
        assert abs(bb.min.X + POST_SPACING / 2 + POST_TIP_R) < 1e-6, "the tip is not POST_SPACING / 2 from the cup's axis"
    scan = scan_clearance(cg, mt)
    out["calibration_scan_worst_clearance_mm"] = {k: round(v, 2) for k, v in scan.items()}
    for k, v in scan.items():
        blocked = k.startswith("x, end wall")                    # the posts' own axis, beside the tower and the cap
        assert (v < 0) == blocked, f"calibration scan {k}: {v:.2f} mm; the finding says it is {'blocked' if blocked else 'clear'}"
    #    (every place the job really goes, and what is beside the lead-ins: _head_scan.py, run by cad/tests/test_head_scan.py)
    #    B-002 step 11b: on the rig's single pocket a post must come down outside its long wall, or it reads the land for the slope
    out["rig_pocket_may_reach_from_its_middle_mm"] = round(rig_reach(4.34), 2)          # the lip on the slope's foot, the furthest in it can stand on it
    assert out["rig_pocket_may_reach_from_its_middle_mm"] >= RIG_OUT_X + 1.0, "RIG_OUT_X: a post meets the test pocket's wall before the lip meets its slope"
    # 7. mass against section_check.py's HEAD_DRAWN_KG, the one source of the drawn head's mass every as-drawn row uses
    #    (ADR-0016 Amendment 3 C7 item 6, T-0248): this drawing must not weigh more than it, a gram for rounding
    printed_g = sum(x.volume for x in (pl, cg, mt)) / 1000 * PLA_G_CM3 + 2 * post_g
    head_g = printed_g + CUP_G + FIT_G + HARDWARE_G
    out.update(head_g_printed_solid=round(printed_g, 1), head_g_with_bought=round(head_g, 1))
    assert head_g <= S.HEAD_DRAWN_KG * 1000 + 1.0, f"the drawn head is {head_g:.1f} g, over section_check.py's HEAD_DRAWN_KG and a gram"
    # 8. the carriage screws (T-0202): they bite in the carriage's thread and stop short of its end, from the catalogue
    into = CAR_SCREW_L - (HEAD_DROP - CAGE_TOP)
    assert 1.5 <= into <= mgn7.CAR_THREAD_L - 0.3, f"an M2 x {CAR_SCREW_L:g} goes {into:.2f} mm into the carriage's {mgn7.CAR_THREAD_L} of thread"
    assert all(abs(abs(x - RAIL_X) - mgn7.CAR_B / 2) < 1e-9 and abs(abs(y) - mgn7.CAR_C / 2) < 1e-9 for x, y in CAR_HOLES)
    # 8b. the cage's three screws (T-0392): long enough, not too long, and clear of everything drawn; each head on its seat
    out["cage_screw_past_nut_and_under_b_mm"] = cage_screw_check()
    swept, bp = _plunger_clearance(), bought_parts()
    for (x, y, m), sc in zip(CAGE_SCREWS, cage_screws()):
        for name, other in (("cage", cg), ("plate", mt), ("plunger's sweep", swept), ("switch", bp["switch"]), ("carriage screw heads", bp["carriage screw heads"])):
            v = _vol(sc, other)
            assert v < 1e-3, f"the cage's M{m} at ({x:g}, {y:g}) meets the {name}: {v:.3f} mm3"
        assert _vol(Pos(0, 0, 0.05) * sc, cg) > 0.2, f"the cage's M{m} at ({x:g}, {y:g}) has no seat under its head"
        assert sc.bounding_box().min.Z >= LIP_Z[0], f"the cage's M{m} head at ({x:g}, {y:g}) hangs below the lip"
    # 9. the plate prints on its wide face: turned over (as exported until T-0312) it stands on the clamp's 48 mm2
    out.update(mount_on_the_bed_mm2=round(mount_bed_check(PIECES["pick_head_mount"]())))
    out.update(carriage_screw_into_thread_mm=round(into, 2), carriage_thread_left_mm=round(mgn7.CAR_THREAD_L - into, 2))
    return out


# --- in the wall frame, and to print --------------------------------------------------------------------------------
def in_place(x, cup_y, b, setback=SETBACKS[1]):
    """{"pick_head", "pick_head_plunger", "pick_head_mount", "peel_post_left", "peel_post_right"}: each solid in the
    wall frame with the cup's axis at (x, cup_y) and the head's top at z = b, plunger at rest. The head frame's +y
    (toward the lift plate) is the wall frame's +y."""
    to = Pos(x, cup_y, b - HEAD_DROP)
    post, post_right = peel_post(setback), peel_post(setback).rotate(Axis.Z, 180)
    return {"pick_head": to * cage(), "pick_head_plunger": to * plunger(), "pick_head_mount": to * mount(),
            "peel_post_left": to * post, "peel_post_right": to * post_right}


def _on_bed(s):
    bb = s.bounding_box()
    return Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * s


def mount_bed_check(printed):
    """mm2 of the mount plate that lie on the bed, as printed; raises unless its wide face is the one that is down."""
    facing = sum(f.area for f in printed.faces() if f.geom_type == GeomType.PLANE and f.normal_at().Z < -1 + 1e-6)
    down = sum(f.area for f in printed.faces() if f.geom_type == GeomType.PLANE and f.normal_at().Z < -1 + 1e-6 and f.center().Z < 1e-3)
    assert down > 0.9 * facing, f"pick_head_mount stands on {down:.0f} mm2 with {facing - down:.0f} mm2 facing down in the air"
    return down


PIECES = {
    "pick_head": lambda: _on_bed(cage()),                                       # lip down
    "pick_head_plunger": lambda: _on_bed(plunger()),                            # tube and legs down, hub up
    "pick_head_mount": lambda: _on_bed(mount()),                                # cage face down, spring seat and belt clamp up
    "peel_post_2": lambda: _on_bed(peel_post(2.0).rotate(Axis.X, 180)),        # peg down, dome up
    "peel_post_2_5": lambda: _on_bed(peel_post(2.5).rotate(Axis.X, 180)),
    "peel_post_3": lambda: _on_bed(peel_post(3.0).rotate(Axis.X, 180)),
}
_VERIFIED = {}


def piece(name):
    if not _VERIFIED:
        _VERIFIED.update(verify())
    return PIECES[name]()


def build():
    return piece("pick_head")


if __name__ == "__main__":
    for k, v in verify().items():
        print(f"{k}: {v}")
    for name in PIECES:
        s = PIECES[name]()
        bb = s.bounding_box().size
        print(f"{name}: {bb.X:.1f} x {bb.Y:.1f} x {bb.Z:.1f} mm, {s.volume:.0f} mm3, {len(s.solids())} solid(s)")
