"""How long the two jobs Tyler set a speed for take on the twin's clock (T-0082). Prints TIMES.md:

    python3 simulation/twin/times.py > simulation/twin/TIMES.md

Jobs: file 100 cards from the feed tray, and pull a 100-card deck out of a wall that is 85 % full. Every command
goes through the twin, whose clock is `movetime.py`: distance on each axis and the firmware limits in
`simulation/klipper/config/machine.cfg`, plus the [assumed] waits in `params.py`. No faults, no retries, exact touches.

The deck pull uses the planner's "restore" order (software/planner_sim, finding T-0019): pockets cheapest first, the
cards above a wanted card parked on a scratch pocket and put back afterwards. The number of card moves is checked
against the planner's own count for the same stacks, so the two models differ in time only.

What the figures are not: a measurement. They say what the configured limits and assumed waits add up to.
"""
from __future__ import annotations

import random
import sys
from datetime import datetime, timezone
from pathlib import Path

import catalog
import movetime as M
import params as P
from controller import Controller
from twin import Twin

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "software" / "planner_sim"))
import sim as planner  # noqa: E402  (lane `app`'s ordering model, used unchanged)

FILING_TARGET_S = 30 * 60        # Tyler, Q-008: "30 min per 100 cards is fine"
OVERNIGHT_S = 10 * 3600          # call C-42: "overnight" is 10 hours
FILL = 0.85                      # the planning fill (digest: about 2,465 cards in 29 pockets)


class TimedTwin(Twin):
    """A twin that also notes how far each touch went down, for the what-if at the end."""

    def __init__(self, *args, **kwargs):
        self.drops: list[float] = []
        super().__init__(*args, **kwargs)

    def touch(self, *args, **kwargs):
        first = not self.down
        out = super().touch(*args, **kwargs)
        if first:
            self.drops.append(self.depth_mm)
        return out


# For the record: both scratch pockets on the top level (8, 9), as they were before T-0196, so that every card parked out
# of a bottom-level pocket crosses the well twice. The machine has one on each level (2, 8). 29 storage pockets either way.
SCRATCH_ON_TOP = P.Layout("enclosed, both scratch pockets on the top level",
                          {**{k: v for k, v in P.ENCLOSED_ROLES.items() if v != "scratch"}, 8: "scratch", 9: "scratch"},
                          P.STATION_POCKETS, P.TRAY_POCKETS)


def machine(per_pocket: int, seed: int = 0, layout: P.Layout = P.ENCLOSED_LAYOUT, wall: P.Wall = P.MVP_WALL,
            over: float | None = None):
    """An enclosed wall (the MVP unless `wall` says otherwise) with `per_pocket` cards already in every storage pocket
    and a catalog that knows them. `over` replaces the firmware's one-sided arrival (`arrive_over`; 0: none, T-0224)."""
    twin = TimedTwin(params=P.Params(faults=P.FaultRates(), seed=seed, touch_noise_mm=0.0), layout=layout, wall=wall)
    if over is not None:
        twin.arrive_over_mm = over
    c = Controller(twin)
    storage = [p.pocket_id for p in twin.pockets.values() if p.role == "storage"]
    now = datetime.now(timezone.utc).isoformat()
    with c.db:                                             # the same rows Controller._log writes, without the motion
        for pocket_id in storage:
            for card in twin.load(pocket_id, [f"p{pocket_id}-{i}" for i in range(per_pocket)]):
                card_id = c.db.execute("INSERT INTO card (created_at) VALUES (?)", (now,)).lastrowid
                c.db.execute("INSERT OR IGNORE INTO printing VALUES (?, ?, ?, 'twin', 'Twin', '0', 'en', 'normal', '2026-01-01')",
                             (card.printing,) * 3)
                c.db.execute("INSERT INTO ident_log (ts, card_id, scryfall_id, source, confidence) VALUES (?, ?, ?, 'vision', 1.0)",
                             (now, card_id, card.printing))
                c.db.execute("INSERT INTO move_log (ts, card_id, kind, from_pocket, to_pocket, reason) VALUES (?, ?, 'intake', NULL, ?, 'file')",
                             (now, card_id, pocket_id))
    catalog.rebuild_placement(c.db)
    assert catalog.diff(twin, c.db) == {}
    return twin, c, storage


