#!/usr/bin/env python3
"""Where can the Raspberry Pi sit so that both of its flat cables reach? (T-0142)

The Pi 4 drives two short flat cables: the camera's (CSI) to the photo station, and the Touch Display 2's (DSI)
to the screen on the front of the lift tower (ADR-0025). This sweeps the Pi's centre over the base, at the four
quarter turns of the board, and reports the region where both cables reach, for each display cable length.

Everything is in cad's wall frame (demo/cad_positions.json: front face Y -3, tower X -120..0, base Z -70..0).
Every input below is [assumed] unless its comment says otherwise; ladder rung 3: the routing factor and the
screen's height are swept, and the answer is the region that works across the sweep.

    python3 lanes/elec/scripts/pi_reach.py
"""
import itertools
import math

# Pi 4 board 85 x 56 mm lying flat in base 1. Cables leave from the top of its sockets: T-0089 puts the Pi's top
# face at z -28 on its shelf (ICD-02 section 7) [derived from assumed]. (T-0142 used z -46.5, the concept place.)
BOARD = (85.0, 56.0)              # [verified: Pi 4 mechanical drawing, below] "85", "56"
PI_Z = -28.0
# Socket centres from the board's corner at the SD-card end, HDMI edge = y 0 [verified: Raspberry Pi 4 mechanical
# drawing RP-008343-DS-1 (https://pip-assets.raspberrypi.com/categories/545-raspberry-pi-4-model-b/documents/
# RP-008343-DS-1-raspberry-pi-4-mechanical-drawing.pdf, sha256 a5c88057...), rendered in CI by
# .github/workflows/elec-board.yml and read 2026-12-06 (T-0159)]:
#   DSI: "4" from the SD-card edge; "24.5" above the lower holes' line, which is "3.5" up: y 28.0. Socket "Z=5.5".
#   CSI: "7" right of the second micro-HDMI (3.5 + 7.7 + 14.8 + 13.5 = 39.5): x 46.5; "11.5" up. Socket "Z=5.5".
#   Holes: "58" x "49", "3.5" in from the SD-card edge and the HDMI edge; corner radius 3.0 mm.
DSI_ON_BOARD = (4.0, 28.0)        # was (3.5, 28.0) [assumed]
CSI_ON_BOARD = (46.5, 11.5)       # was (45.0, 11.5) [assumed]

CAMERA = (36.0, 145.5, 24.25)   # demo/components.json "camera" (concept; T-0088 places the station)
# Display FFC socket on the back of the panel: panel centred on the tower front (X -60), its back about 2 mm in
# front of the face (frame proud 18 mm, panel 16 mm deep) [assumed]; socket height swept. T-0144 (in review when
# T-0159 ran) draws the socket at (-60, -18, 70) and the whole route: 377 mm, longer than any routing factor here
# gives, because it must go round the well inside the tower. The 457 mm cable still reaches; the box below is the
# camera's.
DISPLAY_X, DISPLAY_Y = -60.0, -5.0
DISPLAY_Z = (50.0, 85.0, 120.0)

CSI_LIMIT = 150.0               # ICD-02 section 3: camera cable path at most 150 mm
DSI_LENGTHS = (150.0, 200.0, 300.0, 457.0, 500.0)
END_ALLOWANCE = 10.0            # per end: the bend out of each socket
ROUTE_FACTORS = (1.15, 1.3, 1.45)  # routed length / straight line: folds, walls, the slot in the tower front

# Where the Pi may stand at all: in base 1, not the tower base (x < 0 is the tower's base, which holds the jack, the
# X home channel and the track motor's sweep; ICD-02 section 7, T-0089). Base 1's left inner wall is at x 3; the
# board turned with its long side along y is 56 mm across, so its centre cannot come nearer than 3 + 28 = 31 mm,
# X >= 31 [derived] (T-0159: T-0142 used this limit without stating it). T-0179: it was rounded down to 30, the
# wrong way for a limit; it is 31 now, so the first grid point that counts is 32.5.
X_MIN = 31.0
BOX = (31.0, 80.0, 95.0, 190.0)   # ICD-02 section 5's box (T-0142; X min 31 by T-0179): X min, X max, Y min, Y max

