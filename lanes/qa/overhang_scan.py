#!/usr/bin/env python3
"""Find what a printed part leaves hanging in the air, and write the supports table (T-0273, T-0278).

Every part in `cad/manifest.lock.json` is read in its print orientation (Z up, on the plate: `build()` in `cad/parts`,
the file `cad/build.py` exports). A face counts as an overhang when it is tilted more than 45 degrees from upright and
lies above the plate. Touching faces are grouped. Each group is then sampled on a grid, and every sample gets:

* its bridge: the shortest straight line through it, along x, y or a diagonal, that has printed plastic under both ends;
* its reach: the distance to the nearest plastic it can start from.

A sample prints without support when its bridge is within BRIDGE_MM or its reach within REACH_MM. A group with more than
MIN_AREA of samples that pass neither needs support.

What it cannot say: whether a print succeeds. It is geometry read from the solid; the limits are assumptions a bench
print has to settle, and no slicer runs here.

    python3 lanes/qa/overhang_scan.py                    # list the groups of bin_base and bin_base_board (B-006's prints)
    python3 lanes/qa/overhang_scan.py bin_cap_base       # any part in the manifest
    python3 lanes/qa/overhang_scan.py --write            # rewrite lanes/qa/supports.md for every part
    python3 lanes/qa/overhang_scan.py --check            # fail if supports.md is not what the parts give
    python3 lanes/qa/overhang_scan.py --test             # known shapes: bridge, shelf, slope, arch, floating start
Add `--stl cad/out` to read the files `cad/build.py` has just written (seconds) in place of building each part.
Needs numpy; without `--stl` also cad/requirements.txt (build123d).
"""
import argparse
import json
import math
import os
import sys
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TABLE = os.path.join(HERE, "supports.md")

LIMIT_DEG = 45.0          # the overhang angle past which a face needs support or a bridge [assumed: the usual FDM rule]
MIN_AREA = 2.0            # mm2 smaller groups, and smaller unsupported patches, are left out (facets, fillet slivers)
BRIDGE_MM = 60.5          # the widest bridge taken to print bare [assumed: B-006's 60 mm cable port top, plus the grid]
REACH_MM = 6.25           # the longest one-sided overhang taken to print bare [assumed: B-006's 6 mm pins, plus the grid]
STRICT = (10.5, 2.25)     # the same two limits for a printer that does far worse: what flips is listed in the table
SIZE_MM = 250.0           # ADR-0004
PX = 0.19                 # mm grid: under the 0.2 mm gap beside the seam saddle's leaf, the narrowest one drawn round an overhang
LAYER = 0.2               # mm: plastic within this depth under an overhang's edge is what it starts from


NOT_PRINTED = {"retriever_envelope": "the boxes the moving parts must stay inside, never printed"}
NOT_MACHINE = {"pocket_study": "bench study", "sample_tray": "toolchain sample", "photo_station": "B-001 stand", "rig_pocket": "B-002 rig", "rig_handle": "B-002 rig",
               "rig_lip_0": "B-002 rig", "rig_lip_0_5": "B-002 rig", "rig_lip_1": "B-002 rig",
               "rig_bracket": "B-002 rig", "rig_foot": "B-002 rig", "rig_deck": "B-002 rig", "rig_stop": "B-002 rig",
               **{p: "B-002 rig" for p in ("rig_shuttle", "rig_key", "rig_spacer_1", "rig_spacer_1_5", "rig_spacer_2", "rig_spacer_2_5", "rig_spacer_3_5", "rig_bay", "rig_bay_tail", "rig_tray")},
               "photo_station_frame": "B-001 stand", "photo_station_frame_wide": "B-001 stand"}

# Overhangs left bare on purpose although they pass a limit: (parts, x, y, z of the box round it, why).
BARE = [(("bin_base", "bin_base_board", "bin_base_pi"), (215, 227), (155, 159), (37, 40),
         "the seam saddle's leaf, a spring that a support would fuse to its recess; B-006 TH-J2g reads whether it prints")]

# Pieces a redraw (or another way up) would free of supports, and how. Read only while the piece still needs support.
REDRAW = {}          # none today: T-0311 redrew four pieces, T-0312 put the last two right