def snapshot(twin) -> tuple[float, dict, int]:
    return twin.clock_s, dict(twin.time_by), len(twin.drops)


def since(twin, mark) -> dict:
    clock, by, n = mark
    drops = twin.drops[n:]
    slow = sum(M.touch_s(d) for d in drops)                # every touch at the touch speed all the way, as before T-0137
    two = sum(M.touch_travel_s(d) for d in drops)          # find at touch_fast, rise, measure: what the twin charges (T-0137)
    return {"s": twin.clock_s - clock, "by": {k: v - by.get(k, 0.0) for k, v in twin.time_by.items() if v - by.get(k, 0.0) > 1e-9},
            "touches": len(drops), "find_saves_s": slow - two}


def intake(per_pocket: int, cards: int = 100, levels: tuple = (0, 1), wall: P.Wall = P.MVP_WALL,
           over: float | None = None) -> dict:
    """File `cards` cards from the feed tray, each onto the shortest storage pocket of `levels` (the planner's "balanced")."""
    twin, c, storage = machine(per_pocket, wall=wall, over=over)
    storage = [p for p in storage if twin.pockets[p].level in levels]
    twin.load(c.input, [f"new-{i}" for i in range(cards)])
    mark = snapshot(twin)
    for _ in range(cards):
        c.intake(min(storage, key=lambda p: (len(twin.pockets[p].stack), p)))
    assert catalog.diff(twin, c.db) == {} and not twin.pockets[c.input].stack
    return {**since(twin, mark), "moves": cards, "well_trips": twin.well_trips}


def deck_pull(per_pocket: int, size: int = 100, seed: int = 0, layout: P.Layout = P.ENCLOSED_LAYOUT, wall: P.Wall = P.MVP_WALL,
              over: float | None = None) -> dict:
    """Pull `size` cards chosen at random, in the planner's restore order, and check the move count against the planner.
    Cards in the way are parked on the scratch pocket of the source's own level when the layout has one."""
    twin, c, storage = machine(per_pocket, seed, layout, wall, over)
    uid_to_card = {}                                        # twin uid -> catalog card_id (both number from 1 in load order)
    for pocket_id in storage:
        ids = [r[0] for r in c.db.execute("SELECT card_id FROM placement WHERE pocket_id = ? ORDER BY position", (pocket_id,))]
        uid_to_card.update({card.uid: cid for card, cid in zip(twin.pockets[pocket_id].stack, ids)})
    targets = set(random.Random(1000 + seed).sample(sorted(uid_to_card), size))

    wall = planner.Wall(pockets=len(storage), depth=P.POCKET_CAPACITY, scratch=len(c.scratch))    # the same stacks, as the planner sees them
    for i, pocket_id in enumerate(storage):
        wall.stacks[i] = [card.uid for card in twin.pockets[pocket_id].stack]
        wall.where.update({uid: i for uid in wall.stacks[i]})
    planned = wall.retrieve(sorted(targets), "restore")

    mark, moves, remaining = snapshot(twin), 0, set(targets)
    while remaining:
        def cost(pocket_id):                                # cards that are not wanted above the deepest wanted one
            stack = [card.uid for card in twin.pockets[pocket_id].stack]
            deepest = next(i for i, uid in enumerate(stack) if uid in remaining)
            return sum(uid not in remaining for uid in stack[deepest:])
        src = min((p for p in storage if any(card.uid in remaining for card in twin.pockets[p].stack)), key=lambda p: (cost(p), p))
        scratch = next((s for s in c.scratch if twin.pockets[s].level == twin.pockets[src].level), c.scratch[0])
        parked = 0
        while any(card.uid in remaining for card in twin.pockets[src].stack):
            top = twin.pockets[src].stack[-1].uid
            if top in remaining:
                c.transfer(src, c.output, reason="deliver")
                remaining.discard(top)
            else:
                c.transfer(src, scratch, reason="dig")
                parked += 1
            moves += 1
        for _ in range(parked):
            c.transfer(scratch, src, reason="restore")
            moves += 1
    assert moves == planned, f"twin made {moves} card moves, the planner counts {planned}"
    assert catalog.diff(twin, c.db) == {} and len(twin.pockets[c.output].stack) == size
    return {**since(twin, mark), "moves": moves, "well_trips": twin.well_trips, "pockets": len(storage)}


