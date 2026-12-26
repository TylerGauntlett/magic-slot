#!/usr/bin/env python3
"""Where HOME's first raise meets a part before the lift's home switch trips (T-0464, ADR-0020 Amendment 1).

HOME raises the lift wherever the cart was left, until the switch's lever has been pushed down by what is above it: 1.0 mm over travel
height where the ceiling is flush. The band the switch rides on meets the same ceiling 1.9 mm over travel height. So where the ceiling
over the LEVER is more than 0.9 mm higher than the ceiling over the BAND, the band arrives first and the motor pushes on.

This file reads the drawn wall (cad/parts/bin_shell.py wall_assembly(), through _zhome_line.py) and gives, for a wall of two, three and
four columns and both levels, every stretch of the mast's x where that happens. A raise from any touch passes travel height on its way, at the same x, so
one answer covers both. In the well the band meets nothing on any level, and the switch trips on the stop at the tower's top.

Two results a place can have: `ok`, or `does NOT hold`, with the task that ends it or the reason it stays. The run fails when a place turns
up that is not in PLACES, and when a place listed there as open is no longer found (then the list is out of date: take it out).

    python3 lanes/mech/home_raise.py          the places, as drawn and as decided; about 1 min; needs build123d
    python3 lanes/mech/home_raise.py --test   the same, and that the check bites

Frame: the bin frame of ICD-01; x is the mast's. Run by cad.yml.
"""
import functools
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT / "cad" / "parts", ROOT / "lanes" / "elec" / "scripts"):
    sys.path.insert(0, str(p))
import _zhome_line as Z          # noqa: E402
import bin_shell as B            # noqa: E402
import lift_current as LC        # noqa: E402
import photo_station as PS       # noqa: E402
import retriever_envelope as R   # noqa: E402

S = B.section()
LT = S.LT
FIRST = R.P.LID_CLEARANCE_MM - 1.0             # 0.9 mm: later than this and the band arrives before the trip [derived]
WORST = LT.home_margin(LT.RELIEF_BIN)          # 0.15 mm: later than this and it can, with every tolerance against us [derived from assumed]
STEP = 0.1                                     # mm of the mast's x
BRIDGE_Y, BRIDGE_T = S.ZH_BRIDGE_Y, S.ZH_BRIDGE_T
COLUMN_X = (36.0, 72.0)                        # the first pocket column's x and the pitch (ICD-01 section 2)

# What is known not to hold: {name: (level, can it be at a pocket column, what ends it or why it stays)}.
PLACES = {
    "position 7": (0, True, "ends with T-0465: the bridge across position 7's opening"),
    "seam between bins": (0, False, "ends with T-0465: 1.0 mm lead-ins at the seams, so the notch is narrower than the lever"),
    "tower crossing": (0, False, "stays: the cart between the well and the first column. The push is the lift motor's own, see PUSH below; HOME then fails and the cart is slid by hand"),
    "tower's seam": (1, False, "stays: a hair's breadth of track, no pocket column, and the lids lie loose"),
}


@functools.lru_cache(maxsize=4)
def _blocked_drawn(level):
    """The mast's x where something of the drawn wall stands over the band: [(x0, x1)], from horizontal cuts of every piece just over
    the ceiling plane and, on the bottom level, further up through the bins above."""
    from build123d import Face, Plane
    boxes = list(R.BAND_PARTS.values())
    drawn = [(t, s) for t, _, s in B.wall_assembly()]
    plane = (level + 1) * B.H
    out = []
    for z in ([plane + 0.05] if level == B.NZ - 1 else [plane + 0.05, plane + 20, plane + 50, plane + 90]):
        for tag, s in drawn:
            bb = B._bb(s)
            if not bb[2] < z < bb[5]:
                continue
            ys = {(b[2], b[3]) for b in boxes if bb[4] > b[2] and bb[1] < b[3]}
            whole = s & (Plane.XY.offset(z) * Face.make_rect(4000, 4000)) if ys else None
            for y0, y1 in ys if whole is not None else ():
                cut = whole & B.box(bb[0] - 1, bb[3] + 1, y0, y1, z - 1, z + 1)
                for f in cut.faces() if cut is not None else []:
                    fb = f.bounding_box()
                    if f.area > 1e-3:
                        out += [(fb.min.X - b[1], fb.max.X - b[0]) for b in boxes if (b[2], b[3]) == (y0, y1)]
    return out


