"""The end-to-end suite (T-0045): the real service on the machine twin, judged against the twin's ground truth.

Five scenarios, as the task and its amendments ask (lanes/sim/RECORD.md, finding T-0046):

1. **Intake 200 cards** through the feed tray and the photo station at the qa threshold fault rates.
2. **Retrieve one card** to the retrieved tray.
3. **Bring out a list of twelve cards** as `POST /jobs` does (T-0389): the service's job runner and its planner, at the fault
   rates of 1, with a firmware shutdown and with a power cut in a dig and in a delivery.
4. **Recover from an injected double pick**: at intake, on a dig, on a restore, and during a re-verify.
5. **A fault in the middle of a move**: the firmware shuts down with a card on the cup, the card falls away from any
   pocket, the service homes and the catalog is still right.

Plus the camera in the loop: intake through the synthetic station camera (`simulation/camera`) and the recognition
prototype (`software/recognition`), with stand-in cards.

After every scenario `World.verdict()` holds the catalog against the twin: equal, or every difference sits in a
pocket the service marked suspect, or is a card filed without an identity and listed in the review queue (the
acceptance criterion: "the mismatch is detected and reported"). Then the service's own repair job re-verifies the
suspect pockets and the catalog must equal the twin exactly.

Every rate, limit and wait is `[assumed]` (simulation/twin/params.py); simulated times are computed from them, never
measured. Times are recorded and printed at the end of the run beside T-0019's and T-0062's predictions.
"""
import random
import shutil
from collections import Counter

import movetime as M
import pytest

from harness import (P, PowerCut, THRESHOLD_RATES, World, cut_power_at, jobs, pick_two_on, printings_for,
                     shut_down_on_the_way, shutdown_in_transit)
from predict import Snapshot
from report import storage_cards, uid_of

SEEDS = (1, 2, 3, 4, 5)

def settled(world: World) -> None:
    """The verdict holds, then the repair job leaves the catalog equal to the twin with nothing suspect. Every track or
    lift move made with the pump on kept the cup at or behind the travel rule's line (ADR-0016 Amendment 1, T-0195)."""
    ys = world.twin.carry_track_ys
    assert max(ys, default=0.0) <= M.RULE_LINE_Y_MM + 1e-9, f"a carried card crossed the track {max(ys) - M.RULE_LINE_Y_MM:.2f} mm forward of the line"
    v = world.verdict()
    assert v.ok, f"undetected: {sorted(v.undetected)} lost: {v.lost}"
    world.repair()
    v = world.verdict()
    assert set(v.wrong) == v.unidentified and v.lost is None and not v.suspect, (v.wrong, v.lost, v.suspect)
    assert world.m.state == "IDLE" and world.m._inflight() is None


def as_full_as_the_mvp(cards: int, columns: int) -> int:
    """`cards` on the MVP, scaled to the storage pockets of a wall of `columns` (12 N - 7: 17, 29, 41), so a scenario
    that needs a pocket several cards deep finds one at every width. 150 cards: 88, 150, 212."""
    return round(cards * (12 * columns - 7) / 29)


def filed_world(columns, seed, faults=THRESHOLD_RATES, cards=200) -> World:
    world = World(faults=faults, seed=seed, columns=columns)
    world.file(printings_for(cards, seed))
    return world


# ---- 1. intake ----------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("seed", SEEDS)
def test_intake_200_cards_at_the_threshold_rates(columns, seed):
    world = filed_world(columns, seed)
    v = world.verdict()
    assert v.ok, f"undetected: {sorted(v.undetected)} lost: {v.lost}"
    assert world.events("double") + world.events("missed") > 0          # the faults really ran
    catalogued = world.m.db.execute("SELECT COUNT(*) FROM placement").fetchone()[0]
    assert catalogued == 200 - len(world.twin.lost) and world.twin.count() == 200
    assert not world.twin.pockets[world.m.input].stack                  # the feed tray was emptied every time
    settled(world)
    assert Counter(p for s in world.twin.printings().values() for p in s) == Counter(printings_for(200, seed))


# ---- 2 and 3. retrieval -----------------------------------------------------------------------------------------

