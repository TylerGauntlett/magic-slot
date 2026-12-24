#!/usr/bin/env python3
"""Do the cables and the tube go into the two chains, and with how much play? (T-0422)

    python3 lanes/elec/scripts/chain_fill.py      prints the fill and the play; exit 1 if a stated arrangement is not found

The tube's and the wires' outside are read from the register (release/bom/bom.csv, S-011 and S-068), the chains' inside from
cad (`drag_chain.py`). igus asks for 10 % clearance round an electrical cable and 5 to 10 % round an air tube [verified:
https://blog.igus.eu/knowledge-base/how-much-clearance-space-should-i-leave-in-the-e-chain/, 2026-12-24]; here everything gets the
same share of its own diameter. An area says nothing about whether round things go into a square hole, so each case is tried:
circles are pushed apart from many random starts until none overlaps and none leaves the chain. **An arrangement found is a
proof; one not found is not a proof of the opposite**, so only the finds are held.
"""
import csv
import math
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cable_runs as CR  # noqa: E402

BOM = CR.ROOT / "release" / "bom" / "bom.csv"
MOTOR_WIRES = {"track": 12, "mast": 4}      # three motors' leads, one motor's: loose wires, four a lead [assumed: S-064's page does not say]
SWITCH_WIRES = {"track": 8, "mast": 6}      # Y, Z, cup and wall-end pairs; the wall-end pair stays on the cart
TOUCH = 1e-3                                # mm of overlap taken as touching


def outside(row, pattern):
    """mm: the outside diameter the register states in `row`."""
    for r in csv.reader(BOM.open()):
        if r and r[0] == row:
            return float(re.search(pattern, r[1]).group(1))
    raise KeyError(row)


def pack(diameters, side, tries=300, steps=1500, seed=5):
    """True if circles of these diameters are found to lie side by side in a square of `side`."""
    rng, r = np.random.default_rng(seed), np.array(diameters) / 2
    n, reach = len(r), r[:, None] + r[None]
    for _ in range(tries):
        p = rng.uniform(0, side, (n, 2))
        for k in range(steps):
            d = p[:, None] - p[None]
            away = np.sqrt((d ** 2).sum(-1)) + np.eye(n)
            over = np.clip(reach - away, 0, None)
            np.fill_diagonal(over, 0)
            if k and over.max() < TOUCH and (p >= r[:, None] - 1e-9).all() and (p <= side - r[:, None] + 1e-9).all():
                return True
            p = np.clip(p + 0.45 * (d / np.maximum(away, 1e-9)[..., None] * over[..., None]).sum(1), r[:, None], side - r[:, None])
    return False


def main():
    tube, wire = outside("S-011", r"tube ([\d.]+) mm OD"), outside("S-068", r"([\d.]+) mm OD")
    print(f"tube {tube} mm (S-011), switch wire {wire} mm (S-068); the motor leads' wire is not in the register: taken as {wire} [assumed]")
    ok = True
    # (loop, inside, motor wire's outside, wires taken out, play that must be found)
    for loop, size, motor, less, play in (("track", CR.C10["inside"], wire, 0, 0.10), ("mast", CR.C7["inside"], wire, 0, 0.05),
                                          ("mast", CR.C7["inside"], 1.45, 0, 0.10), ("mast", CR.C7["inside"], 1.60, 1, 0.10)):
        things = [tube] + [wire] * (SWITCH_WIRES[loop] - less) + [motor] * MOTOR_WIRES[loop]
        fill = sum(math.pi / 4 * d * d for d in things) / size ** 2
        found = pack([d * (1 + play) for d in things], size)
        ok &= found
        print(f"  {loop} loop, {size:g} x {size:g} mm: tube and {len(things) - 1} wires, motor wires {motor:.2f}: {100 * fill:.0f} % full; "
              + (f"go in with {100 * play:.0f} % round each" if found else f"WRONG: not found to go in with {100 * play:.0f} % round each"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
