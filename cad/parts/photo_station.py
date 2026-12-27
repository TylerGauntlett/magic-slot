"""The photo station as B-001's card stand (P-001), drawn to the machine's station (T-0061; ADR-0006, ADR-0013 Amendment 1).

ADR-0013 Amendment 1 (T-0088) settled the station: the card is photographed held at travel height over the floorless
position 7 (19 in the old by-row numbering), with the camera in bay 1 directly below, its lens face at Z 30.0, 112.8 mm under the card; the lights are
two 5 mm strips centred at most 29.9 mm either side of the axis, below bay 1's wall top, behind crossed polarisers;
ADR-0006's strips 60 mm out and 40 mm under the card are the fallback (a two-pocket station). This stand reproduces
that arrangement so the bench measures what the machine has, and keeps the fallback so B-001 can test both.

Three printed pieces:

- `photo_station`: the box, matte black, open-topped. Its underside is bay 1's underside, so every height below is
  the machine's own Z (ICD-01 section 2, cad's bin frame). In it: the camera on four bosses 18.45 mm tall (lens face
  Z 30.0); the machine's strip seats, two channels centring a strip 29.7 to 29.9 mm either side of the axis with the strip
  face at Z 32.0 (110.8 mm under the card) and room above the strip for a diffuser and polarising film; the
  fallback's two ledges, 60 mm out, strip face 40 mm under the card; the camera cable out through a slot in the floor
  and a groove under it, so the box stands flat on the bench. The machine routes it differently: over bay 1's
  floor to the bin's slot in front of y 128, because the cart passes under bin00 (ADR-0013 Amendment 3, T-0274).
- `photo_station_frame`: the machine's card rest, mid-grey. A plate on the box's wall tops and, hanging from it, a
  sleeve that is position 7's mouth: the 64.9 x 90.3 mm throat from Z 100 up to Z 136.5, the 2.5 mm lead-in to the
  wall top at Z 140.8, and above it the card face down at travel height, Z 142.8, on four small corner tabs. Seen
  from the lens, the card is surrounded by what surrounds it in the machine (T-0108: position 7's walls mid-grey).
- `photo_station_frame_wide`: the fallback's card rest, for the two-pocket station: a plate with a window wide
  enough for the 60 mm strips' light, the card on two end ledges at the same Z 142.8.

Frame: lens axis at x = y = 0, z up from the box's underside (= bay 1's underside). The card's long side runs along
y, like the sensor's long side (ADR-0006, "Orientation") and like a card in a pocket (ICD-01: 72 mm columns along x,
97 mm rows along y). Every number is named here with its tag; `checks()` asserts the amended criterion.
"""
import math
import sys
from pathlib import Path

from build123d import Align, Axis, Box, Cylinder, Plane, Polygon, Pos, Rectangle, extrude, loft

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent.parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import pocket_study as _pocket  # noqa: E402  the pocket's mouth, one source (T-0057)
if str(_HERE.parent) not in sys.path:
    sys.path.append(str(_HERE.parent))   # cad/ last, so its build.py never shadows another (see bin_shell._d2f)
from bought import camera_module3 as _CM  # noqa: E402  the camera as the maker draws it (T-0217)
from simulation.twin import params as _P  # noqa: E402  level pitch, wall top, card clearance

# --- where the machine holds the card and the camera (ADR-0013 Amendment 1) ------------------------------------------
LEVEL1_Z = _P.PITCH_Z_MM                     # 100.0 level 1's underside [assumed] ADR-0016
CARD_Z = LEVEL1_Z + _P.POCKET_WALL_TOP_MM + _P.CARD_CLEARANCE_MM   # 142.8 card face at travel height [assumed] (derived) T-0088
LENS_Z = 30.0                                # lens face [assumed] (derived) ADR-0013 Amendment 1 (demo/components.json "camera")
LENS_TO_CARD = CARD_Z - LENS_Z               # 112.8 [assumed] (derived); ADR-0006's 110 is met by focus, not by moving (T-0088)
BAY_WALL_TOP = _P.POCKET_WALL_TOP_MM         # 40.8 bay 1's wall top: everything of the station stays below it
CLEAR_NEED = 125.0                           # mm clear, dark height below the card face [assumed] (derived) ADR-0006

# --- the pocket mouth the camera looks through (position 7, from pocket_study) -------------------------------------
OPEN_X, OPEN_Y = _pocket.POCKET_W / 2, _pocket.POCKET_L / 2       # 32.45, 45.15 half-opening [assumed] (derived) T-0057
LEAD_IN = _pocket.LEAD_IN                    # 2.5 a side [assumed] T-0057
THROAT_Z = LEVEL1_Z + _pocket.THROAT_Z       # 136.48 foot of the lead-in
MOUTH_Z = LEVEL1_Z + _pocket.HEIGHT          # 140.81 wall top (40.8 in params, rounded)

# --- what the camera sees (ADR-0006 figures scaled by 112.8 / 110, T-0088) ------------------------------------------
VIEW = (82.0 * LENS_TO_CARD / 110.0, 143.0 * LENS_TO_CARD / 110.0)   # 84.1 x 146.6 mm at the card [assumed] (derived)
CARD = (63.5, 88.9)          # mm card, x by y: the larger published size [assumed] (ADR-0006's figure)
CARD_CORNER_R = 3.18         # mm card corner radius, 1/8 in [assumed]
SKEW = 5.0                   # mm ADR-0006's allowance for a card off centre, used by the fallback's glare rule

# --- the camera: Camera Module 3, standard lens (cad/bought/camera_module3.py, read from the maker's drawing) ------------
CAM_BOARD = (_CM.BOARD_X, _CM.BOARD_Y)       # 23.862 x 25.0 mm board, x by y
                             # [verified: https://pip-assets.raspberrypi.com/categories/1207-design-files/documents/RP-008153-DS-1-camera-module-3-standard-mechanical-drawing.pdf, 2026-12-11] (cad/bought/camera_module3.py)
                             # the 25 mm edge carries the cable's socket and runs along y, like the sensor's long side