def measure_s(wall: P.Wall) -> float:
    """MEASURE_WALL from the well at this width (ADR-0027 section 6), as machine.cfg's stepped search runs it (T-0229)."""
    twin = Twin(layout=P.ENCLOSED_LAYOUT, wall=wall)
    twin.home()
    mark = twin.clock_s
    assert P.columns_from_travel(twin.measure_wall()) == wall.columns
    return twin.clock_s - mark


def camera_calibration(wall: P.Wall = P.MVP_WALL, cards: int = 5, positions: int = 7) -> dict:
    """"Calibrate the camera" (T-0547): the empty station, `cards` cards from the feed tray to the retrieved tray by way of the station, each
    pictured at `positions` lens positions, and the empty station again at the focus found. Nothing is identified, so the identification
    `goto_station` charges on every visit is taken off. `simulation/e2e/test_camera_calibration.py` holds it to the service's own job."""
    twin, c, _ = machine(0, wall=wall)
    twin.load(c.input, [f"cal-{i}" for i in range(cards)])
    mark = snapshot(twin)
    twin.home()                                            # the service's, before its first move
    twin.goto_station()
    twin.camera_waits(again=False, lens_moved=True)        # to where a card at this height is expected to be sharp
    for i in range(cards):
        c.intake(c.output)
        if i:
            twin.camera_waits(again=False, lens_moved=True)         # back from the card before's last position
        for _ in range(positions - 1):
            twin.camera_waits(again=True, lens_moved=True)
    twin.goto_station()
    twin.camera_waits(again=False, lens_moved=True)        # to the mean of the five
    out = since(twin, mark)
    visits = cards + 2
    once = out["s"] - visits * P.IDENTIFY_S
    return {"s": once, "sweep_s": out["by"]["focus"], "pictures": 2 + cards * positions}


def clock(seconds: float) -> str:
    return f"{seconds / 60:.0f} min" if seconds < 5400 else f"{seconds / 3600:.1f} h"


def split(result: dict) -> str:
    order = ("touch", "photo", "track", "lift", "look", "reach", "grip", "release")
    return ", ".join(f"{k} {result['by'][k] / result['s']:.0%}" for k in order if k in result["by"])


