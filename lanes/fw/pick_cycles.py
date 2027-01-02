#!/usr/bin/env python3
"""The pick rig's cycles for bench page B-002, stage 2 (T-0596): pick from one pocket, place in the other, and write down what happened.

    python3 lanes/fw/pick_cycles.py --cards 100 --cycles 500      step 12; 14 to 16 the same with other cards, 28 with --cards 10 --cycles 2000
    python3 lanes/fw/pick_cycles.py --cards 100 --cycles 100 --tray         step 32: pocket A is the tray
    python3 lanes/fw/pick_cycles.py --strokes 500 [--speed 50]              step 54: the lift up and down, no picking

Runs on the Pi, with Klipper on `rig.cfg`. It uses the machine's own commands (TOUCH, GRIP, LIFT, RELEASE), its own Moonraker client and its own
sensor code, so the times are the machine's. The lift moves by itself; the shuttle does not: you slide it when asked and press Enter.

**It stops with the pump and the valve off.** `q` at a question: the head goes up, then the numbers so far. Ctrl-C while the lift moves (or a lost login):
the same stop as the app's Stop now, and the motor lets go. Ctrl-C at a question, or an error of Klipper's or the sensor's: pump and valve off,
nothing moves. After three picks without vacuum it waits for you.

**What the log flags.** It compares a touch with the touch before it in the same pocket, as the service does, never with a number of cards times a
thickness: piles are springy. `double`: the held card stands a card or more too high on the other pile. `pile`: a pile is not as high as the last move left
it. `drop`: the vacuum went while a card was held. Nothing is put right, only counted. Heights are mm of the lift, 0 at the top.
"""
from __future__ import annotations

import argparse
import csv
import math
import re
import signal
import statistics
import sys
import threading
import time
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "software" / "service"))

import motion  # noqa: E402  (also puts simulation/twin on the path)
import moonraker  # noqa: E402
import params as P  # noqa: E402
import pi_inputs  # noqa: E402
from twin import MotionError  # noqa: E402

T = P.CARD_THICKNESS_MM
HELD_KPA = -P.Params.vacuum_ok_below_kpa   # a card is held when the line is more than this under the air (TH-P19), as in the service
VENTED_KPA = 2.0                # [assumed] let go: the line is back this near to the air. A card weighs 1.8 g, which 0.1 kPa would carry
GRIP_WAIT_S = 2.0               # TH-P7's worst case: no vacuum by then is a pick that missed
ATTEMPTS = 3                    # B-002 step 12, and the service's PICK_ATTEMPTS
MISMATCH_MM = 0.15              # TH-H1
MOUTH_MM = (P.POCKET_CAPACITY * T + P.POCKET_MOUTH_MM) / 2      # higher than this over the floor is no pile (pickplace.in_mouth_mm)
TOP_Z, DOWN_Z = -1.0, -142.3    # step 54's stroke: the machine's, top level's travel height to an empty bottom pocket (ICD-03 section 5)
COLUMNS = ["cycle", "time", "from", "to", "cards_from", "cards_to", "touch_z", "expected_z", "attempts", "grip_s", "held_kpa", "place_z",
           "place_expected_z", "vent_s", "cycle_s", "moved", "flags"]


def now() -> float:
    """Seconds on Klipper's own clock (klippy/chelper/pyhelper.c), which runs on this same Pi. `time.monotonic()` drifts from it."""
    return time.clock_gettime(time.CLOCK_MONOTONIC_RAW)


class Quit(Exception):
    """`q` at a question, or nobody there to answer."""


class Stopped(Exception):
    """The run cannot go on; the text says why."""


def ask(text: str) -> str:
    """A question. Nothing moves until it is answered."""
    try:
        said = input(f"\a{text} ").strip()
    except EOFError:
        raise Quit from None
    if said.lower() == "q":
        raise Quit
    return said


