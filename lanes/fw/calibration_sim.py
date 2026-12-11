#!/usr/bin/env python3
"""Calibration of pocket positions by touch, simulated across the unknowns (T-0098, ICD-03 section 6).

Nothing here needs hardware. The machine has one sensor that can find a pocket: the cup's contact switch
(ADR-0002). This script asks whether that switch, touching the 30-degree lead-in of a pocket's walls (finding
T-0057) from both sides, finds the pocket's centre well enough, and how long a first calibration of the MVP takes.

Two methods (ICD-03 section 6 b):
  * "reachable" (T-0210, the method ICD-03 now states): only the walls the head can touch. The reach (Y travel 0 to
    120, X to the last pocket column + 3.0) gets to one Y wall of every pocket, the one facing the land between the
    rows, and not to the last column's right-hand wall; the peel posts land before the lip on the first column's
    left-hand wall (finding T-0060), so that wall is never touched either. Where an axis has both walls the centre is
    their midpoint; where it has one, it is that wall less the half-width the cup sees there, `h_ref - r_eff`, with the
    cup's effective radius `r_eff` the median over every pocket that gave both X walls (finding T-0131). Every pocket
    of a bin with three or more measured then takes the bin's fit, which averages the one-wall reads. The camera
    bay (pocket 1, under the station) has no floor and is never touched.
  * "four walls" (T-0098, kept for the record and as the bound the reach costs): every wall touched, the centre the
    midpoint of opposite walls, a measured pocket keeping its own reading. The machine cannot run it.
  In both, per pocket measured: one touch on the land beside it (the wall top, which also sets the level's travel
  height, ICD-03 section 6 a row d), one on the floor at the nominal centre, then per wall a few touches stepping
  toward it until two land on the lead-in slope; the wall is where the line through them is 0.5 mm under the top.

What is unknown and swept (all [assumed]; the bench names which ones it measures):
  bin placement (shift, turn, print scale), each pocket's own print error, cup lip radius, the slope angle of each
  wall, how far the bellows gives on a slope (and how unequally on the two sides), touch noise (TH-H2).

Run:  python3 lanes/fw/calibration_sim.py            (writes nothing; prints the tables quoted in findings T-0098, T-0210)
      python3 lanes/fw/calibration_sim.py --quick    (40 builds a case instead of 200)
Needs numpy, and simulation/twin/movetime.py for the clock (which reads simulation/klipper/config/machine.cfg).
"""
from __future__ import annotations

import math
import random
import sys
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "simulation" / "twin"))
import movetime as MT  # noqa: E402

# ---- geometry, motion frame (ICD-01 sections 1 and 2; finding T-0057) -------------------------------------------
COLS, LEVELS = 9, 2
X0, PX, Y0, PY = 73.0, 72.0, 10.0, 97.0              # [derived] ICD-01 section 2
HALF_IN = {"x": 32.45, "y": 45.15}                    # pocket inside below the lead-in, half [derived] T-0057: 64.9, 90.3
LEAD = 2.5                                             # lead-in width per side [assumed] T-0057
LEAD_H = 2.5 / math.tan(math.radians(30))              # 4.33 mm tall at 30 deg from vertical [assumed] T-0057
WALL_TOP = 40.8                                        # above the bin's underside [measured in CAD] T-0057
FLOOR = 3.0                                            # [assumed] ICD-01
LIP_ABOVE_TOP = MT.LIMITS.plunge - (WALL_TOP - FLOOR)  # lip at travel height above the wall top: 41.3 - 37.8 = 3.5
CUP_R = 6.5                                            # 13 mm pad [verified via ADR-0002]; the real sealing lip is smaller
STATION, TRAYS, SCRATCH = 7, (10, 11, 12), (8, 9)      # by column [assumed] ICD-01 section 3 (T-0177; were 19, 28-30, 20-21)
BAY = 1                                                # the camera bay under the station: no floor [assumed] ICD-01 section 3
X_MAX = X0 + PX * (COLS - 1) + 3.0                     # 652: last pocket column + x_over [derived] machine.cfg, ICD-03 s5
Y_MAX = 120.0                                          # Y position_max [derived] ICD-03 section 5
STEP = 1.25                                            # search step, half the lead-in width: never steps over a slope
PAIR = 0.8                                             # second touch on the slope this far from the first
OFFSET_LIMIT = 3.0                                     # SET_POCKET_OFFSET limit [assumed] ICD-03


