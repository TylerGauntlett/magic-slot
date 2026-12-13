"""Print the soak tables used in STATE_MACHINE.md (findings T-0059, T-0085, T-0193, T-0241):  python3 software/service/soak_report.py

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

# A wrong best guess (T-0193): the same soak at the CI rates, with a share of the name_only answers putting another
# printing first [assumed: no measurement of how often the best guess is right]. Then the person returns the retrieved
# cards and every storage pocket is re-verified, so every card is read a second time. "Phantom missing" is a card the
# catalog calls missing that the machine still holds, "duplicates" catalogued cards beyond the physical cards. Both
# should be no more than the cards the station read as `none` the second time (a person names them in review).
print()
print("| wrong best guess (share of name_only) | cards | name_only with a wrong best guess | phantom missing | duplicates | open checkouts | none on the reject tray | settled by an exact re-read | suspect after | storage pockets wrong by candidates |")
print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
for wrong in (0.0, 0.5, 1.0):
    tot = Counter()
    for seed in range(SEEDS):
        twin, m, unmarked, marked = t.soak(seed, noise=0.03, reader=(0.504, 0.011), wrong=wrong, reread=True)
        book = t.ledger(twin, m)
        storage = {p.pocket_id for p in twin.pockets.values() if p.role == "storage"}
        q = lambda sql: m.db.execute(sql).fetchone()[0]
        tot.update(cards=q("SELECT COUNT(*) FROM card"), pm=book["phantom_missing"], dup=book["duplicates"],
                   oc=book["open_checkouts"], nr=book["none_on_reject"], sa=len(m.suspect), wa=len(set(t.option_diff(twin, m.db)) & storage),
                   wg=q("SELECT COUNT(DISTINCT i.card_id) FROM ident_log i JOIN ident_candidate c ON c.ident_seq = i.seq "
                        "AND c.rank = 1 WHERE i.printing_sure = 0 AND i.scryfall_id LIKE '%-other'"),
                   settled=q("SELECT COUNT(*) FROM ident_log a JOIN ident_log b ON b.card_id = a.card_id AND b.seq > a.seq "
                             "WHERE a.printing_sure = 0 AND b.printing_sure = 1 AND b.source = 'vision' "
                             "AND NOT EXISTS (SELECT 1 FROM ident_log c WHERE c.card_id = a.card_id AND c.seq > a.seq AND c.seq < b.seq)"))
    print(f"| {wrong:.0%} | " + " | ".join(f"{tot[k] / SEEDS:.2f}" for k in ("cards", "wg", "pm", "dup", "oc", "nr", "settled", "sa", "wa")) + " |")

# The same, with the wrong best guess a printing that is itself in the wall (T-0241: `physical`, p0 with p1, p2 with p3,
# ...). An exact copy of the wrong guess can now be lost or checked out when the name_only card comes back read exact,
# and a name_only reading can match an exact card of its wrong guess. "wrong best guesses" counts readings, not cards.
print()
print("| wrong best guess (share of name_only), printings in the wall | cards | name_only readings with a wrong best guess | phantom missing | duplicates | open checkouts | none on the reject tray | suspect after | storage pockets wrong by candidates |")
print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
for wrong in (0.0, 0.5, 1.0):
    tot = Counter()
    for seed in range(SEEDS):
        twin, m, unmarked, marked = t.soak(seed, noise=0.03, reader=(0.504, 0.011), wrong=wrong, reread=True, physical=True)
        book = t.ledger(twin, m)
        storage = {p.pocket_id for p in twin.pockets.values() if p.role == "storage"}
        tot.update(cards=m.db.execute("SELECT COUNT(*) FROM card").fetchone()[0], wg=twin.wrong_guesses,
                   pm=book["phantom_missing"], dup=book["duplicates"], oc=book["open_checkouts"], nr=book["none_on_reject"],
                   sa=len(m.suspect), wa=len(set(t.option_diff(twin, m.db)) & storage))
    print(f"| {wrong:.0%} | " + " | ".join(f"{tot[k] / SEEDS:.2f}" for k in ("cards", "wg", "pm", "dup", "oc", "nr", "sa", "wa")) + " |")