@pytest.mark.parametrize("faults", ["none", "qa thresholds"])
def test_retrieve_one_card(columns, faults):
    """The reference job, `Machine.retrieve`: dig to scratch, deliver, restore (STATE_MACHINE.md section 8)."""
    rates = P.FaultRates() if faults == "none" else THRESHOLD_RATES
    world = filed_world(columns, 3, rates)
    world.repair()
    rng = random.Random(7)
    card_id, pocket, position = rng.choice([c for c in storage_cards(world) if c[2] < 4])   # a few cards deep
    want = world.m.db.execute("SELECT scryfall_id FROM card_identity WHERE card_id = ?", (card_id,)).fetchone()[0]
    uid = uid_of(world, pocket, position)
    world.m._home()                                                         # as at a job's start; else the one after 100 cards may fall in here (T-0489)
    snap = Snapshot(world)
    world.retrieve(card_id)
    out = world.twin.pockets[world.m.output].stack
    assert [c.printing for c in out] == [want] and out[0].uid == uid
    moves = len(snap.service_moves())
    if faults == "none":
        assert moves == snap.t0019_moves([uid])                          # one card: the same dig as T-0019's restore
        assert snap.simulated_seconds() == pytest.approx(snap.t0062_seconds_for_moves(), rel=0.01)
    settled(world)


def a_deck(world: World, seed: int, n: int = 12) -> Counter:
    """`n` cards drawn from what lies in storage, by name: {name: copies}. A name drawn twice asks for two copies."""
    stored = sorted(p for pid, s in world.twin.printings().items() if pid in world.storage for p in s)
    return Counter(random.Random(seed).sample(stored, n))


def on_the_tray(world: World) -> Counter:
    return Counter(c.printing for c in world.twin.pockets[world.m.output].stack)


def exactly(world: World, deck: Counter) -> None:
    """The acceptance criterion of T-0389: the wanted cards and no other on the retrieved tray, scratch empty, the catalog
    equal to the twin with no pocket in doubt."""
    assert on_the_tray(world) == deck
    assert not any(world.twin.pockets[p].stack for p in world.m.scratch)
    v = world.verdict()
    assert not v.wrong and v.lost is None and not v.suspect, (v.wrong, v.lost, v.suspect)


@pytest.mark.parametrize("faults, seed", [("none", 4), *(("qa thresholds", s) for s in (1, 4, 9))])
def test_a_list_comes_out_through_the_jobs_own_planner(columns, faults, seed, record_time):
    """`POST /jobs` `retrieve` (T-0360) as the machine runs it: `jobs._retrieve`, planned by `retrieval.next_move`."""
    world = filed_world(columns, seed, P.FaultRates() if faults == "none" else THRESHOLD_RATES)
    world.repair()
    deck = a_deck(world, seed)
    snap = Snapshot(world, deck)
    answers = world.bring(deck)
    assert (answers[-1]["state"], answers[-1]["stopped_because"]) == ("finished", "delivered")
    exactly(world, deck)
    record_time(**snap.row(job="12-card list", faults=faults, seed=seed, asked=len(answers), delivered=True))
    if faults == "none":                                                # the estimate is the job, if nothing goes wrong
        assert len(answers) == 1 and len(snap.service_moves()) == snap.told["moves"]
        assert snap.simulated_seconds() == pytest.approx(snap.told["seconds"], rel=0.02)
    settled(world)
    assert Counter(world.person.empty_tray(world.m.output)) == deck
    assert world.m.db.execute("SELECT COUNT(*) FROM checkout").fetchone()[0] == 12


# The two kinds of move a list is made of. An interruption waits for a move with the number of cards on the cup it is about: at the
# qa rates a move picks two now and then, and which one does changes with every touch the service adds (T-0403).
LEGS = {"dig": lambda world: lambda src, dst: src in world.storage and dst != world.m.output,
        "deliver": lambda world: lambda src, dst: dst == world.m.output}
CARDS = pytest.mark.parametrize("cards", [1, 2], ids=["one card", "a pair"])


def carrying(world: World, leg: str, cards: int):
    """When to interrupt: on `leg`, with that many cards on the cup. A pair is made to happen, not waited for (T-0421)."""
    on_leg = LEGS[leg](world)
    if cards == 2:
        pick_two_on(world, on_leg)
    return lambda src, dst: on_leg(src, dst) and len(world.twin.held) == cards


