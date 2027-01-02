"""How long the pick rig's moves take on the real Klipper and Moonraker with the simulated board (T-0622). Prints, and holds nothing to a mark.

    software/service/moonraker_live/run.sh ../../../lanes/qa/cycle_time_live.py       (after release/firmware/install.sh, as `bench pages` does)

Each command of the cycle timed alone, as the cycle script sends it, at three heights of pile; then the script itself with few and with many cards.
"""
from __future__ import annotations

import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "software" / "service" / "moonraker_live"), str(ROOT / "simulation" / "twin"), str(ROOT / "lanes" / "fw"), str(ROOT / "software" / "service")]

import movetime as M  # noqa: E402
import pick_cycles  # noqa: E402
import pick_rig as B  # noqa: E402
from pick_rig import klippers, rig  # noqa: E402,F401  the fixtures

TIMES = 8


def took(what, *args) -> float:
    start = pick_cycles.now()
    what(*args)
    return pick_cycles.now() - start


def commands(rig, label: str) -> None:
    head = pick_cycles.Head(rig.api)
    head.home()
    for cards in (0, 50, 100):
        drop = M.LIMITS.plunge - cards * pick_cycles.T
        rig.board.floor = round((B.FLOOR_MM[0] + cards * pick_cycles.T) * B.PER_MM[2])
        got: dict[str, list[float]] = {}
        for _ in range(TIMES):
            for name, what, *args in (("RIG_POCKET", head.over), ("TOUCH", head.touch), ("GRIP", head.grip), ("LIFT", head.lift),
                                      ("RIG_POCKET ", head.over), ("TOUCH ", head.touch), ("RELEASE+LIFT", lambda: (head.release(), head.lift()))):
                got.setdefault(name.strip(), []).append(took(what, *args))
        planned = {"TOUCH": M.touch_travel_s(drop), "LIFT": M.lift_s(drop), "RELEASE+LIFT": M.release_s() + M.lift_s(drop)}
        for name, t in got.items():
            B.note(f"QA {label} | {cards} cards, {drop:.1f} mm | {name} | mean {statistics.mean(t):.3f} | {min(t):.3f} to {max(t):.3f} | planned {planned.get(name, 0):.3f}")


def script(rig, label: str) -> None:
    for cards in (4, 10, 100):
        hands = B.Cards(rig)
        try:
            s = B.Script(B.Shell(rig), f"python3 lanes/fw/pick_cycles.py --cards {cards} --cycles 8", hands)
            s.until()
            assert s.proc.returncode == 0, s.printed[-500:]
            t = [float(r["cycle_s"]) for r in s.rows()]
            B.note(f"QA {label} | script, {cards} cards in both | median {statistics.median(t):.3f} | {min(t):.3f} to {max(t):.3f} | grips {B.GRIPS_S}, vents {B.VENTS_S}")
        finally:
            hands.close()


def test_as_configured(rig):  # noqa: F811
    commands(rig, "as configured")
    script(rig, "as configured")


def test_a_faster_lift(rig):  # noqa: F811
    """Step 34's next pair, put in where the page says."""
    B.Shell(rig).restart(settings={"max_z_velocity": "75", "max_z_accel": "500"})
    try:
        commands(rig, "75 and 500")
    finally:
        B.Shell(rig).restart()