def pid(level: int, row: int, col: int) -> int:
    """Pocket id by column, ICD-01 section 2: 12 x bin column + 6 x level + 3 x row + k + 1, `col` = 3 x bin column + k
    (T-0227; this model numbered row by row before T-0177)."""
    bc, k = divmod(col, 3)
    return 2 * 3 * LEVELS * bc + 2 * 3 * level + 3 * row + k + 1


def where(p: int) -> tuple[int, int, int]:
    """(level, row, pocket column) of pocket id `p`: the inverse of `pid`."""
    bc, rest = divmod(p - 1, 2 * 3 * LEVELS)
    level, rest = divmod(rest, 2 * 3)
    row, k = divmod(rest, 3)
    return level, row, 3 * bc + k


# Pockets in place order (level, row, pocket column), the order this model has always drawn each pocket's errors in:
# a seed builds the same wall under either numbering, so every figure quoted from it stands (T-0227).
PLACES = [pid(level, row, col) for level in range(LEVELS) for row in (0, 1) for col in range(COLS)]


def nominal(p: int) -> tuple[float, float, int]:
    level, row, col = where(p)
    return X0 + PX * col + 0.0, Y0 + PY * row, level


def bin_of(p: int) -> tuple[int, int]:
    level, _, col = where(p)
    return level, col // 3


def bin_centre(b: tuple[int, int]) -> tuple[float, float]:
    return X0 + PX * (3 * b[1] + 1), Y0 + PY * 0.5


# ---- the unknowns ---------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Unknowns:
    shift_mm: float = 2.5          # bin placement, each axis, uniform +-: what the joints and the track rail allow [assumed]
    turn_deg: float = 0.3          # bin turned on the shelf [assumed]
    scale: float = 0.002           # print scale, each axis independently: TH-C1's +-0.20 mm per 100 mm
    pocket_sd: float = 0.05        # each pocket's own print error, sd [assumed]
    lip_r: tuple = (5.5, 6.5)      # real lip radius, uniform [assumed]: smaller than the pad
    angle_sd_deg: float = 2.0      # each wall's slope angle, sd around 30 deg [assumed]
    give_mm: tuple = (0.0, 0.3)    # how much lower than the surface the switch trips on a slope, uniform [assumed]
    give_diff_mm: float = 0.1      # how unequal that is between two opposite walls, uniform +- [assumed]
    touch_sd: float = 0.030        # TH-H2 pass
    wall_sd: float = 0.05          # each wall's own print error at its top edge, sd [assumed]
    top_sd: float = 0.3            # each bin's wall-top height against nominal, sd: print, shelf, sag [assumed]


@dataclass
class Wall:
    """One side of one pocket as built. `edge` is where its lead-in starts, from the pocket's true centre."""
    edge: float
    height: float                  # lead-in height (angle varies)
    give: float


@dataclass
class Pocket:
    p: int
    cx: float
    cy: float
    top: float                     # this pocket's wall top, above the bin's underside
    walls: dict                    # ("x", +1) -> Wall


