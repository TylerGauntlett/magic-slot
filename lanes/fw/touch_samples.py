#!/usr/bin/env python3
"""T-0137: is `TOUCH SAMPLES=3` usable at the touch noise TH-H2's middle band allows (0.030 to 0.050 mm sd)?

Three tables, printed as Markdown (finding T-0137 quotes them):

1. Arithmetic: how often Klipper refuses a three-sample touch for a given `samples_tolerance` with one retry. Klipper
   (v0.14.0 `probe.py`, `run_probe`) refuses when the range of the samples exceeds the tolerance on the first set
   and again on the retried set, so P(refused) = P(range of 3 > tol)^2. The range of three normal samples has a
   closed form as a one-dimensional integral, evaluated here.
2. The twin (`simulation/twin`), with machine.cfg's tolerance as `params.SAMPLES_TOLERANCE_MM` holds it: refusals
   counted over many touches, and the spread of the height a three-sample touch reports.
3. The twin's soak with the state machine's second-touch rule (`soak.false_alarms`), every touch single as today
   and every touch three-sample: false alarms per height check.

    python3 lanes/fw/touch_samples.py            about a minute
    python3 lanes/fw/touch_samples.py --quick    tables 1 and 2 only

All noise is `[assumed]` normal and independent from touch to touch; B-002 step 11 measures the real thing.
"""
from __future__ import annotations

import statistics
import sys
from math import erf, exp, pi, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "simulation" / "twin"))

import params as P  # noqa: E402
from twin import KlipperError, Twin  # noqa: E402

NOISES = (0.02, 0.03, 0.04, 0.05)


def p_range_exceeds(w: float, n: int = 3, steps: int = 4000) -> float:
    """P(range of n standard normal samples > w) = 1 - n * integral phi(x) (Phi(x + w) - Phi(x))^(n-1) dx."""
    Phi = lambda x: 0.5 * (1 + erf(x / sqrt(2)))
    phi = lambda x: exp(-x * x / 2) / sqrt(2 * pi)
    lo, hi = -9.0, 9.0
    h = (hi - lo) / steps
    s = sum((0.5 if i in (0, steps) else 1.0) * phi(lo + i * h) * (Phi(lo + i * h + w) - Phi(lo + i * h)) ** (n - 1)
            for i in range(steps + 1))
    return 1.0 - n * s * h


def refused(tol: float, sd: float, retries: int = 1) -> float:
    return p_range_exceeds(tol / sd) ** (retries + 1)


def table_arithmetic() -> None:
    print("| touch noise (mm, 1 sd) | tolerance 0.05, 1 retry (was) | 0.10, 1 retry | **0.15, 1 retry (now)** | 0.15: sets retried | 0.21, no retry |")
    print("| --- | --- | --- | --- | --- | --- |")
    for sd in NOISES:
        print(f"| {sd:.3f} | {refused(0.05, sd):.1%} | {refused(0.10, sd):.2%} | **{refused(0.15, sd):.3%}** "
              f"| {p_range_exceeds(0.15 / sd):.1%} | {refused(0.21, sd, 0):.2%} |")


def table_twin(n: int = 4000) -> None:
    print(f"| touch noise (mm, 1 sd) | three-sample touches | refused | arithmetic | sd of the reported height | one sample's sd x 0.577 |")
    print("| --- | --- | --- | --- | --- | --- |")
    for sd in NOISES:
        t = Twin(params=P.Params(faults=P.FaultRates(), seed=7, touch_noise_mm=sd))
        pocket = next(p.pocket_id for p in t.pockets.values() if p.role == "storage")
        t.home()
        bad, heights = 0, []
        for _ in range(n):
            t.goto_pocket(pocket)
            try:
                heights.append(t.touch(samples=3))
            except KlipperError:
                bad += 1
                t.home()                            # a refused probe locks motion until HOME (T-0141)
                continue
            t.lift()
        print(f"| {sd:.3f} | {n} | {bad} ({bad / n:.2%}) | {refused(P.SAMPLES_TOLERANCE_MM, sd):.2%} "
              f"| {statistics.pstdev(heights):.4f} | {sd / sqrt(3):.4f} |")


def table_soak(seeds: int = 20) -> None:
    import soak
    real_touch = Twin.touch

    def run(noise: float, samples: int) -> tuple[int, int, int, int]:
        refusals = 0

        def touch(self, samples_=samples):
            nonlocal refusals
            while True:
                try:
                    return real_touch(self, samples=samples_)
                except KlipperError:                # the service would HOME and touch again; the twin re-touches in place
                    refusals += 1
                    self.probe_locked = False       # stand in for that HOME (T-0141 locks motion after a refusal)
        Twin.touch = touch
        try:
            checks, retouches, alarms = soak.false_alarms(noise, seeds)
        finally:
            Twin.touch = real_touch
        return checks, retouches, alarms, refusals

    print("| touch noise (mm, 1 sd) | touch | height checks | second touches | false alarms | per check | refused touches |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for noise, samples in ((0.03, 1), (0.05, 1), (0.05, 3)):
        checks, retouches, alarms, bad = run(noise, samples)
        print(f"| {noise:.3f} | {'single' if samples == 1 else 'SAMPLES=3'} | {checks} | {retouches} | {alarms} "
              f"| {alarms / checks:.1e} | {bad} |")


if __name__ == "__main__":
    print(f"samples_tolerance {P.SAMPLES_TOLERANCE_MM} mm, retries {P.SAMPLES_RETRIES} (params.py = machine.cfg)\n")
    table_arithmetic()
    print()
    table_twin()
    if "--quick" not in sys.argv:
        print()
        table_soak()
