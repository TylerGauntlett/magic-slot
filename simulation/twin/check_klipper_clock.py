"""Hold `movetime.move_s` against the real Klipper's clock (T-0082). Runs in CI (sim-klipper), not in a session.

    check_klipper_clock.py <klippy.log of timing.gcode> <klipper checkout>

`simulation/klipper/timing.gcode` makes a list of moves and, after each, has Klipper report its planner's clock
(`toolhead.print_time`) through the `_T` macro of `config/printer-timing.cfg`. The label on each report names the
straight segments just made. This script prices the same segments with `move_s` and fails if the two disagree.
It also reads, from Klipper's source, the three defaults `movetime.py` relies on because machine.cfg does not set them.

One straight move must agree to 1 ms (the first run agreed to 0.1 ms on all 31 [measured: CI job 145286998070]). A command of several moves (Z, track, Z, diagonal) is priced as stop-to-stop
segments; Klipper carries a little speed through each corner, so it may be faster, by at most CORNER_S a corner (12 ms a corner on that run).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import movetime as M

ONE_MOVE_S = 0.001
CORNER_S = 0.03


def segments(label: str) -> list[dict]:
    return [{k: float(v) for k, v in re.findall(r"([xyz])([\d.]+)", seg)} for seg in label.split(",") if seg != "-"]


def main(log: str, klipper: str) -> int:
    bad = 0
    print("== Klipper defaults movetime.py relies on")
    for file, pattern, want in (
            ("klippy/toolhead.py", r"'minimum_cruise_ratio',\s*([\d.]+)", M.KLIPPER_DEFAULT_CRUISE_RATIO),
            ("klippy/stepper.py", r"'homing_retract_dist',\s*([\d.]+)", M.KLIPPER_DEFAULT_RETRACT_MM),
            ("klippy/stepper.py", r"'second_homing_speed',\s*self\.homing_speed\s*/\s*([\d.]+)", 1 / M.KLIPPER_DEFAULT_SECOND_HOMING)):
        text = (Path(klipper) / file).read_text()
        for line in text.splitlines():
            if pattern.split("'")[1] in line:
                print(f"  {file}: {line.strip()}")
        m = re.search(pattern, text)
        ok = m is not None and abs(float(m.group(1)) - want) < 1e-9
        print(f"  {'ok' if ok else 'FAIL'}: expected {want:g}, source says {m.group(1) if m else 'nothing this script can read'}")
        bad += not ok

    reports = []                         # Klipper logs each macro error more than once: keep one of each run of repeats
    for report in re.findall(r"CommandError: T (\S+) ([\d.]+)", Path(log).read_text()):
        if not reports or report != reports[-1]:
            reports.append(report)
    if len(reports) < 10:
        print(f"FAIL: only {len(reports)} clock reports in {log}")
        return 1
    print("\n== moves\n| Segments | Klipper s | move_s s | difference s | |\n| --- | --- | --- | --- | --- |")
    for (_, t0), (label, t1) in zip(reports, reports[1:]):
        segs = segments(label)
        klipper_s = float(t1) - float(t0)
        ours = sum(M.move_s(dx=s.get("x", 0), dy=s.get("y", 0), dz=s.get("z", 0)) for s in segs)
        diff = ours - klipper_s
        ok = abs(diff) <= ONE_MOVE_S if len(segs) <= 1 else -ONE_MOVE_S <= diff <= CORNER_S * (len(segs) - 1)
        bad += not ok
        print(f"| {label} | {klipper_s:.4f} | {ours:.4f} | {diff:+.4f} | {'ok' if ok else 'FAIL'} |")
    print(f"\n{len(reports) - 1} moves compared, {bad} problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
