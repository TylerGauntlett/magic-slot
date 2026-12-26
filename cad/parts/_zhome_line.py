"""The Z home lever walked along the line it rides (T-0228, T-0253). Not a printed part: a check.

The lift's home switch rides on the beam root, its lever's tip A at Y_bin 179.85. At travel height the lever rides,
pressed, whatever is above it: the next level's bin floors on a lower level, the tower's stop, the tower lid, the lids
and the joint frames' struts on the top level (ICD-01 section 5, "The Z home line"). This file cuts every printed piece
of `bin_shell.wall_assembly()` across the strip the tip rides (Y_bin 178.8 to 181), at three places across it, and walks
the lever from the well (PARK) to the last column, both ways, on every level, for a wall of two, three and four columns.

The lever is modelled as what it is at its tip: a flat 3 mm wide (SW_LEVER_W) pressed up against the lowest ceiling over
its width, never higher than its free rise (FP max. 10 less the least fitted OP, less the 1.0 mm the ceiling stands over
the trip: 3.1 mm over the ceiling plane). It catches when the ceiling just ahead of its leading side is lower than its
top by more than a 45 degree lead-in allows. The walk is run with everything as drawn, then with each piece in turn
lowered by the step its lead-in must take (ZH_LEAD, 1.0 mm, more than the 0.82 two neighbouring ceilings can differ by
[derived from assumed: section_check.py]; the tower's stop by the 1.8 mm it can stand under the tower lid (T-0460); a piece beside an open gap
is also tried ZH_STACK, 1.55 mm, low, the most a ceiling comes nearer the lever than drawn, with everything else low by that figure's common part, 0.73: the
lift's height, the set-up and the roll bring every ceiling nearer alike), so an edge without a lead-in fails even where
the drawing is flush. At the tower's seam nothing ties the two stacks, so there the walk is run again with each stack in
turn lowered whole by the most the two lids can differ, 1.96 mm (`seam_cases()`, T-0247, T-0460). Gaps along the line (nothing within the free rise) wider than ZH_GAP_MAX (2 mm)
must be closed on both sides by ZH_FAR lead-ins: the free rise and the most the ceiling comes nearer than drawn, 4.7 mm.

`python3 cad/parts/_zhome_line.py` prints the walk's figures. Frame: the bin frame of ICD-01 (bin_shell.py).
"""
import functools
import math
import sys
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))
import bin_shell as B   # noqa: E402

S = B.section()
W, H, NZ = B.W, B.H, B.NZ
LINE = S.ZH_LINE                                         # 178.8 to 181 [derived] T-0228
Y_SAMPLES = (LINE[0], S.ZH_A_Y, LINE[1])                 # the strip's two edges and A's line
LEVER_HALF = S.SW_LEVER_W / 2                            # 1.5: half the lever's width [verified: D2F sheet, via section_check.py]
LEVER_DX = (S.HS_X[0] + S.HS_X[1]) / 2                   # -20.78: the lever's centre from the mast (the case's middle)
X_WELL = -S.well_from_edge                               # -37: the mast at PARK
STEP = 0.05                                              # mm between samples along x
SLOPE_TOL = 0.05                                         # a lead-in may be 5 % steeper than 45 degrees before it counts as a face
EPS = 2e-3
COMMON = B.ZH_STACK - S.zh_step                          # 0.73: what of ZH_STACK is the lift's own and so the same at every piece [derived from assumed]
WINDOW = (-2.5, B.ZH_FAR + 0.5)                         # crossings counted from this far under the plane to this far over it


def x_last(ncols):
    """The mast at the last column's last pocket column (612 for three columns, as retriever_envelope.X_LAST)."""
    return ncols * W - B.PX / 2


def lead_needed(piece):
    """The step a piece's edges along the line must lead in: how far the stop can stand under the tower lid, else ZH_LEAD."""
    return S.HS_STOP_LOW if piece == "tower_stop" else B.ZH_LEAD


def seam_step():
    """The most the two lids at the tower's seam can differ in height, either way: 1.96 (lift_tolerance.py seam_steps())."""
    return max(sum(v for _, v, _ in terms) for terms in S.LT.seam_steps().values())


