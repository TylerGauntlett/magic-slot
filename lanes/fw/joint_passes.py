#!/usr/bin/env python3
"""The cart's 1,000 passes over the joints for bench page B-006, step 4.4 (T-0620, pass mark TH-J2l (b)).

    python3 lanes/fw/joint_passes.py --passes 1000

Runs on the Pi of the finished machine, with the service `card-catalog` stopped. It sends HOME and MEASURE_WALL, runs the cart between the first and the
last pocket of the top level's rear row at the machine's own travel speed, and ends with MEASURE_WALL again. One pass is one way, so each takes the
pinion over every joint of the rack once, the end cap's too. The lift stays at the top and nothing is picked up.

**A slip is not passed over.** HOME compares the track motor's step count with the last HOME's and counts a slip in `track_slips` (machine.cfg,
_TRACK). The script sends HOME after every 100 passes and after the last MEASURE_WALL, and ends at the first slip. The last MEASURE_WALL comes before
that HOME, so steps lost in the last passes show in its travel too.

**It stops safely.** Ctrl-C, a lost login, or no answer: the same stop as the app's Stop now; the motors let go where the cart is. An error of Klipper's
(a cover opened, say): the cart has ended its move, and nothing more is sent.
"""
from __future__ import annotations

import argparse
import signal
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "software" / "service"))

import motion  # noqa: E402  (also puts simulation/twin on the path)
import moonraker  # noqa: E402
from twin import MotionError  # noqa: E402

SPEED, ACCEL = 200.0, 1000.0    # mm/s, mm/s²: TH-J2l's, and machine.cfg's
LOOK_EVERY = 100                # passes between two HOMEs; the service homes every 100 cards
STEP_MM = 0.5                   # TH-J2l: MEASURE_WALL moves by this much at a time


class Stopped(Exception):
    """The run cannot go on; the text says why."""


class Passes:
    def __init__(self, m, count: int, say):
        self.m, self.count, self.say = m, count, say
        self.done, self.sent, self.slips = 0, False, None         # sent: a command that moves has gone out, so a stop has something to stop

    def ready(self) -> None:
        """Before anything moves: does the firmware answer, and is it set as the pass mark asks?"""
        try:
            state = self.m.state
            limits = self.m.moonraker.ask("printer.objects.query", {"objects": {"toolhead": ["max_velocity", "max_accel"]}}, 10)["status"].get("toolhead", {})
        except (MotionError, moonraker.Refused, OSError, ValueError) as err:
            raise Stopped(f"Klipper does not answer ({err}): is the machine's 24 V plug in?") from err
        if state != motion.READY:
            raise Stopped(f"Klipper reads `{state}`, not `ready`: send FIRMWARE_RESTART, wait ten seconds, start again")
        if (limits.get("max_velocity"), limits.get("max_accel")) != (SPEED, ACCEL):
            raise Stopped(f"the machine is set to {limits.get('max_velocity')} mm/s and {limits.get('max_accel')} mm/s², the step asks for {SPEED:g} and {ACCEL:g}: "
                          f"send SET_VELOCITY_LIMIT VELOCITY={SPEED:g} ACCEL={ACCEL:g}, start again")

    def home(self) -> None:
        """HOME, which also says whether the track motor has slipped since the last one."""
        before = self.slips
        self.m.home()
        self.slips = self.m.track_slips
        if before is not None and self.slips != before:
            raise Stopped(f"the track motor slipped in the last {(self.done - 1) % LOOK_EVERY + 1} of {self.done} passes: `said` shows by how many steps")

    def wall(self) -> float:
        travel = self.m.measure_wall()
        self.say(f"MEASURE_WALL travel {travel:.2f} mm: {self.m.wall_columns} columns")
        return travel

    def ends(self) -> tuple[int, int]:
        """The leftmost and the rightmost pocket of the top level's rear row."""
        top = max(p.level for p in self.m.pockets.values())
        rear = min(p.xy[1] for p in self.m.pockets.values())
        row = sorted((p.xy[0], n) for n, p in self.m.pockets.items() if p.level == top and p.xy[1] == rear)
        return row[0][1], row[-1][1]

    def run(self) -> None:
        self.ready()
        self.sent = True                        # `slips` is None: what an earlier session lost is not this run's
        self.home()
        before = self.wall()
        ends = self.ends()
        self.m.goto_pocket(ends[0])
        self.say(f"{self.count} passes between pockets {ends[0]} and {ends[1]}. Ctrl-C stops the cart at once")
        start = time.monotonic()
        while self.done < self.count:
            self.m.goto_pocket(ends[(self.done + 1) % 2])
            self.done += 1
            if self.done % LOOK_EVERY == 0 and self.done < self.count:
                self.home()
                self.m.goto_pocket(ends[self.done % 2])
                self.say(f"{self.done:5d} passes, {(time.monotonic() - start) / 60:.1f} min, no slip")
        minutes = (time.monotonic() - start) / 60
        after = self.wall()
        self.home()
        off = after - before
        self.say(f"{self.done} passes in {minutes:.1f} min, no error, no slip. The travel is {off:+.2f} mm from before them"
                 + ("" if abs(off) <= STEP_MM + 1e-6 else f": OVER {STEP_MM} mm"))


def stop(m) -> str:
    try:
        m.emergency_stop()
        return "Stopped: the motors are off. Send FIRMWARE_RESTART, wait ten seconds, then HOME"
    except MotionError as err:
        return f"NOBODY ANSWERS ({err}): PULL THE 24 V PLUG"


def parse(argv=None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--passes", type=int, default=1000, help="how many, one way each (default 1000)")
    ap.add_argument("--log", type=Path, help="where the printed lines are kept (default: joint-passes-<date>-<time>.txt here)")
    ap.add_argument("--socket", default=str(moonraker.SOCKET), help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    if args.passes < 1:
        ap.error("--passes is 1 or more")
    return args


def main() -> int:
    args = parse()

    def told(*_):
        raise KeyboardInterrupt
    signals = [getattr(signal, name) for name in ("SIGINT", "SIGHUP", "SIGTERM")]       # SIGHUP: the login went, and nobody sees the cart
    for s in signals:
        signal.signal(s, told)
    path = args.log or Path(time.strftime("joint-passes-%Y%m%d-%H%M%S.txt"))
    with open(path, "x") as log:
        def say(text: str) -> None:
            print(text, file=log, flush=True)
            try:
                print(text, flush=True)
            except OSError:                     # the login went; the file has it
                pass
        m = moonraker.MoonrakerMotion(Path(args.socket).expanduser())
        run = Passes(m, args.passes, say)
        why = ""
        try:
            run.run()
        except (KeyboardInterrupt, Stopped, MotionError, OSError) as err:
            for s in signals:                   # a second Ctrl-C must not cut the stop short
                signal.signal(s, signal.SIG_IGN)
            mine = isinstance(err, KeyboardInterrupt)
            why = "Ended by Ctrl-C or a lost login" if mine else f"STOPPED: {' '.join(motion.text(err).split())}"
            if run.sent and (mine or isinstance(err, motion.LinkError)):        # the cart may be under way
                why += f". {stop(m)}"
            why += f". {run.done} of {args.passes} passes made"
        finally:
            m.close()
        if why:
            say(why)
        say(f"log: {path}")
    return 1 if why else 0


if __name__ == "__main__":
    sys.exit(main())
