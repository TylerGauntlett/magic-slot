"""The printed shell of the machine (ADR-0015, mechanics ADR-0016; T-0065, T-0067).

Pieces: storage bin, input/output bin, tray, back cover, lid, base, pane, joint clip, rail keeper, reed clip, and a
segment (lower and top), lid and base each for the lift tower (left end) and the end cap (right end); the assembly prop.
The five lids and three back covers lift off, held by magnet pairs (ADR-0018, T-0124): `cover_magnets()`.
`build()` here returns the storage bin. The other pieces are built by the functions below and exposed to
`cad/build.py` by one-line files beside this one (`bin_*.py`), so every piece is in the lock file and under the
250 mm check. Run `python3 cad/parts/bin_shell.py` for the numbers the findings quote and for the assembly checks;
`wall_assembly()` places every piece of the 3 x 2 wall.

Frame used by every function (the pieces are modelled where they sit on one bin, then turned to print):

    x  across the bin front, 0 at its left edge, W = 216
    y  front to back: -SHELL is the front face, 0 the front of the pocket block, D = 194 its back,
       D .. Y_BACK = 241 the service corridor (47 mm clear), then the back cover to 244 (the bin frame of ICD-01,
       with the 3 mm front wall in front of its zero)
    z  up, 0 at the bin's underside, H = 100 the next level (ADR-0016; was 90)

What the geometry says that ADR-0015 did not (see lanes/cad/findings/T-0065.md):

  * The mast sweeps the whole corridor, in x and in z. Anything joining a bin to "its" rear wall would have to
    cross that sweep, so a one-piece bin cannot carry its rear wall. The rear wall is a separate back panel, held
    by the base below, the lid above and the panels beside it. The bin body ends at y = D.
  * A tray that slides out a full pocket depth leaves nothing in its own pocket. It hangs on two runners that
    reach back into tunnels inside the side walls of the pocket behind it.

What ADR-0016 changes, and what it costs (see lanes/cad/findings/T-0067.md):

  * The beam is fixed and travels the whole wall just under each level's ceiling, so nothing may stand above the
    pocket walls behind y = BEAM_TIP_Y, in any bin, at any x. The side walls of T-0065 are gone.
  * That removes what carried the level above. All that is left outside the sweep is the front 16 mm, so each bin
    has a hollow front lintel there, and the bin above stands on it as a shelf, held down by three wedge clips
    pushed in from the front. `shelf_sag()` estimates how far its back edge hangs. Unproven until printed.
  * Tower and cap segments are U-shaped shells that close the ends; the base is open along the back for the
    track; saddles in the bases carry the track rail, and the top rail's tower end drops into a socket in the top tower
    segment (ADR-0016 Amendment 2). Both rails are cut per column (ADR-0027): the top rail's seams hang on the joint
    frames' ribs (T-0252), and the cap carries neither.
"""
import math
import sys
from pathlib import Path

from build123d import Align, Axis, Box, Cone, Plane, Polygon, Pos, Rectangle, SlotOverall, extrude, loft

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parents[1] / "simulation" / "twin"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import params as P          # noqa: E402  simulation/twin/params.py: the twin's numbers, the common source
import pocket_study as PS   # noqa: E402  cad/parts/pocket_study.py: the pocket and its mouth (T-0057)
import twin as T            # noqa: E402  simulation/twin/twin.py: pocket ids and positions
import _rack                # noqa: E402  cad/parts/_rack.py: the track rack in every bin base (ADR-0027, T-0167)
import _xhome               # noqa: E402  cad/parts/_xhome.py: the X home switch's stem and the stop post in the tower's base (T-0379)

_SECTION = _HERE.parents[1] / "lanes" / "mech" / "section_check.py"


def _d2f():
    """cad/bought/d2f.py. cad/ goes on the END of sys.path: put first, its build.py would shadow demo/build.py for callers
    that import both (simulation/blueprint/collide.py)."""
    if str(_HERE.parent) not in sys.path:
        sys.path.append(str(_HERE.parent))
    from bought import d2f
    return d2f


def _vslot():
    """cad/bought/vslot2020.py, the bought rail's real section (its V is wider at the face than the slot drawn here)."""
    _d2f()                                          # puts cad/ on the path
    from bought import vslot2020
    return vslot2020


def section():
    """lanes/mech/section_check.py, loaded once per process and kept in sys.modules: part 14 places the tray's lip, its magnet
    seats, the seated switch and its nose (T-0165, T-0182); part 13 the reach (retriever_envelope.py reads it here too).
    It prints and checks on import: kept quiet, its verdict kept (it raises if any row fails)."""
    mod = sys.modules.get("mech_section_check")
    if mod is None:
        import contextlib
        import importlib.util
        import io
        spec = importlib.util.spec_from_file_location("mech_section_check", _SECTION)
        mod = importlib.util.module_from_spec(spec)
        with contextlib.redirect_stdout(io.StringIO()):
            try:
                spec.loader.exec_module(mod)
            except SystemExit as exc:
                raise AssertionError(f"lanes/mech/section_check.py does not pass: {exc}") from None
        sys.modules["mech_section_check"] = mod
    return mod

# --- taken from the twin and the pocket study (change them there, not here) ----------------------------------
NX, NY = P.POCKET_COLS_PER_BLOCK, P.POCKET_ROWS_PER_BLOCK   # 3 x 2 pockets per bin [assumed] ADR-0003
PX, PY, H = P.PITCH_X_MM, P.PITCH_Y_MM, P.PITCH_Z_MM       # 72 x 97 x 100 mm pitch [assumed] ADR-0003, level pitch ADR-0016
W, D = NX * PX, NY * PY                                    # 216 x 194 mm pocket block [derived]
CORRIDOR = P.ENCLOSURE_CORRIDOR_MM                         # 50 mm [assumed] ADR-0015, kept by ADR-0016; includes the back panel
TOWER = P.ENCLOSURE_TOWER_MM                               # 120 mm lift tower [assumed] ADR-0016
CAP = _rack.S.CAP_W_0027                                   # 82 mm end cap [assumed design value] ADR-0027 Amendments 1 and 2,
                              # ICD-01 section 6, read from section_check.py. The twin's ENCLOSURE_ENDCAP_MM is still ADR-0016's 50:
                              # its change is proposed to sim (T-0191);
                              # cad/tests/test_end_cap.py holds this against ICD-01's figure
CARD_GAP, CARD_T = P.CARD_CLEARANCE_MM, P.CARD_THICKNESS_MM  # 2.0 mm under a travelling card [assumed]; 0.305 mm card [verified, params.py]
SHELL = P.ENCLOSURE_SHELL_MM                               # 3 mm front wall, back panel, lid, base walls [assumed]
BASE_H = P.ENCLOSURE_BASE_MM                               # 70 mm base module [assumed] ADR-0015
EJECT = P.TRAY_EJECT_MM                                    # 97 mm tray travel [assumed] ADR-0015 addendum 2
WALL_H = PS.HEIGHT                                         # 40.81 mm pocket wall top [derived] finding T-0057
FLOOR = PS.FLOOR                                           # 3.0 mm pocket floor [assumed] ADR-0003
POCKET_W, POCKET_L = PS.POCKET_W, PS.POCKET_L              # 64.9 x 90.3 mm inside a pocket [derived] T-0057
PILE_H = PS.STACK_H                                        # 30.48 mm: 100 cards [derived] T-0057
FRONT_ROW_Y = P.FRONT_POCKET_Y_MM                          # 48.5 mm: pocket centre from the block's edge [assumed]

# --- chosen here; all [assumed] until the A1 prints them (B-003 and the fit coupon proposed in the finding) ----
SIDE_T = PS.LAND_X / 2        # 1.05 mm: the half land T-0057 leaves at a bin's side; thinnest wall anywhere [derived]
FIT = 0.2                     # mm clearance per side between a tongue and its groove [assumed]; finding T-0013 range
TONGUE_H, GROOVE_EXTRA = 1.6, 0.3   # mm tongue height; grooves are this much deeper, so pieces sit on their faces
PANEL_TONGUE_W = 1.0          # mm tongue on any 3 mm wall (leaves 0.8 mm groove cheeks)
PANEL_TONGUE_X = ((20.0, 90.0), (126.0, 196.0))  # mm two tongue lengths along a back panel's top edge
FRONT_TONGUE_X = ((60.0, 84.0), (132.0, 156.0))  # mm tongues on a bin's front wall top, over the two pocket lands

# The beam's sweep (ADR-0016) and the front lintel that stays outside it
HEAD_HALF = 20.0              # mm the head carriage may reach in front of the cup centre [assumed]; T-0060 draws the head
BEAM_TIP_Y = FRONT_ROW_Y - (P.TRAVEL_Y_BEAM_MM - PY) / 2 - HEAD_HALF   # 18.5: nothing of the beam or head comes further forward [derived]
PLACE_ERR = 0.75              # mm placing budget [assumed] ADR-0003
LINTEL_Y = 16.0               # mm depth of the lintel behind the front wall: 2.5 mm short of the beam tip
LINTEL_SKIN, LINTEL_TOP = 1.6, 4.0   # mm lintel walls; its top plate is thicker for the clip slots
LINTEL_WEB = 2.0              # mm webs across the lintel at its ends and over the pocket lands
LAND_WEB_T = 3.0              # mm web on each land between front pockets, wall top up into the lintel [assumed] ADR-0016 Amendment 1
WEB_STIFFENING_USED = 5.5     # how much stiffer the webs make the neck, as ADR-0016 Amendment 1 relies on (cad's rough figure, T-0067)
E_PLA = 3000.0                # MPa [assumed] textbook short-term modulus of PLA; creep roughly halves it over months
PLA_G_CM3 = 1.24              # [assumed] PLA density
CARD_G = 1.814                # g per card [verified: https://mtg.wiki/page/Card, 2026-12-01] via ADR-0003

# Wedge clip: a bow-tie key pushed in from the front across the joint between a lintel and the bin above
CLIP_X = (36.0, 108.0, 180.0) # mm one per pocket column
CLIP_Y1 = 2.4                 # mm how far back the slots go: leaves 0.95 mm to the pocket behind
CLIP_HALF = FLOOR             # mm slot depth each side of the joint: the whole floor of the bin above
CLIP_WAIST, CLIP_END = 3.0, 6.0   # mm bow-tie width at the joint and at its ends, at the front face
CLIP_TAPER = 1.0              # mm narrower at the back of the slot: 5.3 degrees per flank, self-locking at friction 0.3 [assumed]
CLIP_RECESS = 1.0             # mm the clip sits behind the front face when nominal; a wedge seats +/- 1 mm per 0.1 mm of print error

# Bought 2020 rails (ADR-0016): track rail in the base, top guide under the lid. Slot sizes are NOT verified.
RAIL = 20.0                   # mm section [verified by name, ADR-0003]
RAIL_SLOT, RAIL_LIP = 6.0, 1.8   # mm slot opening (6.0 +0.3) [verified: https://www.aluxprofile.com/aluminium-slot-profile-2020-v-slot/a3663?m=4257, 2026-12-05, via T-0077]; lips [assumed], on no page
TRACK_Y = 165.0               # mm track rail centre [assumed] ADR-0016 "near Y 165"
TRACK_Z0 = 39.0               # mm rail underside above the base's underside [assumed]: rail top 11 mm under the bins for plate and spacers; T-0068 sets it
TROUGH_Y0 = TRACK_Y - 37.0    # 128: front edge of the open trough; cart on wheels is 63.1 wide (section_check.py) plus 5.4 each side
SEAT_RIB_W, SEAT_RIB_H = RAIL_SLOT - 2 * FIT, 1.5   # mm rib that enters a rail's slot and locates it
PRONG_L = 8.0                 # mm length of a base saddle's snap legs along the rail
SADDLE_X = (54.0, 162.0)      # mm two saddles per base (ADR-0016)
SADDLE_L, SADDLE_W = 20.0, 24.0   # mm saddle pedestal
# Both rails are cut per column (ADR-0027 section 2; the track rail by T-0187, the top rail by T-0252): the starter's
# piece runs from the stop in the tower to the right face of its second column, each add-on's is its column's 216 mm.
# The top rail's tower end drops into a socket in the top tower segment (ADR-0016 Amendment 2, B3 and B5, drawn by
# T-0147): open above, a ledge, a snap, and the stop that is the datum along the wall. Every other support of the top
# rail is a joint frame's rib (T-0252): the cap carries no rail and no socket (ADR-0027 section 3, ICD-01 section 6).
END_SEAT_L = 40.0             # mm the tower socket along the wall, from the tower's inner wall face (B3); was a 20 mm seat (T-0121)
END_SEAT_Z0 = 2.0             # mm a socket's ledge keeps above the top of the screw and the umbilical (z = 176): [derived] retriever_envelope.py
RAIL_END_GAP = _rack.S.rail_x0 + TOWER - SHELL   # 6.0 mm from both rails' tower end to the tower's inner wall: the datum.
                              # Derived from mech's rail datum, x -111 (section_check.py part 12, ADR-0027 section 2's table),
                              # not typed here (T-0252)
SOCKET_WALL = 2.0             # mm ledge under the rail, web in front of it, pad behind it (B3)
SOCKET_Y_PLAY = 0.5           # mm the tower socket's web and pad stand off the rail, each side [assumed] (T-0252). The joint frames
                              # locate the top rail across (their tabs, through their ribs); the socket only carries it and stops
                              # it along the wall, so the two cannot fight. 0.5 covers the frame printing 0.23 % short or long
                              # over its 214.6 mm from tab to rib. Behind the rail the pad screw below takes this play out (T-0328);
                              # in front it stays: the guide force never points that way (section_check.py part 11)
# The pad screw (T-0328): one M2 x 5 socket head screw (F-007) driven from behind through the tower's back wall and the rear
# pad, turned in until its tip touches the rail, wherever the frames hold it. The follower's push is backward, so from then
# on the rail's tower end is backed from the start. Set once, after the rail is on its stop and before the lids go on.
PAD_SCREW_X = SHELL + RAIL_END_GAP + END_SEAT_L / 2   # 29.0 from the tower's outer face, X_bin -91: where section_check.py's
                              # `span_starter` starts, between the two screws of the lift's stop in the front web
PAD_SCREW_UP = 3.4            # mm its axis over the rail's underside: the middle of the flat land under the rear slot's V, 1.8 over
                              # the lip the follower pushes on (z 181.6), so the push hardly rolls the rail
PAD_SCREW_D, PAD_SCREW_L = 2.0, 5.0   # mm; it cuts its thread in a TAP_M2 hole
PAD_HEAD = (3.8, 2.0)         # mm head across and high [assumed: DIN 912 M2]
PAD_BORE = (4.6, 1.0)         # mm the head's counterbore in the back wall, across and deep: with 5 mm of screw the tip then reaches
                              # 0.5 mm past the most forward rail before the head is home, and the head stays inside the posts'
                              # line. An M3 x 8 would stand 2.9 mm out behind it, over the 254 mm the machine is deep
PAD_SET = 0.1                 # mm the tip may stand off the rail once set, or push it forward [assumed]: set on a strip of paper about
                              # 0.1 thick, then a quarter turn (0.1 mm) with the paper out
STOP_T = {"tower": RAIL_END_GAP}   # mm the stop block at the tower end: the rail is pushed against it (the datum)
BOW_FROM_STOP = (3.0, 31.0)   # mm where along the tower socket the snap's two strips are free, measured from the stop's face (T-0333; B5 had
                              # a snap at 10 to 30). The strips' end blocks reach BOW_END past it each way, inside the socket's 34
GUSSET = 16.0                 # mm the tower socket's printing gusset: 45 degrees under the front web, from the outer wall. It ends
                              # 16 mm in, well short of where the lift screw passes (x 23 mm in, z up to 174.5) with the mast in the well
END_STOP_H = 10.0             # mm a track-rail stop stands above the rail's underside: up to z = -21, half the rail (B5)
PROP_L, PROP_FOOT, PROP_WEB = 100.0, 30.0, 6.0   # mm assembly prop: length along the wall, foot depth, web thickness [assumed]
PROP_GAP = 0.2                # mm the prop stands short of the bin above, so it can be pulled out once the clips are in

# Magnetic covers (ADR-0018, Tyler's override O-1; drawn by T-0124). The five lid plates and three back covers lift off;
# magnet pairs retain them, grooves, the lid's rib and lip, and the rail's back face locate them, gravity seats them.
LID_T = 5.0                   # mm every lid plate. Was SHELL: a 3 mm plate cannot hold a 3 mm magnet from its hidden face, and
                              # sagged 1.5 mm per kg at its centre against 1.9 mm of room [derived, ADR-0018 review]. See lid_sag()
MAG_D, MAG_T = 6.0, 3.0       # mm disc magnet, N48, S-041 proposed [verified: https://www.apexmagnets.com/magnets/6mm-x-3mm-disc-neodymium-magnets, 2026-12-05]
SEAT_D, SEAT_T = 6.1, 3.1     # mm blind hole a magnet is glued into [assumed fit, B-003]; it sits 0.1 mm below the face
COVER_TOP_GAP = 1.0           # mm a back cover's top stands below the lid: the rail drops 0.2 to 0.35 onto its seats and sags, and the
                              # lid lies on the rail, so the lid must never land on a cover (review of #123, item 1)
COVER_SEAM = 0.2              # mm a back cover stands back from each edge of its column: a 0.4 mm slit between two covers
LIP_T, LIP_H = 1.0, 3.5       # mm the lip under a lid's rear edge, between the rail and the covers' heads: overlaps them by 2.5 mm
LIP_Y0 = 239.7                # mm its front face: 0.7 behind the rail's back face; its back face is 0.3 in front of the covers
BOSS_PROUD = 2.0              # mm a back cover's magnet boss stands in front of its inner face: it bears on the rail's back face
BOSS_W, BOSS_H = 10.0, 9.0    # mm boss across and up; centred on the rail's rear slot
BACK_MAG_X = (36.0, W - 36.0) # mm along a back cover: within 40 mm of its upper corners (ADR-0018)
LID_MAG_X = (22.0, W - 22.0)  # mm along a lid plate, over the rail's top slot, clear of the rail ribs at 44..64 and 152..172
KEEPER = (12.0, 10.6, 3.5)    # mm printed keeper that holds a magnet inside a rail slot: along the slot, across it, deep. The
                              # slot under its 1.8 mm lips is 11 wide for 1.6 mm, then narrows at 45 degrees to a floor 5.5 mm
                              # from the face (cad/bought/vslot2020.py, lip and cavity [assumed]); the keeper follows it 0.1 inside
KEEPER_CLEAR = 0.1            # mm between a keeper's magnet face and the slot lips it bears on when the pair pulls
END_MAG = (SHELL + 4.5, (200.0, 211.0))   # mm (x from the outer wall, y) of a tower or cap lid's two magnets: in front of the socket's
                              # corner, the only place above the retriever in an end module (z >= 178, y 194 to 219)
END_BOSS = (9.0, (195.0, 216.0), 0.8)     # mm boss on the outer wall under them: width, y span, how far below the wall top
                              # (0.1 + 0.8 + 0.1 = a 1.0 mm gap: closer, a tower lid would need over 15 N to lift, lanes/cad/magnet_pull.py)

WINDOW_W, WINDOW_HT, WINDOW_Z = W - 44, 30.0, 26.0  # mm stadium window, as demo/template.html draws it
PANE_T = 1.5                  # mm clear pane (printed, clear PETG), set in a rebate from outside and glued to its ledge (T-0612)
SLOT_EDGE = 1.5               # mm ledge of the rebate left all round behind the pane
SLOT_W, SLOT_Z = 40.0, (14.0, 36.0)   # mm one view slot per front pocket behind the pane; top stays under the lead-in

TRAY_GAP = 0.2                # mm under the tray
TRAY_FLOOR = 1.6              # mm tray floor: the pile sits this much (plus the gap) above a normal pocket floor
TRAY_SIDE = 0.3               # mm clearance, tray to bay, per side
RUN_W, RUN_H = 1.2, 6.0       # mm runner section at its outer edge
RUN_SKIN = 0.9                # mm wall left between a runner tunnel and the pocket beside it (two lines: 0.84)
RUN_TOP = 0.4                 # mm clearance above a runner
TAIL = 60.0                   # mm the runners reach behind the tray: what still holds it when it is fully out
TRAY_WALL = 2.0               # mm tray rear wall
TRAY_BLOCK_GAP = 0.2          # mm tray front block and rear wall to the pocket walls, per side
GUIDE_GAP = 0.2               # mm the tray's low side guides stand back from the pocket wall line
FACE_TOP = WALL_H + 0.3       # mm top of the tray face. The rear push tab of T-0065 is gone: ADR-0016 releases a latch
                              # instead of pushing, and a card travels 2 mm above the walls, where the tab stood
HEAD_D = 20.0                 # mm column the pick head needs down to the cards: 13 mm cup (ADR-0002) plus margin

# The base joint (ADR-0027 section 3, drawn by T-0187). Every base face that meets another base carries the same joint:
# the left-hand base's face ("male") has two tapered pins, a snap latch and one contact half; the right-hand base's face
# ("female") has the two sockets, the latch's window and the other contact half. All of it on the side walls in front
# of the trough (y < 128), inside the 12 mm reserve lanes/mech/base_layout.py keeps along every joint wall, and clear of
# the side port (y 40 to 100, z 40 to 60), the floor wire notches (y 30 to 40, z up to 9) and the loop's notch (y 85 to
# 128, its top rising at 45 degrees from z 21: T-0311). The bow-tie keys of T-0067 are gone: they dropped in from above, so they needed the bins off.
PIN_YZ = ((22.0, 45.0), (106.0, 50.0))   # mm (y, z) of the two pins in a base [assumed design value]: as far apart as the
                              # side port (to y 100) and the loop notch's 45 degree top allow, so the pair also squares the
                              # faces. The rear pin was at (112, 45), over air once the notch prints bare (T-0311); its top
                              # stays under 55 mm, where B-006's strap bears
PIN_D0, PIN_D1, PIN_L = 6.0, 4.0, 6.0    # mm pin root and tip diameters, length past the face: 9.5 degrees a side [assumed]
PIN_FIT = 0.2                 # mm per side in the socket [assumed]; finding T-0013 range, B-003 measures
PIN_BOSS, PIN_BOSS_T = 12.0, 4.0   # mm square boss behind a pin or socket, and how far it stands in from the wall
LATCH_Y, LATCH_Z = (2.0, 4.0), (30.0, 42.0)   # mm the latch arm across (it flexes in y) and in height [assumed]
LATCH_BARB = 1.8              # mm the barb stands out of the arm toward the front: what it hooks behind the wall [assumed]
LATCH_FLAT, LATCH_RAMP = 1.5, 1.5   # mm along x: the barb's full-height catch, then its lead-in ramp
LATCH_HOLE_D = 2.5            # mm release hole through the front wall, in front of the barb: a 2 mm hex key pushes it back
CONTACT_YZ = (67.0, 24.0)     # mm centre of the contact half's seat on a joint face (y, z), below the side port; at y 67 its
                              # frame (to y 83.9) keeps out of the loop's notch (y 85 up, z to 20) (T-0202)
# One half of an Adafruit 5467 (6 pins at 2.2 mm), read off the maker's two drawings (T-0202; fetched through CI, the
# session could not reach them): https://cdn-shop.adafruit.com/product-files/5467/magcon+2.2mm+M_v2.jpg (plug, MG0622F)
# and https://cdn-shop.adafruit.com/product-files/5467/magcon+2.2mm+F_v2.jpg (socket, MG0n22M), linked from
# https://www.adafruit.com/product/5467. Racetracks, length along y: flange n x 2.2 + 16.2 by 8.00 (plug), n x 2.2 + 15.7
# by 7.50 (socket); nose n x 2.2 + 14.2 by 6.00, n x 2.2 + 13.7 by 5.50 [verified: those drawings, 2026-12-11].
# Flange thickness and how far the nose stands in front of it are read from the side views' unlabelled chains
# (plug 1.00 and 2.20, socket 1.20 and 1.00) [assumed: our reading of the side views]; behind the flange [assumed] the
# body is the nose's size. Pull above 500 g and 80 g a pin at 1.0 mm [verified: same drawings].
CONTACT_HALF = {   # (flange y, flange z, flange thickness, nose y, nose z, nose in front of the flange) mm
    "plug":   (6 * 2.2 + 16.2, 8.00, 1.00, 6 * 2.2 + 14.2, 6.00, 2.20),   # on the male face (the left-hand base's right face)
    "socket": (6 * 2.2 + 15.7, 7.50, 1.20, 6 * 2.2 + 13.7, 5.50, 1.00),   # on the female face, its pins sprung
}
CONTACT_FIT = 0.2             # mm per side
CONTACT_DEPTH = 7.0           # mm from the face: the wall and a 4 mm frame round the half; open behind for its wires
# How the half is held: pushed in from the face, nose out and flush with the face, its flange on a step at the nose's
# length plus the flange's thickness. The step takes the six pins' springs (6 x 80 g, about 4.7 N, always on while the
# faces are closed), which push each half into its base. Pulling the bases apart pulls each half out with the magnets'
# 500 g: a drop of CA glue on the flange's back holds that [assumed]; B-006 can try it dry first.
SEAM_SADDLE_L = 20.0          # mm the seam saddle under the right-hand end of a base's rail piece
SEAM_TONGUE = 12.0            # mm how far the seam saddle and its wedge rib project past the base's right face (ADR-0027)
WEDGE_TOP = 3.0               # mm the wedge rib's top width; its foot is the slot opening, so the lips sit on its flanks
WEDGE_H = 1.5                 # mm its height above the saddle, under the lips' 1.8
LEAF_Y = (155.6, 158.4)       # mm the leaf, under the rail's front lip, clear of the wedge rib (slot at 162 to 168)
LEAF_L, LEAF_T, LEAF_RISE = 10.5, 1.2, 1.5   # mm its length back from the face, thickness, and how far its tip stands
                              # above the saddle (on the rail's end face) [assumed]: it folds into its recess under a rail
LEAF_RECESS = 1.6             # mm the recess under it, deeper than the leaf, so a rail lying over it bears on the saddle
PORT = (40.0, 100.0, 40.0, 60.0)   # mm y0, y1, z0, z1 of the cable port in a base's side, in front of the trough

# --- derived ------------------------------------------------------------------------------------------------
RUN_IN = POCKET_W / 2 + RUN_SKIN + TRAY_SIDE      # runner inner face from the pocket centre: 33.65
RUN_OUT = RUN_IN + RUN_W                          # 34.85
BAY_HALF = RUN_OUT + TRAY_SIDE                    # 35.15: half width of a tray bay and of its opening
BAY_SKIN = PX / 2 - BAY_HALF                      # 0.85: wall left at the bin's side; twice this between two bays
BAY_REAR = FRONT_ROW_Y + POCKET_L / 2 + TRAY_WALL + TRAY_SIDE   # 95.95: how far back a bay is cut
TRAY_Z0 = FLOOR + TRAY_GAP                        # 3.2 underside of a tray
TRAY_DATUM = TRAY_Z0 + TRAY_FLOOR                 # 4.8 where the bottom card lies on a tray
RUN_Z1 = TRAY_Z0 + RUN_H                          # 9.2 runner top at its outer edge
CHAMFER_Z = RUN_Z1 + RUN_TOP - TRAY_SIDE          # height at which the bay's 45 degree ceiling meets the bay wall
TUNNEL_Z1 = RUN_Z1 + RUN_W + RUN_TOP              # tunnel ceiling: clears the runner's sloped top
Y_BACK = D + CORRIDOR - SHELL                     # 241: inner face of the back panel; outside depth is SHELL + 244 = 247
GUIDE_Y = Y_BACK - 2.0 - RAIL / 2                 # 229: top guide rail centre, over the mast (ADR-0016: 219 to 239)
MOUTH_Y = FRONT_ROW_Y - POCKET_L / 2 - PS.LEAD_IN # 0.85: front edge of a front pocket's mouth
NECK_TOP = WALL_H + 2 * CARD_GAP + CARD_T         # 45.1: underside of the lintel; a travelling card's top is 2 mm lower
CARD_Y_MIN = FRONT_ROW_Y - PS.CARD_L / 2 - PS.CLEARANCE - PLACE_ERR   # 2.6: furthest forward a held card's edge can be
OUTSIDE = (TOWER + P.BLOCKS_WIDE * W + CAP, SHELL + D + CORRIDOR, BASE_H + P.BLOCKS_HIGH * H + LID_T)   # 818 x 247 x 275
NZ = P.BLOCKS_HIGH
COVER_TOP = NZ * H - COVER_TOP_GAP                # 199: top of a back cover
RAIL_ZC = NZ * H - RAIL / 2                       # 190: the top guide rail's centre, and its rear slot's
RAIL_BACK = GUIDE_Y + RAIL / 2                    # 239: the rail's back face
POCKET_X = [PX / 2 + i * PX for i in range(NX)]   # pocket centres across a bin
POCKET_Y = [FRONT_ROW_Y + j * PY for j in range(NY)]   # front row first

# How each cover comes off (ADR-0018, Tyler's O-1), stated once: poses from where it sits, in order, each (tilt_deg,
# lift_mm, back_mm). A pose turns the cover back about COVER_HINGE by tilt_deg (its head toward +y), then moves it lift_mm
# up and back_mm toward the back (`cover_moved()`). verify() section 3b checks every pose of every cover with all other
# pieces in place; cad/assembly.py writes them into the manifest as the cover's `comes_off`, and the blueprint plays them
# (T-0152). A lid lifts straight up and clear of the wall. A back cover's top is pulled back until its head is 26 mm out
# (7.5 degrees), then it is lifted off the base's tongues and carried away backward.
COVER_HINGE = (Y_BACK + SHELL, 0.0)               # (y, z) of the line along x a back cover tilts about: the outer edge of its foot
LID_OFF = ((0.0, 0.5, 0.0), (0.0, 2.0, 0.0), (0.0, 5.0, 0.0), (0.0, 40.0, 0.0), (0.0, 120.0, 0.0))
BACK_OFF = ((1.0, 0.0, 0.0), (2.5, 0.0, 0.0), (5.0, 0.0, 0.0), (7.5, 0.0, 0.0),
            (7.5, TONGUE_H + GROOVE_EXTRA + 0.5, 0.0), (7.5, TONGUE_H + GROOVE_EXTRA + 0.5, 40.0),
            (7.5, TONGUE_H + GROOVE_EXTRA + 0.5, 120.0))
COVER_OFF = {"lid": LID_OFF, "lid_first": LID_OFF, "tower_lid": LID_OFF, "cap_lid": LID_OFF,
             "back": BACK_OFF, "back_first": BACK_OFF}   # by piece name in wall_assembly()

# The joint frame (ADR-0027 section 2 and Amendment 1, drawn by T-0251): one at every bin column's right edge, centred on
# the seam, the last one against the cap. An L printed flat: a strut in the lids' plane from the bin fronts to the rail,
# a post in the back covers' plane standing on the two bases' rear walls, 3 mm proud of the covers. The lids and back
# covers of a column lie between two frames (the starter's first column between the tower and a frame), so a column is
# added without replacing a cover (O-5). The strut takes the mast's backward push in tension to the top bins' fronts
# through a tab at each end: down through a slot in the lintel's top plate, bearing on the slot's rear face.
FRAME_HALF = 10.0             # mm half the frame's width along the wall [assumed] ADR-0027 ("about 20 mm wide")
FRAME_Y0 = -2.0               # mm the strut's front end: 1 mm behind the bins' face, so the L is 249 long (ADR-0027 Amendment 1)
POST_T = 6.0                  # mm the post's depth: y 241 to 247, 3 mm proud of the back covers (ADR-0027 Amendment 1)
FRAME_Y1 = Y_BACK + POST_T    # 247
SLOT_X = (2.0, FRAME_HALF + COVER_SEAM)   # mm the hook's slot through a bin's lintel top plate, in from each end of the bin:
                              # 2 to 10.2, all under the strut (the lid starts at 10.2); the lintel's end web is 0 to 1.05
SLOT_Y = (LINTEL_Y - LINTEL_SKIN - 4.0, LINTEL_Y - LINTEL_SKIN)   # 10.4 to 14.4: its rear face is the hollow's rear wall
TAB_FIT, TAB_T, TAB_DOWN = 0.2, 3.0, 6.0   # mm the tab's play at the slot's inner end, its thickness along y, how far it
                              # reaches down from the strut: through the 4 mm plate and 2 mm down the lintel's rear wall
                              # [assumed]. Flush with the frame's face at its outer end; its inner edge slopes at 45 degrees,
                              # so the frame prints flat without support under either tab
# The frame is two pieces (ADR-0027 Amendment 4, T-0332): the post with the rib and the snap (`bin_frame`) stays on the wall and
# holds the rail; the strut in front of it (`bin_strut`) lifts out while the next column's bins go in, and drops back. They
# lap in the strut's own thickness, one profile across the whole width, so both print flat without support: the strut's
# tongue lies on the plate, a ridge under it stands in a groove across the plate. The mast's push pulls the groove's front
# face back against the ridge: no play backward. Two screws clamp the lap, because the rail hangs 12 mm in front of the
# post: a loose joint would be a hinge there, and the post would lean forward until the tabs' 1 mm of room is used up
# (section_check.py, block "T-0332"). z from the strut's underside. All [assumed design value].
JOINT_Y = 200.0               # mm the front end of the piece that stays: 6 mm behind the bins (y 194) coming down in front of it
JOINT_LAP = (JOINT_Y, 216.6)  # mm the plate's thinned part; the rail starts at 219
JOINT_Z = 3.0                 # mm the lap's plane: 3 of plate below, 2 of tongue above
JOINT_GROOVE = (208.0, 2.2)   # mm the groove's front face, and its floor's z: 0.7 left over the loop's channel
JOINT_RIDGE = (3.2, 0.7)      # mm the ridge along y, and how deep it stands in the 0.8 mm groove
JOINT_BACK = 0.0              # mm from the groove's front face to the ridge's: no play backward, the way the mast pushes
JOINT_FIT = 0.2               # mm room behind the ridge, behind the tongue and in front of the plate, so the strut drops in
JOINT_SCREWS = ((-6.0, 204.0), (6.0, 204.0))   # (x, y) of two M2 x 5 (F-007) from above: heads on the tongue, tips level with z 0
JOINT_SCREW_L, JOINT_HOLE = 5.0, 2.4           # mm; their holes through the tongue. They cut their thread in the plate (TAP_M2)
# The frame's snap (T-0332): two legs in the top rail's slot, rooted high in the strut's thickness (a pocket round them) so
# that they are long enough to bend. A leg goes inward by SNAP_REACH - RAIL_SLOT / 2 to pass the slot's lips.
PLA_YIELD_STRAIN = 2.9        # % printed flat, bent in the layers' plane [verified: https://cdn.shopify.com/s/files/1/1745/6181/files/PRUSA_PLA_TechSheet_ENG.pdf,
                              # 2026-12-22, Prusament PLA; the page's table extracts badly, so a tentative reading]
SNAP_STRAIN_MAX = 0.6 * PLA_YIELD_STRAIN   # 1.74 %: 60 % of yield, the snap-fit guide's figure for repeated use; 70 % for one use
                              # [verified: https://fab.cba.mit.edu/classes/S62.12/people/vernelle.noel/Plastic_Snap_fit_design.pdf, 2026-12-22]
SNAP_T = 0.9                  # mm a leg's thickness: two lines of a 0.4 nozzle
SNAP_ROOT = 4.0               # mm its root above the rail's top face, in the 5 mm strut
SNAP_SHELF = RAIL_LIP + 0.2   # 2.0: the barb's flat shelf below the rail's top face, 0.2 under the lips
SNAP_REACH = 3.4              # mm the barb's half width: 0.4 a side past a 6.0 slot's lips, 0.25 past a 6.3 slot's
SNAP_X = (-3.0, 5.0)          # mm the shelf along the rail, from the seam: under the lips of both rail ends
SNAP_ROOM = 0.4               # mm clear round the legs along x
# The snaps under a rail (T-0333): the same legs as the frame's, each shaped by the room under its seat.
PLA_YIELD_STRAIN_UP = 1.9     # % bent across the layers, as legs that print standing are: the lowest of the same sheet's three directions
                              # [verified: the sheet above, 2026-12-26; as tentative a reading as the 2.9]