class Machine:
    """The built wall: true pocket centres and walls, and a touch that reads them with noise."""

    def __init__(self, u: Unknowns, rng: random.Random):
        self.u, self.rng = u, rng
        self.lip_r = rng.uniform(*u.lip_r)
        self.bins = {}
        self.tops = {}
        for level in range(LEVELS):
            for bc in range(3):
                self.tops[(level, bc)] = WALL_TOP + rng.gauss(0, u.top_sd)
                sx = 1 + rng.uniform(-u.scale, u.scale)
                sy = 1 + rng.uniform(-u.scale, u.scale)
                self.bins[(level, bc)] = (rng.uniform(-u.shift_mm, u.shift_mm), rng.uniform(-u.shift_mm, u.shift_mm),
                                          math.radians(rng.uniform(-u.turn_deg, u.turn_deg)), sx, sy)
        self.pockets = {}
        for p in PLACES:
            x, y, _ = nominal(p)
            b = bin_of(p)
            bx, by = bin_centre(b)
            tx, ty, th, sx, sy = self.bins[b]
            lx, ly = (x - bx) * sx, (y - by) * sy
            cx = bx + tx + lx * math.cos(th) - ly * math.sin(th) + rng.gauss(0, u.pocket_sd)
            cy = by + ty + lx * math.sin(th) + ly * math.cos(th) + rng.gauss(0, u.pocket_sd)
            base_give = rng.uniform(*u.give_mm)
            walls = {}
            for ax in ("x", "y"):
                s = sx if ax == "x" else sy
                for side in (-1, 1):
                    ang = math.radians(30 + rng.gauss(0, u.angle_sd_deg))
                    h = LEAD / math.tan(ang)                  # the top edge is printed in XY; the foot moves with the angle
                    walls[(ax, side)] = Wall(edge=(HALF_IN[ax] + LEAD) * s + rng.gauss(0, u.wall_sd) - h * math.tan(ang), height=h,
                                             give=max(0.0, base_give + rng.uniform(-u.give_diff_mm, u.give_diff_mm) / 2))
            self.pockets[p] = Pocket(p, cx, cy, self.tops[b], walls)

    def touch(self, p: int, dx: float, dy: float) -> float:
        """CAL_TOUCH POCKET=p DX=dx DY=dy: cup over the nominal centre plus (dx, dy), touch once. Returns the height
        of the trip above the bin's underside (the service converts from the lift frame; same thing here)."""
        x, y, _ = nominal(p)
        pk = self.pockets[p]
        top = pk.top
        h = FLOOR
        give = 0.0
        for ax, off in (("x", x + dx - pk.cx), ("y", y + dy - pk.cy)):
            for side in (-1, 1):
                w = pk.walls[(ax, side)]
                q = side * off + self.lip_r - w.edge          # how far the lip's outer point is onto this wall's slope
                if q <= 0:
                    continue
                z = top if q >= LEAD else top - w.height + w.height * q / LEAD
                if z > h:
                    h, give = z, (w.give if q < LEAD else 0.0)
        return h - give + self.rng.gauss(0, self.u.touch_sd)


# ---- the service's method -------------------------------------------------------------------------------------
TOUCHES: list = []   # (pocket, dx, dy, height) log of the last calibration, for the clock


def touch(m: Machine, p: int, dx: float, dy: float) -> float:
    z = m.touch(p, dx, dy)
    TOUCHES.append((p, dx, dy, z))
    return z


REF_BELOW_TOP = 0.5     # the edge is taken where the slope is this far below the measured wall top


def h_ref(ax: str) -> float:
    """The drawing's half-width at the reference height, from the pocket's centre (finding T-0131's `h_ref`)."""
    return HALF_IN[ax] + LEAD - REF_BELOW_TOP * LEAD / LEAD_H


def start(ax: str, side: int) -> float:
    """Where the wall search starts along `ax`: the drawn cup's lip at mid-slope (27.2 mm in X, 39.9 mm in Y)."""
    return side * (HALF_IN[ax] + LEAD / 2 - CUP_R)


def in_reach(p: int, dx: float, dy: float) -> bool:
    """CAL_TOUCH's own check (machine.cfg): the point must lie inside the axes' travel, or it is refused
    `E_BAD_PARAMETER outside the reach`."""
    x, y, _ = nominal(p)
    return 0.0 <= x + dx <= X_MAX + 1e-6 and 0.0 <= y + dy <= Y_MAX + 1e-6