class Line:
    """The vacuum line, read all the time on a thread of its own: [(seconds, kPa)] of the last half hour or so."""

    def __init__(self):
        self.sensor, self.seen, self.failed = pi_inputs.VacuumSensor(), deque(maxlen=200000), None
        self.air = 0.0
        self._end = threading.Event()
        self._thread = threading.Thread(target=self._read, daemon=True)
        self._thread.start()

    def _read(self) -> None:
        while not self._end.is_set():
            try:
                self.seen.append((now(), self.sensor.kpa()))
            except Exception as err:  # noqa: BLE001  told to whoever looks next
                self.failed = err
                return

    def since(self, t: float) -> list[tuple[float, float]]:
        """[(seconds, kPa under the air)] from `t` on."""
        if self.failed is not None:
            raise Stopped(f"the vacuum sensor: {self.failed}")
        out = []
        for i in range(len(self.seen) - 1, -1, -1):             # from the newest: a run has very many, a question needs a few
            at, kpa = self.seen[i]
            if at < t:
                break
            out.append((at, self.air - kpa))
        return out[::-1]

    def first(self, t: float, what, wait: float) -> float | None:
        """Seconds from `t` to the first reading that `what` is true of, or None after `wait`."""
        while True:
            for at, under in self.since(t):
                if at - t > wait:
                    return None
                if what(under):
                    return at - t
            if now() > t + wait + 0.5:
                return None
            time.sleep(0.01)

    def zero(self) -> None:
        """Measure the air: the pump is off and the line open."""
        t = now()
        self.first(t, lambda _: False, 0.1)
        got = [self.air - under for _, under in self.since(t)]
        if not got:
            raise Stopped("the vacuum sensor gives no reading")
        air = statistics.mean(got)
        if not pi_inputs.AIR_KPA[0] <= air <= pi_inputs.AIR_KPA[1]:
            raise Stopped(f"with the pump off the vacuum sensor reads {air:.0f} kPa, which is not the air's pressure")
        self.air = air

    def holds(self) -> bool:
        t = now()
        self.first(t, lambda _: True, 1.0)
        got = self.since(t)
        if not got:
            raise Stopped("the vacuum sensor gives no reading")
        return got[-1][1] > HELD_KPA

    def close(self) -> None:
        self._end.set()
        self._thread.join(1)
        self.sensor.close()


class Head:
    """The rig's lift, pump and valve through the machine's own client."""

    def __init__(self, socket):
        self.m = moonraker.MoonrakerMotion(Path(socket).expanduser())
        self.moving = False                     # a command is under way: Ctrl-C then has to stop the lift, not only the pump
        self.at_home = None                     # the lift motor's step count when HOME found the switch
        try:
            settings = self.status("configfile", "settings")
        except (OSError, moonraker.Refused) as err:
            raise Stopped(f"Klipper does not answer ({err}): is the board plugged in, and did setup L go through?") from err
        if "gcode_macro rig_pocket" not in (settings or {}):
            raise Stopped("Klipper is not ready, or not on rig.cfg: B-002, setup L")
        self.dwell = sum(map(int, re.findall(r"G4 P(\d+)", settings["gcode_macro release"]["gcode"]))) / 1000

    def status(self, thing: str, field: str):
        return self.m.moonraker.ask("printer.objects.query", {"objects": {thing: [field]}}, 10)["status"].get(thing, {}).get(field)

    def do(self, command, *args) -> None:
        self.moving = True
        command(*args)
        self.moving = False

    def send(self, line: str) -> None:
        self.do(self.m._run, "touch", line)     # a line the client has no name for; "touch" sets how long to wait for its answer

    def switched(self) -> float:
        """When the pins of the command just sent do, or did, change: Klipper plans about 0.2 s ahead, and says by how much. Its own moment is
        taken, not ours: an answer may be 50 ms and more under way."""
        got = self.m.moonraker.ask("printer.objects.query", {"objects": {"toolhead": ["print_time", "estimated_print_time"]}}, 10)
        clock = got["status"]["toolhead"]
        return got["eventtime"] + clock["print_time"] - clock["estimated_print_time"]

    def home(self) -> float | None:
        """-> how far off the lift came home, mm of lost steps, if its motor has held since the last time."""
        held = self.m.homed
        self.do(self.m.home)
        last = (self.status("endstop_phase", "last_home") or {}).get("stepper_z")
        was, self.at_home = self.at_home, last and last["mcu_position"]
        if not held or was is None or last is None:
            return None
        z = self.status("configfile", "settings")["stepper_z"]
        return (self.at_home - was) * z["rotation_distance"] / z["microsteps"] / z["full_steps_per_rotation"]

    def over(self) -> None:
        """Up at travel height. The motor lets go after ten minutes of waiting for a person, with no card held: then home first."""
        if not self.m.homed:
            self.at_home = None
            self.do(self.m.home)
        self.send("RIG_POCKET")

    def touch(self, samples: int = 1) -> float:
        self.do(self.m.touch, samples)
        return self.m.last_probe_z

    def grip(self) -> float:
        self.do(self.m.grip)
        return self.switched()

    def release(self) -> float:
        self.do(self.m.release)
        return self.switched() - self.dwell

    def lift(self) -> None:
        self.do(self.m.lift)

    def off(self) -> str:
        """Pump and valve off, whatever state the rest is in; nothing else moves. -> what to tell the person."""
        try:
            self.m.release()
            return "Pump and valve are off. The lift stays where it is"
        except MotionError:                     # a stopped Klipper has them off already; one that does not answer is stopped
            return self.stop()

    def stop(self) -> str:
        try:
            self.m.emergency_stop()
            return "Stopped: pump, valve and motor are off. FIRMWARE_RESTART, wait ten seconds, then HOME"
        except MotionError as err:
            return f"NOBODY ANSWERS ({err}): PULL THE 24 V PLUG"