SNAP_STRAIN_MAX_UP = 0.6 * PLA_YIELD_STRAIN_UP   # 1.14 %
SEAT_SHELF = RAIL_LIP + 0.5   # 2.3: the barbs' flat shelf above the rail's underside. They print hanging 0.8 to 1 mm out, so 0.5 of
                              # room, not the frame's 0.2: a sagging shelf must not hold the rail up off its seat [assumed]
SEAT_TIP = SEAT_SHELF + 2.2   # 4.5: the legs' top, in a slot 6.1 deep
# A base's saddle: two standing legs, rooted SADDLE_ROOT down in the 36 mm pedestal, in a pocket.
SADDLE_ROOT = 10.0            # mm [assumed design value]
SADDLE_LEG_T = 1.2            # mm three lines of a 0.4 nozzle: a leg 14.5 tall and 0.9 thick would whip while it prints [assumed]
SADDLE_REACH = 3.6            # mm the barb's half width, as before T-0333: 0.6 a side past a 6.0 slot's lips, 0.45 past a 6.3 slot's
SADDLE_ROOM = (0.5, 0.6)      # mm the pocket is clear of the legs, along the rail and across it
# The tower socket: its ledge is 2 mm thick with the umbilical under it, so a standing leg could be 4 mm long at most (over 3 %).
# Its two legs lie along the slot instead: strips held at both ends, free over a pocket between, a barb at mid length, bent sideways.
BOW_T = 0.9                   # mm a strip's thickness, bent in the layers' plane
BOW_OUT = 2.4                 # mm its outer face from the slot's middle: the rail may stand SOCKET_Y_PLAY off and still miss it
BOW_REACH = 3.4               # mm the barb's half width, the frame's: 0.4 a side past a 6.0 slot's lips
BOW_BARB_L = 3.0              # mm the barb along the strip
BOW_END = 2.0                 # mm the block that joins the two strips at each end
BOW_POCKET = (1.0, 0.4)       # mm the pocket under the strips: deep (1 mm of the ledge is left; the strips print as bridges and may
                              # sag into it), and how far past their outer faces it goes (the rail lies from 3.0 out)
COVER_X = (FRAME_HALF + COVER_SEAM, W - FRAME_HALF - COVER_SEAM)   # 10.2 to 205.8: a lid or back cover between two frames
FIRST_X0 = {"lid": 0.0, "back": COVER_SEAM}   # the starter's first column has no frame at the tower: its covers start here

# The cover loop's sensors (ADR-0018, ICD-02 section 6; placed by T-0178 and T-0275 in lanes/elec/scripts/cover_sensor.py,
# drawn by T-0270). Every cover has a reed (Littelfuse 59010, S-042) on the fixed side and its own sensing magnet (S-041)
# in the cover. The names below are the ones cover_sensor.py uses: `cad/tests/test_cover_sensors.py` holds the two equal,
# so the script can read them from here (proposed to elec). Wall frame; x0 = W * column.
REED_D, REED_L = 3.0, 9.0     # mm the 59010's body [verified: ICD-02 section 6, Littelfuse 59010 datasheet rev. 02/08/19]
REED_FIT = 0.1                # mm round the reed in its seat, each side [assumed] (B-003's fits)
REED_SEAT_W = REED_D + 2 * REED_FIT     # 3.2: a seat's width and the reed's channel across it
REED_SEAT_L = REED_L + 4 * REED_FIT     # 9.4: 0.2 at each end of the body
REED_TOP_BELOW = 0.2          # mm the reed's top under the face its cover lands on (cover_sensor.py)
REED_SEAT_DEEP = REED_TOP_BELOW + REED_D   # 3.2: a seat open at the top, the reed lying in it, glued
LID_REED_X = W - 40.0         # 176: a bin lid's reed, along x, in the top of the top bin's lintel (cover_sensor.py)
LID_REED_Y = 8.0              # behind the clip slots (y < 2.4), 0.8 mm in front of the frame's hook slot (y 10.4) [derived]
MAG_OFFSET = 3.0              # mm a lid's sensing magnet sits along the reed from the reed's centre, toward x + (T-0275)
LID_SENSE_X = LID_REED_X + MAG_OFFSET   # 179: the bin lid's sensing magnet (ICD-02 section 6, T-0275)
LID_SENSE_REC = 0.9           # mm a lid's sensing magnet's face above the lid's underside (T-0275)
LID_SENSE_DEEP = LID_SENSE_REC + MAG_T  # 3.9: its blind seat, 1.1 mm of the 5 mm lid left over it
BACK_REED_X = W / 2           # 108: a back cover's reed, in the top rail's rear slot, half way between the keepers
BACK_REED_DEPTH = RAIL_LIP + 0.1 + REED_D / 2   # 3.4: its axis behind the rail's back face, the reed up under the lips
BACK_MAG_OFFSET = REED_L / 2  # 4.5: a back cover's sensing magnet over the reed's end (T-0178; T-0275 kept it)
BACK_SENSE_X = BACK_REED_X + BACK_MAG_OFFSET    # 112.5: a third boss on the back cover holds it, 3.1 mm seat like the pairs'
# The back reed's holder (T-0308): a clip pushed into the rail's rear slot from behind, reed and all, with the back cover
# off. Its body is a tunnel round the reed; two pairs of arms run on along the slot from its ends, each with a barb that
# springs out under a lip and an ear that stands out of the slot to be pinched. x from the reed's centre; depths from the
# rail's back face. Slot 6.0 to 6.3 wide and 5.5 deep [verified: cad/bought/vslot2020.py, two makers' pages, T-0077]; its lips
# and cavity [assumed] there. Every size below is a design value [assumed] until a print is tried in a bar.
RH_DEEP = 5.4                 # mm how deep it stands in the slot: 0.1 off the 5.5 mm floor, which stops it going in
RH_HALF = 2.75                # mm half its width in the slot's 6.0 mm mouth: 0.25 a side
RH_TOP = 0.3                  # mm its face stands behind the rail's back face, under the cover's sensing boss
RH_ARM_T = 1.0                # mm an arm's thickness; 3.5 mm is left between two arms: the reed goes in there, its two leads come out
RH_END_T = 1.2                # mm wall behind the reed's closed end
RH_BARB = 0.6                 # mm a barb reaches under its lip, and so what an arm bends going in: 0.45 in a 6.3 mm slot
RH_BARB_L = 4.5               # mm a barb along the slot, at the arm's end
RH_PROUD = 1.5                # mm the ears and the ridge stand out of the slot: 0.5 short of the back cover's inner face
RH_BOSS_GAP = 0.5             # mm from the cover's sensing boss to the ridge on its left and the ears on its right: the boss keeps
                              # the holder at its place along the slot, so the reed is never more than this off its magnet
RH_LEAD = 1.0                 # mm 45 degree lead-in on those edges: a holder set up to 1.5 mm off is pushed right by the cover
RH_X = (-(REED_SEAT_L / 2 + RH_END_T), REED_SEAT_L / 2)   # -5.9 to 4.7: the body
RH_BOSS = (BACK_MAG_OFFSET - BOSS_W / 2, BACK_MAG_OFFSET + BOSS_W / 2)   # -0.5 to 9.5: where the cover's sensing boss stands
RH_ENDS = (-18.0, 17.0)       # mm the arms' ends: about 10 mm from an arm's root to its barb, both sides
END_REED_IN = 8.5             # mm an end lid's reed centre from the end module's outer face, in a corner boss (cover_sensor.py)
END_REED_Y = 4.5              # mm its y: in a boss behind the front wall, y 0 to 9; the beam never comes forward of 18.5
END_REED_BOSS = (2 * END_REED_Y, END_REED_IN + REED_SEAT_L / 2 + 1.0, 12.0)   # 9 deep, to x 14.2, 12 tall at the wall
# The loop's wire channels (ICD-02 section 6 "Channels", T-0272): as wide as the wires sharing a run lying side by side.
WIRE_D = 1.2                  # mm the 28 AWG loop wire over its insulation [verified: https://www.pololu.com/product/2610, 2026-12-11, S-077]
WIRE_CLEAR = 0.6              # mm added to a channel's width [assumed] (print tolerance; ICD-02)
CH_DEEP = 1.5                 # mm every channel's depth (ICD-02)
CH_WIRES = {"lintel": 2, "strut": 2, "post": 3, "end": 2, "base": 2}   # wires drawn for; the test reads cable_runs.py's counts. No
                              # run carries more than two (T-0289): the post is drawn for three, and stays so
CH_W = {k: n * WIRE_D + WIRE_CLEAR for k, n in CH_WIRES.items()}       # 3.0, the post's 4.2
# In a bin's base (T-0309): a groove in the floor's top and a channel up the rear wall's inner face, for the plug's lead.
BASE_CH_X = W - 6.0           # 210: their middle; between the deck (to x 201) and the side wall (from 213), under the plug's pocket (ICD-02)
BASE_CH_Y0 = 82.0             # mm the groove's front end: the lead's sleeved joints lie on the floor in front of it (ICD-02, T-0400)
# The plug's pocket in the post's foot (ICD-02 section 6 "The plug's room", T-0362; drawn by T-0309). x from the seam, z from the foot.
PLUG_POCKET = (8.0, 4.0, 55.0)   # mm wide, deep, tall: x -10 to -2, y 241 to 245 [assumed: B-006 step 3.12 measures the joined plug]
POST_SKIN = POST_T - PLUG_POCKET[1]   # 2: what is left of the post behind the pocket, y 245 to 247
PLUG_SOLE = 3.0               # mm of foot left under the pocket: without it the post would stand on the left-hand base with a few mm2
PLUG_NOTCH_FOOT = (4.0, 2.0)  # mm wide, deep: the lead's way up through the sole, open to the front; 0.5 a side and in depth over the base's channel
PLUG_LIP = (1.2, 3.0)         # mm the lip on the pocket's left edge: along x, and its front face behind y 241 (the back cover's inner side is 244)
PLUG_BARS = ((7.5, 12.5), (28.0, 33.0), (48.0, 53.0))   # mm from the foot: three bars across the pocket's front, fixed at the right and free at
                              # the left; the plug goes in between the first two (15.5 for about 12), its lead behind all three
PLUG_BAR_T = 1.2              # mm a bar's thickness, y 241 to 242.2: nothing stands in front of y 241 (the mast passes at 239)

# The Z home line and the lift's stop in the tower (ADR-0020, ADR-0016 Amendment 4 D4, T-0198, T-0228; drawn by T-0253).
# The lift's home switch rides on the beam root with its lever's tip A at Y_bin 179.85; at travel height the lever rides,
# pressed, whatever is above it (the next level's bin floors, or the lids, frames and the tower lid at the top). Every
# x-facing underside edge across the strip it rides (Y_bin 178.8 to 181) is led in at 45 degrees: 1.0 mm where the lever
# comes from a neighbouring bin, lid or strut, 2.5 mm on the two edges at the tower's seam (T-0460), 4.7 mm (its free rise and the ceiling's worst) under
# the first column's left edge, where it comes out of the open well. Across position 7's floorless pocket a strip of floor stays, the bridge, so
# the lever has a ceiling there and HOME's first raise trips in time (ADR-0020 Amendment 1; T-0465).
# `_zhome_line.py` walks the lever along the line and holds all of it. In the well, at the top, the lever meets the stop:
# a tab under the tower lid at the end of an arm screwed to the tower socket's web on two vertical slots, so it comes
# down 1.5 mm from the ceiling plane and no higher, set at assembly against column 0.
_ZS = _rack.S                 # lanes/mech/section_check.py (its constants only)
ZH_Y = (_ZS.ZH_LINE[0] - 0.5, _ZS.ZH_LINE[1] + 0.5)   # 178.3 to 181.5: a lead-in runs 0.5 mm past the strip each side [assumed design value]
ZH_LEAD = _ZS.ZH_LEAD         # 1.0 mm [assumed design value, T-0228]: more than the 0.82 two neighbouring ceilings can differ
ZH_LEAD_TOWER = _ZS.LT.ZH_LEAD_TOWER   # 2.5 mm [assumed design value, T-0247] the two edges that meet at the tower's seam: nothing ties those
                              # two stacks, so the lids there may differ by up to 1.96 (lift_tolerance.py seam_steps(); drawn by T-0460)
ZH_FREE = _ZS.SW_FP - _ZS.OP_ZH_MIN - 1.0   # 3.1 mm the free lever's rise over the ceiling plane (FP max. 10 [verified])
ZH_GAP_MAX = _ZS.ZH_GAP_MAX   # 2.0 mm the widest gap the 3 mm lever spans
ZH_STACK = max(sum(v for _, v, _ in t) for t in _ZS.ZH_RIDE.values())   # 1.55 mm the most the ceiling comes nearer the lever
                              # than drawn, at travel height (lift, set-up, roll and the ceiling's own terms) [derived from assumed]
ZH_BRIDGE_Y, ZH_BRIDGE_T = _ZS.ZH_BRIDGE_Y, _ZS.ZH_BRIDGE_T   # 178.3 to 181.5, 3.0 mm thick [assumed design value, T-0464]: the bridge across position 7
ZH_FAR = math.ceil((ZH_FREE + ZH_STACK) * 10 - 1e-6) / 10   # 4.7 mm: the lead-in where the lever comes out of an open gap wider
                              # than ZH_GAP_MAX. T-0228 asked 3.1, the free rise over the plane as drawn; a ceiling 1.55 nearer
                              # than drawn would leave a face that high (T-0253 judgment call)
HS_DOWN = _ZS.HS_SLOT         # 1.5 mm the stop's down-adjustment (T-0198)
HS_LEAD = _ZS.HS_STOP_LEAD    # 1.85 mm the tab's lead-in: the most it can stand under the tower's lid, 1.8 (T-0460; was HS_DOWN, 1.5)
HS_RECESS = 2.4               # mm the recess in the tower lid's underside the stop lies in (ADR-0016 Amendment 4 D4)
HS_PLATE_T = 2.0              # mm the stop's plate: thicker than its lead-in is high (T-0460; was 1.6, and the recess 2.0), and 0.4 under the
                              # recess's roof at its highest, so the slots, not the lid, stop it
HS_CLR = 0.5                  # mm round the plate in the recess, in plan [assumed]; under ZH_GAP_MAX at the tab's sides
HS_TAB = (_ZS.HS_STOP_X, (_ZS.HS_STOP_Y[0], 186.0))  # x -61.7 to -54.9: the tab the lever meets, from y 178.8 (1 mm in front of A)
HS_STEM = ((-75.0, _ZS.HS_STOP_X[1]), (186.0, 213.0))   # wider behind the line, over the band's root (whose top is 1.9 under it)
HS_BAR = ((-105.0, _ZS.HS_STOP_X[1]), (205.0, 213.0))   # across to the leg, in front of the socket
HS_LEG = ((-105.0, -79.0), (210.0, 213.0), 186.0)       # x, y, bottom z: the leg hangs down the pad's face, clear of the
                              # beam root (x from -69.5) and the lift wheels (z up to 173) [derived: retriever_envelope.py]
HS_PAD = (213.0, 217.0, 182.0, 186.0)   # y0, y1 (the socket web's front face), z at the web and at the front: a 45 degree underside
HS_SCREW_X, HS_SCREW_Z = (-99.0, -85.0), 190.0   # two M3 x 8 [assumed] from the front, tapped into 2.5 mm pilot holes through
HS_SCREW_D, HS_PILOT_D = 3.0, 2.5               # pad and web; the tip stops at y 218, 1 mm short of the rail's front face
HS_SLOT_W = 3.4               # mm the leg's slots across [assumed clearance for M3]
HS_SLOT_C = (HS_SCREW_Z + (HS_SLOT_W - HS_SCREW_D) / 2, HS_SCREW_Z + (HS_SLOT_W - HS_SCREW_D) / 2 + HS_DOWN - (HS_SLOT_W - HS_SCREW_D))
                              # 190.2 to 191.3: the slot's end centres with the stop at its highest. There the screws bear on the
                              # slots' lower ends; 1.5 mm lower, on their upper ends


# --- small helpers --------------------------------------------------------------------------------------------
def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def _ccw(points):
    """Same outline, anticlockwise: a clockwise outline would be pushed the other way."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
    return points if area > 0 else points[::-1]


def prism_y(points_xz, y0, y1):
    """A profile drawn in x and z, pushed from y1 back to y0."""
    return extrude(Plane.XZ.offset(-y1) * Polygon(*_ccw(list(points_xz)), align=None), y1 - y0)


def lead_in(x_edge, side, z, depth, y=None):
    """What to cut for a 45 degree lead-in `depth` high on an x-facing underside edge (T-0253): the edge at x_edge, the
    material on `side` of it (+1: at x > x_edge), its underside at z; along the Z home line (ZH_Y) unless `y` is given."""
    e = 0.01
    pts = [(x_edge - side * e, z - e), (x_edge + side * (depth + e), z - e), (x_edge - side * e, z + depth + e)]
    y0, y1 = y if y is not None else ZH_Y
    return prism_y(pts, y0, y1)


def prism_x(points_yz, x0, x1):
    """A profile drawn in y and z, pushed from x0 to x1."""
    return extrude(Plane(origin=(x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * Polygon(*_ccw(list(points_yz)), align=None), x1 - x0)


def xbox(fx, xa, xb, y0, y1, z0, z1):
    a, b = sorted((fx(xa), fx(xb)))
    return box(a, b, y0, y1, z0, z1)


def _run(axis, a, b, mid, z0, z1, half):
    """A straight bar along x or y, centred on `mid` across its width."""
    return box(a, b, mid - half, mid + half, z0, z1) if axis == "x" else box(mid - half, mid + half, a, b, z0, z1)


def _tongues(runs, z0):
    """Tongues standing on the plane z0. `runs` is a list of (axis, (start, end), centre line)."""
    return [_run(ax, a, b, mid, z0, z0 + TONGUE_H, PANEL_TONGUE_W / 2) for ax, (a, b), mid in runs]


def _grooves(runs, z0):
    """What a piece sitting on those tongues has cut into its underside at z0."""
    return [_run(ax, a - 0.5, b + 0.5, mid, z0, z0 + TONGUE_H + GROOVE_EXTRA, PANEL_TONGUE_W / 2 + FIT) for ax, (a, b), mid in runs]


BIN_FRONT_RUNS = [("x", seg, -SHELL / 2) for seg in FRONT_TONGUE_X]          # a bin on a lintel or on a base
PANEL_RUNS = [("x", seg, Y_BACK + SHELL / 2) for seg in PANEL_TONGUE_X]      # a back panel on a panel or on a base


def _end_runs(width, framed=False):
    """Tongue runs on the U-shaped wall of an end module, drawn as the tower: outer wall at x = 0. `framed`: the cap, whose
    joint face has the last joint frame on it (T-0251): its front and rear runs stop clear of the strut and the post."""
    xs = (12.0, width - 8.0 - (FRAME_HALF if framed else 0.0))
    return [("x", xs, -SHELL / 2), ("x", xs, Y_BACK + SHELL / 2), ("y", (20.0, 110.0), SHELL / 2), ("y", (130.0, 220.0), SHELL / 2)]


def _mirror(shape, width):
    """The same piece for the other end of the wall: outer wall at x = width."""
    return Pos(width, 0, 0) * shape.mirror(Plane.YZ)


# --- wedge clip -----------------------------------------------------------------------------------------------
def _clip_solid(y0, y1, half, halves="both"):
    """A bow-tie in x and z, centred on x = 0 with its waist on the joint plane z = 0, narrowing toward the back."""
    def section(y):
        t = (y + SHELL) / (CLIP_Y1 + SHELL)
        w0, w1 = (CLIP_WAIST - CLIP_TAPER * t) / 2, (CLIP_END - CLIP_TAPER * t) / 2
        w1 = w0 + (w1 - w0) * half / CLIP_HALF      # a shallower bow-tie keeps the same flanks
        pts = {"up": [(-w0, 0), (w0, 0), (w1, half), (-w1, half)],
               "down": [(-w1, -half), (w1, -half), (w0, 0), (-w0, 0)],
               "both": [(-w1, -half), (w1, -half), (w0, 0), (w1, half), (-w1, half), (-w0, 0)]}[halves]
        return Plane.XZ.offset(-y) * Polygon(*pts, align=None)
    return loft([section(y0), section(y1)])


def _clip_slots(z0, halves):
    """Slots for the three clips, cut from the front face. `up` goes into an underside at z0, `down` into a top."""
    return [Pos(x, 0, z0) * _clip_solid(-SHELL, CLIP_Y1, CLIP_HALF, halves) for x in CLIP_X]


def build_clip():
    """One clip where it sits when nominal: same flanks as the slots, so it wedges; shorter and shallower, so it never bottoms."""
    return _clip_solid(-SHELL + CLIP_RECESS, CLIP_Y1 - 0.5, CLIP_HALF - 0.3)


# --- seats for the bought 2020 rails ----------------------------------------------------------------------------
def _rail_rib(x0, x1, yc, z0, up=1):
    """A plain rib in the slot of a 2020 rail lying along x with that slot facing the plane z0: it steadies the rail across,
    and does not keep it from coming off."""
    return box(x0, x1, yc - SEAT_RIB_W / 2, yc + SEAT_RIB_W / 2, *sorted((z0, z0 + up * SEAT_RIB_H)))


def saddle_snap(xm, yc=TRACK_Y, z0=TRACK_Z0):
    """(the pocket, [two legs]) of a base saddle's snap, its middle at xm, the saddle's top at z0 (T-0333). The legs stand
    SADDLE_ROOT down in the pedestal, so they are SADDLE_ROOT + SEAT_SHELF = 12.3 mm from root to barb."""
    half, (rx, ry) = PRONG_L / 2, SADDLE_ROOM
    out = SEAT_RIB_W / 2
    inn = out - SADDLE_LEG_T
    pocket = box(xm - half - rx, xm + half + rx, yc - out - ry, yc + out + ry, z0 - SADDLE_ROOT, z0 + 0.01)
    prof = [(inn, -SADDLE_ROOT - 0.01), (out, -SADDLE_ROOT - 0.01), (out, SEAT_SHELF), (SADDLE_REACH, SEAT_SHELF),
            (SADDLE_REACH, SEAT_SHELF + 0.6), (inn + 0.5, SEAT_TIP), (inn, SEAT_TIP)]
    return pocket, [prism_x([(yc + s * y, z0 + z) for y, z in prof], xm - half, xm + half) for s in (-1, 1)]


def add_saddle(b, x0, x1, xs):
    """`b`, a base with a saddle's pedestal already on it, with the rib from x0 to x1 and the snap at xs on that saddle."""
    pocket, legs = saddle_snap(xs)
    b -= pocket
    for part in [_rail_rib(x0, xs - PRONG_L / 2 - 1.0, TRACK_Y, TRACK_Z0), _rail_rib(xs + PRONG_L / 2 + 1.0, x1, TRACK_Y, TRACK_Z0)] + legs:
        b += part
    return b


def socket_snap(x_stop, z_r):
    """(the pocket, [two strips, two end blocks]) of the tower socket's snap, the stop's face at x_stop, the ledge's top at z_r (T-0333)."""
    xa, xb = (x_stop + v for v in BOW_FROM_STOP)
    xm, tip = (xa + xb) / 2, z_r + SEAT_TIP
    deep, more = BOW_POCKET
    pocket = box(xa, xb, GUIDE_Y - BOW_OUT - more, GUIDE_Y + BOW_OUT + more, z_r - deep, z_r + 0.01)
    inn, parts = BOW_OUT - BOW_T, []
    barb = [(BOW_OUT - 0.1, SEAT_SHELF), (BOW_REACH, SEAT_SHELF), (BOW_REACH, SEAT_SHELF + 0.6), (BOW_OUT - 0.1, SEAT_TIP - 0.3)]
    for s in (-1, 1):
        strip = box(xa - BOW_END, xb + BOW_END, *sorted((GUIDE_Y + s * inn, GUIDE_Y + s * BOW_OUT)), z_r, tip)
        parts.append(strip + prism_x([(GUIDE_Y + s * y, z_r + z) for y, z in barb], xm - BOW_BARB_L / 2, xm + BOW_BARB_L / 2))
    for x in (xa - BOW_END, xb):
        parts.append(box(x, x + BOW_END, GUIDE_Y - BOW_OUT, GUIDE_Y + BOW_OUT, z_r - 0.01, tip))
    return pocket, parts


def rail_body(x0, x1, yc, z_slot, up=1, back_slot=False, far_slot=False):
    """A 2020 rail as the seats assume it (the slot facing the plane z_slot drawn; with `back_slot`, also the one facing
    +y, where the back covers' keepers sit; with `far_slot`, also the one on the opposite face): used by the fit checks
    only. The blueprint draws the real section (cad/bought/vslot2020.py)."""
    za, zb = sorted((z_slot, z_slot + up * RAIL))
    r = box(x0, x1, yc - RAIL / 2, yc + RAIL / 2, za, zb)
    faces = [z_slot] + ([z_slot + up * RAIL] if far_slot else [])
    for k, face in enumerate(faces):
        d = up if k == 0 else -up
        r -= box(x0, x1, yc - RAIL_SLOT / 2, yc + RAIL_SLOT / 2, *sorted((face, face + d * RAIL_LIP)))
        r -= box(x0, x1, yc - 5.5, yc + 5.5, *sorted((face + d * RAIL_LIP, face + d * 6.1)))
    if back_slot:
        zc, yb = (za + zb) / 2, yc + RAIL / 2
        r -= box(x0, x1, yb - RAIL_LIP, yb, zc - RAIL_SLOT / 2, zc + RAIL_SLOT / 2)
        r -= box(x0, x1, yb - 6.1, yb - RAIL_LIP, zc - 5.5, zc + 5.5)
    return r


def _rail_x0():
    """Both rails' tower end: RAIL_END_GAP inside the tower's inner wall, on the stop (x -111, the datum)."""
    return -TOWER + SHELL + RAIL_END_GAP


def top_rail_pieces(nx=None):
    """The top guide rail as ADR-0027 cuts it (T-0252): (x0, x1) of each piece, the same cuts as the track rail's. The
    starter's runs from the tower socket's stop to the right face of its second column (543 mm); each add-on's is its
    column's width (216 mm), flush with its faces. Each seam is held from above by the joint frame's rib (`frame_wedges()`)."""
    nx = P.BLOCKS_WIDE if nx is None else nx
    return [(_rail_x0(), 2 * W)] + [(c * W, (c + 1) * W) for c in range(2, nx)]


def top_rail_span(nx=None):
    """Where the top guide rail lies along the wall, all its pieces: from the tower socket's stop (x -111) to the last
    column's right face (x 648 at three columns). Nothing of it is in the cap (ADR-0027 section 3)."""
    pieces = top_rail_pieces(nx)
    return pieces[0][0], pieces[-1][1]


def top_rail_body(nx=None):
    """The top guide rail's pieces in place, with the three slots something uses: top (the frames' ribs, the lids' ribs and
    keepers), rear (back covers' keepers) and bottom (the tower socket's snap, the mast's roller)."""
    out = None
    for x0, x1 in top_rail_pieces(nx):
        r = rail_body(x0, x1, GUIDE_Y, NZ * H, up=-1, back_slot=True, far_slot=True)
        out = r if out is None else out + r
    return out


def track_rail_pieces(nx=None):
    """The track rail as ADR-0027 cuts it: (x0, x1) of each piece. The starter's runs from the stop in the tower base to
    the right face of its second column (543 mm); each add-on's is its column's width (216 mm), flush with its faces."""
    nx = P.BLOCKS_WIDE if nx is None else nx
    return [(_rail_x0(), 2 * W)] + [(c * W, (c + 1) * W) for c in range(2, nx)]


def track_rail_body(nx=None):
    out = None
    for x0, x1 in track_rail_pieces(nx):
        r = rail_body(x0, x1, TRACK_Y, -BASE_H + TRACK_Z0, up=1)
        out = r if out is None else out + r
    return out


def _rail_socket(end="tower"):
    """The socket the top guide rail's tower end drops into (ADR-0016 Amendment 2, B3 and B5), in the frame of the top
    tower segment (outer wall at x = 0, level underside at z = 0). The cap has none since T-0252 (ADR-0027 section 3).

    Open above: a 2 mm ledge under the rail carries its end (and the lids lying on it), a stop block at the end wall
    fixes it along the wall (the rail is pushed against it: the datum), and a snap stands on the ledge in the rail's
    bottom slot (`socket_snap()`, T-0333), to keep a lid being pulled off from lifting it. Across, the socket does not
    locate the rail: the front web and rear pad stand SOCKET_Y_PLAY off its faces and the snap's legs are sprung, because
    the joint frames' tabs and ribs locate it (T-0252); two locators would fight over the frame's print error. A screw
    through the rear pad is then set to touch the rail where the frames hold it (T-0328, `pad_screw()`).
    The roller on the mast uses the same slot, but never comes nearer than 32 mm to the socket.

    Nothing may hang below the ledge (z 178) behind the web: the umbilical passes there at z 176. In front, under the web,
    a printing gusset at 45 degrees from the outer wall ends well before the lift screw.
    """
    assert end == "tower", "only the tower carries a top-rail socket (ADR-0027 section 3, T-0252)"
    z_r = H - RAIL                                  # 80: the rail's underside on the ledge
    x_in = SHELL
    x1 = x_in + END_SEAT_L
    x_stop = x_in + STOP_T[end]
    y_f, y_b = GUIDE_Y - RAIL / 2 - SOCKET_Y_PLAY, GUIDE_Y + RAIL / 2 + SOCKET_Y_PLAY   # 218.5, 239.5: web and pad faces
    w, top = SOCKET_WALL - SOCKET_Y_PLAY, H - 2.0   # 1.5 mm: the web's front face stays at y 217, 1 mm behind the lid's boss
                                                    # (END_BOSS); web and pad end 2 mm under the lid, which lies on the rail
    s = box(x_in, x1, y_f - w, Y_BACK, z_r - SOCKET_WALL, z_r)          # ledge, bridging 21 mm between web and pad
    s += box(x_in, x1, y_f - w, y_f, z_r, top)                          # front web
    s += box(x_in, x1, y_b, Y_BACK, z_r, top)                           # rear pad, SOCKET_Y_PLAY behind the rail:
                                                                        # it carries the pad screw (pad_screw_hole)
    s += box(x_in, x_stop, y_f, y_b, z_r, top)                          # stop
    pocket, snap = socket_snap(x_stop, z_r)
    s -= pocket
    for part in snap:
        s += part
    s += socket_gusset()
    return s


def pad_screw_hole():
    """The pad screw's hole and its head's counterbore through the tower's back wall and the socket's rear pad (tower frame, top segment's
    underside at z = 0). Cut in `build_end`, where the wall and the pad are one piece (T-0328)."""
    y_pad, y_out, z = RAIL_BACK + SOCKET_Y_PLAY, Y_BACK + SHELL, H - RAIL + PAD_SCREW_UP   # 239.5: the pad's face
    return _cyl_y(PAD_SCREW_X, z, y_pad - 0.01, y_out + 0.01, TAP_M2 / 2) + \
        _cyl_y(PAD_SCREW_X, z, y_out - PAD_BORE[1], y_out + 0.01, PAD_BORE[0] / 2)


def pad_screw(tip_y):
    """The pad screw in the bin frame with its tip at `tip_y`: (thread, head). Bought (F-007), not drawn in the wall."""
    x, z, y1 = PAD_SCREW_X - TOWER, NZ * H - RAIL + PAD_SCREW_UP, tip_y + PAD_SCREW_L
    return _cyl_y(x, z, tip_y, y1, PAD_SCREW_D / 2), _cyl_y(x, z, y1, y1 + PAD_HEAD[1], PAD_HEAD[0] / 2)


def socket_gusset():
    """The tower socket's printing gusset under its front web (tower frame), alone, for the lift-screw check."""
    z0 = H - RAIL - SOCKET_WALL                     # 78: the ledge's underside
    y_f = GUIDE_Y - RAIL / 2 - SOCKET_Y_PLAY        # the web's rear face
    return prism_y([(SHELL, z0), (SHELL + GUSSET, z0), (SHELL, z0 - GUSSET)], y_f - (SOCKET_WALL - SOCKET_Y_PLAY), y_f)


def _end_saddle(end):
    """The track rail's end saddle and stop in an end base (tower frame: outer wall at x = 0), B5. The saddle carries the
    rail's last 20 mm, with the rib and snap the other saddles have; the stop beside it is the rail's end stop."""
    x_stop = SHELL + STOP_T[end]
    x0 = SHELL + RAIL_END_GAP                       # 9: the rail's end
    y0, y1 = TRACK_Y - SADDLE_W / 2, TRACK_Y + SADDLE_W / 2
    s = box(x0, x0 + SADDLE_L, y0, y1, SHELL, TRACK_Z0)
    s += box(SHELL, x_stop, y0, y1, SHELL, TRACK_Z0 + END_STOP_H)
    if x_stop < x0:
        s += box(x_stop, x0, y0, y1, SHELL, TRACK_Z0)                   # the cap's 2 mm gap: the saddle's foot fills it
    return add_saddle(s, x0, x0 + SADDLE_L, x0 + SADDLE_L / 2)


def build_prop():
    """The assembly prop (ADR-0016 Amendment 1): stands on the rear pocket walls of the bin below and holds an upper bin
    level while its three clips go in; then it is pulled out backward through the corridor, before the back panels go on.
    An inverted T, modelled as it stands: x along the wall, foot across the rear row, top PROP_GAP under the bin above."""
    tall = H - WALL_H - PROP_GAP                   # 58.99, the 59.0 mm of the amendment
    yc = POCKET_Y[1]
    p = box(-PROP_L / 2, PROP_L / 2, yc - PROP_FOOT / 2, yc + PROP_FOOT / 2, 0, 4.0)
    p += box(-PROP_L / 2, PROP_L / 2, yc - PROP_WEB / 2, yc + PROP_WEB / 2, 0, tall)
    for s in (-1, 1):                              # 45 degree fillets where web meets foot
        p += prism_x([(yc + s * PROP_WEB / 2, 4.0), (yc + s * (PROP_WEB / 2 + 8.0), 4.0), (yc + s * PROP_WEB / 2, 12.0)], -PROP_L / 2, PROP_L / 2)
    return Pos(0, 0, WALL_H) * p


# --- the bin ----------------------------------------------------------------------------------------------
def _bay(cx):
    """What an input/output bin has cut away for one tray: the bay, its face opening, and the runner tunnels."""
    cy = POCKET_Y[0]
    cut = box(cx - BAY_HALF, cx + BAY_HALF, -SHELL, BAY_REAR, FLOOR, CHAMFER_Z)               # where floor and runners slide
    for s in (-1, 1):                                                                           # 45 degree ceiling, prints unsupported
        cut += prism_y([(cx + s * BAY_HALF, CHAMFER_Z), (cx + s * POCKET_W / 2, CHAMFER_Z + BAY_HALF - POCKET_W / 2),
                        (cx + s * POCKET_W / 2, CHAMFER_Z)], -SHELL, BAY_REAR)
    cut += box(cx - POCKET_W / 2, cx + POCKET_W / 2, -SHELL, BAY_REAR, FLOOR, WALL_H)           # front and rear pocket walls go: the tray brings its own
    cut += Pos(cx, cy, 0) * PS._cavity()                                                        # the side walls keep the normal mouth
    cut += box(cx - BAY_HALF, cx + BAY_HALF, -SHELL, 0, FLOOR, FACE_TOP + 0.3)                  # opening for the tray face
    for s in (-1, 1):                                                                           # tunnels for the runner tails
        a, b = sorted((cx + s * (RUN_IN - TRAY_SIDE), cx + s * BAY_HALF))
        cut += box(a, b, BAY_REAR, BAY_REAR + TAIL + 1.0, FLOOR, TUNNEL_Z1)
    return cut


