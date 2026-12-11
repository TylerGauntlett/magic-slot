#!/usr/bin/env python3
"""The control board's pin file against ICD-02 and the board itself (T-0099).

    python3 simulation/klipper/check_pins.py                       # ICD-02 and the pin files only (no Klipper needed)
    python3 simulation/klipper/check_pins.py --klipper-cfg K.cfg --dict D.dict
                                                                   # also against Klipper's own config for the board
                                                                   # and the board build's data dictionary
    python3 simulation/klipper/check_pins.py --self-test           # each check must catch its own broken pin file

Exit 0 only if every check holds. What it checks:

 1. ICD-02 section 2 names each board pin once: no pin in two rows (spares included).
 2. Every pin ICD-02 assigns to a job is in the real pin file (`config/mcu-skr-mini-e3-v3.cfg`) once and only once.
 3. No pin ICD-02 lists as spare is used, and no alias is on a pin ICD-02 does not list, except a motor socket's own
    direction and enable pins and the drivers' UART, which ICD-02 leaves implied (taken from Klipper's config, 5).
 4. The Linux-process pin file defines the same alias names, and every alias machine.cfg uses is defined.
 5. With --klipper-cfg (Klipper's config/generic-bigtreetech-skr-mini-e3-v3.0.cfg at the pinned tag): each motor's
    step, direction and enable pins, its endstop pin, its driver's UART pins and address are the ones Klipper gives
    for the socket whose step pin ICD-02 names. Inversion (`!`) is the machine's to choose and is ignored.
 6. With --dict (the data dictionary of the board's firmware build): every pin in the pin file exists on the
    processor. Klipper itself only checks the pins a section uses, so an alias nobody uses yet (COVER, WALL_END
    until T-0122 and T-0169) would otherwise go unchecked.
 7. Each alias name is on the pin of its own ICD-02 row (T-0201): `FUNCTION` below names, for every alias, the row
    (and for a motor pin, the word before the pin in that row: step, dir or enable). Swapping PUMP and LIGHTS, COVER
    and WALL_END, or a motor's DIR and ENABLE passes checks 1 to 4 and fails here. A new alias needs a line in
    `FUNCTION`; a row renamed in ICD-02 fails until `FUNCTION` follows.
 8. A board pin written directly in a section rather than through an alias (T-0201), in the real pin file or in
    machine.cfg, is held to the same rules: never a spare, never a pin ICD-02 does not list, never a pin that has an
    alias (use the alias). Only the drivers' UART pins may be written directly, in the real pin file. machine.cfg is
    shared by both controllers, so a board pin there is always refused.
 9. Switch polarity (T-0244): where ICD-02 section 2 gives a pin with its modifiers (`^PC0`, `^PA1`: pull-up, and `!`
    for invert), every machine.cfg line that uses that pin's alias carries the same modifiers, and every such pin is
    used. ICD-02 wires the switches normally closed and reads them `^PIN`; a `!` there reads each switch pressed at
    rest and a broken wire as not pressed.
"""
import argparse
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ICD02 = os.path.join(ROOT, "docs", "interfaces", "ICD-02-electrical.md")
CFG = os.path.join(HERE, "config")
REAL = os.path.join(CFG, "mcu-skr-mini-e3-v3.cfg")
LINUX = os.path.join(CFG, "mcu-linux.cfg")
MACHINE = os.path.join(CFG, "machine.cfg")

PIN = re.compile(r"\bP[A-F]\d{1,2}\b")
ROLE = re.compile(r"\b(step|dir|enable)\s+(P[A-F]\d{1,2})\b")
STEPPERS = ("stepper_x", "stepper_y", "stepper_z", "extruder")

# Check 7: each alias name -> (the start of its ICD-02 section 2 row, the pin's role in a motor row or None).
FUNCTION = {
    "X_STEP": ("Track X motor", "step"), "X_DIR": ("Track X motor", "dir"), "X_ENABLE": ("Track X motor", "enable"),
    "Y_STEP": ("Reach Y motor", "step"), "Y_DIR": ("Reach Y motor", "dir"), "Y_ENABLE": ("Reach Y motor", "enable"),
    "Z_STEP": ("Lift Z motor", "step"), "Z_DIR": ("Lift Z motor", "dir"), "Z_ENABLE": ("Lift Z motor", "enable"),
    "X_STOP": ("X home switch", None), "Y_STOP": ("Y home switch", None), "Z_STOP": ("Z home switch", None),
    "PUMP": ("Vacuum pump", None), "VALVE": ("Vent valve", None), "LIGHTS": ("Camera lights", None),
    "CUP_SWITCH": ("Cup contact switch", None), "COVER": ("Cover loop", None), "WALL_END": ("Wall-end switch", None),
}


