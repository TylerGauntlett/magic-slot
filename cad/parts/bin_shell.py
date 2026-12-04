"""The enclosed bin of ADR-0015 (T-0065): storage bin, input/output bin, tray, back panel, lid, base, key, pane.

`build()` here returns the storage bin. The other pieces are built by the functions below and exposed to
`cad/build.py` by one-line files beside this one (`bin_shell_io.py`, `bin_tray.py`, `bin_back.py`, `bin_lid.py`,
`bin_base.py`, `bin_key.py`, `bin_window.py`), so every piece is in the lock file and under the 250 mm check.
Run `python3 cad/parts/bin_shell.py` for the numbers the finding quotes and for the assembly checks.

Frame used by every function (the pieces are modelled where they sit on one bin, then turned to print):

    x  across the bin front, 0 at its left edge, W = 216
    y  front to back: -SHELL is the front face, 0 the front of the pocket block, D = 194 its back,
       D .. D + CORRIDOR the service corridor, then the back panel
    z  up, 0 at the bin's underside, H = 100 the next level (ADR-0016; was 90)

What the geometry says that ADR-0015 did not (see lanes/cad/findings/T-0065.md):

  * The mast sweeps the whole corridor, in x and in z. Anything joining a bin to "its" rear wall would have to
    cross that sweep, so a one-piece bin cannot carry its rear wall. The rear wall is a separate back panel, held
    by the base below, the lid above and the panels beside it. The bin body ends at y = D.
  * A tray that slides out a full pocket depth leaves nothing in its own pocket. It hangs on two runners that
    reach back into tunnels inside the side walls of the pocket behind it.
"""
import math
import sys
from pathlib import Path

from build123d import Axis, Box, Plane, Polygon, Pos, Rectangle, SlotOverall, extrude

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
CORRIDOR = P.ENCLOSURE_CORRIDOR_MM                         # 50 mm [assumed] ADR-0015; T-0064 may change it
SHELL = P.ENCLOSURE_SHELL_MM                               # 3 mm front wall, back panel, lid, base walls [assumed]
BASE_H = P.ENCLOSURE_BASE_MM                               # 70 mm base module [assumed] ADR-0015
EJECT = P.TRAY_EJECT_MM                                    # 97 mm tray travel [assumed] ADR-0015 addendum 2
WALL_H = PS.HEIGHT                                         # 40.81 mm pocket wall top [derived] finding T-0057
FLOOR = PS.FLOOR                                           # 3.0 mm pocket floor [assumed] ADR-0003
POCKET_W, POCKET_L = PS.POCKET_W, PS.POCKET_L              # 64.9 x 90.3 mm inside a pocket [derived] T-0057
PILE_H = PS.STACK_H                                        # 30.48 mm: 100 cards [derived] T-0057
FRONT_ROW_Y = P.FRONT_POCKET_Y_MM                          # 48.5 mm: pocket centre from the block's edge [assumed]

# --- chosen here; all [assumed] until the A1 prints them (B-003 and the fit coupon proposed in the finding) ----
SIDE_T = PS.LAND_X / 2        # 1.05 mm side wall above the pocket mouths: the half land T-0057 leaves [derived]
RIM_W, RIM_H = 2.5, 4.0       # mm thickened top edge of the side walls; stiffens them and carries the tongue
TONGUE_W, TONGUE_H = 1.2, 1.6 # mm stacking tongue on the rim; three 0.42 mm lines wide
TONGUE_X = 0.65               # mm from the bin's side face to the tongue
TONGUE_Y = ((15.0, 75.0), (119.0, 179.0))   # mm two tongue lengths per side; the gaps leave room for the base keys
FIT = 0.25                    # mm clearance per side between tongue and groove [assumed]; finding T-0013 range
GROOVE_EXTRA = 0.3            # mm groove deeper than the tongue is tall, so bins sit on their rims
BEAD, BEAD_L = 0.3, 10.0      # mm snap bead on each tongue and its length: the stacking latch [assumed]
PANEL_TONGUE_W = 1.0          # mm tongue on the 3 mm back panel and base rear wall (leaves 0.75 mm groove cheeks)
PANEL_TONGUE_X = ((20.0, 90.0), (126.0, 196.0))  # mm two tongue lengths along a panel's top edge

