#!/usr/bin/env python3
"""The motor currents Klipper really programs, against what the pin file says it programs (T-0201).

    driver_currents.py <klipper checkout>               print each driver's request and setting; exit 1 on a mismatch
    driver_currents.py <klipper checkout> --self-test   each wrong statement must be caught

Klipper's TMC2209 takes `run_current` and `hold_current` as a request and programs the nearest of 32 codes
(`klippy/extras/tmc2130.py`, `TMCCurrentHelper._calc_current`). This imports that very code from the pinned checkout
and runs it on the pin file's requests, so nothing about the formula is copied here. The pin file
(`config/mcu-skr-mini-e3-v3.cfg`) states the result for each driver in a comment line of the form

    #   [tmc2209 stepper_z] run_current 0.31, no hold_current -> Klipper sets 0.306 A run, 0.306 A hold

and this fails if any driver has no such line, if the line's request is not the section's, or if the setting it gives
differs from Klipper's by 0.0005 A or more. (Without a `hold_current` Klipper holds at the run current.)
"""
from __future__ import annotations

import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_pins import read_cfg  # noqa: E402

REAL = HERE / "config" / "mcu-skr-mini-e3-v3.cfg"
LINE = re.compile(r"^#\s+\[tmc2209 (\w+)\] run_current ([\d.]+), (?:hold_current ([\d.]+)|no hold_current) -> "
                  r"Klipper sets ([\d.]+) A run, ([\d.]+) A hold\s*$", re.M)


def klipper_helper(checkout: str):
    """Klipper's own TMCCurrentHelper, with its default sense resistor read from the same source."""
    sys.path.insert(0, str(Path(checkout) / "klippy"))
    from extras import tmc2130  # noqa: E402  (Klipper's package, at the pinned tag)
    src = (Path(checkout) / "klippy" / "extras" / "tmc2130.py").read_text()
    default_r = float(re.search(r"getfloat\('sense_resistor', ([\d.]+)", src).group(1))
    return tmc2130, default_r


def settings(checkout: str, pin_file: Path = REAL) -> dict[str, tuple[float, float | None, float, float]]:
    """{stepper: (run requested, hold requested or None, run set, hold set)} for every [tmc2209 ...] section."""
    tmc2130, default_r = klipper_helper(checkout)
    out = {}
    for sec, opts in read_cfg(str(pin_file)).items():
        if not sec.startswith("tmc2209 "):
            continue
        h = object.__new__(tmc2130.TMCCurrentHelper)
        h.sense_resistor = float(opts.get("sense_resistor", default_r))
        run = float(opts["run_current"])
        hold = float(opts["hold_current"]) if "hold_current" in opts else None
        vsense, irun, ihold = h._calc_current(run, tmc2130.MAX_CURRENT if hold is None else hold)
        out[sec.split()[1]] = (run, hold, h._calc_current_from_bits(irun, vsense), h._calc_current_from_bits(ihold, vsense))
    return out


def check(checkout: str, pin_file: Path = REAL) -> list[str]:
    got = settings(checkout, pin_file)
    stated = {m[0]: m for m in LINE.findall(pin_file.read_text())}
    problems = []
    for stepper, (run, hold, run_set, hold_set) in sorted(got.items()):
        line = stated.get(stepper)
        if not line:
            problems.append(f"[tmc2209 {stepper}]: no '-> Klipper sets' line in the pin file's comment")
            continue
        _, s_run, s_hold, s_run_set, s_hold_set = line
        if float(s_run) != run or (float(s_hold) if s_hold else None) != hold:
            problems.append(f"[tmc2209 {stepper}]: the comment asks run {s_run}, hold {s_hold or 'none'}; "
                            f"the section asks run {run:g}, hold {'none' if hold is None else f'{hold:g}'}")
        for what, said, real in (("run", s_run_set, run_set), ("hold", s_hold_set, hold_set)):
            if abs(float(said) - real) >= 0.0005:
                problems.append(f"[tmc2209 {stepper}]: the comment says Klipper sets {said} A {what}; it sets {real:.3f} A")
    return problems


def self_test(checkout: str) -> int:
    real = REAL.read_text()
    if check(checkout):
        print("self-test: the real pin file fails, fix it first")
        return 1
    cases = [  # (what, old, new, a word the message holds)
        ("the lift's old 0.337 A claim", "run_current 0.31, no hold_current -> Klipper sets 0.306 A run, 0.306 A hold",
         "run_current 0.31, no hold_current -> Klipper sets 0.337 A run, 0.337 A hold", "it sets 0.306 A"),
        ("a request changed without its comment", "uart_address: 1\nrun_current: 0.31", "uart_address: 1\nrun_current: 0.337",
         "the section asks run 0.337"),
        ("hold current dropped", "run_current: 0.8\nhold_current: 0.4\n", "run_current: 0.8\n", "the section asks run 0.8, hold none"),
        ("a driver with no line", "#   [tmc2209 stepper_y]", "#   [tmc2209 stepper_q]", "no '-> Klipper sets' line"),
    ]
    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        for what, old, new, word in cases:
            if real.count(old) != 1:
                print(f"FAIL   {what}: cannot find the text to break once")
                bad = 1
                continue
            p = Path(tmp) / "broken.cfg"
            p.write_text(real.replace(old, new))
            hit = [g for g in check(checkout, p) if word in g]
            print(f"{'caught' if hit else 'FAIL  '} {what}: {hit[0] if hit else 'accepted'}")
            bad |= not hit
    return bad


def main() -> int:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    checkout = sys.argv[1]
    if "--self-test" in sys.argv[2:]:
        return self_test(checkout)
    for stepper, (run, hold, run_set, hold_set) in sorted(settings(checkout).items()):
        print(f"{stepper}: run_current {run:g} -> {run_set:.3f} A; "
              f"{'no hold_current' if hold is None else f'hold_current {hold:g}'} -> {hold_set:.3f} A at rest")
    problems = check(checkout)
    for p in problems:
        print("FAIL:", p)
    if not problems:
        print("ok: the pin file states the current Klipper sets for every driver")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
