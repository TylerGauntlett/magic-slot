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


def second_touch(sigma: float, shift: float = 0.0, offset: float = 0.0) -> float:
    """Chance that a height check is acted on under the state machine's rule (STATE_MACHINE.md, "Second touch"):
    the new touch disagrees with the stored one, the head touches again, and the second touch disagrees too.
    Both new touches are compared with the same stored touch, so they are not independent: integrate over it.
    shift = a real change in the stack (one card = CARD_MM); offset = a move of the lift's zero since the stored touch."""
    t, n, total = CARD_MM / 2, 4000, 0.0
    for i in range(n):
        b = (-6 + 12 * (i + 0.5) / n) * sigma                # stored touch error
        w = math.exp(-0.5 * (b / sigma) ** 2) / (sigma * math.sqrt(2 * math.pi)) * (12 * sigma / n)
        m = shift + offset - b                               # mean of (new touch - stored touch)
        q = phi((-t - m) / sigma) + phi((m - t) / sigma)     # one new touch disagrees
        total += w * q * q
    return total


def stats_t0090() -> None:
    checks = DECK_MOVES * CHECKS_PER_MOVE
    print("\n== 9. Second touch (T-0090): acted-on false alarms and missed one-card errors, per first deck pull ==")
    for sigma in (0.02, 0.03, 0.035, 0.04, 0.045, 0.05, 0.08):
        false = second_touch(sigma)
        miss = 1 - second_touch(sigma, shift=CARD_MM)
        print(f"  touch sd {sigma:.3f}: false suspects per deck pull {false * checks:8.4f}; "
              f"a real one-card error not acted on at one check {miss * 100:.5f} %, at both ends {miss * miss:.1e}")
    print("  lift zero moved between two homes (touch sd 0.030): false suspects per deck pull")
    for off in (0.0, 0.02, 0.03, 0.05, 0.075, 0.10):
        print(f"    zero moved {off:.3f} mm: {second_touch(0.03, offset=off) * checks:8.4f}; "
              f"one-card error missed at one check {(1 - second_touch(0.03, shift=CARD_MM, offset=-off)) * 100:.4f} %")
    print("  spread (max - min) of 10 homes is about 3.08 sd: 0.05 mm spread ~ sd %.3f mm" % (0.05 / 3.08))

    print("\n== 10. Recognition restated (T-0090) ==")
    for k, n in [(0, 1200), (1, 1200), (0, 2800), (110, 1200), (0, 40), (0, 60), (0, 10)]:
        print(f"  {k:>3} in {n:>5}: below {upper95(k, n) * 100:.3f} %")
    for rate, secs, what in ((0.515, 15, "name_only + none today (T-0073)"), (0.504, 15, "name_only today, 605 of 1,200"),
                             (0.25, 15, "name_only target"), (0.011, 15, "none today, 13 of 1,200"), (0.02, 15, "none target")):
        print(f"  {what}: {rate * 100:.1f} % at {secs} s each: {rate * 100 * secs / 60:.1f} min per 100 filed, "
              f"{rate * COLLECTION * secs / 3600:.1f} h for the collection ({COLLECTION})")
    print("  filing 100 cards: all on the top level 18.0 s -> %.1f min; all on the bottom 23.46 s -> %.1f min; "
          "evenly over 12 top and 17 bottom pockets %.1f s -> %.1f min"
          % (18.0 * 100 / 60, 23.46 * 100 / 60, (12 * 18.0 + 17 * 23.46) / 29, (12 * 18.0 + 17 * 23.46) / 29 * 100 / 60))
    print("  tray: placing budget 0.75 + tray seat 0.70 = %.2f mm against the 2.0 mm the lead-in is tested to (TH-P14)" % (0.75 + 0.70))
    print("  light strip: 2 x 100 mm at 8 W/m = %.1f W, %.2f A at 5 V" % (0.2 * 8, 0.2 * 8 / 5))


def range_cdf(w: float, n: int, steps: int = 4000) -> float:
    """P(max - min of n independent standard normals <= w): n * integral phi(x) [Phi(x + w) - Phi(x)]^(n-1) dx."""
    lo, hi = -8.0, 8.0
    h = (hi - lo) / steps
    total = 0.0
    for i in range(steps):
        x = lo + (i + 0.5) * h
        total += math.exp(-0.5 * x * x) / math.sqrt(2 * math.pi) * (phi(x + w) - phi(x)) ** (n - 1)
    return n * total * h


def range_quantile(p: float, n: int) -> float:
    lo, hi = 0.0, 12.0
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if range_cdf(mid, n) < p else (lo, mid)
    return (lo + hi) / 2


TH_H4_MARK = 0.06       # spread of the ten per-home means, mm (T-0113)
TH_H4_FAIL = 0.10       # above this, ADR-0020 option B
TH_R2B_N, TH_R2B_RATE = 40, 605 / 1200