def blocked(ncols, level):
    """The same for `ncols` columns: an added column is the last drawn one again (ADR-0027); what lies past a narrower wall is never reached."""
    out = list(_blocked_drawn(level))
    for extra in range(1, ncols - B.P.BLOCKS_WIDE + 1):
        out += [(a + extra * B.W, b + extra * B.W) for a, b in _blocked_drawn(level) if a > 0]
    return out


def lateness(ncols, level, **how):
    """(mast x, how much later than flush the switch trips there); past the free rise the figure is WINDOW's end, `never`."""
    xs, c, _ = Z.ceiling(ncols, level, **how)
    k = int(round(Z.LEVER_HALF / Z.STEP))
    low = np.lib.stride_tricks.sliding_window_view(c, 2 * k + 1).min(axis=1) - (level + 1) * B.H
    return xs[k:len(xs) - k] - Z.LEVER_DX, low


def places(ncols, level, limit=FIRST, blocks=None, **how):
    """[(x0, x1, latest)]: stretches where the band meets a part before the switch trips."""
    x, late = lateness(ncols, level, **how)
    blocks = blocked(ncols, level) if blocks is None else blocks
    over = np.zeros(len(x), bool)
    for a, b in blocks:
        over |= (x > a + 1e-6) & (x < b - 1e-6)
    bad = over & (late > limit) & (x >= R.X_HOME) & (x <= Z.x_last(ncols))
    idx = np.nonzero(bad)[0]
    runs = np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1) if len(idx) else []
    return [(round(float(x[r[0]]), 1), round(float(x[r[-1]]), 1), round(float(late[r].max()), 2)) for r in runs]


def name_of(level, x0, x1):
    if level == B.NZ - 1:
        return "tower's seam" if 15 < x0 and x1 < 26 else None
    if x1 <= 27:
        return "tower crossing"
    if 20 < x0 and x1 < 100:
        return "position 7"
    m = (x0 + x1) / 2 + Z.LEVER_DX
    return "seam between bins" if abs(m - round(m / B.W) * B.W) < 1.0 and round(m / B.W) >= 1 else None


def named(ncols, level, found):
    """Split at the edge between the tower crossing and position 7, where today's two open stretches run into each other."""
    out = {}
    edge = PS_X0 - Z.LEVER_DX                                        # the lever's centre over the left edge of position 7's opening
    for x0, x1, late in found:
        parts = [(x0, x1)]
        if level == 0 and x0 < edge - 2 and x1 > edge + 2:
            parts = [(x0, round(edge, 1)), (round(edge, 1), x1)]
        for a, b in parts:
            out.setdefault(name_of(level, a, b), []).append((a, b, late))
    return out


def _station_x():
    (_, _, i, _), _ = B.station_pockets()
    return B.POCKET_X[i] - PS.OPEN_X, B.POCKET_X[i] + PS.OPEN_X


PS_X0, PS_X1 = _station_x()


def decided(ncols):
    """The bottom level's ceiling as ADR-0020 Amendment 1 has it: {tag: segments} for Z.ceiling(swap=...). A floor is a flat plate from its
    left edge to its right one along the lever's line; the first keeps 4.7 mm at the well, every seam gets 1.0."""
    out = {}
    for tag, piece, segs in Z.wall_line(ncols):
        if piece not in ("bin", "io"):
            continue
        near = [sg for sg in segs if len(sg)]
        if min(sg[:, [1, 3]].min() for sg in near) < B.H - 1.0:
            continue                                                 # a bottom bin: its floor is no ceiling
        x0, x1 = min(s[:, [0, 2]].min() for s in near), max(s[:, [0, 2]].max() for s in near)
        a, b = B.ZH_FAR if piece == "io" else B.ZH_LEAD, B.ZH_LEAD
        p = B.H
        line = np.array([(x0, p + a, x0 + a, p), (x0 + a, p, x1 - b, p), (x1 - b, p, x1, p + b)])
        out[tag] = [line] * len(Z.Y_SAMPLES)
    return out