def main() -> None:
    per = round(P.POCKET_CAPACITY * FILL)
    out = sys.stdout.write
    out("# Job times on the twin's clock\n\n"
        "Generated by `simulation/twin/times.py`; do not edit by hand. Every command is timed by\n"
        "`simulation/twin/movetime.py` from its distance and the firmware limits in `simulation/klipper/config/machine.cfg`,\n"
        "plus the waits in `simulation/twin/params.py`. **Every limit and wait is [assumed]** (table at the end), so these are\n"
        "what the configuration adds up to, not what the machine does. No faults, no retries. With a card on the cup the head draws back to the rear row before the track moves (ADR-0016 Amendment 1). Reading: `lanes/sim/findings/T-0082.md`, `lanes/sim/findings/T-0123.md`.\n\n")

    out("## Filing 100 cards (Tyler: about 30 minutes is fine, which is 18 s a card)\n\n"
        "From the feed tray, by way of the photo station, each card onto the shortest storage pocket.\n\n"
        "| Wall before | Destination | Time for 100 | Per card | Against 30 min | Where the time goes | All touches at 5 mm/s (before T-0137) |\n"
        "| --- | --- | --- | --- | --- | --- | --- |\n")
    for label, n, levels, where in (("empty", 0, (0, 1), "both levels"), ("empty", 0, (1,), "top level only"),
                                    (f"{FILL:.0%} full ({per} a pocket)", per, (0, 1), "both levels"),
                                    (f"{FILL:.0%} full ({per} a pocket)", per, (1,), "top level only"),
                                    (f"{FILL:.0%} full ({per} a pocket)", per, (0,), "bottom level only")):
        r = intake(n, levels=levels)
        if (n, levels) == (per, (0, 1)):
            filing_mvp = r
        out(f"| {label} | {where} | {clock(r['s'])} | {r['s'] / 100:.1f} s | {'within' if r['s'] <= FILING_TARGET_S else '**over**'} | "
            f"{split(r)} | {clock(r['s'] + r['find_saves_s'])} |\n")

    out(f"\n**One-sided arrival on the rack** (ADR-0027 Amendment 1, T-0224): a pocket left of the cart is passed by "
        f"{M.LIMITS.arrive_over:g} mm and come back to, so that the last track move into every pocket is to the right. "
        "What it costs, filing 100 cards onto both levels of the wall 85% full, at each width:\n\n"
        "| Columns | Filing 100 | Without one-sided arrival | Cost per 100 cards | Share of Q-008's 30 min |\n"
        "| --- | --- | --- | --- | --- |\n")
    for n in range(P.COLUMNS_MIN, P.COLUMNS_MAX + 1):
        a, b = intake(per, wall=P.Wall(n)), intake(per, wall=P.Wall(n), over=0.0)
        out(f"| {n} | {a['s']:.0f} s | {b['s']:.0f} s | {a['s'] - b['s']:.1f} s | {(a['s'] - b['s']) / FILING_TARGET_S:.2%} |\n")
    out("\nEach leftward arrival adds one 1 mm move, stop to stop, and 1 mm to the move before it. `[derived from assumed]`\n")

    out(f"\n## Pulling a 100-card deck for the first time (Tyler: overnight is fine; call C-42 reads that as 10 hours)\n\n"
        f"100 cards chosen at random from a wall {FILL:.0%} full ({per} cards in each of 29 pockets, {29 * per} in all), restore order.\n"
        "The card-move count equals `software/planner_sim`'s for the same stacks (asserted on every run).\n\n"
        "| Scratch pockets | Seed | Card moves | Time | Per move | Against 10 h | Level changes | Where the time goes | All touches at 5 mm/s (before T-0137) |\n"
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n")
    pulls = [deck_pull(per, seed=seed) for seed in range(3)]
    rows = [("one on each level (2, 8)", seed, r) for seed, r in enumerate(pulls)]
    rows.append(("both on the top level (8, 9), before T-0196", 0, deck_pull(per, seed=0, layout=SCRATCH_ON_TOP)))
    for label, seed, r in rows:
        slow = r["s"] + r["find_saves_s"]
        out(f"| {label} | {seed} | {r['moves']} | {clock(r['s'])} | {r['s'] / r['moves']:.1f} s | {'within' if r['s'] <= OVERNIGHT_S else '**over**'} | "
            f"{r['well_trips']} | {split(r)} | {clock(slow)}{'' if slow <= OVERNIGHT_S else ' (**over**)'} |\n")
    mean = sum(r["s"] for r in pulls) / len(pulls)
    moves = sum(r["moves"] for r in pulls) / len(pulls)
    out(f"\nMean of the three with one scratch pocket on each level: {moves:.0f} moves in {clock(mean)}, {mean / moves:.1f} s a move. "
        f"The flat figure this replaces was 12 s a move: {clock(moves * 12)}.\n")

    out(f"\nEvery `TOUCH` from travel height finds the surface at {M.LIMITS.touch_fast:g} mm/s with the switch live, rises "
        f"{M.LIMITS.touch_back:g} mm and measures at {M.LIMITS.touch_speed:g} mm/s (finding T-0137); `EXPECT` changes nothing in "
        f"these times. The last column is the same job with every touch at {M.LIMITS.touch_speed:g} mm/s all the way, as the "
        f"firmware did before T-0137. All `[derived from assumed]`.\n")

    out(f"\n## At each width of the wall (ADR-0027: a 2 x 2 starter plus up to two 1 x 2 columns)\n\n"
        f"The same two jobs at each width (pockets numbered by column, ICD-01 section 2), each {FILL:.0%} full ({per} a pocket), filing onto both "
        "levels and the deck pulled with one scratch pocket on each level, seed 0. Every kept position (trays, scratch, "
        "station) is in column 0 at every width, so a wider wall only adds storage further from the tower. "
        "`MEASURE_WALL` is the count after start-up and after the cover loop closes, as machine.cfg's stepped search runs it with "
        "the drawn 0.45 mm backlash: runs between 20 mm windows, 0.5 mm steps, each move and each 20 ms settle restarted after "
        "an M400 (Klipper's 0.25 s start-up buffer and M400's 0.1 s poll; `movetime.measure_wall_plan`, T-0229).\n\n"
        "| Columns | Storage pockets | Cards at 85 % | Filing 100 | Per card | Deck pull: moves | Deck pull: time | Per move | Level changes | `MEASURE_WALL` |\n"
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n")
    for n in range(P.COLUMNS_MIN, P.COLUMNS_MAX + 1):
        wall = P.Wall(n)
        f = intake(per, wall=wall)
        d = deck_pull(per, seed=0, wall=wall)
        if n == P.MVP_WALL.columns:
            by_column = (f, d)
        out(f"| {n} | {d['pockets']} | {d['pockets'] * per} | {clock(f['s'])} | {f['s'] / 100:.1f} s | {d['moves']} | {clock(d['s'])} | "
            f"{d['s'] / d['moves']:.1f} s | {d['well_trips']} | {measure_s(wall):.0f} s |\n")
    (f, d), r = by_column, pulls[0]
    assert (f["s"], d["s"], d["moves"], d["well_trips"]) == (filing_mvp["s"], r["s"], r["moves"], r["well_trips"])   # one numbering, one machine
    old = P.Wall(P.MVP_WALL.columns, "row")
    f0, d0 = intake(per, wall=old), deck_pull(per, seed=0, wall=old)
    out(f"\nThe three-column row is the machine of the tables above. Until T-0177 that machine was numbered row by row along "
        f"the wall, and the same two jobs, with these scratch pockets, would read {clock(f0['s'])} for the filing and {clock(d0['s'])} with {d0['well_trips']} level "
        f"changes for the deck pull ({d0['moves']} moves), against {clock(f['s'])}, {clock(d['s'])} and {d['well_trips']} "
        f"({d['moves']} moves) now: the same pockets in the same places, but both jobs break ties between pockets by id and "
        f"the cards are loaded in id order, so the work is done in another order. That difference is the planner's "
        f"tie-break, not the wall. All `[derived from assumed]`.\n")

    r = camera_calibration()
    out(f"\n## Calibrating the camera (T-0547, T-0608)\n\n"
        f"`HOME`, five cards from the feed tray to the retrieved tray by way of the station, {r['pictures']} pictures: **{r['s']:.0f} s, about {r['s'] / 60:.0f} minutes**, of which {r['sweep_s']:.0f} s is the focus sweep's "
        "further pictures and the lens's way. The service's own job takes up to a tenth longer, for two more touches on the feed tray "
        "(`simulation/e2e/test_camera_calibration.py`). A sweep that has to look further than its seven positions adds "
        f"{M.camera_waits_s(True, True):.1f} s a picture. `[derived from assumed]`\n")

    out("\n## The limits and waits behind these figures\n\n| Limit | Value (mm, s) | Evidence |\n| --- | --- | --- |\n")
    for name, tag in M.LIMIT_TAGS.items():
        out(f"| `{name}` | {getattr(M.LIMITS, name):g} | {tag} |\n")
    for name, tag in (("GRIP_DWELL_S", "[assumed] until B-001 measures the pump"), ("PHOTO_SETTLE_S", "[assumed] until B-002"),
                      ("PHOTO_CAPTURE_S", "[assumed] until B-001"), ("IDENTIFY_S", "[assumed] ICD-06: 3 s mean or less on the Pi 4"),
                      ("PICTURE_AGAIN_S", "[assumed] until B-001"), ("LENS_MOVE_S", "[assumed] until B-007")):
        out(f"| `params.{name}` | {getattr(P, name):g} | {tag} |\n")


if __name__ == "__main__":
    main()