def _lintel(io=False):
    """The hollow front beam above the pocket walls: all of a bin that stands higher than its pockets.

    It stays in front of the beam tip and above a travelling card, carries the bin above on its flat top, and its
    45 degree underside prints without support. The neck under it (front wall plus MOUTH_Y) is the weak section.
    In the input/output bin it is solid up to z IO_SOLID_TO (70, ADR-0016 Amendment 4 as re-placed by T-0165): the magnet
    seats and the seated switches sit in plastic there, and the hollow starts above them.
    """
    rise = LINTEL_Y - MOUTH_Y
    part = box(0, W, 0, MOUTH_Y, WALL_H, NECK_TOP)                                             # neck, flush with the pocket mouths
    part += prism_x([(0, NECK_TOP), (MOUTH_Y, NECK_TOP), (LINTEL_Y, NECK_TOP + rise), (LINTEL_Y, H), (0, H)], 0, W)
    drop = LINTEL_SKIN * math.sqrt(2)                                                           # the sloped wall, measured upright
    y1 = LINTEL_Y - LINTEL_SKIN
    hollow = [(0, NECK_TOP + 3.0), (MOUTH_Y + 3.0 - drop, NECK_TOP + 3.0), (y1, NECK_TOP + y1 - MOUTH_Y + drop),
              (y1, H - LINTEL_TOP), (0, H - LINTEL_TOP)]
    if io:
        hollow = [(0, section().IO_SOLID_TO), (y1, section().IO_SOLID_TO), (y1, H - LINTEL_TOP), (0, H - LINTEL_TOP)]
    webs = [0.0, PX, 2 * PX, W]                                                                 # ends and pocket lands
    for a, b in zip(webs, webs[1:]):
        part -= prism_x(hollow, a + (LINTEL_WEB / 2 if a else SIDE_T), b - (LINTEL_WEB / 2 if b < W else SIDE_T))
    for x in LAND_WEB_X:
        part += _land_web(x)
    return part


LAND_WEB_X = [PX * i for i in range(1, NX)]       # 72, 144: the lands between front pockets (not the bin's ends)


def _land_web(x):
    """ADR-0016 Amendment 1: a web on the land at x, from the pocket wall top up to the lintel's sloped underside.

    It ties the neck (front wall plus MOUTH_Y) to the lintel across its depth, so the neck no longer bends as a thin
    strip. It ends at y = LINTEL_Y, in front of the beam tip. It stands where a card carried along the front row would
    pass: hence the travel rule (a carried card crosses the wall only over the rear row), checked in `verify()`.
    """
    rise = LINTEL_Y - MOUTH_Y
    return prism_x([(MOUTH_Y, WALL_H), (LINTEL_Y, WALL_H), (LINTEL_Y, NECK_TOP + rise), (MOUTH_Y, NECK_TOP)],
                   x - LAND_WEB_T / 2, x + LAND_WEB_T / 2)


def build_shell(io=False, lead_ins=True):
    """One bin: the 3 x 2 pocket block, front wall and lintel; open above the pocket walls behind it. `io` gives the input/output bin.
    `lead_ins=False` leaves out the Z home line's lead-ins under the floor: for bin00, which stands on its base, never over the
    lever, and whose bay 1 floor must stay whole behind y 128 (T-0269)."""
    body = box(0, W, -SHELL, D, 0, WALL_H)
    body += box(0, W, -SHELL, 0, WALL_H, H)                                  # front wall
    body += _lintel(io)
    station = station_in_io() if io else None
    for j, cy in enumerate(POCKET_Y):
        for i, cx in enumerate(POCKET_X):
            if io and j == 0:
                continue
            body -= Pos(cx, cy, 0) * PS._cavity()
            if station == (i, j):                    # position 7: no floor, and no separator lip (it stores nothing; T-0217)
                assert ZH_BRIDGE_T == FLOOR, "the bridge is a strip of the floor: another thickness needs a drawing of its own"
                body -= _station().station_floor_cut(cx, cy, FLOOR, keep=ZH_BRIDGE_Y)       # all but the Z home lever's bridge (T-0465)
                continue
            body += (Pos(cx, cy, 0) * PS._lip()) & box(0, W, 0, D, 0, WALL_H)
    if io:
        for cx in POCKET_X:
            body -= _bay(cx)
            for cut in _io_seats(cx):
                body -= cut
        for cut in tray_wire_cuts():                                     # the tray switches' wires, out at the left end (T-0415)
            body -= cut
    else:
        body -= extrude(Plane.XZ.offset(SHELL) * Pos(W / 2, WINDOW_Z) * SlotOverall(WINDOW_W, WINDOW_HT), -(PANE_T + 0.1))
        behind = extrude(Plane.XZ.offset(SHELL) * Pos(W / 2, WINDOW_Z) * SlotOverall(WINDOW_W - 2 * SLOT_EDGE, WINDOW_HT - 2 * SLOT_EDGE),
                         -(SHELL + POCKET_Y[0]))                         # the pane's outline, less the ledge it is glued to
        for cx in POCKET_X:                                              # T-0065 cut the outer slots 6 mm past the pane's round ends
            body -= box(cx - SLOT_W / 2, cx + SLOT_W / 2, -SHELL, POCKET_Y[0] - POCKET_L / 2, *SLOT_Z) & behind
    for t in _tongues(BIN_FRONT_RUNS, H):
        body += t
    for g in _grooves(BIN_FRONT_RUNS, 0):
        body -= g
    for c in _clip_slots(H, "down") + _clip_slots(0, "up"):
        body -= c
    for x in (SLOT_X, (W - SLOT_X[1], W - SLOT_X[0])):                       # the joint frames' hooks (T-0251)
        body -= box(*x, *SLOT_Y, H - LINTEL_TOP - 0.01, H + 0.01)
    for cut in (zh_lead_ins_bin(io) if lead_ins else []):              # the Z home line under its floor (T-0253)
        body -= cut
    for cut in lid_reed_cuts():                                              # the lid's reed and its wires (T-0270)
        body -= cut
    return body


def lid_reed_cuts():
    """A bin lid's reed seat in the top of the lintel and the channel its two wires take to the joint frame's strut (T-0270).

    Bin frame. The seat: REED_SEAT_W x REED_SEAT_L, REED_SEAT_DEEP deep, open at the top, the reed lying along x in it
    with its top REED_TOP_BELOW under the lid's landing face. The channel: from the seat's right end along y = LID_REED_Y
    to the bin's right edge (the seam), where the strut's channel takes the wires up; it passes 0.8 mm in front of the
    hook slot. Every bin has them (one print for every level; under a bin above they are empty and harmless)."""
    y0, y1 = LID_REED_Y - REED_SEAT_W / 2, LID_REED_Y + REED_SEAT_W / 2
    seat = box(LID_REED_X - REED_SEAT_L / 2, LID_REED_X + REED_SEAT_L / 2, y0, y1, H - REED_SEAT_DEEP, H + 0.01)
    w = CH_W["lintel"] / 2
    run = box(LID_REED_X + REED_SEAT_L / 2 - 0.01, W + 0.01, LID_REED_Y - w, LID_REED_Y + w, H - CH_DEEP, H + 0.01)
    return [seat, run]


def zh_lead_ins_bin(io=False):
    """The Z home lever's lead-ins under a bin's floor (ADR-0020 Amendment 1 item 2, T-0465): both edges ZH_LEAD, 1.0 mm, so that
    two of them and the gap at a seam make a notch no wider than the lever, which cannot rise into it. Only the input/output
    bin's left edge has ZH_FAR, 4.7 mm: it is the first column's, and there the free lever comes out of the open well. Position 7's
    opening has none: the bridge runs from side to side in the floor's own plane. The 4.7 runs 1.15 past the 3.55 mm land into
    the bridge's left end and leaves its root 1.85 mm thick."""
    return [lead_in(0.0, 1, 0.0, ZH_FAR if io else ZH_LEAD), lead_in(W, -1, 0.0, ZH_LEAD)]


def build_tray(cx=0.0, slide=0.0):
    """A tray, modelled shut in the bay centred on x = cx. `slide` moves it out through the front."""
    y_tail = BAY_REAR - TRAY_SIDE + TAIL
    half_in = POCKET_W / 2 - TRAY_BLOCK_GAP
    wall_y0 = POCKET_Y[0] + POCKET_L / 2
    t = box(-RUN_OUT, RUN_OUT, -SHELL, 0, TRAY_Z0, FACE_TOP)                                   # face, flush with the bin front
    t += box(-RUN_OUT, RUN_OUT, 0, BAY_REAR - TRAY_SIDE, TRAY_Z0, TRAY_DATUM)                  # floor
    for s in (-1, 1):
        t += prism_y([(s * RUN_OUT, TRAY_Z0), (s * RUN_IN, TRAY_Z0), (s * RUN_IN, RUN_Z1 + RUN_W),
                      (s * RUN_OUT, RUN_Z1)], 0, y_tail)                                       # runner; its top follows the bay ceiling
        a, b = sorted((s * (POCKET_W / 2 + GUIDE_GAP), s * RUN_IN))
        t += box(a, b, 0, BAY_REAR - TRAY_SIDE, TRAY_DATUM, RUN_Z1)                            # low side guide beside the pile
    front_y1 = POCKET_Y[0] - POCKET_L / 2
    t += prism_x([(0, TRAY_DATUM), (front_y1, TRAY_DATUM), (front_y1, WALL_H - PS.LEAD_H),
                  (front_y1 - PS.LEAD_IN, WALL_H), (0, WALL_H)], -half_in, half_in)            # front block with the pocket's lead-in
    lead = TRAY_WALL - 0.8
    t += prism_x([(wall_y0, TRAY_DATUM), (wall_y0 + TRAY_WALL, TRAY_DATUM), (wall_y0 + TRAY_WALL, WALL_H),
                  (wall_y0 + lead, WALL_H), (wall_y0, WALL_H - lead / math.tan(math.radians(PS.LEAD_ANGLE_DEG)))],
                 -half_in, half_in)                                                            # rear wall, shorter lead-in
    # ADR-0016 Amendment 4 as re-placed by T-0165 and drawn by T-0182: the lip a finger pulls, the magnet that holds the
    # tray shut, and the boss that carries the M2 grub screw whose point presses the seated switch's lever.
    S = section()
    lip_y0 = -SHELL - S.FLANGE_T
    t += box(-LIP_HALF, LIP_HALF, lip_y0, -SHELL, TRAY_Z0, S.FLANGE_TOP)                       # 4 mm lip to z 67, proud of the bin face
    t -= _seat("y", 0.0, lip_y0, S.TRAY_MAG_Z, +1)                                             # magnet seat, opened from the lip's front
    t += _cyl_y(S.press_x, S.sw_zc, -SHELL, S.boss_end, S.BOSS_D / 2)                          # the nose's boss, through the plug's hole
    t -= _cyl_y(S.press_x, S.sw_zc, lip_y0 - 0.01, S.boss_end + 0.01, TAP_M2 / 2)              # tapped for the M2 grub, from the lip's face
    return Pos(cx, -slide, 0) * t


LIP_HALF = BAY_HALF - TRAY_SIDE  # 34.85: the lip across x, the bay's opening less the tray's play [section_check.py part 14]
TAP_M2 = 1.6                     # mm tapping hole for the M2 grub [assumed]: the screw cuts its own thread in the boss and lip


def _io_seats(cx):
    """What the input/output bin has cut for the tray centred on x = cx, above its opening (ADR-0016 Amendment 4, T-0165,
    T-0182): the bin's magnet seat opened from the face; the seated switch's pocket, which is also its lever's room and,
    through the face, the window the switch goes in by (the plug closes it); and the shaft behind the pocket that takes
    the switch's lugs and leads their wires up into the lintel's hollow at z 70."""
    S = section()
    out = [_seat("y", cx, -SHELL, S.TRAY_MAG_Z, +1)]
    (px0, px1), shaft_x = _switch_room()
    out.append(box(cx + px0, cx + px1, -SHELL - 0.01, S.pocket_y1, *S.win))
    xc = cx + S.sw_x0 + S.SW[0] / 2
    out.append(box(xc - shaft_x, xc + shaft_x, S.pocket_y1 - 0.01, S.shaft[0], S.shaft[1], S.IO_SOLID_TO + 0.01))
    return out


# The tray switches' wires (T-0415): from each switch's window left along the lintel's hollow and out at the bin's left end into the
# lift tower. All in one line on the hollow's floor, so that a 1.75 mm filament pushed in at a window finds its own way.
TW_Z = 8.0                    # mm the gaps in the webs and the hole in the end are high, from the hollow's floor (IO_SOLID_TO) [assumed design value]
TW_END_Y = (4.4, LINTEL_Y - LINTEL_SKIN)      # 4.4 to 14.4: the hole in the left end, 10 wide; the webs' gaps are as wide as the hollow
TW_RAMP_Y0 = 5.6              # mm the ramps start behind the switch's front face (4.55): no wire gets round into the lever's room, and the
                              # pocket's ceiling in front of it, still a bridge from wall to wall, holds the case down along 1 mm
TW_CEIL = 5.0                 # mm of that ceiling left behind it at the pocket's right side, one-sided (6 prints bare [assumed: supports.md])
TW_RAMP_Z = 61.5              # mm a ramp's foot at the window: 3.5 under the window's top; below it 2.7 of wall still stops the case
TW_RAMP_L = 30.0              # mm from the window to the ramp's top at the hollow's floor: 16 degrees
FISH_D, FISH_JOIN_D = 1.75, 3.0    # mm the filament; filament and two 1.51 mm wires lapped flat under tape [assumed]
LAP = (15.0, 3.0, 3.0)        # mm the lap step 19.5 pulls through, taken as one stiff piece: long, wide, thick [assumed: guide step 19.5]
LABEL_ON_PAIR = (25.4, 4.2, 2.7)   # mm a pair with its wire label round it, taken as stiff [length verified: finding T-0551; the rest derived from
                              # assumed film, the same finding]. It does NOT go in at a window: no tray pair gets a label before the pull (T-0585)


def tray_wire_cuts():
    """The way of the three pairs through the input/output bin: a gap under each web on the lintel's floor, a hole in the
    left end, and left of each switch window a ramp from the switch's pocket up to that floor. All open upward or bridged
    over 14.4 mm at most, so nothing here asks for support. The right end stays closed."""
    z0, y1 = section().IO_SOLID_TO, LINTEL_Y - LINTEL_SKIN
    cuts = [box(-0.01, SIDE_T + 0.01, *TW_END_Y, z0, z0 + TW_Z)]
    cuts += [box(x - LINTEL_WEB / 2 - 0.01, x + LINTEL_WEB / 2 + 0.01, 0, y1, z0, z0 + TW_Z) for x in (PX, 2 * PX)]
    for cx in POCKET_X:
        x = cx + _switch_room()[0][0]
        cuts.append(prism_y([(x + 0.01, TW_RAMP_Z), (x + 0.01, section().win[1]), (x, section().win[1]), (x, z0 + 0.01),
                             (x - TW_RAMP_L, z0 + 0.01), (x - TW_RAMP_L, z0)], TW_RAMP_Y0, y1))
        r = cx + _switch_room()[0][1] - TW_CEIL                               # with its left wall gone the ceiling would hang there: it slopes up
        lift = z0 - section().win[1] + 0.01                                   # at 45 degrees from its right-hand rest into the hollow
        cuts.append(prism_y([(x - 0.01, section().win[1] - 0.01), (r, section().win[1] - 0.01), (r - lift, z0 + 0.01), (x - 0.01, z0 + 0.01)],
                            TW_RAMP_Y0, section().pocket_y1 + 0.01))
        shaft = cx + section().sw_x0 + section().SW[0] / 2 - _switch_room()[1]    # the 0.4 mm of wall this would leave beside the lug shaft
        cuts.append(box(x - 0.01, shaft + 0.01, section().pocket_y1 - 0.01, y1, TW_RAMP_Z, z0 + 0.01))
    return cuts


def fish_path(cx, dia=FISH_JOIN_D):
    """(points, bend radius) of the way of something `dia` thick (bin frame), from the switch window of the tray at cx to 12 mm
    out of the left end: the widest arc in plan that passes the window's right edge at the bin's face and the ramp's front
    edge, each with 0.3 mm to spare, and touches the hollow's rear wall; up the ramp; then level through the webs' gaps."""
    (px0, px1), z0, room = _switch_room()[0], section().IO_SOLID_TO, dia / 2 + 0.3
    x0, xw, rear = cx + px0, cx + px1 - room - 0.5, LINTEL_Y - LINTEL_SKIN - room
    drop0, drop1 = rear - (TW_RAMP_Y0 + room), rear + SHELL             # how far in front of the rear wall it is at x0, at xw

    def back(r, drop):                                                  # x from where an arc of radius r leaves the wall
        return math.sqrt(r ** 2 - (r - drop) ** 2)
    lo, hi = drop1, 1000.0
    for _ in range(60):
        r = (lo + hi) / 2
        lo, hi = (r, hi) if back(r, drop1) - back(r, drop0) < xw - x0 else (lo, r)
    a, foot, top = back(r, drop0), TW_RAMP_Z + room, z0 + room

    def at(x):
        d = max(0.0, x - (x0 - a))
        z = foot + (x0 - x) * (z0 - TW_RAMP_Z) / TW_RAMP_L
        return (x, rear - (r - math.sqrt(r ** 2 - d ** 2)), max(section().win[0] + room, min(top + 0.3, z)))
    steps = max(8, round((xw + 12.0) / 3.0))
    return [at(xw - (xw + 12.0) * i / steps) for i in range(steps + 1)], r


def tray_wire_faults(io):
    """What stops the trays' wires in this input/output bin: [] when the three holes are open in one line, and the filament
    with the pair taped to it goes from every window to the left end without touching plastic (T-0415)."""
    from build123d import Align, Cylinder, Vector
    z0, out = section().IO_SOLID_TO, []
    for name, a, b in (("the left end", 0.0, SIDE_T), ("the web at x 72", PX - 1, PX + 1), ("the web at x 144", 2 * PX - 1, 2 * PX + 1)):
        if _common(box(a, b, TW_END_Y[0] + 0.01, TW_END_Y[1] - 0.01, z0 + 0.01, z0 + TW_Z - 0.01), io) > 1e-3:
            out.append(f"{name} is closed")
    for i, cx in enumerate(POCKET_X):
        pts, _ = fish_path(cx)
        for p, q in zip(pts, pts[1:]):
            v = Vector(*q) - Vector(*p)
            rod = Plane(origin=p, z_dir=v) * Cylinder(FISH_JOIN_D / 2, v.length, align=(Align.CENTER, Align.CENTER, Align.MIN))
            if _common(rod, io) > 1e-3:
                out.append(f"the filament from window {'ABC'[i]} meets plastic at x {p[0]:.0f}, y {p[1]:.1f}, z {p[2]:.1f}")
                break
    return out


def _window_cells(io, cx, cell=0.25):
    """(free, lo): the drawn input/output bin round the switch window of the tray at cx as cells of `cell` mm, True where there is
    no plastic, and the corner they start from. Plastic is counted along rays, off the drawn faces. The next bay is shut off."""
    import numpy as np
    lo, n = np.array([cx + _switch_room()[0][0] - 31.0, -31.0, 45.0]), (316, 200, 184)       # 79 x 50 x 46 mm
    hi = lo + np.array(n) * cell
    verts, tris = (io & box(lo[0] - 1, hi[0] + 1, lo[1] - 1, hi[1] + 1, lo[2] - 1, hi[2] + 1)).tessellate(0.02)
    v = np.array([(p.X, p.Y, p.Z) for p in verts])
    gy, gz = (lo[a] + (np.arange(n[a]) + 0.5) * cell + 1.3e-4 * a for a in (1, 2))           # rays along x, off every drawn edge
    cross = np.zeros((n[0] + 1, n[1], n[2]), np.int16)
    for t in tris:
        (ax, ay, az), (bx, by, bz), (qx, qy, qz) = v[list(t)]
        det = (by - ay) * (qz - az) - (qy - ay) * (bz - az)
        if abs(det) < 1e-9:
            continue
        j = np.flatnonzero((gy >= min(ay, by, qy)) & (gy <= max(ay, by, qy)))
        k = np.flatnonzero((gz >= min(az, bz, qz)) & (gz <= max(az, bz, qz)))
        yy, zz = np.meshgrid(gy[j] - ay, gz[k] - az, indexing="ij")
        a, b = (yy * (qz - az) - zz * (qy - ay)) / det, (zz * (by - ay) - yy * (bz - az)) / det
        jj, kk = np.nonzero((a >= 0) & (b >= 0) & (a + b <= 1))
        x = ax + a[jj, kk] * (bx - ax) + b[jj, kk] * (qx - ax)
        np.add.at(cross, (np.clip(np.ceil((x - lo[0]) / cell - 0.5), 0, n[0]).astype(int), j[jj], k[kk]), 1)
    free = np.cumsum(cross, axis=0)[:-1] % 2 == 0
    free[np.ix_(lo[0] + (np.arange(n[0]) + 0.5) * cell > cx + PX / 2 - LINTEL_WEB / 2, gy > -SHELL)] = False
    return free, lo


def stiff_windows(io, piece, step=0.5, turn=3.0):
    """The windows ("ABC", or fewer) through which a straight piece (long, wide, thick; mm) that does not bend gets from outside
    the bin's face in and up the ramp, to lie whole in the lintel's hollow left of the window (T-0585).

    A search over the piece's place (`step` mm), its yaw and its pitch (`turn` degrees), flat or on edge, in the drawn bin's
    cells: every place the piece can be in is joined to those one step or one turn away. A yes is good to the cells' rounding,
    about 0.2 mm; a no means no way on this grid. The wires before and behind it are left out: they bend. Windows whose
    cells are the same are searched once."""
    seen, through = [], ""
    for name, cx in zip("ABC", POCKET_X):
        free, lo = _window_cells(io, cx)
        known = next((goes for cells, goes in seen if (cells == free).all()), None)
        if known is None:
            known = _stiff_piece_goes_in(free, lo, cx, piece, step, turn)
            seen.append((free, known))
        through += name if known else ""
    return through


def _stiff_piece_goes_in(free, lo, cx, piece, step, turn, cell=0.25):
    import numpy as np
    from scipy import ndimage
    assert math.hypot(*piece) <= 29.0, "the cells round the window are too few for a piece this long"
    S, n, x0 = section(), free.shape, cx + _switch_room()[0][0]
    long, *across = piece
    every = round(step / cell)
    at = [np.arange(a, b, every) for a, b in ((60, 230), (62, 178), (56, 128))]       # the piece's middle, in cells
    grid = np.stack(np.meshgrid(*at, indexing="ij"), -1).reshape(-1, 3)
    shape, flat = tuple(len(a) for a in at), free.ravel()
    index = grid @ np.array([n[1] * n[2], n[2], 1])
    mid = lo + (grid + 0.5) * cell
    yaws, pitches = np.radians(np.arange(0, 72.1, turn)), np.radians(np.arange(0, 36.1, turn))
    for wide, thick in (across, across[::-1]):
        ticks = [np.linspace(-s / 2, s / 2, math.ceil(s / 0.8) + 1) for s in (long, wide, thick)]
        pts = np.stack(np.meshgrid(*ticks, indexing="ij"), -1).reshape(-1, 3)
        pts = pts[(np.abs(pts) >= np.array([long, wide, thick]) / 2 - 1e-9).sum(1) >= 2]          # its twelve edges
        pts = pts[np.argsort(-np.abs(pts).sum(1))]                                                # the corners first
        ok = np.zeros((len(yaws), len(pitches), len(grid)), bool)
        start, goal = ok.copy(), ok.copy()
        for w, yaw in enumerate(yaws):
            for p, pitch in enumerate(pitches):
                cw, sw, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
                turned = pts @ np.array([(-cw * cp, sw * cp, sp), (sw, cw, 0.0), (cw * sp, -sw * sp, cp)])
                off = np.rint(turned / cell).astype(int) @ np.array([n[1] * n[2], n[2], 1])
                alive = np.arange(len(grid))
                for o in off:
                    alive = alive[flat[index[alive] + o]]
                ok[w, p, alive] = True
                m, reach = mid[alive], turned.max(0)
                start[w, p, alive] = m[:, 1] + reach[1] < -SHELL
                goal[w, p, alive] = (m[:, 1] > 0) & (m[:, 0] + reach[0] < x0) & (m[:, 2] - reach[2] > S.IO_SOLID_TO - cell)
        joined, _ = ndimage.label(ok.reshape(len(yaws), len(pitches), *shape))
        a, b = (np.unique(joined.ravel()[mask.ravel()]) for mask in (start, goal))
        if len(np.intersect1d(a, b)):
            return True
    return False


def _switch_room():
    """The room the read D2F needs (T-0151 rework, T-0228; read from section_check.py part 14 since T-0254): (pocket_x,
    shaft half-width). The lever's actuating point A lies 1.15 mm past the case's far end (the sheet's "(10.8)" from the
    hinge-end hole) and the lever is 12.8 long from the drawn hinge, so the pocket, its window and the plug run to whichever
    reaches further, plus the pocket clearance (`pocket_x_rd`). The compact solder lugs are 1.6 wide across x at 5.08 pitch,
    so the shaft takes the outer lugs' edges and 0.3 each side (`rd_shaft_x`)."""
    S = section()
    return S.pocket_x_rd, S.rd_shaft_x


def build_plug(cx=0.0):
    """The press-fit plug that closes a seated switch's window in the bin face once the switch is in (T-0165, T-0182),
    modelled where it sits for the tray at x = cx. The lever rests on its inner face; the nose's boss passes its hole."""
    S = section()
    (px0, px1), _ = _switch_room()
    p = box(cx + px0, cx + px1, -SHELL, S.PLUG_IN, *S.win)
    return p - _cyl_y(cx + S.press_x, S.sw_zc, -SHELL - 0.01, S.PLUG_IN + 0.01, S.PLUG_HOLE / 2)


def seated_switch(cx=0.0, slide=0.0):
    """The seated switch (Omron D2F-01FL, cad/bought/d2f.py) where it sits for the tray at x = cx: (case, lever).

    The case lies with its lever toward the bin face (the model's +z is -y here) and its holes upright. The lever is
    drawn where the tray puts it (T-0254, as T-0228 read the sheet): pressed by the M2 x 8 nose's point at the nearest
    setting (`rd_tip[0]`, a switch at OP 8.3 set with the 0.15 mm feeler) when the tray is shut (slide 0), or at its own
    free position (d2f.FREE_DEG, the page's) when the tray is out by more than the nose's reach. It never rests on the
    plug: A at rest stands at most FP max. (10) over the datum, 1.05 mm inside the plug's face."""
    from build123d import Rot
    d2f = _d2f()
    S = section()
    at = Pos(cx + S.sw_x0 + d2f.LENGTH / 2, S.sw_yc, S.sw_zc) * Rot(90, 0, 0)
    hz, t, u = d2f.HINGE[2], d2f.LEVER_T, S.press_x - S.hinge_x       # heights are above the datum, in the switch's frame (+z = bin -y)

    def solve(f, want):
        lo, hi = -0.6, 1.2                                           # radians; f rises with the angle over this range
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if f(mid) < want else (lo, mid)
        return (lo + hi) / 2
    a_rest = math.radians(d2f.FREE_DEG)                                                                     # free, as the page draws it
    a_nose = solve(lambda a: hz + u * math.tan(a) + t / math.cos(a), S.sw_yc - (S.rd_tip[0] - slide))      # outer face on the nose's point
    a = min(a_rest, a_nose)                                          # the nose only ever pushes the lever toward the case
    lever = at * Pos(*d2f.HINGE) * Rot(0, -math.degrees(a), 0) * d2f.lever()
    return at * d2f.body(), lever


def nose(cx=0.0, slide=0.0):
    """The M2 x 8 cup-point grub screw that is the nose (T-0228; was M2 x 6), at the nearest setting, drawn at its tapping
    size (the thread it cuts is the plastic's): where its point touches the lever with the tray shut (`rd_tip[0]`)."""
    S = section()
    y1 = S.rd_tip[0]
    return Pos(0, -slide, 0) * _cyl_y(cx + S.press_x, S.sw_zc, y1 - S.NOSE_RD[1], y1, TAP_M2 / 2)


def _seat(axis, x, y, z, sign):
    """A magnet seat: a blind hole SEAT_D across and SEAT_T deep, its mouth on the plane through (x, y, z) square to
    `axis` ("y" or "z"), going in the direction `sign` (+1 or -1) along that axis."""
    r = SEAT_D / 2
    if axis == "z":
        return _cyl_z(x, y, *sorted((z, z + sign * SEAT_T)), r)
    return _cyl_y(x, z, *sorted((y, y + sign * SEAT_T)), r)


def _cyl_z(x, y, z0, z1, r):
    from build123d import Cylinder
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def _cyl_y(x, z, y0, y1, r):
    from build123d import Cylinder, Rot
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(r, y1 - y0)


def build_back(first=False):
    """Back cover (ADR-0018): the whole rear wall of one bin column, base to lid, lifted off by hand.

    Its foot stands on the base's rear wall, on the two tongues that held the old back panels; nothing else carries it.
    At its head two bosses bear on the top guide rail's back face and hold the two magnets that pull it there, opposite
    partners in keepers inside the rail's rear slot. It stops COVER_TOP_GAP under the lid, whose rear lip overlaps it on
    the inside. Off: pull the top back, lift it off the tongues. Modelled where the cover of column 0 stands.
    Between joint frames (ADR-0027, T-0251) it spans COVER_X; the starter's `first` column's starts at the tower.
    """
    p = box(FIRST_X0["back"] if first else COVER_X[0], COVER_X[1], Y_BACK, Y_BACK + SHELL, 0, COVER_TOP)
    for g in _grooves(PANEL_RUNS, 0):
        p -= g
    for x in BACK_MAG_X + (BACK_SENSE_X,):        # the pairs' two bosses and the sensing magnet's (T-0270)
        p += box(x - BOSS_W / 2, x + BOSS_W / 2, Y_BACK - BOSS_PROUD, Y_BACK, RAIL_ZC - BOSS_H / 2, RAIL_ZC + BOSS_H / 2)
        p -= _seat("y", x, RAIL_BACK, RAIL_ZC, +1)
    return p


def build_keeper():
    """The printed keeper that holds a magnet inside a slot of the top guide rail, as it prints: hole up, back on the plate.

    It slides into the rail's slot from the rail's end before the rail is seated and is glued at its mark (assembly
    guide). The magnet's pull presses it onto the inside of the slot's lips, KEEPER_CLEAR from the magnet's face. The
    same piece serves the top slot (lid plates) and the rear slot (back covers): see `keeper_in_place()`. Its flanks
    follow the slot's 45 degree taper, so it also prints without support.
    """
    length, width, deep = KEEPER
    straight = 1.6 - KEEPER_CLEAR                  # the cavity's straight wall under the lips, less the clearance at the face
    half, back = width / 2, width / 2 - (deep - straight)
    k = prism_x([(-back, 0), (back, 0), (half, deep - straight), (half, deep), (-half, deep), (-half, deep - straight)],
                -length / 2, length / 2)
    return k - _seat("z", 0, 0, deep, -1)


def keeper_in_place(slot):
    """A keeper at x = 0 in the top guide rail's `top` or `rear` slot, in the wall frame."""
    k = build_keeper()
    if slot == "top":          # under the top slot's lips, hole up toward the lid
        return Pos(0, GUIDE_Y, NZ * H - RAIL_LIP - KEEPER_CLEAR - KEEPER[2]) * k
    from build123d import Rot  # behind the rear slot's lips, hole toward the back cover
    return Pos(0, RAIL_BACK - RAIL_LIP - KEEPER_CLEAR - KEEPER[2], RAIL_ZC) * Rot(-90, 0, 0) * k


def build_reed_holder():
    """The clip that holds a back cover's reed in the top rail's rear slot, as it prints: slot floor on the plate (T-0308).

    The reed is pushed into the tunnel from the right, between the two arms there, its leads trailing out the same way
    toward the joint frame's post. The clip is then pushed into the slot from behind: each barb's lower slope bends its
    arm in, and it springs out under the lip. The ears pinched together let it out again; pulled straight out, the
    barbs' 45 degree upper slopes do. x = 0 is the reed's centre, y = 0 the slot's middle, z = 0 its deepest face.
    """
    top, tip = RH_DEEP - RH_TOP, RH_DEEP + RH_PROUD
    under = RH_DEEP - RAIL_LIP - 0.1               # 3.5: a barb's upper face, 0.1 under the lips like a keeper's
    axis = RH_DEEP - BACK_REED_DEPTH               # 2.0: the reed's axis, where cover_sensor.py has it
    r = REED_SEAT_W / 2
    k = box(*RH_X, -RH_HALF, RH_HALF, 0, top)
    k -= box(RH_X[0] + RH_END_T, RH_X[1] + 1, -r, r, axis - r, axis + r)     # 0.4 mm floor under the reed, 1.5 mm roof over it
    ridge = RH_BOSS[0] - RH_BOSS_GAP               # the fixed ridge on the boss's left: also what a firm pull holds
    k += prism_y([(RH_X[0], top - 0.5), (ridge, top - 0.5), (ridge, tip - RH_LEAD), (ridge - RH_LEAD, tip), (RH_X[0], tip)],
                 -RH_HALF, RH_HALF)
    slot, out = RAIL_SLOT / 2, RAIL_SLOT / 2 + RH_BARB
    barb = [(RH_HALF - 0.5, 0), (RH_HALF, 0), (out, 1.8), (out, under - RH_BARB), (slot, under), (RH_HALF - 0.5, under)]
    for sy in (1, -1):
        ya, yb = sorted((sy * RH_HALF, sy * (RH_HALF - RH_ARM_T)))
        side = _ccw([(sy * y, z) for y, z in barb])
        k += box(RH_X[1] - 0.5, RH_ENDS[1], ya, yb, 0, top)
        k += box(RH_ENDS[0], RH_X[0] + 0.5, ya, yb, 0, top)
        k += prism_x(side, RH_ENDS[1] - RH_BARB_L, RH_ENDS[1]) + prism_x(side, RH_ENDS[0], RH_ENDS[0] + RH_BARB_L)
        ear = RH_BOSS[1] + RH_BOSS_GAP
        k += prism_y([(ear, top - 0.5), (RH_ENDS[1], top - 0.5), (RH_ENDS[1], tip), (ear + RH_LEAD, tip), (ear, tip - RH_LEAD)], ya, yb)
        k += box(RH_ENDS[0], RH_ENDS[0] + RH_BARB_L, ya, yb, top - 0.5, tip)
    return k


def reed_holder_in_place():
    """The reed holder in the top guide rail's rear slot, in the wall frame of column 0."""
    from build123d import Rot
    return Pos(BACK_REED_X, RAIL_BACK - RH_DEEP, RAIL_ZC) * Rot(-90, 0, 0) * build_reed_holder()


def reed_holder_pinched(squeeze=RH_BARB + 0.05):
    """The room the holder in place takes with its ears pinched together: its outline cut back to what still passes the mouth
    (an arm bends, so this is the envelope of the bent shape at its barbs, not the bent solid)."""
    half = RAIL_SLOT / 2 + RH_BARB - squeeze
    return reed_holder_in_place() & box(-W, 2 * W, 0, D + CORRIDOR, RAIL_ZC - half, RAIL_ZC + half)


def back_reed_wire_room(c):
    """The way the back reed's two loop wires take in column c (ICD-02 section 6: 3.0 x 1.5 mm, side by side): along the
    mouth of the rear slot, in front of the right-hand keeper, then out to the post's channel at the seam. Two boxes."""
    w = 2 * WIRE_D + WIRE_CLEAR
    xs = (c + 1) * W
    return [box(c * W + BACK_REED_X + RH_ENDS[1], xs, RAIL_BACK - CH_DEEP, RAIL_BACK, RAIL_ZC - w / 2, RAIL_ZC + w / 2),
            box(xs - w / 2, xs + w / 2, RAIL_BACK - CH_DEEP, Y_BACK + CH_DEEP, RAIL_ZC - w / 2, RAIL_ZC + w / 2)]


def _tab(side):
    """One hook tab under the strut (frame frame: seam at x = 0, strut underside at z = 0), `side` -1 or +1."""
    x_in, x_out = SLOT_X[0] + TAB_FIT, FRAME_HALF
    pts = [(side * x_in, 0.0), (side * x_out, 0.0), (side * x_out, -TAB_DOWN), (side * (x_in + TAB_DOWN), -TAB_DOWN)]
    return prism_y(_ccw(pts), SLOT_Y[1] - TAB_T, SLOT_Y[1])