WINDOW_W, WINDOW_HT, WINDOW_Z = W - 44, 30.0, 26.0  # mm stadium window, as demo/template.html draws it
PANE_T = 1.5                  # mm clear pane, set in a rebate from outside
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
TAB_W, TAB_H = 22.0, 6.0      # mm rear tab above the pocket wall for the retriever to push (demo: 22 wide)
FACE_TOP = 47.5               # mm top of the tray face: the rear tab (46.81) must pass under the opening; demo draws 47
HEAD_D = 20.0                 # mm column the pick head needs down to the cards: 13 mm cup (ADR-0002) plus margin

KEY_L, KEY_W, KEY_NECK, KEY_T = 14.0, 10.0, 6.0, 4.0   # mm bow-tie key joining two bases
KEY_Y = (5.0, 188.0)          # mm where the keys sit along a base's side
KEY_FIT = 0.2                 # mm per side
PORT_Z = 30.0                 # mm bottom of the openings in the base sides (rail, tube and cables pass base to base)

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
Y_BACK = D + CORRIDOR                             # 244: inner face of the back panel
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


def _tongues(z0, extra_y=0.0):
    """Stacking tongues with their snap beads, standing on the plane z0. Used by the bin top and the base top."""
    out = []
    for y0, y1 in TONGUE_Y:
        mid = (y0 + y1) / 2 + extra_y
        out += both_sides(lambda fx: xbox(fx, TONGUE_X, TONGUE_X + TONGUE_W, y0 + extra_y, y1 + extra_y, z0, z0 + TONGUE_H))
        out += both_sides(lambda fx: xbox(fx, TONGUE_X + TONGUE_W, TONGUE_X + TONGUE_W + BEAD,
                                          mid - BEAD_L / 2, mid + BEAD_L / 2, z0 + 0.5, z0 + 0.5 + 2 * BEAD))
    return out


def _grooves(z0, up=True):
    """What a piece sitting on tongues has cut into its underside (up=True) or, printed upside down, its top."""
    depth, out = TONGUE_H + GROOVE_EXTRA, []
    za, zb = (z0, z0 + depth) if up else (z0 - depth, z0)
    bead_z = (z0 + 0.5 - 0.2, z0 + 0.5 + 2 * BEAD + 0.2) if up else (z0 - 0.5 - 2 * BEAD - 0.2, z0 - 0.5 + 0.2)
    for y0, y1 in TONGUE_Y:
        mid = (y0 + y1) / 2
        out += both_sides(lambda fx: xbox(fx, TONGUE_X - FIT, TONGUE_X + TONGUE_W + FIT, y0 - 0.5, y1 + 0.5, za, zb))
        out += both_sides(lambda fx: xbox(fx, TONGUE_X + TONGUE_W, TONGUE_X + TONGUE_W + BEAD + 0.1,
                                          mid - BEAD_L / 2 - 0.5, mid + BEAD_L / 2 + 0.5, *bead_z))
    return out


def _panel_tongues(y_mid, z0):
    return [box(x0, x1, y_mid - PANEL_TONGUE_W / 2, y_mid + PANEL_TONGUE_W / 2, z0, z0 + TONGUE_H) for x0, x1 in PANEL_TONGUE_X]


def _panel_grooves(y_mid, za, zb):
    half = PANEL_TONGUE_W / 2 + 0.2
    return [box(x0 - 0.5, x1 + 0.5, y_mid - half, y_mid + half, za, zb) for x0, x1 in PANEL_TONGUE_X]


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


def build_shell(io=False):
    """One bin: the 3 x 2 pocket block, front wall and side walls. `io` gives the input/output bin."""
    body = box(0, W, -SHELL, D, 0, WALL_H)
    body += box(0, W, -SHELL, 0, WALL_H, H)                                  # front wall
    for part in both_sides(lambda fx: xbox(fx, 0, SIDE_T, -SHELL, D, WALL_H, H)):   # side walls
        body += part
    for fx in (lambda x: x, lambda x: W - x):                                # rim under the top edge, 45 degrees below
        body += prism_y([(fx(0), H), (fx(RIM_W), H), (fx(RIM_W), H - RIM_H), (fx(SIDE_T), H - RIM_H - (RIM_W - SIDE_T)),
                         (fx(0), H - RIM_H - (RIM_W - SIDE_T))], 0, D)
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
        for cx in POCKET_X:
            body -= box(cx - SLOT_W / 2, cx + SLOT_W / 2, -SHELL, POCKET_Y[0] - POCKET_L / 2, *SLOT_Z)
    for t in _tongues(H):
        body += t
    for g in _grooves(0):
        body -= g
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
    t += box(-TAB_W / 2, TAB_W / 2, wall_y0, wall_y0 + TRAY_WALL, WALL_H, WALL_H + TAB_H)      # rear tab
    return Pos(cx, -slide, 0) * t


