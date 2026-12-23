#!/usr/bin/env python3
"""How a part run's cup radius *r* behaves (T-0323; ICD-03 section 6 b, `software/service/calibration.py` KEEP_R_MM).

On built walls (fw's `calibration_sim.build`, the assumed errors, touch sd 0.030): a first calibration, then the cup's lip
changed by `d` mm (0: the same cup), then every bin of six storage pockets measured again as a part run. Prints how far the
bin's own *r* is from the record's, how often the rule took the bin's own, and the bin's worst pocket (ground truth) under
each limit and with the bin's own *r* always (what ran before T-0323).

    python3 lanes/app/part_run_r.py [walls]
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in ("simulation/twin", "software/service", "lanes/fw"):
    sys.path.insert(0, str(ROOT / p))

import calibrate as C  # noqa: E402
import calibration as S  # noqa: E402
import calibration_sim as F  # noqa: E402

CHANGES_MM = (0.0, 0.1, 0.2, 0.25, 0.3, 0.5)
LIMITS_MM = (0.15, 0.18, 0.20, 0.25)


def case(walls: int, d: float, keep: float) -> dict:
    worst, apart, own, stops = [], [], 0, 0
    before, S.KEEP_R_MM = S.KEEP_R_MM, keep
    try:
        for seed in range(walls):
            t = F.build(F.sweeps.BASE, 0.030, seed)
            first = F.run_job(t, "service")
            prior = {"r_eff": first.r_eff, "tops": first.tops, "level_dz": first.level_dz}
            t.built.lip_r -= d
            bins: dict = {}
            for p, q in t.pockets.items():
                bins.setdefault((q.column, q.level), []).append(p)
            for pockets in (b for b in bins.values() if len(b) == 6 and not set(b) & set(t.layout.trays)):
                job = S.Job(t, prior)
                try:
                    rec = job.run(pockets)
                except C.CalibrationStopped:
                    stops += 1
                    continue
                e = C.errors(t)
                worst.append(max(e[p] for p in pockets))
                apart.append(abs(job.own_r - first.r_eff))
                own += rec.r_eff != first.r_eff
    finally:
        S.KEEP_R_MM = before
    return {"bins": len(worst), "stops": stops, "own": own, "apart_p95": F.q(apart, 0.95), "apart_max": max(apart),
            "p95": F.q(worst, 0.95), "max": max(worst), "over": sum(w > 0.5 for w in worst)}


def main() -> None:
    walls = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    print("lip change | rule | bins, stopped | own r off the record's: p95, max | own r used | worst pocket p95, max | over 0.5 mm")
    for d in CHANGES_MM:
        for name, keep in [(f"limit {k:.2f}", k) for k in LIMITS_MM] + [("own always", -1.0)]:
            r = case(walls, d, keep)
            print(f"{d:.2f} | {name} | {r['bins']}, {r['stops']} | {r['apart_p95']:.3f}, {r['apart_max']:.3f} | {r['own']} | "
                  f"{r['p95']:.3f}, {r['max']:.3f} | {r['over']}", flush=True)


if __name__ == "__main__":
    main()
