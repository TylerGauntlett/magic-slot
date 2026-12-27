"""How many cards are set down between a stall of the track motor and the `HOME` that finds it, and what a `HOME` every N cards
buys (T-0420). By hand, not in CI:

    python3 simulation/e2e/stall_study.py [seeds]        # 40 seeds: about 25 minutes on two cores

The real service files 100 cards, or brings out a 40-card list, on the twin. In one track move of the job, drawn at random, the motor
loses 1, 2 or 3 pole pairs (1.25 mm each) and the cart bridge turns by up to 0.8 mm at the front row (`Twin.stall_track`). Nothing
fails. Counted from there until a `HOME` finds it: cards that went in, cards that lodged in a mouth, cards in no pocket, cards the
camera could not see. A jam brings a person, who takes a cover off to reach it, which is what makes the service send `HOME`
today. No other fault runs. A last table has the person draw the tray out instead when the jam is at a front tray: no cover opens, no
`HOME` comes, and the prompts are counted, as the service is today and with a `HOME` after every answer.

Two rules for where a card lands, because the twin has one and the machine will have the other:

* `cup`: the twin's own. A card lands as far off its pocket's centre as the cup is.
* `card`: a card picked with the cart off by d hangs d off the cup's centre the other way, so set down with the same error it lands
  where it should, and so it hangs over the camera. Only what changed since the pick counts. The twin does not do this (finding T-0420).

Everything here is computed from `[assumed]` values: how a real motor stalls, how often, and how far a bridge turns are B-002's.
"""
from __future__ import annotations

import random
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from itertools import product

from harness import P, World, printings_for, track_moves

QUIET = P.FaultRates()
CARDS, LIST = 100, 40
STALLS = ((1, 0.0), (1, P.BRIDGE_TURN_MM), (2, P.BRIDGE_TURN_MM), (3, P.BRIDGE_TURN_MM))
EVERY = (None, 0, 50, 25, 10)            # HOME: only as today; at the job's start; and after every so many cards of it
WIDTHS = (2, 3, 4)
KINDS, RULES = ("file", "list"), ("cup", "card")


class Found(BaseException):
    """A `HOME` counted the stall: the run is over. Not an `Exception`, so no handler of the service goes on after it."""


def home_every(world: World, every: int | None) -> None:
    """The service owes a `HOME` before the job's first card and after every `every` cards (0: only the first; None: never), but
    not for the look that finds the feed tray empty."""
    m, done = world.m, [0]
    for name in ("intake", "transfer"):
        def move(*args, _real=getattr(m, name), name_=name, **kwargs):
            if every is not None and (done[0] == 0 or every and done[0] % every == 0 and
                                      (name_ == "transfer" or world.twin.pockets[m.input].stack)):
                m.must_home = True
            out = _real(*args, **kwargs)
            done[0] += 1
            return out
        setattr(m, name, move)


def cards_hang_as_picked(twin) -> None:
    """The rule `card`: what the cart was off by at the pick is taken off the error at the place and over the camera."""
    rise, at_pick = twin._rise_takes, [0.0]

    def rise_takes():
        before = bool(twin.held)
        rise()
        if twin.held and not before:
            at_pick[0] = twin._cart_off_mm()

    def less_the_pick(real):
        def judged(*args):
            if not twin.held:
                return real(*args)
            x, y = twin.xy_error_mm
            twin.xy_error_mm = (x - at_pick[0], y)
            try:
                return real(*args)
            finally:
                twin.xy_error_mm = (x, y)
        return judged
    twin._rise_takes, twin._landing, twin.card_in_view = rise_takes, less_the_pick(twin._landing), less_the_pick(twin.card_in_view)


