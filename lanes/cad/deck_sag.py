#!/usr/bin/env python3
"""How far the starter bases' deck plates bend toward the cable loop, 1 mm below them (T-0311).

A thin-plate finite element model (rectangular 12-degree-of-freedom Kirchhoff elements, 2 mm deck) with its ribs as beams on it (each rib acting with 20 mm of plate; lever cells and standoffs left out; the straps' grooves are thinner elements): the plate
is held at its three screws and lies on the deck wall's rear edge (y 85), which can push up but not pull down. The same plate
without ribs, clamped along that edge, is the deck as it was printed with its base before T-0311. Sizes come from cad/parts/bin_shell.py.

    python3 lanes/cad/deck_sag.py        # prints the table; exit 1 if the machine's own load uses half the 1 mm
"""
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cad" / "parts"))
import bin_shell as B  # noqa: E402

E, NU = 1500.0, 0.35      # MPa: half of PLA's 3000 short-term, for creep [assumed, as bin_shell.py's sag checks]
STEP = 2.0                # mm element
FLANGE = 20.0             # mm of plate working with a rib [assumed: about a tenth of its length either side]
GAP = B.LOOP_TOP - (B.SHELL + 17.4)       # 0.6 mm: deck underside over the chain, 17.4 mm wide (cad/bought/drag_chain.py, T-0445; was 17.2)
G = 9.81e-3               # N per gram
# What stands on each deck: grams, and the bin x0, x1, y0, y1 it presses on. Masses [assumed]: a Pi 4 with its plugs, the
# valve, the tee with its tube ends, three lever connectors, 2 m of spare
# motor cable (T-0456); the sensor board with its cable.
LOADS = {"pi": [(80.0, 17.5, 102.5, 86.0, 126.0), (10.0, 150.0, 175.0, 95.0, 120.0)],
         "board": [(80.0, 295.0, 335.0, 100.0, 122.0), (20.0, 354.0, 391.0, 98.5, 123.5), (15.0, 233.0, 276.0, 94.0, 118.0),
                   (50.0, 286.0, 400.0, 84.0, 96.0)]}


def element(a, b, t):
    """The stiffness of an a x b plate element from its 12-term polynomial: nodes counter-clockwise, (w, dw/dx, dw/dy) each."""
    powers = [(0, 0), (1, 0), (0, 1), (2, 0), (1, 1), (0, 2), (3, 0), (2, 1), (1, 2), (0, 3), (3, 1), (1, 3)]

    def d(p, q, x, y, m, n):
        c = 1.0
        for k in range(m):
            c *= p - k
        for k in range(n):
            c *= q - k
        return 0.0 if c == 0 else c * x ** (p - m) * y ** (q - n)
    corner = [(0, 0), (a, 0), (a, b), (0, b)]
    C = np.array([[d(p, q, x, y, *o) for p, q in powers] for x, y in corner for o in ((0, 0), (1, 0), (0, 1))])
    D = E * t ** 3 / (12 * (1 - NU ** 2)) * np.array([[1, NU, 0], [NU, 1, 0], [0, 0, (1 - NU) / 2]])
    k = np.zeros((12, 12))
    pts, wts = np.polynomial.legendre.leggauss(4)
    for xi, wx in zip(pts, wts):
        for yi, wy in zip(pts, wts):
            x, y = a * (xi + 1) / 2, b * (yi + 1) / 2
            H = np.array([[d(p, q, x, y, 2, 0) for p, q in powers], [d(p, q, x, y, 0, 2) for p, q in powers],
                          [2 * d(p, q, x, y, 1, 1) for p, q in powers]])
            k += wx * wy * a * b / 4 * H.T @ D @ H
    inv = np.linalg.inv(C)
    return inv.T @ k @ inv


