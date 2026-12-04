"""Soak run: intake a collection and pull some cards with faults switched on, then report what went wrong
and what the controller noticed. Shared by the tests; run it directly to print the table in the finding:

    python3 simulation/twin/soak.py

The fault rates are `params.ASSUMED_RATES`: invented, [assumed] until B-002. The output shows how the
software behaves at those rates. It says nothing about how often the real machine will fault.
"""
from __future__ import annotations

import catalog
import params as P
from controller import Controller, Fault
from twin import Twin



def run_soak(seed, cards=300, retrievals=15, noise=0.0, layout=P.ENCLOSED_LAYOUT):
    """Intake a collection and pull some cards at the assumed fault rates; a person clears every jam."""
    twin = Twin(params=P.Params(faults=P.ASSUMED_RATES, seed=seed, touch_noise_mm=noise), layout=layout)
    c = Controller(twin)
    INPUT = c.input
    storage = [p.pocket_id for p in twin.pockets.values() if p.role == "storage"]
    stopped = {"jam": 0, "missed": 0, "empty": 0}

    def attempt(job):
        try:
            job()
        except Fault as fault:
            stopped[fault.kind] += 1
            if fault.kind == "jam" and c.pending:
                twin.clear_jam(fault.pocket_id, "top")
                c.jam_cleared()

    for batch in range(0, cards, 50):                         # a person loads the input 50 cards at a time
        twin.load(INPUT, [f"p{i}" for i in range(batch, min(batch + 50, cards))])
        c.height.pop(INPUT, None)                             # told by the app: the input was refilled
        while twin.pockets[INPUT].stack and stopped["missed"] < 20:
            attempt(lambda: c.intake(storage[twin.rng.randrange(len(storage))]))
    for card_id in range(5, 5 + retrievals * 7, 7):
        if c.db.execute("SELECT 1 FROM placement WHERE card_id = ?", (card_id,)).fetchone():
            attempt(lambda: c.retrieve(card_id))
    return twin, c, stopped


def main(seeds: int = 20) -> None:
    print("| touch noise (mm, 1 sigma) | doubles | missed | jams | pockets wrong | pockets suspect | wrong but not suspect |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for noise in (0.0, 0.02, 0.03, 0.05, 0.08):
        totals = [0.0] * 6
        for seed in range(seeds):
            twin, c, _ = run_soak(seed, noise=noise)
            c.sweep()
            wrong = set(catalog.diff(twin, c.db))
            kinds = [e[0] for e in twin.events]
            row = [kinds.count("double"), kinds.count("missed"), kinds.count("jam"), len(wrong), len(c.suspect), len(wrong - c.suspect)]
            totals = [a + b for a, b in zip(totals, row)]
        print(f"| {noise} | " + " | ".join(f"{v / seeds:.2f}" for v in totals) + " |")


if __name__ == "__main__":
    main()