def icd02_pins(path, roles=None):
    """Section 2's table -> ({pin: function} assigned, {pin: function} spare, [problems]). If `roles` is a dict, it
    gains {pin: 'step' | 'dir' | 'enable'} for the pins a motor row names that way."""
    text = open(path, encoding="utf-8").read()
    m = re.search(r"^### 2\..*?$(.*?)^### 3\.", text, re.S | re.M)
    if not m:
        return {}, {}, ["ICD-02 has no section 2 table"]
    used, spare, seen, problems = {}, {}, {}, []
    roles = {} if roles is None else roles
    for line in m.group(1).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3 or cells[0] in ("Function", "---") or set(cells[0]) <= set("- "):
            continue
        func = re.sub(r"\*\*|`", "", cells[0]).split(",")[0].split(" (")[0].strip()
        pins = PIN.findall(cells[2].split("(")[0] if "Spare" not in cells[0] else cells[2])
        roles.update({p: r for r, p in ROLE.findall(cells[2])})
        for p in pins:
            if p in seen:
                problems.append(f"ICD-02 section 2 names {p} twice: '{seen[p]}' and '{func}'")
            seen[p] = func
            (spare if func.lower().startswith("spare") else used)[p] = func
    return used, spare, problems


def read_cfg(path):
    """A Klipper config file -> {section: {option: value}} (continuation lines joined; comments dropped)."""
    out, sec, key = {}, None, None
    for raw in open(path, encoding="utf-8"):
        line = raw.split("#")[0].rstrip()
        if not line.strip():
            continue
        if line.startswith("["):
            sec, key = line.strip()[1:-1], None
            out.setdefault(sec, {})
        elif line[0].isspace() and key:
            out[sec][key] += " " + line.strip()
        elif ":" in line and sec is not None:
            key, val = line.split(":", 1)
            key = key.strip()
            out[sec][key] = val.strip()
    return out


def aliases(cfg):
    pairs = cfg.get("board_pins", {}).get("aliases", "")
    out, dup = {}, []
    for item in pairs.split(","):
        if "=" in item:
            name, pin = (s.strip() for s in item.split("=", 1))
            if name in out:
                dup.append(name)
            out[name] = pin
    return out, dup


def bare(pin):
    return pin.strip().lstrip("^~!").strip()


def icd02_polarity(path):
    """Section 2's table -> {pin: modifiers} for every row whose Klipper pin cell writes the pin in backticks with its
    modifiers (`^PC0`). Text after the first "(" is the row's note (a "was `^!PA1`") and is not read."""
    text = open(path, encoding="utf-8").read()
    m = re.search(r"^### 2\..*?$(.*?)^### 3\.", text, re.S | re.M)
    out = {}
    for line in (m.group(1).splitlines() if m else []):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3 or cells[0] in ("Function", "---"):
            continue
        for mods, pin in re.findall(r"`([\^~!]*)(P[A-F]\d{1,2})`", cells[2].split("(")[0]):
            out[pin] = mods
    return out


def mods_of(text):
    return "".join(sorted(text))


def direct_pins(cfg):
    """[(section, option, pin)] for every board pin written in a `*pin` option rather than through an alias."""
    out = []
    for sec, opts in cfg.items():
        if sec == "board_pins":
            continue
        for opt, val in opts.items():
            if opt.endswith("pin") and PIN.fullmatch(bare(val.split(":")[-1])):
                out.append((sec, opt, bare(val.split(":")[-1])))
    return out