def ready_for_a_list(columns, seed) -> tuple[World, Counter]:
    world = filed_world(columns, seed, cards=as_full_as_the_mvp(150, columns))
    world.repair()
    return world, a_deck(world, seed)


def nothing_silent(world: World) -> None:
    """Every pocket the catalog has wrong is in doubt, and so is every card it has wrong altogether: one that fell and is not
    listed missing is listed in a doubted pocket (the second card of a pair, which the service never saw), and one listed missing
    that did not fall lies in a doubted pocket."""
    v = world.verdict()
    assert not v.undetected, f"undetected: {sorted(v.undetected)} lost: {v.lost}"
    if v.lost is not None:
        missing, fell = Counter(v.lost[0]), Counter(v.lost[1])
        listed = Counter(p for pid in v.suspect for p in v.wrong.get(pid, ((), ()))[0])
        there = Counter(p for pid in v.suspect for p in v.wrong.get(pid, ((), ()))[1])
        assert not (fell - missing) - listed and not (missing - fell) - there, (v.lost, v.wrong, v.suspect)


def the_same_request_brings_the_rest(world: World, deck: Counter, fell: list) -> None:
    """`fell`: the cards that dropped into the corridor. The person finds them and puts them on the feed tray; the catalog knows
    each for the one it missed (ICD-05 3.5). Then the same list again."""
    nothing_silent(world)
    if len(fell) == 1:                                                  # the one card the service had on the cup: known at once
        v = world.verdict()
        assert v.ok, f"undetected: {sorted(v.undetected)} lost: {v.lost}"
    world.repair()
    v = world.verdict()
    assert v.lost is None and not v.wrong, (v.lost, v.wrong)            # the check found what the pair left behind
    assert world.twin.lost == fell
    if fell:
        world.twin.lost.clear()
        world.file([c.printing for c in fell])
        world.repair()
    before = on_the_tray(world)
    assert not before - deck                                            # nothing on the tray that nobody asked for
    answers = world.bring(deck)
    assert answers[-1]["stopped_because"] == "delivered"
    assert answers[0]["total"] == sum((deck - before).values())         # only what was missing
    exactly(world, deck)
    settled(world)
    assert not world.m.db.execute("SELECT COUNT(*) FROM missing").fetchone()[0]


@CARDS
@pytest.mark.parametrize("leg", LEGS)
def test_a_firmware_shutdown_in_a_list_costs_what_was_on_the_cup_and_the_same_request_brings_it(columns, leg, cards):
    """The firmware shuts down with a card on its way, or two; a person clears the fault and says the card fell. The job goes on by
    itself to the end of what it can reach: the second card of a pair leaves its pocket in doubt."""
    world, deck = ready_for_a_list(columns, 9)
    shot = shut_down_on_the_way(world, carrying(world, leg, cards))
    first = world.ask(deck)
    assert world.events("shutdown") == 1 and world.events("firmware_restart") == 1
    assert world.stops.get("fault") == 1 and world.person.asked.get("loose") == 1
    assert first["state"] == "finished" and len(shot["held"]) == cards
    the_same_request_brings_the_rest(world, deck, shot["held"])


@CARDS
@pytest.mark.parametrize("where", ["set down", "corridor"])
@pytest.mark.parametrize("leg", LEGS)
def test_a_power_cut_in_a_list_ends_the_job_and_the_same_request_brings_the_rest(columns, leg, where, cards):
    """Mains goes with the card just set down and not yet released, or on its way (it falls in the corridor), or with two. The
    service starts on the catalog as the disk had it, closes the job (`restarted`), recovers, and moves nothing more by itself."""
    world, deck = ready_for_a_list(columns, 10)
    cut_power_at(world, "carrying" if where == "corridor" else "at_dst_down", carrying(world, leg, cards), fell=where == "corridor")
    with pytest.raises(PowerCut) as cut:
        world.ask(deck)
    fell = list(world.twin.lost)
    assert len(fell) == (cards if where == "corridor" else 0)
    world.power_returns(cut.value.db)
    world.person.attend()
    job = jobs.get(world.m.db, world.m, "job-1")
    assert (job["state"], job["stopped_because"]) == ("failed", "restarted")
    if cards == 2:
        assert world.m.suspect                                          # the pair is never taken for one card
    the_same_request_brings_the_rest(world, deck, fell)
    if (leg, where, cards) == ("deliver", "set down", 2):               # one card more on the tray than the catalog has: the person said so
        assert world.person.asked["wrong pile"] == 1