CAM_H = _CM.DEPTH            # 8.55 mm board back to lens face [verified: same] (11.3 - 2.75, camera_module3.DEPTH);
                             # T-0061 took the brief's 11.5, which is the depth over the socket on the board's back
CAM_HOLES = _CM.HOLES        # 12.5 x 21.0 mm hole spacing, x by y [verified: same]
CAM_HOLE_D = _CM.HOLE_D      # 2.2 mm [verified: same]
LENS_OFFSET = _CM.LENS_OFFSET   # (6.15, 0) lens axis from the hole pattern's centre, toward the socket's edge
                             # [verified: same] 14.4 from the far edge, rows at 2.0 and 14.5
CAM_EDGE_X = _CM.EDGE_X      # 9.462: the socket's edge of the board, +x of the lens axis
FLOOR_T = 3.0                # mm floor: bay 1's floor top is Z 3.0 (ICD-01 section 2)
STANDOFF = LENS_Z - CAM_H - FLOOR_T          # 18.45 bosses: the board's back at Z 21.45, the socket's back at 18.7 [assumed] (derived)
BOSS_D, PILOT_D = 5.0, 1.7   # mm boss, and its pilot for F-008 (T-0478): an M2 x 0.4 machine screw that cuts its own thread. 69 % of a full thread as
                             # drawn, 92 if the hole prints 0.1 small; "75% to 80% thread engagement is a good starting point"
                             # [verified: https://www.hubs.com/blog/knowledge-base/how-assemble-3d-printed-parts-threaded-fasteners, 2026-12-27]. Was 1.8
                             # for a self-tapping M2 that no register row holds
CAM_SCREW = (2.0, 0.4, 10.0) # mm F-008: thread, pitch, length under the head [verified: release/bom/bom.csv F-008]
CAM_SCREW_HEAD = (3.8, 2.0)  # mm its head, across and tall: ISO 4762 / DIN 912 M2 [assumed] standard sizes, as in pick_head.py
# Cable exit: the socket stands on the board's back along the 25 mm edge 9.462 mm from the lens axis (RP-008153's side
# view), so with the sensor's long side along y the cable leaves toward +x. T-0061's spare -y slot is dropped.
CABLE_W = 16.0               # mm camera flat cable width [verified: https://pip-assets.raspberrypi.com/categories/786-raspberry-pi-camera-module-3/documents/RP-008146-DS-1-standard-camera-cable-200mm-reference-drawing.pdf, 2026-12-11] "16.000"
CABLE_SLOT = (4.0, 20.0)     # mm floor slot, x by y, beside the board's +x edge
CABLE_SLOT_X = CAM_EDGE_X + 2.0              # 11.46 its near edge
GROOVE_T = 1.5               # mm the cable's groove under the floor, out to the box's side, so the box stands flat

# --- the machine's lights (ADR-0013 Amendment 1): seats that do not depend on T-0208's strip length ------------------
STRIP_W, STRIP_T = 5.0, 2.0  # mm S-004, 5 mm wide [verified: https://www.superlightingled.com/5mm-thin-dimmable-white-5v-battery-powered-cob-led-strip-light-320-chips-m-p-6582.html, 2026-12-04]; 2.0 thick [assumed]
DIFFUSER_T = 1.0             # mm P-002 diffuser [assumed]
FILM_T = 0.3                 # mm polarising film [assumed]; vision names the film (T-0088 proposed task)
LENS_FILM = 12.0             # mm the lens's square of film: the 10.8 mm lens holder and 0.6 a side [assumed]
LENS_FILM_GAP = 1.0          # mm from the lens tip to it: the barrel moves up to 0.24 when it focuses; lens_film_cap.py holds it there (T-0472) [assumed design value]
STRIP_X_MAX = 29.9           # mm the farthest a strip's centre may be from the axis [assumed] (derived) T-0088
SEAT_FIT = 0.1               # mm strip to channel, per side [assumed]
SEAT_OUT = STRIP_X_MAX + STRIP_W / 2         # 32.4 channel's outer face: a strip pushed out is centred at 29.9
SEAT_IN = SEAT_OUT - STRIP_W - 2 * SEAT_FIT  # 27.2 channel's inner face: a strip pushed in is centred at 29.7
STRIP_FACE_Z = CARD_Z - 110.8                # 32.0 strip face, 110.8 under the card [assumed] (derived) T-0088
SEAT_FLOOR_Z = STRIP_FACE_Z - STRIP_T        # 30.0
SEAT_DEPTH = 4.0             # mm channel depth: strip, diffuser, film, 0.7 mm spare
SEAT_LIP = 1.2               # mm each lip
SEAT_Y = OPEN_Y              # 45.15 the seats run bay 1's whole length, open at both ends: any strip up to 90.3 fits

# --- the fallback's lights (ADR-0006): two strips 60 mm out, 40 mm under the card -----------------------------------
FB_OFFSET, FB_BELOW = 60.0, 40.0             # mm [assumed] (derived) ADR-0006
FB_FIT = 0.3                 # mm strip to channel, per side [assumed]
FB_STRIP_L = 100.0           # mm B-001's two 100 mm pieces
FB_LIP, FB_LIP_T = 4.0, 1.2  # mm lip height (strip, diffuser, film, spare) and thickness
FB_LEDGE_T = 3.0             # mm ledge; a 45 degree web under it prints without support
FB_FACE_Z = CARD_Z - FB_BELOW                # 102.8 strip face
FB_LEDGE_TOP = FB_FACE_Z - STRIP_T           # 100.8