class Pocket:
    def __init__(self, name: str):
        self.name, self.cards = name, 0
        self.floor = 0.0                        # where the empty cup's switch trips on its floor
        self.top: float | None = None           # and on its pile now, by the last touch and the moves since; None: unknown


class Cycles:
    def __init__(self, args, head: Head, line: Line, log):
        self.args, self.head, self.line = args, head, line
        self.out, self.rows, self.events = csv.writer(log), [], []
        self.log = log
        self.a, self.b = Pocket("the tray" if args.tray else "pocket A"), Pocket("pocket B")
        self.hang = 0.0                         # how much lower a held card trips the switch than the same card lying there (the cup is drawn flat)
        self.here: Pocket | None = None         # the pocket under the cup
        self.off_home = None
        self.out.writerow(COLUMNS)

    # ---- small things ----------------------------------------------------------------------------------------------
    def write(self, row: dict) -> None:
        self.out.writerow([row.get(c, "") if not isinstance(row.get(c), float) else f"{row[c]:.3f}" for c in COLUMNS])
        self.log.flush()

    def event(self, text: str) -> None:
        """A line of the log that is no cycle."""
        self.events.append(text)
        self.write({"cycle": len(self.rows), "time": time.strftime("%H:%M:%S"), "flags": text})
        print("   ", text, flush=True)

    def bring(self, pocket: Pocket, more: str = "") -> None:
        if self.here is not pocket or more:
            ask(f"{pocket.name} under the cup{more}, hands away: Enter (q ends)")
            self.here = pocket

    def find(self, pocket: Pocket, expected: float | None = None) -> float:
        """Touch what is in the pocket. A reading that is a quarter card off is taken again, three times, and averaged."""
        while True:
            self.head.over()
            z = self.head.touch()
            if expected is not None and abs(z - expected) > T / 4:
                z = self.head.touch(3)
            if z - pocket.floor <= MOUTH_MM:
                return z
            self.head.lift()
            self.event(f"stopped at {z:.2f}, over any pile in {pocket.name}")
            ask(f"The cup met something in the mouth of {pocket.name}. Is the pocket under the cup, is a card stuck there? Put it right: Enter (q ends)")

    # ---- one pick and one place ----------------------------------------------------------------------------------------
    def pick(self, row: dict, src: Pocket) -> bool:
        """The head is down on the pile. -> a card hangs at travel height."""
        for attempt in range(1, ATTEMPTS + 1):
            row["attempts"] = attempt
            if attempt > 1:
                self.head.over()
                self.head.touch()
            self.line.zero()
            t = self.head.grip()
            grip_s = self.line.first(t, lambda under: under > HELD_KPA, GRIP_WAIT_S)
            if grip_s is not None:
                row["grip_s"], held = grip_s, now()
                self.head.lift()
                row["held_kpa"] = min(under for _, under in self.line.since(held))
                if row["held_kpa"] > HELD_KPA and self.line.holds():
                    self.held_from = held
                    return True
                row["flags"].append("drop in the lift")
            self.head.release()
            self.head.lift()
            if grip_s is not None:
                self.dropped(row, src)
                return False
        row["flags"].append(f"no vacuum in {ATTEMPTS} tries")
        src.top = None
        row["ask"] = (f"Three picks without vacuum. Look at the pile in {src.name} and at the cup; put a card that moved back: Enter (q ends)")
        return False

    def dropped(self, row: dict, src: Pocket) -> None:
        src.top = None
        row["ask"] = f"The card fell off. Put it back flat on the pile in {src.name}: Enter (q ends)"

    def place(self, row: dict, src: Pocket, dst: Pocket) -> None:
        """A card hangs over `dst`."""
        want = None if dst.top is None else dst.top + T + self.hang
        row["place_expected_z"] = dst.floor + (dst.cards + 1) * T + self.hang
        row["place_z"] = z = self.find(dst, want)
        row["held_kpa"] = min(under for _, under in self.line.since(self.held_from))
        kept = self.line.holds()
        off = 0.0 if want is None else z - want
        moved = 1 + round(off / T) if abs(off) > MISMATCH_MM else 1
        if not kept:
            row["flags"].append("drop")
        elif moved != 1:
            row["flags"].append(f"double ({moved} cards)" if moved > 1 else "nothing under the cup")
        t = self.head.release()
        row["vent_s"] = self.line.first(t, lambda under: under < VENTED_KPA, GRIP_WAIT_S)
        if row["vent_s"] is None:
            row["flags"].append("no vent")
        self.head.lift()
        row["moved"] = moved = max(moved, 0)
        src.cards, dst.cards = src.cards - moved, dst.cards + moved
        dst.top = z - self.hang
        src.top = None if src.top is None else src.top - moved * T

    def move(self, row: dict, src: Pocket, dst: Pocket) -> bool:
        """The cycle itself, from the touch on. Fills in `row`. -> False: `src` was empty."""
        start = now()
        z = self.find(src, src.top)
        empty = z < src.floor + T / 2
        if src.top is not None and abs(z - src.top) > MISMATCH_MM:
            off = round((z - src.top) / T) or math.copysign(0.5, z - src.top)
            row["flags"].append(f"pile {off:+g} cards")
            src.cards += int(off)
        if empty:
            self.head.lift()
            if row["flags"] or src.cards:
                self.event(f"{src.name} is empty, by the script's count it had {row['cards_from']}")
            src.cards, src.top = 0, src.floor
            return False
        row["touch_z"] = src.top = z
        if self.pick(row, src):
            busy = now() - start
            self.bring(dst)
            if self.line.holds():
                start = now()
                self.place(row, src, dst)
                row["cycle_s"] = busy + now() - start
            else:
                row["flags"].append("drop on the way")
                self.head.release()
                self.dropped(row, src)
        return True

    def cycle(self, src: Pocket, dst: Pocket) -> bool:
        """-> False: `src` was empty, and nothing was picked."""
        if dst.top is None:                     # after a count by hand: a double set down there could not be told
            self.bring(dst)
            dst.top = self.find(dst)
            self.head.lift()
        self.bring(src)
        row = {"cycle": len(self.rows) + 1, "time": time.strftime("%H:%M:%S"), "from": src.name, "to": dst.name, "cards_from": src.cards,
               "cards_to": dst.cards, "expected_z": src.floor + src.cards * T, "flags": []}
        try:
            if not self.move(row, src, dst):
                return False
        except BaseException:
            self.write({**row, "flags": "; ".join([*row["flags"], "cut short"])})
            raise
        self.rows.append(row)
        self.write({**row, "flags": "; ".join(row["flags"])})
        seen = "  ".join(f"{c} {row[c]:.2f}" for c in ("touch_z", "grip_s", "vent_s", "cycle_s") if isinstance(row.get(c), float))
        print(f"{row['cycle']:5d}  {seen}  {'  '.join(row['flags'])}", flush=True)
        if "ask" in row:                        # only now: the log has the cycle, whatever the answer is
            ask(row["ask"])
            self.here = None
        return True

    # ---- the run -------------------------------------------------------------------------------------------------------
    def prepare(self) -> None:
        """Both floors, and one card whose number nobody doubts: what a held card reads."""
        self.head.home()
        for p in (self.a, self.b):
            self.bring(p, ", EMPTY")
            self.head.over()
            p.floor = p.top = self.head.touch(3)
            self.head.lift()
        self.bring(self.a, " with ONE card in it")
        row: dict = {"flags": []}
        self.head.over()
        one = self.head.touch(3)
        if not T / 2 < one - self.a.floor < 1.5 * T:
            raise Stopped(f"one card stands {one - self.a.floor:.2f} mm over the floor of {self.a.name}, not about {T}: start again")
        if not self.pick(row, self.a):
            raise Stopped("the first card was not picked: start again")
        self.hang = self.head.touch(3) - one
        self.head.release()
        self.head.lift()
        self.event(f"floors {self.a.floor:.3f} and {self.b.floor:.3f}; one card {one - self.a.floor:.3f} mm; held, it trips the switch {self.hang:+.3f} mm from "
                   "where it does lying down")

    def count(self) -> None:
        """Step 13: the person's count, and from here on the script's."""
        two = self.a, self.b
        while True:
            said = ask(f"Count the cards: {self.a.name} and {self.b.name}, two numbers (the script has {self.a.cards} and {self.b.cards}; Enter alone: not counted):")
            if not said or re.fullmatch(r"\d+\D+\d+", said):
                break
        self.here = None
        if not said:
            return
        hand = [int(n) for n in re.findall(r"\d+", said)]
        same = hand == [p.cards for p in two]
        self.event(f"counted by hand {hand[0]} and {hand[1]}, by the script {self.a.cards} and {self.b.cards}" + ("" if same else ": UNFLAGGED"))
        for p, n in zip(two, hand):
            p.cards, p.top = n, None

    def run(self) -> None:
        self.prepare()
        self.a.cards, self.a.top = self.args.cards, None
        self.bring(self.a, f" with all {self.args.cards} cards in it")
        src, dst = self.a, self.b
        empty = 0
        while len(self.rows) < self.args.cycles:
            n = len(self.rows)
            if not self.cycle(src, dst):
                empty += 1
                if empty == 2:
                    raise Stopped("both pockets read empty")
                if self.args.tray:
                    ask("The tray is empty. Put all cards from pocket B back into it: Enter (q ends)")
                    self.a.cards, self.a.top, self.b.cards, self.b.top = self.a.cards + self.b.cards, None, 0, self.b.floor
                    self.here = None
                else:
                    src, dst = dst, src
                continue
            empty = 0
            if (n + 1) % 100 == 0 or n + 1 == self.args.cycles:
                self.count()
            elif self.args.tray and (n + 1) % 10 == 0:
                ask("Pull the tray right out and push it home: Enter (q ends)")
                self.a.top = None               # it may come to rest up to 0.55 mm higher or lower (TH-Y3)
        self.off_home = self.head.home()

    def numbers(self) -> list[str]:
        """What B-002's record asks for."""
        rows = self.rows
        has = lambda c: [r[c] for r in rows if isinstance(r.get(c), float)]
        flagged = lambda word: sum(any(f.startswith(word) for f in r["flags"]) for r in rows)
        spread = lambda c: f"typical {statistics.median(has(c)):.2f}, worst {max(has(c)):.2f} s" if has(c) else "none"
        off = [abs(r["touch_z"] - r["expected_z"]) for r in rows] + [abs(r["place_z"] - r["place_expected_z"]) for r in rows if "place_z" in r]
        return [f"cycles: {len(rows)}",
                f"TH-P1  hand counts that differ from the log: {sum(e.endswith('UNFLAGGED') for e in self.events)} of {sum(e.startswith('counted') for e in self.events)}",
                f"TH-P2  doubles the log flagged: {flagged('double')}; piles that were not as high as they should be: {flagged('pile')}",
                f"TH-P3  missed at first, then picked: {sum(r['attempts'] > 1 and 'grip_s' in r for r in rows)}",
                f"TH-P4  no vacuum in {ATTEMPTS} tries: {flagged('no vacuum')}",
                f"TH-P5  dropped: {flagged('drop')}",
                f"TH-P7  valve switch to grip: {spread('grip_s')}; to vent: {spread('vent_s')}",
                f"TH-T4  one cycle, your part left out: {spread('cycle_s')}",
                f"weakest vacuum with a card held: {min(has('held_kpa')):.1f} kPa under the air" if has("held_kpa") else "no card was held",
                f"step 12  largest distance of a touch from where it was expected: {max(off):.2f} mm" if off else "no touch",
                *([] if self.off_home is None else [f"the lift came home {self.off_home:+.3f} mm off: over 0.1 mm it lost steps"])]