def build_frame():
    """The joint frame's piece that stays on the wall (P-031; ADR-0027 section 2 and Amendment 4, T-0251, T-0332), modelled
    as it sits: the seam at x = 0, the strut's underside (the lids' plane, z 200) at z = 0, y as the wall.

    Post: POST_T deep in the back covers' plane, standing on the two bases' rear walls. From its head a plate as thick as
    the lids runs forward over the top guide rail to JOINT_Y, FRAME_HALF either side of the seam; under it the rib and the
    snap that hold the rail (`frame_wedges()`, `frame_snap()`), its front end is the lap `build_strut()` is
    screwed onto. Holds no magnet: it is not a cover.
    """
    f = box(-FRAME_HALF, FRAME_HALF, JOINT_Y, FRAME_Y1, 0, LID_T)
    f += box(-FRAME_HALF, FRAME_HALF, Y_BACK, FRAME_Y1, -NZ * H, 0)
    g0, g1 = JOINT_GROOVE
    f -= box(-FRAME_HALF - 1, FRAME_HALF + 1, JOINT_LAP[0] - 1, JOINT_LAP[1], JOINT_Z, LID_T + 1)
    f -= box(-FRAME_HALF - 1, FRAME_HALF + 1, g0, g0 + JOINT_BACK + JOINT_RIDGE[0] + JOINT_FIT, g1, JOINT_Z + 1)
    for x, y in JOINT_SCREWS:
        f -= _cyl_z(x, y, -0.01, JOINT_Z + 0.01, TAP_M2 / 2)
    for part in frame_wedges():
        f += part
    pocket, legs = frame_snap()
    f -= pocket
    for leg in legs:
        f += leg
    for cut in frame_channels():
        f -= cut
    pocket, bars = plug_pocket()
    f -= pocket
    for bar in bars:
        f += bar
    return f


def build_strut():
    """The joint frame's front piece (P-033; ADR-0027 Amendment 4, T-0332), in the same frame as `build_frame()`.

    It lies on the two top bins' fronts and on the post's plate, two screws through the lap. Hook: a tab under its front end at each side of the seam,
    down through the slot in each top bin's lintel plate (SLOT_X, SLOT_Y); the mast's backward push, which reaches it
    through the groove's face on its ridge, pulls it back, and the tabs bear on the slots' rear faces (y 14.4), which are the hollow
    lintel's rear wall. Over the cap the right tab hangs free in the cap's room, in front of the beam tip (ADR-0027: the
    same pieces at every joint). With its two screws out it lifts straight up."""
    y1 = JOINT_GROOVE[0] + JOINT_BACK
    f = box(-FRAME_HALF, FRAME_HALF, FRAME_Y0, JOINT_LAP[0] - JOINT_FIT, 0, LID_T)
    f += box(-FRAME_HALF, FRAME_HALF, JOINT_LAP[0] - JOINT_FIT, JOINT_LAP[1] - JOINT_FIT, JOINT_Z, LID_T)
    f += box(-FRAME_HALF, FRAME_HALF, y1, y1 + JOINT_RIDGE[0], JOINT_Z - JOINT_RIDGE[1], JOINT_Z)
    for x, y in JOINT_SCREWS:
        f -= _cyl_z(x, y, JOINT_Z - 0.01, LID_T + 0.01, JOINT_HOLE / 2)
    for side in (-1, 1):
        f += _tab(side)
    for side in (-1, 1):                                                     # the Z home line under the strut (T-0253)
        f -= lead_in(side * FRAME_HALF, -side, 0.0, ZH_LEAD)
    return f - box(-CH_W["strut"] / 2, CH_W["strut"] / 2, LID_REED_Y - CH_W["strut"] / 2, JOINT_Y, -0.01, CH_DEEP)


def joint_screws():
    """The strut's two screws in place (frame frame), thread and head: bought (F-007), not drawn in the wall."""
    return [_cyl_z(x, y, LID_T - JOINT_SCREW_L, LID_T, 1.0) + _cyl_z(x, y, LID_T, LID_T + PAD_HEAD[1], PAD_HEAD[0] / 2) for x, y in JOINT_SCREWS]


def frame_channels():
    """The cover loop's channels in the piece that stays (T-0270), frame frame; the strut's own runs on in front of it.
    Both centred on the seam, between the two hook tabs (whose roots start 2.2 mm out): along the underside from over the
    lintel's channel (y LID_REED_Y) to the post, passing under the joint, and down the post's front face (the machine's
    inside, behind the corridor) to the top of the plug's pocket (`plug_pocket()`), CH_W["post"] wide (4.2 mm; two wires run in it). The back
    reed's two wires leave the post's channel at the rail's centre height and cross the 2 mm to the rail's rear slot in the
    open. Over the rail the channel is a tunnel above the rib, through the snap's legs. On the post's back face a channel
    joined to the inside would be a line of sight into the machine (verify())."""
    ws, wp = CH_W["strut"] / 2, CH_W["post"] / 2
    strut = box(-ws, ws, JOINT_Y - 0.01, Y_BACK + CH_DEEP, -0.01, CH_DEEP)
    post = box(-wp, wp, Y_BACK - 0.01, Y_BACK + CH_DEEP, -NZ * H + PLUG_SOLE + PLUG_POCKET[2] - 0.01, 0.01)
    return [strut, post]


def plug_pocket():
    """The room for the loop's plug and its folded lead in the post's foot (T-0309), frame frame: (cut, bars).

    PLUG_POCKET, open to the front, over a sole with a notch for the lead that comes up the base's rear wall. Its left side is
    open too, but for the lip at the back: the back cover's edge closes it. The right side runs out at 45 degrees toward the
    front, because the frame prints on its left face; the post's channel opens onto that slope at the pocket's top. The bars
    are fixed at their right ends and print as uprights from the plate. Between a bar and the lip 1.8 mm is open: a wire goes
    in behind the bar there, one at a time, and the back cover then closes that way out."""
    wide, deep, tall = PLUG_POCKET
    x0, x1, y0, y1, foot = -FRAME_HALF, -FRAME_HALF + wide, Y_BACK, Y_BACK + deep, -NZ * H
    z0 = foot + PLUG_SOLE
    cut = _prism_z([(x0 - 0.01, y0 - 0.01), (x1 + deep + 0.01, y0 - 0.01), (x1, y1), (x0 + PLUG_LIP[0], y1), (x0 + PLUG_LIP[0], y0 + PLUG_LIP[1]),
                    (x0 - 0.01, y0 + PLUG_LIP[1])], z0, z0 + tall)
    mid, (nw, nd) = BASE_CH_X - W, PLUG_NOTCH_FOOT
    cut += box(mid - nw / 2, mid + nw / 2, y0 - 0.01, y0 + nd, foot - 0.01, z0 + 0.01)
    return cut, [box(x0, x1 + deep, y0, y0 + PLUG_BAR_T, foot + a, foot + b) for a, b in PLUG_BARS]


def frame_wedges():
    """The rib under the plate's rear end (ADR-0027 section 2, T-0252), frame frame (seam at x = 0, underside z = 0): it stands
    down in the top guide rail's top slot from FRAME_HALF left of the seam to SEAM_TONGUE right of it, so it is in the slot of
    both rail ends at a seam. Two wedge lengths line the ends up (the slot's lips sit on their flanks: no play across), and
    between them the snap's legs (`frame_snap()`), straddling the seam, hook under the lips of both ends and hold them up
    against the lids' weight. The same frame at every column edge: at x 216 the starter's piece runs on under it, and at the
    last edge the part right of the seam stands in free air in the cap's room."""
    return [_wedge(a, b, 0.0, yc=GUIDE_Y, up=-1) for a, b in
            ((-FRAME_HALF, SNAP_X[0] - SNAP_SHELF - SNAP_ROOM - 0.1), (SNAP_X[1] + SNAP_ROOM + 0.6, SEAM_TONGUE))]


def frame_snap():
    """(the pocket, [two legs]) of the frame's snap, frame frame (T-0332). The legs hang from SNAP_ROOT up in the plate, so each
    is SNAP_ROOT + SNAP_SHELF = 6 mm from root to barb. Printed flat on its left face the frame would have to start the legs
    in mid air: their left edge and the pocket's slope at 45 degrees instead, so both grow out of the plate."""
    x0, x1, tip = SNAP_X[0], SNAP_X[1], SNAP_SHELF + 2.4
    edge = lambda z, more=0.0: x0 - SNAP_SHELF - z - more                    # the left edge's x at height z: x0 at the shelf
    pocket = prism_y(_ccw([(edge(0, SNAP_ROOM), -0.01), (x1 + SNAP_ROOM, -0.01), (x1 + SNAP_ROOM, SNAP_ROOT), (edge(SNAP_ROOT, SNAP_ROOM), SNAP_ROOT)]),
                     GUIDE_Y - SNAP_REACH, GUIDE_Y + SNAP_REACH)
    side = prism_y(_ccw([(edge(-tip), -tip), (x1, -tip), (x1, SNAP_ROOT + 0.01), (edge(SNAP_ROOT + 0.01), SNAP_ROOT + 0.01)]), GUIDE_Y - 5, GUIDE_Y + 5)
    out, inn = SEAT_RIB_W / 2, SEAT_RIB_W / 2 - SNAP_T
    prof = [(inn, SNAP_ROOT + 0.01), (out, SNAP_ROOT + 0.01), (out, -SNAP_SHELF), (SNAP_REACH, -SNAP_SHELF), (SNAP_REACH, -SNAP_SHELF - 0.6), (inn + 0.5, -tip), (inn, -tip)]
    return pocket, [prism_x([(GUIDE_Y + s * y, z) for y, z in prof], edge(SNAP_ROOT + 1), x1) & side for s in (-1, 1)]


def snap_leg_strain(thick=None, give=None, length=None):
    """% strain at the root of a frame's snap leg as it passes the narrowest slot's lips: a cantilever of one thickness,
    1.5 t d / L2. Its width grows toward the root as drawn, which lowers the real figure."""
    t = SNAP_T if thick is None else thick
    d = SNAP_REACH - RAIL_SLOT / 2 if give is None else give
    return 150.0 * t * d / (SNAP_ROOT + SNAP_SHELF if length is None else length) ** 2


def snap_strains():
    """{seat: (% strain at the root as the narrowest slot's lips pass, its limit)} for every seat that holds a rail with a snap
    (T-0332, T-0333), with the rail as far to one side as its seat lets it stand, so one leg gives way for both (the frame's
    wedges leave it no such play). A seat with a new kind of snap gets a row here; `verify()` holds every row to its limit."""
    half = (BOW_FROM_STOP[1] - BOW_FROM_STOP[0] - BOW_BARB_L) / 2            # a strip's free length each side of its barb
    lip = RAIL_SLOT / 2
    aside = lip - SEAT_RIB_W / 2                                             # 0.2: the play of a saddle's rib in the slot
    return {"joint frame": (snap_leg_strain(), SNAP_STRAIN_MAX),
            "base saddles": (snap_leg_strain(SADDLE_LEG_T, SADDLE_REACH + aside - lip, SADDLE_ROOT + SEAT_SHELF), SNAP_STRAIN_MAX_UP),
            # a strip held at both ends is, each side of the barb, a cantilever whose tip may not turn: 3 t d / L2, twice the leg's
            "tower socket": (2 * snap_leg_strain(BOW_T, BOW_REACH + SOCKET_Y_PLAY - lip, half), SNAP_STRAIN_MAX)}


def frame_x():
    """The seams that carry a joint frame: every bin column's right edge, the last one against the cap."""
    return [(c + 1) * W for c in range(P.BLOCKS_WIDE)]


def build_lid(width=W, end=False, first=False, framed=False):
    """A lid plate over one bin and its corridor (or over an end module). Modelled as it sits: underside at z = 0.

    A cover (ADR-0018): it lifts straight up. A bin's lid lies on the bin's front at the front and on the top guide
    rail's top face at the back (no longer on back panels); a rib in the rail's top slot steadies the rail and locates
    the lid across, a lip behind the rail overlaps the back covers' heads, and two magnets over the rail's top slot
    pull it down onto partners in keepers under the slot's lips. An end module's lid lies on its segment's three walls
    and (the tower's) on the rail, located by the walls' tongues; its two magnets sit over a boss on the outer wall
    (`build_end`). The cap's has no rail under it since T-0252, so no rib.

    Between joint frames (ADR-0027, T-0251): a bin's lid spans COVER_X of its column, the starter's `first` column's from
    the tower (x 0) to the frame; the cap's (`framed`) stops COVER_SEAM short of the last frame's strut.
    """
    x0, x1 = (0.0, width - FRAME_HALF - COVER_SEAM if framed else width) if end else \
        (FIRST_X0["lid"] if first else COVER_X[0], COVER_X[1])
    lid = box(x0, x1, -SHELL, Y_BACK + SHELL, 0, LID_T)
    for g in _grooves(_end_runs(width, framed) if end else BIN_FRONT_RUNS, 0):
        lid -= g
    for xa in (([] if framed else [width / 2 - 10]) if end else [x - 10 for x in SADDLE_X]):   # no rail under the cap (T-0252)
        lid += _rail_rib(xa, xa + 20, GUIDE_Y, 0, up=-1)                    # steadies the rail; the socket and frames carry it
    for x, side in ([(x1, -1)] if end else [(x0, 1), (x1, -1)]):         # the Z home line: every edge it crosses (T-0253)
        at_tower = (end and not framed) if side < 0 else first             # the two edges at the tower's seam (T-0460)
        lid -= lead_in(x, side, 0.0, ZH_LEAD_TOWER if at_tower else ZH_LEAD)
    if end and not framed:                                                  # the tower lid: the recess the stop lies in
        lid -= Pos(TOWER, 0, 0) * stop_recess()
    if end:
        for y in END_MAG[1]:
            lid -= _seat("z", END_MAG[0], y, 0, +1)
    else:
        lid += box(x0, x1, LIP_Y0, LIP_Y0 + LIP_T, -LIP_H, 0)
        for x in LID_MAG_X:
            lid -= _seat("z", x, GUIDE_Y, 0, +1)
    lid -= _cyl_z(*sense_xy(end), -0.01, LID_SENSE_DEEP, SEAT_D / 2)        # the cover loop's sensing magnet (T-0270)
    return lid


def sense_xy(end=False):
    """(x, y) of a lid's sensing magnet in the lid's own frame: a bin lid's in its column, an end lid's from the outer face."""
    return (END_REED_IN + MAG_OFFSET, END_REED_Y) if end else (LID_SENSE_X, LID_REED_Y)


def _stop_plate_boxes(grow=0.0, z0=None, z1=None):
    z0 = NZ * H if z0 is None else z0
    z1 = NZ * H + HS_PLATE_T if z1 is None else z1
    return [box(xa - grow, xb + grow, ya - grow, yb + grow, z0, z1) for (xa, xb), (ya, yb) in (HS_TAB, HS_STEM, HS_BAR)]


def build_tower_stop():
    """The lift's stop in the tower (ADR-0016 Amendment 4 D4, T-0198, T-0228; drawn by T-0253), where it sits at its highest,
    in the bin frame: a plate HS_PLATE_T thick whose underside is the ceiling plane (z 200), lying in the tower lid's recess;
    its tab over the Z home switch, x -61.7 to -54.9 from y 178.8, both x-facing underside edges led in HS_LEAD at 45 degrees;
    a leg down the front of the pad on the tower socket's web, with two vertical slots. Two M3 screws through the slots
    into the pad hold it: at its highest they bear on the slots' lower ends (it cannot rise above the plane), and it can be
    lowered HS_DOWN onto the feeler at set-up. Prints plate-top down: the leg stands up, the lead-ins face up."""
    s = None
    for b in _stop_plate_boxes():
        s = b if s is None else s + b
    (lx0, lx1), (ly0, ly1), lz0 = HS_LEG
    s += box(lx0, lx1, ly0, ly1, lz0, NZ * H + HS_PLATE_T)
    for x in HS_SCREW_X:
        s -= stop_slot(x)
    (tx0, tx1), (ty0, ty1) = HS_TAB
    for x, side in ((tx0, 1), (tx1, -1)):
        s -= lead_in(x, side, NZ * H, HS_LEAD, y=(ty0 - 0.5, ty1))
    return s


def stop_slot(x):
    """One of the leg's two slots, through the leg along y: HS_SLOT_W across, end centres HS_SLOT_C (stop at its highest)."""
    (_, _), (ly0, ly1), _ = HS_LEG
    r, (c0, c1) = HS_SLOT_W / 2, HS_SLOT_C
    return box(x - r, x + r, ly0 - 0.01, ly1 + 0.01, c0, c1) + _cyl_y(x, c0, ly0 - 0.01, ly1 + 0.01, r) + \
        _cyl_y(x, c1, ly0 - 0.01, ly1 + 0.01, r)


def stop_screws():
    """The two M3 shanks where they sit (bin frame), from the leg's front face to their tips: for the travel check."""
    (_, _), (ly0, _), _ = HS_LEG
    out = None
    for x in HS_SCREW_X:
        c = _cyl_y(x, HS_SCREW_Z, ly0, ly0 + 8.0, HS_SCREW_D / 2)
        out = c if out is None else out + c
    return out


def stop_recess():
    """What the tower lid loses for the stop, in the bin frame with the lid's underside at z 0: the plate's outline grown
    HS_CLR, HS_RECESS deep, and the recess's two x-facing edges across the Z home line led in ZH_LEAD."""
    r = None
    for b in _stop_plate_boxes(HS_CLR, -0.01, HS_RECESS):
        r = b if r is None else r + b
    (tx0, tx1), _ = HS_TAB
    r += lead_in(tx0 - HS_CLR, -1, 0.0, ZH_LEAD) + lead_in(tx1 + HS_CLR, 1, 0.0, ZH_LEAD)
    return r


def stop_pad():
    """The pad on the front of the tower socket's web the stop's leg is screwed to (tower frame: outer wall at x = 0, the
    top segment's underside at z = 0), less its two pilot holes, which go on through the web. Its underside slopes 45
    degrees down to the web, so it prints without support."""
    (lx0, lx1), _, _ = HS_LEG
    y0, y1, z_web, z_front = HS_PAD
    lv = (NZ - 1) * H
    top = H - 2.0                                   # the web's top (_rail_socket)
    p = prism_x([(y1, z_web - lv), (y1, top), (y0, top), (y0, z_front - lv)], lx0 + TOWER, lx1 + TOWER)
    holes = None
    for x in HS_SCREW_X:
        h = _cyl_y(x + TOWER, HS_SCREW_Z - lv, y0 - 0.01, y1 + SOCKET_WALL + 0.01, HS_PILOT_D / 2)
        holes = h if holes is None else holes + h
    return p, holes


def stop_travel(step=0.05, reach=0.5):
    """How far the stop moves in z from where it is drawn before its slots meet the screws: (up, down), found by moving the
    drawn piece against the drawn screws. Holds the 'no higher than the plane, 1.5 down' of T-0198."""
    stop, screws = build_tower_stop(), stop_screws()

    def free(dz):
        return _common(Pos(0, 0, dz) * stop, screws) < 1e-4

    up = 0.0
    while free(round(up + step, 4)) and up < reach:
        up = round(up + step, 4)
    down = 0.0
    while free(-round(down + step, 4)) and down < HS_DOWN + reach:
        down = round(down + step, 4)
    return up, down


def _end_boss():
    """Boss on the inner face of an end segment's outer wall (drawn as the tower: outer wall at x = 0) holding the
    partners of its lid's two magnets. Its underside slopes 45 degrees to the wall, so it prints without support."""
    w, (y0, y1), drop = END_BOSS
    top = H - drop
    b = prism_y([(SHELL, top), (SHELL + w, top), (SHELL + w, top - 8.0), (SHELL, top - 8.0 - w)], y0, y1)
    for y in END_MAG[1]:
        b -= _seat("z", END_MAG[0], y, top, -1)
    return b


def _cone_x(x, y, z, d0, d1, length, sign):
    """A cone on the axis through (y, z), from x (diameter d0) to x + sign * length (diameter d1)."""
    from build123d import Solid
    return Solid.make_cone(d0 / 2, d1 / 2, length, Plane(origin=(x, y, z), x_dir=(0, 1, 0), z_dir=(sign, 0, 0)))


def _joint_male(xf, s):
    """What the left-hand base adds at its face x = xf (s = -1: its inside is toward -x): two pins, the latch arm with its
    barb, the bosses behind them. Returns (added, cut)."""
    add, cut = [], []
    xi = xf + s * SHELL                                                    # the wall's inner face
    for y, z in PIN_YZ:
        add.append(xbox(lambda v: xi + s * v, 0, PIN_BOSS_T, y - PIN_BOSS / 2, y + PIN_BOSS / 2, z - PIN_BOSS / 2, z + PIN_BOSS / 2))
        add.append(_cone_x(xf + s * 0.5, y, z, PIN_D0, PIN_D1, PIN_L + 0.5, -s))
    # the latch: an arm out through the neighbour's wall, a barb that hooks the inside of that wall, toward the front
    y0, y1 = LATCH_Y
    xo = xf - s * SHELL                                                    # the neighbour's inner face: the catch bears on it
    tip = xo - s * (LATCH_FLAT + LATCH_RAMP)
    add.append(xbox(lambda v: v, xi, tip, y0, y1, *LATCH_Z))
    barb = [(xo, y0), (xo, y0 - LATCH_BARB), (xo - s * LATCH_FLAT, y0 - LATCH_BARB), (tip, y0)]
    add.append(extrude(Plane.XY.offset(LATCH_Z[0]) * Polygon(*_ccw(barb), align=None), LATCH_Z[1] - LATCH_Z[0]))
    cut += _contact_seat(xf, s, "plug")
    return add, cut


def _joint_female(xf, s):
    """What the right-hand base has at its face x = xf (s = +1: inside toward +x): the sockets, the latch's window and the
    release hole in front of the barb. Returns (added, cut)."""
    add, cut = [], []
    xi = xf + s * SHELL
    for y, z in PIN_YZ:
        add.append(xbox(lambda v: xi + s * v, 0, PIN_BOSS_T, y - PIN_BOSS / 2, y + PIN_BOSS / 2, z - PIN_BOSS / 2, z + PIN_BOSS / 2))
        deep = SHELL + PIN_BOSS_T
        d_end = PIN_D0 + (PIN_D1 - PIN_D0) * deep / PIN_L                  # the pin's taper carried on through the boss
        cut.append(_cone_x(xf - s * 0.5, y, z, PIN_D0 + 2 * PIN_FIT + (PIN_D0 - PIN_D1) * 0.5 / PIN_L, d_end + 2 * PIN_FIT,
                           deep + 0.5, s))
    y0, y1 = LATCH_Y
    cut.append(xbox(lambda v: xf + s * v, -0.5, SHELL + 0.01, y0 - FIT, y1 + LATCH_BARB + 0.7,
                    LATCH_Z[0] - 0.5, LATCH_Z[1] + 0.5))
    xh = xf + s * (SHELL + LATCH_FLAT / 2 + 0.5)                           # in front of the barb's catch
    cut.append(_cyl_y(xh, sum(LATCH_Z) / 2, -SHELL - 0.5, 0.5, LATCH_HOLE_D / 2))
    cut += _contact_seat(xf, s, "socket")
    return add, cut


def _contact_seat(xf, s, half):
    """A seat through a joint wall and the frame behind it for one half of an Adafruit 5467 (ICD-02 section 7): a
    racetrack the flange's size from the face to the step its flange bears on, so the nose is flush with the face, then
    one the body's size through the rest, open behind for the cover loop's two wires (T-0202)."""
    y, z = CONTACT_YZ
    fy, fz, ft, ny, nz, nf = CONTACT_HALF[half]
    step = nf + ft
    out = [xbox(lambda v: xf + s * v, -0.5, step, y - fy / 2 - CONTACT_FIT, y + fy / 2 + CONTACT_FIT,
                z - fz / 2 - CONTACT_FIT, z + fz / 2 + CONTACT_FIT)]
    out.append(xbox(lambda v: xf + s * v, step - 0.01, CONTACT_DEPTH + 0.5, y - ny / 2 - CONTACT_FIT, y + ny / 2 + CONTACT_FIT,
                    z - nz / 2 - CONTACT_FIT, z + nz / 2 + CONTACT_FIT))
    return out


def contact_frame(xf, s):
    y, z = CONTACT_YZ
    fy, fz = max(h[0] for h in CONTACT_HALF.values()), max(h[1] for h in CONTACT_HALF.values())
    hy, hz = fy / 2 + CONTACT_FIT + 2.0, fz / 2 + CONTACT_FIT + 2.0
    return xbox(lambda v: xf + s * v, SHELL - 0.01, CONTACT_DEPTH, y - hy, y + hy, z - hz, z + hz)


def _wedge(x0, x1, z0, yc=TRACK_Y, up=1):
    """The wedge rib that stands in a rail's slot facing the plane z0 (`up` +1: the track rail's bottom slot, from below;
    -1: the top rail's top slot, from above): its foot is the slot's opening, its flanks meet the lips."""
    w0, z1 = RAIL_SLOT / 2, z0 + up * WEDGE_H
    return prism_x([(yc - w0, z0), (yc + w0, z0), (yc + WEDGE_TOP / 2, z1), (yc - WEDGE_TOP / 2, z1)], x0, x1)


def _seam_saddle(xf):
    """The saddle under the right-hand end of a base's rail piece (ADR-0027 section 2), the base's face at x = xf.

    Its tongue projects SEAM_TONGUE past the face over the next base's floor, so the next piece's first 12 mm lie on it,
    with one wedge rib in the slot of both pieces. Its underside rises at 45 degrees from the face: it prints without
    support and stays 0.5 mm off the next base's floor. The leaf, sprung up from a recess in the tongue, stands against
    the rail's end face and pushes the piece toward the tower; the next piece, pushed on, folds it into its recess.
    """
    y0, y1 = TRACK_Y - SADDLE_W / 2, TRACK_Y + SADDLE_W / 2
    x0, x1 = xf - SEAM_SADDLE_L, xf + SEAM_TONGUE
    s = prism_y([(x0, SHELL), (xf, SHELL), (xf, SHELL + 0.5), (x1, SHELL + 0.5 + SEAM_TONGUE), (x1, TRACK_Z0), (x0, TRACK_Z0)], y0, y1)
    xm = xf - SEAM_SADDLE_L / 2
    pocket, legs = saddle_snap(xm)                                         # the snap alone: wedges stand in for the plain rib
    s -= pocket
    for part in legs:
        s += part
    for a, b in ((x0, xm - PRONG_L / 2 - 1.0), (xm + PRONG_L / 2 + 1.0, x1)):
        s += _wedge(a, b, TRACK_Z0)
    s -= box(xf - 1.0, xf + LEAF_L, LEAF_Y[0] - 0.2, LEAF_Y[1] + 0.2, TRACK_Z0 - LEAF_RECESS, TRACK_Z0 + 0.01)
    s += leaf(xf)
    return s


def leaf(xf):
    """The leaf as printed and as it stands at the end of the line: its tip on the rail's end face at x = xf."""
    root, top = xf + LEAF_L, TRACK_Z0 + LEAF_RISE
    return prism_y([(root + 0.5, TRACK_Z0 - LEAF_RECESS), (root + 0.5, TRACK_Z0 - LEAF_RECESS + LEAF_T),
                    (xf, top), (xf, top - LEAF_T)], *LEAF_Y)


def leaf_zone(xf):
    """Where a leaf may be, raised or folded: a rail lying over it presses it flat (the fit checks leave it out)."""
    return box(xf - 1.0, xf + LEAF_L + 0.5, LEAF_Y[0], LEAF_Y[1], TRACK_Z0 - LEAF_RECESS, TRACK_Z0 + LEAF_RISE)


# --- the end cap's base (ADR-0027 Amendments 1 and 2, ICD-01 section 6; T-0191) ---------------------------------------
# Every figure is section_check.py's (blocks "T-0166" and "T-0180", through _rack.S), never retyped. `u` is the distance
# into the cap from its joint face (bin x = nx * W + u); the base is drawn as the tower (outer wall at x = 0), so x = CAP - u.
_S = _rack.S
STUB_TEETH = _S.STUB_TEETH                                    # 22 teeth, 68.9 mm [assumed design value] ICD-01 section 6
STUB_L = STUB_TEETH * _rack.PITCH
TRIP_U = -PX / 2 + _S.STRIKER_GAP                             # -31: the mast at the trip, from the cap's joint face
LEAF_U = TRIP_U + _S.WE_RD_TRIP_X                             # 69.5: the leaf's lever-side face [derived from assumed] ICD-01 section 6 (T-0255; was 69.8)
STRIKER = (LEAF_U, LEAF_U + _S.WE_RD_LEAF_T, _S.WE_Y - _S.WE_RD_LEAF_B / 2, _S.WE_Y + _S.WE_RD_LEAF_B / 2, _S.FLOOR_Z, _S.LEAF_TOP)   # u0, u1, y0, y1, z0, z1:
                                                              # 1.8 x 8 mm for the read lever (T-0255; T-0180 drew 2.0), y 229 to 237, floor (-67) to -10 [assumed design value]
# The leaf's front top corner is cut away (T-0305): the web that carries the cart's wall-end switch reaches y 230.1 and must shut
# the lower screw's slot (z -12.85 to -10.45, to x +98.1) where an unbent leaf stands at the hard stop. Everything cut is over the
# lever's tip A (z -15.95), so the leaf's loaded length, stiffness and stress are T-0255's.
LEAF_RELIEF = (230.9, -15.0)  # mm [assumed design value] y: the leaf starts here above z: 0.8 behind the web, the shoulder 0.95 over A
STOP_U = TRIP_U + _S.WE_RD_STOP_PAST + _S.TM_X1                     # 78.5: the stop face, 2.5 mm past the trip, where the mount's far side is
STOP_SIDE = math.sqrt(_S.STOP_AREA)                           # 8 mm square [assumed design value] T-0180; ICD-01 gives it no y or z:
STOP_FACE = (STOP_U, CAP - SHELL + 0.01, _S.TM_Y - STOP_SIDE / 2, _S.TM_Y + STOP_SIDE / 2, _S.TM_FACE_Z - STOP_SIDE, _S.TM_FACE_Z)
                                                              # centred on the motor's axis, level with the mount's 8 mm plate (z -50 to -42),
                                                              # whose far edge at +107 is the bumper (T-0191 judgment call)
STRIKER_CLEAR = (227.0, 239.0, -2.0)                          # y0, y1, z top: nothing else in the cap there (ICD-01 section 6)


def striker_box(face=0.0, z0=None):
    """The striker leaf as drawn, its corner relieved, for a cap whose joint face stands at x = `face` (bin frame)."""
    u0, u1, y0, y1, zb, z1 = STRIKER
    zb = zb if z0 is None else z0
    return box(face + u0, face + u1, y0, y1, zb, LEAF_RELIEF[1]) + box(face + u0, face + u1, LEAF_RELIEF[0], y1, zb, z1)


def cap_fit(width=None):
    """What the cap base carries in the trough (tower frame, base z): the rack stub from the joint face, the striker leaf
    standing from the floor, and the stop face on the inner wall. No rail, no saddle, no stop for the rail (T-0187)."""
    width = CAP if width is None else width
    u0, u1, y0, y1, z0, z1 = STRIKER
    s0, s1, sy0, sy1, sz0, sz1 = STOP_FACE
    return [Pos(width - STUB_L, 0, 0) * _rack.rack(teeth=STUB_TEETH, base_h=BASE_H, shell=SHELL),
            Pos(width - u0 - u1, 0, BASE_H) * striker_box(z0=SHELL - 0.01 - BASE_H),      # the same box either way round in x
            box(width - s1, width - s0, sy0, sy1, sz0 + BASE_H, sz1 + BASE_H)]


def build_base(width=W, end=None):
    """Base module: a tub under one bin and its corridor, or under an end module (drawn as the tower: outer wall at x = 0).

    Behind y = TROUGH_Y0 the sides that face another base are cut away down to the floor: one open trough along
    the whole wall for the track rail, its cart, the mast foot and the lift motor (ADR-0016). The rail drops onto
    saddles that touch only its underside, because the cart's wheels run along both of its sides.

    In front of the trough every face that meets another base carries the joint (ADR-0027 section 3, T-0187): a bin
    base has the male half on its right face and the female half on its left; the tower base the male half (its right
    face meets base 0), the cap base the female (drawn here at x = width, mirrored onto its left face). A bin base also
    carries the seam saddle at its right face: wedge rib and leaf for the next base's rail piece.
    """
    b = box(0, width, -SHELL, Y_BACK + SHELL, 0, BASE_H)
    b -= box(SHELL, width - SHELL, 0, Y_BACK, SHELL, BASE_H)
    for fx in ([lambda x: width - x] if end else [lambda x: x, lambda x: width - x]):       # sides that meet a neighbour
        b -= xbox(fx, 0, SHELL, TROUGH_Y0, Y_BACK, SHELL, BASE_H)                # the trough
        b -= xbox(fx, 0, SHELL, PORT[0], PORT[1], PORT[2], PORT[3])              # cable port
    faces = {None: [(width, -1, _joint_male), (0.0, 1, _joint_female)], "tower": [(width, -1, _joint_male)],
             "cap": [(width, -1, _joint_female)]}[end]
    for xf, s, joint in faces:
        b += contact_frame(xf, s)
        added, cut = joint(xf, s)
        for a in added:
            b += a
        for c in cut:
            b -= c
    for x in ([width - 30.0] if end == "tower" else [] if end else SADDLE_X):   # the tower base keeps its saddle at x -30 (B5)
        b += box(x - SADDLE_L / 2, x + SADDLE_L / 2, TRACK_Y - SADDLE_W / 2, TRACK_Y + SADDLE_W / 2, SHELL, TRACK_Z0)
        b = add_saddle(b, x - SADDLE_L / 2, x + SADDLE_L / 2, x)
    if end == "tower":
        b += _end_saddle(end)
    elif end == "cap":
        for part in cap_fit(width):                                         # stub, striker leaf, stop face (T-0191)
            b += part
    else:
        b += _seam_saddle(width)
        b += _rack.rack(base_h=BASE_H, shell=SHELL)                        # the track's rack curb (ADR-0027, T-0167)
    for cut in base_channels(end):                                         # the cover loop's wires (T-0309)
        b -= cut
    for t in _tongues(_end_runs(width, end == "cap") if end else BIN_FRONT_RUNS + PANEL_RUNS, BASE_H):
        b += t
    return b


# --- what stands in the bases (T-0183, from T-0089's layout in lanes/mech/base_layout.py) ---------------------------
# The layout's frame is the bin frame. A base piece is drawn with its floor's underside at z = 0 and its left face at
# x = 0 (the tower base: its outer wall at x = 0), so z_piece = z_bin + BASE_H and x_piece = x_bin - its offset.
# "base 1" and "base 2" in T-0089 are the bases under columns 0 and 1 here (base0, base1); an add-on column's base
# (base2 onward) keeps the plain `bin_base`: ADR-0027 section 4 leaves it empty but for the loop's moving lane.
FIT_RESERVE = 12.0            # mm kept clear along every face that meets another base, in front of the trough [assumed] T-0089
DECK_T = 2.0                  # mm deck, a plate of its own since T-0311 [assumed design value] T-0089
DECK_TOP = 23.0               # base frame: bin z -47, 20 mm over the inside floor (ADR-0027 section 4) [derived from assumed]
DECK_WALL_Y = (83.0, 85.0)    # mm the wall that carries the deck's front edge, floor to the deck's underside [assumed design value] T-0089
DECK_X = (SHELL + FIT_RESERVE, W - SHELL - FIT_RESERVE)       # 15 to 201: deck and deck wall stop short of the joint reserve
LOOP_LANES_Y = (85.0, TROUGH_Y0)  # mm the loop's notch through the facing side walls in front of the trough (y 85 to 128;
                                  # behind 128 the trough is open already) [assumed] ADR-0027 section 4
LOOP_FIX_X, LOOP_FIX_Y = 416.0, 94.2   # bin x of the chain's fixed end, its mouth, and the y its fixed run lies on [assumed design value] T-0406:
                              # base 2's left wall is whole at x 432, so ICD-02's x 425 leaves the tube no room to turn out of the chain