# What to know when the piece is printed with its supports as drawn.
NOTES = {
    "beam_root": "printed on its cap side, the lift nut's arm up, with a brim: the two columns' cap-side faces and the ear of the Z home cradle. The supports "
                 "under the inner column and the ear stand on the print itself. Nothing to support under the arm, in the bores or in the two "
                 "grooves where the M4 heads go in",
    "bin_shell_io": "the tops of the three tray openings: 65 mm bridges, 0.9 mm deep, just past the 60 mm limit",
    "bin_tower_top": "the inner corner of the top rail's socket, outside its gusset, over the open well. Not under the two thin strips on "
                     "the socket's ledge: they are the snap's springs, 28 mm bridges over a 1 mm pocket (T-0333)",
    "cart_bridge": "the shelf, the stem and its haunch, as its own print note says. Keep supports out of the nut's pocket in the stem",
    "rig_bay": "the top of the tray opening, as in `bin_shell_io`: a 65 mm bridge, 0.9 mm deep",
    "rig_foot": "the lift motor's shelf, from the build plate up through the open motor's room. Keep them out of the column's socket and the holes",
    "mast_cap": "the rear prong's inner face, held at the body end only and 15 mm long; clean it flat, it slides into the column's slot "
                "with 0.2 mm to spare. The backstop tongue, 5 mm out, prints bare",
    "pick_head": "the thin flange between the walls, 9 mm up",
    "pick_head_plunger": "the feet of the two post legs start 3.3 mm above the plate; two edges under the hub",
}


def read_stl(path):
    raw = np.fromfile(path, dtype=np.uint8)
    n = int(raw[80:84].view("<u4")[0])
    rec = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    return np.frombuffer(raw[84:84 + 50 * n].tobytes(), dtype=rec)["v"].astype(float)


def triangles(name, stl=None):
    """The part's triangles, n x 3 x 3, as printed."""
    if stl:
        return read_stl(os.path.join(stl, name + ".stl"))
    import tempfile
    from pathlib import Path
    sys.path[:0] = [os.path.join(ROOT, "cad", "parts"), os.path.join(ROOT, "cad")]
    import build as B
    from build123d import export_stl
    with tempfile.TemporaryDirectory() as tmp:          # through the same exporter, so both routes read the same mesh
        f = os.path.join(tmp, name + ".stl")
        export_stl(B.load(Path(ROOT) / "cad" / "parts" / f"{name}.py"), f)
        return read_stl(f)