TOUCH_OFF_MM = 0.08         # 2.7 times the 0.030 mm of TH-H2, one touch one way and the next the other: 0.16 mm between two touches of a pile
# (where the card is when mains goes, a `Machine.hook` name; does it fall in the corridor; which pocket is read off; which way first)
MISREAD = {"corridor, source": ("carrying", True, "src", -1), "set down, source": ("at_dst_down", False, "src", -1),
           "set down, destination": ("at_dst_down", False, "dst", +1), "fell back, source": ("gripped", False, "src", +1)}


@pytest.mark.parametrize("what", MISREAD)
def test_two_touches_a_little_off_do_not_hide_where_a_card_went(columns, what, monkeypatch):
    """After a power cut the service finds the card by the height of its two pockets, held against one touch from
    before. Two touches 0.08 mm off in opposite ways put a pile 0.16 mm, half a card, from where it is, and nearer the wrong answer
    than the right one by a hair: believed after one touch, that left the catalog with the card where it is not and no pocket in doubt.
    Found by `interrupt_sweep.py` at 3 columns, seed 3 (T-0421); such a reading is touched again since T-0430. Every other touch here is exact."""
    point, fell, off, way = MISREAD[what]
    world = World(faults=P.FaultRates(), seed=10, noise=0.0, columns=columns)
    world.file(printings_for(as_full_as_the_mvp(150, columns), 10))
    deck, transfer, read = a_deck(world, 10), world.m.transfer, type(world.m)._read_touch
    at, planted = {}, []

    def first_dig(src, dst, *args, **kwargs):
        if not at and LEGS["dig"](world)(src, dst):
            at.update(src=src, dst=dst)
            if off == "dst":                                            # the touch that pocket's height was kept from
                world.m._set_height(dst, world.m.expected(dst) + way * TOUCH_OFF_MM)
                planted.append("before")
        return transfer(src, dst, *args, **kwargs)

    def read_touch(machine, pocket):
        measured = read(machine, pocket)
        if at and pocket == at[off]:
            if off == "src" and not planted:
                planted.append("before")
                return measured + way * TOUCH_OFF_MM
            if machine is not first and planted == ["before"]:
                planted.append("after")
                return measured - way * TOUCH_OFF_MM
        return measured

    first = world.m
    first.transfer = first_dig
    monkeypatch.setattr(type(first), "_read_touch", read_touch)
    cut_power_at(world, point, LEGS["dig"](world), fell=fell)
    with pytest.raises(PowerCut) as cut:
        world.ask(deck)
    on_the_floor = list(world.twin.lost)
    world.power_returns(cut.value.db)
    world.person.attend()
    if planted != ["before", "after"] or len(on_the_floor) != fell:
        raise RuntimeError(f"the scenario is not the one described: {planted}, {on_the_floor}")
    nothing_silent(world)
    the_same_request_brings_the_rest(world, deck, on_the_floor)


def test_two_touches_a_little_off_do_not_clear_the_pocket_a_pair_came_from(columns, monkeypatch):
    """No interruption at all: a dig picks two, the place reads one high, and the service touches the source to ask whether the second
    card came from there. The same two touches off, and it took the answer for "no": the source was trusted again with a card in
    the catalog that it no longer had, and the job went on taking cards from it, each under the name of the one above (T-0430). Found by
    `interrupt_sweep.py --cards 2` at 2 columns, seed 9 (T-0421)."""
    world = World(faults=P.FaultRates(), seed=10, noise=0.0, columns=columns)
    world.file(printings_for(as_full_as_the_mvp(150, columns), 10))
    m, read, planted = world.m, world.m._read_touch, []
    made = pick_two_on(world, LEGS["dig"](world))

    def read_touch(pocket):
        off = 0.0
        if made and pocket == made[0][0] and not planted:
            planted.append("before")
            off = -TOUCH_OFF_MM
        elif planted == ["before"] and m.state == "CONFIRM":
            planted.append("after")
            off = TOUCH_OFF_MM
        return read(pocket) + off

    monkeypatch.setattr(m, "_read_touch", read_touch)
    world.ask(a_deck(world, 10))
    if planted != ["before", "after"] or world.events("double") != 1:
        raise RuntimeError(f"the scenario is not the one described: {planted}")
    nothing_silent(world)
    settled(world)


