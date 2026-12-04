"""Arithmetic behind lanes/qa/thresholds.md (T-0020). Standard library only.

    python3 lanes/qa/thresholds_calc.py            # the statistics tables
    python3 lanes/qa/thresholds_calc.py --twin     # also run the machine twin at the threshold rates

Inputs are the project's planning figures; every one is [assumed] or [verified] where it is defined
(thresholds.md, "Inputs"). Nothing printed here is a measurement of the real machine.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

DECK_MOVES = 1930          # first pull of a 100-card deck, finding T-0019 [assumed: simulated]
REPEAT_DECK_MOVES = 123    # deck pulled before, finding T-0019 [assumed: simulated]
FILE_BATCH = 100           # cards per filing run, Q-008
COLLECTION = 2600          # MVP wall in normal use, finding T-0019 [assumed]
CARD_MM = 0.3048           # card thickness [verified: https://mtg.wiki/page/Card, 2026-12-01]
CHECKS_PER_MOVE = 2        # one height check at the source, one at the destination, finding T-0041


def phi(x: float) -> float:
    return 0.5 * math.erfc(-x / math.sqrt(2))


def binom_cdf(k: int, n: int, p: float) -> float:
    return sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k + 1))


def upper95(k: int, n: int) -> float:
    """Exact (Clopper-Pearson) one-sided 95 % upper bound on a rate after k events in n trials."""
    lo, hi = k / n, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if binom_cdf(k, n, mid) > 0.05:
            lo = mid
        else:
            hi = mid
    return hi


def p_any(rate: float, n: int) -> float:
    return 1 - (1 - rate) ** n


def stats() -> None:
    print("== 1. What a bench count can show: 95 % upper bound on the true rate ==")
    for k, n in [(0, 100), (0, 500), (1, 500), (10, 500), (25, 500), (0, 800), (0, 1500), (0, 3000), (1, 3000),
                 (0, 6000), (0, 30000), (0, 20), (0, 30), (1, 500)]:
        print(f"  {k:>2} in {n:>5}: below {upper95(k, n) * 100:.3f} %  (1 in {1 / upper95(k, n):,.0f})")

    print("\n== 2. Silent errors (undetected double or drop): chance of at least one ==")
    for rate in (1 / 500, 1 / 1000, 1 / 3000, 1 / 10000, 1 / 30000):
        print(f"  1 in {1 / rate:>6,.0f} moves: first deck pull {p_any(rate, DECK_MOVES) * 100:5.1f} %, "
              f"filing the collection ({COLLECTION}) {p_any(rate, COLLECTION) * 100:5.1f} %, "
              f"filing 100 {p_any(rate, FILE_BATCH) * 100:4.1f} %; expected per deck pull {rate * DECK_MOVES:.2f}")

    print("\n== 3. Stops that need a person: chance a run finishes untouched ==")
    for rate in (1 / 100, 1 / 500, 1 / 1000, 1 / 2000, 1 / 5000, 1 / 18000):
        print(f"  1 in {1 / rate:>6,.0f} moves: filing 100 {(1 - rate) ** FILE_BATCH * 100:5.1f} %, "
              f"repeat deck {(1 - rate) ** REPEAT_DECK_MOVES * 100:5.1f} %, "
              f"first deck pull {(1 - rate) ** DECK_MOVES * 100:5.1f} % (expected stops {rate * DECK_MOVES:.2f})")

    print("\n== 4. Time ==")
    for s in (12, 15, 18, 20, 30):
        print(f"  {s:>2} s per move: first deck pull {DECK_MOVES * s / 3600:5.2f} h, repeat deck {REPEAT_DECK_MOVES * s / 60:4.1f} min, "
              f"one card mean (45 moves) {45 * s / 60:4.1f} min, unlucky (81) {81 * s / 60:4.1f} min")
    for s in (13, 15, 18, 23, 25):
        print(f"  filing at {s} s per card: 100 cards in {100 * s / 60:4.1f} min")
    move_s, budget_h = 15, 10
    slack_s = budget_h * 3600 - DECK_MOVES * move_s
    print(f"  overnight budget {budget_h} h at {move_s} s per move leaves {slack_s / 60:.0f} min for recovery "
          f"({slack_s / (DECK_MOVES * move_s) * 100:.0f} % of move time)")
    for rate, cost_s, what in [(0.02, 60, "detected doubles, local recovery 60 s"),
                               (0.02, 40 * 60, "detected doubles, whole-pocket re-verify 40 min"),
                               (0.05, 5, "first-try misses, 5 s retry")]:
        print(f"  {what}: {rate * DECK_MOVES:.0f} per deck pull, {rate * DECK_MOVES * cost_s / 60:.0f} min added")

    print("\n== 5. Height check: threshold half a card, noise of a check = sqrt(2) x touch noise ==")
    t = CARD_MM / 2
    checks = DECK_MOVES * CHECKS_PER_MOVE
    print(f"  threshold {t:.4f} mm; checks per deck pull {checks}")
    for sigma in (0.02, 0.025, 0.03, 0.04, 0.05, 0.08):
        sc = sigma * math.sqrt(2)
        false = 2 * phi(-t / sc)
        miss = phi(-(CARD_MM - t) / sc)                     # a real one-card error read as "no error", one check
        # confirm by repeat: an alarm is acted on only if the median of 3 further touch pairs also exceeds
        # the threshold. Treats touches as independent, which real stacks may not be (settling, curl).
        sm = sc * 0.67                                       # sd of a median of 3 is about 0.67 sd
        acted = false * 2 * phi(-t / sm)
        miss3 = phi(-(CARD_MM - t) / sm)                     # a real error that alarmed, then lost on the confirm
        print(f"  touch sd {sigma:.3f}: false alarm per check {false * 100:.5f} % (1 in {1 / false:,.0f}), "
              f"per deck pull {false * checks:8.3f}; miss per check {miss * 100:.5f} %; "
              f"missed at both ends {miss * miss:.1e}; with 3-touch confirm: false suspects per deck pull {acted * checks:.5f}, "
              f"confirm touches per deck pull {false * checks * 3:.0f}, real error lost on confirm {miss3 * 100:.4f} %")
    print("  range of 50 touches is about 4.5 sd: 0.20 mm range ~ sd %.3f mm; sd 0.03 ~ range %.3f mm" % (0.20 / 4.5, 0.03 * 4.5))

    print("\n== 6. Recognition ==")
    for rate in (0.03, 0.01, 0.002, 0.001):
        print(f"  confident-and-wrong {rate * 100:.1f} %: wrong entries after filing {COLLECTION}: {rate * COLLECTION:.1f}; per 100 filed {rate * 100:.2f}")
    for rate, secs in ((0.10, 15), (0.05, 15), (0.02, 15)):
        print(f"  sent to review {rate * 100:.0f} % at {secs} s each: {rate * 100 * secs / 60:.1f} min per 100 filed, "
              f"{rate * COLLECTION * secs / 60:.0f} min for the collection")


def twin_sweep(seeds: int = 20) -> None:
    """Run the twin's soak (300 cards in, 15 pulled) at the rates the thresholds allow."""
    root = Path(__file__).resolve().parents[2] / "simulation" / "twin"
    sys.path.insert(0, str(root))
    import catalog
    import params as P
    import soak

    print(f"\n== 7. Twin soak at the threshold rates (missed 5 %, double 2 %, jam 0.05 %), {seeds} seeds ==")
    print("| touch sd (mm) | doubles | missed | jams | pockets wrong | pockets suspect | wrong but not suspect | runs with any |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    P.ASSUMED_RATES = P.FaultRates(missed=0.05, double=0.02, jam=0.0005)
    for noise in (0.0, 0.02, 0.03, 0.04, 0.05):
        tot = [0.0] * 6
        runs_bad = 0
        for seed in range(seeds):
            twin, c, _ = soak.run_soak(seed, noise=noise)
            c.sweep()
            wrong = set(catalog.diff(twin, c.db))
            kinds = [e[0] for e in twin.events]
            row = [kinds.count("double"), kinds.count("missed"), kinds.count("jam"), len(wrong), len(c.suspect), len(wrong - c.suspect)]
            runs_bad += bool(wrong - c.suspect)
            tot = [a + b for a, b in zip(tot, row)]
        print(f"| {noise} | " + " | ".join(f"{v / seeds:.2f}" for v in tot) + f" | {runs_bad} of {seeds} |")

    print(f"\n== 8. Twin soak across double-pick rates (missed 5 %, jam 0.05 %, touch sd 0.03 mm), {seeds} seeds ==")
    print("The reference controller marks pockets suspect and moves on; it has no local recovery.")
    print("| double rate | doubles | pockets wrong | pockets suspect (of 36) | wrong but not suspect |")
    print("| --- | --- | --- | --- | --- |")
    for rate in (0.02, 0.01, 0.005, 0.002, 0.001):
        P.ASSUMED_RATES = P.FaultRates(missed=0.05, double=rate, jam=0.0005)
        tot = [0.0] * 4
        for seed in range(seeds):
            twin, c, _ = soak.run_soak(seed, noise=0.03)
            c.sweep()
            wrong = set(catalog.diff(twin, c.db))
            kinds = [e[0] for e in twin.events]
            tot = [a + b for a, b in zip(tot, [kinds.count("double"), len(wrong), len(c.suspect), len(wrong - c.suspect)])]
        print(f"| {rate * 100:.1f} % | " + " | ".join(f"{v / seeds:.2f}" for v in tot) + " |")


if __name__ == "__main__":
    stats()
    if "--twin" in sys.argv:
        twin_sweep()