def strokes(head: Head, args) -> list[str]:
    ask(f"Shuttle and pockets off the deck, nothing under the cup, hands away. {args.strokes} strokes at {args.speed:g} mm/s: Enter (q ends)")
    head.home()
    start = time.monotonic()
    for done in range(1, args.strokes + 1):
        for z in (DOWN_Z, TOP_Z):
            head.send(f"G90\nG1 Z{z} F{args.speed * 60:g}\nM400")
        if done % 10 == 0 or done == args.strokes:
            print(f"{done:5d} strokes, {(time.monotonic() - start) / 60:.1f} min", flush=True)
    off = head.home()
    return [f"strokes: {args.strokes} at {args.speed:g} mm/s, {(time.monotonic() - start) / 60:.1f} min",
            "no step count" if off is None else f"the lift came home {off:+.3f} mm off: over 0.1 mm it lost steps"]


def parse(argv=None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cards", type=int, default=100, help="how many go into pocket A (1 to 100)")
    ap.add_argument("--cycles", type=int, default=500)
    ap.add_argument("--tray", action="store_true", help="step 32: pocket A is the tray; you work it every 10 cycles")
    ap.add_argument("--strokes", type=int, help="step 54: only the lift, this many times down and up")
    ap.add_argument("--speed", type=float, default=50.0, help="mm/s, with --strokes")
    ap.add_argument("--log", type=Path, help="the log's file (default: picks-<date>-<time>.csv here); an existing one is never written over")
    ap.add_argument("--socket", default=str(moonraker.SOCKET), help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    if not 1 <= args.cards <= P.POCKET_CAPACITY or args.cycles < 1 or (args.strokes is not None and args.strokes < 1) or args.speed <= 0:
        ap.error("--cards is 1 to 100, and the others are over 0")
    return args


def main() -> int:
    args = parse()

    def told(*_):
        raise KeyboardInterrupt
    for name in ("SIGINT", "SIGHUP", "SIGTERM"):        # Ctrl-C also when started in the background; the login went, and nobody sees the next move
        signal.signal(getattr(signal, name), told)
    head = line = run = None
    result, why = [], ""
    path = args.log or Path(time.strftime("picks-%Y%m%d-%H%M%S.csv"))
    try:
        head = Head(args.socket)
        if args.strokes:
            result = strokes(head, args)
        else:
            line = Line()
            with open(path, "x", newline="") as log:
                run = Cycles(args, head, line, log)
                try:
                    run.run()
                finally:
                    why = ended(head)
    except Quit:
        why = "Ended by you. " + why
    except KeyboardInterrupt:
        why = "Ended by Ctrl-C. " + (why or ended(head))
    except (Stopped, MotionError, moonraker.Refused, OSError) as err:
        why = f"STOPPED: {err}. " + (why or ended(head))
    finally:
        if head is not None:
            head.m.close()
        if line is not None:
            line.close()
    if run is not None and run.rows:
        result = run.numbers()
        path.with_suffix(".txt").write_text("\n".join([" ".join(sys.argv[1:]), *result, why, ""]))
    print("", *result, *([why] if why else []), *([f"log: {path}"] if run is not None else []), sep="\n", flush=True)
    return 1 if why.startswith("STOPPED") else 0


def ended(head) -> str:
    """However the run ended, this is the last thing it sends."""
    for name in ("SIGINT", "SIGHUP", "SIGTERM"):        # a second Ctrl-C must not cut it short
        signal.signal(getattr(signal, name), signal.SIG_IGN)
    if head is None:
        return ""
    error = sys.exc_info()[0]
    if error is not None and issubclass(error, KeyboardInterrupt) and head.moving:
        return head.stop()
    said = head.off()
    if error is None or issubclass(error, Quit):
        try:
            head.m.lift()
            return "Pump and valve are off and the head is up"
        except MotionError:
            pass
    return said


if __name__ == "__main__":
    sys.exit(main())