LOOP_TIES = ((400.5, 403.5), (406.5, 409.5))   # bin x of the slots in the board's deck for the two cable ties (S-076, 3/32 in) that
LOOP_TIE_Y = ((85.15, 86.65), (101.0, 103.4))     # hold the chain's end up under it, one either side of a chain 15 mm high: the rear one starts 0.7 mm under it [assumed design value]
LOOP_TOP = 21.0               # base frame: the deck's underside and the front of the notch's top, which rises at 45 degrees from
                              # there to the trough so it prints bare (T-0311); the chain is 17.4 mm on the 3 mm floor, 0.6 of air [derived]
# The deck is a separate plate, one in each starter base (T-0311). Printed with its base it was a 43 mm shelf in the air:
# the loop fills everything under it (y 85 to 153, 1 mm below the deck), so no rib, slope or foot can stand there. The plate
# prints flat, its seats up, lies on the deck wall and on one post behind each screw, and is held down in front of
# the wall by three M3 x 8 thread-forming screws. (bin x0, x1) of each post and its tab on the plate, then the screw's bin x, y:
DECK_POSTS = {"pi": ((15.0, 24.0, 19.5, 67.0), (140.5, 150.0, 146.0, 67.0), (190.0, 201.0, 195.0, 67.0)),
              "board": ((231.0, 239.5, 236.5, 72.0), (285.0, 297.0, 292.0, 72.0), (410.5, 417.0, 413.75, 72.0))}
                              # [assumed design value]: clear of the Pi, its USB-C and USB-A plugs, the pump's room and the
                              # board (its body ends at x 407.9); the last one is 6.5 mm wide, 1.95 mm of wall round its pilot
DECK_POST_Y0 = {"pi": 64.0, "board": 68.0}   # mm the posts' and tabs' front edge [assumed design value]
DECK_RIB_H = 6.0              # mm the stiffening ribs stand on the plate [assumed design value]: without them the board's deck sags
                              # half of its 1 mm over the chain under its own load (`lanes/cad/deck_sag.py`)
DECK_RIBS = {"pi": ((15.0, 201.0, 126.0, 128.0), (140.5, 142.5, 64.0, 128.0), (199.0, 201.0, 64.0, 128.0), (140.5, 201.0, 83.0, 85.0)),
             "board": ((231.0, 417.0, 126.0, 128.0), (231.0, 233.0, 68.0, 128.0), (285.0, 287.0, 68.0, 102.0), (285.0, 287.0, 116.0, 128.0),
                       (343.5, 345.5, 83.0, 105.0), (343.5, 345.5, 117.0, 128.0), (412.75, 414.75, 75.5, 128.0), (231.0, 417.0, 83.0, 85.0))}
                              # bin x0, x1, y0, y1: along the rear edge, back from each screw but the Pi's front left one (the Pi's own
                              # board stiffens that end), and along the deck wall where nothing stands over it. The board deck's two ribs beside the valve
                              # are open down to the plate where its tubes pass (T-0562), 14 and 12 mm wide, 2.5 mm or more each side of the tube; the plate's
                              # own load bends it 0.09 mm instead of 0.08 (`lanes/cad/deck_sag.py`)
DECK_SCREW = (3.4, 2.6, 7.0)  # mm clearance in the plate, pilot in the post, pilot depth: an M3 x 8 goes 6 mm in [assumed]
PI_SHELF = (15.0, 110.0, 67.0, DECK_WALL_Y[0])   # x0, x1, y0, y1 in base 1 [T-0089 had y0 60: 67 leaves the regulator
                                                 # its 58.4 mm in front of it (T-0552; was 64); the Pi's front holes are at y 73.5]
PI_HOLES = [(21.0, 73.5), (79.0, 73.5), (21.0, 122.5), (79.0, 122.5)]   # bin x, y: the Pi 4's 58 x 49 holes 3.5 mm in from
                              # its SD-card end and its long edges, body x 17.5 to 102.5, y 70 to 126, rotation 0 (T-0089)
                              # [verified: the Pi's own pattern, finding T-0159]
PI_STANDOFF = (6.0, 3.0, 2.2)  # mm boss diameter, height, pilot for an M2.5 x 6 screw [assumed]; 3 high since T-0412: with 2 the
                              # tips came out 0.5 mm under the deck, half of its air over the chain
SENSOR_C = (162.5, 107.5)     # bin x, y: the vacuum sensor's centre on base 1's deck [derived: T-0089]
SENSOR_HOLES = 20.32          # mm a 1 x 1 in Qwiic board's corner holes, 0.1 in from each edge: two on a diagonal [assumed]
SENSOR_BOSS = (5.0, 3.0, 2.2) # mm diameter, height, M2.5 pilot [assumed]; 3 high for the same reason (T-0412)
REG_BODY = (47.0, 137.0, 7.0, 65.4)   # bin x0, x1, y0, y1: the 5 V regulator (S-057, Mean Well DDR-15G-5: 90 x 58.4 x 17.5 mm over its
                              # DIN-rail feet, each +/- 0.5 [verified: cad/bought/ddr15g5.py SHEET, 2026-12-30]) laid flat (ADR-0019), its printed face to
                              # the FRONT, the input's end at the left, the feet at the back (T-0552; was 54.5 deep, from x 50)
REG_FEET = 2.0                # mm two rails it lies on: air under it (RK-11, T-0089's 2 mm)
REG_STOP = (3.0, 10.0, 0.5)   # mm a stop's thickness, height, clearance to the case [assumed]: the maker's +/- 0.5 on a length, both sides together 1.0
REG_FRONT = (44.5, 39.5, 28.4, 33.4)   # mm two front stops: from the case's middle (outer, inner), bin y0, y1. They stand in the case's own
                              # steps, 0.8 in front of the faces its terminal screws are in (y 34.2, scaled off the drawing) and beside the
                              # screws, so the floor wire lane stays free and the case cannot lie the other way round (T-0552)
REG_SIDE = (54.5, 60.5)       # bin y0, y1 of the stop beside the input's end: behind the wires' holes, in front of the rail's spring tab (y 61.5
                              # to 65.4, 2.2 past the end). At the output's end the stop runs on to the back, so a case turned end for end meets it
LEVER_CELL = (12.2, 21.0, 8.0, 1.6)   # mm one lever connector's cell (width, depth, wall height) and the comb's wall [assumed design value].
                              # The connector stands on its closed end, its wires going in from above (T-0478): lying flat, a
                              # 221-413 is wider than the cell and the comb's wall would stand in front of its holes
LEVER_BODY = {"221-412": (13.2, 8.4, 18.8), "221-413": (18.7, 8.3, 18.6)}   # mm width, height, depth from the wires' side to the closed end [verified:
                              # https://www.farnell.com/datasheets/4592254.pdf and https://www.farnell.com/datasheets/2022268.pdf, 2026-12-27]
LEVER_WIRE = 20.0             # mm above a standing connector for its wires to turn over [assumed], as lanes/mech/base_layout.py
LEVER_RACKS = {"pi": (152.0, 30.0, 3, 0), "board": (233.0, 94.0, 3, 1)}   # bin x0, y0, cells, on the deck (1) or the floor (0) [assumed design value]
                              # The deck's comb stands against its left rib (T-0562; was x 238): the pump's tube turns into the valve between
                              # the comb and the motor cables' coil, and 10 mm, the least bend its maker allows, needs that room
BOARD_AT = (304.125, 10.0)    # bin x, y of the control board's corner at its POWER end and terminal edge: long side along x,
                              # terminals and endstop sockets to the front, power toward the jack [derived: T-0089 body box]
BOARD_HOLES = [(23.39, 67.03), (85.55, 67.23), (5.53, 32.05), (101.22, 2.56)]   # the four outer holes, from that corner
                              # [verified: ICD-02 section 7, the maker's SIZE drawing read in CI, T-0159]
BOARD_UNDER = 7.0             # mm the board's underside above the PLA floor (RK-11, T-0089) [assumed least gap]
TRAY_RECT = (302.0, 410.0, 8.0, 82.0)          # bin x0, x1, y0, y1 of the PETG board tray's plate [assumed design value]
TRAY_T = 2.0                  # mm plate
TRAY_STANDOFF = (7.0, 2.6)    # mm standoff diameter; pilot for an M3 thread-forming screw (as T-0144's frame) [assumed]
TRAY_SCREWS = [(294.5, 60.0), (413.2, 12.6)]   # bin x, y: two M3 x 8 (F-006) through an ear beside each end of the board, on a diagonal
                              # (T-0412; T-0183 had them under the board, where no driver reaches). The right one stands at the board's
                              # corner hole, where no connector can be; the left one in front of the deck's post, clear of the pump
TRAY_BOSS = (7.6, 5.7)        # mm the ear's round boss: diameter, height over the floor. 5.7 of boss and 2.5 of pilot take the 8 mm
                              # screw with 0.2 to spare; its thread holds in the floor's 2.3 mm [assumed design value]
TRAY_SCREW = (3.4, 2.6, 2.5)  # mm clearance in the tray, pilot in the floor, pilot depth (0.5 mm of floor left) [assumed]
PUMP_BODY = (27.0, 61.0)      # mm the pump across and front to back (S-007, Kamoer KVP04) [verified: https://shop12456.sfstatic.io/upload_dir/shop/slangepumper/catalogues/Kamoer-OEM-Catalogue-2025.pdf, 2026-12-29]
PUMP_AT = (262.5, 41.5)       # bin x, y: its middle; the motor's end to the front, the ports to the back (T-0089)
PUMP_ROUND = (24.0, 27.0)     # mm it is round from end to end, no flat under it: the motor in front, the head behind [verified: https://robu-prod-media.s3.ap-south-1.amazonaws.com/uploads/2021/12/kamoer-catalog-1-32-92.pdf, 2027-01-01]
                              # printed p. 48 (T-0566, cad/bought/kvp04.py). Behind the head, from y 63, there is nothing but the two ports
PUMP_FEET = [(253.5, 20.0), (271.5, 20.0), (253.5, 55.0), (271.5, 55.0)]   # bin x, y: rubber feet, two under the motor (y 12.5 to 31.5), two under the head
                              # (y 31.5 to 63), each whole under its round and touching it on the plastic between the two seals. It lies between them as in a V (T-0566)
FOOT_SEAT = (8.8, 12.4, 1.5)  # mm collar inside and outside diameter, depth: the 8 mm foot (S-072) with 0.4 a side [assumed fit]
PUMP_UP = 6.0                 # mm the pump's lowest line over the floor: RK-11 asks 5 (T-0089); 6 keeps the suction port, 9 over the axis, in line with its tube, which clears the deck's rib by 0.5 (T-0566)
FOOT = (8.0, 4.0, 1.0)        # mm the rubber foot across and tall [verified: https://www.adafruit.com/products/550, 2026-12-11], its round-off [assumed] (cad/bought/bumper_foot.py)
STRAPS = [((295.0, 335.0), (100.0, 122.0)), ((357.2, 387.8), (106.9, 115.1))]   # places of the valve and the tee on base 2's deck [derived: T-0089];
                              # 6 mm further back since T-0456, so that the coil below has the deck's front edge.
                              # Only the tee is tied: the valve stands in the middle of its place on two screws (T-0541). The tee's place is its own
                              # 30.6 x 8.2 mm, standing, its third mouth up (cad/bought/kq2t04.py); 37 x 25 lying down until T-0558
VALVE_HOLES = 12.7            # mm between the two #6-32 holes in the valve's underside, on a line across that of its ports [verified: https://www.clippard.com/downloads/PDF_Documents/Product%20Data%20Sheets/EV%20Series%20Mouse%20Valves.pdf, 2026-12-30] p. 2
VALVE_DEEP = 5.5              # mm of thread in them, 0.218 in [verified: the same page]
VALVE_SCREW = (3.8, 6.9, 82.0, 6.35)  # mm the hole's straight part, the countersink's mouth in the deck's underside, its angle; the length of
                              # the screw, F-029: #6-32 x 1/4 in, flat head 6.05 to 6.65 mm across [verified: https://www.zoro.com/zoro-select-6-32-x-14-in-phillips-flat-machine-screw-plain-18-8-stainless-steel-100-pk-u513000130025/i/G2598915/, 2026-12-30].
                              # The head must not stand out: the chain runs 0.6 mm below. No washer
NUT_POCKET = (10.0, 20.0, 8.0, 0.8)  # mm from the valve's middle, both ways along x; width (y); depth in the deck's top, under the nuts of its two
                              # fittings (S-090): a corner of the nut hangs 4.62 below an axis 4.4 over the deck, so it turns free by 0.58 (T-0562)
TEE_AXIS = 5.0                # mm the tee's straight way over the deck: it lies on the seat's pad, 0.9 high. An oval type's buttons, 10 mm high, would just stand on the deck
TEE_SEAT = (8.5, 8.7, 2.0, 9.0)   # mm the tee's seat, a channel along x: half its length, width inside (the tee is 8.2 thick), a wall's thickness
                              # and height. The walls stand beside the tee's two ears, which are 8.7 high, so it cannot lean (T-0558) [assumed design value]
TEE_TIE = (10.9, 3.2, 4.4, 1.8)   # mm one cable tie (S-076) across each arm of the tee, between seat and button: from the tee's middle; its slot's
                              # width (x), near edge from the tee's middle (y), length (y), one slot each side [assumed design value]
STRAP_GROOVE = (4.0, 1.2)     # mm width (x), depth: from slot to slot in the deck's underside, so the tie (2.4 mm wide, S-076; about 1.1 thick
                              # [assumed]) lies inside the plate and the chain keeps its room (T-0412)
# The motor cables' spare length, one flat coil along the deck's front edge, behind the control board (T-0456). It lies on three saddles;
# each has a curved way for a cable tie, both ends open upward, so the tie goes in from above with the deck screwed down.
COIL_SPARE = {"W03": 900.0, "W04": 700.0, "W05": 350.0}   # mm over at the board [derived: ICD-02 section 4, the table of motor cables]
COIL_WIRE, COIL_WIRES, COIL_FILL = 1.51, 4, 0.5           # mm outside of one wire, wires a cable, copper and jacket's share of the coil's section
                              # [assumed: S-064's page states no thickness; 1.51 is the switch wire's, as lanes/elec/scripts/chain_fill.py takes it]
COIL_X, COIL_Y = (286.0, 400.0), (83.5, 95.5)             # bin x, y of the coil's box [assumed design value]: 0.75 behind the board's room, in front of the valve's
COIL_SADDLES = ((287.0, 295.0), (345.0, 353.0), (390.0, 398.0))   # bin x0, x1: clear of the strap slots and of the chain's ties
COIL_SADDLE = (83.0, 96.0, 8.0)   # mm y0, y1, height over the deck: 2 over the ribs, and over the heads of the chain's ties
COIL_TIE = (3.6, 3.6, 5.5, 1.6)   # mm the tie's way: width (x), inner and outer radius about the saddle's middle, straight part at the mouths;
                              # the tie is 2.4 wide and about 1.1 thick [assumed], S-076
JACK = (30.0, 25.0, 11.4)     # tower base: y, z of the jack's barrel through the outer wall, hole diameter [assumed: the
                              # S-033 adapter's socket end, 10 to 11 mm by the seller's pictures (T-0535); the body behind is 38 x 14 x 12, T-0089]
JACK_RIBS = (10.0, 1.0)       # mm across the three ribs in that hole, a rib's width: they grip an end of 10.0 and give way to one of 11 (T-0552)
                              # [assumed design value; B-002 step 36 (k) measures the end before this base is printed]
JACK_BODY = (3.0, 41.0, 23.0, 37.0, 19.0, 31.0)   # tower frame x0, x1, y0, y1, z0, z1: bin (-117, -79, 23, 37, -51, -39) [derived: T-0089]
GROMMET = (52.0, 25.0, 15.0, 9.0)   # tower base: y, z, width, height of the slot the Pi cord's USB-C plug goes in by: 1.5 and 1.2 mm a side
                              # round a plug of 12 x 6.65 [verified: cad/bought/pi_supply_15w.py BRIEF, 2026-12-30]. The bung closes it round the cord
CORD_D = 4.0                  # mm the Pi cord's jacket [assumed]: half its hole is in the slot's lower edge, half in the bung's
BUNG_FLANGE = (2.0, 1.5)      # mm the bung's flange past the slot, its thickness: it lies in a recess of the outer wall, 0.1 under flush
BUNG_FIT = 0.2                # mm a side, in the slot and in the recess [assumed]
BUNG_BARB = 0.35              # mm its two arms' barbs stand out behind the wall: 0.15 past the slot's edge [assumed design value]
BUNG_ARM = (1.0, 0.8)         # mm an arm's thickness and the slit beside it: 1.7 % strain going in [derived]
KNOCKOUT = (72.0, 25.0, 16.0, 0.6)  # tower base: y, z, diameter, skin left at the outer face (ADR-0019 decision 5); place [assumed]
FUSE = (55.0, 95.0, 14.0, 30.0, 10.0, 2.0)   # tower frame x0, x1, y0, y1 between the cheeks, cheek height, cheek wall:
                              # Del City 78325 inline holder lying in a cradle [assumed size 40 x 16 x 12; ADR-0019 decision 1]
XHOME = (3.0, 6.0, 2.0, 185.5)   # tower frame: the X home pair's groove in the floor, x 3 to 6 (bin -117 to -114), 2 mm deep
                              # (1 mm of floor left), from the front wall back to y 185.5, then across to the switch: a pair of
                              # 24 AWG [ADR-0019] lies in it under everything the cart sweeps, which keeps 2 mm over z -64
XHOME_SWITCH_X = -77.5        # bin x the groove runs across to, less 1.5: it ends at x -76, between the legs of the switch's stem and 0.2 mm
                              # past their backs, where the pair turns up. Not the switch's place: that is `_xhome.py`'s (T-0373, T-0379)
CAM_SLOT = (41.5, 65.5, 115.0, 118.0)   # bin x0, x1, y0, y1: the camera's flat cable through bay 1's floor, in front of y 128
                              # (ADR-0013 Amendment 1) and straight under the lane it runs forward in, x 48.5 to 64.5
                              # (`photo_station.CABLE_LANE_X`, T-0274; T-0183 had x 38 to 62, on a straight line to the Pi's socket); 24 x 3
                              # mm: the 16 mm cable and at its left, in 7 mm, the light strips' four 24 AWG wires [assumed]. It leaves the Pi's
                              # socket at z -38 (T-0272). Never under the floor behind y 128: the cart passes 2 mm under
                              # bin00 from y 133.45 (`_camera_cable.check`)
WIRE_NOTCH = (30.0, 40.0, 6.0)   # mm y0, y1, height of the notch at floor level through each facing side wall, in front of
                              # the trough, for the 24 V pair, the X home pair and the Pi's cord (ICD-02 section 7: 10 x 6 mm in y 20 to 60) [assumed]
PLUG_NOTCH = (29.0, 45.0, 10.0)  # mm the same notch where the Pi cord's plug passes too, between the tower base and base 1 (T-0412): 16 x 10,
                              # so the 12 x 6.65 plug goes over the 24 V pair lying in it [pair assumed]


def base_channels(end=None):
    """The cover loop's channels in a base (T-0309, ICD-02 section 6), base frame; an end base drawn as the tower.

    A bin's base: a groove in the floor's top from BASE_CH_Y0 back to the rear wall, and up that wall's inner face to its top,
    where the notch in the post's foot goes on. It runs under the rack's curb and the seam saddle as two short tunnels, so the
    lead's bare end is led in from behind before it is soldered. An end base: the end segments' groove in the outer wall
    (`end_reed_cuts()`), carried on down to the floor. Each leaves half of its 3 mm wall or floor."""
    if end:
        w = CH_W["end"] / 2
        return [box(SHELL - CH_DEEP, SHELL + 0.01, END_REED_Y - w, END_REED_Y + w, SHELL, BASE_H + 0.01)]
    w = CH_W["base"] / 2
    return [box(BASE_CH_X - w, BASE_CH_X + w, BASE_CH_Y0, Y_BACK + CH_DEEP, SHELL - CH_DEEP, SHELL + 0.01),
            box(BASE_CH_X - w, BASE_CH_X + w, Y_BACK - 0.01, Y_BACK + CH_DEEP, SHELL - CH_DEEP, BASE_H + 0.01)]


def _loop_notch(xa, xb):
    """The loop's way through a facing side wall (base frame): from the floor up, its top rising at 45 degrees from the deck's
    underside at y 85 to the trough at y 128, where the wall ends, so nothing of the wall is printed over air (T-0311)."""
    y0, y1 = LOOP_LANES_Y
    return prism_x([(y0, SHELL), (y1 + 0.01, SHELL), (y1 + 0.01, LOOP_TOP + y1 - y0 + 0.01), (y0, LOOP_TOP)], xa, xb)


def _deck_seat(which):
    """What carries the deck plate in a base: its wall, a post behind each screw, and the notches through the side walls."""
    x0, x1 = DECK_X
    ox = 0.0 if which == "pi" else W
    under = DECK_TOP - DECK_T
    add, cut = [box(x0, x1, *DECK_WALL_Y, SHELL, under)], []
    for xa, xb, xs, ys in DECK_POSTS[which]:
        add.append(box(xa - ox, xb - ox, DECK_POST_Y0[which], DECK_WALL_Y[0] + 0.01, SHELL, under))
        cut.append(_cyl_z(xs - ox, ys, under - DECK_SCREW[2], under + 0.01, DECK_SCREW[1] / 2))
    deep = SHELL + PIN_BOSS_T + 0.01                                       # through the rear pin's boss too: its corner is cut at 45
    for xa, xb in ((-0.5, deep), (W - deep, W + 0.5)):
        cut.append(_loop_notch(xa, xb))
    for xa, xb, n in ((-0.5, SHELL + 0.01, PLUG_NOTCH if which == "pi" else WIRE_NOTCH), (W - SHELL - 0.01, W + 0.5, WIRE_NOTCH)):
        cut.append(box(xa, xb, n[0], n[1], SHELL, SHELL + n[2]))
    return add, cut


def build_deck(which):
    """The deck over the loop's fixed lane in base 1 ("pi": the Pi's shelf and standoffs, the vacuum sensor's bosses) or base 2
    ("board": lever connectors, the valve's holes, the tee's seat and its ties' slots), in its base's frame: a plate that prints flat (T-0311)."""
    x0, x1 = DECK_X
    ox = 0.0 if which == "pi" else W
    under = DECK_TOP - DECK_T
    add, cut = [], []
    for xa, xb, xs, ys in DECK_POSTS[which]:
        add.append(box(xa - ox, xb - ox, DECK_POST_Y0[which], DECK_WALL_Y[0] + 0.01, under, DECK_TOP))
        cut.append(_cyl_z(xs - ox, ys, under - 0.01, DECK_TOP + 0.01, DECK_SCREW[0] / 2))
    add += [box(xa - ox, xb - ox, ya, yb, DECK_TOP - 0.01, DECK_TOP + DECK_RIB_H) for xa, xb, ya, yb in DECK_RIBS[which]]
    rx, ry, cells, on_deck = LEVER_RACKS[which]
    if on_deck:
        add.append(_lever_rack(rx - ox, ry, cells, DECK_TOP))
    if which == "pi":
        sx0, sx1, sy0, sy1 = PI_SHELF
        add.append(box(sx0, sx1, sy0, sy1 + 0.01, under, DECK_TOP))
        for x, y in PI_HOLES:
            b, p = _boss(x, y, DECK_TOP, *PI_STANDOFF, through=DECK_T)
            add.append(b)
            cut.append(p)
        h = SENSOR_HOLES / 2
        for sx, sy in ((-h, -h), (h, h)):
            b, p = _boss(SENSOR_C[0] + sx, SENSOR_C[1] + sy, DECK_TOP, *SENSOR_BOSS, through=DECK_T)
            add.append(b)
            cut.append(p)
    else:
        add += [box(xa - W, xb - W, ya, yb, DECK_TOP - 0.01, z1) for xa, xb, ya, yb, z1 in tee_seat()]     # the tee; the valve has screws
        slots, grooves = tee_ties()
        cut += [box(xa - W, xb - W, ya, yb, under - 0.01, DECK_TOP + 0.01) for xa, xb, ya, yb in slots]
        cut += [box(xa - W, xb - W, ya, yb, under - 0.01, under + STRAP_GROOVE[1]) for xa, xb, ya, yb in grooves]
        cut += [box(xa - W, xb - W, ya, yb, under - 0.01, DECK_TOP + 0.01) for xa, xb in LOOP_TIES for ya, yb in LOOP_TIE_Y]   # T-0406
        d_hole, d_mouth, angle, _ = VALVE_SCREW
        for x, y in valve_screws():
            cone = (d_mouth - d_hole) / 2 / math.tan(math.radians(angle / 2))
            cut += [_cyl_z(x - W, y, under - 0.01, DECK_TOP + 0.01, d_hole / 2),
                    Pos(x - W, y, under) * Cone(d_mouth / 2, d_hole / 2, cone, align=(Align.CENTER, Align.CENTER, Align.MIN))]
        cut += [box(xa - W, xb - W, ya, yb, DECK_TOP - NUT_POCKET[3], DECK_TOP + 0.01) for xa, xb, ya, yb in nut_pockets()]
        for xa, xb in COIL_SADDLES:
            a, c = _coil_saddle(xa - W, xb - W)
            add.append(a)
            cut.append(c)
    d = box(x0, x1, DECK_WALL_Y[0], TROUGH_Y0, under, DECK_TOP)
    for a in add:
        d += a
    for c in cut:
        d -= c
    return d


def valve_screws():
    """Bin x, y of the valve's two screws in the board deck, up into the valve from below (T-0541): on a line through the middle of
    the valve's place, front to back, across the line of its two ports."""
    (x0, x1), (y0, y1) = STRAPS[0]
    return [((x0 + x1) / 2, (y0 + y1) / 2 + s * VALVE_HOLES / 2) for s in (-1, 1)]


def tee_seat():
    """Bin x0, x1, y0, y1 and top (base frame) of the tee's seat on the board deck (T-0558): a wall in front, a wall behind, and between them a
    pad its straight way lies on."""
    from bought import kq2t04
    (x0, x1), (y0, y1) = STRAPS[1]
    xm, ym, (half, wide, wall, high) = (x0 + x1) / 2, (y0 + y1) / 2, TEE_SEAT
    walls = [(xm - half, xm + half, *sorted((ym + s * wide / 2, ym + s * (wide / 2 + wall))), DECK_TOP + high) for s in (-1, 1)]
    return walls + [(xm - half, xm + half, ym - wide / 2 - 0.01, ym + wide / 2 + 0.01, DECK_TOP + TEE_AXIS - kq2t04.D / 2)]


def tee_ties():
    """(slots, grooves), each bin x0, x1, y0, y1: the way of the two ties over the tee's arms, down through the board deck and across under it."""
    (x0, x1), (y0, y1) = STRAPS[1]
    xm, ym, (at, w, near, long) = (x0 + x1) / 2, (y0 + y1) / 2, TEE_TIE
    slots = [(xm + sx * at - w / 2, xm + sx * at + w / 2, *sorted((ym + sy * near, ym + sy * (near + long)))) for sx in (-1, 1) for sy in (-1, 1)]
    g = STRAP_GROOVE[0] / 2
    return slots, [(xm + sx * at - g, xm + sx * at + g, ym - near - long, ym + near + long) for sx in (-1, 1)]


def nut_pockets():
    """Bin x0, x1, y0, y1 of the two shallow pockets in the board deck's top under the valve's fittings (T-0562)."""
    (x0, x1), (y0, y1) = STRAPS[0]
    xm, ym, (near, far, wide, _) = (x0 + x1) / 2, (y0 + y1) / 2, NUT_POCKET
    return [(*sorted((xm + s * near, xm + s * far)), ym - wide / 2, ym + wide / 2) for s in (-1, 1)]


def _coil_saddle(xa, xb):
    """One saddle under the spare cable's coil, and the tie's way through it: down behind the front edge, round and up again at the back."""
    y0, y1, h = COIL_SADDLE
    w, r_in, r_out, straight = COIL_TIE
    xm, ym, top = (xa + xb) / 2, (y0 + y1) / 2, DECK_TOP + h
    zc = top - straight
    way = _cyl_x(ym, zc, xm - w / 2, xm + w / 2, r_out) - _cyl_x(ym, zc, xm - w, xm + w, r_in) - box(xm - w, xm + w, y0, y1, zc, top + 1)
    for s in (-1, 1):
        way += box(xm - w / 2, xm + w / 2, *sorted((ym + s * r_in, ym + s * r_out)), zc - 0.01, top + 0.01)
    return box(xa, xb, y0, y1, DECK_TOP - 0.01, top), way


def coil_box():
    """The spare motor cables' coil as a box in the bin frame's x and y and the base's z (T-0456): (x0, x1, y0, y1, z0, z1). Its height
    follows from the length to stow, wound the length of the box, at COIL_FILL."""
    turns = math.ceil(sum(COIL_SPARE.values()) / (2 * (COIL_X[1] - COIL_X[0]) - (COIL_Y[1] - COIL_Y[0])))
    area = 2 * turns * COIL_WIRES * math.pi / 4 * COIL_WIRE ** 2 / COIL_FILL
    z0 = DECK_TOP + COIL_SADDLE[2]
    return (*COIL_X, *COIL_Y, z0, z0 + area / (COIL_Y[1] - COIL_Y[0]))


def _boss(x, y, z0, d, h, pilot, through=0.0):
    """A round boss standing on z0, with a pilot down through it and `through` mm into what it stands on."""
    return _cyl_z(x, y, z0, z0 + h, d / 2), _cyl_z(x, y, z0 - through - 0.01, z0 + h + 0.01, pilot / 2)


def lever_checks():
    """The combs hold WAGO's connectors standing on end, and nothing presses on them with the bins on (T-0478). Rows (what, mm, least)."""
    cw, cd, ch, _ = LEVER_CELL
    rows = []
    for which, (_, y0, _, on_deck) in LEVER_RACKS.items():
        for name, (w, h, d) in LEVER_BODY.items():
            top = (DECK_TOP if on_deck else SHELL) + d
            rows += [(f"{which}: {name} across its cell, play", cw - h, 0.6), (f"{which}: {name} along its cell, play", cd - w, 0.6),
                     (f"{which}: {name}'s share held by the cell's wall", ch / d, 0.4),
                     (f"{which}: bin's underside over {name} and its wires", BASE_H - top - LEVER_WIRE, 5.0)]
        rows.append((f"{which}: comb behind the floor wire lane (y 6)", y0 - 6.0, 0.5))
    bad = [r for r in rows if r[1] < r[2]]
    if bad:
        raise AssertionError(f"lever connectors: {bad}")
    return rows


def _lever_rack(x0, y0, cells, z0):
    """A comb of open cells for WAGO 221 lever connectors, standing on z0 (ADR-0019 decision 3)."""
    cw, cd, ch, t = LEVER_CELL
    rack = box(x0, x0 + cells * (cw + t) + t, y0, y0 + t, z0, z0 + ch) + box(x0, x0 + cells * (cw + t) + t, y0 + cd + t, y0 + cd + 2 * t, z0, z0 + ch)
    for k in range(cells + 1):
        rack += box(x0 + k * (cw + t), x0 + k * (cw + t) + t, y0, y0 + cd + 2 * t, z0, z0 + ch)
    return rack


def base_fit(which):
    """What T-0183 adds to a base, in that base's frame: (added solids, cut solids). `which`: "pi" (base 1, under
    column 0), "board" (base 2, under column 1) or "tower"."""
    add, cut = [], []
    if which in ("pi", "board"):
        ox = 0.0 if which == "pi" else W                                   # the base's left face in the bin frame
        a, c = _deck_seat(which)
        add += a
        cut += c
        rx, ry, cells, on_deck = LEVER_RACKS[which]
        if not on_deck:
            add.append(_lever_rack(rx - ox, ry, cells, SHELL))
    if which == "pi":
        rx0, rx1, ry0, ry1 = REG_BODY
        mid = (rx0 + rx1) / 2
        for y, half in ((ry0 + 4.0, 18.0), (ry1 - 10.0, 40.0)):           # two rails under the case, 4 mm wide: its front is only 45 long
            add.append(box(mid - half, mid + half, y, y + 4.0, SHELL, SHELL + REG_FEET))
        arm, hgt, gap = REG_STOP
        out, inn, fy0, fy1 = REG_FRONT
        back, right = ry1 + gap, DECK_POSTS["pi"][1][0] + 0.01            # the output's side stop is one with the deck's post beside it
        for xa, xb, ya, yb in ((mid - out, mid - inn, fy0, fy1), (mid + inn, mid + out, fy0, fy1),       # in the case's steps
                               (rx0 - gap - arm, rx0 - gap, *REG_SIDE), (rx1 + gap, right, REG_SIDE[0], back + arm),   # beside its ends
                               (rx0, rx0 + 3 * arm, back, back + arm), (rx1 - 3 * arm, right, back, back + arm)):      # behind its feet
            add.append(box(xa, xb, ya, yb, SHELL, SHELL + hgt))
    if which == "board":
        for x, y in TRAY_SCREWS:
            cut.append(_cyl_z(x - W, y, SHELL - TRAY_SCREW[2], SHELL + 0.01, TRAY_SCREW[1] / 2))
        d_in, d_out, h = FOOT_SEAT
        for x, y in PUMP_FEET:
            pad = foot_pad(x, y)
            add.append(_cyl_z(x - W, y, SHELL, SHELL + pad + h, d_out / 2))
            cut.append(_cyl_z(x - W, y, SHELL + pad, SHELL + pad + h + 0.01, d_in / 2))
    if which == "tower":
        y, z, d = JACK
        cut.append(_cyl_x(y, z, -0.5, SHELL + 0.5, d / 2) - _jack_ribs())
        x0, x1, y0, y1, z0, z1 = JACK_BODY
        add.append(box(x0 + 5.0, x1, y0, y1, SHELL, z0))                 # the jack's body lies on this block, behind the channel
        for ya, yb in ((y0 - 2.0, y0), (y1, y1 + 2.0)):
            add.append(box(x0 + 5.0, x1, ya, yb, SHELL, (z0 + z1) / 2))
        gy, gz, gw, gh = GROMMET
        lip, thick = BUNG_FLANGE[0] + BUNG_FIT, BUNG_FLANGE[1] + 0.1
        cut += [box(-0.5, SHELL + 0.5, gy - gw / 2, gy + gw / 2, gz - gh / 2, gz + gh / 2),       # for the plug
                _cyl_x(gy, gz - gh / 2, -0.5, SHELL + 0.5, CORD_D / 2),                             # the cord's half of its hole
                box(-0.5, thick, gy - gw / 2 - lip, gy + gw / 2 + lip, gz - gh / 2 - lip, gz + gh / 2 + lip)]   # the bung's flange
        ky, kz, kd, skin = KNOCKOUT
        cut.append(_cyl_x(ky, kz, skin, SHELL + 0.5, kd / 2))
        fx0, fx1, fy0, fy1, fh, fw = FUSE
        add += [box(fx0, fx1, fy0 - fw, fy0, SHELL, SHELL + fh), box(fx0, fx1, fy1, fy1 + fw, SHELL, SHELL + fh)]
        add += [Pos(TOWER, 0, BASE_H) * p for p in (_xhome.stem(), _xhome.post())]     # the X home switch's stem, the stop post
        c0, c1, deep, ys = XHOME
        cut.append(box(c0, c1, -0.01, ys + 1.5, SHELL - deep, SHELL + 0.01))     # along the outer wall, under the rail's stop
        cut.append(box(c0, TOWER + XHOME_SWITCH_X + 1.5, ys - 1.5, ys + 1.5, SHELL - deep, SHELL + 0.01))   # across to the switch
        cut += [_loop_notch(TOWER - SHELL - PIN_BOSS_T - 0.01, TOWER + 0.5),                 # the loop's notch, right face
                box(TOWER - SHELL - 0.01, TOWER + 0.5, PLUG_NOTCH[0], PLUG_NOTCH[1], SHELL, SHELL + PLUG_NOTCH[2])]
    return add, cut