# --- the box ---------------------------------------------------------------------------------------------------------
WALL = 2.4                   # mm walls: six lines of a 0.4 mm nozzle [assumed]
INNER_X = 2 * (FB_OFFSET + STRIP_W / 2 + FB_FIT)   # 125.6: the fallback's ledges sit against the long walls
INNER_Y = 150.0              # mm: past the view along the card at the wall top
PLATE_T = 6.2                # mm the card rests' plate: from the wall top to 1.2 mm above the card face
WALL_TOP = CARD_Z + 1.2 - PLATE_T            # 137.8
LEAD_HOLE = 6.0              # mm strip leads out through the -y wall

# --- the card rests --------------------------------------------------------------------------------------------------
CARD_FIT = 0.3               # mm card to its recess, per side [assumed]; B-003 range
SLEEVE_WALL = 2.4            # mm
TAB_LEG = 4.0                # mm a corner tab reaches this far under the card's square corner, along each edge
SKIRT_T, SKIRT_FIT, SKIRT_H = 1.6, 0.3, 2.0  # mm the rests' skirt round the box's wall tops
END_LEDGE = 1.5              # mm the wide rest's end ledges reach under the card's short ends

_C, _MIN = Align.CENTER, Align.MIN


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def _ccw(points):
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]))
    return points if area > 0 else list(reversed(points))


def mirror_reach(offset, below, d=LENS_TO_CARD):
    """Where on the card plane a light at `offset` from the axis, `below` the card, is seen mirrored (ADR-0006)."""
    return offset * d / (d + below)


def glare_free_offset(below, d=LENS_TO_CARD, half=CARD[0] / 2 + SKEW):
    """The least offset at which a light `below` the card is not mirrored onto the card plus its allowance (ADR-0006)."""
    return half * (d + below) / d


def cone_half(z, at_card):
    """Half the view cone at height `z`, for a half field `at_card` at the card face (the cone narrows to the lens)."""
    return at_card * (z - LENS_Z) / LENS_TO_CARD


def off_centre_allowed():
    """How far the card may sit off centre before the throat hides an edge, across and along (T-0088: 2.6, 3.4)."""
    seen = [o * LENS_TO_CARD / (THROAT_Z - LENS_Z) for o in (OPEN_X, OPEN_Y)]
    return seen[0] - CARD[0] / 2, seen[1] - CARD[1] / 2


def tab_hidden_mm2():
    """Card face hidden by one corner tab: the tab's triangle under the card less the part the rounded corner leaves."""
    return TAB_LEG ** 2 / 2 - CARD_CORNER_R ** 2 * (1 - math.pi / 4)


def cam_holes():
    hx, hy = CAM_HOLES[0] / 2, CAM_HOLES[1] / 2
    ox, oy = -LENS_OFFSET[0], -LENS_OFFSET[1]
    return [(ox + sx * hx, oy + sy * hy) for sx in (-1, 1) for sy in (-1, 1)]