def test_a_card_that_only_read_high_is_not_catalogued_twice_when_nobody_can_say_how_many_there_were(columns, monkeypatch):
    """The first card in a pocket reads 0.145 mm low, inside the 0.15 mm a place may be off, and that is the height kept. The next card
    reads 0.02 mm high there, every time: "one card too many". It is taken off again, and the pocket now reads 0.165 mm above the height kept: neither
    empty of it nor holding it. The service made a second row for the one card, and the check of the pocket then sent the first row to `missing`:
    a lost card that never existed. Found by `stall_study.py`'s walls at 3 columns, seed 42 (T-0420, T-0492; `phantom_study.py --case`)."""
    world = World(faults=P.FaultRates(), seed=10, noise=0.0, columns=columns)
    m, read, pocket, offs = world.m, world.m._read_touch, world.storage[-1], [-0.145, 0.02, 0.02, 0.02, 0.02]
    monkeypatch.setattr(m, "_read_touch", lambda at: read(at) + (offs.pop(0) if at == pocket and offs else 0.0))
    counted, count = [], m._one_or_two
    monkeypatch.setattr(m, "_one_or_two", lambda *args: counted.append(count(*args)) or counted[-1])
    n = 2 * len(world.storage)
    world.file(printings_for(n, 10))
    if offs or counted != [None]:
        raise RuntimeError(f"the scenario is not the one described: {offs} {counted}")
    assert pocket in m.suspect
    settled(world)
    assert not world.attention() and m.db.execute("SELECT COUNT(*) FROM card").fetchone() == (n,)


@pytest.mark.parametrize("cut", [False, True], ids=["whole", "power cut"])
def test_a_card_from_every_pocket_goes_by_way_of_scratch(columns, cut):
    """The list wants the bottom card of every storage pocket, so there is no pocket without a wanted card to dig to and the planner
    needs scratch, which a twelve-card list never does. With `cut`, mains goes as a card is on its way back from scratch."""
    world = World(faults=THRESHOLD_RATES, seed=12, columns=columns)
    world.file([f"only-{i:03d}" for i in range(3 * len(world.storage))])
    world.repair()
    deck = Counter(s[0] for pid, s in world.twin.printings().items() if pid in world.storage)
    assert len(deck) == len(world.storage)
    fell = []
    if cut:
        cut_power_at(world, "carrying", lambda src, dst: src in world.m.scratch, fell=True)
        with pytest.raises(PowerCut) as stopped:
            world.ask(deck)
        fell = list(world.twin.lost)
        world.power_returns(stopped.value.db)
        world.person.attend()
    else:
        world.bring(deck)
    used, = world.m.db.execute("SELECT COUNT(*) FROM move_log m JOIN pocket k ON k.pocket_id = m.to_pocket WHERE k.role = 'scratch' "
                               "AND m.kind = 'transfer' AND m.job_id IS NOT NULL").fetchone()
    assert used
    if fell and fell[0].printing not in deck:                           # a card in the way: the list does not need it back
        world.repair()
        world.twin.lost.clear()
        world.file([c.printing for c in fell])
        fell = []
    the_same_request_brings_the_rest(world, deck, fell)


def test_power_cut_between_a_double_and_its_return_leaves_no_extra_card(columns):
    """A delivery picks two cards; the service knows it (`_confirm_double`), and mains goes as it grips the second to take it back.
    The next request takes it back before it brings anything out (`retrieval._unasked`, T-0402; until then the pile ended one card too many)."""
    world = filed_world(columns, 11, P.FaultRates(), cards=as_full_as_the_mvp(150, columns))
    m = world.m
    deck, real, doubled = a_deck(world, 11), m.transfer, []

    def transfer(src, dst, *args, **kwargs):
        under = world.twin.pockets[src].stack[-2:-1]
        if dst == m.output and not doubled and under and under[0].printing not in deck:
            world.twin.force_next("double")
            doubled.append(under[0].printing)
        return real(src, dst, *args, **kwargs)
    m.transfer = transfer
    cut_power_at(world, "gripped", lambda src, dst: src == m.output)
    with pytest.raises(PowerCut) as cut:
        world.ask(deck)
    world.power_returns(cut.value.db)
    world.person.attend()
    if world.m.state != "IDLE" or not world.verdict().ok or on_the_tray(world)[doubled[0]] != 1:
        raise RuntimeError("the scenario is not the one described")     # not the expected failure
    answers = world.bring(deck)
    if answers[-1]["stopped_because"] != "delivered" or world.verdict().wrong:
        raise RuntimeError(f"another failure than the one described: {answers[-1]}")
    exactly(world, deck)