def _jack_ribs():
    """The three ribs the wall keeps in the jack's hole, one of them at the bottom, in the tower base's frame (T-0552)."""
    from build123d import Rot
    y, z, d = JACK
    across, wide = JACK_RIBS
    ring = _cyl_x(y, z, 0.0, SHELL, d / 2 + 0.5) - _cyl_x(y, z, -1.0, SHELL + 1.0, across / 2)
    spoke = box(0.0, SHELL, -wide / 2, wide / 2, -d, 0.0)
    ribs = [ring & (Pos(0, y, z) * Rot(a, 0, 0) * spoke) for a in (0, 120, 240)]
    return ribs[0] + ribs[1] + ribs[2]


def _cyl_x(y, z, x0, x1, r):
    from build123d import Cylinder, Rot
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(r, x1 - x0)


SAME_KIND = {"base_pi": "base", "base_board": "base", "bin_cam": "bin", "lid_first": "lid", "back_first": "back"}   # pieces T-0183 adds that the checks treat as their kind


def left_closures():
    """What closes the holes T-0183 cuts in the tower base's outer wall, in the bin frame: the jack's socket fills its hole
    and the Pi's cord its hole between the slot's edge and the bung (the knockout keeps a 0.6 mm skin until a button goes in)."""
    y, z, d = JACK
    gy, gz, gw, gh = GROMMET
    shift = Pos(-TOWER, 0, -BASE_H)
    return [shift * _cyl_x(y, z, -0.5, SHELL + 0.5, d / 2), shift * _cyl_x(gy, gz - gh / 2, -0.5, SHELL + 0.5, CORD_D / 2)]


def build_cord_bung():
    """The bung that closes the Pi cord's slot once the plug is through (T-0412), in the tower base's frame: a flange in the wall's
    recess, and a body whose two outer arms snap behind the wall. The cord lies in a half round in its lower edge, the other half is
    the slot's own, so it is put over the cord from above and pushed in. Prints on its flange, bare."""
    gy, gz, gw, gh = GROMMET
    (lip, thick), f, (arm, slit) = BUNG_FLANGE, BUNG_FIT, BUNG_ARM
    z0, z1, half, x1 = gz - gh / 2, gz + gh / 2, gw / 2 - f, SHELL + 1.6
    b = box(0.1, 0.1 + thick, gy - gw / 2 - lip, gy + gw / 2 + lip, z0 - lip, z1 + lip)
    b += box(0.1, x1, gy - half, gy + half, z0 + f, z1 - f)
    for s in (-1, 1):
        a = gy + s * half
        b += _prism_z([(SHELL + 0.05, a), (SHELL + 0.05 + BUNG_BARB, a + s * BUNG_BARB), (x1 - 0.6, a + s * BUNG_BARB), (x1, a), (x1, a - s * 0.1), (SHELL + 0.05, a - s * 0.1)], z0 + f, z1 - f)
        ya, yb = sorted((a - s * arm, a - s * (arm + slit)))
        b -= box(1.0, x1 + 0.1, ya, yb, z0, z1)
    b -= _cyl_x(gy, z0, 0.0, x1 + 0.1, CORD_D / 2)
    return b - box(0.0, 0.1 + thick + 0.01, gy - CORD_D / 2, gy + CORD_D / 2, z0 - lip - 0.1, z0)          # the flange goes over the cord


def _prism_z(points_xy, z0, z1):
    """A polygon in x, y drawn up from z0 to z1."""
    return Pos(0, 0, z0) * extrude(Polygon(*_ccw(points_xy), align=None), amount=z1 - z0)


def build_base_fit(which):
    """A starter base with what stands in it: "pi" (base0), "board" (base1) or "tower"."""
    b = build_base(TOWER, end="tower") if which == "tower" else build_base()
    add, cut = base_fit(which)
    for a in add:
        b += a
    for c in cut:
        b -= c
    return b


def build_board_tray():
    """The control board's PETG tray (RK-11): a plate with four standoffs at the board's outer holes and, beside each end
    of the board, an ear with a boss for the M3 x 8 that holds it to the floor (T-0412): two screws from above, the board on or off.
    Modelled in its own frame: the plate's corner at TRAY_RECT's (x0, y0) is the origin, its underside z = 0."""
    x0, x1, y0, y1 = TRAY_RECT
    t = box(0, x1 - x0, 0, y1 - y0, 0, TRAY_T)
    d, pilot = TRAY_STANDOFF
    for hx, hy in BOARD_HOLES:
        x, y = BOARD_AT[0] + hx - x0, BOARD_AT[1] + hy - y0
        t += _cyl_z(x, y, 0, BOARD_UNDER, d / 2)
        t -= _cyl_z(x, y, -0.01, BOARD_UNDER + 0.01, pilot / 2)
    for x, y in TRAY_SCREWS:
        r, xe = TRAY_BOSS[0] / 2, (x1 - x0 - 1.0 if x > x1 else 1.0)                 # the ear runs 1 mm into the plate, short of the standoffs
        t += box(*sorted((x - x0, xe)), y - y0 - r, y - y0 + r, 0, TRAY_T) + _cyl_z(x - x0, y - y0, 0, TRAY_BOSS[1], r)
        t -= _cyl_z(x - x0, y - y0, -0.01, TRAY_BOSS[1] + 0.01, TRAY_SCREW[0] / 2)
    return t


PCB = {"pi": 1.5, "sensor": 1.6, "board": 1.6}   # mm the three circuit boards' thickness under a screw's head [assumed]


def base_screws():
    """Every screw that is driven into plastic in the bases (T-0412): (name, base, bin x, y, z of the head's seat in the base frame, thread
    diameter, length, thickness of bought board under the head). The X home switch's two go into nuts and are `_xhome.check()`'s."""
    top = SHELL + BOARD_UNDER
    out = [(f"board deck or Pi deck, {w} {i + 1}", w, x, y, DECK_TOP, 3.0, 8.0, 0.0) for w in ("pi", "board") for i, (_, _, x, y) in enumerate(DECK_POSTS[w])]
    out += [(f"board tray {i + 1}", "board", x, y, SHELL + TRAY_BOSS[1], 3.0, 8.0, 0.0) for i, (x, y) in enumerate(TRAY_SCREWS)]
    out += [(f"control board {i + 1}", "board", BOARD_AT[0] + x, BOARD_AT[1] + y, top + PCB["board"], 3.0, 8.0, PCB["board"]) for i, (x, y) in enumerate(BOARD_HOLES)]
    out += [(f"Pi {i + 1}", "pi", x, y, DECK_TOP + PI_STANDOFF[1] + PCB["pi"], 2.5, 6.0, PCB["pi"]) for i, (x, y) in enumerate(PI_HOLES)]
    h = SENSOR_HOLES / 2
    return out + [(f"vacuum sensor {i + 1}", "pi", SENSOR_C[0] + s * h, SENSOR_C[1] + s * h, DECK_TOP + SENSOR_BOSS[1] + PCB["sensor"], 2.5, 6.0, PCB["sensor"])
                  for i, s in enumerate((-1, 1))]


def screw_faults(base, deck, tray=None, screws=None):
    """What is wrong with the screws of one base, read off the drawn solids in its frame: [] if each tip ends inside plastic, in an open
    pilot, with at least 2 mm of plastic round its thread. `base`, `deck`, `tray`: the pieces, all in the base's frame."""
    solids, bad = [p for p in (base, deck, tray) if p is not None], []
    for name, x, y, seat, d, length, pcb in screws:
        tip, r = seat - length, d / 2
        def plastic(z0, z1):                                                        # share of a ring round the thread that is plastic
            ring = _cyl_z(x, y, z0, z1, r + 0.5) - _cyl_z(x, y, z0 - 1, z1 + 1, r + 0.25)
            return sum(_common(ring, p) for p in solids) / _vol(ring)
        if plastic(tip - 0.1, tip) < 0.95:
            bad.append(f"{name}: the tip comes out of what it goes into")
        if sum(_common(_cyl_z(x, y, tip, seat - pcb, d / 2 - 0.25), p) for p in solids) > 1e-3:
            bad.append(f"{name}: no open hole down to its tip")
        bite = _cyl_z(x, y, tip, seat - pcb, r) - _cyl_z(x, y, tip - 1, seat, r - 0.13)     # where the thread cuts
        if sum(_common(bite, p) for p in solids) / (math.pi * (r ** 2 - (r - 0.13) ** 2)) < 2.0:
            bad.append(f"{name}: less than 2 mm of thread in plastic")
    return bad


def build_shell_cam():
    """Bin 1 of level 0 (bin00): a storage bin whose rear pocket in column 0 is bay 1, the camera's (ADR-0013 Amendment 1,
    T-0088). It differs by the photo station's furniture in that bay (T-0217, `photo_station.bay_furniture`: strip seats,
    camera bosses) and by CAM_SLOT, where the cable and the strips' leads go down into the base in front of y 128. The
    cable itself is drawn (`_camera_cable.py`) and checked here against the bin as built (T-0274)."""
    x0, x1, y0, y1 = CAM_SLOT
    b = build_shell(lead_ins=False)                      # always at level 0, on its base: no Z home line under it (T-0253)
    cx, cy = bay_1()
    adds, cuts = _station().bay_furniture(cx, cy, slot_y=(y0, y1))
    for a in adds:
        b += a
    for c in cuts:
        b -= c
    b -= box(x0, x1, y0, y1, -0.5, FLOOR + 0.5)
    st = _station()
    beside = cx + st.CABLE_LANE_X - st.CABLE_W / 2 - x0                            # 7.0: the slot's part left of the flat cable
    assert beside >= 4 * st.LEAD_D + 0.5 and y1 - y0 >= st.LEAD_D + 0.5, f"the strips' four leads do not pass beside the cable: {beside:.2f} mm"
    lever_checks()                                                                 # where those leads end (T-0478)
    import _camera_cable
    _camera_cable.check(b, cx, cy, CAM_SLOT)
    return b


def _station():
    """cad/parts/photo_station.py: the station's seats, bosses and floorless pocket (T-0217)."""
    import photo_station
    return photo_station


