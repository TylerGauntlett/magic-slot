#!/usr/bin/env python3
"""What one cycle of the pick rig takes, move by move, and the marks of TH-T4 that follow (T-0622).

    python3 lanes/qa/cycle_time.py

The moves come from `simulation/klipper/config/machine.cfg` through the twin's clock (`simulation/twin/movetime.py`), so they follow the file. The
waits between them are Klipper's own and no speed changes them: after every `M400` and every probe the planner starts again 0.25 s ahead, and `M400`
looks for the end only every 0.1 s. They were timed command by command on the real Klipper with the simulated board (`cycle_time_live.py`).
Nothing here says anything of a pump, a cup or a card.
"""
from __future__ import annotations

import dataclasses
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "simulation" / "twin"))

import movetime as M  # noqa: E402
import params as P  # noqa: E402

# Seconds over the planned moves [measured: simulated board, real Klipper v0.14.0, run 53346170463; each the same within 0.03 s at 0, 50 and 100 cards].
WAITS = {
    "touch": 1.10,              # two probes, the rise between them and an M400
    "lift": 0.42,
    "vent and lift": 0.37,      # over RELEASE's own 0.3 s and the lift
    "grip": 0.25,               # until the pins change
    "travel height": 0.15,      # RIG_POCKET before each touch: no move, one look
    "air": 0.10,                # the script reads the air's pressure before each grip
}
GRIP_PASS_S = VENT_PASS_S = 1.0         # TH-P7, typical
GRIP_WORST_S = VENT_WORST_S = 2.0       # TH-P7, worst
SECOND_LOOK_S = 4.26                    # the script takes a touch a quarter card off again, three samples [measured: the same way, run 53348742837]
TYPICAL_LESS_PUMP_S, WORST_S = 9.5, 24.0    # TH-T4
FULL, LOW, NONE = (50, 49), (2, 1), (1, 0)  # cards in the pocket picked from, and in the other: 100, 4 and 1 in the two together


def cycle(cards_a: float, cards_b: float, lim: M.Limits = M.LIMITS) -> dict[str, float]:
    """{move: seconds} of one cycle with no wait for the pump: `cards_a` in the pocket picked from, `cards_b` under the card where it lands."""
    a, b = (M.drop_mm(n * P.CARD_THICKNESS_MM) for n in (cards_a, cards_b + 1))
    back = M.move_s(dz=lim.touch_back, lim=lim)
    return {
        "two touches, down to the card": M.find_s(a, lim) + M.find_s(b, lim),
        "two touches, 2 mm up and measured": 2 * (back + M.touch_s(lim.touch_back, lim)),
        "two lifts": M.lift_s(a, lim) + M.lift_s(b, lim),
        "RELEASE's own wait": lim.release_dwell,
        "Klipper's waits": 2 * (WAITS["touch"] + WAITS["travel height"]) + WAITS["lift"] + WAITS["vent and lift"] + WAITS["grip"] + WAITS["air"],
    }


def less_pump(cards_a: float, cards_b: float, **changed: float) -> float:
    return sum(cycle(cards_a, cards_b, dataclasses.replace(M.LIMITS, **changed)).values())


def worst() -> float:
    """Nearly empty pockets, the pump at TH-P7's worst, both touches taken again; no pick tried twice."""
    return less_pump(*NONE) + GRIP_WORST_S + VENT_WORST_S - M.LIMITS.release_dwell + 2 * SECOND_LOOK_S


def main() -> None:
    print("| Part of a cycle (s) | 100 cards in the two pockets | 4 cards | 1 card |\n| --- | --- | --- | --- |")
    for name, *row in zip(cycle(*FULL), *(cycle(*n).values() for n in (FULL, LOW, NONE))):
        print(f"| {name} | " + " | ".join(f"{s:.2f}" for s in row) + " |")
    print("| **Together, no pump** | " + " | ".join(f"**{less_pump(*n):.1f}**" for n in (FULL, LOW, NONE)) + " |")

    sound = less_pump(*FULL)
    print(f"\nTypical, less the pump: {sound:.1f} s at the configured speeds; the mark {TYPICAL_LESS_PUMP_S} leaves {TYPICAL_LESS_PUMP_S - sound:.1f}")
    print(f"  with the pump at TH-P7's typical limits the whole cycle is {sound + GRIP_PASS_S + VENT_PASS_S - M.LIMITS.release_dwell:.1f} s")
    for name, changed in {"the lift at half speed and acceleration": {"max_z_velocity": 25.0, "max_z_accel": 150.0},
                          "the finding touch at 10 mm/s": {"touch_fast": 10.0},
                          "the lift at 75 mm/s and 500 mm/s2, f_z as it is": {"max_z_velocity": 75.0, "max_z_accel": 500.0},
                          "the same with f_z 75 too": {"max_z_velocity": 75.0, "max_z_accel": 500.0, "feed_z": 75.0},
                          "the lift at 100 mm/s and 800 mm/s2, f_z too": {"max_z_velocity": 100.0, "max_z_accel": 800.0, "feed_z": 100.0}}.items():
        s = less_pump(*FULL, **changed)
        print(f"  {name}: {s:.1f} s, {'over' if s > TYPICAL_LESS_PUMP_S else 'within'}")
    print(f"Worst, no pick tried twice: {worst():.1f} s; the mark {WORST_S:g} leaves {WORST_S - worst():.1f}")
    for cards, n in (("10 cards (step 28)", (5, 4)), ("100 cards", FULL)):
        print(f"2,000 cycles with {cards}: {less_pump(*n) * 2000 / 3600:.1f} h, and {2000 / 3600 * 1.7:.1f} h more with the pump at TH-P7's typical limits")
    assert sound < TYPICAL_LESS_PUMP_S and worst() < WORST_S, "TH-T4 asks more than the configured speeds give: lanes/qa/thresholds.md"


if __name__ == "__main__":
    main()