XS = [x * 2.5 for x in range(-46, 85)]    # -115 .. 210
YS = [y * 2.5 for y in range(10, 89)]     # 25 .. 220


def connector(centre, rot, local):
    """World XY of a connector for a board centred at `centre`, turned `rot` quarter turns about Z."""
    lx, ly = local[0] - BOARD[0] / 2, local[1] - BOARD[1] / 2
    c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][rot]
    return centre[0] + c * lx - s * ly, centre[1] + s * lx + c * ly


def routed(a, b, k):
    return k * math.dist(a, b) + 2 * END_ALLOWANCE


def fits(cx, cy, rot, dsi_len, k, dz):
    dsi = (*connector((cx, cy), rot, DSI_ON_BOARD), PI_Z)
    csi = (*connector((cx, cy), rot, CSI_ON_BOARD), PI_Z)
    return (routed(csi, CAMERA, k) <= CSI_LIMIT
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


def main():
    drawn = (36.0, 72.0)
    print("Pi centre region (X min..max, Y min..max) where both cables reach; '-' = nowhere")
    print(f"camera path limit {CSI_LIMIT:.0f} mm; drawn Pi centre {drawn}")
    for dsi_len in DSI_LENGTHS:
        for k in ROUTE_FACTORS:
            row = []
            for dz in DISPLAY_Z:
                r = region(dsi_len, k, dz)
                ok = any(fits(*drawn, rot, dsi_len, k, dz) for rot in range(4))
                row.append("-" if r is None else
                           f"X {r[0]:.0f}..{r[1]:.0f} Y {r[2]:.0f}..{r[3]:.0f}{' drawn ok' if ok else ''}")
            print(f"DSI {dsi_len:3.0f} mm  k {k:.2f} | " + " | ".join(f"Z{dz:.0f}: {c}" for dz, c in zip(DISPLAY_Z, row)))
    # The box ICD-02 states, checked point by point on the grid, with X >= X_MIN
    for dsi_len in (300.0, 457.0):
        pts = [(x, y) for x, y in itertools.product(XS, YS) if x >= X_MIN and works_everywhere(x, y, dsi_len)]
        inside = [(x, y) for x, y in itertools.product(XS, YS) if BOX[0] <= x <= BOX[1] and BOX[2] <= y <= BOX[3]]
        bad = [p for p in inside if p not in set(pts)]
        span = (f"X {min(p[0] for p in pts):.0f}..{max(p[0] for p in pts):.1f}, Y {min(p[1] for p in pts):.0f}.."
                f"{max(p[1] for p in pts):.0f}") if pts else "nowhere"
        print(f"DSI {dsi_len:.0f} mm, every k and Z, X >= {X_MIN:.0f}: {len(pts)} grid points, bounds {span}; "
              f"ICD-02 box X {BOX[0]:.0f}..{BOX[1]:.0f} Y {BOX[2]:.0f}..{BOX[3]:.0f}: "
              f"{'all ' + str(len(inside)) + ' points work' if not bad else str(len(bad)) + ' of ' + str(len(inside)) + ' points fail'}")
    for place in ((60.0, 98.0),):                       # T-0089's place for the Pi, rotation 0
        ok = all(fits(*place, 0, 457.0, k, dz) for k in ROUTE_FACTORS for dz in DISPLAY_Z)
        print(f"T-0089's place {place}, rotation 0, 457 mm: {'works in every case' if ok else 'fails a case'}")
    # camera alone: where does the 150 mm camera path allow the Pi at all (nominal k)?
    cam = [(x, y) for x, y in itertools.product(XS, YS)
           if any(routed((*connector((x, y), r, CSI_ON_BOARD), PI_Z), CAMERA, 1.3) <= CSI_LIMIT for r in range(4))]
    print(f"camera alone, k 1.30: X {min(p[0] for p in cam):.0f}..{max(p[0] for p in cam):.0f} "
          f"Y {min(p[1] for p in cam):.0f}..{max(p[1] for p in cam):.0f}")


if __name__ == "__main__":
    main()