def seam_cases(ncols):
    """{what stands low: {tag: how far}} for the top level (T-0460). A stack comes down whole: the tower's lid with the stop on its
    segment, or column 0's lid with everything the joint frames tie to it. With the columns low the stop is also tried
    at the bottom of its slots, where it is set against column 0's lid."""
    line = wall_line(ncols)
    step = seam_step()
    tower = {tag: step for tag, piece, _ in line if piece in ("tower_lid", "tower_stop")}
    columns = {tag: step for tag, piece, _ in line if not piece.startswith("tower")}
    return {"the tower": tower, "the columns": columns,
            "the columns, the stop set down": {**columns, **{tag: S.HS_STOP_LOW for tag, piece, _ in line if piece == "tower_stop"}}}


def _segments(shape, y):
    """The piece cut at y: its outline in x and z as straight segments (curves split in eight)."""
    from build123d import Face, Plane
    cut = shape & (Plane.XZ.offset(-y) * Face.make_rect(4000, 2000))
    out = []
    for e in cut.edges():
        n = 1 if e.geom_type == "LINE" else 8
        pts = [e.position_at(i / n) for i in range(n + 1)]
        out += [(a.X, a.Z, b.X, b.Z) for a, b in zip(pts, pts[1:])]
    return np.array(out).reshape(-1, 4)


def _underside(segs, xs, z_lo, z_hi):
    """Lowest crossing of the outline over each x in (z_lo, z_hi); NaN where there is none."""
    out = np.full(len(xs), np.nan)
    if not len(segs):
        return out
    x0, z0, x1, z1 = segs.T
    keep = np.abs(x1 - x0) > 1e-9
    x0, z0, x1, z1 = x0[keep], z0[keep], x1[keep], z1[keep]
    lo, hi = np.minimum(x0, x1), np.maximum(x0, x1)
    for i in range(0, len(xs), 4000):
        x = xs[i:i + 4000, None]
        inside = (x >= lo - 1e-9) & (x <= hi + 1e-9)
        z = z0 + (x - x0) * (z1 - z0) / (x1 - x0)
        z = np.where(inside & (z >= z_lo) & (z <= z_hi), z, np.inf)
        m = z.min(axis=1)
        out[i:i + 4000] = np.where(np.isfinite(m), m, np.nan)
    return out


@functools.lru_cache(maxsize=1)
def _cut_wall():
    """Every piece of the drawn (three-column) wall that comes near the line on either ceiling: {tag: (piece, column,
    [segments at each of Y_SAMPLES])}. Column -1 is the tower."""
    out = {}
    for tag, piece, s in B.wall_assembly():
        bb = B._bb(s)
        if bb[4] < LINE[0] or bb[1] > LINE[1]:
            continue
        if not any(bb[2] <= (lv + 1) * H + WINDOW[1] and bb[5] >= (lv + 1) * H + WINDOW[0] for lv in range(NZ)):
            continue
        col = -1 if bb[0] < -1e-6 else int(math.floor((bb[0] + 1e-6) / W))
        out[tag] = (piece, col, [_segments(s, y) for y in Y_SAMPLES])
    return out


def wall_line(ncols):
    """The pieces along the line for a wall of `ncols` columns: [(tag, piece, [segments per y])]. The drawn wall has three;
    a narrower one drops the columns past it, a wider one repeats the last drawn column (every add-on column is the
    same set of prints, ADR-0027). The cap and the last frame lie past the lever's reach and are left out."""
    drawn = _cut_wall()
    last = max(c for _, c, _ in drawn.values() if c < B.P.BLOCKS_WIDE)
    out = []
    for tag, (piece, col, segs) in drawn.items():
        if col >= B.P.BLOCKS_WIDE:
            continue                                  # the cap's pieces
        if col < ncols:
            out.append((tag, piece, segs))
        if col == last:
            for extra in range(B.P.BLOCKS_WIDE, ncols):
                dx = (extra - last) * W
                out.append((f"{tag}+{extra - last}", piece, [s + np.array([dx, 0.0, dx, 0.0]) for s in segs]))
    return out