def check(icd=ICD02, real=REAL, linux=LINUX, machine=MACHINE, klipper_cfg=None, dictionary=None):
    problems = []
    roles = {}
    used, spare, p = icd02_pins(icd, roles)
    problems += p
    rcfg = read_cfg(real)
    ral, dup = aliases(rcfg)
    problems += [f"{os.path.basename(real)}: alias {n} defined twice" for n in dup]
    lal, dup = aliases(read_cfg(linux))
    problems += [f"{os.path.basename(linux)}: alias {n} defined twice" for n in dup]

    # 2. Every assigned ICD-02 pin once and only once among the real aliases.
    by_pin = {}
    for name, pin in ral.items():
        by_pin.setdefault(pin, []).append(name)
    for pin, names in sorted(by_pin.items()):
        if len(names) > 1:
            problems.append(f"pin {pin} is aliased {len(names)} times: {', '.join(names)}")
    for pin, func in sorted(used.items()):
        if pin not in by_pin:
            problems.append(f"ICD-02 assigns {pin} ({func}) but the pin file has no alias on it")

    # 5 (first half). Companion pins from Klipper's own config, keyed by the socket's step pin.
    companions, tmc_stock = set(), {}
    if klipper_cfg:
        k = read_cfg(klipper_cfg)
        for s in STEPPERS:
            if s in k:
                tmc_stock[bare(k[s]["step_pin"])] = (s, k[s], k.get(f"tmc2209 {s}", {}))
        for step, (s, sec, tmc) in tmc_stock.items():
            if step not in used:
                continue
            companions |= {bare(sec["dir_pin"]), bare(sec["enable_pin"])}
            companions |= {bare(tmc.get("uart_pin", "")), bare(tmc.get("tx_pin", ""))} - {""}
    else:
        # Without Klipper's config: allow the STEP's own DIR and ENABLE aliases and the UART pins, unchecked.
        for name, pin in ral.items():
            if re.match(r"[XYZ]_(DIR|ENABLE)$", name):
                companions.add(pin)
        for sec, opts in rcfg.items():
            if sec.startswith("tmc2209"):
                companions |= {bare(opts.get("uart_pin", "")), bare(opts.get("tx_pin", ""))} - {""}

    # 3. Nothing on a spare pin; nothing on a pin ICD-02 does not list (beyond the companions).
    for name, pin in sorted(ral.items()):
        if pin in spare:
            problems.append(f"alias {name}={pin} is on a pin ICD-02 lists as spare ({spare[pin]})")
        elif pin not in used and pin not in companions:
            problems.append(f"alias {name}={pin} is on a pin ICD-02 section 2 does not list")
    for sec, opts in rcfg.items():
        for opt in ("uart_pin", "tx_pin"):
            if opt in opts and bare(opts[opt]) in spare:
                problems.append(f"[{sec}] {opt} {opts[opt]} is on a pin ICD-02 lists as spare")

    # 7. Each name on its own function's pin (T-0201).
    rows = set(used.values())
    for name, pin in sorted(ral.items()):
        if name not in FUNCTION:
            problems.append(f"alias {name} has no ICD-02 function in check_pins.FUNCTION: add its row")
            continue
        func, role = FUNCTION[name]
        if func not in rows:
            problems.append(f"alias {name}: ICD-02 section 2 has no row '{func}' (renamed? update check_pins.FUNCTION)")
        elif pin in used and (used[pin] != func or (role and roles.get(pin) != role)):
            problems.append(f"alias {name}={pin}, but {pin} is ICD-02's {roles.get(pin, '') + ' pin of ' if pin in roles else ''}"
                            f"'{used[pin]}', not {name}'s {role + ' pin of ' if role else ''}'{func}'")

    # 8. Board pins written directly in a section (T-0201).
    aliased = {pin: name for name, pin in ral.items()}
    for where, cfg in ((os.path.basename(real), rcfg), (os.path.basename(machine), read_cfg(machine))):
        for sec, opt, pin in direct_pins(cfg):
            at = f"{where} [{sec}] {opt}: {pin} is used directly"
            if where == os.path.basename(machine):
                problems.append(f"{at}; machine.cfg serves both controllers, so it must name an alias")
            elif pin in spare:
                problems.append(f"{at} and ICD-02 lists it as spare ({spare[pin]})")
            elif pin in aliased:
                problems.append(f"{at} but it has an alias, {aliased[pin]}: use the alias")
            elif pin not in used and not (opt in ("uart_pin", "tx_pin") and sec.startswith("tmc2209")):
                problems.append(f"{at} and ICD-02 section 2 does not list it")
            elif pin in used:
                problems.append(f"{at}; ICD-02 assigns it ({used[pin]}), so it needs an alias")

    # 4. Same names for both controllers; every name machine.cfg uses is defined.
    for n in sorted(set(ral) ^ set(lal)):
        problems.append(f"alias {n} is in only one of the pin files ({'real' if n in ral else 'Linux'})")
    mtext = open(machine, encoding="utf-8").read()
    for n in sorted(set(re.findall(r"^\s*(?:\w+_)?pin:\s*[\^~!]*([A-Z][A-Z0-9_]+)\s*$", mtext, re.M))):
        if n not in ral:
            problems.append(f"machine.cfg uses pin name {n}, which the real pin file does not define")

    # 5 (second half). Each motor alias is the pin Klipper's config gives for the socket ICD-02 names.
    if klipper_cfg:
        for axis, sname in (("X", "stepper_x"), ("Y", "stepper_y"), ("Z", "stepper_z")):
            step = ral.get(f"{axis}_STEP")
            if step not in tmc_stock:
                problems.append(f"{axis}_STEP={step} is no motor socket's step pin in Klipper's config")
                continue
            ksec, kopts, ktmc = tmc_stock[step]
            for opt, alias in (("dir_pin", "DIR"), ("enable_pin", "ENABLE")):
                if ral.get(f"{axis}_{alias}") != bare(kopts[opt]):
                    problems.append(f"{axis}_{alias}={ral.get(f'{axis}_{alias}')} but Klipper's [{ksec}] has {opt} {kopts[opt]}")
            ours = rcfg.get(f"tmc2209 {sname}", {})
            for opt in ("uart_pin", "tx_pin", "uart_address"):
                if bare(ours.get(opt, "")) != bare(ktmc.get(opt, "?")):
                    problems.append(f"[tmc2209 {sname}] {opt} {ours.get(opt)} but Klipper's [tmc2209 {ksec}] has {ktmc.get(opt)}")
            stop = ral.get(f"{axis}_STOP")
            kstop = bare(kopts.get("endstop_pin", ""))
            if ksec != "extruder" and stop != kstop:
                problems.append(f"{axis}_STOP={stop} but Klipper's [{ksec}] endstop is {kstop}")

    # 9. Switch polarity (T-0244): machine.cfg's modifiers on each pin are the ones ICD-02 section 2 writes.
    pol = icd02_polarity(icd)
    if not pol:
        problems.append("ICD-02 section 2 gives no pin with its modifiers (`^PC0`): switch polarity cannot be checked")
    uses = re.findall(r"^\s*(?:\w+_)?pin:\s*([\^~!]*)([A-Z][A-Z0-9_]+)\s*$", mtext, re.M)
    seen = set()
    for mods, name in uses:
        pin = ral.get(name)
        if pin in pol:
            seen.add(pin)
            if mods_of(mods) != mods_of(pol[pin]):
                problems.append(f"machine.cfg reads {name} ({pin}) as '{mods}{name}' but ICD-02 section 2 gives "
                                f"'{pol[pin]}{pin}': switch polarity differs")
    for pin in sorted(set(pol) - seen):
        problems.append(f"ICD-02 section 2 gives {pol[pin]}{pin} but machine.cfg uses no alias of {pin}")

    # 6. Every pin exists on the processor the firmware was built for.
    if dictionary:
        import json
        enum = json.load(open(dictionary))["enumerations"]["pin"]
        valid = set()
        for name, v in enum.items():
            if isinstance(v, list):
                port, start = re.match(r"(\D+)(\d+)$", name).groups()
                valid |= {f"{port}{int(start) + i}" for i in range(v[1])}
            else:
                valid.add(name)
        pins = set(ral.values())
        for sec, opts in rcfg.items():
            pins |= {bare(opts[o]) for o in ("uart_pin", "tx_pin") if o in opts}
        for pin in sorted(pins):
            if pin not in valid:
                problems.append(f"pin {pin} is not a pin of the board's processor (data dictionary)")
    return problems, used, ral