def checks():
    """The amended criterion 2 and the rules round it, on the drawn numbers. Rows (name, value, ok); raises on a fail."""
    ax, ay = off_centre_allowed()
    fb_in = FB_OFFSET - STRIP_W / 2 - FB_FIT
    rows = [
        ("lens face Z (ADR-0013 Amendment 1: 30.0)", FLOOR_T + STANDOFF + CAM_H, abs(FLOOR_T + STANDOFF + CAM_H - 30.0) < 1e-9),
        ("card face Z at travel height (142.8)", CARD_Z, abs(CARD_Z - 142.8) < 1e-9),
        ("lens face to card face, mm (focus at 112.8)", LENS_TO_CARD, abs(LENS_TO_CARD - 112.8) < 1e-9),
        ("clear height below the card face to the floor, mm (>= 125)", CARD_Z - FLOOR_T, CARD_Z - FLOOR_T >= CLEAR_NEED),
        ("camera's lowest point (its socket's back, Z 18.7) above the bottom of ADR-0006's 125 mm (Z 17.8), mm",
         (LENS_Z - CAM_H - _CM.SOCKET_T) - (CARD_Z - CLEAR_NEED),
         abs((LENS_Z - CAM_H - _CM.SOCKET_T) - (CARD_Z - CLEAR_NEED) - 0.9) < 1e-9),
        ("strip width, mm (S-004: 5)", STRIP_W, STRIP_W == 5.0),
        ("machine seat: strip centre pushed out, mm from axis (<= 29.9)", SEAT_OUT - STRIP_W / 2,
         SEAT_OUT - STRIP_W / 2 <= STRIP_X_MAX + 1e-9),
        ("machine seat: strip centre pushed in, mm from axis (finding T-0061: 29.7)", SEAT_IN + STRIP_W / 2,
         abs(SEAT_IN + STRIP_W / 2 - 29.7) < 1e-9),
        ("machine seat: strip's play in its channel, mm (finding T-0061: 0.2)", (SEAT_OUT - SEAT_IN) - STRIP_W,
         abs((SEAT_OUT - SEAT_IN) - STRIP_W - 0.2) < 1e-9),
        ("machine seat: strip face under the card, mm (110.8)", CARD_Z - STRIP_FACE_Z, abs(CARD_Z - STRIP_FACE_Z - 110.8) < 1e-9),
        ("machine seat: room left for film over strip and diffuser, mm (finding T-0061: 0.7)", SEAT_DEPTH - STRIP_T - DIFFUSER_T - FILM_T,
         abs(SEAT_DEPTH - STRIP_T - DIFFUSER_T - FILM_T - 0.7) < 1e-9),
        ("machine seat: lip top below bay 1's wall top (40.8), mm to spare", BAY_WALL_TOP - (SEAT_FLOOR_Z + SEAT_DEPTH),
         SEAT_FLOOR_Z + SEAT_DEPTH < BAY_WALL_TOP),
        ("machine seat: channel inside position 7's opening (32.45), mm to spare", OPEN_X - SEAT_OUT, SEAT_OUT <= OPEN_X),
        ("machine seat: inner lip outside the view cone at its top, mm to spare",
         (SEAT_IN - SEAT_LIP) - cone_half(SEAT_FLOOR_Z + SEAT_DEPTH, VIEW[0] / 2),
         SEAT_IN - SEAT_LIP > cone_half(SEAT_FLOOR_Z + SEAT_DEPTH, VIEW[0] / 2)),
        ("machine strips: mirrored this far from the card's centre, mm (glare on the card: crossed polarisers, T-0088)",
         mirror_reach(STRIP_X_MAX, CARD_Z - STRIP_FACE_Z), True),
        ("fallback: strip centre from the axis, mm (60)", FB_OFFSET, INNER_X / 2 - FB_FIT - STRIP_W / 2 == FB_OFFSET),
        ("fallback: strip face under the card, mm (40)", CARD_Z - FB_FACE_Z, abs(CARD_Z - FB_FACE_Z - 40.0) < 1e-9),
        ("fallback: strip inner edge mirrored, mm from axis (> card + skew half 36.75)", mirror_reach(fb_in, FB_BELOW),
         mirror_reach(fb_in, FB_BELOW) > CARD[0] / 2 + SKEW),
        ("fallback: lip outside the view cone at its top, mm to spare",
         (fb_in - FB_LIP_T) - cone_half(FB_LEDGE_TOP + FB_LIP, VIEW[0] / 2),
         fb_in - FB_LIP_T > cone_half(FB_LEDGE_TOP + FB_LIP, VIEW[0] / 2)),
        ("fallback: light width across both ledges, mm (>= 125: 2 x 60 + a 5 mm strip)", INNER_X, INNER_X >= 125.0),
        ("card may sit off centre across before the throat hides an edge, mm (finding T-0061: 2.63)", ax, round(ax, 2) == 2.63),
        ("card may sit off centre along before the throat hides an edge, mm (finding T-0061: 3.38)", ay, round(ay, 2) == 3.38),
        ("card recess holds the card within that, across, mm", CARD_FIT, CARD_FIT < ax),
        ("card face hidden by each corner tab, mm2", tab_hidden_mm2(), tab_hidden_mm2() < 10.0),
        ("box end walls outside the view at the wall top, mm to spare", INNER_Y / 2 - cone_half(WALL_TOP, VIEW[1] / 2),
         INNER_Y / 2 > cone_half(WALL_TOP, VIEW[1] / 2)),
        ("camera cable slot clear of the board and of the seats' rail, mm",
         min(CABLE_SLOT_X - CAM_EDGE_X, SEAT_IN - SEAT_LIP - CABLE_SLOT_X - CABLE_SLOT[0]),
         CABLE_SLOT_X > CAM_EDGE_X and CABLE_SLOT_X + CABLE_SLOT[0] < SEAT_IN - SEAT_LIP),
        ("camera cable slot longer than the cable is wide, mm to spare", CABLE_SLOT[1] - CABLE_W, CABLE_SLOT[1] > CABLE_W),
    ]
    bad = [r for r in rows if not r[2]]
    if bad:
        raise AssertionError(f"photo station: {bad}")
    # Criterion 2 of T-0061 as amended (R-20261209-0523-synth), explicitly:
    assert abs(LENS_Z - 30.0) < 1e-9 and abs(LENS_TO_CARD - 112.8) < 1e-9
    assert SEAT_OUT - STRIP_W / 2 <= 29.9 + 1e-9 and abs(CARD_Z - STRIP_FACE_Z - 110.8) < 1e-9 and STRIP_W == 5.0
    assert abs(FB_OFFSET - 60.0) < 1e-9 and abs(CARD_Z - FB_FACE_Z - 40.0) < 1e-9
    bay_checks()                 # the same station built into the machine (T-0217)
    return rows


def _seat_rail(sign):
    """The machine's strip seat on one side: a rail from the floor carrying an open-ended channel."""
    x_in, x_out = SEAT_IN - SEAT_LIP, SEAT_OUT + SEAT_LIP
    lo, hi = (x_in, x_out) if sign > 0 else (-x_out, -x_in)
    rail = box(lo, hi, -SEAT_Y, SEAT_Y, FLOOR_T - 0.01, SEAT_FLOOR_Z + SEAT_DEPTH)
    clo, chi = (SEAT_IN, SEAT_OUT) if sign > 0 else (-SEAT_OUT, -SEAT_IN)
    return rail - box(clo, chi, -SEAT_Y - 1, SEAT_Y + 1, SEAT_FLOOR_Z, SEAT_FLOOR_Z + SEAT_DEPTH + 1)


def _fb_ledge(sign):
    """The fallback's ledge along one long wall, on a 45 degree web, with a lip at its inner edge."""
    xo = sign * (INNER_X / 2 + 0.01)
    w = STRIP_W + 2 * FB_FIT + FB_LIP_T
    xi = sign * (INNER_X / 2 - w)
    y0, y1 = -FB_STRIP_L / 2 - 5.0, FB_STRIP_L / 2 + 5.0
    z1 = FB_LEDGE_TOP
    z0 = z1 - FB_LEDGE_T
    web = [(xo, z0 - w), (xo, z1), (xi, z1), (xi, z0)]
    solid = extrude(Plane.XZ * Polygon(*_ccw(web), align=None), y1 - y0)
    bb = solid.bounding_box()
    solid = Pos(0, y0 - bb.min.Y, 0) * solid
    lip_lo, lip_hi = sorted((xi, xi + sign * FB_LIP_T))
    return solid + box(lip_lo, lip_hi, y0, y1, z1 - 0.01, z1 + FB_LIP)