@functools.lru_cache(maxsize=16)
def _undersides(ncols, level):
    """Each piece's own underside along the line on `level`, over the lever's samples: {tag: array}, and the samples."""
    _, _, xs = _span(ncols)
    plane = (level + 1) * H
    z_lo, z_hi = plane + WINDOW[0], plane + WINDOW[1] + 2.0      # 2 mm more above, for a piece moved down
    out = {}
    for tag, piece, segs in wall_line(ncols):
        u = np.full(len(xs), np.inf)
        for sg in segs:
            if len(sg) and sg[:, [0, 2]].max() >= xs[0] and sg[:, [0, 2]].min() <= xs[-1]:
                u = np.minimum(u, np.nan_to_num(_underside(sg, xs, z_lo, z_hi), nan=np.inf))
        out[tag] = u
    return out, xs


def segments_of(shape):
    """A shape cut at each of Y_SAMPLES, for `ceiling(swap=...)`."""
    return [_segments(shape, y) for y in Y_SAMPLES]


def ceiling(ncols, level, lower=None, omit=(), swap=None):
    """The ceiling over the lever on `level` (its plane: the underside of what is above, z = (level + 1) * H): per x, the
    lowest underside of any piece across the strip (WINDOW[1] over the plane where there is none). `lower` maps a tag to
    how far it is moved down; `omit` leaves pieces out; `swap` maps a tag to other segments (segments_of()) in its place.
    Returns (samples, ceiling, which tag gives it)."""
    us, xs = _undersides(ncols, level)
    plane = (level + 1) * H
    z_lo = plane + WINDOW[0]
    c = np.full(len(xs), plane + WINDOW[1])
    who = np.full(len(xs), "", dtype=object)
    for tag, u in us.items():
        if tag in omit:
            continue
        if swap and tag in swap:
            u = np.full(len(xs), np.inf)
            for sg in swap[tag]:
                u = np.minimum(u, np.nan_to_num(_underside(sg, xs, z_lo, plane + WINDOW[1] + 2.0), nan=np.inf))
        u = u - (lower or {}).get(tag, 0.0)
        take = u < c
        c = np.where(take, u, c)
        who = np.where(take, tag, who)
    return xs, c, who


def _span(ncols):
    """Lever centres from PARK to the last column, and the samples that cover the lever's width over them."""
    x_lo, x_hi = X_WELL + LEVER_DX, x_last(ncols) + LEVER_DX
    xs = np.arange(x_lo - LEVER_HALF - 2.0, x_hi + LEVER_HALF + 2.0, STEP)
    return x_lo, x_hi, xs


def walk(ncols, level, lower=None, omit=(), swap=None):
    """Walk the lever both ways along the line. Returns the catches: [(direction, lever centre x, how far the face ahead
    stands under the lever's top, the tag of the face)]."""
    x_lo, x_hi, _ = _span(ncols)
    xs, c, who = ceiling(ncols, level, lower, omit, swap)
    c = np.minimum(c, (level + 1) * H + B.ZH_FREE)              # the lever rises no further than its free rise
    k = int(round(LEVER_HALF / STEP))
    top = np.lib.stride_tricks.sliding_window_view(c, 2 * k + 1).min(axis=1)   # the lever's top, centred on xs[k:-k]
    centres = xs[k:len(xs) - k]
    ok = (centres >= x_lo - 1e-9) & (centres <= x_hi + 1e-9)
    catches = []
    idx = np.nonzero(ok)[0]
    for direction in (1, -1):
        lead = idx + 2 * k + 1 if direction > 0 else idx - 1      # the sample just ahead of the lever's leading side, in c
        valid = (lead >= 0) & (lead < len(c))
        i_, lead = idx[valid], lead[valid]
        bad = top[i_] - c[lead] > STEP * (1 + SLOPE_TOL) + EPS
        for i, j in zip(i_[bad], lead[bad]):
            catches.append((direction, round(float(centres[i]), 2), round(float(top[i] - c[j]), 3), who[j]))
    return catches