def post_lands(p: int, ax: str, side: int) -> bool:
    """The peel posts stand on the X axis 1 to 3 mm behind the lip (cad, finding T-0060). At an X wall with no pocket
    beyond it (the first column's left-hand wall, the last column's right-hand wall) a post meets the land before the
    lip reaches the lead-in: a wrong reading that looks right, so that wall is never touched."""
    col = where(p)[2]
    return ax == "x" and ((side < 0 and col == 0) or (side > 0 and col == COLS - 1))


def touchable(p: int, ax: str, side: int, reach: bool) -> bool:
    """May the job search this wall? Always, in the four-wall method; else only inside the reach and clear of the posts.
    The search can wander STEP x 8 = 10 mm from its start; a step outside the reach ends it (as a refusal would)."""
    if not reach:
        return True
    d = start(ax, side)
    return in_reach(p, d if ax == "x" else 0.0, d if ax == "y" else 0.0) and not post_lands(p, ax, side)


def classify(z: float, top: float) -> str:
    if z < top - LEAD_H - 1.0:
        return "floor"
    if z > top - 0.2:
        return "land"
    return "slope"


def land(m: Machine, p: int, reach: bool = True) -> float:
    """The wall top beside pocket p: the cup centred over the land to its right (DX = half the pitch), or to its left
    where the right is out of reach (the last column). The lip covers the 2.1 mm land whatever the pocket's offset, so
    this reads the land's top; the land shared with the next bin is the same height within the joint."""
    dx = PX / 2 if not reach or in_reach(p, PX / 2, 0.0) else -PX / 2
    return touch(m, p, dx, 0.0)


def edge(m: Machine, p: int, ax: str, side: int, top: float, prior: float = 0.0, reach: bool = True) -> float | None:
    """Where, along `ax` from the nominal centre, the lip meets this wall's slope REF_BELOW_TOP under the wall top.
    None if not found, or out of reach."""
    def at(s):
        dx, dy = (s, 0.0) if ax == "x" else (0.0, s)
        if reach and not in_reach(p, dx, dy):
            return None
        return touch(m, p, dx, dy)

    s = start(ax, side) + prior
    seen = []
    for _ in range(8):
        z = at(s)
        if z is None:
            return None
        kind = classify(z, top)
        if kind == "slope":
            seen.append((s, z))
            break
        s += side * STEP if kind == "floor" else -side * STEP
    if not seen:
        return None
    s1, z1 = seen[0]
    up = (z1 - (top - LEAD_H)) / LEAD_H              # 0 at the slope's foot, 1 at the top
    s2 = s1 - side * PAIR if up > 0.5 else s1 + side * PAIR
    z2 = at(s2)
    if z2 is None or classify(z2, top) != "slope":
        s2 = s1 + (s1 - s2)
        z2 = at(s2)
        if z2 is None or classify(z2, top) != "slope":
            return None
    if abs(z2 - z1) < 1e-6:
        return None
    zref = top - REF_BELOW_TOP
    return s1 + (zref - z1) * (s2 - s1) / (z2 - z1)


@dataclass
class Record:
    """What the job learned: wall tops and walls per pocket, the cup's effective radius."""
    tops: dict
    walls: dict
    r_eff: float = float("nan")


def measure_walls(m: Machine, rec: Record, p: int, reach: bool, prior=(0.0, 0.0)) -> None:
    """Steps 1 and 3 for one pocket: its wall top, then every wall the method may touch."""
    top = land(m, p, reach)
    rec.tops[p] = top
    rec.walls[p] = {(ax, side): (edge(m, p, ax, side, top, prior[i], reach) if touchable(p, ax, side, reach) else None)
                    for i, ax in enumerate(("x", "y")) for side in (-1, 1)}