def shroud():
    """The box, as it prints: floor down. Its underside is Z 0 of the machine's bin frame."""
    ox, oy = INNER_X / 2 + WALL, INNER_Y / 2 + WALL
    b = box(-ox, ox, -oy, oy, 0, WALL_TOP)
    b -= box(-INNER_X / 2, INNER_X / 2, -INNER_Y / 2, INNER_Y / 2, FLOOR_T, WALL_TOP + 1)
    for s in (-1, 1):
        b += _seat_rail(s)
        b += _fb_ledge(s)
    for x, y in cam_holes():
        b += Pos(x, y, FLOOR_T - 0.01) * Cylinder(BOSS_D / 2, STANDOFF + 0.01, align=(_C, _C, _MIN))
        b -= Pos(x, y, FLOOR_T - 1.0) * Cylinder(PILOT_D / 2, STANDOFF + 1.01, align=(_C, _C, _MIN))
    # camera cable: down through the floor beside the board's +x edge (its socket's edge, RP-008153), then out to
    # the box's side in a groove under the floor, so the box stands flat on the bench
    sx, sy = CABLE_SLOT
    b -= box(CABLE_SLOT_X, CABLE_SLOT_X + sx, -sy / 2, sy / 2, -1, FLOOR_T + 1)
    b -= box(CABLE_SLOT_X, ox + 1, -sy / 2, sy / 2, -1, GROOVE_T)
    # strip leads out through the -y wall: the machine's pair low, beside the seats; the fallback's above its ledges
    for x, z in ((SEAT_OUT - STRIP_W / 2, FLOOR_T + LEAD_HOLE / 2 + 2.0), (FB_OFFSET, FB_LEDGE_TOP + LEAD_HOLE / 2 + 0.5)):
        for s in (-1, 1):
            b -= Pos(s * x, -INNER_Y / 2 - WALL / 2, z) * Box(LEAD_HOLE, 3 * WALL, LEAD_HOLE)
    return b


def _plate(window_x, window_y):
    """The rests' common plate: on the wall tops from WALL_TOP to 1.2 mm above the card face, with a skirt outside."""
    ox, oy = INNER_X / 2 + WALL, INNER_Y / 2 + WALL
    sx, sy = ox + SKIRT_FIT + SKIRT_T, oy + SKIRT_FIT + SKIRT_T
    z0, z1 = WALL_TOP, WALL_TOP + PLATE_T
    p = box(-sx, sx, -sy, sy, z0, z1)
    p += box(-sx, sx, -sy, sy, z0 - SKIRT_H, z0 + 0.01) - box(-ox - SKIRT_FIT, ox + SKIRT_FIT, -oy - SKIRT_FIT,
                                                             oy + SKIRT_FIT, z0 - SKIRT_H - 1, z0 + 0.02)
    return p - box(-window_x, window_x, -window_y, window_y, z0 - 1, z1 + 1)


def _print_pose(p):
    """Rests print top face down: the plate on the bed, the sleeve or ledges standing up from it."""
    q = p.rotate(Axis.X, 180)
    bb = q.bounding_box()
    return Pos(0, 0, -bb.min.Z) * q


def frame(in_place=False):
    """The machine's card rest: plate, position 7's mouth as a sleeve, the card on four corner tabs at Z 142.8."""
    gx, gy = OPEN_X + LEAD_IN, OPEN_Y + LEAD_IN                 # the mouth at the wall top: 34.95 x 47.65
    rx, ry = CARD[0] / 2 + CARD_FIT, CARD[1] / 2 + CARD_FIT     # the card's recess
    p = _plate(rx, ry)
    # fill the window below the card plane, hang the sleeve, then open the mouth from the card plane down
    p += box(-gx - 0.5, gx + 0.5, -gy - 0.5, gy + 0.5, WALL_TOP, CARD_Z)   # to the card plane, not past it: 0.01 over left a skin (T-0312)
    p += box(-OPEN_X - SLEEVE_WALL, OPEN_X + SLEEVE_WALL, -OPEN_Y - SLEEVE_WALL, OPEN_Y + SLEEVE_WALL, LEVEL1_Z, WALL_TOP + 0.01)
    p -= box(-gx, gx, -gy, gy, MOUTH_Z, CARD_Z)                 # the 2 mm under the card, open to the mouth
    lead = loft([Pos(0, 0, THROAT_Z) * Rectangle(2 * OPEN_X, 2 * OPEN_Y),
                 Pos(0, 0, MOUTH_Z + 0.01) * Rectangle(2 * gx, 2 * gy)])
    p -= lead
    p -= box(-OPEN_X, OPEN_X, -OPEN_Y, OPEN_Y, LEVEL1_Z - 1, THROAT_Z + 0.01)
    # corner tabs in the 2 mm under the card: each reaches TAB_LEG under the card's square corner
    wx, wy = CARD[0] / 2, CARD[1] / 2
    h = wx + wy - TAB_LEG
    for cx in (-1, 1):
        for cy in (-1, 1):
            pts = [(cx * gx, cy * gy), (cx * gx, cy * (h - gx)), (cx * (h - gy), cy * gy)]
            p += Pos(0, 0, MOUTH_Z - 0.01) * extrude(Polygon(*_ccw(pts), align=None), CARD_Z - MOUTH_Z + 0.01)
    mouth_check(p)
    return p if in_place else _print_pose(p)


def mouth_check(rest):
    """The camera sees the whole card through the rest in place, corner tabs apart: no plastic anywhere in the opening. Until
    T-0312 a 0.01 mm skin closed it at the card plane, too thin to see on a picture of the part."""
    rx, ry = min(OPEN_X, CARD[0] / 2 + CARD_FIT), min(OPEN_Y, CARD[1] / 2 + CARD_FIT)
    clear = box(-rx, rx, -ry, ry, LEVEL1_Z - 1, WALL_TOP + PLATE_T + 1)
    h = CARD[0] / 2 + CARD[1] / 2 - TAB_LEG - 0.01               # the tabs' slanted edge, 0.01 to spare
    for cx in (-1, 1):
        for cy in (-1, 1):
            pts = [(cx * (rx + 1), cy * (ry + 1)), (cx * (rx + 1), cy * (h - rx - 1)), (cx * (h - ry - 1), cy * (ry + 1))]
            clear -= Pos(0, 0, LEVEL1_Z - 2) * extrude(Polygon(*_ccw(pts), align=None), WALL_TOP + PLATE_T + 4 - LEVEL1_Z)
    left = rest & clear
    stray = sum(s.volume for s in left.solids()) if left else 0.0
    if stray > 0.1:
        raise AssertionError(f"photo_station_frame: {stray:.1f} mm3 of plastic stands in the card's mouth")


