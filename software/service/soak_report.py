"""Print the soak table used in STATE_MACHINE.md and finding T-0059:  python3 software/service/soak_report.py

Fault rates are `params.ASSUMED_RATES`: invented, [assumed] until B-002. The table shows what the state machine
does at those rates; it says nothing about how often the real machine will fault.
"""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pickplace  # noqa: E402,F401  (puts simulation/twin on the path)
import catalog  # noqa: E402
import test_pickplace as t  # noqa: E402

SEEDS = 20
print("| touch noise (mm, 1 sigma) | doubles | missed | jams | suspect before re-verify | wrong and unmarked before | suspect after | wrong after |")
print("| --- | --- | --- | --- | --- | --- | --- | --- |")
for noise in (0.0, 0.02, 0.03, 0.05):
    tot = Counter()
    for seed in range(SEEDS):
        twin, m, unmarked, marked = t.soak(seed, noise=noise)
        k = Counter(e[0] for e in twin.events)
        tot.update(d=k["double"], mi=k["missed"], j=k["jam"], marked=marked, wu=len(unmarked), sa=len(m.suspect),
                   wa=len(catalog.diff(twin, m.db)))
    print(f"| {noise} | " + " | ".join(f"{tot[x] / SEEDS:.2f}" for x in ("d", "mi", "j", "marked", "wu", "sa", "wa")) + " |")