def gaps(ncols, level, omit=(), swap=None):
    """Stretches along the line, under the lever's travel, with nothing within the free rise: [(x0, x1, width, led, tags)].
    `led`: on each side the lever meets coming out of it, the ceiling comes down from the free rise to the plane no steeper
    than 45 degrees; `tags`: the pieces there. A gap wider than ZH_GAP_MAX must be led on both sides; lever_line() then
    walks it with each of those pieces ZH_STACK lower than drawn, which only ZH_FAR lead-ins pass."""
    x_lo, x_hi, _ = _span(ncols)
    xs, c, who = ceiling(ncols, level, omit=omit, swap=swap)
    plane = (level + 1) * H
    open_ = c >= plane + B.ZH_FREE - EPS
    out = []
    i = 0
    while i < len(xs):
        if not open_[i]:
            i += 1
            continue
        j = i
        while j + 1 < len(xs) and open_[j + 1]:
            j += 1
        a, b = xs[i], xs[j] + STEP                              # the stretch, as wide as its samples
        if b > x_lo - LEVER_HALF and a < x_hi + LEVER_HALF:
            led, tags = True, []
            for side_idx, sgn in ((j + 1, 1), (i - 1, -1)):     # the edge beyond each end, met coming out of the gap
                if side_idx < 0 or side_idx >= len(xs) or not x_lo - LEVER_HALF <= xs[side_idx] <= x_hi + LEVER_HALF:
                    continue
                t = np.arange(0.0, B.ZH_FREE + 1e-9, STEP)
                probe = np.clip(side_idx + np.round(sgn * t / STEP).astype(int), 0, len(xs) - 1)
                led &= bool(np.all(c[probe] >= plane + B.ZH_FREE - t - STEP - EPS))
                tags.append(who[side_idx])
            out.append((round(float(a), 2), round(float(b), 2), round(float(b - a), 2), led, tags))
        i = j + 1
    return out


def lever_line(ncols):
    """Everything the walk asserts, for a wall of `ncols` columns. Returns the figures."""
    out = {}
    for level in range(NZ):
        line = wall_line(ncols)
        base = walk(ncols, level)
        assert not base, f"{ncols} columns, level {level}: the lever catches as drawn: {base[:5]}"
        gs = gaps(ncols, level)
        for a, b, width, led, _ in gs:
            assert width <= B.ZH_GAP_MAX + EPS or led, (f"{ncols} columns, level {level}: a {width} mm gap at x {a} to {b}, "
                                                         f"wider than {B.ZH_GAP_MAX}, and a side is not led in from the free rise")
        at_gap = {t for _, _, width, _, tags in gs if width > B.ZH_GAP_MAX + EPS for t in tags}
        for tag, piece, _ in line:
            tries = [{tag: lead_needed(piece) - 0.02}]
            if tag in at_gap:
                tries.append({**{t: COMMON for t, _, _ in line}, tag: B.ZH_STACK - 0.02})
            for lower in tries:
                caught = walk(ncols, level, lower)
                assert not caught, (f"{ncols} columns, level {level}: {tag} ({piece}) {lower[tag]:.2f} mm lower than drawn catches the "
                                    f"lever: an edge without its lead-in: {caught[:3]}")
        out[f"level_{level}"] = {"pieces": len(line), "pieces_at_wide_gaps": sorted(at_gap),
                                 "gaps_over_2mm": [(a, b, w) for a, b, w, _, _ in gs if w > B.ZH_GAP_MAX + EPS]}
        if level == NZ - 1:
            for what, lower in seam_cases(ncols).items():
                caught = walk(ncols, level, lower)
                assert not caught, (f"{ncols} columns: {what} {seam_step():.2f} mm low catches the lever at the tower's seam: {caught[:3]}")
            out[f"level_{level}"]["tower_seam_step_mm"] = round(seam_step(), 2)
    return out


def stop_clearance():
    """The beam band's envelopes against the stop at its highest (as drawn) and lowest (1.5 mm down): the least gap,
    and nothing touching. In the well over the lift's travel, and along the top level's travel height."""
    import retriever_envelope as R
    stop = B.build_tower_stop()
    out = {}
    for name, dz in (("highest", 0.0), ("lowest", -B.HS_DOWN)):
        s = B.Pos(0, 0, dz) * stop
        sb = B._bb(s)
        least = (1e9, "")
        for card in (False, True):
            for env, where, bx in R.sweeps(card):
                if not R._near(R._bbt(bx), sb, R.NEAR):
                    continue
                body = R.solid(bx)
                assert B._common(body, s) < 1e-3, f"the {env} ({where}) hits the stop at its {name}"
                gap = body.distance_to(s)
                if gap < least[0]:
                    least = (gap, f"{env}, {where}")
        out[name] = (round(least[0], 3), least[1])
    return out