def self_test(args):
    """Each check must reject its own broken copy of the files; the real files must pass."""
    base, _, _ = check(klipper_cfg=args.klipper_cfg, dictionary=args.dict)
    if base:
        print("self-test: the real files fail, fix them first")
        return 1
    real = open(REAL, encoding="utf-8").read()
    icd = open(ICD02, encoding="utf-8").read()
    machine = open(MACHINE, encoding="utf-8").read()
    cases = [  # (what, file, old, new, needs, a word the right check's message holds)
        ("pin missing", "real", "COVER=PA0, ", "", None, "has no alias on it"),
        ("pin twice", "real", "LIGHTS=PC7", "LIGHTS=PC6", None, "aliased 2 times"),
        ("spare pin used", "real", "LIGHTS=PC7", "LIGHTS=PB15", None, "lists as spare"),
        ("pin not in ICD-02", "real", "WALL_END=PA1", "WALL_END=PA2", None, "does not list"),
        ("unknown pin", "real", "WALL_END=PA1", "WALL_END=PF15, SPARE=PG3", "dict", "not a pin of the board"),
        ("wrong socket companion", "real", "X_ENABLE=PB14", "X_ENABLE=PB4", "klipper", "Klipper's [stepper_x] has enable_pin"),
        ("wrong driver address", "real", "uart_address: 2", "uart_address: 3", "klipper", "uart_address"),
        ("name only in one pin file", "real", "WALL_END=PA1", "WALL_END=PA1, EXTRA=PA1", None, "only one of the pin files"),
        ("switch inverted in machine.cfg", "machine", "endstop_pin: ^X_STOP", "endstop_pin: ^!X_STOP", None, "switch polarity differs"),
        ("probe inverted in machine.cfg", "machine", "pin: ^CUP_SWITCH", "pin: !^CUP_SWITCH", None, "switch polarity differs"),
        ("switch polarity changed in ICD-02", "icd", "| `^PC1` |", "| `^!PC1` |", None, "switch polarity differs"),
        ("ICD-02 row twice", "icd", "| Spare inputs | THB socket; EXP1 header | PC4;", "| Spare inputs | THB socket; EXP1 header | PC7;", None, "names PC7 twice"),
        # 7. Names tied to their functions (T-0201)
        ("PUMP and LIGHTS swapped", "real", "PUMP=PC8, VALVE=PC6, LIGHTS=PC7", "PUMP=PC7, VALVE=PC6, LIGHTS=PC8", None, "not PUMP's 'Vacuum pump'"),
        ("COVER and WALL_END swapped", "real", "COVER=PA0, WALL_END=PA1", "COVER=PA1, WALL_END=PA0", None, "not COVER's 'Cover loop'"),
        ("a motor's DIR and ENABLE swapped", "real", "X_STEP=PB13, X_DIR=PB12, X_ENABLE=PB14", "X_STEP=PB13, X_DIR=PB14, X_ENABLE=PB12", None, "not X_DIR's dir pin"),
        ("a home switch on another axis", "real", "X_STOP=PC0", "X_STOP=PC1", None, "not X_STOP's 'X home switch'"),
        ("an alias with no function", "real", "WALL_END=PA1", "WALL_END=PA1, BUZZER=PC9", None, "has no ICD-02 function"),
        ("an ICD-02 row renamed", "icd", "| Vacuum pump (S-007) |", "| Suction pump (S-007) |", None, "has no row 'Vacuum pump'"),
        # 8. Pins written directly in a section (T-0201)
        ("a spare pin used directly", "real", "\n[tmc2209 stepper_x]\n", "\n[output_pin buzzer]\npin: PC9\n\n[tmc2209 stepper_x]\n", None, "lists it as spare"),
        ("an aliased pin used directly", "real", "\n[tmc2209 stepper_x]\n", "\n[output_pin pump2]\npin: PC8\n\n[tmc2209 stepper_x]\n", None, "use the alias"),
        ("an unlisted pin used directly", "real", "\n[tmc2209 stepper_x]\n", "\n[output_pin extra]\npin: !PA2\n\n[tmc2209 stepper_x]\n", None, "does not list it"),
        ("a board pin in machine.cfg", "machine", "pin: PUMP\n", "pin: PC8\n", None, "must name an alias"),
    ]
    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        for what, which, old, new, needs, word in cases:
            if (needs == "dict" and not args.dict) or (needs == "klipper" and not args.klipper_cfg):
                print(f"skip   {what} (needs --{'dict' if needs == 'dict' else 'klipper-cfg'})")
                continue
            src = {"real": real, "icd": icd, "machine": machine}[which]
            if src.count(old) != 1:
                print(f"FAIL   {what}: cannot find '{old}' once to break")
                bad = 1
                continue
            path = os.path.join(tmp, os.path.basename({"real": REAL, "icd": ICD02, "machine": MACHINE}[which]))
            open(path, "w", encoding="utf-8").write(src.replace(old, new))
            kw = {which: path}
            got, _, _ = check(klipper_cfg=args.klipper_cfg, dictionary=args.dict, **kw)
            hit = [g for g in got if word in g]
            print(f"{'caught' if hit else 'FAIL  '} {what}: {hit[0] if hit else (got or ['accepted'])[0]}")
            bad |= not hit
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--klipper-cfg", help="Klipper's config/generic-bigtreetech-skr-mini-e3-v3.0.cfg at the pinned tag")
    ap.add_argument("--dict", help="the board firmware build's data dictionary (klipper.dict)")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        sys.exit(self_test(args))
    problems, used, ral = check(klipper_cfg=args.klipper_cfg, dictionary=args.dict)
    for p in problems:
        print("FAIL:", p)
    if problems:
        sys.exit(1)
    extra = [x for x, y in (("Klipper's config", args.klipper_cfg), ("the data dictionary", args.dict)) if y]
    print(f"ok: {len(used)} ICD-02 pins each in the pin file once; {len(ral)} aliases; "
          f"{len(icd02_polarity(ICD02))} switch pins read with ICD-02's polarity"
          + (f"; checked against {' and '.join(extra)}" if extra else ""))


if __name__ == "__main__":
    main()
