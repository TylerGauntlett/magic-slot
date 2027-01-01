"""How many cards are set down between a stall of the track motor and the `HOME` or the look that finds it, and what a `HOME` every N
cards buys (T-0420), on its own and beside the firmware's look on every fifth level change (T-0520). By hand, not in CI:

    python3 simulation/e2e/stall_study.py [seeds]        # 40 seeds: about 45 minutes on two cores

The real service files 100 cards, or brings out a 40-card list, on the twin; or a 40-card list of cards that all lie on the top level, where
the trays are, so that hardly any travel changes level ("top"). In one track move of the job, drawn at random, the motor
loses 1, 2 or 3 pole pairs (1.25 mm each) and the cart bridge turns by up to 0.8 mm at the front row (`Twin.stall_track`). Nothing
fails. Counted from there until a `HOME` or a look (`Twin._look`) finds it: cards that went in, cards that lodged in a mouth, cards in no pocket, cards the
camera could not see. A jam brings a person, who takes a cover off to reach it. No other fault runs. A last table has the person draw the tray
out instead when the jam is at a front tray, where no cover opens, and counts the prompts.

Since T-0489 the service itself sends `HOME` at a job's start, after every `pickplace.HOME_EVERY` (100; 50 until T-0569) cards and after every answered jam; this
sets that constant. "Never" is the service without the first two, as it was. The prompts without the third are in finding T-0420.

The firmware looks since T-0494 and the twin since T-0520; the tables of before are in findings T-0420 and T-0493, and `LOOKS` 0 makes them.

Where a card lands is the twin's own rule since T-0493 (`Twin.hang_mm`): a card picked with the cart off by d hangs d off the cup's
centre the other way, so only what changed since the pick counts, at the pocket and over the camera. This file had that rule as `card`,
beside `cup`, the twin's of before, where a card landed as far off as the cup is; the tables of `cup` are in finding T-0420.

Everything here is computed from `[assumed]` values: how a real motor stalls, how often, and how far a bridge turns are B-002's.
"""
from __future__ import annotations

import random
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from itertools import product

from harness import P, World, printings_for, track_moves
import movetime as M  # noqa: E402  the harness puts the twin and the service on the path
import pickplace  # noqa: E402

QUIET = P.FaultRates()
CARDS, LIST = 100, 40
STALLS = ((1, 0.0), (1, P.BRIDGE_TURN_MM), (2, P.BRIDGE_TURN_MM), (3, P.BRIDGE_TURN_MM))
EVERY = (None, 0, 50, 25, 10)            # HOME: never by itself; at the job's start; and after every so many cards of it
WIDTHS = (2, 3, 4)
KINDS = ("file", "list", "top")
RULES = ((0, 50), (P.TRACK_LOOK_EVERY, None), (P.TRACK_LOOK_EVERY, 50))     # (a look every so many level changes, 0: none; HOME every so many cards)


class Found(BaseException):
    """A `HOME` or a look counted the stall: the run is over. Not an `Exception`, so no handler of the service goes on after it."""


def home_every(world: World, every: int | None) -> None:
    """The service's own rule (`Machine._owe_home`) with another number: `HOME` before the job's first card and after every `every` cards
    (0: only the first; None: neither)."""
    pickplace.HOME_EVERY = every or float("inf")
    world.m.home_due = True                                  # `World.file` runs without the job runner, which sets it
    if every is None:
        world.m._owe_home = lambda kind: None


def job(kind: str, columns: int, seed: int, every: int | None = None, stall=None, lids: str = "cover", look: int = P.TRACK_LOOK_EVERY) -> dict:
    """One job. `stall`: (pole pairs, turn in mm) in a track move drawn from `seed`; None: no stall, to count moves and time."""
    world = World(faults=QUIET, seed=seed, columns=columns)
    world.person.lids = lids
    twin = world.twin
    world.file(printings_for(10 if kind == "file" else 50 * columns, seed))
    moves = None
    if stall:
        moves = random.Random(f"{kind} {columns} {seed} {stall}").randrange(plan(kind, columns)["moves"])
    home_every(world, every)
    twin.look_every = look
    t0, homes0, looks0, first = twin.clock_s, twin.time_by.get("home", 0.0), twin.track_looks, len(twin.events)
    state, seen = track_moves(world, moves, *(stall or ())), {}
    out = {"in": 0, "jam": 0, "unread": 0, "lost": 0, "found": "", "stuck": False, "s": 0.0}
    real_homed, real_look, real_see = twin._track_homed, twin._look, twin.visible_printing
    marks, looking = [], []

    def homed():                                             # both a `HOME` and a look end here
        real_homed()
        marks.append(sum(e[0] == "place" for e in twin.events[first:]))
        if twin.track_slips:
            raise Found

    def look_():
        looking.append(1)
        real_look()
        looking.pop()

    def see():
        got = real_see()
        out["unread"] += "held" in state and bool(twin.held) and got is None
        return got
    twin._track_homed, twin._look, twin.visible_printing = homed, look_, see
    try:
        if kind == "file":
            world.file(printings_for(CARDS, seed + 1), batch=CARDS)
        else:
            stored = sorted(p for pid, s in twin.printings().items() if pid in world.storage for p in s
                            if kind == "list" or twin.pockets[pid].level == P.BLOCKS_HIGH - 1)
            deck: dict[str, int] = {}
            for name in random.Random(seed).sample(stored, LIST):
                deck[name] = deck.get(name, 0) + 1
            world.bring(deck)
    except Found:
        out["found"] = "look" if looking else "jam" if world.stops.get("jam") or world.stops.get("jammed") else "home"
    except RuntimeError as err:                              # `Person.attend`: ten prompts in a row and still jammed
        if "ten prompts" not in str(err):
            raise
        out["stuck"] = True
    start = next((i for i, e in enumerate(twin.events) if e[0] == "track_stall"), len(twin.events))
    for event, _, uids in twin.events[start:]:
        if event == "place":
            out["in"] += len(uids)
        elif event == "jam":
            out["jam"] += len(uids)
    out["lost"] = len(twin.lost)
    marks = [0, *marks, sum(e[0] == "place" for e in twin.events[first:])]
    return {**out, "s": twin.clock_s - t0, "home_s": twin.time_by.get("home", 0.0) - homes0, "moves": state["seen"],
            "looks": twin.track_looks - looks0, "gaps": [b - a for a, b in zip(marks, marks[1:])],
            "asked": world.person.asked.get("jam", 0)}