def frame_wide(in_place=False):
    """The fallback's card rest: a window across the box for the 60 mm strips; the card's short ends on two ledges."""
    rx, ry = CARD[0] / 2 + CARD_FIT, CARD[1] / 2 + CARD_FIT
    p = _plate(INNER_X / 2, OPEN_Y)
    # the plate's ends come in to the card's recess above the card plane, and two ledges reach under the card's ends
    for s in (-1, 1):
        y0, y1 = sorted((s * ry, s * (OPEN_Y + 0.01)))
        p += box(-INNER_X / 2 - 0.01, INNER_X / 2 + 0.01, y0, y1, CARD_Z, WALL_TOP + PLATE_T)
        y0, y1 = sorted((s * (CARD[1] / 2 - END_LEDGE), s * (OPEN_Y + 0.01)))
        p += box(-INNER_X / 2 - 0.01, INNER_X / 2 + 0.01, y0, y1, CARD_Z - 1.0, CARD_Z + 0.01)
        # fences at the card's long edges, on the ledges, so the card sits square across
        for t in (-1, 1):
            x0, x1 = sorted((t * rx, t * (rx + 1.2)))
            p += box(x0, x1, y0, y1, CARD_Z, WALL_TOP + PLATE_T)
    return p if in_place else _print_pose(p)


def machine_match():
    """The stand against ADR-0013 Amendment 1, row by row: (what, stand, machine)."""
    return [
        ("lens face", f"Z {FLOOR_T + STANDOFF + CAM_H:.1f} on {STANDOFF:.2f} mm bosses", f"Z 30.0, bosses {STANDOFF:.2f} mm on bay 1's floor"),
        ("card face", f"Z {CARD_Z:.1f}, face down on four corner tabs", "Z 142.8, held by the cup at travel height"),
        ("round the card", f"position 7's mouth: throat {2 * OPEN_X:.1f} x {2 * OPEN_Y:.1f} from Z {LEVEL1_Z:.0f} to {THROAT_Z:.2f}, "
                           f"lead-in to Z {MOUTH_Z:.2f}", "the same, plus the pick head above and beside the card"),
        ("lights", f"channels {SEAT_IN:.1f} to {SEAT_OUT:.1f} mm out, strip face Z {STRIP_FACE_Z:.1f}, "
                   f"{SEAT_DEPTH - STRIP_T - DIFFUSER_T - FILM_T:.1f} mm spare over strip, diffuser, film",
         "strips centred at most 29.9 mm out, below Z 40.8"),
        ("camera cable", "down through the floor beside the board's +x edge, out under the floor",
         "down beside the board onto bay 1's floor, forward on top of it to the bin's slot, into the base in front of y 128"),
        ("fallback lights", f"ledges {FB_OFFSET:.0f} mm out, strip face Z {FB_FACE_Z:.1f}, with frame_wide",
         "two-pocket station (7 and 8 floorless)"),
    ]


# --- the station in the machine (T-0217): bay 1 in bin00, position 7 above it in the input/output bin --------------------
# Bay 1 is a storage-bin pocket (cad/parts/bin_shell.py `build_shell_cam`), so its walls, floor (Z 0 to 3.0) and wall top
# (40.8) are the bin's; what this adds to it is the stand's own floor furniture, at the same heights. Position 7 is the
# input/output bin's rear pocket in column 0 with its floor cut away to the throat (`station_floor_cut`),
# but for the strip the lift's home lever rides under (T-0465).
BAY_SEAT_OUT = OPEN_X        # 32.45: the channel's outer face is bay 1's own wall (no outer lip, finding T-0061) [assumed] (derived)
BAY_SEAT_IN = SEAT_IN        # 27.2: the inner face, as in the stand [assumed] (derived)
BAY_RAIL_IN = BAY_SEAT_IN - SEAT_LIP          # 26.0: the rail's inner face
BAY_STRIP_L = 75.0           # mm each strip: three 25 mm cuts of S-004 [assumed] (derived) ICD-06 section 1 (T-0208)
BAY_STRIP_X = (BAY_SEAT_IN + STRIP_W / 2, BAY_SEAT_OUT - STRIP_W / 2)   # 29.7 to 29.95: where a strip's centre can lie
BAY_STRIP_DRAWN = STRIP_X_MAX                 # 29.9: the strips are drawn where ICD-06 section 1 puts them
# The strips' leads are soldered to the pads at each strip's front end (T-0478), not clipped: a clip is wider than the strip it grips, and beside the
# strip there is only the bay's wall, 0.05 mm away; no seller read gives the clip's width or length. Two 24 AWG wires (S-068) lie
# on the channel's floor in front of the strip and leave through a gap in the inner lip.
LEAD_D = 1.51                # mm over the wire's insulation [verified: release/bom/bom.csv S-068]
LEAD_GAP = 7.0               # mm the inner lip is left out from the bay's front wall, down to the channel's floor [assumed design value]
LEAD_JOINT = 1.0             # mm a soldered lead stands over its pad: 0.6 of strands and the solder [assumed]
LEAD_PAD_Z = 1.4             # mm the pads over the channel's floor: the drawn strip less its phosphor line (cob_strip.THICK - LINE_T) [assumed]


# The camera cable in the machine (T-0274; ADR-0013 Amendment 3): over bay 1's floor, never in or under it behind y 128. Bay 1's
# floor is bin00's underside (Z 0), and the cart plate passes 2 mm under it behind y 133.45 (`retriever_envelope.CART`). The cable
# leaves the socket at the board's +x edge, is folded forward at that height, runs over the bin's CAM_SLOT (in front of
# y 128) and goes straight down through it. Bay 1 is under position 7, which the retriever never enters
# (`retriever_envelope.pockets()`), so nothing moves in the bay. The body is drawn in `_camera_cable.py`.
CABLE_LANE_X = 20.5          # mm from the lens axis to the cable's middle as it runs forward: its fold begins 3.0 mm out of the socket, past
                             # the cable's stiff end (`_camera_cable.TAPE`) [derived]