def job(kind: str, columns: int, seed: int, every: int | None = None, stall=None, rule: str = "cup", lids: str = "cover",
        home_after_a_jam: bool = False) -> dict:
    """One job. `stall`: (pole pairs, turn in mm) in a track move drawn from `seed`; None: no stall, to count moves and time."""
    world = World(faults=QUIET, seed=seed, columns=columns)
    world.person.lids = lids
    twin = world.twin
    world.file(printings_for(10 if kind == "file" else 50 * columns, seed))
    moves = None
    if stall:
        moves = random.Random(f"{kind} {columns} {seed} {stall}").randrange(plan(kind, columns)["moves"])
    if rule == "card":
        cards_hang_as_picked(twin)
    home_every(world, every)
    if home_after_a_jam:
        world.m.jam_cleared = lambda how, real=world.m.jam_cleared: (setattr(world.m, "must_home", True), real(how))
    t0, homes0 = twin.clock_s, twin.time_by.get("home", 0.0)
    state, seen = track_moves(world, moves, *(stall or ())), {}
    out = {"in": 0, "jam": 0, "unread": 0, "lost": 0, "found": "", "stuck": False, "s": 0.0}
    real_home, real_see = twin.home, twin.visible_printing

    def home():
        real_home()
        if twin.track_slips:
            raise Found
    def see():
        got = real_see()
        out["unread"] += "held" in state and bool(twin.held) and got is None
        return got
    twin.home, twin.visible_printing = home, see
    try:
        if kind == "file":
            world.file(printings_for(CARDS, seed + 1), batch=CARDS)
        else:
            stored = sorted(p for pid, s in twin.printings().items() if pid in world.storage for p in s)
            deck: dict[str, int] = {}
            for name in random.Random(seed).sample(stored, LIST):
                deck[name] = deck.get(name, 0) + 1
            world.bring(deck)
    except Found:
        out["found"] = "jam" if world.stops.get("jam") or world.stops.get("jammed") else "home"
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
    return {**out, "s": twin.clock_s - t0, "home_s": twin.time_by.get("home", 0.0) - homes0, "moves": state["seen"],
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


def unnoticed(pool, seeds: int, kinds=KINDS) -> None:
    print("\n| Job | HOME | Rule | Stall: pole pairs, turn | Cards in, mean | Most | Runs with a jam | Cards unread, mean | Cards lost | Found by the job's end |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for kind, rule, stall in product(kinds, RULES, STALLS):
        for every in (None, *EVERY[2:]):                      # one at the start alone finds no stall of this job
            rows = list(pool.map(_one, [(kind, c, s, every, stall, rule) for c in WIDTHS for s in range(1, seeds + 1)], chunksize=8))
            n = len(rows)
            print(f"| {kind} | {f'every {every}' if every else 'as today'} | {rule} | {stall[0]}, {stall[1]} | {sum(r['in'] for r in rows) / n:.1f} "
                  f"| {max(r['in'] for r in rows)} | {100 * sum(r['jam'] > 0 for r in rows) / n:.0f} % | {sum(r['unread'] for r in rows) / n:.2f} "
                  f"| {sum(r['lost'] for r in rows)} | {100 * sum(bool(r['found']) for r in rows) / n:.0f} % |", flush=True)


def at_a_tray(pool, seeds: int) -> None:
    print("\n| Job | Rule | Stall | After a jam | Runs that jammed | Prompts, mean | Most | Given up after ten in a row |\n| --- | --- | --- | --- | --- | --- | --- | --- |")
    for kind, rule, stall, fixed in product(KINDS, RULES, STALLS[1:], (False, True)):
        rows = pool.map(_one, [(kind, c, s, None, stall, rule, "tray", fixed) for c in WIDTHS for s in range(1, seeds + 1)], chunksize=8)
        rows = [r for r in rows if r["asked"]]
        print(f"| {kind} | {rule} | {stall[0]}, {stall[1]} | {'HOME' if fixed else 'as today'} | {len(rows)} | {sum(r['asked'] for r in rows) / max(1, len(rows)):.1f} "
              f"| {max((r['asked'] for r in rows), default=0)} | {sum(r['stuck'] for r in rows)} |", flush=True)


def main(seeds: int) -> None:
    print(f"{seeds} seeds a row and width, widths {WIDTHS} together. Everything [computed from assumed].\n")
    with ProcessPoolExecutor() as pool:
        times(pool)
        unnoticed(pool, seeds)
        at_a_tray(pool, seeds)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 40)