def stats_t0113() -> None:
    checks = DECK_MOVES * CHECKS_PER_MOVE
    print("\n== 11. TH-H4 restated (T-0113): ten homes, the mean of n touches after each ==")
    print(f"  range of 10 normals: median {range_quantile(0.5, 10):.2f} sd, 95th percentile {range_quantile(0.95, 10):.2f} sd, "
          f"99th {range_quantile(0.99, 10):.2f} sd")
    print("  the old mark (one touch per home, spread <= 0.05 mm), a perfect home (zero never moves):")
    for st in (0.020, 0.030, 0.050):
        print(f"    touch sd {st:.3f}: expected spread {3.078 * st:.3f} mm; passes {range_cdf(0.05 / st, 10) * 100:5.1f} % of the time")
    print(f"  the new mark: spread of the ten per-home means <= {TH_H4_MARK} mm. A perfect home passes:")
    for st, n in ((0.030, 1), (0.030, 5), (0.030, 10), (0.050, 10), (0.050, 30), (0.029, 10)):
        s = st / math.sqrt(n)
        print(f"    touch sd {st:.3f}, {n:>2} touches a home: sd of a mean {s:.4f}; passes {range_cdf(TH_H4_MARK / s, 10) * 100:6.2f} %")
    print("  lift-zero sd (home to home) the mark stands for, touch sd 0.030, 10 touches a home:")
    sm = 0.030 / math.sqrt(10)
    for sh in (0.0, 0.010, 0.016, 0.020, 0.025, 0.032):
        s = math.sqrt(sh * sh + sm * sm)
        print(f"    zero sd {sh:.3f}: expected spread {3.078 * s:.3f} mm; passes {range_cdf(TH_H4_MARK / s, 10) * 100:5.1f} %, "
              f"under {TH_H4_FAIL} mm {range_cdf(TH_H4_FAIL / s, 10) * 100:5.1f} %")
    print("  what a zero sd costs: the zero moves between the home that stored the heights and the one that reads them;")
    print("  the move is normal with sd sqrt(2) x zero sd. Expected false suspects per first deck pull (touch sd 0.030):")
    for sh in (0.0, 0.010, 0.016, 0.020, 0.025, 0.032):
        sd = math.sqrt(2) * sh
        if sd == 0:
            e = second_touch(0.03)
        else:
            k, e = 41, 0.0
            for i in range(k):
                z = -4 + 8 * (i + 0.5) / k
                e += math.exp(-0.5 * z * z) / math.sqrt(2 * math.pi) * (8 / k) * second_touch(0.03, offset=z * sd)
        print(f"    zero sd {sh:.3f}: {e * checks:7.3f}")

    print("\n== 12. TH-R2b's 40-card mark (T-0113): name_only at the CI rate, 605 of 1,200 ==")
    p, n = TH_R2B_RATE, TH_R2B_N
    for k in range(20, 28):
        print(f"  <= {k} of {n}: a camera as good as the scans passes {binom_cdf(k, n, p) * 100:5.1f} %; "
              f"one at 60 % passes {binom_cdf(k, n, 0.60) * 100:5.1f} %, at 70 % {binom_cdf(k, n, 0.70) * 100:5.1f} %")
    k = next(k for k in range(n + 1) if binom_cdf(k, n, p) >= 0.95)
    print(f"  smallest mark passed 19 times in 20 at the CI rate: <= {k} of {n}")
    print(f"  TH-R2a (none, 13 of 1,200) <= 2 of 40 passes {binom_cdf(2, 40, 13 / 1200) * 100:.1f} %; "
          f"TH-R3 (usable, 1,187 of 1,200) >= 38 of 40 passes {binom_cdf(2, 40, 13 / 1200) * 100:.1f} %")

    print("\n== 13. TH-H2's band (T-0113): a three-sample touch ==")
    for st in (0.030, 0.040, 0.050):
        print(f"  touch sd {st:.3f}: mean of 3 {st / math.sqrt(3):.4f} mm; median of 3 {st * 0.67:.4f} mm")
    extra = 2 * 2.0 / 5.0        # sample_retract_dist 2 mm up and down again, both at the probe speed 5 mm/s (machine.cfg)
    print(f"  each extra sample: 2 mm up and 2 mm down at 5 mm/s = {extra:.1f} s; three samples add {2 * extra:.1f} s a touch, "
          f"{4 * extra:.1f} s a card move")
    print(f"  head push when the switch trips: 0.10 + 0.30 + 0.07 x 1 + 0.25 = {0.10 + 0.30 + 0.07 + 0.25:.2f} N "
          f"({(0.10 + 0.30 + 0.07 + 0.25) / 9.81 * 1000:.0f} g); full travel 0.10 + 0.30 + 0.07 x 5 + 0.25 = "
          f"{0.10 + 0.30 + 0.35 + 0.25:.2f} N")

    print("\n== 14. TH-T1, TH-T3, TH-T5 on the twin's clock (T-0113; simulation/twin/TIMES.md, assumed limits) ==")
    for what, h, moves in (("today, seed 0", 22.0, 3818), ("today, seed 1", 21.0, 3578), ("today, seed 2", 19.4, 3304),
                           ("two-speed touch, seed 0", 12.7, 3818), ("two-speed touch, seed 1", 12.2, 3578),
                           ("two-speed touch, seed 2", 11.3, 3304), ("two-speed + scratch per level, seed 0", 8.6, 3818)):
        print(f"  restore-order pull, {what}: {h} h / {moves} moves = {h * 3600 / moves:4.1f} s a move")
    for s in (21.0, 12.2, 8.1):
        print(f"  {DECK_MOVES} moves (app's relocate policy, T-0019) at {s} s: {DECK_MOVES * s / 3600:4.1f} h; "
              f"with 20 % recovery {DECK_MOVES * s * 1.2 / 3600:4.1f} h")
    try:
        root = Path(__file__).resolve().parents[2] / "simulation" / "twin"
        sys.path.insert(0, str(root))
        import movetime as M
        import params as P
        import twin as T
        tw = T.Twin()
        st = [q for q in tw.pockets.values() if q.role == "storage"]

        def pos(q):
            return (P.WELL_TO_FIRST_COLUMN_MM + q.col * P.PITCH_X_MM, P.REACH_HOME_TO_REAR_ROW_MM + q.row * P.PITCH_Y_MM, q.level)

        def touch2(d):                                     # T-0109's two-speed touch: fast to 3.0 mm above, then slow
            return M.move_s(dz=max(d - 3.0, 0.0)) + min(d, 3.0) / M.LIMITS.touch_speed
        worst = max(((M.card_move_s(pos(a), pos(b), P.CARD_THICKNESS_MM, 0.0, start=pos(s)), a, b, s)
                     for s in st for a in st for b in st if a is not b), key=lambda r: r[0])
        d1, d2 = M.drop_mm(P.CARD_THICKNESS_MM), M.drop_mm(P.CARD_THICKNESS_MM)
        fast = worst[0] - M.touch_s(d1) - M.touch_s(d2) + touch2(d1) + touch2(d2)
        print(f"  slowest card move on the wall (one card off an almost empty pocket onto an empty one, from a third pocket):"
              f" {worst[0]:.1f} s today; {fast:.1f} s with the two-speed touch (pockets {worst[3].pocket_id} -> "
              f"{worst[1].pocket_id} -> {worst[2].pocket_id})")
    except Exception as exc:                               # the statistics above do not need the twin
        print(f"  (twin not importable here: {exc})")