def centre(rec: Record, p: int) -> tuple[float, float] | None:
    """Step 4: the pocket's offset from nominal. Both walls: their midpoint. One wall: that wall less `h_ref - r_eff`."""
    w = rec.walls[p]
    out = []
    for ax in ("x", "y"):
        a, b = w[(ax, -1)], w[(ax, 1)]
        if a is not None and b is not None:
            out.append((a + b) / 2)
        elif (a is not None or b is not None) and not math.isnan(rec.r_eff):
            side, s = (-1, a) if a is not None else (1, b)
            out.append(s - side * (h_ref(ax) - rec.r_eff))
        else:
            return None
    return out[0], out[1]


def r_eff_of(rec: Record) -> float:
    """The cup's effective radius at the reference height: half of each two-X-wall pocket's span against the drawing,
    the median over all of them (finding T-0131: a per-pocket radius was worse)."""
    spans = sorted(h_ref("x") - (w[("x", 1)] - w[("x", -1)]) / 2 for w in rec.walls.values()
                   if w[("x", -1)] is not None and w[("x", 1)] is not None)
    return spans[len(spans) // 2] if spans else float("nan")


def fit_bin(meas: dict, b) -> callable:
    """Affine map nominal -> true for one bin from its measured pockets (3 or more), or a shift-turn-scale map
    from two. Returns f(p) -> (dx, dy)."""
    bx, by = bin_centre(b)
    pts = [(nominal(p)[0] - bx, nominal(p)[1] - by, d) for p, d in meas.items()]
    if len(pts) == 1:
        d = pts[0][2]
        return lambda p: d
    if len(pts) == 2:
        (x1, y1, d1), (x2, y2, d2) = pts
        z1, z2 = complex(x1, y1), complex(x2, y2)
        w1, w2 = complex(x1 + d1[0], y1 + d1[1]), complex(x2 + d2[0], y2 + d2[1])
        a = (w2 - w1) / (z2 - z1)
        c = w1 - a * z1

        def f(p):
            z = complex(nominal(p)[0] - bx, nominal(p)[1] - by)
            w = a * z + c
            return (w - z).real, (w - z).imag
        return f
    A = np.array([[x, y, 1.0] for x, y, _ in pts])
    X = np.array([x + d[0] for x, _, d in pts])
    Y = np.array([y + d[1] for _, y, d in pts])
    cx, *_ = np.linalg.lstsq(A, X, rcond=None)
    cy, *_ = np.linalg.lstsq(A, Y, rcond=None)

    def g(p):
        x, y = nominal(p)[0] - bx, nominal(p)[1] - by
        return float(cx @ [x, y, 1]) - x, float(cy @ [x, y, 1]) - y
    return g


PLANS = {
    # which pockets of an ordinary storage bin are measured (row, col within the bin)
    "two corners": [(0, 0), (1, 2)],
    "three": [(0, 0), (0, 2), (1, 1)],
    "all six": [(r, c) for r in (0, 1) for c in (0, 1, 2)],
}


CHECK_MM = 0.5     # a measured pocket this far from where its bin's other pockets put it is measured again
RETRIES = 2


def check_bin(m: Machine, rec: Record, b, meas: dict, reach: bool) -> dict:
    """Throw out and re-measure any pocket whose edge was not found, is past the offset limit, or (with four or
    more measured) sits more than CHECK_MM from the fit of the others. A pocket still wrong after RETRIES is left
    out: the service reports it to the builder (and in the simulation it counts as a failed calibration)."""
    for _ in range(RETRIES + 1):
        bad = [p for p, d in meas.items() if d is None or max(abs(d[0]), abs(d[1])) > OFFSET_LIMIT]
        good = {p: d for p, d in meas.items() if p not in bad}
        if len(good) >= 4:
            for p in list(good):
                others = {q: d for q, d in good.items() if q != p}
                fx, fy = fit_bin(others, b)(p)
                if math.hypot(good[p][0] - fx, good[p][1] - fy) > CHECK_MM:
                    bad.append(p)
        if not bad:
            return meas
        for p in bad:
            measure_walls(m, rec, p, reach)
            meas[p] = centre(rec, p)
    return {p: d for p, d in meas.items() if d is not None}


def measure_agreed(m: Machine, rec: Record, t: int, reach: bool, first=None) -> tuple[float, float] | None:
    """A pocket with too few neighbours to be checked against a fit (a tray, its own part; the station bin's two
    scratch pockets) is measured until two readings agree within CHECK_MM, up to RETRIES more, and takes their mean;
    none agree, the job stops and names it (T-0210: a single misread wall otherwise passes silently, 3.3 mm on a tray
    at touch sd 0.070 and 1.4 mm on a scratch pocket at 0.100, in 200 builds)."""
    seen = [first] if first is not None else []
    for _ in range(RETRIES + 2):
        measure_walls(m, rec, t, reach)
        d = centre(rec, t)
        if d is None:
            continue
        for q in seen:
            if math.hypot(d[0] - q[0], d[1] - q[1]) <= CHECK_MM:
                return (d[0] + q[0]) / 2, (d[1] + q[1]) / 2
        seen.append(d)
    return None


def measured_ids(level: int, bc: int, plan: str) -> list[int]:
    """The pockets of a bin the plan measures, the camera bay swapped for the bin's next pocket with a floor (if any)."""
    ids = [pid(level, r, 3 * bc + c) for r, c in PLANS[plan]]
    if BAY in ids:
        spare = [pid(level, r, 3 * bc + c) for r in (0, 1) for c in range(3)]
        ids = [p for p in ids if p != BAY] + [q for q in spare if q not in ids and q != BAY][:1]
    return ids


LAST: dict = {}      # the last calibration's Record and level-height errors, for the Z table


def calibrate(m: Machine, plan: str, reach: bool = True) -> dict:
    """A full first calibration. Returns {pocket: (dx, dy)} as written with SET_POCKET_OFFSET."""
    TOUCHES.clear()
    rec = Record({}, {})
    out = {}
    bins = {}
    # steps 1 to 3 for every measured pocket (and the step e floor touch at the drawn centre)
    for level in range(LEVELS):
        for bc in range(3):
            b = (level, bc)
            ids = measured_ids(level, bc, plan)
            if b == bin_of(STATION):
                # the input/output bin: the trays are separate parts and each is measured; the station has no floor
                # and is never touched, so the bin is fitted from its two scratch pockets
                ids = list(SCRATCH)
                for t in TRAYS:
                    touch(m, t, 0.0, 0.0)
                    measure_walls(m, rec, t, reach)
            for p in ids:
                touch(m, p, 0.0, 0.0)                     # the floor, at the nominal centre
                measure_walls(m, rec, p, reach)
            bins[b] = ids
    rec.r_eff = r_eff_of(rec)
    # steps 4 and 5, per bin
    for b, ids in bins.items():
        level, bc = b
        if b == bin_of(STATION):
            for t in TRAYS:
                first = centre(rec, t)                 # the reading taken with the others, before r_eff was known
                out[t] = measure_agreed(m, rec, t, reach, first) if reach else first
        if reach and len(ids) < 4:                     # too few for check_bin's fit test: each must agree with itself
            meas = {p: measure_agreed(m, rec, p, reach, centre(rec, p)) for p in ids}
            meas = {p: d for p, d in meas.items() if d is not None} if all(meas.values()) else {}
        else:
            meas = check_bin(m, rec, b, {p: centre(rec, p) for p in ids}, reach)
        f = fit_bin(meas, b)
        fitted = reach and len(meas) >= 3
        for r in (0, 1):
            for c in range(3):
                p = pid(level, r, 3 * bc + c)
                if p in TRAYS or p == BAY:
                    continue
                # four walls: a measured pocket keeps its own reading; reachable: every pocket takes the bin's fit
                out[p] = meas[p] if p in meas and not fitted else f(p)
                if p not in ids and p != STATION:
                    touch(m, p, *out[p])              # every other pocket's floor, at its new centre
    # step d: each level's travel height from its highest measured wall top; the error against the true highest top
    # is how far the lip's 3.5 mm clearance over the wall tops is off
    LAST["rec"] = rec
    LAST["dz_err"] = [max(z for p, z in rec.tops.items() if nominal(p)[2] == level)
                      - max(m.tops[(level, bc)] for bc in range(3)) for level in range(LEVELS)]
    return out


def errors(m: Machine, cal: dict, station: bool = False, axis: str | None = None) -> list[float]:
    """Distance between where the firmware will now send the cup and the pocket's true centre, every pocket that
    holds cards (or, with `station`, the photo station alone: it needs only to hold the card in the camera's view).
    With `axis` "x" or "y", that component's size alone."""
    errs = []
    for p, d in cal.items():
        if (p == STATION) != station:
            continue
        if d is None:
            errs.append(float("inf"))
            continue
        x, y, _ = nominal(p)
        pk = m.pockets[p]
        ex, ey = x + d[0] - pk.cx, y + d[1] - pk.cy
        errs.append(abs(ex) if axis == "x" else abs(ey) if axis == "y" else math.hypot(ex, ey))
    return errs


# ---- the clock ------------------------------------------------------------------------------------------------
def clock(touches) -> tuple[float, int]:
    """Seconds for the logged touches: travel at travel height between touch points (level changes in the well),
    the touch down (found at touch_fast, measured at the touch speed: T-0137), and the rise back up. Plus one HOME
    at the start. T-0098's 25 minutes were charged at the touch speed all the way down, before T-0137."""
    t = MT.home_s()
    at = (0.0, 0.0, LEVELS - 1)
    for p, dx, dy, z in touches:
        x, y, level = nominal(p)
        to = (x + dx, y + dy, level)
        t += MT.travel_s(at, to)
        drop = LIP_ABOVE_TOP + (WALL_TOP - z)
        t += MT.touch_travel_s(drop) + MT.lift_s(drop)   # CAL_TOUCH is TOUCH from travel height (T-0137's two-step)
        at = to
    return t, len(touches)


def run(plan: str, u: Unknowns, trials: int, seed: int = 1, reach: bool = True) -> dict:
    rng = random.Random(seed)
    worst, wx, wy, wz, st, secs, n, fails, offs = [], [], [], [], [], [], [], 0, 0
    for _ in range(trials):
        m = Machine(u, rng)
        cal = calibrate(m, plan, reach)
        e = errors(m, cal)
        truth_past = any(max(abs(nominal(p)[0] - m.pockets[p].cx), abs(nominal(p)[1] - m.pockets[p].cy)) > OFFSET_LIMIT
                         for p in cal)
        offs += truth_past
        if any(math.isinf(v) for v in e) or any(d is not None and max(map(abs, d)) > OFFSET_LIMIT for d in cal.values()):
            fails += 1
            continue
        worst.append(max(e))
        wx.append(max(errors(m, cal, axis="x")))
        wy.append(max(errors(m, cal, axis="y")))
        wz.append(max(abs(v) for v in LAST["dz_err"]))
        st.append(errors(m, cal, station=True)[0])
        s, k = clock(TOUCHES)
        secs.append(s)
        n.append(k)

    def q(v, f):
        v = sorted(v)
        return v[min(len(v) - 1, int(f * (len(v) - 1)))] if v else float("nan")
    return {
        "plan": plan, "trials": trials, "failed": fails, "truth_past_limit": offs,
        "median_worst": q(worst, 0.5), "p95_worst": q(worst, 0.95), "max_worst": q(worst, 1.0),
        "x_p95": q(wx, 0.95), "y_p95": q(wy, 0.95), "z_p95": q(wz, 0.95), "z_max": q(wz, 1.0),
        "minutes": sum(secs) / len(secs) / 60 if secs else float("nan"),
        "touches": sum(n) / len(n) if n else float("nan"),
        "station_max": max(st) if st else float("nan"),
    }


def main(trials: int = 200) -> None:
    base = Unknowns()
    print(f"Lip above wall top at travel height: {LIP_ABOVE_TOP:.1f} mm; lead-in {LEAD} x {LEAD_H:.2f} mm; "
          f"{trials} builds a case\n")
    hdr = (f"{'':<36} {'median':>7} {'p95':>7} {'max':>7} {'X p95':>6} {'Y p95':>6} {'Z p95':>6} {'Z max':>6} "
           f"{'failed':>6} {'>3.0':>5} {'touch':>6} {'min':>5} {'station':>7}")

    def row(name, r):
        print(f"{name:<36} {r['median_worst']:7.3f} {r['p95_worst']:7.3f} {r['max_worst']:7.3f} {r['x_p95']:6.3f} "
              f"{r['y_p95']:6.3f} {r['z_p95']:6.3f} {r['z_max']:6.3f} {r['failed']:6d} {r['truth_past_limit']:5d} "
              f"{r['touches']:6.0f} {r['minutes']:5.1f} {r['station_max']:7.2f}")

    print("1. Methods and plans, unknowns at their assumed ranges. Worst pocket error per calibration (mm); X, Y: the")
    print("   worst pocket's error along that axis; Z: the worst level's travel height against its true highest wall")
    print("   top; failed: the job stops; >3.0: builds where a pocket's TRUE offset is past SET_POCKET_OFFSET's limit")
    print(hdr)
    for reach in (True, False):
        for plan in PLANS:
            row(f"{'reachable' if reach else 'four walls (cannot run)'}, {plan}", run(plan, base, trials, reach=reach))

    print("\n2. Sweeps, reachable walls, plan 'all six' (one unknown pushed, the rest as above)")
    sweeps = [
        ("assumed", base),
        ("touch sd 0.050 (TH-H2 fail line)", replace(base, touch_sd=0.050)),
        ("touch sd 0.070", replace(base, touch_sd=0.070)),
        ("touch sd 0.100", replace(base, touch_sd=0.100)),
        ("bellows give unequal +-0.3", replace(base, give_diff_mm=0.3)),
        ("bellows give unequal +-0.6", replace(base, give_diff_mm=0.6)),
        ("bellows give unequal +-1.2", replace(base, give_diff_mm=1.2)),
        ("bellows give 0 to 0.6", replace(base, give_mm=(0.0, 0.6))),
        ("lip radius 4.0 to 6.5", replace(base, lip_r=(4.0, 6.5))),
        ("the drawn cup, lip 5.2", replace(base, lip_r=(5.2, 5.2))),
        ("wall tops sd 0.8 (sagging shelf)", replace(base, top_sd=0.8)),
        ("slope angle sd 5 deg", replace(base, angle_sd_deg=5.0)),
        ("pocket print error sd 0.15", replace(base, pocket_sd=0.15)),
        ("bin shift +-2.0", replace(base, shift_mm=2.0)),
        ("bin shift +-3.5 (past the limit)", replace(base, shift_mm=3.5)),
        ("bin turn +-0.5 deg", replace(base, turn_deg=0.5)),
        ("bin turn +-1.0 deg", replace(base, turn_deg=1.0)),
        ("print scale +-0.5 %", replace(base, scale=0.005)),
    ]
    print(hdr)
    for name, u in sweeps:
        row(name, run("all six", u, trials))

    print("\n3. One bin again (reachable walls, plan 'all six', after a bin is taken off and put back)")
    rng = random.Random(7)
    m = Machine(base, rng)
    cal_all = calibrate(m, "all six")
    r_eff = LAST["rec"].r_eff
    TOUCHES.clear()
    rec = Record({}, {}, r_eff)                      # the cup's radius is the machine's: kept from the first calibration
    for r_, c_ in PLANS["all six"]:
        p = pid(0, r_, 3 + c_)
        touch(m, p, 0.0, 0.0)
        measure_walls(m, rec, p, True)
    s, k = clock(TOUCHES)
    print(f"{k} touches, {s / 60:.1f} min including a HOME (r_eff {r_eff:.2f} mm kept; {len(cal_all)} offsets before)")


if __name__ == "__main__":
    main(40 if "--quick" in sys.argv else 200)