def push():
    """N the stalled lift motor pushes up on what the band meets, over the lift's own weight, for screw efficiencies 0.2 to 0.4."""
    i, _, _ = LC.klipper_choice(0.31)
    return [LC.axial(LC.torque(i, "high"), eta) - LC.MASS * LC.G for eta in (0.2, 0.3, 0.4)]


def bridge_figures():
    """What the bridge takes from the photo station, all in mm from the lens's axis at Z 100 to 103."""
    cy = B.POCKET_Y[1]
    y0, y1 = BRIDGE_Y[0] - cy, BRIDGE_Y[1] - cy
    top = PS.LEVEL1_Z + BRIDGE_T
    at = lambda v: v * (top - PS.LENS_Z) / PS.LENS_TO_CARD          # where the lens sees a point of the card, at the bridge's top
    half = 88.9 / 2
    # The light: both strips as lines, Lambert's law at strip and card, the pocket's opening and the bridge as the only things in the way.
    h = PS.CARD_Z - PS.STRIP_FACE_Z
    xs, ys = np.linspace(-31.75, 31.75, 25), np.linspace(-half, half, 91)
    full, less = np.zeros((25, 91)), np.zeros((25, 91))
    for sx in (-PS.BAY_STRIP_DRAWN, PS.BAY_STRIP_DRAWN):
        for sy in (np.arange(150) + 0.5) / 150 * PS.BAY_STRIP_L - PS.BAY_STRIP_L / 2:
            dx, dy = xs[:, None] - sx, ys[None] - sy
            w = h * h / (dx ** 2 + dy ** 2 + h * h) ** 2
            for z in (PS.LEVEL1_Z, PS.THROAT_Z):
                f = (z - PS.STRIP_FACE_Z) / h
                w = w * ((abs(sx + f * dx) < PS.OPEN_X) & (abs(sy + f * dy) < PS.OPEN_Y))
            a, b = (sy + (z - PS.STRIP_FACE_Z) / h * dy for z in (PS.LEVEL1_Z, top))
            full += w
            less += w * ~((np.maximum(a, b) > y0) & (np.minimum(a, b) < y1))
    lost = 1 - less / full
    return {"view: from a centred card's edge to the bridge": y0 - at(half),
            "view: the same, the card 3.4 mm off along (all the walls allow)": y0 - at(half + 3.4),
            "seen in the picture from, at the card's height": y0 * PS.LENS_TO_CARD / (PS.LEVEL1_Z - PS.LENS_Z),
            "light lost, whole card (%)": 100 * (1 - less.sum() / full.sum()),
            "light lost, its worst spot (%)": 100 * lost.max(),
            "light: the end of the card that loses any": half - ys[np.nonzero(lost.mean(axis=0) > 0.005)[0][0]],
            "opening left in front of the bridge, along": BRIDGE_Y[0] - (cy - PS.OPEN_Y),
            "opening left in front of the bridge, across": 2 * PS.OPEN_X}