def belt_note(grams_per_m: float, newtons: float, free_mm: float = 174.0) -> float:
    """Hz of a plucked strand: f = sqrt(T / m) / 2L, Gates' T = 4 m W S^2 f^2 turned round (ADR-0016 Amendment 3 C9 item 5)."""
    return math.sqrt(newtons / (grams_per_m / 1000)) / (2 * free_mm / 1000)


def stats_t0411() -> None:
    """The reach belt's bench rows (T-0411; TH-P17, TH-P18; B-002 steps 46 to 48)."""
    print("\n== 15. The reach belt: the note for the weight read (B-002 step 46), and what a known weight should sound ==")
    lo, aim, hi = 105.0, 110.0, 120.0                       # Hz, C9's window for a belt of 8.4 g/m
    k = [round(f * math.sqrt(8.4)) for f in (lo, aim, hi)]  # the page's three constants: Hz = k / sqrt(g per m)
    print("  note in Hz = k / sqrt(g/m): k = %d least, %d aim, %d most" % tuple(k))
    print("| g/m | least | aim | most | N a strand, least to most (11 to 16 asked) |")
    print("| --- | --- | --- | --- | --- |")
    for w in (6.5, 7.0, 7.5, 8.0, 8.4, 9.0, 9.5, 10.0, 10.5):
        f = [round(x / math.sqrt(w)) for x in k]
        t = [w / 1000 * (2 * 0.174 * x) ** 2 for x in f]
        assert 11.0 <= t[0] and t[2] <= 16.0, (w, t)
        print("| %.1f | %d | %d | %d | %.1f to %.1f |" % (w, *f, t[0], t[2]))
    hung = 1.26 * 9.81
    print("  1.26 kg is %.2f N: a strand of 174 mm under it sounds %.1f Hz at 8.4 g/m, the aim itself" % (hung, belt_note(8.4, hung)))
    for name, mult in (("least", 0.95), ("most", 1.09)):
        t = hung * mult ** 2
        assert 11.0 <= t <= 16.0, (name, t)
        print("  %s = %.2f x the note heard: %.1f N" % (name, mult, t))
    print("  a note 5 %% off the table's is %.0f %% of pull or of weight; 2 mm of length is %.1f %% of note; 1 g on 5 m of belt is %.1f %%"
          % ((1.05 ** 2 - 1) * 100, 2 / 174 * 100, 1 / 42 / 2 * 100))
    # the hung weight as the strand's lower end: it moves by the strand's mass over its own, over pi^2
    print("  the weight gives way under the strand: %.2f %% of note" % (8.4 * 0.174 / 1260 / math.pi ** 2 * 100))
    print("  3 kg is %.1f N an end, against 16 standing and 30 for a moment at a stall (C9)" % (3 * 9.81))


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
    stats_t0090()
    stats_t0113()
    stats_t0411()
    if "--twin" in sys.argv:
        twin_sweep()