def build_back(level=0, col=0):
    """Back panel: the rear wall of one bin's length of corridor."""
    y = Y_BACK + SHELL / 2
    p = box(0, W, Y_BACK, Y_BACK + SHELL, 0, H)
    for t in _panel_tongues(y, H):
        p += t
    for g in _panel_grooves(y, 0, TONGUE_H + GROOVE_EXTRA):
        p -= g
    return Pos(col * W, 0, level * H) * p


def build_lid():
    """Lid over one bin and its corridor, unbroken. Modelled as it sits: underside at z = 0."""
    lid = box(0, W, -SHELL, Y_BACK + SHELL, 0, SHELL)
    for g in _grooves(0) + _panel_grooves(Y_BACK + SHELL / 2, 0, TONGUE_H + GROOVE_EXTRA):
        lid -= g
    return lid


def _key_profile(grow=0.0):
    hl, hw, hn = KEY_L / 2 + grow, KEY_W / 2 + grow, KEY_NECK / 2 + grow
    return Polygon((-hl, -hw), (0, -hn), (hl, -hw), (hl, hw), (0, hn), (-hl, hw), align=None)


def build_key():
    return extrude(_key_profile(), KEY_T)


def build_base():
    """Base module: an open tub under one bin and its corridor. Top face at z = BASE_H carries a bin and a panel."""
    b = box(0, W, -SHELL, Y_BACK + SHELL, 0, BASE_H)
    b -= box(SHELL, W - SHELL, 0, Y_BACK, SHELL, BASE_H)
    for ky in KEY_Y:                                                         # ribs that give the keys something to sit in
        for part in both_sides(lambda fx: xbox(fx, SHELL, KEY_L / 2 + 2.0, ky - KEY_W / 2 - 2, ky + KEY_W / 2 + 2, SHELL, BASE_H)):
            b += part
        for x in (0, W):
            b -= Pos(x, ky, BASE_H - KEY_T - 0.2) * extrude(_key_profile(KEY_FIT), KEY_T + 0.2)
    for part in both_sides(lambda fx: xbox(fx, 0, SHELL, D + 5, Y_BACK - 5, PORT_Z, BASE_H)):   # corridor port: rail, tube
        b -= part
    for part in both_sides(lambda fx: xbox(fx, 0, SHELL, 60, 134, 40, 60)):                     # cable port
        b -= part
    for t in _tongues(BASE_H) + _panel_tongues(Y_BACK + SHELL / 2, BASE_H):
        b += t
    return b


def build_window():
    return extrude(SlotOverall(WINDOW_W - 0.4, WINDOW_HT - 0.4), PANE_T)


