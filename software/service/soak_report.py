"""Print the soak tables used in STATE_MACHINE.md (findings T-0059, T-0085):  python3 software/service/soak_report.py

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

# The review queue once filing ends, with an ICD-06 stand-in at the station (T-0085). Rates [measured: CI on scans,
# finding T-0073 / lanes/qa/thresholds.md: 605 and 13 of 1,200] and qa's targets [assumed: TH-R2a, TH-R2b].
print()
print("| ICD-06 at the station | name_only | none | cards filed | queued name_only per 100 | queued none per 100 | review queue per 100 | name_only filed to the reject tray | suspect after | storage pockets wrong after |")
print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
for label, reader in (("CI on scans", (0.504, 0.011)), ("qa targets", (0.25, 0.02))):
    tot = Counter()
    for seed in range(SEEDS):
        twin, m, unmarked, marked = t.soak(seed, noise=0.03, reader=reader)
        q = m.queue_after_filing
        storage = {p.pocket_id for p in twin.pockets.values() if p.role == "storage"}
        tot.update(filed=m.filed, name=q["name_only"], none=q["none"], sa=len(m.suspect),
                   wa=len(set(catalog.diff(twin, m.db)) & storage),
                   rej=m.db.execute("SELECT COUNT(*) FROM move_log g JOIN card_identity i ON i.card_id = g.card_id "
                                    "WHERE g.kind = 'intake' AND g.to_pocket = ? AND i.outcome = 'name_only'",
                                    (m.reject,)).fetchone()[0])
    per100 = lambda k: 100 * tot[k] / tot["filed"]
    print(f"| {label} | {reader[0]:.1%} | {reader[1]:.1%} | {tot['filed'] / SEEDS:.1f} | {per100('name'):.1f} | "
          f"{per100('none'):.1f} | {per100('name') + per100('none'):.1f} | {tot['rej']} | {tot['sa'] / SEEDS:.2f} | "
          f"{tot['wa'] / SEEDS:.2f} |")