def station_pockets():
    """The twin's station as ((bin column, level, pocket column, j) of position 7, the same of bay 1), where j indexes
    POCKET_Y (0 the front row; the twin's row 0 is the rear row)."""
    by_id = {p.pocket_id: p for p in T.default_pockets(P.ENCLOSED_ROLES)}
    out = []
    for k in P.STATION_POCKETS:
        g = by_id[k]                        # bare roles: all 36 positions, the station's two included
        out.append((g.col // NX, g.level, g.col % NX, NY - 1 - g.row))
    return tuple(out)


def station_in_io():
    """(pocket column, j) of position 7 inside the input/output bin, which must hold it, in its rear row."""
    (c, lv, i, j), _ = station_pockets()
    _, io_col, io_level, _, _ = tray_pockets()[0]
    assert (c, lv) == (io_col, io_level) and j == NY - 1, "position 7 is not a rear pocket of the input/output bin"
    return (i, j)


def bay_1():
    """(x, y) of bay 1's centre in its bin (bin00): the pocket under position 7."""
    _, (c, lv, i, j) = station_pockets()
    assert (c, lv) == (0, 0), "bay 1 is not in bin00, the bin with the camera's slot"
    return POCKET_X[i], POCKET_Y[j]


def end_reed_boss():
    """The corner boss that holds an end lid's reed (T-0270), drawn as the tower (outer wall at x = 0): behind the front
    wall, against the outer wall, its top flush with the segment's top. Its underside slopes 45 degrees down to the front
    wall, so the segment prints upright without support."""
    dy, x1, h = END_REED_BOSS
    return prism_x([(0.0, H), (dy, H), (dy, H - h), (0.0, H - h - dy)], SHELL - 0.01, x1)


def end_reed_cuts(top):
    """The end lid's reed seat (top segment only) and the groove its two wires go down in (every end segment), drawn as
    the tower. The groove is CH_DEEP into the outer wall's inner face at y END_REED_Y, the whole height; no tongue runs
    there (the outer wall's start at y 20). The seat runs out to the groove so the leads turn straight down."""
    w = CH_W["end"] / 2
    cuts = [box(SHELL - CH_DEEP, SHELL + 0.01, END_REED_Y - w, END_REED_Y + w, -0.01, H + 0.01)]
    if top:
        cuts.append(box(SHELL - CH_DEEP, END_REED_IN + REED_SEAT_L / 2, END_REED_Y - REED_SEAT_W / 2,
                        END_REED_Y + REED_SEAT_W / 2, H - REED_SEAT_DEEP, H + 0.01))
    return cuts


def build_end(width, top=False, end="tower", screen=False, framed=False):
    """One level of an end module (drawn as the tower: outer wall at x = 0): front, outer and rear wall in one piece.

    No floor and no top: the tower is the shaft the retriever changes level in (ADR-0016), and the cap is the room
    the lift carriage overhangs into. Unlike a bin it can carry its own rear wall, because the mast never reaches
    its outer wall. The tower's `top` segment also carries the top guide rail's socket (ADR-0016 Amendment 2); a lower
    segment cannot, because the umbilical passes that corner below z = 176. The cap's carries no socket and no rail
    (ADR-0027 section 3, T-0252). Both top segments carry the boss with the partners of their lid's magnets, the tower's
    1 mm in front of the socket's front web (ADR-0018). The lower tower segment (`screen`) carries the screen's frame (T-0144,
    `parts/screen_frame.py`): four pilot holes for its screws and the cable slot through its face. A `framed` segment
    (the cap's, T-0251) has the last joint frame on its joint face: its rear wall is notched for the post, and its tongue
    runs stop clear of the strut and the post.
    """
    s = box(0, width, -SHELL, 0, 0, H) + box(0, SHELL, -SHELL, Y_BACK + SHELL, 0, H) + box(0, width, Y_BACK, Y_BACK + SHELL, 0, H)
    for t in _tongues(_end_runs(width, framed), H):
        s += t
    for g in _grooves(_end_runs(width, framed), 0):
        s -= g
    if framed:
        s -= box(width - FRAME_HALF - COVER_SEAM, width + 1, Y_BACK - 0.01, Y_BACK + SHELL + 1, -1, H + 1)   # the post
    if top:
        if end == "tower":
            s += _rail_socket(end)                  # the cap's top segment has none since T-0252 (ADR-0027 section 3)
            s -= pad_screw_hole()                   # the screw set to touch the rail's back face (T-0328)
        s += _end_boss()
        s += end_reed_boss()
    for cut in end_reed_cuts(top):                  # the end lid's reed and its two wires down the corner (T-0270)
        s -= cut
    if top and end == "tower":                      # the pad the lift's stop is screwed to (T-0253)
        pad, holes = stop_pad()
        s = s + pad - holes
    if screen:
        import screen_frame as SF
        for c in SF.tower_cuts():
            s -= c
    return s


def build_window():
    return extrude(SlotOverall(WINDOW_W - 0.4, WINDOW_HT - 0.4), PANE_T)


def _pane_in_place():
    return extrude(Plane.XZ.offset(SHELL) * Pos(W / 2, WINDOW_Z) * SlotOverall(WINDOW_W - 0.4, WINDOW_HT - 0.4), -PANE_T)


# --- the whole wall ---------------------------------------------------------------------------------------------
def tray_pockets():
    """The twin's tray pockets as (role, bin column, level, pocket column in the bin, row)."""
    by_id = {p.pocket_id: p for p in T.default_pockets(P.ENCLOSED_ROLES)}
    return [(P.ENCLOSED_ROLES[i], by_id[i].col // NX, by_id[i].level, by_id[i].col % NX, by_id[i].row) for i in P.TRAY_POCKETS]


def wall_assembly():
    """Every printed piece of the MVP wall where it sits: a list of (instance name, piece name, solid).

    Frame: the bin frame of ICD-01. x = 0 is the left edge of the first bin (the tower is at negative x), y = 0 the
    front of the pocket block (the front face is at -3), z = 0 the underside of the bottom bins (the base is below).
    """
    nx, nz = P.BLOCKS_WIDE, P.BLOCKS_HIGH
    _, io_col, io_level, _, _ = tray_pockets()[0]
    made = {"bin": build_shell(), "io": build_shell(io=True), "back": build_back(), "lid": build_lid(), "base": build_base(),
            "back_first": build_back(first=True), "lid_first": build_lid(first=True), "frame": build_frame(), "strut": build_strut(),
            "pane": _pane_in_place(), "clip": build_clip(), "tray": build_tray(), "plug": build_plug(),
            "keeper_top": keeper_in_place("top"), "keeper_back": keeper_in_place("rear"),
            "reed_holder": reed_holder_in_place(),
            "base_pi": build_base_fit("pi"), "base_board": build_base_fit("board"), "board_tray": build_board_tray(),
            "cord_bung": build_cord_bung(),
            "deck_pi": build_deck("pi"), "deck_board": build_deck("board"),
            "bin_cam": build_shell_cam(), "tower_stop": build_tower_stop()}
    for name, width in (("tower", TOWER), ("cap", CAP)):
        flip = (lambda s, w=width: _mirror(s, w)) if name == "cap" else (lambda s: s)
        made[name] = flip(build_end(width, screen=name == "tower", framed=name == "cap"))
        made[name + "_top"] = flip(build_end(width, top=True, end=name, framed=name == "cap"))
        made[name + "_lid"] = flip(build_lid(width, end=True, framed=name == "cap"))
        made[name + "_base"] = build_base_fit("tower") if name == "tower" else flip(build_base(width, end=name))
    out = []

    def put(tag, piece, x, y, z):
        out.append((tag, piece, Pos(x, y, z) * made[piece]))

    for c in range(nx):
        put(f"base{c}", {0: "base_pi", 1: "base_board"}.get(c, "base"), c * W, 0, -BASE_H)   # the starter's two (T-0183)
        if c < 2:                                                          # the plate on that base's deck wall (T-0311)
            put(("deck_pi", "deck_board")[c], ("deck_pi", "deck_board")[c], c * W, 0, -BASE_H)
        if c == 1:
            put("board_tray", "board_tray", TRAY_RECT[0], TRAY_RECT[2], SHELL - BASE_H)
        put(f"lid{c}", "lid_first" if c == 0 else "lid", c * W, 0, nz * H)
        put(f"back{c}", "back_first" if c == 0 else "back", c * W, 0, 0)
        put(f"frame{c}", "frame", (c + 1) * W, 0, nz * H)
        put(f"strut{c}", "strut", (c + 1) * W, 0, nz * H)                  # the frame's front piece (T-0332)
        for i, x in enumerate(LID_MAG_X):
            put(f"keeper_top{c}{i}", "keeper_top", c * W + x, 0, 0)
        for i, x in enumerate(BACK_MAG_X):
            put(f"keeper_back{c}{i}", "keeper_back", c * W + x, 0, 0)
        put(f"reed_holder{c}", "reed_holder", c * W, 0, 0)
        for lv in range(nz):
            is_io = (c, lv) == (io_col, io_level)
            put(f"bin{c}{lv}", "io" if is_io else "bin_cam" if (c, lv) == (0, 0) else "bin", c * W, 0, lv * H)
            if is_io:
                for i, cx in enumerate(POCKET_X):
                    put(f"tray{i}", "tray", c * W + cx, 0, lv * H)
                    put(f"plug{i}", "plug", c * W + cx, 0, lv * H)
            else:
                put(f"pane{c}{lv}", "pane", c * W, 0, lv * H)
            if lv:
                for i, cx in enumerate(CLIP_X):
                    put(f"clip{c}{lv}{i}", "clip", c * W + cx, 0, lv * H)
    for name, x0 in (("tower", -TOWER), ("cap", nx * W)):
        put(f"{name}_base", name + "_base", x0, 0, -BASE_H)
        put(f"{name}_lid", name + "_lid", x0, 0, nz * H)
        for lv in range(nz):
            put(f"{name}{lv}", name + ("_top" if lv == nz - 1 else ""), x0, 0, lv * H)
    put("cord_bung", "cord_bung", -TOWER, 0, -BASE_H)                          # in the tower base's outer wall, round the Pi's cord (T-0412)
    put("tower_stop", "tower_stop", 0, 0, 0)        # drawn at its highest, the tab's underside in the ceiling plane (T-0253)
    return out


def cover_magnets():
    """Every magnet of the covers where it sits: a list of (instance name, axis "y" or "z", holder, solid). 32 for the MVP.

    Each sits glued at the bottom of its seat, SEAT_T - MAG_T below the seat's mouth. Pairs are listed together: the
    cover's magnet, then its partner on the fixed side. `cover_pairs()` gives the pairs and their gaps.
    """
    from build123d import Cylinder, Rot
    r, rec, top = MAG_D / 2, SEAT_T - MAG_T, NZ * H
    disc_z = Cylinder(r, MAG_T)
    disc_y = Rot(90, 0, 0) * disc_z
    out = []
    for c in range(P.BLOCKS_WIDE):
        for i, x in enumerate(LID_MAG_X):
            out.append((f"magnet_lid{c}{i}", "z", f"lid{c}", Pos(c * W + x, GUIDE_Y, top + rec + MAG_T / 2) * disc_z))
            k_top = top - RAIL_LIP - KEEPER_CLEAR - rec                    # the keeper's magnet face
            out.append((f"magnet_keeper_top{c}{i}", "z", f"keeper_top{c}{i}", Pos(c * W + x, GUIDE_Y, k_top - MAG_T / 2) * disc_z))
        for i, x in enumerate(BACK_MAG_X):
            out.append((f"magnet_back{c}{i}", "y", f"back{c}", Pos(c * W + x, RAIL_BACK + rec + MAG_T / 2, RAIL_ZC) * disc_y))
            k_face = RAIL_BACK - RAIL_LIP - KEEPER_CLEAR - rec
            out.append((f"magnet_keeper_back{c}{i}", "y", f"keeper_back{c}{i}", Pos(c * W + x, k_face - MAG_T / 2, RAIL_ZC) * disc_y))
    for name, x_outer, sx in (("tower", -TOWER, 1), ("cap", P.BLOCKS_WIDE * W + CAP, -1)):
        for i, y in enumerate(END_MAG[1]):
            x = x_outer + sx * END_MAG[0]
            out.append((f"magnet_{name}_lid{i}", "z", f"{name}_lid", Pos(x, y, top + rec + MAG_T / 2) * disc_z))
            boss_top = top - END_BOSS[2]
            out.append((f"magnet_{name}_wall{i}", "z", f"{name}{NZ - 1}", Pos(x, y, boss_top - rec - MAG_T / 2) * disc_z))
    return out


def cover_sensors():
    """The cover loop's reeds and sensing magnets where they sit (T-0270): a list of (instance name, kind "reed" or
    "magnet", axis, holder instance, solid). One reed and one magnet per cover, eight covers for the MVP. A lid reed lies
    in its top bin's lintel, a back reed in its clip in the top rail's rear slot (T-0308), an end lid's in its top
    segment's corner boss; each sensing magnet is in its cover. Places as ICD-02 section 6 and cover_sensor.py."""
    import sys as _sys
    _sys.path.insert(0, str(_HERE.parent))
    from bought import reed_59010
    from build123d import Cylinder, Rot
    top, rec = NZ * H, SEAT_T - MAG_T
    reed = reed_59010.build()
    disc_z = Cylinder(MAG_D / 2, MAG_T)
    disc_y = Rot(90, 0, 0) * disc_z
    reed_z = top - REED_TOP_BELOW - REED_D / 2
    sense_z = top + LID_SENSE_REC + MAG_T / 2
    out = []
    for c in range(P.BLOCKS_WIDE):
        x0 = c * W
        out.append((f"reed_lid{c}", "reed", "x", f"bin{c}{NZ - 1}", Pos(x0 + LID_REED_X, LID_REED_Y, reed_z) * reed))
        out.append((f"magnet_sense_lid{c}", "magnet", "z", f"lid{c}", Pos(x0 + LID_SENSE_X, LID_REED_Y, sense_z) * disc_z))
        bx = x0 + BACK_REED_X
        out.append((f"reed_back{c}", "reed", "x", f"reed_holder{c}", Pos(bx, RAIL_BACK - BACK_REED_DEPTH, RAIL_ZC) * reed))
        out.append((f"magnet_sense_back{c}", "magnet", "y", f"back{c}",
                     Pos(x0 + BACK_SENSE_X, RAIL_BACK + rec + MAG_T / 2, RAIL_ZC) * disc_y))
    for name, outer, sx in (("tower", -TOWER, 1), ("cap", P.BLOCKS_WIDE * W + CAP, -1)):
        out.append((f"reed_{name}_lid", "reed", "x", f"{name}{NZ - 1}", Pos(outer + sx * END_REED_IN, END_REED_Y, reed_z) * reed))
        out.append((f"magnet_sense_{name}_lid", "magnet", "z", f"{name}_lid",
                    Pos(outer + sx * (END_REED_IN + MAG_OFFSET), END_REED_Y, sense_z) * disc_z))
    return out


def joint_contacts():
    """The cover loop's magnetic contacts where they sit (T-0453): a list of (instance name, "plug" or "socket", holder instance,
    solid), one pair at every joint of the bases, the tower's and the cap's included: N + 1 (ICD-02 section 6). The plug is in the
    left-hand base's right face, the socket in the right-hand one's left face (`_contact_seat`), each nose flush with its face."""
    import sys as _sys
    _sys.path.insert(0, str(_HERE.parent))
    from bought import magcon_5467
    from build123d import Rot
    plug, socket = Rot(0, 0, 180) * magcon_5467.half(CONTACT_HALF["plug"]), magcon_5467.half(CONTACT_HALF["socket"])
    y, z, last = CONTACT_YZ[0], CONTACT_YZ[1] - BASE_H, P.BLOCKS_WIDE
    out = []
    for j in range(last + 1):
        out.append((f"contact_plug{j}", "plug", f"base{j - 1}" if j else "tower_base", Pos(j * W, y, z) * plug))
        out.append((f"contact_socket{j}", "socket", f"base{j}" if j < last else "cap_base", Pos(j * W, y, z) * socket))
    return out


def foot_pad(x, y):
    """mm of plastic under the foot at bin x, y, so that the round-off of its top just touches the round pump (T-0566): 4.97 under the motor,
    3.30 under the thicker head. So the pump lies level, its lowest line PUMP_UP over the floor. With a sharp-edged foot it lies 0.4 higher."""
    r = PUMP_ROUND[0 if y < PUMP_AT[1] else 1] / 2
    d, tall, rnd = FOOT
    drop = math.sqrt((r + rnd) ** 2 - (abs(x - PUMP_AT[0]) - d / 2 + rnd) ** 2) - rnd        # the pump's axis over the foot's top
    return PUMP_UP + PUMP_ROUND[1] / 2 - drop - tall


def pump_feet():
    """The pump's four rubber feet in their collars on base 2's floor (T-0453): [(instance name, holder instance, solid)]. Each stands on
    its foot_pad() (T-0566). T-0413 settles the seat once B-002 has the pump in hand."""
    import sys as _sys
    _sys.path.insert(0, str(_HERE.parent))
    from bought import bumper_foot
    foot = bumper_foot.build()
    return [(f"pump_foot{k}", "base1", Pos(x, y, SHELL + foot_pad(x, y) - BASE_H) * foot) for k, (x, y) in enumerate(PUMP_FEET)]


def valve_fasteners():
    """The valve's two screws in the board deck (T-0541): [(instance name, holder instance, solid)], each head where it seats in its
    countersink, the smaller the head the deeper."""
    import sys as _sys
    _sys.path.insert(0, str(_HERE.parent))
    from bought import flat_6_32
    deep = (VALVE_SCREW[1] - flat_6_32.HEAD_D) / 2 / math.tan(math.radians(VALVE_SCREW[2] / 2))
    screw = flat_6_32.build()
    return [(f"valve_screw{k}", "deck_board", Pos(x, y, DECK_TOP - DECK_T + deep - 0.005 - BASE_H) * screw) for k, (x, y) in enumerate(valve_screws())]


def cover_moved(shape, pose):
    """A cover (as it sits in wall_assembly()) at one pose of its way off: see COVER_OFF."""
    tilt, lift, back = pose
    if tilt:
        shape = shape.rotate(Axis((0, *COVER_HINGE), (1, 0, 0)), -tilt)
    return Pos(0, back, lift) * shape


def cover_pairs():
    """(cover's magnet, partner, gap between their faces in mm) for every pair, measured on the placed solids."""
    mags = cover_magnets()
    out = []
    for (a, ax, _, sa), (b, _, _, sb) in zip(mags[0::2], mags[1::2]):
        ba, bb = _bb(sa), _bb(sb)
        k = 1 if ax == "y" else 2
        gap = max(ba[k] - bb[k + 3], bb[k] - ba[k + 3])
        coaxial = all(abs((ba[i] + ba[i + 3]) / 2 - (bb[i] + bb[i + 3]) / 2) < 1e-6 for i in range(3) if i != k)
        out.append((a, b, round(gap, 3), coaxial))
    return out


# --- checks: every acceptance criterion that geometry can answer ------------------------------------------------
def _vol(shape):
    try:
        return shape.volume if shape is not None else 0.0
    except Exception:
        return 0.0


def _common(a, b):
    return _vol(a & b)


def _bb(shape):
    b = shape.bounding_box()
    return (b.min.X, b.min.Y, b.min.Z, b.max.X, b.max.Y, b.max.Z)


def _touch(a, b, grow=0.0):
    return all(a[i] < b[i + 3] + grow and b[i] < a[i + 3] + grow for i in range(3))


def droop_mm():
    """How far the tray face can hang when fully out, from the play of the runners in the bay (no bending)."""
    engaged = BAY_REAR - TRAY_SIDE + TAIL - EJECT + SHELL       # runner length still inside the bay
    play = TRAY_GAP + RUN_TOP * math.sqrt(2)                    # up-and-down play: gap below, sloped gap above
    return play * (EJECT + SHELL) / engaged, engaged


def shelf_sag(bin_solid, cards=NX * NY * P.POCKET_CAPACITY, modulus=E_PLA, stiffening=1.0):
    """Estimate of how far the back edge of a bin hangs when it stands on the lintel of the bin below.

    The bin above touches the one below only along the lintel, so it is a shelf. The soft section is the neck of
    the bin below, between its pocket walls and its lintel: a strip W wide, SHELL + MOUTH_Y thick, NECK_TOP - WALL_H
    tall, bent by the weight of the bin above. Beam arithmetic on [assumed] PLA: an order of magnitude, not a result.
    `stiffening` multiplies the plain neck's stiffness: the land webs (ADR-0016 Amendment 1); mech uses 5.5.
    The moment is ADR-0016 Amendment 2, B4's (1.49 N m full, lanes/mech/section_check.py `m_full`): the bin's plastic at
    its drawn centroid and the cards at their rows (mean y = D / 2), not, as T-0067 had it, everything at the centroid.
    Returns (sag at the back edge in mm, moment in N mm, pull on the three clips in N).
    """
    g = 9.81 / 1000
    plastic = bin_solid.volume / 1000 * PLA_G_CM3 * g                                  # N; the bin taken as solid plastic
    moment = plastic * (bin_solid.center().Y + SHELL / 2) + cards * CARD_G * g * (sum(POCKET_Y) / NY + SHELL / 2)   # about the middle of the front wall
    thick, tall = SHELL + MOUTH_Y, NECK_TOP - WALL_H
    angle = moment * tall / (modulus * W * thick ** 3 / 12 * stiffening)
    return angle * D, moment, moment / (LINTEL_Y + SHELL / 2)


def lid_sag(modulus=E_PLA / 2):
    """How far a lid plate over a bin sags, as a plate strip W wide, LID_T thick, simply supported between the middle of
    the bin's front (lintel top) and the top guide rail's centre. Beam arithmetic on [assumed] PLA at half its short-term
    stiffness (creep over months). Returns (mm per kg standing at the middle, mm under its own weight, room left above
    the beam band in mm, P.LID_CLEARANCE_MM)."""
    span = GUIDE_Y - (LINTEL_Y - SHELL) / 2                       # 222.5 mm between the support lines
    i = W * LID_T ** 3 / 12
    per_kg = 9.81 * span ** 3 / (48 * modulus * i)
    own = W * (Y_BACK + 2 * SHELL) * LID_T / 1000 * PLA_G_CM3 / 1000 * 9.81 / (Y_BACK + 2 * SHELL)   # N/mm along the span
    self_sag = 5 * own * span ** 4 / (384 * modulus * i)
    return per_kg, self_sag, P.LID_CLEARANCE_MM


RAIL_I, E_ALU = 6531.0, 69000.0   # mm4 2020 V-slot [verified, finding T-0077, as lanes/mech/section_check.py]; MPa [assumed] textbook
LEDGE_TOL = 0.2               # mm a socket's ledge may print low [assumed] until B-003: the rail, and the lids on it, come down by it


def lid_load_kg():
    """The one figure for what may stand on a lid (review of T-0124, for ADR-0018 via T-0153), from the drawn supports.

    Two things limit it: (a) on a lid's rear edge mid-span everything goes into the top guide rail, which sags between its
    supports until the lid lands on the back covers' heads (COVER_TOP_GAP); (b) at a lid's centre mid-span the plate sags
    (lid_sag(), PLA at half stiffness) and its rear support comes down by half of what the rail sags under half the load,
    until it meets the beam band (P.LID_CLEARANCE_MM). Both lose LEDGE_TOL first and the rail's sag under the lids alone.
    Returns a dict; "kg" is the smaller, the figure to quote.
    """
    # T-0252: the rail is held at the tower socket and at every joint frame's rib, so its spans are the supports' gaps:
    # 216 mm between frames (an add-on column), and the starter's first, tower socket's centre to the first frame, longer.
    # The longest governs, each taken as simply supported (the starter's piece runs on over the frame at x 216, which
    # only stiffens it); section_check.py's part 0027 takes the same two spans.
    supports = [top_rail_span()[0] + END_SEAT_L / 2] + frame_x()
    spans = [b - a for a, b in zip(supports, supports[1:])]
    span = max(spans)                                                                       # 307: tower socket to x 216
    rail_per_kg = 9.81 * span ** 3 / (48 * E_ALU * RAIL_I)
    lid_n = build_lid(first=True).volume / 1000 * PLA_G_CM3 / 1000 * 9.81
    w = 0.5 * lid_n / W                                                                     # N/mm: half of a lid on its column
    rail_own = 5 * w * span ** 4 / (384 * E_ALU * RAIL_I)
    plate_per_kg, plate_own, room = lid_sag()
    rear = (COVER_TOP_GAP - LEDGE_TOL - rail_own) / rail_per_kg
    centre = (room - LEDGE_TOL / 2 - plate_own - rail_own / 2) / (plate_per_kg + rail_per_kg / 4)
    # T-0188: the lift's budget. The 1.9 mm room is not all the lid's: the lift sits +-0.5 mm about its travel height and
    # both home trips meet a lid (ICD-01 section 5, T-0198). mech's lanes/mech/lift_tolerance.py holds that budget for
    # ADR-0027's 196 mm lid; the figure to quote is the smallest of its three limits at the drawn thickness.
    lift = min(_lift_tolerance().lid_limit_kg(LID_T))
    addon = W ** 3 / (48 * E_ALU * RAIL_I) * 9.81
    rear_addon = (COVER_TOP_GAP - LEDGE_TOL - 5 * w * W ** 4 / (384 * E_ALU * RAIL_I)) / addon
    return {"kg": min(rear, lift), "lift_kg": lift, "rear_edge_kg": rear, "centre_kg": centre, "span_mm": span,
            "spans_mm": spans, "addon_span_mm": W, "rear_edge_addon_kg": rear_addon,
            "rail_mm_per_kg": rail_per_kg, "rail_own_mm": rail_own, "plate_mm_per_kg": plate_per_kg}


def _lift_tolerance():
    """lanes/mech/lift_tolerance.py (stdlib only): the lift's budget at travel height and at both home trips."""
    import importlib.util
    path = _HERE.parents[1] / "lanes" / "mech" / "lift_tolerance.py"
    spec = importlib.util.spec_from_file_location("lift_tolerance", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.LID_T_DRAWN == LID_T, "lanes/mech/lift_tolerance.py budgets another lid thickness than the one drawn"
    return mod


def neck_second_moment(bin_solid, webs=True, slab=0.02):
    """Second moment (mm^4) of the drawn neck section that carries an upper bin, about its own centroid, for bending
    front to back: a horizontal slice through the middle of the neck, everything in front of the lintel's back face.
    `webs=False` takes the land webs out first, which gives the shelf as T-0067 drew it. Measured on the solid."""
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    z = (WALL_H + NECK_TOP) / 2
    cut = box(-1, W + 1, -SHELL - 1, LINTEL_Y, z - slab / 2, z + slab / 2)
    body = bin_solid
    if not webs:
        for x in LAND_WEB_X:
            body = body - box(x - LAND_WEB_T / 2, x + LAND_WEB_T / 2, MOUTH_Y + 1e-3, LINTEL_Y, WALL_H, NECK_TOP)
    piece = body & cut
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(piece.wrapped, props)
    return props.MatrixOfInertia().Value(1, 1) / slab        # Ixx = integral of (y^2 + z^2) dV; z^2 is negligible in a thin slab


WALL_DEPTHS = (0.05, 0.75, 1.5, 2.25, SHELL - 0.1)     # where a 3 mm wall is sampled, measured in from its outer face


def see_through(lo, hi, axis, pieces, depths=WALL_DEPTHS, thin=0.05, probe=1.0):
    """Area (mm2) through which one can look straight through a wall of the machine, ignoring slits under `probe` mm.

    `lo`, `hi`: opposite corners of the wall slab; `axis`: 0, 1 or 2, the direction one looks along. The slab is
    sampled in thin layers at `depths`; a line of sight exists only where every layer is empty. Sliding fits (0.2
    to 0.3 mm around a tray face) are slits and do not count; a hole about 2.5 mm across or more does. A skin
    that lies between two sampled depths is missed, which errs toward reporting an opening.
    """
    slab = box(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])
    sb, left = _bb(slab), slab
    for p in pieces:
        if _touch(sb, _bb(p)):
            left = left - p
            if _vol(left) < 1e-6:
                return 0.0
    sight = None
    for k in depths:
        a, b = list(lo), list(hi)
        a[axis], b[axis] = lo[axis] + k, lo[axis] + k + thin
        layer = left & box(a[0], b[0], a[1], b[1], a[2], b[2])
        if _vol(layer) < 1e-9:                      # this layer is solid right across
            return 0.0
        layer = Pos(*[(-k if i == axis else 0) for i in range(3)]) * layer
        sight = layer if sight is None else sight & layer
        if _vol(sight) < 1e-9:
            return 0.0
    for i in range(3):
        if i != axis:
            sight = sight & (Pos(*[(probe if j == i else 0) for j in range(3)]) * sight)
            if _vol(sight) < 1e-9:
                return 0.0
    return _vol(sight) / thin


def _base_joint(at, kind, track):
    """The checks of the base joint (ADR-0027 sections 2 and 3, T-0187) on the assembled wall. Returns its numbers."""
    eps, nx, out = 1e-3, P.BLOCKS_WIDE, {}
    bases = ["tower_base"] + [f"base{c}" for c in range(nx)] + ["cap_base"]
    faces = [c * W for c in range(nx + 1)]                               # x of each joint face: tower|0, 0|1, ..., last|cap
    for (left, right), xf in zip(zip(bases, bases[1:]), faces):
        a, b = at[left], at[right]
        reach = a & box(xf, xf + 20, -SHELL, TROUGH_Y0, SHELL - BASE_H, 0)             # what the left base puts into the right
        pins = sum(_vol(reach & box(xf, xf + 20, y - 4, y + 4, z - BASE_H - 4, z - BASE_H + 4)) for y, z in PIN_YZ)
        assert pins > 2 * 50.0, f"the pins of {left} do not reach into {right}"
        assert _common(a, b) < eps, f"{left} and {right} overlap at their joint"
        # the barb hooks the inside of the right base's wall: pushed 0.01 mm apart, the catch meets the wall
        catch = box(xf + SHELL - 0.5, xf + SHELL + LATCH_FLAT, LATCH_Y[0] - LATCH_BARB, LATCH_Y[0], LATCH_Z[0] - BASE_H, LATCH_Z[1] - BASE_H)
        assert _vol(a & catch) > 10.0 and _vol((Pos(-0.01, 0, 0) * (a & catch)) & b) > 1e-4, f"the latch of {left} does not hook {right}"
        out.setdefault("joints_checked", 0)
        out["joints_checked"] += 1
    # the loop's moving lane stays clear in every bin base, the seam saddle's tongue included (ICD-01 section 6)
    for c in range(nx):
        lane = box(c * W, (c + 1) * W, 138.0, 153.0, SHELL - BASE_H, 0)
        for t in (f"base{c}", f"base{c - 1}" if c else "tower_base"):
            assert _vol(at[t] & lane) < eps, f"{t} stands in the cable loop's lane (y 138 to 153) under column {c}"
    # every rail piece but the first starts on the tongue of the base to its left, with the wedge rib in its slot
    pieces = track_rail_pieces()
    assert [round(b - a, 3) for a, b in pieces] == [round(2 * W - top_rail_span()[0], 3)] + [W] * (nx - 2), "the rail pieces are not 543 and 216 mm"
    for x0, x1 in pieces[1:]:
        c = round(x0 / W)
        left = at[f"base{c - 1}"]
        tongue = left & box(x0, x0 + SEAM_TONGUE, TRACK_Y - SADDLE_W / 2, TRACK_Y + SADDLE_W / 2, -BASE_H, -BASE_H + TRACK_Z0 + WEDGE_H)
        assert abs(tongue.bounding_box().max.X - (x0 + 12.0)) < 1e-3, f"the seam saddle under x {x0:g} does not project 12 mm (ADR-0027)"
        piece = rail_body(x0, x1, TRACK_Y, -BASE_H + TRACK_Z0, up=1)
        under = box(x0, x0 + SEAM_TONGUE, TRACK_Y - SADDLE_W / 2, TRACK_Y + SADDLE_W / 2, -BASE_H, -BASE_H + TRACK_Z0 + 2)
        assert _vol((Pos(0, 0, -0.01) * piece) & left & under) > 1e-4, f"the rail piece from x {x0:g} does not lie on its tongue"
        assert _vol(left & under & Pos(0, 0, 0) * piece) < _vol(leaf(0)) + eps, f"the rail piece from x {x0:g} does not fit the wedge rib"
    # the last piece's leaf stands on its end face: shifted 0.01 mm toward the cap, the rail meets it
    xe = pieces[-1][1]
    last = at[f"base{nx - 1}"]
    assert _vol(last & Pos(0.01, 0, 0) * track) > _vol(last & track) + 1e-6, "the leaf at the end of the line does not touch the rail's end"
    out.update(rail_pieces_mm=[round(b - a, 1) for a, b in pieces], seam_tongue_mm=SEAM_TONGUE, rail_end_x=xe)
    return out


def _cap_checks(at, kind):
    """The end cap as ADR-0027 Amendments 1 and 2 and ICD-01 section 6 have it (T-0191): 82 mm wide; no saddle and no rail in
    its base; the rack stub carrying on the rack's pitch from the last base; the striker leaf and the stop face where
    section_check.py puts them; nothing else at y 227 to 239 below z -2; and the base's joint face clear for the last
    base's tongue and leaf (x 0 to 12 into the cap, y 153 to 177, T-0187)."""
    eps, out = 1e-3, {}
    nx, face = P.BLOCKS_WIDE, P.BLOCKS_WIDE * W
    cap = at["cap_base"]
    assert abs(CAP - _S.CAP_W_0027) < 1e-9 and abs(_S.cap_need_0027 - CAP) < 1e-6, "the cap is not ADR-0027's 82 mm, or 82 is no longer what the drive needs"
    inner = face + CAP - SHELL
    assert abs(inner - (face + STOP_U) - _S.STOP_CLEAR) < 1e-9, "the stop face is not 0.5 mm proud of the cap's inner wall"
    # the stub: 22 teeth, gap to gap with the last base's rack, so the pinion rolls across the joint on one pitch
    z = (_rack.FLOOR_Z_BIN + 0.5, _rack.CURB_Z1_BIN - 0.5)
    tip = lambda x0, x1, part: _vol(part & box(x0, x1, _rack.ROOT_Y + 0.1, _rack.TIP_Y - 0.1, *z))
    for k in range(STUB_TEETH):
        xc = face + (k + 0.5) * _rack.PITCH
        assert tip(xc - 0.2, xc + 0.2, cap) > 1e-3, f"no stub tooth at x {xc:.2f}"
        assert tip(xc + _rack.PITCH / 2 - 0.1, xc + _rack.PITCH / 2 + 0.1, cap) < eps, f"the stub's gap at x {xc + _rack.PITCH / 2:.2f} is filled"
    last = face - 0.5 * _rack.PITCH
    assert tip(last - 0.2, last + 0.2, at[f"base{nx - 1}"]) > 1e-3, "the last base's rack does not end a half pitch before the cap"
    stub_end = face + STUB_L
    assert tip(stub_end + 0.1, inner, cap) < eps, "the cap has teeth past its 22-tooth stub"
    pin_x = face - PX / 2 + _S.STRIKER_GAP + _S.STOP_PAST + _S.TM_XC   # the pinion's axis with the cart on the hard stop
    assert stub_end - pin_x >= _S.MESH_HALF, "under two teeth of the stub ahead of the pinion's axis at the hard stop (section_check.py MESH_HALF)"
    # the striker leaf and the stop face
    u0, u1, y0, y1, z0, z1 = STRIKER
    leaf_box = striker_box(face, z0 + 0.01)
    assert abs(_vol(cap & leaf_box) - _vol(leaf_box)) < eps, "the striker leaf is not where ICD-01 section 6 puts it"
    assert _vol(cap & box(face + u0, face + u1, y0, LEAF_RELIEF[0], LEAF_RELIEF[1], z1)) < eps, "the leaf's corner is not relieved for the switch's web"
    for dx in (-0.02, 0.02):
        assert _vol(cap & box(face + (u0 if dx < 0 else u1) + dx - 0.01, face + (u0 if dx < 0 else u1) + dx + 0.01, y0, y1, z0 + 0.5, z1 - 0.5)) < eps, \
            "the leaf is not free on both faces: it must bend"
    assert _vol(cap & box(face + u0, face + u1, y0, y1, z1, z1 + 1.0)) < eps, "something stands on the leaf's top"
    s0, _, sy0, sy1, sz0, sz1 = STOP_FACE
    assert _vol(cap & box(face + s0, inner, sy0, sy1, sz0, sz1)) > 0.99 * (inner - face - s0) * (sy1 - sy0) * (sz1 - sz0), "no stop face"
    assert _vol(cap & box(face + s0 - 0.01, face + s0, sy0, sy1, sz0, sz1)) < eps, "the stop face is not where the mount stops"
    back = _rack.S.WE_Y + _S.WE_RD_LEAF_B / 2
    keep = box(face, inner, STRIKER_CLEAR[0], STRIKER_CLEAR[1], -BASE_H + SHELL, STRIKER_CLEAR[2])
    for t, sld in at.items():
        inside = sld & keep if kind[t].startswith("cap") else None
        if inside is not None and _vol(inside) > eps:
            assert _vol(inside - box(face + u0, face + u1, y0, y1, z0 - 0.1, z1)) < eps, f"{t} stands at y 227 to 239 below z -2, where only the leaf may be"
    # the joint face: the last base's tongue and leaf have x 0 to 12 into the cap at y 153 to 177 (T-0187)
    tongue = box(face, face + SEAM_TONGUE, TRACK_Y - SADDLE_W / 2, TRACK_Y + SADDLE_W / 2, -BASE_H + SHELL + 0.01, 0)
    assert _vol(cap & tongue) < eps, "the cap base stands where the last base's seam saddle and leaf project"
    assert _vol(cap & box(face, inner, TRACK_Y - SADDLE_W / 2, TRACK_Y + SADDLE_W / 2, -BASE_H + SHELL + 0.01, -BASE_H + TRACK_Z0 + 0.5)) < eps, \
        "the cap base still has a saddle or a stop for the track rail"
    out.update(cap_width_mm=CAP, cap_stub_teeth=STUB_TEETH, cap_stub_mm=round(STUB_L, 2),
               cap_stub_past_two_teeth_at_hard_stop_mm=round(stub_end - pin_x - _S.MESH_HALF, 2),
               cap_leaf_face_x=round(face + u0, 2), cap_leaf_face_into_cap_mm=round(u0, 2),
               cap_stop_face_x=round(face + s0, 2), cap_leaf_back_to_rear_wall_mm=round(Y_BACK - back, 2))
    return out


def _tray_hold_checks(io, eps):
    """ADR-0016 Amendment 4 as re-placed by T-0165, drawn (T-0182): the drawn tray, input/output bin, plug, seated switch
    and nose do what section_check.py part 14 says, for the tray at the bin's first opening. Returns figures."""
    d2f = _d2f()
    S, cx, out = section(), POCKET_X[0], {}
    tray, plug = build_tray(cx), build_plug(cx)
    case, lever = seated_switch(cx)
    screw = nose(cx)
    # nothing shares volume: the switch in its pocket and shaft, the lever in its room, the plug in its window, the boss
    # through the plug, the screw in its tapping hole
    for a, an, b, bn in ((io, "the bin", case, "the switch"), (io, "the bin", lever, "the lever"), (io, "the bin", plug, "the plug"),
                         (io, "the bin", tray, "the shut tray"), (plug, "the plug", tray, "the shut tray"), (plug, "the plug", case, "the switch"),
                         (plug, "the plug", lever, "the pressed lever"), (tray, "the tray", case, "the switch"), (tray, "the tray's boss", lever, "the lever"),
                         (screw, "the nose", case, "the switch"), (screw, "the nose", tray, "its tray"), (io, "the bin", screw, "the nose")):
        assert _common(a, b) < eps, f"{an} and {bn} share volume"
    # the nose's point reaches the lever: it touches the lever's face at the press point (no gap, no overlap)
    gap = lever.distance_to(screw)
    assert gap < 0.05, f"the nose's point stands {gap:.3f} mm off the lever"
    # the lever at rest stands free, clear of the plug by at least what FP max. leaves (T-0228); were it ever to reach the
    # plug, its tip A is over solid plug, not over the hole
    _, rest = seated_switch(cx, slide=S.FLANGE_T + 10.0)
    rest_gap = rest.distance_to(plug)
    assert rest_gap >= S.rd_free_y - S.PLUG_IN - 1e-6, f"the lever at rest comes within {rest_gap:.2f} mm of the plug"
    tip_pad = box(cx + S.rd_A_x - 1.0, cx + S.rd_A_x, S.PLUG_IN - 0.01, S.PLUG_IN, S.sw_zc - d2f.LEVER_W / 2, S.sw_zc + d2f.LEVER_W / 2)
    hole = _cyl_y(cx + S.press_x, S.sw_zc, -SHELL - 1.0, 1.0, S.PLUG_HOLE / 2)
    assert _common(hole, Pos(0, -0.02, 0) * tip_pad) < eps, "the lever's tip rests over the plug's hole"
    # the tray slides out past the plug without touching it: the boss leaves through the hole
    for slide in (0.5, 1.5, 3.0):
        assert _common(build_tray(cx, slide), plug) < eps, f"the tray's boss hits the plug {slide} mm out"
    # the lip covers the window and the magnet seats face each other, 1.0 mm apart
    lip = tray & box(cx - W, cx + W, -SHELL - S.FLANGE_T, -SHELL, 0, H)
    (px0, px1), _ = _switch_room()
    face_win = box(cx + px0, cx + px1, -SHELL - 0.5, -SHELL, *S.win)
    assert _vol(face_win - Pos(0, -0.01, 0) * box(cx - LIP_HALF, cx + LIP_HALF, -SHELL - 0.5, -SHELL + 0.01, TRAY_Z0, S.FLANGE_TOP)) < eps
    assert _vol(lip) > 0 and abs(lip.bounding_box().max.Z - S.FLANGE_TOP) < 1e-6, "the lip does not reach z 67"
    mags = _cyl_y(cx, S.TRAY_MAG_Z, -SHELL - S.FLANGE_T + 0.1, -SHELL - (S.FLANGE_T - S.MAG_SEAT[1]), MAG_D / 2)
    assert _common(mags, tray) < eps, "the lip's magnet does not fit its seat"
    bin_mag = _cyl_y(cx, S.TRAY_MAG_Z, -SHELL + 0.1, -SHELL + 0.1 + MAG_T, MAG_D / 2)
    assert _common(bin_mag, io) < eps, "the bin's magnet does not fit its seat"
    # the wires' way: the lug shaft opens into the hollow of the lintel
    probe = box(cx + S.sw_x0 + 4.0, cx + S.sw_x0 + 8.0, S.shaft[0] - 1.0, S.shaft[0] - 0.5, S.shaft[1] + 0.5, S.IO_SOLID_TO + 5.0)
    assert _common(probe, io) < eps, "the lug shaft does not reach the lintel's hollow"
    faults = tray_wire_faults(io)                                       # and from there out at the left end (T-0415)
    assert not faults, "; ".join(faults)
    assert TW_END_Y[1] < BEAM_TIP_Y, "the trays' wires leave the bin in the beam's way"
    out.update(tray_wire_hole_mm=[round(TW_END_Y[1] - TW_END_Y[0], 2), TW_Z], tray_wire_fish_radius_mm=round(min(fish_path(c, FISH_D)[1] for c in POCKET_X), 1))
    out.update(tray_lip_mm=[round(-SHELL - S.FLANGE_T, 2), -SHELL, round(S.FLANGE_TOP, 2)], seated_switch_case_z_mm=[S.sw_z0, round(S.sw_z1, 2)],
               nose_point_to_lever_mm=round(gap, 3), lever_at_rest_to_plug_mm=round(rest_gap, 2), plug_mm=[round(v, 2) for v in (plug.bounding_box().size.X, plug.bounding_box().size.Y, plug.bounding_box().size.Z)],
               machine_depth_over_lips_mm=round(OUTSIDE[1] + S.FLANGE_T, 2))
    return out


def covers_come_off(at, kind, eps=1e-3):
    """ADR-0018 / T-0152: any one cover comes off with every other piece in place (the joint frames among them), by the
    poses of COVER_OFF: a lid lifted straight up, a back cover tilted back about the outer edge of its foot (its head
    26 mm out at 7.5 degrees), lifted off its tongues and carried back, each pose clear of every other piece."""
    boxes = {t: _bb(s) for t, s in at.items()}
    covers = [t for t in at if kind[t] in ("lid", "tower_lid", "cap_lid", "back")]
    for t in covers:
        moved = [cover_moved(at[t], pose) for pose in COVER_OFF[kind[t]]]
        if kind[t] == "back":
            tilted = cover_moved(at[t], next(p for p in COVER_OFF["back"] if p[0] == 7.5))
            assert _bb(tilted)[4] > _bb(at[t])[4] + 20, "the tilt test turns the cover the wrong way"
            assert _bb(moved[-1])[1] > _bb(at[t])[4], "a back cover's last pose is not clear behind the wall"
        else:
            assert _bb(moved[-1])[2] > max(b[5] for o, b in boxes.items() if o != t), "a lid's last pose is not clear above the wall"
        for m in moved:
            mb = _bb(m)
            for o, so in at.items():
                if o != t and _touch(mb, boxes[o]):
                    assert _common(so, m) < eps, f"{o} is in the way of {t} coming off"
    return len(covers)


def covers_between_frames(at, kind):
    """ADR-0027 / O-5 (T-0251): every bin column's lid and back cover lies between its two joint frames (the first
    column's between the tower and its frame), COVER_SEAM clear of each strut or post, so adding a column replaces no
    cover. Returns {cover: (x0, x1)}."""
    seams = frame_x()
    frames = sorted((t for t in at if kind[t] == "frame"), key=lambda t: _bb(at[t])[0])
    assert [round(_bb(at[t])[0] + FRAME_HALF, 6) for t in frames] == seams, "not one joint frame at every column's right edge"   # its
                                                                                # left face; the rib runs 2 mm past its right (T-0252)
    out = {}
    for c in range(P.BLOCKS_WIDE):
        lo = c * W + (0.0 if c == 0 else FRAME_HALF + COVER_SEAM)
        hi = (c + 1) * W - FRAME_HALF - COVER_SEAM
        for t in (f"lid{c}", f"back{c}"):
            b = _bb(at[t])
            assert b[0] >= lo - 1e-6 and b[3] <= hi + 1e-6, f"{t} spans x {b[0]:.1f} to {b[3]:.1f}: wider than its column between frames"
            for f in frames:
                assert _common(at[t], at[f]) < 1e-3, f"{t} runs into {f}"
                assert _common(at[t], at[f.replace("frame", "strut")]) < 1e-3, f"{t} runs into {f}'s strut"
            out[t] = (round(b[0], 2), round(b[3], 2))
    return out


def _frame_checks(at, kind, top_rail, eps=1e-3):
    """The joint frames (ADR-0027 section 2, T-0251): where they stand, what they lie on, and the hook."""
    frames = sorted((t for t in at if kind[t] == "frame"), key=lambda t: _bb(at[t])[0])
    widths = covers_between_frames(at, kind)
    nx, nz = P.BLOCKS_WIDE, P.BLOCKS_HIGH
    printed = {}
    for name in ("bin_frame", "bin_strut"):
        _sz = PIECES[name]().bounding_box().size
        printed[name] = sorted((_sz.X, _sz.Y, _sz.Z))
        assert printed[name][-1] <= 250.0 and printed[name][0] <= FRAME_HALF + SEAM_TONGUE + 1e-6, f"{name} does not print flat on the A1: {printed[name]}"
    tension = {}
    for c, t in enumerate(frames):
        f, st = at[t], at[t.replace("frame", "strut")]
        assert f.is_valid and st.is_valid and len(f.solids()) == len(st.solids()) == 1, f"{t} or its strut is not one solid"
        # the joint (T-0332): the strut lies on the plate's lap, the groove's front face bears on its ridge the moment the rail
        # is pushed back, its screws have thread to bite and a head to stand on; it lifts straight out with everything else in
        # place, and the piece that stays is behind the bins that come down in front of it
        assert _common(f, st) < eps, f"{t} and its strut do not fit"
        lap = box(-1e4, 1e4, JOINT_LAP[0], JOINT_LAP[1], -1e4, 1e4)
        assert _vol(f & lap & Pos(0, 0, -0.01) * st) / 0.01 > 150.0, f"{t}'s strut does not lie on the post's plate"
        assert _common(Pos(0, 0.01, 0) * f, st) > 0.1, f"{t} has play backward on its strut"
        assert _common(Pos(0, -JOINT_FIT + 0.01, 0) * f, st) < eps, f"{t}'s strut has no room to drop in"
        for screw in joint_screws():
            sc = Pos((c + 1) * W, 0, nz * H) * screw
            assert _common(sc, f) > 0.8 * math.pi / 4 * (4.0 - TAP_M2 ** 2) * JOINT_Z and _common(sc, st) < eps, f"{t}: a strut's screw has no thread or no hole"
            assert _common(Pos(0, 0, -0.01) * sc, st) > 0.01 and _bb(sc)[2] >= nz * H - 1e-6, f"{t}: a strut's screw stands under the ceiling or its head on nothing"
            assert all(_common(sc, at[o]) < eps for o in at if o not in (t, t.replace("frame", "strut")) and _touch(_bb(sc), _bb(at[o]))), f"{t}: a strut's screw meets a cover"
        for up in (0.1, 1.0, 2.5, 6.0, 12.0):
            m = Pos(0, 0, up) * st
            for o, so in at.items():
                if o != t.replace("frame", "strut") and _touch(_bb(m), _bb(so)):
                    assert _common(m, so) < eps, f"{o} is in the way of {t}'s strut coming out"
        assert _bb(f)[1] >= max(_bb(at[o])[4] for o in at if kind[o] in ("bin", "io")) + 1.0, f"{t} stands over the bins: it would have to come off for the next column"
        assert _vol(f & Pos(0, 0, 0.01) * top_rail) > 1e-4, f"{t}'s strut does not lie on the top guide rail"
        below = [f"base{c}", f"base{c + 1}" if c + 1 < nx else "cap_base"]
        for b in below:
            assert _vol(f & Pos(0, 0, 0.01) * at[b]) > 1e-4, f"{t}'s post does not stand on {b}'s rear wall"
        tops = [f"bin{c}{nz - 1}"] + ([f"bin{c + 1}{nz - 1}"] if c + 1 < nx else [])
        for b in tops:
            assert _vol(st & Pos(0, 0, 0.01) * at[b]) > 1e-4, f"{t}'s strut does not lie on {b}'s front"
            # the hook: pulled back by the mast's push, the tab bears on the slot's rear face at once (no play backward),
            # and has room forward
            assert _vol(Pos(0, 0.01, 0) * st & at[b]) > 1e-4, f"{t}'s tab does not bear on the rear face of {b}'s slot"
            assert _common(Pos(0, -(SLOT_Y[1] - SLOT_Y[0] - TAB_T) + 0.01, 0) * st, at[b]) < eps, f"{t}'s tab has no room in {b}'s slot"
            tension[t] = tension.get(t, 0) + 1
    # T-0252: the rib under the strut's rear end stands in the top rail's top slot from 10 mm left of the seam to 12 mm
    # right of it. It fits (no overlap), it is in the slot of the piece on each side of a seam, and it has no play across:
    # moved 0.05 mm either way along y, its wedges meet the slot's lips. So the frame, located by its tabs (no play
    # backward, above), locates the rail; the tower socket stands SOCKET_Y_PLAY off the rail and its pad screw is set to
    # it (`_top_rail_checks()`).
    seams = {round(x0, 6) for x0, _ in top_rail_pieces()[1:]}
    for t in frames:
        f, xs = at[t], _bb(at[t])[0] + FRAME_HALF
        rib = f & box(xs - FRAME_HALF - 1, xs + SEAM_TONGUE + 1, GUIDE_Y - RAIL_SLOT / 2, GUIDE_Y + RAIL_SLOT / 2, nz * H - 6.0, nz * H - 1e-3)
        assert _vol(rib) > 50.0, f"{t} has no rib in the top guide rail's top slot"
        rb = _bb(rib)
        assert abs(rb[0] - (xs - FRAME_HALF)) < 1e-3 and abs(rb[3] - (xs + SEAM_TONGUE)) < 1e-3, \
            f"{t}'s rib does not run from {FRAME_HALF:g} mm left of the seam to {SEAM_TONGUE:g} mm right of it (ADR-0027)"
        assert _common(f, top_rail) < eps, f"{t}'s rib does not fit the top guide rail's slot"
        for dy in (-0.05, 0.05):
            assert _common(Pos(0, dy, 0) * f, top_rail) > eps, f"{t}'s rib has play across the rail's slot: it would not line the ends up"
        if round(xs, 6) in seams:
            for a, b in ((xs - FRAME_HALF, xs), (xs, xs + SEAM_TONGUE)):
                piece = next(rail_body(x0, x1, GUIDE_Y, nz * H, up=-1, far_slot=True) for x0, x1 in top_rail_pieces() if x0 < (a + b) / 2 < x1)
                assert _common(Pos(0, 0.05, 0) * (f & box(a, b, 0, 300, nz * H - 6.0, nz * H)), piece) > eps, \
                    f"{t}'s rib is not in the slot of the rail piece at x {a:g} to {b:g}"
        # the snap (T-0332): 0.2 mm of slack, then its barbs hold the rail's lips, those of both ends at a seam
        assert _common(Pos(0, 0, 0.19) * f, top_rail) < eps, f"{t}'s snap is tight in the rail's slot"
        for a, b in ((xs + SNAP_X[0], xs), (xs, xs + SNAP_X[1])):
            if b <= top_rail_span()[1] + 1e-6:
                assert _common(Pos(0, 0, 0.4) * f & box(a, b, 0, 300, 0, 300), top_rail) > 0.1, f"{t}'s snap does not hold the rail at x {a:g} to {b:g}"
    assert snap_leg_strain() <= SNAP_STRAIN_MAX, f"the frame's snap legs would be strained {snap_leg_strain():.1f} % going in; {SNAP_STRAIN_MAX:.2f} is the limit"
    tab = _tab(1)
    area = _vol(tab & box(-50, 50, SLOT_Y[1] - 0.05, SLOT_Y[1], -50, 50)) / 0.05
    return dict(joint_frames=len(frames), joint_frame_printed_mm=tuple(round(v, 1) for v in printed["bin_frame"]),
                joint_strut_printed_mm=tuple(round(v, 1) for v in printed["bin_strut"]), joint_strut_g=round(PIECES["bin_strut"]().volume / 1000 * PLA_G_CM3),
                frame_snap_strain_pct=(round(snap_leg_strain(), 2), round(SNAP_STRAIN_MAX, 2)),
                frame_rib_mm=(-FRAME_HALF, SEAM_TONGUE), top_rail_seams_held=sorted(seams),
                joint_frame_g=round(PIECES["bin_frame"]().volume / 1000 * PLA_G_CM3),
                hook_tabs_bearing=tension, hook_tab_bearing_mm2=round(area, 1), cover_x_mm=widths)


def _reed_holder_checks(at, top_rail, eps=1e-3):
    """The back reeds' clips (T-0308): in, held, reached by hand with the back cover off, and the two wires' way clear."""
    out = {}
    assert 2 * (RH_HALF - RH_ARM_T - RH_BARB - 0.05) >= WIRE_D, "a pinched pair of arms closes on the reed's leads"
    for c in range(P.BLOCKS_WIDE):
        t, dx = f"reed_holder{c}", c * W
        h = at[t]
        assert h.is_valid and len(h.solids()) == 1, f"{t} is not one solid"
        assert _common(h, top_rail) < eps, f"{t} does not fit the rail's rear slot"
        assert _common(Pos(0, 0.5, 0) * h, top_rail) > 0.5, f"{t}'s barbs do not hold under the slot's lips"
        assert _common(Pos(0, 0.3, 0) * h, at[f"back{c}"]) < eps, f"{t} is within 0.3 mm of its back cover"
        gap = RH_BOSS_GAP
        for s in (1, -1):                          # the cover's sensing boss keeps it at its place along the slot
            assert _common(Pos(s * (gap - 0.01), 0, 0) * h, at[f"back{c}"]) < eps < _common(Pos(s * (gap + 0.05), 0, 0) * h, at[f"back{c}"]), \
                f"{t} is not kept within {gap} mm by its cover's boss"
        thin = Pos(dx, 0, 0) * reed_holder_pinched()
        others = [s for o, s in at.items() if o not in (t, f"back{c}") and _touch(_bb(s), _bb(h), grow=20.0)]
        for back in (0.5, 1.0, 2.0, 3.5, 5.0, 8.0, 15.0):     # pinched, straight out of the slot, only its own back cover off
            m = Pos(0, back, 0) * thin
            assert _common(m, top_rail) < eps and all(_common(m, s) < eps for s in others), f"{t} does not come out {back} mm with its ears pinched"
        for way in back_reed_wire_room(c):
            for o, s in list(at.items()) + [("the top rail", top_rail)]:
                assert _common(way, s) < eps, f"{o} stands in the way of the back reed's wires in column {c}"
    out["reed_holder_play_along_mm"] = RH_BOSS_GAP
    out["reed_holder_arm_strain_pct"] = round(150 * RH_ARM_T * RH_BARB / (RH_ENDS[1] - RH_BARB_L / 2 - RH_X[1]) ** 2, 2)
    return out


def _snap_checks(at, kind, track, top_rail, saddles, eps=1e-3):
    """Every snap under a rail (T-0333): strained under its limit, clear of the lips by the room drawn, and holding them past it.
    Returns `snap_strains()`, rounded."""
    for seat, (strain, limit) in snap_strains().items():
        assert strain <= limit, f"the snap legs of the {seat} would be strained {strain:.1f} % going in; {limit:.2f} is the limit"
    room, nz = SEAT_SHELF - RAIL_LIP, P.BLOCKS_HIGH
    seats = {}                                                               # name: (piece, rail, the snap's middle along the wall)
    for t in at:
        k, x = kind[t], _bb(at[t])[0]
        if k == "tower_base":
            seats[f"{t}, end saddle"] = (t, track, _rail_x0() + SADDLE_L / 2)
            seats[f"{t}, second saddle"] = (t, track, -30.0)
        elif k == "base":
            for xs in (*SADDLE_X, W - SEAM_SADDLE_L / 2):
                seats[f"{t}, saddle at x {xs:g}"] = (t, track, x + xs)
        elif k == "tower_top":
            seats[f"{t}, socket"] = (t, top_rail, _rail_x0() + sum(BOW_FROM_STOP) / 2)
    assert len(seats) == saddles + 1, f"{len(seats)} rail snaps checked, {saddles + 1} seats drawn"
    for name, (t, rail, x) in seats.items():
        s = at[t] & box(x - PRONG_L / 2, x + PRONG_L / 2, 0, 300, -BASE_H, nz * H)
        assert _common(Pos(0, 0, -room + 0.01) * s, rail) < eps, f"{name}: the snap's shelf is not {room:g} mm clear of the rail's lips"
        held = Pos(0, 0, -room - 0.1) * s & rail
        yc = TRACK_Y if rail is track else GUIDE_Y
        for side, a, b in (("front", yc - 5, yc), ("back", yc, yc + 5)):
            assert _vol(held & box(-1e4, 1e4, a, b, -1e3, 1e3)) > 0.1, f"{name}: the {side} leg does not hold the rail down"
    return {seat: (round(a, 2), round(b, 2)) for seat, (a, b) in snap_strains().items()}


def _top_rail_checks(at, kind, top_rail, eps=1e-3):
    """The top guide rail's pieces and what carries them (ADR-0027 section 2, T-0252). Returns its numbers.

    Pieces: 543 mm for the starter and 216 per add-on, the same cuts as the track rail, ending at the last column's face.
    The tower socket carries the starter's tower end: it fits, the rail lies on its ledge and against its stop (the datum),
    nothing of it hangs below z 178 behind its web or reaches the lid's underside, and across it stands SOCKET_Y_PLAY off
    the rail each side, so it does not locate it (the frames do: `_frame_checks()`). A screw through the rear pad is set to
    touch the rail wherever in that play the frames hold it (T-0328: `_pad_screw_checks()`). The cap carries nothing of it.
    """
    nx, nz = P.BLOCKS_WIDE, P.BLOCKS_HIGH
    pieces, span = top_rail_pieces(), top_rail_span()
    assert [round(b - a, 3) for a, b in pieces] == [round(2 * W - _rail_x0(), 3)] + [W] * (nx - 2), "the top rail pieces are not 543 and 216 mm"
    assert pieces == track_rail_pieces(), "the top rail is not cut where the track rail is (ADR-0027 section 2)"
    assert abs(span[1] - nx * W) < 1e-6, "the top rail does not end at the last column's right face"
    seats = [t for t in at if kind[t] == "tower_top"]
    assert len(seats) == 1, "the top guide rail's tower end is not carried by one socket in the top tower segment"
    s, ledge_z0 = at[seats[0]], nz * H - RAIL - SOCKET_WALL
    x_in = -TOWER + SHELL
    held = s & box(x_in, x_in + END_SEAT_L, GUIDE_Y - RAIL / 2 - SOCKET_WALL, Y_BACK, ledge_z0, nz * H)
    assert _vol(held) > 1000.0, "the top tower segment has no socket for the top guide rail"
    assert _common(s, top_rail) < eps, "the top guide rail does not fit the tower socket"
    assert _vol(s & Pos(0, 0, -0.01) * top_rail) > 1e-4, "the top guide rail does not lie on the tower socket's ledge"
    assert _vol(s & Pos(-0.01, 0, 0) * top_rail) > 1e-4, "the top guide rail does not touch the tower socket's stop (the datum)"
    # across: the web and the pad SOCKET_Y_PLAY off; the snap's legs are sprung and leave out of this (they bend)
    legs = box(x_in + STOP_T["tower"] + BOW_FROM_STOP[0] - BOW_END - 0.5, x_in + STOP_T["tower"] + BOW_FROM_STOP[1] + BOW_END + 0.5,
               GUIDE_Y - RAIL_SLOT / 2 - 3.0, GUIDE_Y + RAIL_SLOT / 2 + 3.0, ledge_z0, nz * H)
    walls = s - legs
    for sign, what in ((1, "rear pad"), (-1, "front web")):
        near = _common(walls, Pos(0, sign * (SOCKET_Y_PLAY - 0.01), 0) * top_rail)
        far = _common(walls, Pos(0, sign * (SOCKET_Y_PLAY + 0.01), 0) * top_rail)
        assert near < eps < far, f"the tower socket's {what} is not {SOCKET_Y_PLAY:g} mm off the top guide rail"
    behind = s & box(x_in, x_in + END_SEAT_L, GUIDE_Y - RAIL / 2, Y_BACK, 0, ledge_z0)
    assert _vol(behind) < eps, f"the tower socket hangs below z {ledge_z0:g} behind its web, where the umbilical passes"
    assert _vol(s & box(x_in, x_in + END_SEAT_L, GUIDE_Y - RAIL / 2 - SOCKET_WALL, Y_BACK, nz * H - SOCKET_WALL, nz * H)) < eps, \
        "the tower socket reaches the lid's underside: the lid must lie on the rail only"
    # the cap: no socket, no rail (ADR-0027 section 3; T-0191 kept one 32 mm in, T-0252 takes it away)
    face = nx * W
    for t in at:
        if kind[t] in ("cap", "cap_top", "cap_lid", "cap_base"):
            room = box(face, face + CAP - SHELL, GUIDE_Y - RAIL / 2 - SOCKET_WALL, Y_BACK, ledge_z0 - 30.0, nz * H)
            assert _vol(at[t] & room) < eps, f"{t} still has something of a top-rail socket (ADR-0027: the cap carries no rail)"
    assert _vol(Pos(0, 0, 0) * top_rail & box(face, face + CAP, 0, 300, 0, 300)) < eps, "the top guide rail reaches into the cap"
    return dict(top_rail_pieces_mm=[round(b - a, 1) for a, b in pieces], top_rail_x=(round(span[0], 1), round(span[1], 1)),
                top_rail_sockets=len(seats), tower_socket_y_play_mm=SOCKET_Y_PLAY, **_pad_screw_checks(at, seats[0], top_rail))


def _pad_screw_checks(at, seat, top_rail, eps=1e-3):
    """The screw that takes out the socket's play behind the rail (T-0328). Returns its numbers.

    Backed off to the pad's face it leaves the rail's way down from above free; turned in, its tip meets the flat land of
    the rail's back face with the rail anywhere in its play, before its head is home; its thread runs the whole way from
    the pad's face to the counterbore; its head stays inside the joint frames' posts; and it is driven from straight
    behind with everything else in place.
    """
    y_pad, y_seat, z = RAIL_BACK + SOCKET_Y_PLAY, Y_BACK + SHELL - PAD_BORE[1], NZ * H - RAIL + PAD_SCREW_UP
    s = at[seat]
    others = [o for t, o in at.items() if t != seat]
    thread, _ = pad_screw(y_pad)
    bite = math.pi / 4 * (PAD_SCREW_D ** 2 - TAP_M2 ** 2) * (y_seat - y_pad)
    assert abs(_common(s, thread) - bite) < 0.05 * bite, "the rear pad has no tapped hole for the pad screw, or it is cut short"
    for up in (0.0, 5.0, 10.0, 15.0, RAIL):                 # the rail comes down from above, as far back as the pad lets it
        assert _common(thread, Pos(0, SOCKET_Y_PLAY - 0.01, up) * top_rail) < eps, "the pad screw backed off stands in the rail's way down"
    # the land: under the V of a real 2020 V-slot (wider than the plain slot drawn here) and over the profile's corner round
    v_face = _vslot().V_FACE
    assert NZ * H - RAIL + 1.5 <= z - PAD_SCREW_D / 2 and z + PAD_SCREW_D / 2 <= RAIL_ZC - v_face / 2, \
        "the pad screw's tip does not land on the flat of the rail's back face"
    full = math.pi / 4 * PAD_SCREW_D ** 2 * 0.05
    for dy in (-SOCKET_Y_PLAY, 0.0, SOCKET_Y_PLAY):         # the frames may hold the rail anywhere in the socket's play
        thread, head = pad_screw(RAIL_BACK + dy)
        rail = Pos(0, dy, 0) * top_rail
        assert _common(thread, rail) < eps and abs(_common(Pos(0, -0.05, 0) * thread, rail) - full) < 0.05 * full, \
            f"the pad screw's tip does not touch the rail with the rail {dy:+g} mm from its place"
        assert _common(head, s) < eps and _bb(head)[1] - y_seat >= 2 * PAD_SET, \
            f"the pad screw's head is home before its tip meets a rail {dy:+g} mm from its place"
        assert _bb(head)[4] <= FRAME_Y1 + eps, "the pad screw's head stands out behind the joint frames' posts"
        y_h = _bb(head)[4]
        way = _cyl_y(PAD_SCREW_X - TOWER, z, y_h, y_h + 100.0, 8.0)                            # the key and the fingers on it
        assert _common(way, s) < eps and all(_common(way, o) < eps for o in others), "the pad screw cannot be driven from straight behind"
    return dict(pad_screw_at_mm=(round(PAD_SCREW_X - TOWER, 1), round(z, 1)), pad_screw_thread_mm=round(y_seat - y_pad, 2),
                pad_screw_head_y_mm=tuple(round(RAIL_BACK + d + PAD_SCREW_L + PAD_HEAD[1], 1) for d in (-SOCKET_Y_PLAY, SOCKET_Y_PLAY)))


def verify():
    """Raise AssertionError if the pieces do not do what T-0065 and T-0067 ask. Returns the numbers for the findings."""
    eps = 1e-3
    assert abs(PS.PITCH_X - PX) < 1e-9 and abs(PS.PITCH_Y - PY) < 1e-9 and abs(PS.LEVEL_PITCH - H) < 1e-9, \
        "pocket_study and the twin disagree on the pitch"
    wall = wall_assembly()
    at = {tag: solid for tag, _, solid in wall}
    raw = {tag: piece for tag, piece, _ in wall}
    kind = {tag: SAME_KIND.get(piece, piece) for tag, piece in raw.items()}   # the starter's bases and bin00 count as their kind
    nx, nz = P.BLOCKS_WIDE, P.BLOCKS_HIGH
    tp = tray_pockets()
    io_tag = f"bin{tp[0][1]}{tp[0][2]}"
    bin_ = next(s for t, s in at.items() if raw[t] == "bin" and t.endswith("0"))
    bin_ = Pos(-bin_.bounding_box().min.X, 0, 0) * bin_
    io = Pos(-tp[0][1] * W, 0, -tp[0][2] * H) * at[io_tag]
    tray = build_tray()
    out = {}
    assert min(BAY_SKIN, RUN_SKIN, SIDE_T, FRONT_ROW_Y - POCKET_L / 2 - CLIP_Y1) >= PS.MIN_OUTER_LAND, \
        "a wall is thinner than two printed lines"
    assert _common(bin_, _pane_in_place()) < eps and abs(_pane_in_place().volume - build_window().volume) < eps, "the pane does not fit its rebate"

    # 1. The whole 3 x 2 wall with tower and cap: nothing overlaps anything it touches.
    boxes = {t: _bb(s) for t, s in at.items()}
    tags, pairs = list(at), 0
    for i, a in enumerate(tags):
        for b in tags[i + 1:]:
            if _touch(boxes[a], boxes[b], grow=-1e-6):
                pairs += 1
                assert _common(at[a], at[b]) < eps, f"{a} and {b} overlap in the assembled wall"
    out["pieces_in_wall"], out["touching_pairs_checked"] = len(tags), pairs

    # 2. Its outside size, and that it is closed on all six sides.
    #    The trays' lips stand FLANGE_T proud of the bin face (T-0165, drawn by T-0182): the enclosure is OUTSIDE, and the
    #    machine is that much deeper over the lips. No printed part is over 250 mm: the lip is the tray's, not a bin's.
    shell_boxes = {t: b for t, b in boxes.items() if kind[t] not in ("tray", "plug", "frame")}   # the posts stand 3 mm proud
    lo = [min(b[i] for b in shell_boxes.values()) for i in range(3)]
    hi = [max(b[i + 3] for b in shell_boxes.values()) for i in range(3)]
    size = tuple(round(hi[i] - lo[i], 3) for i in range(3))
    assert size == tuple(round(v, 3) for v in OUTSIDE), f"outside size is {size}, expected {OUTSIDE}"
    lips = min(b[1] for t, b in boxes.items() if kind[t] == "tray")
    assert abs((hi[1] - lips) - (OUTSIDE[1] + section().FLANGE_T)) < 1e-6 and OUTSIDE[1] + section().FLANGE_T <= 251.0, \
        "the machine is not 251 mm deep over the trays' lips"
    assert all(b[k] >= lo[k] - 1e-6 and b[k + 3] <= hi[k] + 1e-6 for t, b in boxes.items() if kind[t] in ("tray", "plug") for k in (0, 2))
    out["machine_depth_over_lips_mm"] = round(hi[1] - lips, 3)
    posts = max(b[4] for t, b in boxes.items() if kind[t] == "frame")
    assert abs(posts - lips - (OUTSIDE[1] + section().FLANGE_T + POST_T - SHELL)) < 1e-6, "the joint frames' posts are not 3 mm proud"
    out["machine_depth_lip_to_post_mm"] = round(posts - lips, 3)                # ICD-01: 254, the footprint a shelf must hold
    assert abs(lo[0] + TOWER) < 1e-6 and abs(lo[1] + SHELL) < 1e-6 and abs(lo[2] + BASE_H) < 1e-6, "the wall is not where ICD-01's bin frame puts it"
    assert max(size[1], W, TOWER, CAP, H + TONGUE_H, BASE_H + TONGUE_H) <= 250.0, "a module is too big for the printer"
    out["outside_mm"] = size
    solids = list(at.values())
    front_depths = (0.05, 0.5, 1.3, 2.5, 3.4, 4.5, SHELL + CLIP_Y1 + 0.4)   # wall, pane, clip, neck, and behind the clip slots
    cols = [lo[0]] + [c * W for c in range(nx + 1)] + [hi[0]]                # checked one module column at a time
    back_y0 = LIP_Y0 - 0.1                                                     # the covers, and the lid lip behind their heads
    back_depths = (0.1 + LIP_T / 2,) + tuple(hi[1] - SHELL - back_y0 + d for d in WALL_DEPTHS) + (posts - back_y0 - POST_SKIN / 2,)
    # The back is looked through to the posts' backs, 3 mm behind the covers: the plug's pocket is closed there, at y 245 to 247 (T-0309).
    faces = {"front": (1, lo[1], lo[1] + SHELL + CLIP_Y1 + 0.5, front_depths), "back": (1, back_y0, posts, back_depths),
             "left": (0, lo[0], lo[0] + SHELL, WALL_DEPTHS), "right": (0, hi[0] - SHELL, hi[0], WALL_DEPTHS),
             "bottom": (2, lo[2], lo[2] + SHELL, WALL_DEPTHS), "top": (2, hi[2] - SHELL, hi[2], WALL_DEPTHS)}
    import screen_frame as SF                                                  # the screen's screws and display close what
    closed = {"front": SF.front_closures(), "left": left_closures()}                                    # its frame needs cut in the tower's face (T-0144)
    closed["top"] = [Pos(x, 0, nz * H) * screw for x in frame_x() for screw in joint_screws()]   # the struts' screws fill their holes (T-0332)
    for name, (axis, a, b, depths) in faces.items():
        area = 0.0
        for xa, xb in (zip(cols, cols[1:]) if axis else [(a, b)]):
            p0, p1 = [xa, lo[1], lo[2]], [xb, hi[1], hi[2]]
            p0[axis], p1[axis] = a, b
            area += see_through(p0, p1, axis, solids + closed.get(name, []), depths)
        assert area < 2.0, f"the {name} of the machine has an opening ({area:.1f} mm2 of clear sight)"
        out[f"see_through_{name}_mm2"] = round(area, 2)

    # 3. The retriever's room (ADR-0016 and its Amendment 1). Nothing printed stands in it.
    #    The travel rule: with a card on the cup the track moves only with the head over the rear row. So a held card
    #    sweeps the whole wall only there, and reaches forward under the lintels only along the beam, at a column.
    span = top_rail_span()
    card_half = PS.CARD_W / 2 + PS.CLEARANCE + PLACE_ERR          # the card anywhere in its pocket's play, then placed
    rear_card = (POCKET_Y[1] - PS.CARD_L / 2 - PS.CLEARANCE - PLACE_ERR, POCKET_Y[1] + PS.CARD_L / 2 + PS.CLEARANCE + PLACE_ERR)
    columns = [c * W + x for c in range(nx) for x in POCKET_X]
    web_gap = min(abs(cx - (c * W + wx)) - card_half - LAND_WEB_T / 2 for cx in columns for c in range(nx) for wx in LAND_WEB_X)
    assert web_gap > 0.5, "a held card going down into its own front pocket passes too close to a land web"
    out["held_card_to_land_web_mm"] = round(web_gap, 2)
    for lv in range(nz):
        z0 = lv * H
        sweeps = {"beam, empty head, and anything behind the beam tip": box(*span, BEAM_TIP_Y, D, z0 + WALL_H + 1, z0 + H),
                  "held card along the wall, over the rear row": box(*span, *rear_card, z0 + WALL_H + 1, z0 + NECK_TOP - 0.5)}
        for i, cx in enumerate(columns):
            sweeps[f"held card along the beam at column {i}"] = box(cx - card_half, cx + card_half, CARD_Y_MIN, D,
                                                                    z0 + WALL_H + 1, z0 + NECK_TOP - 0.5)
        for what, room in sweeps.items():
            rb = _bb(room)
            for t, s in at.items():
                if _touch(rb, boxes[t]):
                    assert _common(s, room) < eps, f"{t} stands in the way of the {what} on level {lv}"
        # and the move the rule forbids must still be impossible: a card carried along the front row meets the webs
        front_row = box(0, nx * W, CARD_Y_MIN, BEAM_TIP_Y, z0 + WALL_H + 1, z0 + NECK_TOP - 0.5)
        hit = sum(_common(s, front_row) for t, s in at.items() if kind[t] in ("bin", "io") and t.endswith(str(lv)))
        assert hit > eps, "a card carried along the front row no longer meets a land web: is the travel rule still needed?"
    # T-0252: the rail now ends at the last column's face; the rooms still run into the cap as far as the 800 mm rail did,
    # to 40 mm short of its inner wall (the lid's boss and the striker are beyond), with the rail's band left out over the
    # cap too, where the last frame's rib stands in free air.
    x_room = nx * W + CAP - SHELL - END_SEAT_L
    shaft = box(span[0], x_room, D, Y_BACK, 0, nz * H)                                         # mast, carriage, motors: all of it,
    shaft -= box(span[0], x_room, GUIDE_Y - RAIL / 2, GUIDE_Y + RAIL / 2, nz * H - RAIL, nz * H)   # less the top guide rail's band
    ledge_z0 = nz * H - RAIL - SOCKET_WALL                                                      # 178: above screw and umbilical
    shaft -= box(span[0] - RAIL_END_GAP, span[0] - RAIL_END_GAP + END_SEAT_L, D, Y_BACK, ledge_z0 - GUSSET, nz * H)   # less the
                                                                                                # tower socket and its gusset:
                                                                                                # retriever_envelope.py checks
                                                                                                # them exactly
    shaft -= box(span[0], x_room, RAIL_BACK, Y_BACK, nz * H - RAIL, nz * H)                     # and the strip behind the rail at its height,
                                                                                                # where the covers' bosses and the lid lips are
                                                                                                # (ADR-0018; nothing of the retriever is above
                                                                                                # z 176 behind y 239: retriever_envelope.py)
    well = box(span[0], 0, CARD_Y_MIN, D, 0, nz * H)
    dy, bx1, bh = END_REED_BOSS                                                                 # less the tower lid reed's corner
    well -= box(span[0], -TOWER + bx1, CARD_Y_MIN, dy, nz * H - bh - dy, nz * H)               # boss (T-0270): the held card is
                                                                                                # 63.5 wide about X_WELL -37, 37 mm
                                                                                                # from it; the sweep checks it exactly
    under = box(span[0], x_room, TROUGH_Y0 + 1, Y_BACK, -BASE_H + SHELL, 0)                    # the trough, less what holds the rail
    under -= box(span[0], x_room, TRACK_Y - SADDLE_W / 2, TRACK_Y + SADDLE_W / 2, -BASE_H, -BASE_H + TRACK_Z0 + 6.2)
    under -= box(span[0], x_room, _rack.CURB_Y0, _rack.TIP_Y, _rack.FLOOR_Z_BIN, _rack.CURB_Z1_BIN)   # and the rack curb (ICD-01 section 6)
    for fixed in (_xhome.stem(), _xhome.post()):                                              # and the X home switch's stem and the stop post,
        under, well = under - fixed, well - fixed                                             # which the cart meets on purpose (_xhome.check())
    top_rail, track = top_rail_body(), track_rail_body()
    track_fit = track                                                           # less the leaves, which a rail lying over folds flat
    for c in range(nx):
        track_fit = track_fit - Pos(0, 0, -BASE_H) * leaf_zone((c + 1) * W)
    for what, room in (("corridor", shaft), ("tower well", well), ("track trough", under), ("top guide rail", top_rail), ("track rail", track_fit)):
        rb = _bb(room)
        for t, s in at.items():
            if _touch(rb, boxes[t]):
                assert _common(s, room) < eps, f"{t} stands in the {what}"
    out["corridor_clear_mm"] = (round(span[1] - span[0], 1), Y_BACK - D, nz * H)
    out["beam_tip_to_lintel_mm"] = round(BEAM_TIP_Y - LINTEL_Y, 2)
    out["card_top_to_lintel_underside_mm"] = round(NECK_TOP - (WALL_H + CARD_GAP + CARD_T), 2)
    saddles = sum({"base": len(SADDLE_X) + 1, "tower_base": 2, "cap_base": 0}[kind[t]] for t in at if kind[t].endswith("base"))
    out["rail_saddles"] = saddles
    out["rail_snap_strain_pct"] = _snap_checks(at, kind, track, top_rail, saddles)
    # The top guide rail on the tower socket and the joint frames' ribs (T-0252); the track rail on an end saddle with
    # a stop in the tower base (ADR-0016 Amendment 2, B3 and B5), the datum for both.
    out.update(_top_rail_checks(at, kind, top_rail))
    assert _common(at["tower_base"], track) < eps and _vol(at["tower_base"] & Pos(0, 0, -0.01) * track) > 1e-4, \
        "the track rail does not sit on the tower base's end saddle"
    assert _vol(at["tower_base"] & Pos(-0.01, 0, 0) * track) > 1e-4, "the track rail does not touch the tower base's stop (the datum)"
    # ADR-0027: the track rail is in pieces, each ending flush with its column, and the cap carries none of it (T-0191).
    assert _vol(at["cap_base"] & Pos(0, 0, -0.5) * track) < eps, "the cap base still carries the track rail"
    out.update(_cap_checks(at, kind))
    out.update(_base_joint(at, kind, track))
    boss_gap = (GUIDE_Y - RAIL / 2 - SOCKET_WALL) - END_BOSS[1][1]
    assert boss_gap >= 0.5, "the lid magnets' boss runs into the socket's front web"
    out.update(socket_mm=END_SEAT_L, rail_end_gap_mm=RAIL_END_GAP, socket_web_to_lid_boss_mm=round(boss_gap, 2))
    lid_hold = [t for t in at if kind[t].endswith("lid")]
    out["top_guide_steadied_by_lid_ribs"] = len(lid_hold)
    out["top_guide_rail_mm"] = round(span[1] - span[0], 1)
    out["track_rail_underside_above_floor_mm"] = TRACK_Z0 - SHELL

    # 3b. The covers (ADR-0018). Each is located by fixed pieces, retained by magnets, and carries only itself.
    lids = [t for t in at if kind[t] == "lid"]
    backs = [t for t in at if kind[t] == "back"]
    assert len(lids) == nx and len(backs) == nx, "not one lid plate and one back cover per bin column"
    for t in lids + [t for t in at if kind[t] == "tower_lid"]:                 # the cap's lid lies on its walls alone (T-0252)
        s = at[t]
        assert _vol(s & Pos(0, 0, 0.01) * top_rail) > 1e-4, f"{t} does not lie on the top guide rail's top face"
    assert NZ * H - SEAT_RIB_H > NZ * H - RAIL_LIP, "a lid's rib reaches past the slot's lips: it could bear on the rail"
    for t in backs:
        s = at[t]
        assert _vol(s & Pos(0, 0, 0.01) * at[t.replace("back", "base")]) > 1e-4, f"{t} does not stand on its base"
        assert _vol(s & Pos(0, 0.01, 0) * top_rail) > 1e-4, f"{t} does not bear on the top guide rail's back face"
        assert _common(s, Pos(0, 0, -COVER_TOP_GAP - 0.01) * at[t.replace("back", "lid")]) > eps, \
            f"{t} is not exactly {COVER_TOP_GAP} mm under the lid"
        assert _common(s, Pos(0, 0, -COVER_TOP_GAP + 0.01) * at[t.replace("back", "lid")]) < eps, f"{t} is closer than {COVER_TOP_GAP} mm to the lid"
    # Any one cover comes off with the others in place, by the poses of COVER_OFF (the path the blueprint plays, T-0152): a
    # lid lifted straight up, a back cover tilted back about the outer edge of its foot (its head 26 mm out at 7.5 degrees),
    # lifted off its tongues and carried back, each pose clear of every other piece.
    covers_come_off(at, kind)
    out.update(_frame_checks(at, kind, top_rail))
    out.update(_reed_holder_checks(at, top_rail))
    mags = cover_magnets()
    assert len(mags) == 32, "ADR-0018 has 32 magnets in the MVP: two pairs on each of eight covers"
    for name, _, holder, s in mags:
        mb = _bb(s)
        for o, so in at.items():
            if _touch(mb, boxes[o]):
                assert _common(so, s) < eps, f"{name} does not fit its seat in {o}"
        hb = boxes[holder]
        assert all(hb[i] - 1e-6 <= mb[i] and mb[i + 3] <= hb[i + 3] + 1e-6 for i in range(3)), f"{name} is not in its holder {holder}"
        assert kind[holder] not in ("bin", "io", "base", "clip", "tray", "pane"), f"{name} sits in a load-bearing piece"
    pairs = cover_pairs()
    assert all(co for *_, co in pairs), "a magnet pair is not on one axis"
    gaps = {}
    for a, b, gap, _ in pairs:
        gaps.setdefault(gap, []).append(a)
    assert max(gaps) <= 2.2 and min(gaps) >= 0.0, f"a pair's gap is outside what lanes/cad/magnet_pull.py assumes: {gaps.keys()}"
    sag_kg, sag_self, room = lid_sag()
    assert sag_self < room, "a lid plate sags into the beam's room under its own weight"
    out.update(cover_pair_gaps_mm={g: len(v) for g, v in sorted(gaps.items())}, cover_top_gap_mm=COVER_TOP_GAP,
               lid_sag_per_kg_at_centre_half_modulus_mm=round(sag_kg, 3), lid_sag_own_weight_half_modulus_mm=round(sag_self, 3),
               lid_load_limit_kg=round(lid_load_kg()["kg"], 1),
               lid_load_kg={k: (round(v, 3) if isinstance(v, float) else v) for k, v in lid_load_kg().items()},
               cover_masses_g={k: round(PIECES[k]().volume / 1000 * PLA_G_CM3)
                               for k in ("bin_lid", "bin_lid_first", "bin_back", "bin_back_first", "bin_tower_lid", "bin_cap_lid")})

    # 4. Standing on a lintel: where the bin above is held, and how far its back edge hangs.
    assert tp[0][2] == nz - 1, "the input/output bin is not on the top level: its cut-away front cannot carry a bin above"
    sag, moment, pull = shelf_sag(bin_)
    sag_slow = shelf_sag(bin_, modulus=E_PLA / 2)[0]
    sag_cards = sag - shelf_sag(bin_, cards=0)[0]
    assert sag_slow < P.LID_CLEARANCE_MM, "a full upper bin hangs into the beam band of the level below"
    i_plain, i_webbed = neck_second_moment(bin_, webs=False), neck_second_moment(bin_)
    drawn = i_webbed / i_plain
    assert drawn >= WEB_STIFFENING_USED, "the drawn webs stiffen the neck less than the figure ADR-0016 Amendment 1 relies on"
    webbed = {f"x{k}": round(shelf_sag(bin_, modulus=E_PLA / 2, stiffening=k)[0], 3) for k in (WEB_STIFFENING_USED, round(drawn, 1))}
    out.update(neck_I_plain_mm4=round(i_plain), neck_I_with_webs_mm4=round(i_webbed), neck_stiffening_drawn=round(drawn, 2),
               neck_stiffening_used=WEB_STIFFENING_USED, shelf_sag_full_half_modulus_with_webs_mm=webbed)
    out.update(shelf_moment_Nmm=round(moment), clip_pull_N=round(pull, 1), shelf_sag_full_mm=round(sag, 2),
               shelf_sag_full_half_modulus_mm=round(sag_slow, 2), shelf_sag_change_empty_to_full_mm=round(sag_cards, 2),
               shelf_sag_limit_mm=P.LID_CLEARANCE_MM, lintel_cm3=round(_vol(_lintel()) / 1000, 1))

    # 5. Tray openings line up with the feed, retrieved and reject pockets of ENCLOSED_ROLES.
    assert {r for r, *_ in tp} == {"input", "output", "reject"}, "tray pockets are not feed, retrieved and reject"
    assert len({(c, lv) for _, c, lv, _, _ in tp}) == 1, "the tray pockets are not all in one bin"
    assert all(row == NY - 1 for *_, row in tp), "a tray pocket is not in the front row (the twin's last row)"
    assert sorted(i for *_, i, _ in tp) == list(range(NX)), "the trays do not fill the bin's front row"
    for *_, i, _ in tp:
        cx = POCKET_X[i]
        opening = box(cx - BAY_HALF + 0.01, cx + BAY_HALF - 0.01, -SHELL, 0, FLOOR + 0.01, FACE_TOP)
        assert _common(io, opening) < eps, "a tray opening is not centred on its pocket"
    out["tray_bin"] = {"bin_column": tp[0][1], "level": tp[0][2], "opening_centres_x_mm": POCKET_X}

    # 6. The tray: shut it fits and the head reaches every card; open it clears the bin and the bin below.
    for cx in POCKET_X:
        shut, open_ = Pos(cx, 0, 0) * tray, build_tray(cx, EJECT)
        assert _common(io, open_) < eps, "an open tray collides with the bin"
        assert abs(shut.bounding_box().min.Y + SHELL + section().FLANGE_T) < 1e-6, "the tray's lip is not 4 mm proud of the bin front"
        pile = box(cx - PS.CARD_W / 2, cx + PS.CARD_W / 2, POCKET_Y[0] - PS.CARD_L / 2, POCKET_Y[0] + PS.CARD_L / 2,
                   TRAY_DATUM, TRAY_DATUM + PILE_H)
        for dx in (-(PS.CLEARANCE - 0.05), PS.CLEARANCE - 0.05):   # a settled pile anywhere inside the pocket's clearance
            assert _common(shut, Pos(dx, dx, 0) * pile) < eps and _common(io, Pos(dx, dx, 0) * pile) < eps, "100 cards do not fit the tray"
        head = Pos(cx, POCKET_Y[0], 0) * extrude(Pos(0, 0, TRAY_DATUM) * Rectangle(HEAD_D, HEAD_D), H - TRAY_DATUM)
        assert _common(shut, head) < eps and _common(io, head) < eps, "the pick head cannot reach the bottom card of a shut tray"
        assert open_.bounding_box().min.Z > 0, "an open tray reaches the bin below"
    assert TRAY_DATUM + PILE_H <= WALL_H - PS.LEAD_H, "100 cards on a tray reach into the lead-in"
    assert POCKET_Y[0] + POCKET_L / 2 - EJECT < -SHELL, "an open tray leaves part of the pile inside the bin"
    behind_face = tray & box(-W, W, -SHELL + 1e-3, D, 0, H)
    assert behind_face.bounding_box().max.Z <= WALL_H + 0.5 or _common(tray, box(-W, W, CARD_Y_MIN - CARD_GAP, D, NECK_TOP - CARD_GAP, H)) < eps, \
        "the tray stands above the pocket walls, where a held card travels"
    out.update(_tray_hold_checks(io, eps))
    droop, engaged = droop_mm()
    assert TRAY_Z0 - droop > 1.0, "an open tray can hang to within 1 mm of the bin below"
    out.update(tray_droop_mm=round(droop, 2), tray_lowest_point_mm=round(TRAY_Z0 - droop, 2), runner_engaged_mm=round(engaged, 2),
               pile_margin_under_lead_in_mm=round(WALL_H - PS.LEAD_H - TRAY_DATUM - PILE_H, 2),
               pile_rear_edge_when_open_mm=round(POCKET_Y[0] + PS.CARD_L / 2 - EJECT, 2),
               tray_datum_above_pocket_floor_mm=round(TRAY_DATUM - FLOOR, 2),
               tray_capture_rear_mm=round(PS.CLEARANCE + TRAY_WALL - 0.8, 2), bay_skin_mm=round(BAY_SKIN, 2),
               wall_between_tunnels_mm=round(2 * BAY_SKIN, 2))

    # 6b. The rack in every bin base (ADR-0027, T-0167): its own checks, its place in the base, and the base's ends.
    out.update(_rack.verify(W))
    base = build_base()
    curb = box(0, W, _rack.CURB_Y0, _rack.TIP_Y, SHELL, _rack.CURB_Z1_BIN + BASE_H)
    rk = _common(base, curb)
    assert abs(rk - _vol(_rack.rack(base_h=BASE_H, shell=SHELL))) < 1.0, "the rack is not where section_check.py puts it"
    for xf in (0.0, W):                                   # a gap, not a tooth, at each face: two bases meet gap to gap (0.12 mm of flat before the rounded root, T-0561)
        sliver = box(xf - 0.1, xf + 0.1, _rack.ROOT_Y + 0.01, _rack.TIP_Y, SHELL + 0.01, _rack.CURB_Z1_BIN + BASE_H - 0.01)
        assert _common(base, sliver) < eps, "a tooth stands at the base's face"
    inside_tower = box(SHELL, TOWER, _rack.CURB_Y0, _rack.TIP_Y, SHELL, _rack.CURB_Z1_BIN + BASE_H)   # less its outer wall
    assert _common(build_base(width=TOWER, end="tower"), inside_tower) < eps, "the tower base has a rack: ADR-0027 Amendment 1 says none"

    # 7. Every printed piece fits the printer, turned the way it prints.
    count = {}
    for t in at:
        count[kind[t]] = count.get(kind[t], 0) + 1
    out["pieces_per_wall"] = count
    for name, piece in PIECES.items():
        solid = piece()
        size = solid.bounding_box().size
        assert max(size.X, size.Y, size.Z) <= 250.0 + 1e-6, f"{name} is over 250 mm"
        out[f"size_{name}"] = tuple(round(v, 2) for v in (size.X, size.Y, size.Z)) + (f"{solid.volume / 1000:.1f} cm3",)
    return out


def _on_plate(shape):
    b = shape.bounding_box()
    return Pos(0, 0, -b.min.Z) * shape


def _flat(shape):
    """Turn a piece modelled standing in the x-z plane so it lies on the plate."""
    return _on_plate(shape.rotate(Axis.X, 90))


def _lid_down(shape):
    """Lids print top face down, so the rail seats stand up from the plate side."""
    return _on_plate(shape.rotate(Axis.Y, 180))


PIECES = {
    "bin_shell": lambda: _on_plate(build_shell()),
    "bin_shell_io": lambda: _on_plate(build_shell(io=True)),
    "bin_tray": lambda: _on_plate(build_tray()),
    "bin_plug": lambda: _flat(build_plug()),                       # the switch window's plug: lies on its inner face
    "bin_back": lambda: _on_plate(build_back().rotate(Axis.X, -90)),   # outer face down: bosses and magnet seats face up
    "bin_lid": lambda: _lid_down(build_lid()),                     # an add-on column's: between two joint frames
    "bin_lid_first": lambda: _lid_down(build_lid(first=True)),     # the starter's first column: from the tower to a frame
    "bin_back_first": lambda: _on_plate(build_back(first=True).rotate(Axis.X, -90)),
    "bin_frame": lambda: _on_plate(build_frame().rotate(Axis.Y, -90)),   # P-031: lies on its left face, the L flat, the rib's
                                                                      # 2 mm past the right face on top (ADR-0027, T-0252)
    "bin_strut": lambda: _on_plate(build_strut().rotate(Axis.Y, -90)),   # P-033: the same way (T-0332)
    "bin_base": lambda: _on_plate(build_base()),
    "bin_window": lambda: _on_plate(build_window()),
    "bin_clip": lambda: _flat(build_clip()),                       # stands on its big end; layers cross the pull
    "bin_tower": lambda: _on_plate(build_end(TOWER, screen=True)),    # the lower segment: carries the screen's frame (T-0144)
    "bin_tower_top": lambda: _on_plate(build_end(TOWER, top=True, end="tower")),
    "bin_tower_lid": lambda: _lid_down(build_lid(TOWER, end=True)),
    "bin_tower_stop": lambda: _lid_down(build_tower_stop()),       # the lift's stop (T-0253): plate top down, leg up
    "bin_tower_base": lambda: _on_plate(build_base_fit("tower")),
    "bin_base_pi": lambda: _on_plate(build_base_fit("pi")),         # base1 of T-0089: the deck's wall and posts, regulator (T-0183)
    "bin_base_board": lambda: _on_plate(build_base_fit("board")),   # base2 of T-0089: the deck's wall and posts, tray screws, pump feet
    "bin_deck_pi": lambda: _on_plate(build_deck("pi")),            # base 1's deck, flat (T-0311): Pi and sensor standoffs up
    "bin_deck_board": lambda: _on_plate(build_deck("board")),      # base 2's deck, flat: lever cells, strap slots
    "bin_board_tray": lambda: _on_plate(build_board_tray()),        # PETG (RK-11): the control board's standoffs
    "bin_cord_bung": lambda: _on_plate(build_cord_bung().rotate(Axis.Y, -90)),   # on its flange (T-0412)
    "bin_shell_cam": lambda: _on_plate(build_shell_cam()),          # bin00: the camera cable's slot through bay 1's floor
    "bin_cap": lambda: _on_plate(_mirror(build_end(CAP, framed=True), CAP)),
    "bin_cap_top": lambda: _on_plate(_mirror(build_end(CAP, top=True, end="cap", framed=True), CAP)),
    "bin_keeper": lambda: _on_plate(build_keeper()),               # hole up
    "bin_reed_holder": lambda: _on_plate(build_reed_holder()),     # slot floor down: the arms bend in the layers' plane (T-0308)
    "bin_prop": lambda: _on_plate(build_prop()),                   # P-011, a loose tool; stands on its foot
    "bin_cap_lid": lambda: _lid_down(_mirror(build_lid(CAP, end=True, framed=True), CAP)),
    "bin_cap_base": lambda: _on_plate(_mirror(build_base(CAP, end="cap"), CAP)),
}


def _checked_once():
    """Run `verify()` unless these exact sources have already passed it on this machine.

    The checks take about a minute and a half and `cad/tests` builds the parts folder five times; a marker named
    after the hash of every file the geometry reads lets the later builds skip them. Any edit changes the hash.
    """
    import hashlib
    import tempfile
    digest = hashlib.sha256()
    for path in (Path(__file__), Path(PS.__file__), Path(P.__file__), Path(T.__file__), _HERE / "screen_frame.py", _SECTION,
                 _HERE / "photo_station.py", _HERE / "_camera_cable.py", _HERE / "_xhome.py",
                 _HERE.parent / "bought" / "d2f.py",
                 _HERE.parent / "bought" / "touch_display2.py"):
        digest.update(path.read_bytes())
    marker = Path(tempfile.gettempdir()) / f"magic-slot-bin-shell-{digest.hexdigest()[:20]}.verified"
    if not marker.exists():
        verify()
        marker.write_text("verify() passed\n")


def build():
    _checked_once()      # CI builds this file, so CI runs the assembly checks
    return PIECES["bin_shell"]()


if __name__ == "__main__":
    for key, value in verify().items():
        print(f"{key}: {value}")
