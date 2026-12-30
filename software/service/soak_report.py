"""Print the soak tables used in STATE_MACHINE.md (findings T-0059, T-0085, T-0193, T-0241, T-0280, T-0451):

    python3 software/service/soak_report.py                       # all five tables, about 10 minutes each
    python3 software/service/soak_report.py physical --seeds 5    # one table by name: faults, reader, wrong, physical, answers
    python3 software/service/soak_report.py physical --seeds 40 --strict    # exit 1 if any settle was wrong: CI's `soak` job (T-0306)
    python3 software/service/soak_report.py answers --seeds 40 --strict     # exit 1 if a person's answer was undone, or a card lost
                                                                            # or counted twice for no known reason: the same job (T-0451)

Fault rates are `params.ASSUMED_RATES`: invented, [assumed] until B-002. The table shows what the state machine
does at those rates; it says nothing about how often the real machine will fault.
"""
import argparse
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pickplace  # noqa: E402,F401  (puts simulation/twin on the path)
import catalog  # noqa: E402
import test_pickplace as t  # noqa: E402


def faults(seeds):
    """Faults at the assumed rates, then every suspect pocket re-verified (T-0059)."""
    print("| touch noise (mm, 1 sigma) | doubles | missed | jams | suspect before re-verify | wrong and unmarked before | suspect after | wrong after |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for noise in (0.0, 0.02, 0.03, 0.05):
        tot = Counter()
        for seed in range(seeds):
            twin, m, unmarked, marked = t.soak(seed, noise=noise)
            k = Counter(e[0] for e in twin.events)
            tot.update(d=k["double"], mi=k["missed"], j=k["jam"], marked=marked, wu=len(unmarked), sa=len(m.suspect),
                       wa=len(catalog.diff(twin, m.db)))
        print(f"| {noise} | " + " | ".join(f"{tot[x] / seeds:.2f}" for x in ("d", "mi", "j", "marked", "wu", "sa", "wa")) + " |")


def reader(seeds):
    """The review queue once filing ends, with an ICD-06 stand-in at the station (T-0085). Rates [measured: CI on scans,
    finding T-0073 / lanes/qa/thresholds.md: 605 and 13 of 1,200] and qa's targets [assumed: TH-R2a, TH-R2b]."""
    print("| ICD-06 at the station | name_only | none | cards filed | queued name_only per 100 | queued none per 100 | review queue per 100 | name_only filed to the reject tray | suspect after | storage pockets wrong after |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for label, rates in (("CI on scans", (0.504, 0.011)), ("qa targets", (0.25, 0.02))):
        tot = Counter()
        for seed in range(seeds):
            twin, m, unmarked, marked = t.soak(seed, noise=0.03, reader=rates)
            q = m.queue_after_filing
            storage = {p.pocket_id for p in twin.pockets.values() if p.role == "storage"}
            tot.update(filed=m.filed, name=q["name_only"], none=q["none"], sa=len(m.suspect),
                       wa=len(set(catalog.diff(twin, m.db)) & storage),
                       rej=m.db.execute("SELECT COUNT(*) FROM move_log g JOIN card_identity i ON i.card_id = g.card_id "
                                        "WHERE g.kind = 'intake' AND g.to_pocket = ? AND i.outcome = 'name_only'",
                                        (m.reject,)).fetchone()[0])
        per100 = lambda k: 100 * tot[k] / tot["filed"]
        print(f"| {label} | {rates[0]:.1%} | {rates[1]:.1%} | {tot['filed'] / seeds:.1f} | {per100('name'):.1f} | "
              f"{per100('none'):.1f} | {per100('name') + per100('none'):.1f} | {tot['rej']} | {tot['sa'] / seeds:.2f} | "
              f"{tot['wa'] / seeds:.2f} |")


def wrong(seeds):
    """A wrong best guess (T-0193): the same soak at the CI rates, with a share of the name_only answers putting another
    printing first [assumed: no measurement of how often the best guess is right]. Then the person returns the retrieved
    cards and every storage pocket is re-verified, so every card is read a second time. "Phantom missing" is a card the
    catalog calls missing that the machine still holds, "duplicates" catalogued cards beyond the physical cards. Both
    should be no more than the cards the station read as `none` the second time (a person names them in review)."""
    print("| wrong best guess (share of name_only) | cards | name_only with a wrong best guess | phantom missing | duplicates | open checkouts | none on the reject tray | settled by an exact re-read | suspect after | storage pockets wrong by candidates |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for share in (0.0, 0.5, 1.0):
        tot = Counter()
        for seed in range(seeds):
            twin, m, unmarked, marked = t.soak(seed, noise=0.03, reader=(0.504, 0.011), wrong=share, reread=True)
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
        print(f"| {share:.0%} | " + " | ".join(f"{tot[k] / seeds:.2f}" for k in ("cards", "wg", "pm", "dup", "oc", "nr", "settled", "sa", "wa")) + " |")


def physical(seeds) -> list[str]:
    """The same, with the wrong best guess a printing that is itself in the wall (T-0241: `physical`, p0 with p1, p2 with
    p3, ...). An exact copy of the wrong guess can now be lost or checked out when the name_only card comes back read
    exact, and a name_only reading can match an exact card of its wrong guess. "wrong best guesses" counts readings, not
    cards. "Wrong settles" (T-0280, `test_pickplace.wrong_settles`): an exact re-read that settled a name_only card as a
    printing other than the one the physical card had when that catalog card was made. Returns what no run may show: a wrong settle, a card catalogued
    twice in silence (`ledger`), or one with a second row for no known reason (`judge_answers`, T-0499). A second table counts the cards that
    were left over at a floor beside a card read as `none` (`test_pickplace.count_unread`, T-0532)."""
    bad, unread = [], []
    print("| wrong best guess (share of name_only), printings in the wall | cards | name_only readings with a wrong best guess | phantom missing | duplicates | open checkouts | none on the reject tray | settled by an exact re-read | wrong settles | suspect after | storage pockets wrong by candidates |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for share in (0.0, 0.5, 1.0):
        tot, left, given = Counter(), Counter(), [0, 0]
        for seed in range(seeds):
            twin, m, unmarked, marked = t.soak(seed, noise=0.03, reader=(0.504, 0.011), wrong=share, reread=True, physical=True)
            left += m.unread
            given = [a + b for a, b in zip(given, m.given)]
            book = t.ledger(twin, m)
            storage = {p.pocket_id for p in twin.pockets.values() if p.role == "storage"}
            tot.update(cards=m.db.execute("SELECT COUNT(*) FROM card").fetchone()[0], wg=twin.wrong_guesses,
                       pm=book["phantom_missing"], dup=book["duplicates"], oc=book["open_checkouts"], nr=book["none_on_reject"],
                       settled=t.settles(m), ws=t.wrong_settles(m), sa=len(m.suspect),
                       wa=len(set(t.option_diff(twin, m.db)) & storage))
            if t.wrong_settles(m) or book["duplicates"] != book["phantom_missing"] + book["open_checkouts"]:
                bad.append(f"seed {seed} at {share:.0%}: {t.wrong_settles(m)} wrong settles, {book}")
            bad += [f"seed {seed} at {share:.0%}: {line}" for line in t.judge_answers(twin, m)[1]]
        print(f"| {share:.0%} | " + " | ".join(f"{tot[k] / seeds:.2f}" for k in ("cards", "wg", "pm", "dup", "oc", "nr", "settled", "ws", "sa", "wa")) + " |", flush=True)
        unread.append(f"| {share:.0%} | " + " | ".join(f"{left[k] / seeds:.2f}" for k in t.UNREAD) + f" | {given[0]} | {given[1]} |")
    print("\n| wrong best guess | " + " | ".join(f"left over: {k}" for k in t.UNREAD) + " | of the first, all runs: it is that card | it is another card |")
    print("| --- " * (len(t.UNREAD) + 3) + "|", *unread, sep="\n", flush=True)
    return bad


def answers(seeds) -> list[str]:
    """The physical soak at 50 % wrong best guesses, with one sure reading in ten naming the other printing too, a person who
    names a share of the cards that were misread or not read surely, and a camera that says of a card what it said before (T-0451;
    `test_pickplace.judge_answers`). All these rates are [assumed]. Averages a run; returns what no run may show."""
    bad = []
    keys = ("answered", "undone", "displaced", "twice", *t.CAUSES)
    print("| answered by a person | camera repeats itself | cards answered | answers undone | answered card listed where another lies | "
          "cards with a second row | " + " | ".join(f"cause: {c}" for c in t.CAUSES) + " | wrong for no known reason |")
    print("| --- " * (len(keys) + 3) + "|")
    for repeat in (1.0, 0.8):
        for share in (0.5, 1.0):
            tot, wrong = Counter(), 0
            for seed in range(seeds):
                twin, m, _, _ = t.soak(seed, noise=0.03, reader=(0.504, 0.011), wrong=0.5, reread=True, physical=True,
                                       sure_wrong=0.1, correct=share, repeat=repeat)
                found, lines = t.judge_answers(twin, m)
                book = t.ledger(twin, m)
                if book["duplicates"] != book["phantom_missing"] + book["open_checkouts"]:
                    lines.append(str(book))
                tot.update(found)
                wrong += len(lines)
                bad += [f"seed {seed}, {share:.0%} answered, {repeat:.0%} repeated: {line}" for line in lines]
            print(f"| {share:.0%} | {repeat:.0%} | " + " | ".join(f"{tot[k] / seeds:.2f}" for k in keys) + f" | {wrong / seeds:.2f} |", flush=True)
    return bad


TABLES = {"faults": faults, "reader": reader, "wrong": wrong, "physical": physical, "answers": answers}

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("tables", nargs="*", choices=list(TABLES), help="which tables, by name (default: all five, in order)")
    ap.add_argument("--seeds", type=int, default=20, help="seeds per row (STATE_MACHINE.md section 9 uses 20)")
    ap.add_argument("--strict", action="store_true", help="exit 1 if a run of the tables physical or answers shows what none may")
    args = ap.parse_args()
    bad = []
    for i, name in enumerate(args.tables or TABLES):
        if i:
            print()
        bad += TABLES[name](args.seeds) or []
    if args.strict and bad:
        sys.exit("\n".join(bad))
