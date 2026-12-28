"""How often a wall ends with a card in `missing` that never existed, and which step wrote it (T-0492). By hand, not in CI:

    python3 simulation/e2e/phantom_study.py --case            # finding T-0420's wall, touch by touch: a second or two (or: --case columns seed noise)
    python3 simulation/e2e/phantom_study.py [seeds [noise …]] # 100 seeds at 2, 3 and 4 columns and three touch noises: 300 walls a row

A wall built off its drawing is calibrated by the service, filled to the MVP's share (60 cards at three columns), and every pocket in doubt is
checked. The twin injects no fault, so no double, no jam, no lost card: only the scatter of the touches can put anything in `missing`. A
phantom is a row for a card nobody fed in; the other kind is a real card that a check took for the pocket's floor. `--old` puts back the rule before T-0492 (a card that "nobody knows" about is written as a second one).

Rates need many walls: seed 42 alone made it "one in 300" at 0.030 mm, and 3,000 walls hold no second one (`phantom_study.py 1000 0.03`, about ten
minutes on two cores).

Everything here is computed from `[assumed]` values: the scatter of a real touch is B-002's.
"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor

from harness import P, World, printings_for
import as_built as B  # noqa: E402  the harness puts the twin on the path
from test_e2e import as_full_as_the_mvp

BUILD_SEED = 4                       # as test_stalled_track.py
NOISES, WIDTHS = (0.020, 0.030, 0.050), (2, 3, 4)


def as_before_t0492(m) -> None:
    """The old rule: "nobody knows" was written as a second card, whatever the camera saw."""
    log, seen = m._log, m._seen_again

    def old_log(*args):
        m._seen_again = lambda ctx: False                        # `_one_or_two` still asks the real one, before this
        try:
            return log(*args)
        finally:
            m._seen_again = seen
    m._log = old_log


def wall(columns: int, seed: int, noise: float, old: bool = False, tell: bool = False) -> dict:
    """One wall. `tell` prints every touch of a pocket that comes into doubt, with what was really there."""
    world = World(faults=P.FaultRates(), seed=seed, columns=columns, noise=noise, build=B.ASSUMED, build_seed=BUILD_SEED)
    m, twin = world.m, world.twin
    out = {"columns": columns, "seed": seed, "noise": noise, "calibrated": m.calibrate_wall() is not None,
           "resolves": 0, "unknown": 0, "marked": 0, "phantom": 0, "overlooked": 0, "wrong": 0, "undetected": 0, "no_room": False}
    if not out["calibrated"]:
        return out
    if old:
        as_before_t0492(m)
    lines, real_touch, real_probe, real_count, real_mark = [], m._touch, m._probe, m._one_or_two, m._mark

    def touch(pocket, carrying):
        before = m.expected(pocket)
        found, measured, delta = real_touch(pocket, carrying)
        true = twin._surface_mm
        lines.append((pocket, f"touch  pocket {pocket}: read {measured:.3f}, truly {true:.3f}; "
                              f"expected {'nothing known' if before is None else format(before + carrying * P.CARD_THICKNESS_MM, '.3f')}: {found}"))
        return found, measured, delta

    def probe(pocket):
        measured = real_probe(pocket)
        lines.append((pocket, f"probe  pocket {pocket}: read {measured:.3f}, truly {twin._surface_mm:.3f}"))
        return measured

    def one_or_two(ctx, at_src):
        cards = real_count(ctx, at_src)
        out["resolves"] += 1
        out["unknown"] += cards is None
        lines.append((ctx["src"], f"count  pocket {ctx['src']}: {at_src - m.resolve_base:.3f} above {m.resolve_base:.3f}, its height before the "
                                  f"filing: {'nobody knows' if cards is None else cards}"))
        return cards

    def mark(pocket, cause, *args):
        out["marked"] += pocket not in m.suspect
        lines.append((pocket, f"doubt  pocket {pocket}: {cause}"))
        return real_mark(pocket, cause, *args)

    m._touch, m._probe, m._one_or_two, m._mark = touch, probe, one_or_two, mark
    cards = as_full_as_the_mvp(60, columns)
    world.file(printings_for(cards, seed))
    out["undetected"] = len(world.verdict().undetected)          # the catalog is wrong and nothing says so
    doubted = {pocket for pocket, text in lines if text.startswith(("doubt", "count"))} | world.verdict().undetected
    filed = m.db.execute("SELECT MAX(seq) FROM move_log").fetchone()[0]
    try:
        world.repair()
    except RuntimeError as err:                                  # the harness's person: a scratch pocket is doubted too, and every storage
        if "no two empty pockets" not in str(err):               # pocket holds cards
            raise
        out["no_room"] = True
        return out
    out["wrong"] = len(world.verdict().wrong)
    out["phantom"] = m.db.execute("SELECT COUNT(*) FROM card").fetchone()[0] - cards     # rows for cards nobody fed in
    out["overlooked"] = max(0, m.db.execute("SELECT COUNT(*) FROM missing").fetchone()[0] - len(twin.lost) - out["phantom"])
    if tell:
        print("\n".join(text for pocket, text in lines if pocket in doubted))
        print("\nThe catalog's rows from the last card filed on (seq, card, kind, from, to, reason):")
        for row in m.db.execute("SELECT seq, card_id, kind, from_pocket, to_pocket, reason FROM move_log "
                                "WHERE seq > ? OR card_id IN (SELECT card_id FROM missing) ORDER BY seq", (filed,)):
            print("  ", row)
        print("\nmissing:", m.db.execute("SELECT * FROM missing").fetchall(), " really lost:", len(twin.lost))
    return out


def _one(args) -> dict:
    return wall(*args)


def main(seeds: int, noises, old: bool) -> None:
    print(f"{seeds} seeds at each of {WIDTHS} columns; {'the rule before T-0492' if old else 'the service as it is'}. Everything [computed from assumed].\n")
    print("| Touch noise, mm | Walls | Not calibrated | One high, looked at again | … nobody knows | Pockets doubted | Walls with a phantom card | … with a card in `missing` that is in its pocket "
          "| Walls wrong after the check | Walls silently wrong before it | Check found no room | Which (columns, seed) |\n" + "| --- " * 12 + "|")
    with ProcessPoolExecutor() as pool:
        for noise in noises:
            rows = list(pool.map(_one, [(c, s, noise, old) for c in WIDTHS for s in range(1, seeds + 1)], chunksize=8))
            bad = [r for r in rows if r["phantom"] or r["wrong"] or r["undetected"]]
            total = lambda key: sum(r[key] for r in rows)
            walls = lambda key: sum(bool(r[key]) for r in rows)
            print(f"| {noise:.3f} | {len(rows)} | {sum(not r['calibrated'] for r in rows)} | {total('resolves')} | {total('unknown')} | {total('marked')} "
                  f"| {walls('phantom')} | {walls('overlooked')} | {walls('wrong')} | {walls('undetected')} | {walls('no_room')} "
                  f"| {', '.join(str((r['columns'], r['seed'])) for r in bad[:12])}{' …' if len(bad) > 12 else ''} |", flush=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--case" in sys.argv:
        columns, seed, noise = args or (3, 42, 0.030)
        wall(int(columns), int(seed), float(noise), "--old" in sys.argv, tell=True)
    else:
        main(int(args[0]) if args else 100, tuple(map(float, args[1:])) or NOISES, "--old" in sys.argv)
