#!/usr/bin/env python3
"""ICD-03 section 6 (b)'s calibration on simulated built walls: the job that runs, not a model of it (T-0260).

Until T-0260 this file was fw's own model of the method (T-0098, T-0210): its own geometry, its own touch, its own fit.
That made three statements of one procedure (this model, the twin's `simulation/twin/calibrate.py`, and ICD-03), and
the three disagreed at the edges: at touch sd 0.070 this model's worst pocket of 200 builds was 0.531 mm and the
twin's 0.490. The model is retired. Its last version is in git at commit 1dea2804 (`git show
1dea2804:lanes/fw/calibration_sim.py`), with T-0098's four-wall comparison, which the machine cannot run.

What this file is now: a runner. It builds walls off their drawing in the twin (`simulation/twin/as_built.py`, the
unknowns this model used to sweep), runs a calibration job on each through the twin's commands, and judges the
offsets the twin holds afterwards against the twin's ground truth. Two jobs:

  * `service` (the default): `software/service/calibration.py`, the job the machine runs (T-0226) and the one ICD-03
    section 6 (b) states, command by command. Wall tops, then levels, then floors and walls; trays read until two
    readings agree.
  * `twin`: `simulation/twin/calibrate.Job`, the reference the sim lane sweeps in CI (`test_calibration.py` pins the
    bar's limits on it) and the one replayed through real Klipper (`simulation/e2e`). It differs from the service's
    in the three ways ICD-03 section 6 (b), "The two runners", names: it sends `HOME` and `MEASURE_WALL` itself; it
    touches each pocket's wall top just before its floor and sets the levels after every pocket is measured; and it
    reads a tray once and keeps that reading.

`--compare` runs both on the same walls and fails if they disagree by more than BAND_MM on any statistic it prints:
that is the test that the stated procedure and the swept reference give the same answer. CI runs it: `sim twin`, from
`simulation/twin/test_icd.py` (T-0293).

Run:  python3 lanes/fw/calibration_sim.py                    the sweep table, 200 walls a case, the service's job
      python3 lanes/fw/calibration_sim.py --quick            40 walls a case
      python3 lanes/fw/calibration_sim.py --job twin         the twin's reference job instead
      python3 lanes/fw/calibration_sim.py --touch-sd 0.062 --give-diff 0.4     one case: TH-H5's re-run at measured values
      python3 lanes/fw/calibration_sim.py --compare          both jobs, assumed case and the two pinned limits; exit 1 if apart
      python3 lanes/fw/calibration_sim.py --one-bin          one bin again: touches, minutes, and its accuracy with its own r and the wall's
      python3 lanes/fw/calibration_sim.py --stored           the same walls with 0 to 109 cards in every pocket: what the touches land on
Standard library only (the twin's own); writes nothing. Every figure it prints is [computed from assumed].
"""
from __future__ import annotations

import argparse
import math
import sys
from dataclasses import replace
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "simulation" / "twin"), str(ROOT / "software" / "service")]

import calibrate as C  # noqa: E402
import calibration as S  # noqa: E402  software/service/calibration.py
import params as P  # noqa: E402
import sweeps  # noqa: E402
import twin as T  # noqa: E402

BAR_MM = 0.5         # ICD-03 section 6 (b) step 5's bar, as simulation/twin/test_calibration.py WORST_MM
BAND_MM = 0.06       # [assumed] --compare: the two jobs agree when every statistic is within this. Their difference is
                     # the order (levels first) and the trays' re-reads, so they draw different touch noise. On 200 walls
                     # they are within 0.03 mm (T-0516)
STATION_BAND_MM = 0.15   # [assumed] the station is fitted from two scratch pockets, so its worst swings more (0.73 against 0.63 at the
                         # assumed errors); its bar is 1.0 mm


def build(errors, noise: float, seed: int, columns: int = 3) -> T.Twin:
    """One built wall, exactly as `test_calibration.py` builds it (layout, no random faults, no placing error)."""
    return T.Twin(layout=P.ENCLOSED_LAYOUT, wall=P.Wall(columns), build=errors, build_seed=seed,
                  params=P.Params(faults=P.FaultRates(), touch_noise_mm=noise, place_error_mm=0.0, seed=seed))


def store(t: T.Twin, cards: int) -> T.Twin:
    """`cards` in every storage and scratch pocket; the trays stay empty (T-0405). By hand, past the capacity too."""
    for p, pocket in t.pockets.items():
        if p not in t.layout.trays:
            pocket.capacity = max(pocket.capacity, cards)
            t.load(p, ["card"] * cards)
    return t


