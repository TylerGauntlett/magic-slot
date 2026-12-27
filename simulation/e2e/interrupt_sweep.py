"""Interrupt a list of cards many times over, and say how each one ended (T-0421).

    python3 simulation/e2e/interrupt_sweep.py --cards 1 --seeds 1-40 [--noise 0.05] [--out cases.jsonl]

One case is one of `test_e2e.py`'s scenarios at one seed: a wall is filled, a twelve-card list is asked for, and in a dig or in a
delivery, with one card or two on the cup, the firmware shuts down, mains goes or a person cancels the job (T-0404). Then
`the_same_request_brings_the_rest` judges it, as in the suite. 24 cases a seed (3 widths, 2 legs, 4 interruptions), about 0.7 s each on two processors. Not run by CI.

How a case can end: `ok`; `silent` (right after recovery, or at the end, a pocket is wrong and nobody was told); `stopped` (anything else the
judge objects to: the catalog is right or in doubt, but the list did not come out as the scenario says); `wrong before` (filing had left the wall
silently wrong, so the interruption is not to blame); `not reached` (the list never made such a move). Every rate and noise is `[assumed]`, so every count is computed from assumed, never a measurement.
"""
from __future__ import annotations

import argparse
import json
import traceback
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import partial

import harness
import test_e2e as scenarios
from harness import PowerCut, cancel_at, cut_power_at, shut_down_on_the_way, supported_columns

HOW = ("shutdown", "set down", "corridor", "cancel")


def case(noise: float, cards: int, at: tuple) -> dict:
    columns, seed, leg, how = at
    said = {"columns": columns, "seed": seed, "leg": leg, "how": how, "cards": cards, "noise": noise}
    harness.STREAMS.clear()
    scenarios.World = partial(harness.World, noise=noise)
    world = None
    try:
        world, deck = scenarios.ready_for_a_list(columns, seed)
        try:
            scenarios.nothing_silent(world)
        except AssertionError as err:
            return {**said, "end": "wrong before", "error": str(err)[:400]}
        when = scenarios.carrying(world, leg, cards)
        if how == "shutdown":
            shot = shut_down_on_the_way(world, when)
            world.ask(deck)
            if not shot:
                return {**said, "end": "not reached"}
            fell = shot["held"]
        elif how == "cancel":
            pressed = cancel_at(world, "carrying", when)
            if world.ask(deck)["state"] != "cancelled":
                return {**said, "end": "not reached" if not pressed else "stopped", "error": "the job did not end cancelled"}
            fell = []
        else:
            cut_power_at(world, "carrying" if how == "corridor" else "at_dst_down", when, fell=how == "corridor")
            try:
                world.ask(deck)
                return {**said, "end": "not reached"}
            except PowerCut as cut:
                disk = cut.db
            fell = list(world.twin.lost)
            world.power_returns(disk)
            world.person.attend()
        said["asked"] = dict(world.person.asked)
        said["in_doubt"] = sorted(world.verdict().suspect)
        scenarios.nothing_silent(world)
        scenarios.the_same_request_brings_the_rest(world, deck, fell)
        return {**said, "end": "ok"}
    except Exception as err:  # noqa: BLE001  every way to fail is what the sweep is for
        if world is None:
            return {**said, "end": "stopped", "error": f"before the list: {type(err).__name__}: {err}"}
        v = world.verdict()
        try:
            scenarios.nothing_silent(world)
            end = "stopped"
        except AssertionError:
            end = "silent"
        lines = [f"{f.name}:{f.lineno}" for f in traceback.extract_tb(err.__traceback__)]
        return {**said, "end": end, "error": f"{type(err).__name__}: {str(err)[:400]}", "at": lines[-4:],
                "wrong": sorted(v.wrong), "undetected": sorted(v.undetected), "lost": v.lost, "suspect": sorted(v.suspect)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cards", type=int, choices=(1, 2), default=1)
    ap.add_argument("--seeds", default="1-12")
    ap.add_argument("--noise", type=float, default=harness.TOUCH_NOISE_MM, help="touch noise, mm, one sigma")
    ap.add_argument("--out", help="write every case here, one JSON object a line")
    args = ap.parse_args()
    first, last = map(int, args.seeds.split("-"))
    todo = [(c, s, leg, how) for s in range(first, last + 1) for c in supported_columns() for leg in scenarios.LEGS for how in HOW]
    with ProcessPoolExecutor() as pool:
        done = list(pool.map(partial(case, args.noise, args.cards), todo, chunksize=4))
    if args.out:
        with open(args.out, "w") as f:
            f.writelines(json.dumps(r) + "\n" for r in done)
    ends = ("ok", "silent", "stopped", "wrong before", "not reached")
    print(f"{args.cards} on the cup, {args.noise} mm, seeds {args.seeds}: {len(done)} cases\n\n| Leg | Interruption | {' | '.join(ends)} |\n|{' --- |' * (2 + len(ends))}")
    for leg in scenarios.LEGS:
        for how in HOW:
            n = Counter(r["end"] for r in done if (r["leg"], r["how"]) == (leg, how))
            print(f"| {leg} | {how} | {' | '.join(str(n[e]) for e in ends)} |")
    for r in done:
        if r["end"] in ends[1:4]:
            print("\n" + json.dumps(r))


if __name__ == "__main__":
    main()
