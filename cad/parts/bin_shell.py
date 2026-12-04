"""The printed shell of the machine (ADR-0015, mechanics ADR-0016; T-0065, T-0067).

Fifteen pieces: storage bin, input/output bin, tray, back panel, lid, base, base key, pane, joint clip, and a
segment, lid and base each for the lift tower (left end) and the end cap (right end).
`build()` here returns the storage bin. The other pieces are built by the functions below and exposed to
`cad/build.py` by one-line files beside this one (`bin_*.py`), so every piece is in the lock file and under the
250 mm check. Run `python3 cad/parts/bin_shell.py` for the numbers the findings quote and for the assembly checks;
`wall_assembly()` places every piece of the 3 x 2 wall.

Frame used by every function (the pieces are modelled where they sit on one bin, then turned to print):

    x  across the bin front, 0 at its left edge, W = 216
    y  front to back: -SHELL is the front face, 0 the front of the pocket block, D = 194 its back,
       D .. Y_BACK = 241 the service corridor (47 mm clear), then the back panel to 244 (the bin frame of ICD-01,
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
    track; saddles in the base and seats under the lid take the two bought 2020 rails.
"""
import math
import sys
from pathlib import Path

from build123d import Axis, Box, Plane, Polygon, Pos, Rectangle, SlotOverall, extrude, loft

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parents[1] / "simulation" / "twin"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import params as P          # noqa: E402  simulation/twin/params.py: the twin's numbers, the common source
import pocket_study as PS   # noqa: E402  cad/parts/pocket_study.py: the pocket and its mouth (T-0057)
import twin as T            # noqa: E402  simulation/twin/twin.py: pocket ids and positions

# --- taken from the twin and the pocket study (change them there, not here) ----------------------------------
NX, NY = P.POCKET_COLS_PER_BLOCK, P.POCKET_ROWS_PER_BLOCK   # 3 x 2 pockets per bin [assumed] ADR-0003
PX, PY, H = P.PITCH_X_MM, P.PITCH_Y_MM, P.PITCH_Z_MM       # 72 x 97 x 100 mm pitch [assumed] ADR-0003, level pitch ADR-0016
W, D = NX * PX, NY * PY                                    # 216 x 194 mm pocket block [derived]
CORRIDOR = P.ENCLOSURE_CORRIDOR_MM                         # 50 mm [assumed] ADR-0015, kept by ADR-0016; includes the back panel
TOWER, CAP = P.ENCLOSURE_TOWER_MM, P.ENCLOSURE_ENDCAP_MM   # 120 and 50 mm end modules [assumed] ADR-0016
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
RAIL_SLOT, RAIL_LIP = 6.2, 1.8   # mm slot opening and the thickness of its lips [assumed] V-slot 2020; T-0077 verifies
TRACK_Y = 165.0               # mm track rail centre [assumed] ADR-0016 "near Y 165"
TRACK_Z0 = 39.0               # mm rail underside above the base's underside [assumed]: rail top 11 mm under the bins for plate and spacers; T-0068 sets it
TROUGH_Y0 = TRACK_Y - 37.0    # 128: front edge of the open trough; cart on wheels is 63.1 wide (section_check.py) plus 5.4 each side
SEAT_RIB_W, SEAT_RIB_H = RAIL_SLOT - 2 * FIT, 1.5   # mm rib that enters a rail's slot and locates it
PRONG_L = 8.0                 # mm length of a snap prong pair along the rail
SADDLE_X = (54.0, 162.0)      # mm two saddles per base (ADR-0016)
SADDLE_L, SADDLE_W = 20.0, 24.0   # mm saddle pedestal

WINDOW_W, WINDOW_HT, WINDOW_Z = W - 44, 30.0, 26.0  # mm stadium window, as demo/template.html draws it
PANE_T = 1.5                  # mm clear pane, set in a rebate from outside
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