def landed(t: T.Twin) -> dict:
    """Counts, from here on, what each accepted `CAL_TOUCH` in a storage or scratch pocket lands on, by the twin's ground
    truth: (which touch, on what) -> times. Which: `top` (the land beside it), `centre`, `wall` (a wall's search). On
    what: `inside` (the pile, or the bare floor where there is none), `slope`, `land`."""
    out: dict = {}
    plain = t.cal_touch

    def cal_touch(pid, dx, dy):
        z = plain(pid, dx, dy)
        if pid not in t.layout.trays:
            pile = len(t.pockets[pid].stack) * P.CARD_THICKNESS_MM
            which = "top" if abs(dx) == P.PITCH_X_MM / 2 else "wall" if dx or dy else "centre"
            on = next((n for n, h in (("inside", pile), ("land", C.LAND_ABOVE_FLOOR)) if abs(t._surface_mm - h) < 1e-3), "slope")
            out[which, on] = out.get((which, on), 0) + 1
        return z
    t.cal_touch = cal_touch
    return out


def stored(walls: int, job: str = "service", counts=(0, 1, 50, 100, 102, 103, 106, 109, 110, 112), errors=None) -> dict:
    """T-0405: the same built walls with `counts` cards in every storage and scratch pocket: whether a pile changes the
    offsets sent, the touches or the time, and what the touches land on (per pocket measured)."""
    empty, out = {}, {}
    print(f"cards in every pocket, the {job} job, {walls} walls: per pocket, touches that land on what lies in it / its slopes / the land")
    for n in counts:
        r = {"stops": 0, "moved": 0, "over": 0, "touches": 0, "minutes": 0.0, "no_trigger": 0, "on": {}}
        pockets = 0
        for seed in range(walls):
            t = store(build(errors or sweeps.BASE, 0.030, seed), n)
            on = landed(t)
            try:
                rec = run_job(t, job)
            except C.CalibrationStopped:
                r["stops"] += 1
                continue
            if n == 0:
                empty[seed] = rec.offsets
            r["moved"] += rec.offsets != empty.get(seed)
            r["over"] += max(v for p, v in C.errors(t).items() if p != t.layout.station[0]) > BAR_MM
            r["touches"] += rec.touches
            r["minutes"] += t.clock_s / 60
            r["no_trigger"] += len(rec.probe_errors)
            pockets += sum(p not in t.layout.trays for p in t.pockets)
            for k, v in on.items():
                r["on"][k] = r["on"].get(k, 0) + v
        done = walls - r["stops"]
        r["on"] = {k: v / pockets for k, v in r["on"].items()} if pockets else {}
        r["touches"], r["minutes"] = (r["touches"] / done, r["minutes"] / done) if done else (math.nan, math.nan)
        out[n] = r
        by = {o: sum(v for (_, on), v in r["on"].items() if on == o) for o in ("inside", "slope", "land")}
        print(f"{n:4d} cards ({n * P.CARD_THICKNESS_MM:5.2f} mm): {r['stops']} stopped, {r['moved']} walls with other offsets than "
              f"empty, {r['over']} over the bar; {r['touches']:.0f} touches, {r['minutes']:.1f} min, {r['no_trigger']} no trigger; "
              f"{by['inside']:.2f} / {by['slope']:.2f} / {by['land']:.2f}")
    return out


def run_job(t: T.Twin, job: str) -> C.Record:
    if job == "twin":
        return C.Job(t).run()                  # sends HOME and MEASURE_WALL itself
    t.home()                                   # the service has homed and counted the wall before any job (T-0226)
    t.measure_wall()
    return S.Job(t).run()


def axis_errors(t: T.Twin) -> dict:
    """pocket -> (|x error|, |y error|) of the offsets the twin holds, against where the pocket really is."""
    out = {}
    for p in sorted(set(t.pockets) | set(t.layout.station[:1])):
        dx, dy = t.offsets.get(p, (0.0, 0.0))
        mx, my = t.misplaced.get(p, (0.0, 0.0))
        out[p] = (abs(dx - mx - t.seam_shift_mm(C.drawn_x(t, p, dx))), abs(dy - my))
    return out