def _groups(tri, normal, area):
    """Indices of the overhanging triangles, grouped where they share a vertex."""
    down = normal[:, 2] < -math.sin(math.radians(LIMIT_DEG)) - 1e-3        # a face at exactly 45 degrees is drawn to print
    sel = np.where(down & (tri[:, :, 2].min(axis=1) > LAYER) & (area > 1e-6))[0]
    parent = list(range(len(sel)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    owner = {}
    for i, t in enumerate(sel):
        for v in np.round(tri[t], 3):
            k = tuple(v)
            if k in owner:
                parent[find(i)] = find(owner[k])
            else:
                owner[k] = i
    groups = defaultdict(list)
    for i, t in enumerate(sel):
        groups[find(i)].append(t)
    return [np.array(g) for g in groups.values()]


class Sections:
    """Horizontal cuts through the solid on the part's grid, kept so each height is cut once."""

    def __init__(self, tri):
        self.tri = tri
        self.lo = tri.reshape(-1, 3).min(axis=0)[:2] - 4 * PX
        span = tri.reshape(-1, 3).max(axis=0)[:2] + 4 * PX - self.lo
        self.nx, self.ny = (int(v) for v in np.ceil(span / PX))
        self.zmin, self.zmax = tri[:, :, 2].min(axis=1), tri[:, :, 2].max(axis=1)
        self.kept = {}

    def at(self, z):
        """Boolean grid [iy, ix]: is the centre of the cell inside the solid at height z?"""
        key = int(round(z / 0.05))
        if key not in self.kept:
            self.kept[key] = self._cut(key * 0.05 + 0.0071)     # off any drawn height, so no face lies in the cut
        return self.kept[key]

    def _cut(self, z):
        t = self.tri[(self.zmin < z) & (self.zmax > z)]
        cross = np.zeros((self.ny, self.nx + 1), dtype=np.int32)
        if len(t):
            above = t[:, :, 2] > z
            lone = np.where(above.sum(axis=1) == 1, above.argmax(axis=1), (~above).argmax(axis=1))
            r = np.arange(len(t))
            a, b, c = t[r, lone], t[r, (lone + 1) % 3], t[r, (lone + 2) % 3]
            p = a + (b - a) * ((z - a[:, 2]) / (b[:, 2] - a[:, 2]))[:, None]
            q = a + (c - a) * ((z - a[:, 2]) / (c[:, 2] - a[:, 2]))[:, None]
            y0, y1 = (p[:, 1] - self.lo[1]) / PX - 0.5003, (q[:, 1] - self.lo[1]) / PX - 0.5003
            x0, x1 = (p[:, 0] - self.lo[0]) / PX - 0.5003, (q[:, 0] - self.lo[0]) / PX - 0.5003
            for ya, yb, xa, xb in zip(y0, y1, x0, x1):
                if ya > yb:
                    ya, yb, xa, xb = yb, ya, xb, xa
                rows = np.arange(math.ceil(ya), math.ceil(yb))           # half open, so shared ends count once
                if len(rows):
                    x = xa + (rows - ya) * (xb - xa) / (yb - ya)
                    np.add.at(cross, (rows, np.clip(np.ceil(x).astype(int), 0, self.nx)), 1)
        return (np.cumsum(cross, axis=1)[:, :-1] % 2).astype(bool)


def _heights(tri, sec):
    """The group's underside on the grid: its height per cell (nan outside it), with the grid origin of the window."""
    pts = tri.reshape(-1, 3)
    i0 = np.maximum(((pts[:, :2].min(axis=0) - sec.lo) / PX).astype(int) - 4, 0)
    i1 = np.minimum(((pts[:, :2].max(axis=0) - sec.lo) / PX).astype(int) + 5, (sec.nx, sec.ny))
    z = np.full((i1[1] - i0[1], i1[0] - i0[0]), np.nan)
    org = sec.lo + (i0 + 0.5) * PX
    for t in tri:
        lo = np.maximum(np.floor((t[:, :2].min(axis=0) - org) / PX).astype(int), 0)
        hi = np.ceil((t[:, :2].max(axis=0) - org) / PX).astype(int) + 1
        ys, xs = np.mgrid[lo[1]:min(hi[1], z.shape[0]), lo[0]:min(hi[0], z.shape[1])]
        x, y = org[0] + xs * PX, org[1] + ys * PX
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = t
        d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(d) < 1e-9:
            continue
        u = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / d
        v = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / d
        inside = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
        z[ys[inside], xs[inside]] = (u * az + v * bz + (1 - u - v) * cz)[inside]
    return z, i0


def _spans(z, held, dy, dx):
    """Length of the run of cells through each cell along (dy, dx), where both ends of the run stand on plastic; else inf."""
    h, w = z.shape
    inside = ~np.isnan(z)
    out = np.full(z.shape, np.inf)
    step = PX * math.hypot(dx, dy)
    prev_in = np.zeros_like(inside)
    prev_in[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = \
        inside[max(-dy, 0):h + min(-dy, 0), max(-dx, 0):w + min(-dx, 0)]
    for y, x in zip(*np.where(inside & ~prev_in)):               # the first cell of each run
        n = 0
        while 0 <= y + n * dy < h and 0 <= x + n * dx < w and inside[y + n * dy, x + n * dx]:
            n += 1
        ye, xe = y + (n - 1) * dy, x + (n - 1) * dx
        if held(y - dy, x - dx, z[y, x], -dy, -dx) and held(ye + dy, xe + dx, z[ye, xe], dy, dx):
            k = np.arange(n)
            out[y + k * dy, x + k * dx] = n * step
    return out


def measure(tri, sec):
    """(z grid, bridge grid, reach grid, window origin) of one group."""
    z, i0 = _heights(tri, sec)
    h, w = z.shape

    def held(y, x, zf, dy, dx):
        """Is there plastic just under height zf at the cell past the edge, or the next one?"""
        cut, over = sec.at(max(zf - LAYER, 0.0)), sec.at(zf + 0.1)
        for k in (0, 1):
            gy, gx = y + k * dy + i0[1], x + k * dx + i0[0]
            if not (0 <= gy < sec.ny and 0 <= gx < sec.nx):
                return False
            if cut[gy, gx]:
                return True
            if not over[gy, gx]:                # a gap: what stands beyond it is another wall, not this one's root
                return False
        return False
    bridge = np.full(z.shape, np.inf)
    for d in ((0, 1), (1, 0), (1, 1), (1, -1)):
        bridge = np.minimum(bridge, _spans(z, held, *d))
    inside = ~np.isnan(z)
    starts = []
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        for y, x in zip(*np.where(inside)):
            yy, xx = y + dy, x + dx
            if not (0 <= yy < h and 0 <= xx < w and inside[yy, xx]) and held(yy, xx, z[y, x], dy, dx):
                starts.append((y, x))
    reach = np.full(z.shape, np.inf)
    if starts:
        s = np.array(sorted(set(starts)), dtype=float)
        ys, xs = np.where(inside)
        for k in range(0, len(ys), 2000):
            yy, xx = ys[k:k + 2000], xs[k:k + 2000]
            d2 = ((yy[:, None] - s[None, :, 0]) ** 2 + (xx[:, None] - s[None, :, 1]) ** 2).min(axis=1)
            reach[yy, xx] = (np.sqrt(d2) + 1) * PX
    return z, bridge, reach, i0


def _air(sec, gy, gx, top):
    """cm3 of open space straight below the given cells, down to the next plastic or the plate: the most a support can fill."""
    depth = np.zeros(len(top))
    open_ = np.ones(len(top), dtype=bool)
    for k in range(int(top.max()) + 1):                         # 1 mm steps down
        h = top - k - 0.5
        open_ &= h > 0
        if not open_.any():
            break
        for v in np.unique(np.round(h[open_], 1)):
            at = open_ & (np.abs(h - v) < 0.051)
            open_[at] = ~sec.at(v)[gy[at], gx[at]]
        depth += open_
    return float(depth.sum() * PX * PX / 1000)


def judge(z, bridge, reach, limits):
    """The cells that neither a bridge nor a one-sided reach within the limits carries."""
    return ~np.isnan(z) & (bridge > limits[0]) & (reach > limits[1])


def scan(name, stl=None, tri=None):
    tri = triangles(name, stl) if tri is None else tri
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    size = np.linalg.norm(n, axis=1)
    area, n = size / 2, n / np.maximum(size[:, None], 1e-12)
    sec = Sections(tri)
    out = []
    for g in _groups(tri, n, area):
        a = float(area[g].sum())
        if a < MIN_AREA:
            continue
        lo, hi = tri[g].reshape(-1, 3).min(axis=0), tri[g].reshape(-1, 3).max(axis=0)
        z, bridge, reach, i0 = measure(tri[g], sec)
        inside = ~np.isnan(z)
        cell = PX * PX
        ok = inside & ~judge(z, bridge, reach, (BRIDGE_MM, REACH_MM))
        by_bridge = ok & (bridge <= BRIDGE_MM)                          # what each printed-bare cell leans on
        by_reach = ok & ~by_bridge
        bare = judge(z, bridge, reach, (BRIDGE_MM, REACH_MM))
        strict = judge(z, bridge, reach, STRICT)
        spot, air = None, 0.0
        if bare.sum() * cell >= MIN_AREA:
            ys, xs = np.where(bare)
            o = sec.lo + i0 * PX
            air = _air(sec, ys + i0[1], xs + i0[0], z[bare])
            spot = [(float(o[0] + xs.min() * PX), float(o[0] + (xs.max() + 1) * PX)),
                    (float(o[1] + ys.min() * PX), float(o[1] + (ys.max() + 1) * PX)),
                    (float(z[bare].min()), float(z[bare].max()))]
        out.append(dict(area=a, x=(lo[0], hi[0]), y=(lo[1], hi[1]), z=(lo[2], hi[2]),
                        use_bridge=float(bridge[by_bridge].max()) if by_bridge.any() else 0.0,
                        use_reach=float(reach[by_reach].max()) if by_reach.any() else 0.0,
                        bare=float(bare.sum() * cell), spot=spot, air=air, strict=float(strict.sum() * cell)))
    out.sort(key=lambda g: -g["area"])
    p = tri.reshape(-1, 3)
    return dict(name=name, lo=p.min(axis=0), hi=p.max(axis=0), size=p.max(axis=0) - p.min(axis=0), groups=out)


def waived(name, g):
    for names, x, y, z, why in BARE:
        if name in names and all(lo >= w[0] and hi <= w[1] for (lo, hi), w in zip((g["x"], g["y"], g["z"]), (x, y, z))):
            return why
    return None


def needs(r):
    """The groups that need support."""
    return [g for g in r["groups"] if g["bare"] >= MIN_AREA and not waived(r["name"], g)]


def verdict(r):
    if not needs(r):
        return "no supports"
    return "redraw" if r["name"] in REDRAW else "supports here"


def parts():
    with open(os.path.join(ROOT, "cad", "manifest.lock.json")) as f:
        return [p for p in sorted(json.load(f)) if p not in NOT_PRINTED]


def two(v):
    """An area to two significant digits: the grid gives no more."""
    if 0 < v < 1:
        return "< 1"
    if v < 10:
        return f"{v:.0f}"
    k = 10 ** (int(math.floor(math.log10(v))) - 1)
    return f"{int(round(v / k) * k):,}"


def table(results):
    out = ["# Supports: every printed piece, as `cad` turns it for the plate", "",
           "Generated by `python3 lanes/qa/overhang_scan.py --write` (T-0278). Do not edit: `cad` / `build` fails when this page",
           "differs from what the parts give. After a change to a part, run `python3 cad/build.py --no-blueprint` and then",
           "`python3 lanes/qa/overhang_scan.py --write --stl cad/out`, and commit this page with the part.", "",
           "Every size, area, bridge and reach here is `[derived: the solids in cad/parts, as cad/build.py exports them]`: geometry,",
           "**not evidence that a print succeeds**. Nothing has been sliced or printed.", "",
           "## The limits", "",
           "| Limit | Value | Tag | What settles it |", "| --- | --- | --- | --- |",
           f"| Angle: a face tilted further than this from upright is an overhang | {LIMIT_DEG:.0f}° | `[assumed]` the usual FDM rule | "
           "B-003 step 25: the slopes of TC-09 |",
           "| Bridge: plastic under both ends | 60 mm | `[assumed]` | B-003 step 23: the bars of TC-08; then B-006 step 1.1, the cable port's 60 mm top on both bases |",
           "| One-sided: plastic under one end only | 6 mm | `[assumed]` | B-003 step 24: the shelves of TC-09; then B-006 steps 1.1 and 2.3, the bases' pins and latch arm |", "",
           "B-003's two ladders (T-0312) are graded across all three limits and small (10 cm³ together), so they come first. When Tyler's",
           "readings are in, set `BRIDGE_MM` to the bridge reading + 0.5, `REACH_MM` to the shelf reading + 0.25 (the scan's grid) and",
           "`LIMIT_DEG` to the slope reading, then run `--write`: the tables below follow.", "",
           "## The pieces", "",
           "\"Relies on\" is the widest bridge and the longest one-sided reach that must print bare for the verdict to hold, outside the faces that get support.",
           "\"Air under that\" is the open space below those faces: the most a support could fill, so what it costs in plastic and time.", "",
           "| Piece | Size, mm | Within 250 mm | Faces past 45°, mm² | Relies on: bridge, mm | Relies on: one-sided, mm | "
           "Needs support, mm² | Air under that, cm³ | Verdict |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in results:
        tag = f" ({NOT_MACHINE[r['name']]})" if r["name"] in NOT_MACHINE else ""
        bare = sum(g["bare"] for g in needs(r))
        cell = lambda k: (lambda v: f"{v:.0f}" if v >= 0.5 else "—")(max((g[k] for g in r["groups"]
                                                                                          if g["bare"] < MIN_AREA), default=0.0))   # noqa: E731
        out.append(f"| `{r['name']}`{tag} | {' × '.join(f'{v:.1f}' for v in r['size'])} | "
                   f"{'yes' if max(r['size']) <= SIZE_MM + 1e-3 else '**NO**'} | {two(sum(g['area'] for g in r['groups']))} | "
                   f"{cell('use_bridge')} | {cell('use_reach')} | {two(bare) if bare else '—'} | "
                   f"{two(sum(g['air'] for g in needs(r))) if bare else '—'} | "
                   f"{'no supports' if not bare else '**' + verdict(r) + '**'} |")
    count = lambda v: sum(verdict(r) == v for r in results)                                          # noqa: E731
    out += ["", f"{len(results)} pieces: {count('no supports')} need no supports, {count('supports here')} need them where the next "
            f"table says, {count('redraw')} should be redrawn or turned over first. Left out: "
            + "; ".join(f"`{k}` ({v})" for k, v in NOT_PRINTED.items()) + ".", "",
            "## Where the supports go", "",
            "Coordinates are the print file's own (`cad/out/<piece>.stl`). In Bambu Studio tick *Enable support*, set *Type* to",
            "**tree(manual)**, which will \"generate tree supports only on support enforcers\"",
            "`[verified: https://wiki.bambulab.com/en/software/bambu-studio/support, 2026-12-22]`, paint only these faces as **enforcer**,",
            "slice, and check that the preview shows support there and nowhere else. A \"redraw\" piece printed before its redraw",
            "needs them too.", "",
            "| Piece | Verdict | Unsupported: x, y, z in mm (area) | What it is |", "| --- | --- | --- | --- |"]
    for r in results:
        if not needs(r):
            continue
        spots = "; ".join(f"x {g['spot'][0][0]:.0f} to {g['spot'][0][1]:.0f}, y {g['spot'][1][0] + 0.001:.0f} to {g['spot'][1][1]:.0f}, "
                          f"z {g['spot'][2][0]:.1f} ({two(g['bare'])} mm²)" for g in needs(r))
        note = REDRAW.get(r["name"]) or NOTES.get(r["name"]) or "not described yet"
        out.append(f"| `{r['name']}` | {verdict(r)} | {spots} | {note} |")
    out += ["", "Left bare on purpose, although past the one-sided limit:", ""]
    for names, *_, why in BARE:
        on = [r["name"] for r in results if r["name"] in names and any(waived(r["name"], g) for g in r["groups"])]
        out.append(f"- {', '.join(f'`{n}`' for n in on) or 'none'}: {why}.")
    flips = [r for r in results if not needs(r) and sum(g["strict"] for g in r["groups"] if g["strict"] >= MIN_AREA) > 0]
    safe = [r for r in results if not needs(r) and r not in flips]
    out += ["", "## If the printer does much worse than assumed", "",
            "With a 10 mm bridge and a 2 mm one-sided reach in place of 60 and 6:", "",
            f"- would then need supports: {', '.join('`' + r['name'] + '`' for r in flips)}.",
            f"- still none: {', '.join('`' + r['name'] + '`' for r in safe)}.", ""]
    return "\n".join(out)


def show(r):
    b = [round(float(v), 1) for pair in zip(r["lo"], r["hi"]) for v in pair]
    total = sum(g["area"] for g in r["groups"])
    print(f"{r['name']}: bbox x {b[0]}..{b[1]} y {b[2]}..{b[3]} z {b[4]}..{b[5]}; {len(r['groups'])} groups, "
          f"{total:.1f} mm2 facing down past {LIMIT_DEG:.0f} degrees; {verdict(r)}")
    for g in r["groups"]:
        need = "" if g["bare"] < MIN_AREA else "left bare on purpose" if waived(r["name"], g) else f"NEEDS SUPPORT {g['bare']:.0f} mm2"
        print(f"  {g['area']:8.1f} mm2  x {g['x'][0]:6.1f}..{g['x'][1]:6.1f}  y {g['y'][0]:6.1f}..{g['y'][1]:6.1f}"
              f"  z {g['z'][0]:5.1f}..{g['z'][1]:5.1f}  bridge {g['use_bridge']:5.1f}  one-sided {g['use_reach']:5.1f}  {need}")


def self_test():
    """Known shapes, each with the answer worked by hand: does the scan ask for support, and what does it rely on?"""
    import tempfile
    from build123d import Align, Axis, Box, Cylinder, Pos, export_stl
    low = (Align.MIN, Align.MIN, Align.MIN)
    block = lambda x0, x1, y0, y1, z0, z1: Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=low)          # noqa: E731
    gate = lambda w: block(0, w + 10, 0, 10, 0, 20) - block(5, w + 5, -1, 11, -1, 15)                          # noqa: E731
    shelf = lambda d: block(0, 5, 0, 30, 0, 20) + block(0, 5 + d, 0, 30, 15, 20)                               # noqa: E731
    slot = block(0, 25, 0, 30, 0, 5) + block(0, 5, 0, 30, 0, 20) + block(20, 25, 0, 30, 0, 20)
    hung = slot + block(20, 30, 0, 30, 0, 20) - block(5, 25, 9.8, 20.2, 5, 21) + block(5.3, 25.1, 10, 20, 15, 17)
    cases = [("a 40 mm bridge", gate(40), False, 40, 0), ("a 70 mm bridge", gate(70), True, None, None),
             ("a 5 mm shelf", shelf(5), False, 0, 5), ("a 12 mm shelf", shelf(12), True, None, None),
             ("a 45 degree slope", (block(0, 30, 0, 30, 0, 30) - Pos(10, -1, 0) * Box(60, 40, 30, align=low).rotate(Axis.Y, -45)), False, 0, 0),
             ("a 12 mm round hole on its side", block(0, 30, 0, 20, 0, 30) - Pos(15, 10, 15) * Cylinder(6, 30).rotate(Axis.X, 90), False, 8.5, 0),
             ("a foot that starts in the air", block(0, 5, 0, 10, 0, 20) + block(0, 20, 0, 10, 15, 20) + block(12, 20, 0, 10, 8, 20), True, None, None),
             ("a tongue rooted at both ends of a slot", slot + block(5, 20, 10, 20, 15, 17), False, 15, 0),
             ("a tongue with 0.2 mm gaps beside it, rooted at one end", hung, True, None, None)]
    bad = 0
    for what, shape, want, bridge, reach in cases:
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "t.stl")
            export_stl(shape.solids()[0] if len(shape.solids()) == 1 else shape, f)
            r = scan("test", tri=read_stl(f))
        got = bool(needs(r))
        b, c = (max((g[k] for g in r["groups"]), default=0.0) for k in ("use_bridge", "use_reach"))
        ok = got == want and (bridge is None or abs(b - bridge) < 0.6) and (reach is None or abs(c - reach) < 0.4)
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {what}: {'needs support' if got else 'prints bare'} (bridge {b:.1f}, one-sided {c:.1f})")
    return 1 if bad else 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("names", nargs="*")
    ap.add_argument("--stl", metavar="DIR", help="read DIR/<part>.stl, as cad/build.py writes them, in place of building")
    mode = ap.add_mutually_exclusive_group()
    for m in ("--write", "--check", "--test"):
        mode.add_argument(m, action="store_true")
    a = ap.parse_args(argv)
    if a.test:
        return self_test()
    if not (a.write or a.check):
        for name in a.names or ["bin_base", "bin_base_board"]:
            show(scan(name, a.stl))
        return 0
    text = table([scan(name, a.stl) for name in parts()])
    if a.write:
        with open(TABLE, "w") as f:
            f.write(text)
        print(f"wrote {os.path.relpath(TABLE, ROOT)}")
        return 0
    have = open(TABLE).read() if os.path.exists(TABLE) else ""
    if have == text:
        print("ok: lanes/qa/supports.md is what the parts give")
        return 0
    import difflib
    print("\n".join(difflib.unified_diff(have.splitlines(), text.splitlines(), "supports.md", "the parts", lineterm="", n=0)))
    print("FAIL: lanes/qa/supports.md is stale. Run: python3 lanes/qa/overhang_scan.py --write --stl cad/out")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