RAIL_RECESS = (29.3, 26.0, 9.5, 3.0)   # the +x strip rail's foot, set back for the cable's edge: x from the lens axis (0.8 mm clear), Z it is
                             # cut up to at the rail's face, falling at 45 degrees so it prints; y past the lens axis; y in front of the slot
                             # [assumed design value]. The channel floor above it (Z 30) and the lip are whole
SOCKET_MID_Z = FLOOR_T + STANDOFF - _CM.SOCKET_T / 2   # 20.075: the cable leaves the socket here (between Z 18.7 and 21.45)


def bay_furniture(cx, cy, slot_y):
    """What bay 1 gains, in the bin frame, for the pocket centred at (cx, cy): (adds, cuts).

    Adds: two seat rails along the bay's long walls, each a 1.2 mm inner lip with the bay wall as its outer face, the
    channel floor at Z 30.0 (strip face Z 32.0, 110.8 mm under the card), 0.7 mm spare over strip, diffuser and film; four
    camera bosses 18.45 mm tall from the bay floor (lens face Z 30.0). The lip stops LEAD_GAP short of the bay's front wall, for the
    strips' soldered leads (T-0478). Cuts: the bosses' pilot holes. The +x rail's foot is
    set back along the cable's lane (`RAIL_RECESS`). Nothing is cut in or under the floor for the cable: it goes down only
    through the bin's CAM_SLOT, whose y extent is `slot_y` (y0, y1), in front of y 128 (ADR-0013 Amendments 1 to 3)."""
    from build123d import Cylinder
    adds, cuts = [], []
    for s in (-1, 1):
        lo, hi = sorted((s * BAY_RAIL_IN, s * (BAY_SEAT_OUT + 0.01)))
        rail = box(cx + lo, cx + hi, cy - OPEN_Y - 0.01, cy + OPEN_Y + 0.01, FLOOR_T - 0.01, SEAT_FLOOR_Z + SEAT_DEPTH)
        clo, chi = sorted((s * BAY_SEAT_IN, s * (BAY_SEAT_OUT + 0.02)))
        rail = rail - box(cx + clo, cx + chi, cy - OPEN_Y - 1, cy + OPEN_Y + 1, SEAT_FLOOR_Z, SEAT_FLOOR_Z + SEAT_DEPTH + 1)
        llo, lhi = sorted((s * (BAY_RAIL_IN - 1.0), s * (BAY_SEAT_IN + 0.01)))
        rail = rail - box(cx + llo, cx + lhi, cy - OPEN_Y - 1, cy - OPEN_Y + LEAD_GAP, SEAT_FLOOR_Z, SEAT_FLOOR_Z + SEAT_DEPTH + 1)
        adds.append(rail - _rail_recess(cx, cy, slot_y) if s > 0 else rail)
    for x, y in cam_holes():
        adds.append(Pos(cx + x, cy + y, FLOOR_T - 0.01) * Cylinder(BOSS_D / 2, STANDOFF + 0.01, align=(_C, _C, _MIN)))
        cuts.append(Pos(cx + x, cy + y, FLOOR_T + 1.0) * Cylinder(PILOT_D / 2, STANDOFF + 0.01, align=(_C, _C, _MIN)))
    return adds, cuts