def level_errors(t: T.Twin) -> list[tuple[float, bool]]:
    """Each level's travel height against its true highest wall top: how far the lip sits from the drawn 3.5 mm over it,
    and whether that top stands outside SET_LEVEL_OFFSET's range (-2.0 to +0.9), which no calibration can take up."""
    out = []
    for level in range(P.BLOCKS_HIGH):
        top = max(t._bin_dz(q) for q in t.pockets.values() if q.level == level)
        lip = t._tz(level) - (P.travel_z(level) - P.LIFT_REACH_ABOVE_LEVEL_MM + C.LAND_ABOVE_FLOOR + top)
        out.append((abs(lip - (P.LIFT_REACH_ABOVE_LEVEL_MM - C.LAND_ABOVE_FLOOR)),
                    not P.LEVEL_DZ_MIN_MM <= top <= P.LEVEL_DZ_MAX_MM))
    return out


def q(values: list, f: float) -> float:
    v = sorted(values)
    return v[int(f * (len(v) - 1))] if v else float("nan")


def case(errors, noise: float, walls: int, job: str = "service", columns: int = 3) -> dict:
    worst, xs, ys, zs, station, touches, minutes, stops, no_trigger, over, past = [], [], [], [], [], [], [], 0, 0, 0, 0
    for seed in range(walls):
        t = build(errors, noise, seed, columns)
        try:
            rec = run_job(t, job)
        except C.CalibrationStopped:
            stops += 1
            continue
        e = C.errors(t)
        st = t.layout.station[0]
        w = max(v for p, v in e.items() if p != st)
        ax = axis_errors(t)
        worst.append(w)
        over += w > BAR_MM
        xs.append(max(v[0] for p, v in ax.items() if p != st))
        ys.append(max(v[1] for p, v in ax.items() if p != st))
        for z, outside in level_errors(t):
            past += outside
            zs += [] if outside else [z]
        station.append(e[st])
        touches.append(rec.touches)
        minutes.append(t.clock_s / 60)
        no_trigger += len(rec.probe_errors)
    n = len(worst)
    return {"walls": walls, "stops": stops, "over": over, "median": q(worst, 0.5), "p95": q(worst, 0.95),
            "max": max(worst, default=float("nan")), "x_p95": q(xs, 0.95), "y_p95": q(ys, 0.95), "z_p95": q(zs, 0.95),
            "z_max": max(zs, default=float("nan")), "past_dz": past, "station": max(station, default=float("nan")),
            "touches": sum(touches) / n if n else float("nan"), "minutes": sum(minutes) / n if n else float("nan"),
            "no_trigger": no_trigger}


HEADER = (f"{'case':<36} {'walls':>5} {'stops':>5} {'>0.5':>4} {'median':>7} {'p95':>6} {'max':>6} {'X p95':>6} "
          f"{'Y p95':>6} {'Z p95':>6} {'Z max':>6} {'past dz':>7} {'station':>7} {'touches':>7} {'min':>5} {'no trig':>7}")


def row(name: str, r: dict) -> str:
    return (f"{name:<36} {r['walls']:5d} {r['stops']:5d} {r['over']:4d} {r['median']:7.3f} {r['p95']:6.3f} "
            f"{r['max']:6.3f} {r['x_p95']:6.3f} {r['y_p95']:6.3f} {r['z_p95']:6.3f} {r['z_max']:6.3f} "
            f"{r['past_dz']:7d} {r['station']:7.2f} {r['touches']:7.0f} {r['minutes']:5.1f} {r['no_trigger']:7d}")


COMPARED = {"median": BAND_MM, "p95": BAND_MM, "max": BAND_MM, "x_p95": BAND_MM, "y_p95": BAND_MM, "z_p95": BAND_MM,
            "station": STATION_BAND_MM}
COMPARE_CASES = {    # the assumed case and two magnitudes that hold the bar on 200 walls with both jobs (ICD-03 section 6 (b))
    "assumed": sweeps.SWEEPS["assumed"],
    "touch sd 0.070": sweeps.SWEEPS["touch sd 0.070"],
    "bellows give unequal +-0.6": sweeps.SWEEPS["bellows give unequal +-0.6"],
}


def compare(walls: int) -> int:
    """Both jobs on the same walls; 1 if any statistic of COMPARED differs by more than BAND_MM."""
    bad = 0
    print(HEADER)
    for name, (errors, noise) in COMPARE_CASES.items():
        a, b = case(errors, noise, walls, "service"), case(errors, noise, walls, "twin")
        print(row(f"{name} (service)", a))
        print(row(f"{name} (twin)", b))
        apart = {k: round(a[k] - b[k], 3) for k, band in COMPARED.items() if abs(a[k] - b[k]) > band}
        if apart or a["over"] or b["over"]:
            bad = 1
            print(f"  APART: {apart or ''} {'over the bar' if a['over'] or b['over'] else ''}")
    print(f"agree within {BAND_MM} mm ({STATION_BAND_MM} the station)" if not bad else "the two jobs disagree")
    return bad