@lru_cache(maxsize=None)
def plan(kind: str, columns: int) -> dict:
    return job(kind, columns, 1)


def _one(args) -> dict:
    return job(*args)


def times(pool) -> None:
    print("| Job | Columns | Time, min | HOME at the start, s more | every 50 | every 25 | every 10 |\n| --- | --- | --- | --- | --- | --- | --- |")
    for kind in KINDS:
        for c in WIDTHS:
            s = {e: sum(r["s"] for r in pool.map(_one, [(kind, c, k, e) for k in range(1, 11)])) / 10 for e in EVERY}
            print(f"| {kind} | {c} | {s[None] / 60:.1f} | " + " | ".join(f"{s[e] - s[None]:.0f}" for e in EVERY[1:]) + " |")


def looks(pool, seeds: int) -> None:
    """No stall: how often the look comes by itself, with no `HOME` in the job."""
    print("\n| Job | Columns | Looks, mean | Fewest | Seconds, mean | Cards between two, mean | Longest stretch of cards without one |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for kind, c in product(KINDS, WIDTHS):
        rows = list(pool.map(_one, [(kind, c, s, None) for s in range(1, seeds + 1)], chunksize=4))
        n, inner = [r["looks"] for r in rows], [g for r in rows for g in r["gaps"][1:-1]]
        print(f"| {kind} | {c} | {sum(n) / len(n):.1f} | {min(n)} | {sum(n) / len(n) * M.look_s():.0f} | "
              f"{sum(inner) / len(inner) if inner else float('nan'):.1f} | {max(g for r in rows for g in r['gaps'])} |", flush=True)


def unnoticed(pool, seeds: int, kinds=KINDS) -> None:
    print("\n| Job | Look | HOME | Stall: pole pairs, turn | Cards in, mean | Most | Runs with a jam | Cards unread, mean | Cards lost "
          "| Found by the job's end | ... by the look |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for kind, stall in product(kinds, STALLS):
        for look, every in RULES:
            rows = list(pool.map(_one, [(kind, c, s, every, stall, "cover", look) for c in WIDTHS for s in range(1, seeds + 1)], chunksize=8))
            n = len(rows)
            print(f"| {kind} | {f'every {look}' if look else 'none'} | {f'every {every}' if every else 'never'} | {stall[0]}, {stall[1]} "
                  f"| {sum(r['in'] for r in rows) / n:.1f} "
                  f"| {max(r['in'] for r in rows)} | {100 * sum(r['jam'] > 0 for r in rows) / n:.0f} % | {sum(r['unread'] for r in rows) / n:.2f} "
                  f"| {sum(r['lost'] for r in rows)} | {100 * sum(bool(r['found']) for r in rows) / n:.0f} % "
                  f"| {100 * sum(r['found'] == 'look' for r in rows) / n:.0f} % |", flush=True)


def at_a_tray(pool, seeds: int) -> None:
    print("\n| Job | Stall | Runs that jammed | Prompts, mean | Most | Given up after ten in a row |\n| --- | --- | --- | --- | --- | --- |")
    for kind, stall in product(KINDS, STALLS[1:]):
        rows = pool.map(_one, [(kind, c, s, None, stall, "tray") for c in WIDTHS for s in range(1, seeds + 1)], chunksize=8)
        rows = [r for r in rows if r["asked"]]
        print(f"| {kind} | {stall[0]}, {stall[1]} | {len(rows)} | {sum(r['asked'] for r in rows) / max(1, len(rows)):.1f} "
              f"| {max((r['asked'] for r in rows), default=0)} | {sum(r['stuck'] for r in rows)} |", flush=True)


def main(seeds: int) -> None:
    print(f"{seeds} seeds a row and width, widths {WIDTHS} together. Everything [computed from assumed].\n")
    with ProcessPoolExecutor() as pool:
        times(pool)
        looks(pool, seeds)
        unnoticed(pool, seeds)
        at_a_tray(pool, seeds)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 40)