def rib_section():
    """(bending EI, torsion GJ) one rib adds: the rib with FLANGE mm of plate about their common axis, less that plate's own."""
    b, h, t = 2.0, B.DECK_RIB_H, B.DECK_T
    aw, af = b * h, FLANGE * t
    yc = (aw * (t + h / 2) + af * t / 2) / (aw + af)
    i = b * h ** 3 / 12 + aw * (t + h / 2 - yc) ** 2 + FLANGE * t ** 3 / 12 + af * (yc - t / 2) ** 2
    return E * (i - FLANGE * t ** 3 / 12), E / (2 * (1 + NU)) * h * b ** 3 / 3


class Plate:
    def __init__(self, which, ribs=True):
        self.ox = 0.0 if which == "pi" else B.W
        x0, x1 = (v + self.ox for v in B.DECK_X)
        y0 = B.DECK_POST_Y0[which]
        rects = [(x0, x1, B.DECK_WALL_Y[0], B.TROUGH_Y0)] + [(a, b, y0, B.DECK_WALL_Y[0]) for a, b, _, _ in B.DECK_POSTS[which]]
        if which == "pi":
            rects.append(B.PI_SHELF)
        self.screws = [(x, y) for _, _, x, y in B.DECK_POSTS[which]]
        self.x0, self.y0 = x0, y0 - 1.0                              # so that y 85 is on the grid (posts start on an even y)
        nx, ny = round((x1 - x0) / STEP), int(np.ceil((B.TROUGH_Y0 - self.y0) / STEP))
        self.node = lambda i, j: j * (nx + 1) + i
        cells = []
        for j in range(ny):
            for i in range(nx):
                cx, cy = x0 + (i + 0.5) * STEP, self.y0 + (j + 0.5) * STEP
                if any(a < cx < b and c < cy < d for a, b, c, d in rects):
                    cells.append((i, j))
        k, thin = element(STEP, STEP, B.DECK_T), element(STEP, STEP, B.DECK_T - max(B.STRAP_GROOVE[1], B.NUT_POCKET[3]))
        grooves = []                                                 # the straps' grooves in the board deck's underside (T-0412)
        for (sx0, sx1), sy in B.STRAPS[1:] if which == "board" and ribs else ():
            y1 = sum(sy) / 2 + B.STRAP_SLOT[1] / 2
            grooves.append((sx0 - B.STRAP_SLOT[2], sx1 + B.STRAP_SLOT[2], y1 - B.STRAP_GROOVE[0], y1))
        if which == "board" and ribs:
            grooves += B.nut_pockets()                               # under the valve's fittings (T-0562), taken as deep as the grooves
        rows, cols, vals = [], [], []
        for i, j in cells:
            n = [self.node(i, j), self.node(i + 1, j), self.node(i + 1, j + 1), self.node(i, j + 1)]
            dof = [3 * v + o for v in n for o in range(3)]
            rows += np.repeat(dof, 12).tolist()
            cols += dof * 12
            cx, cy = x0 + (i + 0.5) * STEP, self.y0 + (j + 0.5) * STEP
            vals += (thin if any(a < cx < b and c < cy < d for a, b, c, d in grooves) else k).ravel().tolist()
        ei, gj = rib_section()
        ell = STEP
        beam = ei / ell ** 3 * np.array([[12, 6 * ell, -12, 6 * ell], [6 * ell, 4 * ell ** 2, -6 * ell, 2 * ell ** 2],
                                         [-12, -6 * ell, 12, -6 * ell], [6 * ell, 2 * ell ** 2, -6 * ell, 4 * ell ** 2]])
        for xa, xb, ya, yb in B.DECK_RIBS[which] if ribs else ():
            along_x = xb - xa > yb - ya
            i0, i1 = (round((v - x0) / STEP) for v in ((xa, xb) if along_x else ((xa + xb) / 2,) * 2))
            j0, j1 = (round((v - self.y0) / STEP) for v in (((ya + yb) / 2,) * 2 if along_x else (ya, yb)))
            line = [self.node(i, j) for j in range(j0, j1 + 1) for i in range(i0, i1 + 1)]
            bend, twist = (1, 2) if along_x else (2, 1)
            for m, n in zip(line, line[1:]):
                for dof, k2 in (([3 * m, 3 * m + bend, 3 * n, 3 * n + bend], beam),
                                ([3 * m + twist, 3 * n + twist], gj / ell * np.array([[1, -1], [-1, 1]]))):
                    rows += np.repeat(dof, len(dof)).tolist()
                    cols += dof * len(dof)
                    vals += k2.ravel().tolist()
        self.used = sorted({v for i, j in cells for v in (self.node(i, j), self.node(i + 1, j), self.node(i + 1, j + 1), self.node(i, j + 1))})
        self.n = 3 * (nx + 1) * (ny + 1)
        self.K = coo_matrix((vals, (rows, cols)), shape=(self.n, self.n)).tocsr()
        self.xy = {v: (x0 + (v % (nx + 1)) * STEP, self.y0 + (v // (nx + 1)) * STEP) for v in self.used}

    def solve(self, loads, clamped=False):
        """The lowest point's drop (mm) and the greatest pull on a screw (N), under [(newtons, x0, x1, y0, y1), ...]."""
        f = np.zeros(self.n)
        for force, xa, xb, ya, yb in loads:
            on = [v for v, (x, y) in self.xy.items() if xa - 1.01 <= x <= xb + 1.01 and ya - 1.01 <= y <= yb + 1.01]
            for v in on:
                f[3 * v] -= force / len(on)
        rest = [v for v, (x, y) in self.xy.items() if abs(y - B.DECK_WALL_Y[1]) < 0.01]
        held = [min(self.xy, key=lambda v: (self.xy[v][0] - x) ** 2 + (self.xy[v][1] - y) ** 2) for x, y in self.screws]
        for _ in range(40):
            fixed = {3 * v for v in rest + held}
            if clamped:
                fixed |= {3 * v + o for v in rest for o in (1, 2)}
            free = np.array([3 * v + o for v in self.used for o in range(3) if 3 * v + o not in fixed])
            u = np.zeros(self.n)
            u[free] = spsolve(self.K[free][:, free], f[free])
            react = self.K @ u - f
            lifted = [] if clamped else [v for v in rest if react[3 * v] < -1e-6]
            if not lifted:
                break
            rest = [v for v in rest if v not in lifted]
        behind = [u[3 * v] for v, (x, y) in self.xy.items() if y >= B.DECK_WALL_Y[1]]
        return -min(behind), max(-react[3 * v] for v in held)


def main():
    bad = False
    print(f"gap to the chain {GAP:g} mm; E {E:g} MPa; drop in mm, screwed plate / clamped edge (as before T-0311)")
    for which in ("pi", "board"):
        p, old = Plate(which), Plate(which, ribs=False)
        own = [(g * G, *r) for g, *r in LOADS[which]]
        drop, pull = p.solve(own)
        print(f"{which}: its own load {sum(l[0] for l in own):.2f} N: {drop:.2f} / {old.solve(own, True)[0]:.2f}; screw pull {pull:.1f} N")
        bad |= drop > GAP / 2
        x0, x1 = (v + p.ox for v in B.DECK_X)
        worst = max((p.solve([(1.0, x - 5, x + 5, 118.0, B.TROUGH_Y0)]) + (x,) for x in np.arange(x0 + 5, x1, 11)))
        same = old.solve([(1.0, worst[2] - 5, worst[2] + 5, 118.0, B.TROUGH_Y0)], True)[0]
        print(f"{which}: 1 N on its rear edge at the worst place (bin x {worst[2]:.0f}): {worst[0]:.2f} / {same:.2f}; screw pull {worst[1]:.1f} N; "
              f"it touches the chain at {(GAP - drop) / worst[0]:.1f} N")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
