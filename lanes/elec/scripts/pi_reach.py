#!/usr/bin/env python3
"""Where can the Raspberry Pi sit so that both of its flat cables reach? (T-0142; camera cable along its drawn route, T-0272)

The Pi 4 drives two short flat cables: the camera's (CSI) to the photo station, and the Touch Display 2's (DSI)
to the screen on the front of the lift tower (ADR-0025). This sweeps the Pi's centre over the base, at the four
quarter turns of the board, and reports the region where both cables reach, for each display cable length.

The camera's cable is measured along its route, not a straight line (T-0272): inside bin00 it is cad's drawn route
(`cad/parts/photo_station.py` `cable_route()`, socket edge to the floor's underside at `CAM_SLOT`, T-0274); below the
floor cad draws it for the Pi's drawn place only (`_camera_cable.py`, T-0274: `--test` holds this script to it), so for
any other place it is modelled as the taut way the flat cable must go: straight down, forward along y,
across along x, down into the Pi's socket (the three legs at right angles, because a flat cable turns in its own
plane only by a crease fold), times a slack factor.

Everything is in cad's wall frame (demo/cad_positions.json: front face Y -3, tower X -120..0, base Z -70..0; bin00's
frame is the wall frame). Every input below is [assumed] unless its comment says otherwise; ladder rung 3: the routing
factors and the screen's height are swept, and the answer is what works across the sweep.

    python3 lanes/elec/scripts/pi_reach.py           print the working
    python3 lanes/elec/scripts/pi_reach.py --test    exit 1 unless the drawn Pi's camera cable reaches with its slack
                                                     (needs build123d for cad's route: pip install -r cad/requirements.txt)
"""
import ast
import itertools
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BIN_SHELL = ROOT / "cad" / "parts" / "bin_shell.py"
sys.path.insert(0, str(ROOT / "simulation" / "twin"))
import params as P  # noqa: E402  base height (ADR-0015)


def cad_value(name, path=BIN_SHELL):
    """A literal constant from a cad part's source, read without build123d (as cable_runs.py, T-0243). ADR-0021 rule 4:
    a part's position is stated once, in cad; this script reads it there instead of copying it."""
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            return ast.literal_eval(node.value)
    raise KeyError(f"{name} is not a literal constant in {path}")


# Pi 4 board 85 x 56 mm lying flat in base 1. Cables leave from the top of its sockets: T-0089 puts the Pi's top
# face at z -28 on its shelf (ICD-02 section 7) [derived from assumed]. (T-0142 used z -46.5, the concept place.)
BOARD = (85.0, 56.0)              # [verified: Pi 4 mechanical drawing, below] "85", "56"
PI_Z = -28.0                      # the board's top face (lanes/mech/base_layout.py sets and prints it); the cables leave
                                  # lower, at SOCKET_Z below
# Socket centres from the board's corner at the SD-card end, HDMI edge = y 0 [verified: Raspberry Pi 4 mechanical
# drawing RP-008343-DS-1 (https://pip-assets.raspberrypi.com/categories/545-raspberry-pi-4-model-b/documents/
# RP-008343-DS-1-raspberry-pi-4-mechanical-drawing.pdf, sha256 a5c88057...), rendered in CI by
# .github/workflows/elec-board.yml and read 2026-12-06 (T-0159)]:
#   DSI: "4" from the SD-card edge; "24.5" above the lower holes' line, which is "3.5" up: y 28.0. Socket "Z=5.5".
#   CSI: "7" right of the second micro-HDMI (3.5 + 7.7 + 14.8 + 13.5 = 39.5): x 46.5; "11.5" up. Socket "Z=5.5".
#   Holes: "58" x "49", "3.5" in from the SD-card edge and the HDMI edge; corner radius 3.0 mm.
DSI_ON_BOARD = (4.0, 28.0)        # was (3.5, 28.0) [assumed]
CSI_ON_BOARD = (46.5, 11.5)       # was (45.0, 11.5) [assumed]
# Where a flat cable leaves a socket (T-0272; was PI_Z, the board's top face, 10 mm too high): the Pi stands on 3 mm (T-0412)
# standoffs on the deck (cad: DECK_TOP, PI_STANDOFF), so its underside is at z -44; PCB 1.5 mm [assumed: the drawing
# gives no thickness]; both sockets "Z=5.5" above the board [verified: RP-008343, as above].
PCB_T = 1.5
SOCKET_H = 5.5
SOCKET_Z = cad_value("DECK_TOP") - P.ENCLOSURE_BASE_MM + cad_value("PI_STANDOFF")[1] + PCB_T + SOCKET_H   # -37.0 [derived]
# The Pi's place, read from cad's seat (T-0272; was copied from T-0089): PI_HOLES are the Pi 4's 58 x 49 pattern,
# 3.5 mm in from the SD-card end (low x, rotation 0) and from each long edge [verified: RP-008343, T-0159].
_HX = sorted({x for x, _ in cad_value("PI_HOLES")})
_HY = sorted({y for _, y in cad_value("PI_HOLES")})
PI_AT = (_HX[0] - 3.5 + BOARD[0] / 2, (_HY[0] + _HY[-1]) / 2)    # (60, 98), rotation 0 [derived from cad]