# --- checks: every acceptance criterion that geometry can answer ------------------------------------------------
def tray_pockets():
    """The twin's tray pockets as (role, bin column, level, pocket column in the bin, row)."""
    by_id = {p.pocket_id: p for p in T.default_pockets(P.ENCLOSED_ROLES)}
    return [(P.ENCLOSED_ROLES[i], by_id[i].col // NX, by_id[i].level, by_id[i].col % NX, by_id[i].row) for i in P.TRAY_POCKETS]


def droop_mm():
    """How far the tray face can hang when fully out, from the play of the runners in the bay (no bending)."""
    engaged = BAY_REAR - TRAY_SIDE + TAIL - EJECT + SHELL       # runner length still inside the bay
    play = TRAY_GAP + RUN_TOP * math.sqrt(2)                    # up-and-down play: gap below, sloped gap above
    return play * (EJECT + SHELL) / engaged, engaged


def verify():
    """Raise AssertionError if the pieces do not do what T-0065 asks. Returns the numbers for the finding."""
    def vol(a, b):
        common = a & b
        return common.volume if common is not None else 0.0

    eps = 1e-3
    assert abs(PS.PITCH_X - PX) < 1e-9 and abs(PS.PITCH_Y - PY) < 1e-9 and abs(PS.LEVEL_PITCH - H) < 1e-9, \
        "pocket_study and the twin disagree on the pitch"
    bin_, io, tray, back = build_shell(), build_shell(io=True), build_tray(), build_back()
    out = {}
    assert min(BAY_SKIN, RUN_SKIN, SIDE_T) >= PS.MIN_OUTER_LAND, "a wall is thinner than two printed lines"
    pane = extrude(Plane.XZ.offset(SHELL) * Pos(W / 2, WINDOW_Z) * SlotOverall(WINDOW_W - 0.4, WINDOW_HT - 0.4), -PANE_T)
    assert vol(bin_, pane) < eps and abs(pane.volume - build_window().volume) < eps, "the pane does not fit its rebate"

    # 1. Two bins stacked and two side by side: nothing overlaps, and the corridor is one open shaft.
    stack = [bin_, Pos(0, 0, H) * io, Pos(W, 0, 0) * bin_, Pos(W, 0, H) * bin_]
    panels = [build_back(lv, c) for lv in (0, 1) for c in (0, 1)]
    for i, a in enumerate(stack):
        for b in stack[i + 1:]:
            assert vol(a, b) < eps, "two bins overlap when stacked or placed side by side"
    for a in panels:
        for b in stack + [p for p in panels if p is not a]:
            assert vol(a, b) < eps, "a back panel overlaps its neighbour"
    corridor = box(0, 2 * W, D, Y_BACK, 0, 2 * H)
    for piece in stack + panels:
        assert vol(piece, corridor) < eps, "something stands in the corridor"
    out["corridor_open_mm"] = (2 * W, CORRIDOR, 2 * H)
    # the arm's way in: from the corridor over the pocket walls to each front pocket, above the tray tab
    for cx in POCKET_X:
        reach = box(cx - HEAD_D / 2, cx + HEAD_D / 2, POCKET_Y[0], Y_BACK, WALL_H + TAB_H + 1, H - 1)
        assert vol(io, reach) < eps and vol(bin_, reach) < eps, "the arm's path from the corridor is blocked"
    out["arm_window_above_tab_mm"] = round(H - WALL_H - TAB_H, 2)
    # lid and base close the stack without overlap; the base carries a bin and a panel
    lid, base = Pos(0, 0, 2 * H) * build_lid(), Pos(0, 0, -BASE_H) * build_base()
    for piece in (stack[1], panels[2]):
        assert vol(lid, piece) < eps, "the lid overlaps what it sits on"
    for piece in (stack[0], panels[0], Pos(W, 0, -BASE_H) * build_base()):
        assert vol(base, piece) < eps, "the base overlaps what sits on or beside it"
    key = Pos(W, KEY_Y[0], -KEY_T) * build_key()
    assert vol(key, base) < eps and vol(key, stack[0]) < eps and vol(key, stack[2]) < eps, "a base key does not fit"

    # 2. Tray openings line up with the feed, retrieved and reject pockets of ENCLOSED_ROLES.
    tp = tray_pockets()
    assert {r for r, *_ in tp} == {"input", "output", "reject"}, "tray pockets are not feed, retrieved and reject"
    assert len({(c, lv) for _, c, lv, _, _ in tp}) == 1, "the tray pockets are not all in one bin"
    assert all(row == NY - 1 for *_, row in tp), "a tray pocket is not in the front row (the twin's last row)"
    assert sorted(i for *_, i, _ in tp) == list(range(NX)), "the trays do not fill the bin's front row"
    for *_, i, _ in tp:
        cx = POCKET_X[i]
        opening = box(cx - BAY_HALF + 0.01, cx + BAY_HALF - 0.01, -SHELL, 0, FLOOR + 0.01, FACE_TOP)
        assert vol(io, opening) < eps, "a tray opening is not centred on its pocket"
    out["tray_bin"] = {"bin_column": tp[0][1], "level": tp[0][2], "opening_centres_x_mm": POCKET_X}

    # 3. The tray: shut it fits and the head reaches every card; open it clears the bin and the bin below.
    for cx in POCKET_X:
        shut, open_ = Pos(cx, 0, 0) * tray, build_tray(cx, EJECT)
        assert vol(io, shut) < eps, "a shut tray collides with the bin"
        assert vol(io, open_) < eps, "an open tray collides with the bin"
        assert abs(shut.bounding_box().min.Y + SHELL) < 1e-6, "the tray face is not flush with the bin front"
        pile = box(cx - PS.CARD_W / 2, cx + PS.CARD_W / 2, POCKET_Y[0] - PS.CARD_L / 2, POCKET_Y[0] + PS.CARD_L / 2,
                   TRAY_DATUM, TRAY_DATUM + PILE_H)
        for dx in (-(PS.CLEARANCE - 0.05), PS.CLEARANCE - 0.05):   # a settled pile anywhere inside the pocket's clearance
            assert vol(shut, Pos(dx, dx, 0) * pile) < eps and vol(io, Pos(dx, dx, 0) * pile) < eps, "100 cards do not fit the tray"
        head = Pos(cx, POCKET_Y[0], 0) * extrude(Pos(0, 0, TRAY_DATUM) * Rectangle(HEAD_D, HEAD_D), H - TRAY_DATUM)
        assert vol(shut, head) < eps and vol(io, head) < eps, "the pick head cannot reach the bottom card of a shut tray"
        assert open_.bounding_box().min.Z > 0, "an open tray reaches the bin below"
    assert TRAY_DATUM + PILE_H <= WALL_H - PS.LEAD_H, "100 cards on a tray reach into the lead-in"
    assert POCKET_Y[0] + POCKET_L / 2 - EJECT < -SHELL, "an open tray leaves part of the pile inside the bin"
    assert tray.bounding_box().max.Z > WALL_H + 1, "the rear tab is not above the pocket wall"
    droop, engaged = droop_mm()
    assert TRAY_Z0 - droop > 1.0, "an open tray can hang to within 1 mm of the bin below"
    out.update(tray_droop_mm=round(droop, 2), tray_lowest_point_mm=round(TRAY_Z0 - droop, 2), runner_engaged_mm=round(engaged, 2),
               pile_margin_under_lead_in_mm=round(WALL_H - PS.LEAD_H - TRAY_DATUM - PILE_H, 2),
               pile_rear_edge_when_open_mm=round(POCKET_Y[0] + PS.CARD_L / 2 - EJECT, 2),
               tray_datum_above_pocket_floor_mm=round(TRAY_DATUM - FLOOR, 2),
               tray_capture_rear_mm=round(PS.CLEARANCE + TRAY_WALL - 0.8, 2), bay_skin_mm=round(BAY_SKIN, 2),
               wall_between_tunnels_mm=round(2 * BAY_SKIN, 2), side_wall_mm=round(SIDE_T, 2))

    # 4. Every printed piece fits the printer, turned the way it prints.
    for name, piece in PIECES.items():
        size = piece().bounding_box().size
        assert max(size.X, size.Y, size.Z) <= 250.0 + 1e-6, f"{name} is over 250 mm"
        out[f"size_{name}"] = tuple(round(v, 2) for v in (size.X, size.Y, size.Z))
    return out


def _on_plate(shape):
    b = shape.bounding_box()
    return Pos(0, 0, -b.min.Z) * shape


def _flat(shape):
    """Turn a piece modelled standing in the x-z plane so it lies on the plate."""
    return _on_plate(shape.rotate(Axis.X, 90))


PIECES = {
    "bin_shell": lambda: _on_plate(build_shell()),
    "bin_shell_io": lambda: _on_plate(build_shell(io=True)),
    "bin_tray": lambda: _on_plate(build_tray()),
    "bin_back": lambda: _flat(build_back()),
    "bin_lid": lambda: _on_plate(build_lid().rotate(Axis.Y, 180)),   # prints top face down
    "bin_base": lambda: _on_plate(build_base()),
    "bin_key": lambda: _on_plate(build_key()),
    "bin_window": lambda: _on_plate(build_window()),
}


def build():
    verify()      # CI builds this file, so CI runs the assembly checks
    return PIECES["bin_shell"]()


if __name__ == "__main__":
    for key, value in verify().items():
        print(f"{key}: {value}")
