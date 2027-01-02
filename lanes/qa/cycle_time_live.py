"""How long the pick rig's moves take on the real Klipper and Moonraker with the simulated board (T-0622). Prints, and holds nothing to a mark.

    software/service/moonraker_live/run.sh ../../../lanes/qa/cycle_time_live.py       (after release/firmware/install.sh, as `bench pages` does)

No workflow runs it: it was run from a workflow on T-0622's branch (runs 53346170463 and 53348742837), since taken out. Run it again when Klipper's version moves.

Each command of the cycle timed alone, as the cycle script sends it, at three heights of pile; then the script itself with few and with many cards.
"""
from __future__ import annotations

import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "software" / "service" / "moonraker_live"), str(ROOT / "simulation" / "twin"), str(ROOT / "lanes" / "fw"), str(ROOT / "software" / "service")]

import moonraker  # noqa: E402
import movetime as M  # noqa: E402
import pick_cycles  # noqa: E402
import pick_rig as B  # noqa: E402
from pick_rig import klippers, machine, rig  # noqa: E402,F401  the fixtures
from twin import Twin  # noqa: E402

TIMES = 8
MOVES = [("three pocket columns along the top level", (1, 2, 1), (1, 5, 1)), ("from the top level to the bottom one", (1, 3, 1), (0, 4, 1))]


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


def script(rig, label: str, piles=(4, 10, 100)) -> None:
    for cards in piles:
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


def test_a_second_look(rig):  # noqa: F811
    """What the cycle script does when a touch is a quarter card off: three more samples from where the head is."""
    head = pick_cycles.Head(rig.api)
    head.home()
    rig.board.floor = round((B.FLOOR_MM[0] + 50 * pick_cycles.T) * B.PER_MM[2])
    for _ in range(3):
        head.over()
        head.touch()
        B.note(f"QA second look, TOUCH SAMPLES=3 with the head down | {took(head.touch, 3):.3f}")
        head.lift()


def test_other_lift_speeds(rig):  # noqa: F811
    """Step 34's next pair, and half the configured one, put in where the page says."""
    try:
        for v, a in ((75, 500), (25, 150)):
            B.Shell(rig).restart(settings={"max_z_velocity": str(v), "max_z_accel": str(a)})
            script(rig, f"{v} mm/s and {a} mm/s2", (100,))
    finally:
        B.Shell(rig).restart()


def test_card_moves_against_the_twins_clock(machine):  # noqa: F811
    """The same commands to the machine's own Klipper and to the twin, 50 cards in every pocket, no wait for the vacuum on either side."""
    board, link, twin = machine.board, moonraker.MoonrakerMotion(machine.api), Twin()
    for p in twin.pockets.values():
        twin.load(p.pocket_id, ["x"] * 50)
    where = {(p.level, p.col, p.row): p.pocket_id for p in twin.pockets.values()}
    link.home()
    twin.home()

    def at(name: str) -> tuple[float, float]:
        start, was = pick_cycles.now(), twin.clock_s
        for m in (link, twin):
            getattr(m, name.split()[0])(*map(int, name.split()[1:]))
        return pick_cycles.now() - start, twin.clock_s - was

    for label, src, dst in MOVES:
        link.goto_pocket(where[src])
        twin.goto_pocket(where[src])
        out = []
        for name in ("touch", "grip", "lift", f"goto_pocket {where[dst]}", "touch", "release", "lift"):
            board.floor = round((B.FLOOR_MM[(src if len(out) < 3 else dst)[0]] + 50 * pick_cycles.T) * B.PER_MM[2])
            out.append((name, *at(name)))
        B.note(f"QA card move, {label} | Klipper {sum(o[1] for o in out):.2f} | twin {sum(o[2] for o in out):.2f} | "
               + "; ".join(f"{n.split()[0]} {k:.2f} ({t:.2f})" for n, k, t in out))
