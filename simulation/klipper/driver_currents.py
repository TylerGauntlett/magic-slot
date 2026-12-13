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

It also holds the pin file to ICD-02 section 2, the one statement of the currents (T-0249): each motor row there
(`Track X motor`, `Reach Y motor`, `Lift Z motor` -> stepper_x, _y, _z) gives `run <A> A RMS (<what Klipper sets>)` and
either `hold <A> A (<set>)` or `no hold current`. The section's request must be ICD-02's, and what Klipper sets must be
the figure ICD-02 gives in brackets. Without this a current wrong in the pin file and its comment together would pass.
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
ICD02 = HERE.parent.parent / "docs" / "interfaces" / "ICD-02-electrical.md"
ROW = re.compile(r"^\| (?:Track|Reach|Lift) ([XYZ]) motor\b.*$", re.M)
RUN = re.compile(r"\brun ([\d.]+) A RMS \((?:Klipper programs )?([\d.]+)", re.I)
HOLD = re.compile(r"\bhold ([\d.]+) A \(([\d.]+)\)", re.I)
NO_HOLD = re.compile(r"\bno hold current\b", re.I)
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


def icd02_currents(icd: Path = ICD02) -> dict[str, tuple[float, float, float | None, float | None]]:
    """{stepper: (run, run set, hold or None, hold set or None)} from ICD-02 section 2's motor rows."""
    text = icd.read_text()
    sec = re.search(r"^### 2\..*?(?=^### 3\.)", text, re.M | re.S)
    out = {}
    for row in ROW.finditer(sec.group(0) if sec else ""):
        cells = row.group(0).replace("**", "").split(" | ")
        load = cells[3] if len(cells) > 3 else ""
        run, hold = RUN.search(load), HOLD.search(load)
        if not run or (not hold and not NO_HOLD.search(load)):
            continue                                   # check() reports the row as unreadable
        out["stepper_" + row.group(1).lower()] = (float(run.group(1)), float(run.group(2)),
                                                  float(hold.group(1)) if hold else None,
                                                  float(hold.group(2)) if hold else None)
    return out


def check(checkout: str, pin_file: Path = REAL, icd: Path = ICD02) -> list[str]:
    got = settings(checkout, pin_file)
    stated = {m[0]: m for m in LINE.findall(pin_file.read_text())}
    problems = []
    icd_cur = icd02_currents(icd)
    for stepper in sorted(set(got) | {"stepper_x", "stepper_y", "stepper_z"}):
        if stepper not in icd_cur:
            problems.append(f"ICD-02 section 2: no readable current for {stepper} ('run <A> A RMS (<set>)' and "
                            f"'hold <A> A (<set>)' or 'no hold current')")
        elif stepper not in got:
            problems.append(f"[tmc2209 {stepper}]: ICD-02 section 2 gives its current; the pin file has no section")
        else:
            i_run, i_run_set, i_hold, i_hold_set = icd_cur[stepper]
            run, hold, run_set, hold_set = got[stepper]
            if run != i_run or hold != i_hold:
                problems.append(f"[tmc2209 {stepper}]: the pin file asks run {run:g}, hold "
                                f"{'none' if hold is None else f'{hold:g}'}; ICD-02 section 2 says run {i_run:g}, hold "
                                f"{'none' if i_hold is None else f'{i_hold:g}'}")
            if abs(run_set - i_run_set) >= 0.0005 or (i_hold_set is not None and abs(hold_set - i_hold_set) >= 0.0005):
                problems.append(f"[tmc2209 {stepper}]: Klipper sets {run_set:.3f} A run, {hold_set:.3f} A hold; "
                                f"ICD-02 section 2 says {i_run_set:.3f}"
                                f"{'' if i_hold_set is None else f', hold {i_hold_set:.3f}'}")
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
    icd_real = ICD02.read_text()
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
        # T-0249: wrong in the pin file and its comment together; only ICD-02 can catch these.
        ("the lift at 0.337 A in the section and its comment", "uart_address: 1\nrun_current: 0.31",
         "uart_address: 1\nrun_current: 0.337", "ICD-02 section 2 says run 0.31",
         ("run_current 0.31, no hold_current -> Klipper sets 0.306 A run, 0.306 A hold",
          "run_current 0.337, no hold_current -> Klipper sets 0.337 A run, 0.337 A hold")),
        ("the track's hold dropped from the section and its comment", "run_current: 0.8\nhold_current: 0.4\n",
         "run_current: 0.8\n", "ICD-02 section 2 says run 0.8, hold 0.4",
         ("run_current 0.8, hold_current 0.4 -> Klipper sets 0.795 A run, 0.398 A hold",
          "run_current 0.8, no hold_current -> Klipper sets 0.795 A run, 0.795 A hold")),
    ]
    icd_cases = [  # (what, old, new, a word the message holds): ICD-02 changed, the pin file not
        ("ICD-02 raises the reach to 0.6 A", "run **0.5 A** RMS (0.490)", "run **0.6 A** RMS (0.594)",
         "ICD-02 section 2 says run 0.6"),
        ("ICD-02's lift row loses its current", "run 0.31 A RMS (Klipper programs 0.306 A, cs 9)", "run current TBD",
         "no readable current for stepper_z"),
    ]
    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        for what, old, new, word, *also in cases:
            pairs = [(old, new)] + list(also)
            if any(real.count(o) != 1 for o, _ in pairs):
                print(f"FAIL   {what}: cannot find the text to break once")
                bad = 1
                continue
            text = real
            for o, n in pairs:
                text = text.replace(o, n)
            p = Path(tmp) / "broken.cfg"
            p.write_text(text)
            got = check(checkout, p)
            hit = [g for g in got if word in g]
            if also:   # the comment was changed with the section: the comment check alone must not be what catches it
                hit = hit if not [g for g in got if "the comment" in g or "no '-> Klipper sets'" in g] else []
            print(f"{'caught' if hit else 'FAIL  '} {what}: {hit[0] if hit else got or 'accepted'}")
            bad |= not hit
        for what, old, new, word in icd_cases:
            if icd_real.count(old) != 1:
                print(f"FAIL   {what}: cannot find the text to break once")
                bad = 1
                continue
            p = Path(tmp) / "ICD-02.md"
            p.write_text(icd_real.replace(old, new))
            hit = [g for g in check(checkout, REAL, p) if word in g]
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
        print("ok: the pin file states the current Klipper sets for every driver, and both are ICD-02 section 2's")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