def one_bin(walls: int) -> dict:
    """A bin taken off and put back: the service's job on that bin's six pockets, with the first calibration's record;
    for every bin of six storage pockets on `walls` walls. First with the bin's own *r* always, the rule before T-0323
    (`KEEP_R_MM` = -1 while that row runs), then with the rule the machine runs: the wall's, unless the bin's own is
    more than `KEEP_R_MM` from it."""
    out: dict = {}
    keep = S.KEEP_R_MM
    try:
        S.KEEP_R_MM = -1.0
        out["own r always"] = _one_bin(walls)
        S.KEEP_R_MM = keep
        out["wall's r (runs)"] = _one_bin(walls)
    finally:
        S.KEEP_R_MM = keep
    for name, r in out.items():
        print(f"one bin again, {name:<15} {r['bins']} bins ({r['stops']} stopped): {r['touches']:.0f} touches, {r['minutes']:.1f} min; "
              f"worst pocket median {r['median']:.3f}, p95 {r['p95']:.3f}, max {r['max']:.3f} mm; "
              f"the bin's own r is off the wall's by p95 {r['r_p95']:.3f}, max {r['r_max']:.3f}; own r used on {r['own']}")
    return out


def _one_bin(walls: int) -> dict:
    """`one_bin`'s figures under the `S.KEEP_R_MM` now set."""
    touches, minutes, worst, apart, stops, own = [], [], [], [], 0, 0
    for seed in range(walls):
        t = build(sweeps.BASE, 0.030, seed)
        first = run_job(t, "service")
        prior = {"r_eff": first.r_eff, "tops": first.tops, "level_dz": first.level_dz}
        bins: dict = {}
        for p, q_ in t.pockets.items():
            bins.setdefault((q_.column, q_.level), []).append(p)
        for pockets in (b for b in bins.values() if len(b) == 6 and not set(b) & set(t.layout.trays)):
            t0 = t.clock_s
            j = S.Job(t, prior)
            try:
                rec = j.run(pockets)
            except C.CalibrationStopped:
                stops += 1
                continue
            e = C.errors(t)
            worst.append(max(e[p] for p in pockets))
            apart.append(abs(j.own_r - first.r_eff))
            own += rec.r_eff != first.r_eff
            touches.append(rec.touches)
            minutes.append((t.clock_s - t0) / 60)
    n = len(worst)
    return {"bins": n, "stops": stops, "touches": sum(touches) / n, "minutes": sum(minutes) / n,
            "median": q(worst, 0.5), "p95": q(worst, 0.95), "max": max(worst),
            "r_p95": q(apart, 0.95), "r_max": max(apart), "own": own}


def main(argv=None) -> int:
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("--walls", type=int, default=200)
    a.add_argument("--quick", action="store_true", help="40 walls a case")
    a.add_argument("--job", choices=("service", "twin"), default="service")
    a.add_argument("--columns", type=int, default=3)
    a.add_argument("--touch-sd", type=float, help="one case: this touch sd (mm) on a slope, the rest assumed")
    a.add_argument("--give-diff", type=float, help="one case: unequal bellows give between walls, +- mm")
    a.add_argument("--compare", action="store_true")
    a.add_argument("--one-bin", action="store_true")
    a.add_argument("--stored", action="store_true")
    o = a.parse_args(argv)
    walls = 40 if o.quick else o.walls
    if o.compare:
        return compare(walls)                  # 200: on 48 the two jobs' own noise alone puts a 95th percentile 0.066 apart (T-0516)
    if o.one_bin:
        one_bin(min(walls, 100))
        return 0
    if o.stored:
        stored(walls, o.job)
        return 0
    if o.touch_sd is not None or o.give_diff is not None:
        errors = replace(sweeps.BASE, give_diff_mm=o.give_diff) if o.give_diff is not None else sweeps.BASE
        noise = o.touch_sd if o.touch_sd is not None else 0.030
        r = case(errors, noise, walls, o.job, o.columns)
        print(HEADER)
        print(row(f"touch sd {noise:.3f}, give +-{errors.give_diff_mm:g}", r))
        print("holds the bar" if r["over"] == 0 else f"FAILS the bar on {r['over']} of {walls - r['stops']} finished walls")
        return 0 if r["over"] == 0 else 1
    print(f"ICD-03 section 6 (b), the {o.job} job, {o.columns} columns, {walls} built walls a case [computed from assumed]")
    print(HEADER)
    for name, (errors, noise) in sweeps.SWEEPS.items():
        print(row(name, case(errors, noise, walls, o.job, o.columns)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