# ---- 4. double picks --------------------------------------------------------------------------------------------

def test_a_double_pick_at_intake_is_sorted_out_on_the_spot(columns):
    world = filed_world(columns, 5, P.FaultRates(), cards=20)
    world.person.fill_feed(printings_for(5, 50))
    world.twin.force_next("double")
    dst, alt = world.filing_pockets()
    world.m.intake(dst, alt)
    assert world.events("double") == 1
    v = world.verdict()
    assert v.ok and not v.wrong and not v.suspect                       # both cards seen and filed, nothing left in doubt
    settled(world)


@pytest.mark.parametrize("when", ["dig", "deliver", "restore"])
def test_a_double_pick_during_a_retrieval_is_recovered(columns, when):
    """Two cards come up on one of the job's transfers. The service catches the pair one card high where it is set
    down and confirms it at the source (`_confirm_double`): the catalog is right in every case. Delivering exactly
    the wanted card is a second question (below)."""
    world = filed_world(columns, 6, P.FaultRates(), cards=as_full_as_the_mvp(150, columns))
    card_id, pocket, position = next(c for c in storage_cards(world)
                                     if world.m._count(c[1]) - c[2] - 1 >= 3 and c[2] >= 1)   # 3 above it, 1 below
    above = world.m._count(pocket) - position - 1
    step = {"dig": 2, "deliver": above + 1, "restore": above + 3}[when]   # which of the job's transfers picks two
    want = world.m.db.execute("SELECT scryfall_id FROM card_identity WHERE card_id = ?", (card_id,)).fetchone()[0]
    real, count = world.m.transfer, {"n": 0}

    def transfer(*args, **kwargs):
        count["n"] += 1
        if count["n"] == step:
            world.twin.force_next("double")
        return real(*args, **kwargs)

    world.m.transfer = transfer
    try:
        world.retrieve(card_id)
    finally:
        world.m.transfer = real
    assert world.events("double") == 1
    assert ("CONFIRM", "source_confirms_double", "IDLE") in world.m.trace
    out = [c.printing for c in world.twin.pockets[world.m.output].stack]
    settled(world)
    assert out == [want]
    assert not any(world.twin.pockets[p].stack for p in world.m.scratch)   # everything dug went home, from either level (T-0447)


def test_a_double_pick_inside_a_reverify_is_followed(columns):
    world = filed_world(columns, 7, P.FaultRates(), cards=60)
    pocket = max(world.storage, key=world.m._count)
    world.m._mark(pocket, "user")                                       # a person asked for a check
    world.twin.force_next("double")
    world.repair()
    assert world.events("double") == 1 and pocket in world.repairs
    settled(world)


def test_many_double_picks_never_leave_an_unreported_mismatch(columns):
    """Doubles at ten times the threshold, through filing and a few retrievals: every one is detected."""
    world = World(faults=P.FaultRates(double=0.2), seed=8, columns=columns)
    world.file(printings_for(120, 8))
    assert world.events("double") >= 10
    v = world.verdict()
    assert v.ok, f"undetected: {sorted(v.undetected)}"
    world.repair()
    for card_id, _, _ in random.Random(8).sample(storage_cards(world), 3):
        if world.m.db.execute("SELECT 1 FROM placement WHERE card_id = ?", (card_id,)).fetchone():
            world.retrieve(card_id)
    settled(world)


# ---- 5. a fault in the middle of a move ---------------------------------------------------------------------------

