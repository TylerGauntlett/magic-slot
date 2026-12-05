#!/usr/bin/env python3
"""Calibration of pocket positions by touch, simulated across the unknowns (T-0098, ICD-03 section 6).

Nothing here needs hardware. The machine has one sensor that can find a pocket: the cup's contact switch
(ADR-0002). This script asks whether that switch, touching the 30-degree lead-in of a pocket's walls (finding
T-0057) from both sides, finds the pocket's centre well enough, and how long a first calibration of the MVP takes.

The method (written out in ICD-03 section 6):
  * per pocket measured, one touch on the floor at the nominal centre, then for each of the four walls a few touches
    with the cup offset toward that wall until two land on the lead-in slope; the point where the slope reaches its
    mid height, found on both opposite walls, gives the centre as their midpoint. The cup's lip radius, the
    bellows' give on a slope and the slope's height all appear on both sides and cancel;
  * per bin, the measured pockets give the bin's real position; every pocket of the bin is computed from it and
    written to the firmware with SET_POCKET_OFFSET.

What is unknown and swept (all [assumed]; the bench names which ones it measures):
  bin placement (shift, turn, print scale), each pocket's own print error, cup lip radius, the slope angle of each
  wall, how far the bellows gives on a slope (and how unequally on the two sides), touch noise (TH-H2).

Run:  python3 lanes/fw/calibration_sim.py            (writes nothing; prints the tables quoted in finding T-0098)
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
STATION, TRAYS, SCRATCH = 19, (28, 29, 30), (20, 21)   # [assumed] ICD-01 section 3
STEP = 1.25                                            # search step, half the lead-in width: never steps over a slope
PAIR = 0.8                                             # second touch on the slope this far from the first
OFFSET_LIMIT = 3.0                                     # SET_POCKET_OFFSET limit [assumed] ICD-03


def pid(level: int, row: int, col: int) -> int:
    return level * 2 * COLS + row * COLS + col + 1


def nominal(p: int) -> tuple[float, float, int]:
    level, row, col = (p - 1) // (2 * COLS), ((p - 1) // COLS) % 2, (p - 1) % COLS
    return X0 + PX * col + 0.0, Y0 + PY * row, level


def bin_of(p: int) -> tuple[int, int]:
    level, col = (p - 1) // (2 * COLS), (p - 1) % COLS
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
        for p in range(1, 2 * COLS * LEVELS + 1):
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


def classify(z: float, top: float) -> str:
    if z < top - LEAD_H - 1.0:
        return "floor"
    if z > top - 0.2:
        return "land"
    return "slope"


def land(m: Machine, p: int) -> float:
    """The wall top beside pocket p: the cup centred over the land to its right (DX = half the pitch). The lip
    covers the 2.1 mm land whatever the pocket's offset, so this reads the land's top. For the last column of a
    bin it touches the land shared with the next bin, which is the same height within the joint."""
    return touch(m, p, PX / 2, 0.0)


def edge(m: Machine, p: int, ax: str, side: int, top: float, prior: float = 0.0) -> float | None:
    """Where, along `ax` from the nominal centre, the lip meets this wall's slope REF_BELOW_TOP under the wall top.
    None if not found."""
    def at(s):
        return touch(m, p, s if ax == "x" else 0.0, s if ax == "y" else 0.0)

    s = side * (HALF_IN[ax] + LEAD / 2 - CUP_R) + prior
    seen = []
    for _ in range(8):
        z = at(s)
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
    if classify(z2, top) != "slope":
        s2 = s1 + (s1 - s2)
        z2 = at(s2)
        if classify(z2, top) != "slope":
            return None
    if abs(z2 - z1) < 1e-6:
        return None
    zref = top - REF_BELOW_TOP
    return s1 + (zref - z1) * (s2 - s1) / (z2 - z1)


def measure_pocket(m: Machine, p: int, prior=(0.0, 0.0)) -> tuple[float, float] | None:
    """The pocket's centre offset from nominal, (dx, dy), from its four walls."""
    top = land(m, p)
    out = []
    for i, ax in enumerate(("x", "y")):
        a, b = edge(m, p, ax, -1, top, prior[i]), edge(m, p, ax, +1, top, prior[i])
        if a is None or b is None:
            return None
        out.append((a + b) / 2)
    return out[0], out[1]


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


def check_bin(m: Machine, b, meas: dict) -> dict:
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
            meas[p] = measure_pocket(m, p)
    return {p: d for p, d in meas.items() if d is not None}


def calibrate(m: Machine, plan: str) -> dict:
    """A full first calibration. Returns {pocket: (dx, dy)} as written with SET_POCKET_OFFSET."""
    TOUCHES.clear()
    out = {}
    for level in range(LEVELS):
        for bc in range(3):
            b = (level, bc)
            ids = [pid(level, r, 3 * bc + c) for r, c in PLANS[plan]]
            if b == bin_of(STATION):
                # the input/output bin: the trays are separate parts and each is measured; the station has no floor
                # and is never touched, so the bin is fitted from its two scratch pockets
                ids = list(SCRATCH)
                for t in TRAYS:
                    touch(m, t, 0.0, 0.0)
                    out[t] = measure_pocket(m, t)
            meas = {}
            for p in ids:
                touch(m, p, 0.0, 0.0)                     # the floor, at the nominal centre
                meas[p] = measure_pocket(m, p)
            meas = check_bin(m, b, meas)
            f = fit_bin(meas, b)
            for r in (0, 1):
                for c in range(3):
                    p = pid(level, r, 3 * bc + c)
                    if p in TRAYS:
                        continue
                    out[p] = meas[p] if p in meas else f(p)   # a measured pocket keeps its own measurement
                    if p not in ids and p != STATION:
                        touch(m, p, *out[p])              # every other pocket's floor, at its new centre
    return out