# Display FFC socket on the back of the panel: panel centred on the tower front (X -60), its back about 2 mm in
# front of the face (frame proud 18 mm, panel 16 mm deep) [assumed]; socket height swept. T-0144 (in review when
# T-0159 ran) draws the socket at (-60, -18, 70) and the whole route: 386 mm (T-0197; 377 then), longer than any routing factor here
# gives, because it must go round the well inside the tower. The 457 mm cable still reaches.
DISPLAY_X, DISPLAY_Y = -60.0, -5.0
DISPLAY_Z = (50.0, 85.0, 120.0)

# The camera's cable (T-0272). ICD-02 section 3 said "at most 150 mm", ADR-0013's "shorter of the two published stock
# lengths"; the camera drawn and bought is the Camera Module 3 (S-002), whose standard cable is 200 mm
# [verified: RP-008146-DS-1, https://pip-assets.raspberrypi.com/categories/786-raspberry-pi-camera-module-3/documents/
# RP-008146-DS-1-standard-camera-cable-200mm-reference-drawing.pdf, 2026-12-11, T-0217]. ICD-02 sections 3 and 5 now
# allow 190 mm of route: the 200 mm cable less 10 mm kept slack to plug both ends in [assumed].
CSI_CABLE = 200.0
CSI_SLACK = 10.0
CSI_LIMIT = CSI_CABLE - CSI_SLACK
CSI_INSERT = 4.0                # mm of cable inside each socket, both ends [assumed: the stiffened end, about 4 mm]
CSI_FOLDS = 16.0                # two 45-degree crease folds, one beside the camera and one over the Pi, 8 mm each
                                # [assumed, as T-0269]; a crease adds no centre-line length in theory, so this is slack
UNDER_FACTORS = (1.0, 1.1, 1.2)  # the undrawn run below the floor: taut, sagging, a loop to plug it [assumed]
BEND_R_MIN = 4.0                # mm: no maker's figure for the camera cable was found. Molex Premo-Flex (a 1 mm pitch FFC)
                                # qualifies "folded manually at +180 deg over a 4.00mm (.157") radius, min. 20 cycles"
                                # [verified: https://www.digikey.at/en/htmldatasheets/production/1640662/0/0/1/0982660435,
                                # 2026-12-13]; that it holds for RP-008146 is [assumed] until B-001 (T-0274 owns the route)
DSI_LENGTHS = (150.0, 200.0, 300.0, 457.0, 500.0)
END_ALLOWANCE = 10.0            # per end: the bend out of each socket
ROUTE_FACTORS = (1.15, 1.3, 1.45)  # routed length / straight line: folds, walls, the slot in the tower front

# Where the Pi may stand at all: in base 1, not the tower base (x < 0 is the tower's base, which holds the jack, the
# X home channel and the track motor's sweep; ICD-02 section 7, T-0089). Base 1's left inner wall is at x 3; the
# board turned with its long side along y is 56 mm across, so its centre cannot come nearer than 3 + 28 = 31 mm,
# X >= 31 [derived] (T-0159: T-0142 used this limit without stating it). T-0179: it was rounded down to 30, the
# wrong way for a limit; it is 31 now, so the first grid point that counts is 32.5.
X_MIN = 31.0

XS = [x * 2.5 for x in range(-46, 85)]    # -115 .. 210
YS = [y * 2.5 for y in range(10, 89)]     # 25 .. 220


def connector(centre, rot, local):
    """World XY of a connector for a board centred at `centre`, turned `rot` quarter turns about Z."""
    lx, ly = local[0] - BOARD[0] / 2, local[1] - BOARD[1] / 2
    c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][rot]
    return centre[0] + c * lx - s * ly, centre[1] + s * lx + c * ly


def routed(a, b, k):
    return k * math.dist(a, b) + 2 * END_ALLOWANCE


_BAY = None