KEY_L, KEY_W, KEY_NECK, KEY_T = 14.0, 10.0, 6.0, 4.0   # mm bow-tie key joining two bases
KEY_Y = (5.0, 115.0)          # mm where the keys sit along a base's side, in front of the trough
KEY_FIT = 0.2                 # mm per side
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
OUTSIDE = (TOWER + P.BLOCKS_WIDE * W + CAP, SHELL + D + CORRIDOR, BASE_H + P.BLOCKS_HIGH * H + SHELL)   # 818 x 247 x 273
POCKET_X = [PX / 2 + i * PX for i in range(NX)]   # pocket centres across a bin
POCKET_Y = [FRONT_ROW_Y + j * PY for j in range(NY)]   # front row first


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


def prism_x(points_yz, x0, x1):
    """A profile drawn in y and z, pushed from x0 to x1."""
    return extrude(Plane(origin=(x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * Polygon(*_ccw(list(points_yz)), align=None), x1 - x0)


def both_sides(make):
    """`make(x)` builds a feature from x measured off the left side face; return it for the left and the right."""
    return [make(lambda x: x), make(lambda x: W - x)]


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


def _end_runs(width):
    """Tongue runs on the U-shaped wall of an end module, drawn as the tower: outer wall at x = 0."""
    xs = (12.0, width - 8.0)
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
def _rail_seat(x0, x1, yc, z0, up=1):
    """What holds a 2020 rail lying along x with a slot facing the plane z0: a rib that locates it, a snap that keeps it."""
    def z(v):
        return z0 + up * v
    xm, out = (x0 + x1) / 2, []
    for a, b in ((x0, xm - PRONG_L / 2 - 1.0), (xm + PRONG_L / 2 + 1.0, x1)):
        out.append(box(a, b, yc - SEAT_RIB_W / 2, yc + SEAT_RIB_W / 2, min(z(0), z(SEAT_RIB_H)), max(z(0), z(SEAT_RIB_H))))
    barb0 = RAIL_LIP + 0.2                      # the barb starts just inside the lip
    for s in (-1, 1):                           # two legs with 2 mm between them; each bends 0.8 mm inward to pass the lips
        prof = [(1.0, 0), (SEAT_RIB_W / 2, 0), (SEAT_RIB_W / 2, barb0), (SEAT_RIB_W / 2 + 0.8, barb0 + 0.8),
                (SEAT_RIB_W / 2 + 0.8, barb0 + 1.6), (SEAT_RIB_W / 2 - 0.6, barb0 + 3.0), (1.0, barb0 + 3.0)]
        out.append(prism_x([(yc + s * y, z(v)) for y, v in prof], xm - PRONG_L / 2, xm + PRONG_L / 2))
    return out


def rail_body(x0, x1, yc, z_slot, up=1):
    """A 2020 rail as the seats assume it (one slot drawn, facing the plane z_slot): used by the fit checks only."""
    za, zb = sorted((z_slot, z_slot + up * RAIL))
    r = box(x0, x1, yc - RAIL / 2, yc + RAIL / 2, za, zb)
    r -= box(x0, x1, yc - RAIL_SLOT / 2, yc + RAIL_SLOT / 2, *sorted((z_slot, z_slot + up * RAIL_LIP)))
    r -= box(x0, x1, yc - 5.5, yc + 5.5, *sorted((z_slot + up * RAIL_LIP, z_slot + up * 6.1)))
    return r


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


def _lintel():
    """The hollow front beam above the pocket walls: all of a bin that stands higher than its pockets.

    It stays in front of the beam tip and above a travelling card, carries the bin above on its flat top, and its
    45 degree underside prints without support. The neck under it (front wall plus MOUTH_Y) is the weak section.
    """
    rise = LINTEL_Y - MOUTH_Y
    part = box(0, W, 0, MOUTH_Y, WALL_H, NECK_TOP)                                             # neck, flush with the pocket mouths
    part += prism_x([(0, NECK_TOP), (MOUTH_Y, NECK_TOP), (LINTEL_Y, NECK_TOP + rise), (LINTEL_Y, H), (0, H)], 0, W)
    drop = LINTEL_SKIN * math.sqrt(2)                                                           # the sloped wall, measured upright
    y1 = LINTEL_Y - LINTEL_SKIN
    hollow = [(0, NECK_TOP + 3.0), (MOUTH_Y + 3.0 - drop, NECK_TOP + 3.0), (y1, NECK_TOP + y1 - MOUTH_Y + drop),
              (y1, H - LINTEL_TOP), (0, H - LINTEL_TOP)]
    webs = [0.0, PX, 2 * PX, W]                                                                 # ends and pocket lands
    for a, b in zip(webs, webs[1:]):
        part -= prism_x(hollow, a + (LINTEL_WEB / 2 if a else SIDE_T), b - (LINTEL_WEB / 2 if b < W else SIDE_T))
    return part


def build_shell(io=False):
    """One bin: the 3 x 2 pocket block, front wall and lintel; open above the pocket walls behind it. `io` gives the input/output bin."""
    body = box(0, W, -SHELL, D, 0, WALL_H)
    body += box(0, W, -SHELL, 0, WALL_H, H)                                  # front wall
    body += _lintel()
    for j, cy in enumerate(POCKET_Y):
        for cx in POCKET_X:
            if io and j == 0:
                continue
            body -= Pos(cx, cy, 0) * PS._cavity()
            body += (Pos(cx, cy, 0) * PS._lip()) & box(0, W, 0, D, 0, WALL_H)
    if io:
        for cx in POCKET_X:
            body -= _bay(cx)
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
    return body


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
    return Pos(cx, -slide, 0) * t


def build_back():
    """Back panel: the rear wall of one bin's length of corridor."""
    p = box(0, W, Y_BACK, Y_BACK + SHELL, 0, H)
    for t in _tongues(PANEL_RUNS, H):
        p += t
    for g in _grooves(PANEL_RUNS, 0):
        p -= g
    return p


def build_lid(width=W, end=False):
    """Lid over one bin and its corridor (or over an end module), unbroken. Modelled as it sits: underside at z = 0.

    Under it, over the corridor, hang the seats for the top guide rail (ADR-0016). Only the rail's top slot is
    used: the lift carriage passes in front of the rail at this height, so nothing may grip the rail's sides.
    """
    lid = box(0, width, -SHELL, Y_BACK + SHELL, 0, SHELL)
    for g in _grooves(_end_runs(width) if end else BIN_FRONT_RUNS + PANEL_RUNS, 0):
        lid -= g
    for xa in ([width / 2 - 10] if end else [x - 10 for x in SADDLE_X]):
        for part in _rail_seat(xa, xa + 20, GUIDE_Y, 0, up=-1):
            lid += part
    return lid


def _key_profile(grow=0.0):
    hl, hw, hn = KEY_L / 2 + grow, KEY_W / 2 + grow, KEY_NECK / 2 + grow
    return Polygon((-hl, -hw), (0, -hn), (hl, -hw), (hl, hw), (0, hn), (-hl, hw), align=None)


def build_key():
    return extrude(_key_profile(), KEY_T)


def build_base(width=W, end=False):
    """Base module: a tub under one bin and its corridor, or under an end module (drawn as the tower: outer wall at x = 0).

    Behind y = TROUGH_Y0 the sides that face another base are cut away down to the floor: one open trough along
    the whole wall for the track rail, its cart, the mast foot and the lift motor (ADR-0016). The rail drops onto
    saddles that touch only its underside, because the cart's wheels run along both of its sides.
    """
    b = box(0, width, -SHELL, Y_BACK + SHELL, 0, BASE_H)
    b -= box(SHELL, width - SHELL, 0, Y_BACK, SHELL, BASE_H)
    for fx in ([lambda x: width - x] if end else [lambda x: x, lambda x: width - x]):       # sides that meet a neighbour
        for ky in KEY_Y:                                                         # ribs that give the keys something to sit in
            b += xbox(fx, SHELL, KEY_L / 2 + 2.0, ky - KEY_W / 2 - 2, ky + KEY_W / 2 + 2, SHELL, BASE_H)
            b -= Pos(fx(0), ky, BASE_H - KEY_T - 0.2) * extrude(_key_profile(KEY_FIT), KEY_T + 0.2)
        b -= xbox(fx, 0, SHELL, TROUGH_Y0, Y_BACK, SHELL, BASE_H)                # the trough
        b -= xbox(fx, 0, SHELL, PORT[0], PORT[1], PORT[2], PORT[3])              # cable port
    for x in ([width - 30.0] if end else SADDLE_X):
        b += box(x - SADDLE_L / 2, x + SADDLE_L / 2, TRACK_Y - SADDLE_W / 2, TRACK_Y + SADDLE_W / 2, SHELL, TRACK_Z0)
        for part in _rail_seat(x - SADDLE_L / 2, x + SADDLE_L / 2, TRACK_Y, TRACK_Z0):
            b += part
    for t in _tongues(_end_runs(width) if end else BIN_FRONT_RUNS + PANEL_RUNS, BASE_H):
        b += t
    return b


def build_end(width):
    """One level of an end module (drawn as the tower: outer wall at x = 0): front, outer and rear wall in one piece.

    No floor and no top: the tower is the shaft the retriever changes level in (ADR-0016), and the cap is the room
    the lift carriage overhangs into. Unlike a bin it can carry its own rear wall, because the mast never reaches
    its outer wall.
    """
    s = box(0, width, -SHELL, 0, 0, H) + box(0, SHELL, -SHELL, Y_BACK + SHELL, 0, H) + box(0, width, Y_BACK, Y_BACK + SHELL, 0, H)
    for t in _tongues(_end_runs(width), H):
        s += t
    for g in _grooves(_end_runs(width), 0):
        s -= g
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
            "pane": _pane_in_place(), "clip": build_clip(), "key": build_key(), "tray": build_tray()}
    for name, width in (("tower", TOWER), ("cap", CAP)):
        flip = (lambda s, w=width: _mirror(s, w)) if name == "cap" else (lambda s: s)
        made[name] = flip(build_end(width))
        made[name + "_lid"] = flip(build_lid(width, end=True))
        made[name + "_base"] = flip(build_base(width, end=True))
    out = []

    def put(tag, piece, x, y, z):
        out.append((tag, piece, Pos(x, y, z) * made[piece]))

    for c in range(nx):
        put(f"base{c}", "base", c * W, 0, -BASE_H)
        put(f"lid{c}", "lid", c * W, 0, nz * H)
        for lv in range(nz):
            is_io = (c, lv) == (io_col, io_level)
            put(f"bin{c}{lv}", "io" if is_io else "bin", c * W, 0, lv * H)
            put(f"back{c}{lv}", "back", c * W, 0, lv * H)
            if is_io:
                for i, cx in enumerate(POCKET_X):
                    put(f"tray{i}", "tray", c * W + cx, 0, lv * H)
            else:
                put(f"pane{c}{lv}", "pane", c * W, 0, lv * H)
            if lv:
                for i, cx in enumerate(CLIP_X):
                    put(f"clip{c}{lv}{i}", "clip", c * W + cx, 0, lv * H)
    for name, x0 in (("tower", -TOWER), ("cap", nx * W)):
        put(f"{name}_base", name + "_base", x0, 0, -BASE_H)
        put(f"{name}_lid", name + "_lid", x0, 0, nz * H)
        for lv in range(nz):
            put(f"{name}{lv}", name, x0, 0, lv * H)
    for c in range(nx + 1):
        for i, ky in enumerate(KEY_Y):
            put(f"key{c}{i}", "key", c * W, ky, -KEY_T)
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


def shelf_sag(bin_solid, cards=NX * NY * P.POCKET_CAPACITY, modulus=E_PLA):
    """Estimate of how far the back edge of a bin hangs when it stands on the lintel of the bin below.

    The bin above touches the one below only along the lintel, so it is a shelf. The soft section is the neck of
    the bin below, between its pocket walls and its lintel: a strip W wide, SHELL + MOUTH_Y thick, NECK_TOP - WALL_H
    tall, bent by the weight of the bin above. Beam arithmetic on [assumed] PLA: an order of magnitude, not a result.
    Returns (sag at the back edge in mm, moment in N mm, pull on the three clips in N).
    """
    weight = (bin_solid.volume / 1000 * PLA_G_CM3 + cards * CARD_G) / 1000 * 9.81       # N; the bin taken as solid plastic
    moment = weight * (bin_solid.center().Y + SHELL / 2)                                # about the middle of the front wall
    thick, tall = SHELL + MOUTH_Y, NECK_TOP - WALL_H
    angle = moment * tall / (modulus * W * thick ** 3 / 12)
    return angle * D, moment, moment / (LINTEL_Y + SHELL / 2)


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


def verify():
    """Raise AssertionError if the pieces do not do what T-0065 and T-0067 ask. Returns the numbers for the findings."""
    eps = 1e-3
    assert abs(PS.PITCH_X - PX) < 1e-9 and abs(PS.PITCH_Y - PY) < 1e-9 and abs(PS.LEVEL_PITCH - H) < 1e-9, \
        "pocket_study and the twin disagree on the pitch"
    wall = wall_assembly()
    at = {tag: solid for tag, _, solid in wall}
    kind = {tag: piece for tag, piece, _ in wall}
    nx, nz = P.BLOCKS_WIDE, P.BLOCKS_HIGH
    tp = tray_pockets()
    io_tag = f"bin{tp[0][1]}{tp[0][2]}"
    bin_ = next(s for t, s in at.items() if kind[t] == "bin" and t.endswith("0"))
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
    lo = [min(b[i] for b in boxes.values()) for i in range(3)]
    hi = [max(b[i + 3] for b in boxes.values()) for i in range(3)]
    size = tuple(round(hi[i] - lo[i], 3) for i in range(3))
    assert size == tuple(round(v, 3) for v in OUTSIDE), f"outside size is {size}, expected {OUTSIDE}"
    assert abs(lo[0] + TOWER) < 1e-6 and abs(lo[1] + SHELL) < 1e-6 and abs(lo[2] + BASE_H) < 1e-6, "the wall is not where ICD-01's bin frame puts it"
    assert max(size[1], W, TOWER, CAP, H + TONGUE_H, BASE_H + TONGUE_H) <= 250.0, "a module is too big for the printer"
    out["outside_mm"] = size
    solids = list(at.values())
    front_depths = (0.05, 0.5, 1.3, 2.5, 3.4, 4.5, SHELL + CLIP_Y1 + 0.4)   # wall, pane, clip, neck, and behind the clip slots
    cols = [lo[0]] + [c * W for c in range(nx + 1)] + [hi[0]]                # checked one module column at a time
    faces = {"front": (1, lo[1], lo[1] + SHELL + CLIP_Y1 + 0.5, front_depths), "back": (1, hi[1] - SHELL, hi[1], WALL_DEPTHS),
             "left": (0, lo[0], lo[0] + SHELL, WALL_DEPTHS), "right": (0, hi[0] - SHELL, hi[0], WALL_DEPTHS),
             "bottom": (2, lo[2], lo[2] + SHELL, WALL_DEPTHS), "top": (2, hi[2] - SHELL, hi[2], WALL_DEPTHS)}
    for name, (axis, a, b, depths) in faces.items():
        area = 0.0
        for xa, xb in (zip(cols, cols[1:]) if axis else [(a, b)]):
            p0, p1 = [xa, lo[1], lo[2]], [xb, hi[1], hi[2]]
            p0[axis], p1[axis] = a, b
            area += see_through(p0, p1, axis, solids, depths)
        assert area < 2.0, f"the {name} of the machine has an opening ({area:.1f} mm2 of clear sight)"
        out[f"see_through_{name}_mm2"] = round(area, 2)

    # 3. The retriever's room (ADR-0016). Nothing printed stands in it.
    span = (-TOWER + SHELL + 2, nx * W + CAP - SHELL - 2)
    for lv in range(nz):
        z0 = lv * H
        sweeps = {"beam, head and held card behind the lintel": box(*span, BEAM_TIP_Y, D, z0 + WALL_H + 1, z0 + H),
                  "held card under the lintel": box(0, nx * W, CARD_Y_MIN, BEAM_TIP_Y, z0 + WALL_H + 1, z0 + NECK_TOP - 0.5)}
        for what, room in sweeps.items():
            rb = _bb(room)
            for t, s in at.items():
                if _touch(rb, boxes[t]):
                    assert _common(s, room) < eps, f"{t} stands in the way of the {what} on level {lv}"
    shaft = box(span[0], span[1], D, Y_BACK, 0, nz * H)                                        # mast, carriage, motors: all of it,
    shaft -= box(span[0], span[1], GUIDE_Y - RAIL / 2, GUIDE_Y + RAIL / 2, nz * H - RAIL, nz * H)   # less the top guide rail itself
    well = box(span[0], 0, CARD_Y_MIN, D, 0, nz * H)
    under = box(span[0], span[1], TROUGH_Y0 + 1, Y_BACK, -BASE_H + SHELL, 0)                   # the trough, less what holds the rail
    under -= box(span[0], span[1], TRACK_Y - SADDLE_W / 2, TRACK_Y + SADDLE_W / 2, -BASE_H, -BASE_H + TRACK_Z0 + 6.2)
    top_rail = rail_body(span[0], span[1], GUIDE_Y, nz * H, up=-1)
    track = rail_body(span[0], span[1], TRACK_Y, -BASE_H + TRACK_Z0, up=1)
    for what, room in (("corridor", shaft), ("tower well", well), ("track trough", under), ("top guide rail", top_rail), ("track rail", track)):
        rb = _bb(room)
        for t, s in at.items():
            if _touch(rb, boxes[t]):
                assert _common(s, room) < eps, f"{t} stands in the {what}"
    out["corridor_clear_mm"] = (round(span[1] - span[0], 1), Y_BACK - D, nz * H)
    out["beam_tip_to_lintel_mm"] = round(BEAM_TIP_Y - LINTEL_Y, 2)
    out["card_top_to_lintel_underside_mm"] = round(NECK_TOP - (WALL_H + CARD_GAP + CARD_T), 2)
    saddles = sum(len(SADDLE_X) if kind[t] == "base" else 1 for t in at if kind[t].endswith("base"))
    out["rail_saddles"], out["top_guide_seats"] = saddles, saddles
    out["track_rail_underside_above_floor_mm"] = TRACK_Z0 - SHELL

    # 4. Standing on a lintel: where the bin above is held, and how far its back edge hangs.
    assert tp[0][2] == nz - 1, "the input/output bin is not on the top level: its cut-away front cannot carry a bin above"
    sag, moment, pull = shelf_sag(bin_)
    sag_slow = shelf_sag(bin_, modulus=E_PLA / 2)[0]
    sag_cards = sag - shelf_sag(bin_, cards=0)[0]
    assert sag_slow < P.LID_CLEARANCE_MM, "a full upper bin hangs into the beam band of the level below"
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
        assert abs(shut.bounding_box().min.Y + SHELL) < 1e-6, "the tray face is not flush with the bin front"
        pile = box(cx - PS.CARD_W / 2, cx + PS.CARD_W / 2, POCKET_Y[0] - PS.CARD_L / 2, POCKET_Y[0] + PS.CARD_L / 2,
                   TRAY_DATUM, TRAY_DATUM + PILE_H)
        for dx in (-(PS.CLEARANCE - 0.05), PS.CLEARANCE - 0.05):   # a settled pile anywhere inside the pocket's clearance
            assert _common(shut, Pos(dx, dx, 0) * pile) < eps and _common(io, Pos(dx, dx, 0) * pile) < eps, "100 cards do not fit the tray"
        head = Pos(cx, POCKET_Y[0], 0) * extrude(Pos(0, 0, TRAY_DATUM) * Rectangle(HEAD_D, HEAD_D), H - TRAY_DATUM)
        assert _common(shut, head) < eps and _common(io, head) < eps, "the pick head cannot reach the bottom card of a shut tray"
        assert open_.bounding_box().min.Z > 0, "an open tray reaches the bin below"
    assert TRAY_DATUM + PILE_H <= WALL_H - PS.LEAD_H, "100 cards on a tray reach into the lead-in"
    assert POCKET_Y[0] + POCKET_L / 2 - EJECT < -SHELL, "an open tray leaves part of the pile inside the bin"
    assert tray.bounding_box().max.Z <= WALL_H + 0.5, "the tray stands above the pocket walls, where a held card travels"
    droop, engaged = droop_mm()
    assert TRAY_Z0 - droop > 1.0, "an open tray can hang to within 1 mm of the bin below"
    out.update(tray_droop_mm=round(droop, 2), tray_lowest_point_mm=round(TRAY_Z0 - droop, 2), runner_engaged_mm=round(engaged, 2),
               pile_margin_under_lead_in_mm=round(WALL_H - PS.LEAD_H - TRAY_DATUM - PILE_H, 2),
               pile_rear_edge_when_open_mm=round(POCKET_Y[0] + PS.CARD_L / 2 - EJECT, 2),
               tray_datum_above_pocket_floor_mm=round(TRAY_DATUM - FLOOR, 2),
               tray_capture_rear_mm=round(PS.CLEARANCE + TRAY_WALL - 0.8, 2), bay_skin_mm=round(BAY_SKIN, 2),
               wall_between_tunnels_mm=round(2 * BAY_SKIN, 2))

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
    "bin_back": lambda: _flat(build_back()),
    "bin_lid": lambda: _lid_down(build_lid()),
    "bin_base": lambda: _on_plate(build_base()),
    "bin_key": lambda: _on_plate(build_key()),
    "bin_window": lambda: _on_plate(build_window()),
    "bin_clip": lambda: _flat(build_clip()),                       # stands on its big end; layers cross the pull
    "bin_tower": lambda: _on_plate(build_end(TOWER)),
    "bin_tower_lid": lambda: _lid_down(build_lid(TOWER, end=True)),
    "bin_tower_base": lambda: _on_plate(build_base(TOWER, end=True)),
    "bin_cap": lambda: _on_plate(_mirror(build_end(CAP), CAP)),
    "bin_cap_lid": lambda: _lid_down(_mirror(build_lid(CAP, end=True), CAP)),
    "bin_cap_base": lambda: _on_plate(_mirror(build_base(CAP, end=True), CAP)),
}


def _checked_once():
    """Run `verify()` unless these exact sources have already passed it on this machine.

    The checks take about a minute and a half and `cad/tests` builds the parts folder five times; a marker named
    after the hash of every file the geometry reads lets the later builds skip them. Any edit changes the hash.
    """
    import hashlib
    import tempfile
    digest = hashlib.sha256()
    for path in (Path(__file__), Path(PS.__file__), Path(P.__file__), Path(T.__file__)):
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
