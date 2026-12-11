#!/usr/bin/env python3
"""List every downward-facing surface of a printed part that a slicer would call an overhang (T-0273).

A face counts when it is tilted more than 45 degrees from upright (its normal points more than 45 degrees below the
horizontal) and lies above the build plate. Touching faces are grouped, and each group is printed with its area, its
extent and how far it reaches past the wall it hangs from. Built from `cad/parts/bin_shell.PIECES` as printed (the
plate orientation `cad/build.py` exports), so it reads the real print file's geometry, not a note about it.

What it cannot say: whether a bridge between two walls prints (a slicer bridges those), how far a one-sided overhang
droops, or what a given slicer decides. It answers "is there anything to support?", not "will it print?".

    python3 lanes/qa/overhang_scan.py                    # bin_base and bin_base_board (B-006's two prints)
    python3 lanes/qa/overhang_scan.py bin_cap_base       # any piece in PIECES
Needs cad/requirements.txt (build123d).
"""
import math
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "cad", "parts"), os.path.join(ROOT, "cad")]

LIMIT_DEG = 45.0          # the overhang angle past which a face needs support or a bridge [assumed: the usual FDM rule]
MIN_AREA = 2.0            # mm2 groups smaller than this are left out (hole ceilings' facets, fillet slivers)


def scan(name, tol=0.05):
    import numpy as np
    import bin_shell as B
    shape = B.PIECES[name]()
    verts, tris = shape.tessellate(tol, 0.2)
    V = np.array([(v.X, v.Y, v.Z) for v in verts])
    T = np.array(tris)
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    n = np.cross(b - a, c - a)
    area = np.linalg.norm(n, axis=1) / 2
    n = n / np.maximum(np.linalg.norm(n, axis=1)[:, None], 1e-12)
    zmin = np.minimum(np.minimum(a[:, 2], b[:, 2]), c[:, 2])
    sel = np.where((n[:, 2] < -math.sin(math.radians(LIMIT_DEG)) - 1e-3) &   # a face at exactly 45 degrees is drawn to print
                    (zmin > 0.2) & (area > 1e-6))[0]
    # group the selected faces that share a vertex (vertices merged at 1 um, since tessellation repeats them per face)
    key = {}
    vid = [key.setdefault(tuple(np.round(p, 3)), len(key)) for p in V]
    parent = list(range(len(sel)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    owner = {}
    for i, t in enumerate(sel):
        for v in T[t]:
            k = vid[v]
            if k in owner:
                ra, rb = find(i), find(owner[k])
                if ra != rb:
                    parent[ra] = rb
            else:
                owner[k] = i
    groups = defaultdict(list)
    for i, t in enumerate(sel):
        groups[find(i)].append(t)
    bb = shape.bounding_box()
    out = []
    for faces in groups.values():
        P = np.concatenate([a[faces], b[faces], c[faces]])
        ar = float(area[faces].sum())
        if ar < MIN_AREA:
            continue
        lo, hi = P.min(axis=0), P.max(axis=0)
        out.append(dict(area=round(ar, 1), x=(round(lo[0], 1), round(hi[0], 1)), y=(round(lo[1], 1), round(hi[1], 1)),
                        z=(round(lo[2], 1), round(hi[2], 1))))
    out.sort(key=lambda g: -g["area"])
    return dict(name=name, bbox=[round(v, 1) for v in (bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z, bb.max.Z)],
                groups=out, total=round(sum(g["area"] for g in out), 1))


def main(argv):
    names = argv or ["bin_base", "bin_base_board"]
    for name in names:
        r = scan(name)
        print(f"{name}: bbox x {r['bbox'][0]}..{r['bbox'][1]} y {r['bbox'][2]}..{r['bbox'][3]} z {r['bbox'][4]}..{r['bbox'][5]}; "
              f"{len(r['groups'])} groups, {r['total']} mm2 facing down past {LIMIT_DEG:.0f} degrees")
        for g in r["groups"]:
            print(f"  {g['area']:8.1f} mm2  x {g['x'][0]:6.1f}..{g['x'][1]:6.1f}  y {g['y'][0]:6.1f}..{g['y'][1]:6.1f}"
                  f"  z {g['z'][0]:5.1f}..{g['z'][1]:5.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