def bay_run():
    """(length, foot): cad's drawn route inside bin00, from the camera's socket edge to the floor's underside at
    CAM_SLOT, and that last point. Read from cad when build123d is there; else the figures T-0274 recorded (60.113 mm,
    (56.5, 116.5, 0)), which `--test` holds to cad's whenever it can."""
    global _BAY
    if _BAY is None:
        try:
            sys.path.insert(0, str(ROOT / "cad" / "parts"))
            import bin_shell as B
            import photo_station as PH
            pts = PH.cable_route(*B.bay_1(), B.CAM_SLOT)
            _BAY = (sum(math.dist(a, b) for a, b in zip(pts, pts[1:])), pts[-1], pts, True)
        except ImportError:
            _BAY = (60.113, (56.5, 116.5, 0.0), None, False)
    return _BAY


def under_run(foot, sock):
    """The undrawn run from the floor's underside to the Pi's socket: down, along y, along x, down (right angles)."""
    return abs(foot[2] - sock[2]) + abs(foot[1] - sock[1]) + abs(foot[0] - sock[0])


def camera_cable(sock, f):
    """Length of camera cable used, Pi socket `sock` (x, y, z), slack factor `f` on the run below the floor."""
    bay, foot = bay_run()[:2]
    return 2 * CSI_INSERT + bay + CSI_FOLDS + f * under_run(foot, sock)


def fits(cx, cy, rot, dsi_len, k, dz):
    """Both cables reach: the camera's at its worst slack factor (k is the screen cable's routing factor)."""
    dsi = (*connector((cx, cy), rot, DSI_ON_BOARD), SOCKET_Z)
    csi = (*connector((cx, cy), rot, CSI_ON_BOARD), SOCKET_Z)
    return (camera_cable(csi, max(UNDER_FACTORS)) <= CSI_LIMIT
            and routed(dsi, (DISPLAY_X, DISPLAY_Y, dz), k) <= dsi_len)


def region(dsi_len, k, dz):
    pts = [(x, y) for x, y in itertools.product(XS, YS) if any(fits(x, y, r, dsi_len, k, dz) for r in range(4))]
    if not pts:
        return None
    return (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts), len(pts))


def works_everywhere(x, y, dsi_len):
    """True if, for at least one quarter turn of the board, both cables reach at every routing factor and every height
    of the screen's socket. (One turn is enough: the board is placed once; T-0142's "any quarter turn" was wrong.)"""
    return any(all(fits(x, y, r, dsi_len, k, dz) for k in ROUTE_FACTORS for dz in DISPLAY_Z) for r in range(4))


def camera_report(out=print):
    """The camera cable at the Pi's drawn place, piece by piece. Returns the lengths at each slack factor."""
    bay, foot, pts, from_cad = bay_run()
    sock = (*connector(PI_AT, 0, CSI_ON_BOARD), SOCKET_Z)
    legs = (abs(foot[2] - sock[2]), abs(foot[1] - sock[1]), abs(foot[0] - sock[0]))
    out(f"Camera cable (S-002's {CSI_CABLE:.0f} mm, {CSI_SLACK:.0f} mm kept slack: route at most {CSI_LIMIT:.0f} mm)")
    out(f"  in bin00, as drawn ({'cad photo_station.cable_route()' if from_cad else 'figures recorded by T-0274; build123d absent'}): "
        f"{bay:.2f} mm, socket edge to the floor's underside at {tuple(round(v, 2) for v in foot)}")
    if pts:
        out("    " + " -> ".join(f"({x:.2f}, {y:.2f}, {z:.2f})" for x, y, z in pts))
    out(f"  Pi from cad's PI_HOLES: centre {PI_AT}, rotation 0; camera socket at ({sock[0]:.1f}, {sock[1]:.1f}), "
        f"cable leaves at z {sock[2]:.1f}")
    out(f"  below the floor, at right angles: down {legs[0]:.1f} + forward {legs[1]:.1f} + across {legs[2]:.1f} = {sum(legs):.1f} mm")
    out(f"  plus {2 * CSI_INSERT:.0f} mm in the two sockets and {CSI_FOLDS:.0f} mm for two crease folds")
    res = {}
    for f in UNDER_FACTORS:
        L = camera_cable(sock, f)
        res[f] = L
        out(f"  slack factor {f:.2f} below the floor: {L:6.1f} mm used; {CSI_CABLE - L:5.1f} mm of the {CSI_CABLE:.0f} mm cable "
            f"spare; {'within' if L <= CSI_LIMIT else 'OVER'} the {CSI_LIMIT:.0f} mm limit; the old 150 mm limit: "
            f"{'met' if L <= 150 else 'not met'}")
    # T-0269's review figure, re-derived its way (bay run + 16 mm + factor x straight line to the top face) for comparison
    old = [bay + 16.0 + k * math.dist(foot, (sock[0], sock[1], PI_Z)) for k in (1.15, 1.3, 1.45)]
    out("  for comparison, T-0269's way (straight line to the board's top face z -28, no socket ends): "
        + " / ".join(f"{v:.1f}" for v in old) + " mm at 1.15 / 1.30 / 1.45")
    reach = (CSI_LIMIT - 2 * CSI_INSERT - bay - CSI_FOLDS) / max(UNDER_FACTORS)
    out(f"  so the Pi's camera socket may be at most {reach:.1f} mm from the slot's foot by the right-angle route "
        f"({reach - legs[0]:.1f} mm of it in plan, dx + dy, at z {SOCKET_Z:.1f}); drawn: {legs[1] + legs[2]:.1f}")
    return res


