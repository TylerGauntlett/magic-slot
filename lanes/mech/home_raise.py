#!/usr/bin/env python3
"""Where HOME's first raise meets a part before the lift's home switch trips (T-0464, ADR-0020 Amendment 1).

HOME raises the lift wherever the cart was left, until the switch's lever has been pushed down by what is above it: 1.0 mm over travel
height where the ceiling is flush. The band the switch rides on meets the same ceiling 1.9 mm over travel height. So where the ceiling
over the LEVER is more than 0.9 mm higher than the ceiling over the BAND, the band arrives first and the motor pushes on.

This file reads the drawn wall (cad/parts/bin_shell.py wall_assembly(), through _zhome_line.py) and gives, for a wall of two, three and
four columns and both levels, every stretch of the mast's x where that happens. A raise from any touch passes travel height on its way, at the same x, so
one answer covers both. In the well the band meets nothing on any level, and the switch trips on the stop at the tower's top.

Two places are left, neither at a pocket column, each with the reason it stays (PLACES). The run fails when a place turns up that is not in
PLACES, when one of them reaches a pocket column, and when one is no longer found (then the list is out of date: take it out). Position 7's open
floor and the seams between bins were two more until T-0465 drew the bridge and the 1.0 mm lead-ins; `--test` puts them back and wants them found.

    python3 lanes/mech/home_raise.py          the places, as drawn; about 1 min; needs build123d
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

# What is known not to hold: {name: (level, why it stays)}. None is at a pocket column.
PLACES = {
    "tower crossing": (0, "the cart between the well and the first column. The push is the lift motor's own, see PUSH below; HOME then fails and the cart is slid by hand"),
    "tower's seam": (1, "a hair's breadth of track, no pocket column, and the lids lie loose"),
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


def columns_in(ncols, found):
    """The pocket columns' x inside the stretches `found`."""
    return [round(x) for i in range(3 * ncols) for x in [COLUMN_X[0] + COLUMN_X[1] * i] if any(a <= x <= b for a, b, _ in found)]


def name_of(level, x0, x1):
    """The PLACES entry a stretch belongs to; None for one that is not listed."""
    if level == B.NZ - 1:
        return "tower's seam" if 15 < x0 and x1 < 26 else None
    return "tower crossing" if x1 <= 27 else None


def named(level, found):
    out = {}
    for x0, x1, late in found:
        out.setdefault(name_of(level, x0, x1), []).append((x0, x1, late))
    return out


def _station_x():
    (_, _, i, _), _ = B.station_pockets()
    return B.POCKET_X[i] - PS.OPEN_X, B.POCKET_X[i] + PS.OPEN_X


PS_X0, PS_X1 = _station_x()


def floor(col, left, right, opening=None):
    """Column `col`'s bin floor over the lever as `Z.ceiling(swap=...)` takes it: flat, with lead-ins `left` and `right` mm deep and, if
    given, an `opening` (x0, x1) led in 4.7 mm at both its edges. For planting faults."""
    p, x0, x1, far = B.H, col * B.W, (col + 1) * B.W, B.ZH_FAR
    line = [(x0, p + left, x0 + left, p)]
    at = x0 + left
    if opening:
        line += [(at, p, opening[0] - far, p), (opening[0] - far, p, opening[0], p + far), (opening[1], p + far, opening[1] + far, p)]
        at = opening[1] + far
    line += [(at, p, x1 - right, p), (x1 - right, p, x1, p + right)]
    return [np.array(line)] * len(Z.Y_SAMPLES)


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
        now = named(level, places(ncols, level, blocks=blocks[level]))
        for name, (lv, why) in PLACES.items():
            if lv != level:
                continue
            got = now.pop(name, None)
            if got is None:
                ok = False
                print(f"FAIL {ncols} columns, level {level}: {name}: no longer found. Take it out of PLACES, and correct ADR-0020 Amendment 1 and ICD-01")
                continue
            at = columns_in(ncols, got)
            ok &= not at
            print(f"{'FAIL' if at else 'does NOT hold'}  {ncols} columns, level {level}, {name}: mast x " + ", ".join(f"{a} to {b}" for a, b, _ in got)
                  + (f"; pocket column at {at}" if at else "; no pocket column") + f". Stays: {why}")
        if now:
            ok = False
            print(f"FAIL {ncols} columns, level {level}: a place not in PLACES: {now[None]}; pocket columns there: {columns_in(ncols, now[None]) or 'none'}")
        worst = places(ncols, level, limit=WORST, blocks=blocks[level])
        at = columns_in(ncols, worst)
        ok &= not at
        print(f"{'FAIL' if at else 'ok'}  {ncols} columns, level {level}, every tolerance against us (over {WORST:.2f} mm late): "
              + (", ".join(f"{a} to {b}" for a, b, _ in worst) or "none") + f"; pocket columns there: {at or 'none'}")
    return ok


def test(blocks):
    """The check bites: the two faults T-0465 drew away are found when put back, each by itself, and so is a hole nobody listed."""
    lead, far = B.ZH_LEAD, B.ZH_FAR
    found = lambda **swap: places(3, 0, blocks=blocks[0], swap=swap)
    unlisted = lambda got: named(0, got).get(None, [])
    drawn = found()
    assert found(bin01=floor(0, far, lead)) == drawn, "the planted floor is not the drawn one"
    got = found(bin01=floor(0, far, lead, opening=(PS_X0, PS_X1)))
    assert 36 in columns_in(3, got) and unlisted(got), "without the bridge the first column passes"
    got = unlisted(found(bin01=floor(0, far, far), bin11=floor(1, far, lead)))
    assert got and all(230 < a and b < 243 for a, b, _ in got), f"a seam with 4.7 mm lead-ins is not found: {got}"
    assert 252 in columns_in(3, unlisted(found(bin11=floor(1, lead, lead, opening=(220.0, 280.0))))), "an opening in another bin's floor is not seen"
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
