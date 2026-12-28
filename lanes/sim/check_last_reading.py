"""What each limit on the last reading of `calibrate.Job.check` costs and catches (T-0368; ICD-03 section 6 (b) step 5).
`python3 lanes/sim/check_last_reading.py [walls]` (default 200 a case, three columns, the service's job).

T-0483 chose `calibrate.STILL_OFF_MM` from this table; the job is run here with that limit off, so the table stays the same.

Each case runs that job and then asks: is a pocket still more than `CHECK_MM` from where
its bin's others put it? On a sound wall that would be a stop for nothing; with a fault it is the stop ICD-03 meant.
The faults go on one storage pocket a wall: a lead-in whose top edge reads `d` mm off (damaged, or a blob of plastic), or
the whole pocket `d` mm from where its bin's print puts it. All of it is [computed from assumed]: `as_built.ASSUMED`."""
import math
import random
import sys
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "simulation/twin"), str(ROOT / "software/service")]
import calibrate as C  # noqa: E402
import calibration as S  # noqa: E402
import params as P  # noqa: E402
import sweeps  # noqa: E402
import twin as T  # noqa: E402


class Asks(S.Job):
    """The service's job without its own judgement of the last reading, and what each limit would have found."""

    def __init__(self, link):
        super().__init__(link)
        self.still: dict[int, float] = {}      # pocket -> mm from the others' fit, after the last reading

    def check(self, b, meas):
        limit, C.STILL_OFF_MM = C.STILL_OFF_MM, math.inf     # T-0483: the job judges its last reading now; not here
        try:
            kept = super().check(b, meas)
        finally:
            C.STILL_OFF_MM = limit
        good = {p: d for p, d in kept.items() if d is not None and max(map(abs, d)) <= P.MAX_POCKET_OFFSET_MM}
        if len(good) >= 4:
            for p, d in good.items():
                fx, fy = C.fit_bin(self.t, {q: v for q, v in good.items() if q != p}, self.far)(p)
                off = math.hypot(d[0] - fx, d[1] - fy)
                if off > C.CHECK_MM:
                    self.still[p] = off
        return kept


def damage(t, seed, kind, d):
    """One storage pocket of a bin of six, on a wall the job reads (its Y wall faces the land between the rows)."""
    rng = random.Random(f"{seed} {kind}")
    p = rng.choice([q for q in t.pockets.values() if q.role == "storage" and q.column > 0])
    pid, sign = p.pocket_id, rng.choice((-1, 1))
    if kind == "wall":
        key = rng.choice([("y", 1 if p.row == 0 else -1), ("x", -1)])
        t.built.walls[pid][key] = replace(t.built.walls[pid][key], edge=t.built.walls[pid][key].edge + sign * d)
    else:
        x, y = t.misplaced[pid]
        t.misplaced[pid] = (x + sign * d, y) if rng.random() < 0.5 else (x, y + sign * d)
    return pid


LIMITS = (0.5, 0.6, 0.7, 0.8, 1.0, 1.2)     # mm: 0.5 is CHECK_MM, 0.8 is STILL_OFF_MM


def case(name, errors, noise, walls, kind=None, d=0.0):
    """Per wall: how far its worst pocket's last reading is from the others' fit, and the worst final error on the wall."""
    ends, stops, named = [], 0, 0
    for seed in range(walls):
        t = T.Twin(layout=P.ENCLOSED_LAYOUT, wall=P.Wall(3), build=errors, build_seed=seed,
                   params=P.Params(faults=P.FaultRates(), touch_noise_mm=noise, place_error_mm=0.0, seed=seed))
        hurt = damage(t, seed, kind, d) if kind else None
        t.home(), t.measure_wall()
        job = Asks(t)
        try:
            job.run()
        except C.CalibrationStopped:
            stops += 1
            continue
        worst = max(v for p, v in C.errors(t).items() if p not in t.layout.station)
        ends.append((max(job.still.values(), default=0.0), worst))
        named += bool(job.still) and max(job.still, key=job.still.get) == hurt
    cells = [f"{sum(off > lim for off, _ in ends):>4} {max((w for off, w in ends if off <= lim), default=0.0):>5.2f}" for lim in LIMITS]
    print(f"{name:<41}{stops:>5}{max((w for _, w in ends), default=0.0):>7.2f} |" + " |".join(cells)
          + (f" | {named} of {sum(off > 0 for off, _ in ends)}" if kind else ""), flush=True)


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    print(f"{n} walls a case. stops: the job stopped by itself; worst: the worst pocket it accepted, mm. Then, for each limit a last\n"
          "reading could be held to: walls that would stop as well, and the worst pocket still accepted. Last: how often the\n"
          "pocket farthest from the others' fit is the faulty one, of the walls where any is over 0.5 mm.")
    print(f"{'case':<41}{'stops':>5}{'worst':>7} |" + " |".join(f"{lim:>10}" for lim in LIMITS) + " | named")
    for name, (errors, noise) in sweeps.SWEEPS.items():
        case("sound: " + name, errors, noise, n)
    for d in (0.5, 0.8, 1.0, 1.5, 2.0, 3.0):
        case(f"one wall reads {d} mm off", sweeps.BASE, 0.030, n, "wall", d)
    for d in (0.5, 0.8, 1.0, 1.5, 2.0):
        case(f"one pocket {d} mm from its bin's print", sweeps.BASE, 0.030, n, "pocket", d)