def main():
    drawn = PI_AT
    camera_report()
    print()
    print("Pi centre region (X min..max, Y min..max) where both cables reach; '-' = nowhere")
    print(f"camera route limit {CSI_LIMIT:.0f} mm at slack factor {max(UNDER_FACTORS)}; drawn Pi centre {drawn}")
    for dsi_len in DSI_LENGTHS:
        for k in ROUTE_FACTORS:
            row = []
            for dz in DISPLAY_Z:
                r = region(dsi_len, k, dz)
                ok = any(fits(*drawn, rot, dsi_len, k, dz) for rot in range(4))
                row.append("-" if r is None else
                           f"X {r[0]:.0f}..{r[1]:.0f} Y {r[2]:.0f}..{r[3]:.0f}{' drawn ok' if ok else ''}")
            print(f"DSI {dsi_len:3.0f} mm  k {k:.2f} | " + " | ".join(f"Z{dz:.0f}: {c}" for dz, c in zip(DISPLAY_Z, row)))
    for dsi_len in (300.0, 457.0):
        pts = [(x, y) for x, y in itertools.product(XS, YS) if x >= X_MIN and works_everywhere(x, y, dsi_len)]
        span = (f"X {min(p[0] for p in pts):.1f}..{max(p[0] for p in pts):.1f}, Y {min(p[1] for p in pts):.1f}.."
                f"{max(p[1] for p in pts):.1f}") if pts else "nowhere"
        print(f"DSI {dsi_len:.0f} mm, every k and Z, X >= {X_MIN:.0f}: {len(pts)} grid points, bounds {span}")
    ok = all(fits(*drawn, 0, 457.0, k, dz) for k in ROUTE_FACTORS for dz in DISPLAY_Z)
    print(f"the drawn place {drawn}, rotation 0, 457 mm: {'works in every case' if ok else 'fails a case'}")


def test():
    """CI: cad's route is read (not the recorded figures), they agree, and the drawn Pi's camera cable reaches."""
    bay, foot, pts, from_cad = bay_run()
    if not from_cad:
        print("pi_reach --test needs build123d to read cad's route: pip install -r cad/requirements.txt")
        return 2
    assert abs(bay - 60.113) < 0.01 and math.dist(foot, (56.5, 116.5, 0.0)) < 0.01, \
        f"cad's camera route changed ({bay:.3f} mm to {foot}): update the recorded figures and ICD-02 sections 5 and 7"
    res = camera_report(out=lambda *_: None)
    assert max(res.values()) <= CSI_LIMIT, f"camera cable {max(res.values()):.1f} mm over {CSI_LIMIT:.0f} at the drawn Pi"
    import bin_shell as B
    import _camera_cable as CC
    drawn = CC.length(*B.bay_1(), B.CAM_SLOT)                       # the body cad draws, socket to socket (T-0274)
    assert drawn <= min(res.values()) and CC.BEND_R >= BEND_R_MIN, f"cad draws {drawn:.1f} mm, this model says {min(res.values()):.1f}"
    assert all(fits(*PI_AT, 0, 457.0, k, dz) for k in ROUTE_FACTORS for dz in DISPLAY_Z), "a cable fails at the drawn Pi"
    print(f"pi_reach: camera cable {min(res.values()):.1f} to {max(res.values()):.1f} mm of {CSI_CABLE:.0f} "
          f"({drawn:.1f} as cad draws it), limit {CSI_LIMIT:.0f}; the screen's 457 mm reaches: ok")
    return 0


if __name__ == "__main__":
    sys.exit(test() if "--test" in sys.argv[1:] else main())