def _rail_recess(cx, cy, slot_y):
    """What is cut from the +x rail's foot for the cable's edge, floor to a 45 degree ceiling."""
    deep, top, past, front = RAIL_RECESS
    x0, x1 = cx + BAY_RAIL_IN - 0.5, cx + deep
    prof = Polygon((x0, FLOOR_T), (x1, FLOOR_T), (x1, top - (deep - BAY_RAIL_IN)), (x0, top + 0.5), align=None)
    ya, yb = slot_y[0] - front, cy + past
    return extrude(Plane((0, yb, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * prof, yb - ya)


def cable_route(cx, cy, slot):
    """The corners of the camera cable's centre line in the bin frame, [(x, y, z)], from the socket's edge to the underside of
    bin00's floor at the slot `slot` = (x0, x1, y0, y1) (bin_shell.CAM_SLOT). The rest of the way to the Pi, and the body
    itself, are in `_camera_cable.py`."""
    lane, sy = cx + CABLE_LANE_X, (slot[2] + slot[3]) / 2
    return [(cx + _CM.EDGE_X, cy, SOCKET_MID_Z), (lane, cy, SOCKET_MID_Z), (lane, sy, SOCKET_MID_Z), (lane, sy, 0.0)]


def station_floor_cut(cx, cy, floor=FLOOR_T, keep=None):
    """Position 7's floor, cut away to the pocket's own throat (64.9 x 90.3), for the pocket centred at (cx, cy). `keep` = (y0, y1) leaves
    that strip of floor from side to side: the Z home lever's bridge (bin_shell.ZH_BRIDGE_Y; ADR-0020 Amendment 1, T-0465)."""
    cut = box(cx - OPEN_X, cx + OPEN_X, cy - OPEN_Y, cy + OPEN_Y, -0.5, floor + 0.01)
    if keep is not None:
        cut -= box(cx - OPEN_X - 1, cx + OPEN_X + 1, *keep, -1.0, floor + 1.0)
    return cut


def camera_at(cx, cy):
    """(x, y, z) of the camera model's origin in the bin frame: the lens axis on the bay's centre, the board's back on the
    bosses (Z 21.45). See cad/bought/camera_module3.py for the model's frame."""
    return (cx, cy, FLOOR_T + STANDOFF)


def strips_at(cx, cy):
    """[(x0, y0, z0)] of the two strips' low corners in the bin frame: centred along the bay, 29.9 mm either side, on the
    channel floor."""
    return [(cx + s * BAY_STRIP_DRAWN - STRIP_W / 2, cy - BAY_STRIP_L / 2, SEAT_FLOOR_Z) for s in (-1, 1)]


def films_at(cx, cy):
    """{name: (low corner, (x, y) mm)} of the three pieces of polarising film in the bin frame (T-0453). A strip's piece lies in its channel on
    the diffuser, as long and as wide as the strip. The lens's piece lies LENS_FILM_GAP over the lens tip, clear of a barrel that moves
    to focus, on the floor of the cup of `lens_film_cap` and under `lens_film_ring`, which turns it (T-0472)."""
    strips = {f"strip_film{i}": ((x, y, z + STRIP_T + DIFFUSER_T), (STRIP_W, BAY_STRIP_L)) for i, (x, y, z) in enumerate(strips_at(cx, cy))}
    return {**strips, "lens_film": ((cx - LENS_FILM / 2, cy - LENS_FILM / 2, LENS_Z + LENS_FILM_GAP), (LENS_FILM, LENS_FILM))}


def bay_checks():
    """The machine station's figures, asserted (T-0217). Rows (name, value)."""
    lo, hi = BAY_STRIP_X
    rows = [
        ("bay: channel, mm from the axis", (BAY_SEAT_IN, BAY_SEAT_OUT)),
        ("bay: a strip's centre can lie, mm from the axis", (round(lo, 3), round(hi, 3))),
        ("bay: strips drawn at, mm from the axis", BAY_STRIP_DRAWN),
        ("bay: strip length, mm, against the bay's 90.3", BAY_STRIP_L),
        ("bay: rail top Z, against the throat's foot 36.48", SEAT_FLOOR_Z + SEAT_DEPTH),
        ("bay: inner lip to the view cone at its top, mm", round((BAY_RAIL_IN) - cone_half(SEAT_FLOOR_Z + SEAT_DEPTH, VIEW[0] / 2), 3)),
    ]
    assert abs(lo - 29.7) < 1e-9 and abs(hi - 29.95) < 1e-9, (lo, hi)
    assert lo <= BAY_STRIP_DRAWN <= hi
    assert BAY_STRIP_L < 2 * OPEN_Y and BAY_STRIP_L % 25.0 == 0
    assert SEAT_FLOOR_Z + SEAT_DEPTH < THROAT_Z - LEVEL1_Z        # the rails stand in the bay's straight walls
    assert abs(BAY_RAIL_IN - 26.0) < 1e-9 and BAY_RAIL_IN - cone_half(SEAT_FLOOR_Z + SEAT_DEPTH, VIEW[0] / 2) > 20.0
    # the camera as RP-008153 draws it: bosses under its holes, its socket clear of them and of the floor
    hole_x = sorted({round(x, 3) for x, _ in cam_holes()})
    assert hole_x == [round(v, 3) for v in sorted(_CM.HOLE_X)], (hole_x, _CM.HOLE_X)
    assert abs(STANDOFF - 18.45) < 1e-9 and abs(CAM_H - 8.55) < 1e-9
    sock_lo = _CM.EDGE_X - _CM.SOCKET_X
    assert sock_lo - max(x for x, _ in cam_holes()) - BOSS_D / 2 > 1.0          # 1.15 mm: the socket misses the bosses
    assert FLOOR_T + STANDOFF - _CM.SOCKET_T - FLOOR_T > 15.0                    # 15.7 mm under the socket to the bay floor
    assert SOCKET_MID_Z - FLOOR_T > 15.0
    # the strips' leads (T-0478): the lip stands beside the whole strip, both wires pass the gap side by side, the joint stays under the rim
    ahead = OPEN_Y - BAY_STRIP_L / 2
    assert ahead - LEAD_GAP > 0.5 and LEAD_GAP > 4 * LEAD_D, (ahead, LEAD_GAP)
    lift = LEAD_PAD_Z + LEAD_JOINT - STRIP_T                      # 0.4: what the joint can lift the diffuser's front end by
    over = SEAT_DEPTH - STRIP_T - DIFFUSER_T - FILM_T - lift
    assert over > 0.2, over
    # the camera's screws, F-008 (T-0478): head on the board, thread in the boss
    bite = CAM_SCREW[2] - _CM.BOARD_T
    engaged = (CAM_SCREW[0] - PILOT_D) / (1.0825 * CAM_SCREW[1])
    assert 4 * CAM_SCREW[0] <= bite <= STANDOFF - 2.0 and 0.6 <= engaged <= 0.8, (bite, engaged)
    assert CAM_SCREW[0] < CAM_HOLE_D < CAM_SCREW_HEAD[0] - 1.0
    rows += [("bay: strip's front end to the front wall, room for its leads, mm", round(ahead, 2)), ("bay: film under the rim over a soldered joint, mm", round(over, 2)),
             ("bay: camera screw in the boss, mm", round(bite, 2)), ("bay: its thread, share of a full one", round(engaged, 2))]
    rows += [("bay: bosses, mm tall (lens face Z 30.0)", STANDOFF), ("bay: camera holes at x, mm from the axis", hole_x),
             ("bay: socket to the nearest boss, mm", round(sock_lo - max(x for x, _ in cam_holes()) - BOSS_D / 2, 3))]
    return rows


def build():
    """The box, as it prints."""
    checks()
    return shroud()


if __name__ == "__main__":
    for name, value, ok in checks():
        print(f"{'ok ' if ok else 'BAD'} {name}: {value:.2f}")
    for piece, f in (("photo_station", shroud), ("photo_station_frame", frame), ("photo_station_frame_wide", frame_wide)):
        s = f()
        bb = s.bounding_box()
        print(f"{piece}: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm, {s.volume / 1000:.1f} cm3, "
              f"valid {s.is_valid}, solids {len(s.solids())}")
    for what, stand, machine in machine_match():
        print(f"  {what}: stand {stand}; machine {machine}")