@pytest.mark.parametrize("when", ["dig", "deliver", "restore"])
def test_firmware_shutdown_mid_move_during_a_retrieval(columns, when):
    """The firmware shuts down on the way to the scratch pocket, to the retrieved tray, or back to the source. The card
    on the cup falls into the corridor, `HOME` runs, the catalog says the card left its pocket and is missing."""
    cards = as_full_as_the_mvp(150, columns)
    world = filed_world(columns, 9, THRESHOLD_RATES, cards=cards)
    world.repair()
    card_id, pocket, position = next(c for c in storage_cards(world) if world.m._count(c[1]) - c[2] - 1 >= 3)
    want = world.m.db.execute("SELECT scryfall_id FROM card_identity WHERE card_id = ?", (card_id,)).fetchone()[0]
    # The leg by where it goes, not by a count of moves: the dig's first carried move, the first to the retrieved tray,
    # the first back to the source (a restore; nothing else is carried there during the job)
    shot = shutdown_in_transit(world, to={"dig": None, "deliver": world.m.output, "restore": pocket}[when])
    world.retrieve(card_id)
    assert shot["fired"] and world.events("power_loss") == 1 and world.twin.lost == shot["held"]
    assert world.person.asked.get("loose") == 1 and world.twin.homed   # HOME ran before anything else moved
    v = world.verdict()
    assert v.ok and v.lost is None                                      # the dropped card is in ICD-05's `missing` view
    missing = {p for (p,) in world.m.db.execute(
        "SELECT i.scryfall_id FROM missing m JOIN card_identity i ON i.card_id = m.card_id")}
    out = [c.printing for c in world.twin.pockets[world.m.output].stack]
    if when == "deliver":
        assert missing == {want} and out == []                          # the wanted card itself fell: the app says so
    else:
        assert want not in missing and out == [want]
    assert world.twin.count() == cards
    settled(world)
    # Printings the wall does not hold: a new copy of the fallen card's printing would be taken for that card, found
    # again (ICD-05 section 3.5), while the fallen card itself still lies in the corridor (seen at four columns, T-0177)
    after = ["after-the-fault-0", "after-the-fault-1", "after-the-fault-2"]
    world.file(after)                                                   # and the machine works again
    stored = Counter(p for pid, s in world.twin.printings().items() if pid in world.storage for p in s)
    assert [stored[p] for p in after] == [1, 1, 1]                      # all three in storage, in three cycles or in two
    settled(world)                                                      # (a double at the feed, sorted out on the spot)


@pytest.mark.parametrize("command", ["goto_station", "goto_pocket"])
def test_firmware_shutdown_mid_move_during_intake(columns, command):
    """Before the photo (`goto_station`) or after it, on the way to the pocket: the card was never catalogued, so the
    person puts it back on the feed pile when the app asks, and it is filed again."""
    world = World(faults=THRESHOLD_RATES, seed=10, columns=columns)
    shot = shutdown_in_transit(world, 4, command)
    world.file(printings_for(30, 10))
    assert shot["fired"] and world.events("power_loss") == 1
    assert world.person.asked.get("loose") == 1 and not world.twin.lost
    assert world.m.db.execute("SELECT COUNT(*) FROM placement").fetchone()[0] == 30
    settled(world)


# ---- the camera in the loop ---------------------------------------------------------------------------------------

@pytest.fixture(scope="module")
def stand_ins():
    pytest.importorskip("cv2")
    if shutil.which("tesseract") is None:
        pytest.skip("tesseract not installed")
    from harness import StandIns
    return StandIns(30, seed=1)


def test_intake_through_the_station_camera_and_recognition(columns, stand_ins):
    """Twenty stand-in cards through `TwinCamera` and `recog.Index.identify`. A card recognition is not sure of goes
    to the reject tray and the review queue; a card it is sure of and wrong would be an undetected mismatch. The
    count of each differs by library version (finding T-0043), so only the verdict is asserted."""
    world = World(faults=THRESHOLD_RATES, seed=2, columns=columns, camera=stand_ins)
    cards = printings_for(20, 2, names=stand_ins.ids)
    world.file(cards)
    v = world.verdict()
    assert v.ok, f"undetected: {sorted(v.undetected)}; confidently wrong: {world.eye.confident_wrong}"
    assert len(world.eye.log) >= 20
    rejected = len(world.twin.pockets[world.m.reject].stack)
    queued = world.m.db.execute("SELECT COUNT(*) FROM review_queue").fetchone()[0]
    assert queued == rejected
    settled(world)