def errors(m: Machine, cal: dict, station: bool = False) -> list[float]:
    """Distance between where the firmware will now send the cup and the pocket's true centre, every pocket that
    holds cards (or, with `station`, the photo station alone: it needs only to hold the card in the camera's view)."""
    errs = []
    for p, d in cal.items():
        if (p == STATION) != station:
            continue
        if d is None:
            errs.append(float("inf"))
            continue
        x, y, _ = nominal(p)
        pk = m.pockets[p]
        errs.append(math.hypot(x + d[0] - pk.cx, y + d[1] - pk.cy))
    return errs


# ---- the clock ------------------------------------------------------------------------------------------------
def clock(touches) -> tuple[float, int]:
    """Seconds for the logged touches: travel at travel height between touch points (level changes in the well),
    the touch down at the touch speed, and the rise back up. Plus one HOME at the start."""
    t = MT.home_s()
    at = (0.0, 0.0, LEVELS - 1)
    for p, dx, dy, z in touches:
        x, y, level = nominal(p)
        to = (x + dx, y + dy, level)
        t += MT.travel_s(at, to)
        drop = LIP_ABOVE_TOP + (WALL_TOP - z)
        t += MT.touch_s(drop) + MT.lift_s(drop)
        at = to
    return t, len(touches)


def run(plan: str, u: Unknowns, trials: int, seed: int = 1) -> dict:
    rng = random.Random(seed)
    worst, st, secs, n, fails = [], [], [], [], 0
    for _ in range(trials):
        m = Machine(u, rng)
        cal = calibrate(m, plan)
        e = errors(m, cal)
        if any(math.isinf(v) for v in e):
            fails += 1
            continue
        worst.append(max(e))
        st.append(errors(m, cal, station=True)[0])
        s, k = clock(TOUCHES)
        secs.append(s)
        n.append(k)
    worst.sort()
    return {
        "plan": plan, "trials": trials, "failed": fails,
        "median_worst": worst[len(worst) // 2] if worst else float("nan"),
        "p95_worst": worst[int(0.95 * (len(worst) - 1))] if worst else float("nan"),
        "max_worst": worst[-1] if worst else float("nan"),
        "minutes": sum(secs) / len(secs) / 60 if secs else float("nan"),
        "touches": sum(n) / len(n) if n else float("nan"),
        "station_max": max(st) if st else float("nan"),
    }


def main() -> None:
    trials = 200
    base = Unknowns()
    print(f"Lip above wall top at travel height: {LIP_ABOVE_TOP:.1f} mm; lead-in {LEAD} x {LEAD_H:.2f} mm\n")
    print("1. Plans, unknowns at their assumed ranges (worst pocket error per calibration, mm)")
    print(f"{'plan':<12} {'median':>7} {'p95':>7} {'max':>7} {'failed':>7} {'touches':>8} {'minutes':>8} {'station max':>12}")
    for plan in PLANS:
        r = run(plan, base, trials)
        print(f"{plan:<12} {r['median_worst']:7.3f} {r['p95_worst']:7.3f} {r['max_worst']:7.3f} {r['failed']:7d} "
              f"{r['touches']:8.0f} {r['minutes']:8.1f} {r['station_max']:12.2f}")

    print("\n2. Sweeps on plan 'all six', the plan chosen (one unknown pushed, the rest as above)")
    sweeps = [
        ("touch sd 0.050 (TH-H2 fail line)", replace(base, touch_sd=0.050)),
        ("touch sd 0.070", replace(base, touch_sd=0.070)),
        ("touch sd 0.100", replace(base, touch_sd=0.100)),
        ("bellows give unequal +-0.3", replace(base, give_diff_mm=0.3)),
        ("bellows give unequal +-0.6", replace(base, give_diff_mm=0.6)),
        ("bellows give unequal +-1.2", replace(base, give_diff_mm=1.2)),
        ("lip radius 4.0 to 6.5", replace(base, lip_r=(4.0, 6.5))),
        ("wall tops sd 0.8 (sagging shelf)", replace(base, top_sd=0.8)),
        ("slope angle sd 5 deg", replace(base, angle_sd_deg=5.0)),
        ("pocket print error sd 0.15", replace(base, pocket_sd=0.15)),
        ("bin shift +-3.5 (past the limit)", replace(base, shift_mm=3.5)),
        ("bin turn +-1.0 deg", replace(base, turn_deg=1.0)),
        ("print scale +-0.5 %", replace(base, scale=0.005)),
    ]
    print(f"{'case':<36} {'median':>7} {'p95':>7} {'max':>7} {'failed':>7}")
    for name, u in sweeps:
        r = run("all six", u, trials)
        print(f"{name:<36} {r['median_worst']:7.3f} {r['p95_worst']:7.3f} {r['max_worst']:7.3f} {r['failed']:7d}")

    print("\n3. One bin again (plan 'all six', after a bin is taken off and put back)")
    rng = random.Random(7)
    m = Machine(base, rng)
    TOUCHES.clear()
    b = (0, 1)
    meas = {}
    for r_, c_ in PLANS["all six"]:
        p = pid(0, r_, 3 + c_)
        touch(m, p, 0.0, 0.0)
        meas[p] = measure_pocket(m, p)
    s, k = clock(TOUCHES)
    print(f"{k} touches, {s / 60:.1f} min including a HOME")


if __name__ == "__main__":
    main()