def report(ncols, blocks):
    ok = True
    for level in range(B.NZ):
        now = named(ncols, level, places(ncols, level, blocks=blocks[level]))
        swap = decided(ncols) if level == 0 else None
        then = named(ncols, level, places(ncols, level, blocks=blocks[level], swap=swap))
        for name, (lv, column, why) in PLACES.items():
            if lv != level:
                continue
            got = now.pop(name, None)
            if got is None:
                ok = False
                print(f"FAIL {ncols} columns, level {level}: {name}: no longer found. Take it out of PLACES, and correct ADR-0020 Amendment 1 and ICD-01")
                continue
            at = [round(COLUMN_X[0] + COLUMN_X[1] * i) for i in range(3 * ncols) if any(a <= COLUMN_X[0] + COLUMN_X[1] * i <= b for a, b, _ in got)]
            left = then.pop(name, [])
            wrong = bool(at) != column or bool(left) != why.startswith("stays")
            ok &= not wrong
            print(f"{'FAIL' if wrong else 'does NOT hold'}  {ncols} columns, level {level}, {name}: mast x " + ", ".join(f"{a} to {b}" for a, b, _ in got)
                  + (f"; pocket column at {at}" if at else "; no pocket column") + f". As decided: {', '.join(f'{a} to {b}' for a, b, _ in left) or 'none'}. {why}")
        for what, rest in (("as drawn", now), ("as decided", then)):
            if rest:
                ok = False
                print(f"FAIL {ncols} columns, level {level}, {what}: a place not in PLACES: {rest}")
        worst = places(ncols, level, limit=WORST, blocks=blocks[level], swap=swap)
        at = [x for i in range(3 * ncols) for x in [COLUMN_X[0] + COLUMN_X[1] * i] if any(a <= x <= b for a, b, _ in worst)]
        ok &= not at
        print(f"{'FAIL' if at else 'ok'}  {ncols} columns, level {level}, as decided, every tolerance against us (over {WORST:.2f} mm late): "
              + (", ".join(f"{a} to {b}" for a, b, _ in worst) or "none") + f"; pocket columns there: {at or 'none'}")
    return ok


def test(blocks):
    """The check bites: today's floor without the bridge is found at the first column, the bridge alone cures only position 7, and a hole nobody listed is seen."""
    d = decided(3)
    seams = {t: d[t] for t in d if t != "bin01"}
    assert any(a <= 36 <= b for a, b, _ in places(3, 0, blocks=blocks[0], swap=seams)), "without the bridge the first column passes"
    assert not any(a <= 36 <= b for a, b, _ in places(3, 0, blocks=blocks[0], swap={"bin01": d["bin01"]})), "the bridge does not cure the first column"
    assert len(named(3, 0, places(3, 0, blocks=blocks[0], swap={"bin01": d["bin01"]})).get("seam between bins", [])) >= 1, "seams pass with a 4.7 mm lead-in left"
    hole = {**d, "bin11": [np.array([(216.0, 101.0, 217.0, 100.0), (217.0, 100.0, 300.0, 100.0), (340.0, 100.0, 432.0, 100.0)])] * 3}
    got = named(3, 0, places(3, 0, blocks=blocks[0], swap=hole))
    assert None in got, f"an opening in another bin's floor is not seen: {got}"
    assert places(3, 1, blocks=blocks[1], omit=("lid1",)), "a lid left out over the lever is not seen"
    assert not places(3, 0, blocks=[]), "a place is reported where nothing stands over the band"
    print("ok  the check bites (5 planted faults)")


def main(argv):
    ok = True
    for ncols in (2, 3, 4):
        blocks = [blocked(ncols, lv) for lv in range(B.NZ)]
        ok &= report(ncols, blocks)
        if ncols == 3 and "--test" in argv:
            test(blocks)
    n = push()
    lock = json.loads((ROOT / "cad" / "manifest.lock.json").read_text())
    kg = 1.24e-6 * (lock["bin_shell_io"]["volume_mm3"] + 3 * lock["bin_tray"]["volume_mm3"] + lock["bin_lid_first"]["volume_mm3"])
    print(f"PUSH  {n[0]:.0f}, {n[1]:.0f}, {n[2]:.0f} N at screw efficiency 0.2, 0.3, 0.4 and 1.1 kg on the lift [derived from assumed: lift_current.py], against "
          f"{kg * 9.81:.0f} N, the empty input/output bin with trays and lid if printed solid [derived: manifest.lock.json, PLA 1.24]")
    f = bridge_figures()
    for k, v in f.items():
        print(f"BRIDGE  {k}: {v:.1f}")
    view = f["view: the same, the card 3.4 mm off along (all the walls allow)"]
    ok &= view >= 1.0 and f["light lost, whole card (%)"] <= 3.0 and BRIDGE_Y == B.ZH_Y
    print("home_raise: " + ("as listed" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