SET_X = (32.0, 60.0)            # mm the mast over column 0 while the switch is set (T-0418) [assumed design value]: nearer the tower the ear leaves the
                                # lid, further in the key's short arm stands under it. 36 is the first column of pockets
FEELER_W = 12.7                 # mm a feeler gauge's blade [assumed: the usual 1/2 in]


def setting_room(xs=SET_X, extra=()):
    """The lift's home switch set where ADR-0016 Amendment 4 D4 sets it (T-0418): the lift at the top level's travel height, the ear and
    the lever under column 0's lid, the tower's lid off, hands and tools coming in through the tower's open top. At both ends of `xs`: the
    1.5 mm key on both screws at both ends of the slots, turned right round; the 1.0 + 0.9 mm feelers on the ear's top; the 1.0 mm feeler
    on the lever's tip. Nothing of the wall or of the lift stands in them, and the key's short arm turns under the open top. `extra`: more
    solids to hold them to. Returns (least mm between the key and the wall, mm of lid in front of the ear, mm from the short arm to the lid)."""
    import beam_root as BR
    import retriever_envelope as R
    b, plane = R.B_MAX, NZ * H
    wall = [(t, s) for t, p, s in B.wall_assembly() if p != "tower_lid" and B._bb(s)[5] > b - 60 and B._bb(s)[0] < 120] + list(extra)
    lid_x = B._bb(next(s for t, s in wall if t == "lid0"))[0] + B.ZH_LEAD          # past its lead-in the lid is flat
    least = 1e9
    for x in xs:
        rides = [(n, R.solid(bx)) for n, _, bx in R.retriever(x, b, R.HEAD_Y[1], card=False) if n != "z home switch"]
        ear, tip = x + BR.HS_EAR_X[0], x + LEVER_DX
        lid = ear - lid_x
        assert lid >= 0.5, f"with the mast at x {x:g} the ear's outer face is {lid:.2f} mm inside the lid's flat"
        ways = {}
        for y in BR.HS_HOLES_Y:
            for dz in (-BR.HS_SLOT, BR.HS_SLOT):
                for arm, v in zip(("long", "short"), BR.z_home_key(y, dz)):
                    ways[f"key's {arm} arm (screw at y {y:g}, set {dz:+})"] = B.Pos(x, 0, b) * v
        out_x = min(B._bb(v)[0] for v in ways.values()) - 20.0                          # the feelers' other ends, in the tower
        y0, y1 = BR.HS_Y
        ways["1.9 mm feelers on the ear"] = B.box(out_x, x + BR.HS_EAR_X[1], (y0 + y1 - FEELER_W) / 2, (y0 + y1 + FEELER_W) / 2,
                                                  b + BR.HS_EAR_TOP, plane)
        ways["1.0 mm feeler on the lever"] = B.box(out_x, tip + LEVER_HALF, S.ZH_A_Y - FEELER_W / 2, S.ZH_A_Y + FEELER_W / 2, plane - 1.0, plane)
        for k, v in ways.items():
            for tag, o in wall + rides:
                assert B._common(v, o) < 1e-2, f"with the mast at x {x:g} the {tag} stands in the way of the {k}"
            if k.startswith("key"):
                least = min(least, *(v.distance_to(o) for _, o in wall))
        short = max(B._bb(v)[3] for k, v in ways.items() if "short" in k)
        assert short <= -5.0, f"with the mast at x {x:g} the key's short arm turns at x {short:.1f}, not under the open tower"
    assert abs(plane - b - BR.HS_EAR_TOP - B.P.LID_CLEARANCE_MM) < 0.02, "the ear's top is not 1.9 mm under the lid at travel height"
    return round(least, 2), round(min(xs) + BR.HS_EAR_X[0] - lid_x, 2), round(-short, 1)


def verify():
    out = {"walk": {n: lever_line(n) for n in (2, 3, 4)}}
    up, down = B.stop_travel()
    assert up == 0.0 and abs(down - B.HS_DOWN) < 1e-6, f"the stop moves {up} up and {down} down from the plane, not 0 and {B.HS_DOWN}"
    out["stop_travel_mm"] = (up, down)
    out["stop_to_band_mm"] = stop_clearance()
    out["setting_key_to_wall_lid_over_ear_short_arm_to_lid_mm"] = setting_room()
    return out


if __name__ == "__main__":
    for key, value in verify().items():
        print(f"{key}: {value}")
