"""The state machine of STATE_MACHINE.md, run against the machine twin.

Each test name is cited in the document's tables. Ground truth (`twin.printings()`, `catalog.diff`) is read
only here, to judge the result; the model under test never sees it.

Every test runs on the enclosed machine (ADR-0015, ADR-0016; ICD-01 section 3), which `Twin()` builds since T-0092.
The pockets are named by ICD-01 section 2's numbering, by column (T-0177); position 7 is the photo station and position 1
the camera bay below it, neither a pocket.
"""
import asyncio
import contextlib
import json
import random
import re
import sys
import types
from collections import Counter
from pathlib import Path

import pytest

import calibration
import catalog
import corrections
import motion
import params as P
import pickplace
from pickplace import Machine, Stop, T
from twin import EMERGENCY_STOP, HOME_NO_TRIGGER, HOME_NO_TRIGGER_X, LOST_COMMS, NO_TRIGGER, SAMPLES_EXCEED, KlipperError, MotionError, Twin

A, B, C = 19, 20, 21             # storage pockets on the top level, beside the trays and the station: no level change
INPUT, OUTPUT, REJECT, S1, S2 = 10, 11, 12, 2, 8      # feed, retrieved and reject trays; scratch, one a level (ICD-01 section 3)
LOW = 15                         # a storage pocket on the bottom level: every visit goes through the well


class PowerCut(Exception):
    pass


def setup(cards, noise=0.0):
    twin = Twin(params=P.Params(faults=P.FaultRates(), touch_noise_mm=noise), layout=P.ENCLOSED_LAYOUT)
    twin.load(INPUT, cards)
    return twin, Machine(twin)


def filed(cards, pocket=A):
    """A machine with `cards` filed into one pocket, last card on top."""
    twin, m = setup(list(reversed(cards)))
    for _ in cards:
        m.intake(pocket)
    return twin, m


def cut_power(twin, where="here"):
    """Mains goes (`Twin.power_loss`): pump, valve and lights off, position lost. The card falls where the head is
    ("here": onto the stack if the head is down, into the mouth if it is up) or between pockets ("corridor": the
    head was travelling, or in the well, and the card lands in no pocket)."""
    if where == "corridor":
        twin.at = None
    twin.power_loss()


def cut_at(m, twin, point, where="here"):
    def hook(name):
        if name == point:
            cut_power(twin, where)
            raise PowerCut
    m.hook = hook


# ---- normal cycles ---------------------------------------------------------------------------------

def test_the_ids_above_are_the_machine_s_own():
    _, m = setup([])
    assert (m.input, m.output, m.trays, m.scratch) == (INPUT, OUTPUT, {INPUT, OUTPUT, REJECT}, [S1, S2])
    assert m.db.execute("SELECT COUNT(*) FROM pocket WHERE role = 'storage'").fetchone() == (29,)      # ICD-01 section 3, the MVP


def test_intake_ends_when_the_feed_pile_is_empty():
    twin, m = setup(["a", "b", "c"])
    with pytest.raises(Stop) as stop:
        while True:
            m.intake(A)
    assert stop.value.kind == "input_empty" and m.state == "IDLE"
    assert twin.printings() == {A: ["c", "b", "a"]} and catalog.diff(twin, m.db) == {}
    assert m.db.execute("SELECT COUNT(*) FROM service_inflight").fetchone()[0] == 0


def test_retrieve_digs_delivers_and_restores():
    twin, m = filed(["a", "b", "c", "d"])
    target = m.db.execute("SELECT card_id FROM card_identity WHERE scryfall_id = 'b'").fetchone()[0]
    assert m.retrieve(target) == 5
    assert twin.printings() == {A: ["a", "c", "d"], OUTPUT: ["b"]} and catalog.diff(twin, m.db) == {}
    assert m.suspect == set()


def double_on_move(twin, m, step):
    """Make the `step`-th transfer from now pick two cards (T-0174)."""
    real, count = m.transfer, {"n": 0}
    def transfer(*args, **kwargs):
        count["n"] += 1
        if count["n"] == step:
            twin.force_next("double")
        return real(*args, **kwargs)
    m.transfer = transfer


def card(m, printing):
    return m.db.execute("SELECT card_id FROM card_identity WHERE scryfall_id = ?", (printing,)).fetchone()[0]


def retrieved_exactly(twin, m, want, home, rest, moves, expect_moves):
    assert twin.printings().get(OUTPUT) == want and sorted(twin.printings().get(home, [])) == sorted(rest)
    assert not twin.pockets[S1].stack and not twin.pockets[S2].stack and catalog.diff(twin, m.db) == {} and m.suspect == set()
    assert moves == expect_moves and m.state == "IDLE"


def test_retrieve_after_a_double_on_the_dig_digs_no_further_than_it_must():
    """e and d come up together on the first dig: the job reads that from the catalog and digs only c (T-0174)."""
    twin, m = filed(["a", "b", "c", "d", "e"])
    double_on_move(twin, m, 1)
    moves = m.retrieve(card(m, "b"))
    assert ("CONFIRM", "source_confirms_double", "IDLE") in m.trace
    retrieved_exactly(twin, m, ["b"], A, ["a", "c", "d", "e"], moves, 2 + 1 + 3)   # three restores: the pair goes home one by one


def test_retrieve_after_a_double_that_digs_the_wanted_card_delivers_it_from_scratch():
    """The second dig lifts c with b, the wanted card, under it: b is now in scratch under c. c goes home, b is
    delivered from scratch, d goes home. Before T-0174 the job delivered a instead."""
    twin, m = filed(["a", "b", "c", "d"])
    double_on_move(twin, m, 2)
    moves = m.retrieve(card(m, "b"))
    assert m.db.execute("SELECT COUNT(*) FROM move_log WHERE reason = 'deliver' AND from_pocket = ?", (S2,)).fetchone()[0] == 1
    retrieved_exactly(twin, m, ["b"], A, ["a", "c", "d"], moves, 2 + 1 + 1 + 1)


def test_retrieve_returns_an_extra_card_a_double_put_on_the_retrieved_tray():
    """The deliver lifts b with a under it. a lies under b on the tray: b steps aside to scratch, a goes home, b
    goes back on the tray. A card delivered earlier stays where it was."""
    twin, m = filed(["z", "a", "b"])
    m.retrieve(card(m, "z"))                                      # z is on the tray from an earlier job
    double_on_move(twin, m, 1)
    moves = m.retrieve(card(m, "b"))
    assert twin.printings()[OUTPUT] == ["z", "b"]
    assert sorted(twin.printings()[A]) == ["a"] and not twin.pockets[S1].stack and not twin.pockets[S2].stack
    assert catalog.diff(twin, m.db) == {} and m.suspect == set() and moves == 1 + 3


def test_retrieve_ends_normally_when_a_double_takes_the_last_dug_cards_home():
    """The first restore lifts both dug cards: scratch is empty one move early, and the job ends there instead of
    stopping on an empty pocket (finding T-0045)."""
    twin, m = filed(["a", "b", "c", "d"])
    double_on_move(twin, m, 4)                                    # dig, dig, deliver, restore
    moves = m.retrieve(card(m, "b"))
    retrieved_exactly(twin, m, ["b"], A, ["a", "c", "d"], moves, 4)


def test_retrieve_run_again_after_a_stop_restores_what_the_first_run_dug():
    """A job that stopped with cards in scratch is finished by running it again: each card goes back to the storage
    pocket it came from."""
    twin, m = filed(["a", "b", "c", "d"])
    m.transfer(A, S1, "dig")
    m.transfer(A, S1, "dig")
    m.transfer(A, OUTPUT, "deliver")                              # stopped here, before the restore
    assert m.retrieve(card(m, "b")) == 2
    retrieved_exactly(twin, m, ["b"], A, ["a", "c", "d"], 2, 2)


# ---- the scratch pocket of the card's own level (T-0447) ----------------------------------------------------------------------

LEVELS = pytest.mark.parametrize("home, own, other", [(A, S2, S1), (LOW, S1, S2)], ids=["top", "bottom"])


def digs(m, since=0):
    """Where the cards dug since move `since` went, in order."""
    return [p for p, in m.db.execute("SELECT to_pocket FROM move_log WHERE reason = 'dig' AND seq > ? ORDER BY seq", (since,))]


def crossings(twin):
    return sum(1 for e in twin.events if e[0] == "level_change")


def room_for(m, pocket, more):
    """`pocket` takes `more` cards beyond those in it."""
    with m.db:
        m.db.execute("UPDATE pocket SET capacity = ? WHERE pocket_id = ?", (m._count(pocket) + more, pocket))


@LEVELS
def test_a_dig_stays_on_the_level_of_the_card(home, own, other):
    """From the top level nothing crosses the lift tower at all: the retrieved tray is up there too. From the bottom level only
    the delivery does."""
    twin, m = filed(["a", "b", "c", "d"], home)
    m.transfer(home, C if home == A else 16)                      # the head starts on the pocket's level
    before = crossings(twin)
    assert m.retrieve(card(m, "a")) == 5 and digs(m) == [own, own]
    assert crossings(twin) - before == (0 if home == A else 2)
    assert twin.printings()[home] == ["b", "c"] and catalog.diff(twin, m.db) == {}


@LEVELS
@pytest.mark.parametrize("why", ["doubt", "full"])
def test_a_dig_takes_the_other_level_s_scratch_only_when_its_own_is_full_or_in_doubt(home, own, other, why):
    twin, m = filed(["a", "b", "c", "d"], home)
    if why == "doubt":
        m._mark(own, "user")
    else:
        room_for(m, own, 1)                                       # one of the two fits: the dig goes on in the other pocket
    moves = m.retrieve(card(m, "b"))
    assert digs(m) == ([other, other] if why == "doubt" else [own, other]) and moves == 5
    assert twin.printings() == {home: ["a", "c", "d"], OUTPUT: ["b"]} and catalog.diff(twin, m.db) == {}      # in their own order
    assert m.suspect == ({own} if why == "doubt" else set())


@LEVELS
def test_a_dig_with_nowhere_to_wait_stops_before_it_moves_a_card(home, own, other):
    twin, m = filed(["a", "b", "p", "q"], home)
    m.transfer(home, own), m.transfer(home, other)
    m._mark(own, "user"), room_for(m, other, 0)
    with pytest.raises(Stop) as stop:
        m.retrieve(card(m, "a"))
    assert (stop.value.kind, stop.value.pocket) == ("suspect", own) and digs(m) == []
    m._verify(own, "user"), room_for(m, own, 0)
    with pytest.raises(Stop) as stop:
        m.retrieve(card(m, "a"))
    assert (stop.value.kind, stop.value.pocket) == ("busy", own) and digs(m) == [] and m.state == "IDLE"
    assert twin.printings() == {home: ["a", "b"], own: ["q"], other: ["p"]}


@LEVELS
@pytest.mark.parametrize("how", ["jam", "power"])
@pytest.mark.parametrize("dug_to", ["own", "other"])
def test_a_dig_stopped_halfway_is_finished_from_the_pocket_its_cards_are_in(home, own, other, how, dug_to):
    """Stopped as the second of three cards is set down. `other`: the pocket of its own level was in doubt when the dig began and is trusted
    when the job runs again, so that a new dig would go elsewhere: the cards are found where they are all the same."""
    twin, m = filed(["a", "b", "c", "d", "e"], home)
    if dug_to == "other":
        m._mark(own, "user")
    went, seen = {"own": own, "other": other}[dug_to], []
    def hook(name):
        if name == "released":
            seen.append(name)
            if len(seen) == (1 if how == "jam" else 2):         # a jam is the next card's
                m.hook = lambda name: None
                if how == "jam":
                    twin.force_next("jam")
                else:
                    cut_power(twin)
                    raise PowerCut
    m.hook = hook
    want = card(m, "b")
    with pytest.raises(PowerCut if how == "power" else Stop):
        m.retrieve(want)
    if how == "power":
        m = Machine(twin, m.db)
    else:
        twin.clear_jam(went, "top")
        m.jam_cleared("top")
    assert m.state == "IDLE" and m._count(went) == 2 and digs(m) == [went, went]
    m._verify(own, "user")
    assert m.suspect == set()
    m.retrieve(want)
    assert twin.printings() == {home: ["a", "c", "d", "e"], OUTPUT: ["b"]} and catalog.diff(twin, m.db) == {}


@LEVELS
def test_a_doubted_scratch_pocket_stops_only_the_job_whose_cards_lie_in_it(home, own, other):
    twin, m = filed(["a", "b", "c"], home)
    m.tray_opened(INPUT), twin.load(INPUT, ["x", "y"]), m.tray_closed(INPUT)
    m.intake(B), m.intake(B)
    m.transfer(home, own, "dig")
    m._mark(own, "user")
    before = len(digs(m))
    with pytest.raises(Stop) as stop:
        m.retrieve(card(m, "a"))                                  # `c`, which lay above it, cannot be put back
    assert (stop.value.kind, stop.value.pocket) == ("suspect", own) and len(digs(m)) == before
    m.retrieve(card(m, "x"))                                      # another pocket's card: `c` is left to its pocket's own check
    assert twin.printings() == {home: ["a", "b"], own: ["c"], B: ["y"], OUTPUT: ["x"]} and m.suspect == {own}
    m._verify(own, "user")
    m.retrieve(card(m, "a"))
    assert twin.printings() == {home: ["b", "c"], B: ["y"], OUTPUT: ["x", "a"]} and catalog.diff(twin, m.db) == {}


@LEVELS
def test_a_reverify_holds_its_cards_on_the_pocket_s_own_level(home, own, other):
    twin, m = filed(["a", "b"], home)
    m._mark(home, "user")
    m.reverify(home)
    assert {p for p, in m.db.execute("SELECT to_pocket FROM move_log WHERE reason = 'reverify' AND to_pocket IS NOT NULL")} == {own}
    assert twin.printings() == {home: ["a", "b"]} and m.suspect == set()


def test_missed_pick_is_retried_then_stops_and_marks_the_pocket():
    twin, m = filed(["a", "b"])
    twin.force_next("missed")
    m.transfer(A, B)
    assert m.retries == 1 and catalog.diff(twin, m.db) == {} and m.suspect == set()
    for _ in range(3):
        twin.force_next("missed")
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)
    assert stop.value.kind == "missed" and m.suspect == {A}       # cause pick_failed: nothing moved, but do not plan on it
    assert catalog.diff(twin, m.db) == {} and m._inflight() is None


def test_a_tray_open_stops_cycles_and_forgets_that_piles_height():
    twin, m = setup(["a", "b"])
    m.intake(A)
    twin.pull_tray(INPUT)
    m.tray_opened(INPUT)
    with pytest.raises(Stop) as stop:
        m.intake(A)
    assert stop.value.kind == "tray_open"
    twin.load(INPUT, ["x", "y", "z"])                             # the pile changed while the tray was out
    twin.push_tray(INPUT)
    m.tray_closed(INPUT)
    m.intake(A)
    assert m.suspect == set() and catalog.diff(twin, m.db) == {}


def test_a_tray_that_did_not_latch_is_read_from_its_switch_and_stops_cycles():
    """The twin's `unseated` fault: pushed nearly shut, the latch missed, the tray stops 2 mm out [assumed]. No event
    came, but the seated switch reads open, and the service reads the switches before every cycle."""
    twin, m = setup(["a", "b", "c"])
    m.intake(A)
    twin.pull_tray(OUTPUT)
    twin.force_next("unseated")
    assert twin.push_tray(OUTPUT) is False and not twin.tray_seated(OUTPUT)
    with pytest.raises(Stop) as stop:
        m.intake(A)
    assert stop.value.kind == "tray_open" and m.state == "TRAY_OPEN"
    assert twin.printings()[INPUT] == ["a", "b"]                  # nothing moved
    twin.push_tray(OUTPUT)                                        # pushed home properly
    m.intake(A)
    assert m.state == "IDLE" and catalog.diff(twin, m.db) == {} and m.suspect == set()


# ---- suspect-pocket rules ----------------------------------------------------------------------------

def test_rule1_heights_are_compared_touch_to_touch():
    """T-0041 rule (a). A pocket whose real cards are thicker than nominal raises no alarm, because each touch
    is compared with the previous touch, not with count x 0.305 mm."""
    twin, m = filed(["a", "b", "c"])
    real = twin.touch
    def thick():                                                    # this pocket's cards are 20 % thick
        height = real()
        if twin.at == A:                                            # the trip height the service reads (_CC.touch_z) moves too
            twin.last_probe_z = round(twin.last_probe_z + 0.2 * height, 4)
        return height * 1.2
    twin.touch = thick
    m._set_height(A, 3 * T * 1.2)                                   # as if its first touch had already happened
    m.transfer(A, B); m.transfer(A, B)
    assert m.suspect == set()
    assert m.db.execute("SELECT COUNT(*) FROM service_pocket_height").fetchone()[0] >= 2   # kept across restarts


def test_rule2_double_on_a_transfer_is_caught_at_the_place_confirmed_at_the_source_and_repaired():
    twin, m = filed(["a", "b", "c"])
    twin.force_next("double")
    result = m.transfer(A, B)                                     # c and b go together
    assert result["delta"] == 1
    assert catalog.diff(twin, m.db) == {} and m.suspect == set()  # two touches agreed; the catalog was corrected
    causes = [r[0] for r in m.db.execute("SELECT cause FROM pocket_check_log ORDER BY seq")]
    assert causes == ["height_mismatch", "height_mismatch", "double_confirmed", "double_confirmed"]
    assert m.db.execute("SELECT kind, reason FROM move_log ORDER BY seq DESC LIMIT 1").fetchone() == ("correction", "double")


def test_rule2_one_high_but_the_source_disagrees_leaves_the_destination_suspect():
    twin, m = filed(["a", "b", "c"])
    twin.load(B, ["z"])                                           # a card the catalog does not know is already in B
    m.transfer(A, B)
    assert m.suspect == {B}                                       # A lost exactly one card, so A is trusted again
    twin2, m2 = filed(["a", "b", "c", "d"])
    twin2.load(B, ["z"])
    def also_lose_two(name):
        if name == "released":
            del twin2.pockets[A].stack[-2:]
    m2.hook = also_lose_two
    m2.transfer(A, B)
    assert m2.suspect == {A, B}                                   # neither story fits: both stay suspect


def test_rule2_without_the_place_check_spreading_the_reference_controller_agrees():
    """The same fault through simulation/twin/controller.py: it marks the destination; this machine repairs it."""
    from controller import Controller
    twin = Twin(params=P.Params(faults=P.FaultRates(), touch_noise_mm=0.0), layout=P.ENCLOSED_LAYOUT)
    twin.load(INPUT, ["c", "b", "a"])
    ref = Controller(twin)
    for _ in range(3):
        ref.intake(A)
    twin.force_next("double")
    ref.transfer(A, B)
    assert ref.suspect == {B} and set(catalog.diff(twin, ref.db)) == {A, B}


def test_rule3_source_low_marks_the_source_and_the_last_receiver():
    """ICD-05 3.6. A double the place check did not catch is found at the source's next touch."""
    twin, m = filed(["a", "b", "c", "d"])
    m.transfer(A, B)
    twin.pockets[B].stack.append(twin.pockets[A].stack.pop())     # one more card went across unseen
    with pytest.raises(Stop) as stop:
        m.transfer(A, C)
    assert stop.value.kind == "suspect" and m.suspect == {A, B}
    assert twin.printings()[A] == ["a", "b"]                      # nothing was picked from the doubtful pocket


def test_rule3_feed_pile_low_marks_where_its_last_card_went():
    twin, m = setup(["a", "b", "c", "d"])
    m.intake(A)
    twin.pockets[A].stack.append(twin.pockets[INPUT].stack.pop())
    m.intake(B)                                                   # the feed pile reads one low; intake carries on
    assert m.suspect == {A}


def test_rule4_a_suspect_pocket_is_not_picked_from_or_filed_onto():
    twin, m = filed(["a", "b"])
    m._mark(A, "user")
    for job in (lambda: m.transfer(A, B), lambda: m.transfer(B, A), lambda: m.intake(A), lambda: m.retrieve(1)):
        with pytest.raises(Stop) as stop:
            job()
        assert stop.value.kind in ("suspect", "empty")
    assert twin.printings() == {A: ["a", "b"]}


def test_rule5_a_forced_move_out_of_a_suspect_pocket_spreads_the_doubt():
    """T-0041 rule (c): the reference controller's test_a_card_from_a_suspect_pocket_makes_its_destination_suspect."""
    twin, m = filed(["a", "b"])
    m._mark(A, "user")
    m.transfer(A, B, force=True)
    assert m.suspect == {A, B}


def test_rule6_double_at_intake_is_sorted_out_on_the_spot():
    twin, m = setup(["a", "b", "c", "d"])
    m.intake(A)                                                   # d
    twin.force_next("double")
    m.intake(A, alt=B)                                            # c and b come up together; the camera sees b
    assert catalog.diff(twin, m.db) == {} and m.suspect == set()
    assert twin.printings() == {INPUT: ["a"], A: ["d", "b"], B: ["c"]}
    m.intake(A, alt=B)                                            # and the feed pile's next touch raises no alarm
    assert catalog.diff(twin, m.db) == {} and m.suspect == set()


def test_rule6_double_again_while_sorting_out_is_followed():
    twin, m = setup(["a", "b", "c", "d"])
    m.intake(A)
    twin.force_next("double")
    twin._forced.append("double")                                 # the pair sticks together a second time
    m.intake(A, alt=B)
    assert catalog.diff(twin, m.db) == {} and m.suspect == set()


def test_rule6_without_a_second_pocket_the_destination_stays_suspect():
    twin, m = setup(["a", "b", "c"])
    twin.force_next("double")
    m.intake(A)
    assert m.suspect == {A} and set(catalog.diff(twin, m.db)) == {A}


def reads_high(twin, m, *pockets, cards=1):
    """The next `cards` cards set down on each of `pockets` read a card too high, at both of their touches, with nothing wrong
    with the stack (T-0403). Touches with an empty cup read true."""
    real, left = m._read_touch, {p: 2 * cards for p in pockets}
    def read(pocket):
        measured = real(pocket)
        if twin.held and left.get(pocket):
            left[pocket] -= 1
            return measured + T
        return measured
    m._read_touch = read


def cards_known(m):
    return m.db.execute("SELECT COUNT(*) FROM card").fetchone()[0]


def test_rule6_one_card_that_only_read_high_at_intake_moves_and_is_not_catalogued_twice():
    twin, m = setup(["a", "b", "c", "d"])
    m.intake(A)                                                   # d
    reads_high(twin, m, A)
    result = m.intake(A, alt=B)                                   # c alone, and A reads two cards higher
    assert result["delta"] == 1 and twin.printings() == {INPUT: ["a", "b"], A: ["d"], B: ["c"]}
    assert catalog.diff(twin, m.db) == {} and m.suspect == set() and cards_known(m) == 2
    assert m.db.execute("SELECT kind, from_pocket, to_pocket, reason FROM move_log ORDER BY seq DESC LIMIT 1").fetchone() \
        == ("transfer", A, B, "resolve")
    m.intake(A, alt=B); m.intake(B, alt=A)                        # neither pocket raises an alarm later
    assert catalog.diff(twin, m.db) == {} and m.suspect == set() and cards_known(m) == 4


def test_rule6_one_card_that_reads_high_in_every_pocket_is_followed_and_then_doubted():
    twin, m = setup(["a", "b"])
    reads_high(twin, m, A, B)                                     # both the filing and the first sorting out
    m.intake(A, alt=B)
    assert twin.printings() == {INPUT: ["a"], A: ["b"]} and catalog.diff(twin, m.db) == {}
    assert m.suspect == set() and cards_known(m) == 1
    twin, m = setup(["a", "b"])
    reads_high(twin, m, A, B, cards=2)                            # every time, to RESOLVE_DEPTH: both stay in doubt
    m.intake(A, alt=B)
    assert m.suspect == {A, B} and cards_known(m) == 1 and catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("off", [T / 2, -2 * T / 3, 2 * T])
def test_rule6_a_first_pocket_that_reads_neither_one_nor_two_leaves_both_in_doubt(off):
    twin, m = setup(["a", "b", "c", "d", "e", "f"])
    for _ in range(3):
        m.intake(A)
    reads_high(twin, m, A)
    real = m._probe
    m._probe = lambda pocket: real(pocket) + (off if pocket == A else 0)
    m.intake(A, alt=B)
    assert m.suspect == {A, B} and m.state == "IDLE"
    m._probe = real
    m.reverify(A); m.reverify(B)
    assert catalog.diff(twin, m.db) == {} and m.suspect == set()
    assert cards_known(m) == 4 and catalog.lost_diff(twin, m.db) is None, "one card, one row: nothing was lost"


@pytest.mark.parametrize("first", ["filed on", "second"])
@pytest.mark.parametrize("copies", [1, 2])
@pytest.mark.parametrize("job", ["intake", "reverify"])
def test_rule6_when_nobody_knows_and_the_camera_saw_one_name_twice_no_card_is_made_up_and_none_stays_unknown(job, copies, first):
    """T-0492: the height says neither one card nor two, and the camera read what may be the same card again. One row moves on. If
    there were two copies after all, the check of the pockets finds the other one; a second row for a card that is not
    there would end in `missing`, as a card the machine lost. In either order of the checks."""
    cards = ["a", "c", "c"] if copies == 2 else ["a", "x", "c"]
    twin, m = setup(cards) if job == "intake" else filed(["x", *cards])
    if job == "reverify":
        m._mark(A, "user")
    one, two = (A, B) if job == "intake" else (S1, S2)
    twin.force_next("double") if copies == 2 else reads_high(twin, m, one)
    real = m._probe
    m._probe = lambda pocket: real(pocket) + ((T / 2 if copies == 1 else -T / 2) if pocket == one and m.resolve_base is not None else 0)
    if job == "intake":
        m.intake(A, alt=B)
    else:
        with pytest.raises(Stop):
            m.reverify(A, hold=one, spare=two)
    assert {one, two} <= m.suspect
    m._probe = real
    order = [one, two] if first == "filed on" else [two, one]
    for pocket in ([A] if job == "reverify" else []) + order:
        m.reverify(pocket, hold=C, spare=LOW)
    assert catalog.diff(twin, m.db) == {} and m.suspect == set()
    assert twin.lost == [] and catalog.missing_printings(m.db) == []
    assert cards_known(m) == (copies if job == "intake" else 4)


def test_rule6_two_copies_of_one_card_that_came_together_are_two_cards():
    """The camera sees the same card twice, and the height says two."""
    twin, m = setup(["a", "b", "b", "d"])
    m.intake(A)
    twin.force_next("double")
    m.intake(A, alt=B)
    assert twin.printings() == {INPUT: ["a"], A: ["d", "b"], B: ["b"]}
    assert catalog.diff(twin, m.db) == {} and m.suspect == set() and cards_known(m) == 3


def test_rule6_the_camera_must_agree_with_the_height():
    twin, m = setup(["a", "b", "c", "d"])                         # one card by height, two different cards by the camera
    m.intake(A)
    reads_high(twin, m, A)
    m.hook = lambda name: twin.held.__setitem__(0, twin.held[0].__class__(**{**vars(twin.held[0]), "printing": "x"})) \
        if name == "at_station" and m.resolve_base is not None else None
    m.intake(A, alt=B)
    assert m.suspect == {A, B}
    twin, m = setup(["a", "b", "c", "d"])                         # one card seen twice, in a pocket 0.13 mm short of proving a second:
    m.intake(A)                                                   # what a height kept too low before the filing looks like
    reads_high(twin, m, A)
    real = m._probe
    m._probe = lambda pocket: real(pocket) + (T - 0.13 if pocket == A else 0)
    m.intake(A, alt=B)
    assert m.suspect == {A, B}


def test_rule6_two_that_stay_apart_are_not_chased_when_the_second_place_reads_high_too():
    """c and b came together; c alone goes to B, which reads one high for no reason. b is still in A, so its row stays there."""
    twin, m = setup(["a", "b", "c", "d"])
    m.intake(A)
    twin.force_next("double")
    reads_high(twin, m, B)
    m.intake(A, alt=B)
    assert twin.printings() == {INPUT: ["a"], A: ["d", "b"], B: ["c"]}
    assert catalog.diff(twin, m.db) == {} and m.suspect == {A, B}


def test_rule6_one_card_the_camera_cannot_read_again_takes_its_row_to_the_reject_tray():
    twin, m = setup(["a", "b"])
    reads_high(twin, m, A)
    real = twin.visible_printing
    m.twin.visible_printing = lambda: None if m.resolve_base is not None else real()
    m.intake(A, alt=B)
    assert twin.printings() == {INPUT: ["a"], REJECT: ["b"]} and catalog.diff(twin, m.db) == {}
    assert cards_known(m) == 1 and m.suspect == {A}


def test_a_motion_error_in_the_touch_that_counts_the_cards_still_counts_them():
    for double in (False, True):
        twin, m = setup(["a", "b", "c", "d"])
        m.intake(A)
        twin.force_next("double") if double else reads_high(twin, m, A)
        real, done = m._probe, []
        def probe(pocket):
            if not done:
                done.append(pocket)
                raise MotionError("E_HEAD_DOWN")
            return real(pocket)
        m._probe = probe
        m.intake(A, alt=B)
        assert done == [A] and ("RECOVER", "card_at_destination", "IDLE") in m.trace
        assert catalog.diff(twin, m.db) == {} and m.suspect == set() and cards_known(m) == (3 if double else 2)


@pytest.mark.parametrize("double", [False, True])
@pytest.mark.parametrize("job", ["intake", "reverify"])
@pytest.mark.parametrize("point", ["picked", "photographed", "set down", "touched", "written"])
def test_a_power_cut_while_a_high_reading_is_sorted_out_is_never_silently_wrong(point, job, double):
    """T-0403: before and after the touch that counts the cards, and after the catalog was written but the doubt not lifted."""
    twin, m = setup(["a", "b", "c", "d"]) if job == "intake" else filed(["a", "b", "c", "d"])
    if job == "intake":
        m.intake(A)
        first, second = A, B
    else:
        m._mark(A, "user")
        first, second = S2, S1                                    # the hold on A's own level (T-0447)
    twin.force_next("double") if double else reads_high(twin, m, first)
    def cut(*args, **kwargs):
        cut_power(twin)
        raise PowerCut
    if point in ("picked", "photographed"):
        name = {"picked": "carrying"}.get(point, point)
        m.hook = lambda at: cut() if at == name and m.resolve_base is not None else None
    elif point == "set down":
        real = m._probe
        m._probe = lambda pocket: cut() if m.resolve_base is not None else real(pocket)
    elif point == "touched":
        m._one_or_two = cut
    else:
        m._verify = cut
    with pytest.raises(PowerCut):
        m.intake(A, alt=B) if job == "intake" else m.reverify(A)
    m2 = Machine(twin, m.db)
    if m2.state == "JAMMED":
        at = m2._inflight()["at_pocket"]
        twin.clear_jam(at, "top")
        m2.jam_cleared("top")
    elif m2.state == "LOOSE":                                     # it fell between pockets: nothing is catalogued for it
        m2.loose_resolved()
    assert m2.state == "IDLE"
    assert set(catalog.diff(twin, m2.db)) <= m2.suspect and first in m2.suspect
    for p in sorted(m2.suspect):
        m2.reverify(p, hold=C, spare=LOW)
    assert catalog.diff(twin, m2.db) == {} and m2.suspect == set()
    assert set(catalog.missing_printings(m2.db)) <= {c.printing for c in twin.lost}, "a card that never existed is not missing (T-0492)"


# ---- re-verify ---------------------------------------------------------------------------------------

def test_reverify_corrects_a_pocket_and_clears_it():
    twin, m = filed(["a", "b", "c"])
    m.transfer(A, B)
    twin.pockets[B].stack.append(twin.pockets[A].stack.pop())     # b followed c across, unseen
    with pytest.raises(Stop):
        m.transfer(A, C)
    assert m.suspect == {A, B} and set(catalog.diff(twin, m.db)) == {A, B}
    assert m.reverify(B) == 2 and m.reverify(A) == 1
    assert m.suspect == set() and catalog.diff(twin, m.db) == {}
    assert twin.printings() == {A: ["a"], B: ["c", "b"]}          # restored through the scratch pocket, same order
    kinds = [r[0] for r in m.db.execute("SELECT kind FROM move_log WHERE reason IN ('reverify', 'found', 'missing')")]
    assert "correction" in kinds
    assert catalog.replay(m.db)                                   # the log still replays


def test_reverify_finds_strays_and_reports_missing_cards():
    twin, m = filed(["a", "b", "c"])
    stray = twin.pockets[A].stack.pop(1)                          # "b" vanished from the middle (taken by hand)
    twin.load(A, ["z"])                                           # and a card nobody catalogued is on top
    m._mark(A, "user")
    m.reverify(A)
    assert catalog.diff(twin, m.db) == {} and m.suspect == set()
    gone = m.db.execute("SELECT card_id FROM move_log WHERE reason = 'missing'").fetchall()
    assert len(gone) == 1 and m._missing("b") == gone[0][0]
    twin.load(INPUT, ["b"])                                       # the person finds it and feeds it back in
    m.tray_opened(INPUT); m.tray_closed(INPUT)
    assert m.intake(B)["card_id"] == gone[0][0]                   # same card, not a new one


def test_reverify_by_relocation_leaves_the_cards_in_the_new_pocket():
    twin, m = filed(["a", "b", "c"])
    m._mark(A, "user")
    m.reverify(A, hold=B, restore=False)
    assert twin.printings() == {B: ["c", "b", "a"]} and catalog.diff(twin, m.db) == {} and m.suspect == set()


def test_reverify_survives_a_double_pick_of_its_own():
    twin, m = filed(["a", "b", "c", "d"])
    m._mark(A, "user")
    twin.force_next("double")
    assert m.reverify(A) == 4
    assert catalog.diff(twin, m.db) == {} and m.suspect == set()


def test_a_reverify_does_not_take_a_card_from_its_own_hold():
    """T-0451, found by the soak: `b` and `a` come up together, `b` is read `a`, `b` and takes `a`'s row, and `a` is read next. The hold,
    a storage pocket and in doubt for the double, has that row already: taking it from there left the catalog one card short,
    and one card behind in a trusted hold."""
    twin, m = setup(["a", "b"])
    scripted(twin, [["b", "a"], ["a"]])
    m.intake(A), m.intake(A)
    assert twin.printings()[A] == ["b", "a"]
    m._mark(A, "user")
    twin.force_next("double")
    scripted(twin, [["a", "b"], ["a"]])
    assert m.reverify(A, hold=B, spare=C) == 2
    assert m.suspect == set() and {p: len(s) for p, s in catalog.replay(m.db).items() if s} == {p: len(s) for p, s in twin.printings().items()}


def test_a_reverify_finds_a_card_the_catalog_has_in_a_doubted_scratch_pocket():
    """T-0451, found by the soak: a card put back from scratch brings the next one along, so the catalog has that one in scratch still.
    Both pockets are in doubt, and the check of the storage pocket comes first: it is that card, not a new one."""
    twin, m = filed(["a", "b"])
    card = m._top(A)
    with m.db:
        m._move(card, "transfer", A, S1, "dig")
    catalog.rebuild_placement(m.db)
    m._mark(A, "user"), m._mark(S1, "user")
    assert m.reverify(A, hold=B, spare=C) == 2
    assert catalog.diff(twin, m.db) == {} and cards_known(m) == 2 and not m.db.execute("SELECT 1 FROM missing").fetchone()


def test_reverify_of_one_card_that_only_read_high_finds_one_card():
    twin, m = filed(["a", "b", "c", "d"])
    m._mark(A, "user")
    reads_high(twin, m, S2)                                       # its hold (T-0447)
    assert m.reverify(A) == 4                                     # not 5
    assert sorted(twin.printings()[A]) == ["a", "b", "c", "d"] and catalog.diff(twin, m.db) == {}
    assert m.suspect == set() and cards_known(m) == 4 and not m.db.execute("SELECT 1 FROM missing").fetchone()


# ---- jams --------------------------------------------------------------------------------------------

def test_jam_waits_for_a_person_then_logs_the_move():
    twin, m = filed(["a", "b"])
    twin.force_next("jam")
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)
    assert stop.value.kind == "jam" and m.state == "JAMMED" and m.suspect == {B}
    assert catalog.believed_printings(m.db) == {A: ["a", "b"]}    # not logged yet
    with pytest.raises(Stop):
        m.transfer(A, C)                                          # nothing else runs meanwhile
    m2 = Machine(twin, m.db)                                      # the wait survives a restart
    assert m2.state == "JAMMED"
    twin.clear_jam(B, "top")
    m2.jam_cleared("top")
    assert m2.state == "IDLE" and m2.suspect == set() and catalog.diff(twin, m2.db) == {}


def test_jam_cleared_by_taking_the_card_out():
    twin, m = filed(["a", "b"])
    twin.force_next("jam")
    with pytest.raises(Stop):
        m.transfer(A, B)
    twin.clear_jam(B, "out")
    m.jam_cleared("out")
    assert m.suspect == set() and catalog.diff(twin, m.db) == {}
    assert m.db.execute("SELECT reason FROM move_log ORDER BY seq DESC LIMIT 1").fetchone()[0] == "removed_by_hand"


def test_jam_cleared_wrongly_leaves_the_pocket_suspect():
    twin, m = filed(["a", "b"])
    twin.force_next("jam")
    with pytest.raises(Stop):
        m.transfer(A, B)
    twin.clear_jam(B, "out")
    m.jam_cleared("top")                                          # the person said "pushed in" but took it away
    assert m.state == "IDLE" and B in m.suspect


def test_double_pick_that_then_jams_marks_the_source_as_well():
    """Found by the soak: two cards lodge together, the person pushes both in, and the source is one card short."""
    twin, m = filed(["a", "b", "c"])
    twin.force_next("double"); twin.force_next("jam")
    with pytest.raises(Stop):
        m.transfer(A, B)
    twin.clear_jam(B, "top")
    m.jam_cleared("top")
    assert m.suspect == {A, B} and set(catalog.diff(twin, m.db)) == {A, B}
    m.reverify(B); m.reverify(A)
    assert m.suspect == set() and catalog.diff(twin, m.db) == {}


def test_jam_found_at_a_source_marks_it_and_moves_nothing():
    twin, m = filed(["a", "b"])
    twin.pockets[A].lodged.append(twin.pockets[A].stack.pop())
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)
    assert stop.value.kind == "jam_at_source" and m.suspect == {A} and m.state == "IDLE"


# ---- power loss, faults, restarts ----------------------------------------------------------------------

@pytest.mark.parametrize("point", ["gripped", "lifted", "carrying", "over_dst", "at_dst_down", "released"])
@pytest.mark.parametrize("where", ["here", "corridor"])
def test_power_loss_at_any_point_ends_consistent_after_the_prompts(point, where):
    twin, m = filed(["a", "b", "c"])
    cut_at(m, twin, point, where)
    with pytest.raises(PowerCut):
        m.transfer(A, B)
    m2 = Machine(twin, m.db)                                      # power returns: the service starts and finds the journal
    assert m2.state in ("IDLE", "JAMMED", "LOOSE")
    if m2.state == "JAMMED":
        pocket = m2._inflight()["at_pocket"]
        twin.clear_jam(pocket, "top")
        m2.jam_cleared("top")
    elif m2.state == "LOOSE":
        assert len(twin.lost) == 1
        m2.loose_resolved()
    assert m2.state == "IDLE" and m2._inflight() is None
    assert catalog.diff(twin, m2.db) == {} and m2.suspect == set()
    assert twin.count() == 3
    m2.transfer(A, C)                                             # and the machine works again
    assert catalog.diff(twin, m2.db) == {} and m2.suspect == set()


def test_power_loss_during_intake_before_the_photo_logs_nothing():
    twin, m = setup(["a", "b"])
    cut_at(m, twin, "carrying", "corridor")
    with pytest.raises(PowerCut):
        m.intake(A)
    m2 = Machine(twin, m.db)
    assert m2.state == "LOOSE" and m2.db.execute("SELECT COUNT(*) FROM move_log").fetchone()[0] == 0
    m2.loose_resolved()
    m2.intake(A)
    assert catalog.diff(twin, m2.db) == {}


def test_power_loss_during_a_double_at_intake_leaves_the_feed_tray_unmarked():
    """Two cards came off the feed pile and fell between pockets: recovery reads the pile two cards low. The pile has no
    catalog, so there is nothing to doubt and nothing would clear the mark: the feed tray is not marked (T-0174)."""
    twin, m = setup(["a", "b", "c"])
    twin.force_next("double")
    cut_at(m, twin, "carrying", "corridor")
    with pytest.raises(PowerCut):
        m.intake(A)
    m2 = Machine(twin, m.db)
    assert m2.state == "LOOSE" and INPUT not in m2.suspect
    m2.loose_resolved()
    assert m2.suspect == set()


def test_power_loss_after_the_photo_with_the_card_set_down_keeps_the_identification():
    twin, m = setup(["a", "b"])
    cut_at(m, twin, "released")
    with pytest.raises(PowerCut):
        m.intake(A)
    m2 = Machine(twin, m.db)
    assert m2.state == "IDLE" and catalog.believed_printings(m2.db) == {A: ["b"]}
    assert catalog.diff(twin, m2.db) == {}


def test_a_card_dropped_in_transit_is_noticed_before_the_place():
    twin, m = filed(["a", "b"])
    def drop(name):
        if name == "carrying":
            twin.lost.extend(twin.held); twin.held = []
    m.hook = drop
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)
    assert stop.value.kind == "loose" and m.state == "LOOSE"
    assert catalog.diff(twin, m.db) == {}                         # the catalog already says the card left A
    assert m.db.execute("SELECT reason FROM move_log ORDER BY seq DESC LIMIT 1").fetchone()[0] == "dropped"
    m2 = Machine(twin, m.db)                                      # the prompt survives a restart
    assert m2.state == "LOOSE"
    m2.loose_resolved()
    assert m2.state == "IDLE" and m2.suspect == set()


def test_a_card_dropped_on_the_way_to_the_photo_is_noticed_at_the_station():
    twin, m = setup(["a", "b"])
    def drop(name):
        if name == "carrying":
            twin.lost.extend(twin.held); twin.held = []
    m.hook = drop
    with pytest.raises(Stop) as stop:
        m.intake(A)
    assert stop.value.kind == "loose" and m.db.execute("SELECT COUNT(*) FROM move_log").fetchone()[0] == 0


def test_a_card_the_camera_cannot_identify_goes_to_the_reject_tray():
    twin, m = setup(["a", "b"])
    twin.visible_printing = lambda: None                          # ICD-06 returns no match
    result = m.intake(A)
    assert result["dst"] == REJECT and twin.printings()[REJECT] == ["b"]
    assert m.db.execute("SELECT COUNT(*) FROM review_queue").fetchone()[0] == 1
    assert m.db.execute("SELECT reason FROM move_log").fetchone()[0] == "reject"


# ---- ICD-06's three outcomes (T-0085) ---------------------------------------------------------------------------

def icd06(twin, outcome="name_only", others=("x",), best=None):
    """The station's ICD-06 call in place of the twin's oracle: the card's true printing in the candidate list
    (TH-R2b: "the true printing is in the list every time"), `best` as the best guess if given."""
    real = twin.visible_printing
    def read():
        seen = real()
        if seen is None:
            return {"outcome": "none", "id": None, "confidence": 0.1, "candidates": []}
        guess = best or seen
        ids = [guess] + [p for p in (seen, *others) if p != guess]
        return {"outcome": outcome, "id": guess if outcome != "none" else None, "confidence": 0.6,
                "candidates": [{"id": i} for i in ids]}                  # ICD-06 says objects; bare ids work too
    twin.visible_printing = read


def identity(m, card_id):
    return m.db.execute("SELECT scryfall_id, outcome, ident_seq FROM card_identity WHERE card_id = ?", (card_id,)).fetchone()


def test_a_name_only_card_is_filed_and_listed_for_review_with_its_candidates():
    twin, m = setup(["a", "b"])
    icd06(twin, others=("b-promo", "b-list"))
    result = m.intake(A)
    assert result["dst"] == A and twin.printings() == {INPUT: ["a"], A: ["b"]}        # filed, never rejected
    card_id = result["card_id"]
    printing, outcome, seq = identity(m, card_id)
    assert (printing, outcome) == ("b", "name_only")
    assert [r[0] for r in m.db.execute("SELECT scryfall_id FROM ident_candidate WHERE ident_seq = ? ORDER BY rank",
                                       (seq,))] == ["b", "b-promo", "b-list"]
    assert m.db.execute("SELECT card_id, pocket_id, outcome FROM review_queue").fetchall() == [(card_id, A, "name_only")]
    assert m.db.execute("SELECT reason FROM move_log").fetchone()[0] == "file"
    with m.db:                                                    # the person picks the printing in the app
        m.db.execute("INSERT INTO ident_log (ts, card_id, scryfall_id, source) VALUES ('t', ?, 'b-promo', 'user')", (card_id,))
    assert identity(m, card_id)[:2] == ("b-promo", "exact")
    assert m.db.execute("SELECT COUNT(*) FROM review_queue").fetchone()[0] == 0


def test_an_icd06_none_still_goes_to_the_reject_tray_and_exact_is_final():
    twin, m = setup(["a", "b"])
    icd06(twin, outcome="none")
    assert m.intake(A)["dst"] == REJECT and twin.printings()[REJECT] == ["b"]
    assert m.db.execute("SELECT outcome FROM review_queue").fetchall() == [("none",)]
    icd06_exact = types.SimpleNamespace(outcome="exact", card_id="a", confidence=0.9, candidates=["a"])   # recog.Result's shape
    twin.visible_printing = lambda: icd06_exact
    card_id = m.intake(A)["card_id"]
    assert identity(m, card_id)[:2] == ("a", "exact") and twin.printings()[A] == ["a"]
    assert m.db.execute("SELECT COUNT(*) FROM ident_candidate").fetchone()[0] == 0


def test_a_power_cut_after_a_name_only_photo_keeps_the_candidates():
    twin, m = setup(["a", "b"])
    icd06(twin)
    cut_at(m, twin, "released")
    with pytest.raises(PowerCut):
        m.intake(A)
    assert m._inflight()["candidates"] == '["b", "x"]'
    m2 = Machine(twin, m.db)
    assert m2.state == "IDLE" and catalog.diff(twin, m2.db) == {}
    assert m2.db.execute("SELECT outcome FROM review_queue").fetchall() == [("name_only",)]


def reasons(m):
    return [x for (x,) in m.db.execute("SELECT reason FROM ident_log ORDER BY seq")]


def read_as(twin, **said):
    """The station answers with ICD-06's record of each card, its `reason` naming the card."""
    real = twin.visible_printing
    twin.visible_printing = lambda: (lambda p: {"outcome": "exact", "id": p, "confidence": 0.9, "candidates": [p], "reason": f"saw {p}", **said})(real())


def test_the_reason_of_a_reading_outlives_a_power_cut():
    """T-0383: it is journalled with the photo, for a card that is filed and for one that goes to the reject tray."""
    for said in ({}, {"outcome": "none", "id": None}):
        twin, m = setup(["a", "b"])
        read_as(twin, **said)
        cut_at(m, twin, "released")
        with pytest.raises(PowerCut):
            m.intake(A)
        m2 = Machine(twin, m.db)
        assert m2.state == "IDLE" and reasons(m2) == ["saw b"] and m2._inflight() is None


def test_the_readings_of_a_reverify_keep_their_reasons_to_its_floor():
    """A stray found is logged at once; a `name_only` card is settled at the floor, by a reading kept until then (T-0306) with its reason."""
    twin, m = filed(["a"])
    a = m.db.execute("SELECT card_id FROM card_identity").fetchone()[0]
    with m.db:
        m._ident(a, "a2", 0.5, '["a2", "a"]', "7 printings look alike")
    twin.load(A, ["stray"])                                       # on top of it, by a hand
    m._mark(A, "user")
    read_as(twin)
    assert m.reverify(A) == 2
    assert sorted(filter(None, reasons(m))) == ["7 printings look alike", "saw a", "saw stray"] and identity(m, a)[:2] == ("a", "exact")


def test_a_catalog_from_before_t0383_gains_the_places_for_a_reason():
    twin, m = filed(["a", "b"])
    places = (("ident_log", "reason"), ("service_inflight", "read_reason"), ("service_reverify_read", "read_reason"))
    for table, column in places:
        m.db.execute(f"ALTER TABLE {table} DROP COLUMN {column}")
    m.db.commit()
    before = m.db.execute("SELECT * FROM ident_log").fetchall()
    m2 = Machine(twin, m.db)
    assert all(column in [r[1] for r in m2.db.execute(f"PRAGMA table_info({table})")] for table, column in places)
    assert m2.db.execute("SELECT * FROM ident_log").fetchall() == [(*row, None) for row in before]
    feed_again(twin, m2, ["c"])
    read_as(twin)
    m2.intake(A)
    assert reasons(m2) == [None, None, "saw c"] and catalog.diff(twin, m2.db) == {}


def test_a_name_only_reading_matches_a_catalogued_card_by_any_candidate_and_never_downgrades_it():
    """Re-verify reads `b` as name_only with a wrong best guess: the catalog's `b` is among the candidates, so it is
    that card, its identity stays exact, and nothing is filed as found (ICD-05 3.4)."""
    twin, m = filed(["a", "b"])
    b = m.db.execute("SELECT card_id FROM card_identity WHERE scryfall_id = 'b'").fetchone()[0]
    seq = identity(m, b)[2]
    m._mark(A, "user")
    icd06(twin, best="b-promo")
    assert m.reverify(A) == 2
    assert identity(m, b) == ("b", "exact", seq) and catalog.diff(twin, m.db) == {}
    assert m.db.execute("SELECT COUNT(*) FROM card").fetchone()[0] == 2 and m.suspect == set()


def test_a_lost_card_read_as_name_only_is_found_and_keeps_its_identity():
    twin, m = filed(["a"])
    a = m.db.execute("SELECT card_id FROM card_identity").fetchone()[0]
    with m.db:                                                    # the machine lost it; a person puts it on the feed pile
        m._move(a, "correction", A, None, "dropped")
    catalog.rebuild_placement(m.db)
    twin.load(INPUT, [twin.pockets[A].stack.pop().printing])
    icd06(twin, best="a-promo")
    assert m.intake(B)["card_id"] == a
    assert identity(m, a)[:2] == ("a", "exact") and catalog.diff(twin, m.db) == {}


# ---- an exact reading against a catalogued name_only card (T-0193) ----------------------------------------------

def name_only_b(best="b-promo"):
    """`b` filed into A as name_only with a wrong best guess (`b-promo`), its true printing among the candidates."""
    twin, m = setup(["b"])
    real = twin.visible_printing
    icd06(twin, best=best)
    card = m.intake(A)["card_id"]
    twin.visible_printing = real                                  # from here the station reads exact
    return twin, m, card


def test_an_exact_reading_among_a_name_only_cards_candidates_is_that_card_and_settles_it():
    """The review's probe (T-0193): true `b` filed name_only with best guess `b-promo`; a re-verify reads exact `b`.
    Before the fix card 1 was marked missing and a card 2 created. Now it is card 1, and the exact reading settles its
    printing (a vision row, printing_sure 1), so it leaves the review queue (judgment call, finding T-0193)."""
    twin, m, card = name_only_b()
    assert identity(m, card)[:2] == ("b-promo", "name_only")
    m._mark(A, "user")
    assert m.reverify(A) == 1
    assert m.db.execute("SELECT COUNT(*) FROM card").fetchone()[0] == 1
    assert m.db.execute("SELECT COUNT(*) FROM missing").fetchone()[0] == 0
    assert identity(m, card)[:2] == ("b", "exact") and catalog.diff(twin, m.db) == {}
    assert m.db.execute("SELECT COUNT(*) FROM review_queue").fetchone()[0] == 0
    assert m.db.execute("SELECT source FROM ident_log WHERE card_id = ? ORDER BY seq DESC", (card,)).fetchone()[0] == "vision"


def test_a_returned_name_only_card_read_exact_closes_its_checkout():
    """The checkout half of the probe: a name_only card checked out and fed back reads exact `b`; it is a return of
    that card (the checkout closes), not a new card."""
    twin, m, card = name_only_b()
    m.retrieve(card)
    assert twin.printings()[m.output] == ["b"]
    with m.db:
        m._move(card, "checkout", m.output, None, "taken")
    catalog.rebuild_placement(m.db)
    twin.load(INPUT, [twin.pockets[m.output].stack.pop().printing])
    assert m.intake(B)["card_id"] == card
    assert m.db.execute("SELECT COUNT(*) FROM checkout").fetchone()[0] == 0
    assert m.db.execute("SELECT reason FROM move_log ORDER BY seq DESC").fetchone()[0] == "return"
    assert identity(m, card)[:2] == ("b", "exact") and catalog.diff(twin, m.db) == {}


def test_an_exact_reading_prefers_an_exact_card_over_a_name_only_card_whose_best_guess_it_is():
    """Two lost cards could be `b`: a name_only card whose best guess is `b` (the older missing card) and an exact `b`.
    Both score 0. An exact `b` comes in: it is the exact card, and the name_only card stays as it was (T-0241). Before
    T-0193 and on T-0193's code alike the older missing card won the tie and was settled as `b`."""
    twin, m, nb = name_only_b(best="b")
    assert identity(m, nb)[:2] == ("b", "name_only")
    twin.load(INPUT, ["b"])
    eb = m.intake(A)["card_id"]
    assert identity(m, eb)[:2] == ("b", "exact")
    with m.db:
        m._move(nb, "correction", A, None, "dropped")             # the name_only card first: it is the older missing card
        m._move(eb, "correction", A, None, "dropped")
    catalog.rebuild_placement(m.db)
    twin.load(INPUT, [twin.pockets[A].stack.pop().printing])
    assert m.intake(B)["card_id"] == eb
    assert identity(m, nb)[:2] == ("b", "name_only")


# ---- an exact reading ties between an exact card and a name_only card with a wrong best guess (T-0241) ----------

def tie(card2_out: bool):
    """The review's case (R-20261210-1827-synth): card 1 is truly `b`, filed name_only with best guess `b-promo`; card 2
    is an exact `b-promo`. Card 1 is missing (the older); card 2 is missing too, or an open checkout."""
    twin, m, c1 = name_only_b()
    twin.load(INPUT, ["b-promo"])
    c2 = m.intake(B)["card_id"]
    assert identity(m, c2)[:2] == ("b-promo", "exact")
    with m.db:
        m._move(c1, "correction", A, None, "dropped")
        m._move(c2, "checkout" if card2_out else "correction", B, None, "taken" if card2_out else "dropped")
    catalog.rebuild_placement(m.db)
    physical = {"b": twin.pockets[A].stack.pop().printing, "b-promo": twin.pockets[B].stack.pop().printing}
    return twin, m, c1, c2, physical


@pytest.mark.parametrize("card2_out", [False, True], ids=["card2-missing", "card2-checked-out"])
def test_an_exact_reading_goes_to_the_exact_card_of_that_printing_before_a_name_only_card(card2_out):
    """Feeding the physical `b-promo` (read exact) is card 2, not card 1 settled as `b-promo` for good; feeding `b` then
    is card 1, settled as `b`. Two cards, nothing missing, no checkout open, both identities right (T-0241)."""
    twin, m, c1, c2, physical = tie(card2_out)
    twin.load(INPUT, [physical["b-promo"]])
    assert m.intake(C)["card_id"] == c2
    assert m.db.execute("SELECT reason FROM move_log ORDER BY seq DESC").fetchone()[0] == ("return" if card2_out else "found")
    assert identity(m, c1)[:2] == ("b-promo", "name_only")        # untouched: still in the review queue
    twin.load(INPUT, [physical["b"]])
    assert m.intake(C)["card_id"] == c1
    assert identity(m, c1)[:2] == ("b", "exact") and identity(m, c2)[:2] == ("b-promo", "exact")
    assert m.db.execute("SELECT COUNT(*) FROM card").fetchone()[0] == 2
    assert m.db.execute("SELECT COUNT(*) FROM missing").fetchone()[0] == 0
    assert m.db.execute("SELECT COUNT(*) FROM checkout").fetchone()[0] == 0
    assert catalog.diff(twin, m.db) == {}


def test_a_reverify_reading_goes_to_a_lost_exact_card_before_a_name_only_card_in_the_pocket():
    """Re-verify, same tie: card 1 (truly `b`, name_only `b-promo`) is believed in A, where the lost exact `b-promo`
    (card 2) has really ended up on top of it. Reading exact `b-promo` out of A is card 2 (found), and the next
    reading, exact `b`, settles card 1 as `b` (T-0241). Before, card 1 was settled as `b-promo` and `b` became a
    third card, card 2 staying missing."""
    twin, m, c1 = name_only_b()
    twin.load(INPUT, ["b-promo"])
    c2 = m.intake(B)["card_id"]
    with m.db:
        m._move(c2, "correction", B, None, "dropped")
    catalog.rebuild_placement(m.db)
    twin.pockets[A].stack.append(twin.pockets[B].stack.pop())    # where the lost card really went
    m._mark(A, "user")
    assert m.reverify(A) == 2
    assert identity(m, c1)[:2] == ("b", "exact") and identity(m, c2)[:2] == ("b-promo", "exact")
    assert m.db.execute("SELECT COUNT(*) FROM card").fetchone()[0] == 2
    assert m.db.execute("SELECT COUNT(*) FROM missing").fetchone()[0] == 0
    assert catalog.diff(twin, m.db) == {}


def scripted(twin, answers):
    """The station answers from `answers` in order (each a list of printings, best first: one is `exact`, two or more
    `name_only`, none of them `none`), keeping the twin's own view as `last_seen` for `record_creation`. Then the oracle again, exact."""
    real = twin.oracle = getattr(twin, "oracle", twin.visible_printing)   # scripted twice: still the twin's own view
    queue = list(answers)
    def read():
        seen = twin.last_seen = real()
        ids = queue.pop(0) if queue else [seen]
        if not ids:
            return {"outcome": "none", "id": None, "candidates": []}
        return {"outcome": "exact" if len(ids) == 1 else "name_only", "id": ids[0],
                "confidence": 0.9 if len(ids) == 1 else 0.5, "candidates": ids}
    twin.visible_printing = read


def pair_in_one_pocket():
    """T-0280's case, in pocket A: card 2, an exact `a`, at the bottom; card 1 on top of it, truly `b`, filed `name_only`
    with the right best guess (`b`, then `a`: `a` is `b`'s other printing, as `partner` makes them in the soak)."""
    twin, m = setup(["b", "a"])                                   # the feed's top card is `a`
    record_creation(twin, m)
    scripted(twin, [["a"], ["b", "a"]])
    c2 = m.intake(A)["card_id"]
    c1 = m.intake(A)["card_id"]
    assert identity(m, c2)[:2] == ("a", "exact") and identity(m, c1)[:2] == ("b", "name_only")
    assert m.created_as == {c2: "a", c1: "b"} and twin.printings()[A] == ["a", "b"]
    return twin, m, c1, c2


def test_a_reverify_matches_the_pockets_readings_to_its_cards_as_a_whole():
    """A re-verify of A reads card 1 (`b`) first as `name_only` with the wrong best guess, `a`, `b`: one by one that
    reading takes card 2 (score 0 against card 1's 1), and the exact `a` read next finds no exact `a` left in the pocket
    and settles card 1 as `a`, for good and wrongly. Matched as a whole at the floor, the exact `a` is card 2 and the
    `name_only` reading card 1, which stays `name_only` with its right best guess (T-0280)."""
    twin, m, c1, c2 = pair_in_one_pocket()
    m._mark(A, "user")
    scripted(twin, [["a", "b"], ["a"]])
    assert m.reverify(A) == 2
    assert wrong_settles(m) == 0
    assert identity(m, c2)[:2] == ("a", "exact") and identity(m, c1)[:2] == ("b", "name_only")
    assert catalog.diff(twin, m.db) == {} and option_diff(twin, m.db) == {}
    assert m.db.execute("SELECT COUNT(*) FROM card").fetchone()[0] == 2
    assert m.db.execute("SELECT COUNT(*) FROM missing").fetchone()[0] == 0 and m.suspect == set()


def partners(intake_answers):
    """Two `name_only` cards of one name filed into A from a feed of `b` then `a` (card 2 at the bottom, truly `b`; card
    1 on top, truly `a`), each answered by `intake_answers` in turn."""
    twin, m = setup(["a", "b"])                                   # `b` is filed first
    record_creation(twin, m)
    scripted(twin, intake_answers)
    c2 = m.intake(A)["card_id"]
    c1 = m.intake(A)["card_id"]
    assert m.created_as == {c2: "b", c1: "a"} and twin.printings()[A] == ["b", "a"]
    m._mark(A, "user")
    return twin, m, c1, c2


def test_two_name_only_partners_settle_nothing_when_the_stacks_order_and_the_ranks_disagree():
    """Two `name_only` cards of one name in A, each filed with the other's printing as best guess: card 1 truly `a` with
    `b` first, on top; card 2 truly `b` with `a` first. A re-verify reads `a` exact, then `b` as `name_only` (right).
    The stack says the exact `a` is card 1 (the top), the ranks say card 2. T-0280 let the stack win and settled card 1
    as `a`, rightly here; but the same readings come from the two filed rightly with their places swapped (the next
    test), where the stack is the one that is wrong. Nothing tells the two apart, so nothing settles (T-0291): the
    placement still follows the stack, and both cards stay in the review queue, right by their candidates."""
    twin, m, c1, c2 = partners([["a", "b"], ["b", "a"]])
    scripted(twin, [["a"], ["b", "a"]])                          # top first: `a` exact, then `b` name_only
    assert m.reverify(A) == 2
    assert settles(m) == 0 and wrong_settles(m) == 0
    assert identity(m, c1)[:2] == ("b", "name_only") and identity(m, c2)[:2] == ("a", "name_only")
    assert catalog.replay(m.db)[A] == [c2, c1] and option_diff(twin, m.db) == {}


def test_two_name_only_cards_filed_rightly_with_their_places_swapped_settle_nothing():
    """The other side of the test before (T-0291): card 2 truly `b` filed `b` first, card 1 truly `a` filed `a` first,
    and the pocket really holds them the other way up (it is suspect: a person put them back). The readings, `b` exact
    then `a` exact, are the ones before with the printings exchanged. T-0280's rule let the stack win: card 1, believed on
    top, was settled as `b` and card 2 as `a`, both wrong. Now nothing settles. Accepted (judgment call): the match
    still follows the stack, so the row shown at each place has the other card's best guess first (card 1, `a` first,
    lies where the `b` card is); the person sees both printings in the review queue and picks."""
    twin, m, c1, c2 = partners([["b", "a"], ["a", "b"]])
    twin.pockets[A].stack.reverse()                               # now `a` at the bottom, `b` on top
    scripted(twin, [["b"], ["a"]])
    assert m.reverify(A) == 2
    assert settles(m) == 0 and wrong_settles(m) == 0
    assert identity(m, c1)[:2] == ("a", "name_only") and identity(m, c2)[:2] == ("b", "name_only")
    assert catalog.replay(m.db)[A] == [c2, c1] and twin.printings()[A] == ["a", "b"]   # the best guesses shown: `b`, `a`
    assert option_diff(twin, m.db) == {}


def test_a_card_taken_by_hand_leaves_the_stacks_order_no_evidence_for_a_settle():
    """Card 2 (truly `b`, filed `a` first) at the bottom of A, card 1 (truly `a`, filed `b` first) on top: both best
    guesses wrong. A person takes the top card away unseen. The re-verify reads one card, `b` exact. By the stack it is
    the top card, card 1, and the ranks agree (card 1 lists `b` first): T-0280 settled card 1 as `b`, wrongly. A card
    of the pocket was not read, so the places are shifted and are no evidence: nothing settles (T-0291). The reading
    keeps card 1's row, which is right by its candidates; card 2's row goes missing."""
    twin, m, c1, c2 = partners([["a", "b"], ["b", "a"]])
    twin.pockets[A].stack.pop()                                   # the top card, taken by hand
    scripted(twin, [["b"]])
    assert m.reverify(A) == 1
    assert settles(m) == 0 and wrong_settles(m) == 0
    assert identity(m, c1)[:2] == ("b", "name_only") and identity(m, c2)[:2] == ("a", "name_only")
    assert [r[0] for r in m.db.execute("SELECT card_id FROM missing")] == [c2]
    assert option_diff(twin, m.db) == {}


def test_an_exact_reading_settles_nothing_when_nothing_tells_two_cards_apart():
    """Two lost `name_only` cards with the same candidates (`b` first, then `a`): card 1 truly `a` (a wrong best guess),
    card 2 truly `b`. Both are really in B, which a re-verify empties: it reads `a` and `b` exact. The cards have no place
    in B to compare and the same ranks, so either match is as good: nothing is settled, both stay in the review queue,
    and each reading's card is still right by its candidates (T-0280)."""
    twin, m = setup(["b", "a"])                                   # `a` is filed first
    record_creation(twin, m)
    scripted(twin, [["b", "a"], ["b", "a"]])
    c1 = m.intake(A)["card_id"]
    c2 = m.intake(A)["card_id"]
    assert m.created_as == {c1: "a", c2: "b"}
    with m.db:                                                    # the machine lost both; they really went to B
        m._move(c2, "correction", A, None, "dropped")
        m._move(c1, "correction", A, None, "dropped")
    catalog.rebuild_placement(m.db)
    twin.pockets[B].stack.extend([twin.pockets[A].stack.pop(0), twin.pockets[A].stack.pop(0)])
    m._mark(B, "user")
    scripted(twin, [["b"], ["a"]])
    assert m.reverify(B) == 2
    assert settles(m) == 0 and wrong_settles(m) == 0
    assert identity(m, c1)[1] == identity(m, c2)[1] == "name_only"
    assert option_diff(twin, m.db) == {} and m.db.execute("SELECT COUNT(*) FROM missing").fetchone()[0] == 0


def test_an_exact_reading_goes_to_the_exact_card_even_against_the_stack_and_the_ranks():
    """`PASS_COST` (T-0291, review of T-0280): card 2, exact `a`, at the bottom of A; card 1 on top, truly `b`, filed
    `name_only` with the wrong best guess `a`. A person put them back the other way up. The re-verify reads `a` exact
    (card 2's card, now on top), then `a`, `b` as `name_only` (card 1's). The stack and the ranks both give the exact
    `a` to card 1, the top card with `a` first; that would settle card 1 as `a`, wrongly. An exact card of the printing
    read comes first (T-0241's two passes), so the exact `a` is card 2 and nothing settles."""
    twin, m = setup(["b", "a"])                                   # `a` is filed first
    record_creation(twin, m)
    scripted(twin, [["a"], ["a", "b"]])
    c2 = m.intake(A)["card_id"]
    c1 = m.intake(A)["card_id"]
    assert m.created_as == {c2: "a", c1: "b"}
    twin.pockets[A].stack.reverse()
    m._mark(A, "user")
    scripted(twin, [["a"], ["a", "b"]])
    assert m.reverify(A) == 2
    assert settles(m) == 0 and wrong_settles(m) == 0
    assert identity(m, c1)[:2] == ("a", "name_only") and identity(m, c2)[:2] == ("a", "exact")
    assert option_diff(twin, m.db) == {}                          # card 1 still shows its wrong best guess, for review


def test_a_reading_goes_to_a_card_of_the_pocket_before_a_lost_card_and_the_lost_card_stays_missing():
    """`LOST_COST`, and a displaced card sent back outside (T-0291, review of T-0280). Card 1, exact `x`, believed on top
    of A; card 2, `name_only` `x` then `y` and truly `x`, under it; card 3, exact `x`, is missing. A person put A's two
    back the other way up. The re-verify reads card 2's card first (`x`, `y`): card by card it takes card 1, the top
    card; the exact `x` next finds no exact `x` left in A and takes card 3 from the missing cards. At the floor both
    readings can be A's own cards, one step of the stack each: card 3 is no card of A's, so it goes back outside and
    stays missing, and A's two are both found."""
    twin, m = setup(["x", "x", "x"])
    record_creation(twin, m)
    scripted(twin, [["x"], ["x", "y"], ["x"]])
    c3 = m.intake(B)["card_id"]
    c2 = m.intake(A)["card_id"]
    c1 = m.intake(A)["card_id"]
    with m.db:                                                    # card 3 is lost for good
        m._move(c3, "correction", B, None, "dropped")
    catalog.rebuild_placement(m.db)
    twin.pockets[B].stack.pop()
    twin.pockets[A].stack.reverse()                               # card 2's card on top now
    m._mark(A, "user")
    scripted(twin, [["x", "y"], ["x"]])
    assert m.reverify(A) == 2
    assert [r[0] for r in m.db.execute("SELECT card_id FROM missing")] == [c3]
    assert sorted(catalog.replay(m.db)[A]) == sorted([c1, c2])
    assert settles(m) == 0 and option_diff(twin, m.db) == {}


def test_a_tie_keeps_the_card_by_card_choice_and_moves_nothing():
    """The own-card tie-break (T-0291, review of T-0280). Three lost `name_only` cards, lost in this order: card 1 `a`
    then `b`; card 2 `c`, `b`, `a`; card 3 `c` then `a`. Found together in B, read `b` exact, then `a`, `b` and `b`, `a`
    as `name_only`. Card by card: the `b` takes card 1 (score 1, as card 2, and card 1 was lost first), the `a`, `b`
    card 3 (1), the `b`, `a` card 2 (1): three in all. Giving the `b` card 2, the `a`, `b` card 1 (0) and the `b`, `a`
    card 3 (2) is also three, and the assignment finds it first. The ranks cannot tell the two apart, so the floor keeps
    what card by card chose: no `rematch` correction, and nothing settles."""
    twin, m = setup(["a", "b", "b"])                              # filed b, b, a
    record_creation(twin, m)
    scripted(twin, [["a", "b"], ["c", "b", "a"], ["c", "a"]])
    c1, c2, c3 = (m.intake(A)["card_id"] for _ in range(3))
    with m.db:
        for c in (c1, c2, c3):                                    # lost in this order
            m._move(c, "correction", A, None, "dropped")
    catalog.rebuild_placement(m.db)
    stack = twin.pockets[A].stack                                 # bottom to top: card 1's (b), card 2's (b), card 3's (a)
    twin.pockets[B].stack.extend([stack[1], stack[2], stack[0]])  # read top first: b, a, b
    stack.clear()
    m._mark(B, "user")
    scripted(twin, [["b"], ["a", "b"], ["b", "a"]])
    rows = m.db.execute("SELECT MAX(seq) FROM move_log").fetchone()[0]
    assert m.reverify(B, restore=False) == 3
    found = [r[0] for r in m.db.execute("SELECT card_id FROM move_log WHERE seq > ? AND reason = 'found' ORDER BY seq", (rows,))]
    assert found == [c1, c3, c2]
    assert m.db.execute("SELECT COUNT(*) FROM move_log WHERE seq > ? AND reason = 'rematch'", (rows,)).fetchone()[0] == 0
    assert settles(m) == 0 and m.db.execute("SELECT COUNT(*) FROM missing").fetchone()[0] == 0


def test_ranks_that_differ_by_less_than_a_step_of_the_stack_never_settle():
    """`_decided`'s margin is one step of the stack's order, not any margin (T-0291, review of T-0280). Two lost
    `name_only` cards with both best guesses wrong: card 1 truly `b` filed `a` first, card 2 truly `a` filed `b` first.
    Found together in B and read exact, `a` then `b`, they have no place to compare; by the ranks the `a` is card 1
    (0 against 1) and the `b` card 2, both wrong. Two ranks are no decision: nothing settles."""
    twin, m = setup(["a", "b"])                                   # `b` is filed first
    record_creation(twin, m)
    scripted(twin, [["a", "b"], ["b", "a"]])
    c1 = m.intake(A)["card_id"]
    c2 = m.intake(A)["card_id"]
    assert m.created_as == {c1: "b", c2: "a"}
    with m.db:
        m._move(c2, "correction", A, None, "dropped")
        m._move(c1, "correction", A, None, "dropped")
    catalog.rebuild_placement(m.db)
    twin.pockets[B].stack.extend([twin.pockets[A].stack.pop(0), twin.pockets[A].stack.pop(0)])
    assert twin.printings()[B] == ["b", "a"]
    m._mark(B, "user")
    scripted(twin, [["a"], ["b"]])
    assert m.reverify(B) == 2
    assert settles(m) == 0 and wrong_settles(m) == 0
    assert option_diff(twin, m.db) == {}


def test_a_stray_on_top_shifts_every_place_and_the_squared_distance_still_settles():
    """Squared, not linear, distance (T-0291, review of T-0280). Three `name_only` cards of one name in A, each `x` then
    `y`, truly `x`, `y`, `x` from the bottom (cards 3, 2, 1), and a stray `z` nobody catalogued on top. Every reading is
    one place below its card's. Linear, that costs 3, and so does the crossed match that gives the top card the last
    reading (0 + 0 + 3): a tie, and nothing would settle. Squared it costs 3 against 9, and the three exact readings
    settle the three cards, rightly."""
    twin, m = setup(["x", "y", "x"])
    record_creation(twin, m)
    scripted(twin, [["x", "y"], ["x", "y"], ["x", "y"]])
    c3, c2, c1 = (m.intake(A)["card_id"] for _ in range(3))
    assert [m.created_as[c] for c in (c3, c2, c1)] == ["x", "y", "x"]
    twin.load(INPUT, ["z"])
    twin.pockets[A].stack.append(twin.pockets[INPUT].stack.pop())
    m._mark(A, "user")
    scripted(twin, [["z"], ["x"], ["y"], ["x"]])
    assert m.reverify(A) == 4
    assert settles(m) == 3 and wrong_settles(m) == 0
    assert option_diff(twin, m.db) == {}


def test_a_lost_name_only_card_is_not_settled_because_its_lost_partner_was_not_read():
    """Seed 37 of the physical soak at 100 % (T-0291). Card 1, truly `b`, filed `a` first; card 2, truly `a`, filed `b`
    first; both lost. Only card 2's card turns up, in B, read `a` exact. Card by card it takes card 1 (`a` first, score 0
    against 1). T-0280's floor offered it only the cards the readings had taken, so card 1 was the only choice and was
    settled as `a`, wrongly. Every missing card a reading could be now takes part: two ranks apart, nothing settles."""
    twin, m = setup(["a", "b"])                                   # `b` is filed first
    record_creation(twin, m)
    scripted(twin, [["a", "b"], ["b", "a"]])
    c1 = m.intake(A)["card_id"]
    c2 = m.intake(A)["card_id"]
    assert m.created_as == {c1: "b", c2: "a"}
    with m.db:
        m._move(c1, "correction", A, None, "dropped")
        m._move(c2, "correction", A, None, "dropped")
    catalog.rebuild_placement(m.db)
    twin.pockets[A].stack.pop(0)                                  # card 1's card is gone for good
    twin.pockets[B].stack.append(twin.pockets[A].stack.pop())     # card 2's turns up in B
    m._mark(B, "user")
    scripted(twin, [["a"]])
    assert m.reverify(B) == 1
    assert settles(m) == 0 and wrong_settles(m) == 0
    assert m.db.execute("SELECT COUNT(*) FROM missing").fetchone()[0] == 1


def stop_on_the_second_card(twin, m, how):
    """T-0280's pair in A, re-verified with the wrong best guess first (`a`, `b` for card 1, truly `b`), then card 2's
    `a` exact; the job stops on the second card: it jams in the hold's mouth ("jam"), or the power goes as it is set
    down ("power"). Card by card, the first reading took card 2 (the exact `a`), and the second, finding no exact `a`
    left in A, took card 1 and settled it as `a`, wrongly: the defect of T-0291."""
    m._mark(A, "user")
    scripted(twin, [["a", "b"], ["a"]])
    seen = {"n": 0}
    def hook(name):
        if name == "released":
            seen["n"] += 1
            if seen["n"] == 1 and how == "jam":
                twin.force_next("jam")
            if seen["n"] == 2 and how == "power":
                cut_power(twin)
                raise PowerCut
    m.hook = hook
    with pytest.raises(Stop if how == "jam" else PowerCut):
        m.reverify(A)
    m.hook = lambda name: None
    assert m.reads is None and settles(m) == 0


def test_a_reverify_jammed_on_its_second_card_settles_nothing_and_doubts_the_hold():
    """The jam (T-0291): the person pushes the card in and says so. The card in flight is logged card by card, as before,
    but settles nothing; the hold, where the two cards were placed one reading at a time, is doubted
    (`reverify_stopped`), and its own re-verify puts both cards right."""
    twin, m, c1, c2 = pair_in_one_pocket()
    stop_on_the_second_card(twin, m, "jam")
    assert m.state == "JAMMED" and m._inflight()["at_pocket"] == S2
    twin.clear_jam(S2, "top")
    m.jam_cleared("top")
    assert m.state == "IDLE" and wrong_settles(m) == 0 and settles(m) == 0
    assert identity(m, c1)[:2] == ("b", "name_only") and identity(m, c2)[:2] == ("a", "exact")
    assert m.suspect == {A, S2}
    assert m.db.execute("SELECT cause FROM pocket_state WHERE pocket_id = ?", (S2,)).fetchone()[0] == "reverify_stopped"
    assert m.db.execute("SELECT COUNT(*) FROM service_reverify").fetchone()[0] == 0
    m.reverify(S2, hold=B, spare=C, restore=False)
    m.reverify(A)                                                  # finds its floor at once: the cards are in B
    assert m.suspect == set() and wrong_settles(m) == 0
    assert catalog.diff(twin, m.db) == {} and option_diff(twin, m.db) == {}


def test_a_reverify_stopped_before_its_floor_settles_nothing():
    """The power cut (T-0280, T-0291): the second card is set down on the hold as the power goes. The restarted service
    finds it there and logs it card by card: it settles nothing, and the hold is doubted once the cycle is finished. The
    readings can show the defect: on T-0280's code card 1 was settled as `a` after the restart."""
    twin, m, c1, c2 = pair_in_one_pocket()
    stop_on_the_second_card(twin, m, "power")
    created = m.created_as
    m = Machine(twin, m.db)
    m.created_as = created
    assert m.state == "IDLE" and m.reads is None
    assert settles(m) == 0 and wrong_settles(m) == 0
    assert identity(m, c1)[:2] == ("b", "name_only") and identity(m, c2)[:2] == ("a", "exact")
    assert m.suspect == {A, S2}
    assert m.db.execute("SELECT cause FROM pocket_state WHERE pocket_id = ?", (S2,)).fetchone()[0] == "reverify_stopped"


# ---- a stopped re-verify goes on from its readings (T-0306) ---------------------------------------------------------------

def causes(m) -> dict:
    return dict(m.db.execute("SELECT pocket_id, cause FROM pocket_state WHERE state = 'suspect'"))


def rows(m, table) -> int:
    return m.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def reads_kept(m) -> int:
    return rows(m, "service_reverify_read")


@pytest.mark.parametrize("how", ["jam", "jam_then_restart", "power"])
def test_a_reverify_that_stopped_goes_on_and_its_floor_matches_every_card_read_before_and_after(how):
    """T-0291's pair, stopped on its second card, which is set down after all: card by card both rows are under the wrong
    card. Asked for the same pocket again it goes on: the hold is touched, the pocket is at its floor, the two readings made
    before the stop are matched as a whole, and both cards go back right. No pocket is left in doubt."""
    twin, m, c1, c2 = pair_in_one_pocket()
    created = m.created_as
    stop_on_the_second_card(twin, m, "power" if how == "power" else "jam")
    if how != "power":
        twin.clear_jam(S2, "top")
        m.jam_cleared("top")
    if how != "jam":
        m = Machine(twin, m.db)
        m.created_as = created
    assert causes(m) == {A: "user", S2: "reverify_stopped"} and settles(m) == 0 and reads_kept(m) == 2
    assert pickplace.resumable(m.db) == (A, S2, S1) and m._cards(S2) == [c2, c1]           # the wrong way round: read `b`, `a`
    before = len(m.trace)
    assert m.reverify(A, hold=B, spare=C) == 0                    # whatever hold it is offered; no card was left to read
    assert ("IDLE", "hold_touches", "WALL") in m.trace[before:] and ("WALL", "hold_touched", "IDLE") in m.trace[before:]
    assert m.suspect == set() and wrong_settles(m) == 0 and m._cards(A) == [c2, c1]
    assert catalog.diff(twin, m.db) == {} and rows(m, "missing") == 0 and reads_kept(m) == 0
    assert [c for c, in m.db.execute("SELECT cause FROM pocket_check_log WHERE event = 'verified' ORDER BY seq")][-2:] == ["height_ok", "reverify"]


@pytest.mark.parametrize("how", ["power", "restart", "fault"])
def test_a_reverify_stopped_in_the_middle_reads_only_the_cards_that_are_left(how):
    """Three `name_only` cards, stopped at the second, by a power cut as it is carried, a restart between two cards, or a firmware
    fault. The stack's order needs every card (`whole`), so a settle shows that the first card's reading was still there."""
    twin, m = setup(["x", "y", "x"])
    record_creation(twin, m)
    scripted(twin, [["x", "y"], ["x", "y"], ["x", "y"]])
    for _ in range(3):
        m.intake(A)
    created, truth = m.created_as, twin.printings()[A]
    m._mark(A, "user")
    scripted(twin, [["x"], ["y"], ["x"]])
    m.reverify_begin(A, S1, S2)
    assert m.reverify_one() == 1
    if how == "power":
        m.hook = lambda name: (cut_power(twin), (_ for _ in ()).throw(PowerCut())) if name == "gripped" else None
        with pytest.raises(PowerCut):
            m.reverify_one()
    if how == "fault":
        twin.fail_next("touch", LOST_COMMS)
        with pytest.raises(Stop):
            m.reverify_one()
        assert m.state == "FAULT" and m.reads is None
        m.fault_cleared()
    else:
        m = Machine(twin, m.db)
        m.created_as = created
    assert m.state == "IDLE" and settles(m) == 0 and causes(m)[S1] == "reverify_stopped"
    kept = reads_kept(m)
    assert m.reverify(A) == 3 - kept and kept >= 1
    assert settles(m) == 3 and wrong_settles(m) == 0 and m.suspect == set()
    assert twin.printings()[A] == truth and catalog.diff(twin, m.db) == {} and rows(m, "card") == 3


def test_a_reverify_that_stops_twice_goes_on_twice():
    twin, m = filed(["a", "b", "c", "d"])
    m._mark(A, "user")
    for n in (1, 2):
        m.reverify_begin(A, S1, S2)
        assert m.reverify_one() == 1
        m = Machine(twin, m.db)
        assert causes(m) == {A: "user", S1: "reverify_stopped"} and reads_kept(m) == n
    assert m.reverify(A) == 2 and m.suspect == set() and catalog.diff(twin, m.db) == {}
    assert [rows(m, t) for t in ("card", "missing", "service_reverify_start")] == [4, 0, 0]


def stopped_after(cards, n):
    """`cards` in A, a re-verify of it stopped by a restart once `n` are on the hold."""
    twin, m = filed(cards)
    m._mark(A, "user")
    m.reverify_begin(A, S1, S2)
    for _ in range(n):
        assert m.reverify_one() == 1
    m = Machine(twin, m.db)
    assert pickplace.resumable(m.db) == (A, S1, S2)
    return twin, m


@pytest.mark.parametrize("off", [False, True])
def test_a_card_written_off_while_its_check_was_stopped_is_not_brought_back_at_the_floor(off):
    """T-0498. Two copies of `a`: card 1 filed with the wrong best guess, card 2 exact. Card 2 is read, then lost, and the check stops.
    Written off, it has left the catalog, so the reading of card 1, which it fits better, must stay with card 1. The loss is written here by
    hand, as `_loose` writes it: no way was found in which the machine loses a card it has already named inside a check."""
    twin, m = setup(["a", "a"])
    scripted(twin, [["b", "a"], ["a"]])
    c1, c2 = (m.intake(A)["card_id"] for _ in range(2))
    m._mark(A, "user")
    m.reverify_begin(A, S1, S2)
    assert m.reverify_one() == 1 and m._cards(S1) == [c2]
    twin.lost.append(twin.pockets[S1].stack.pop())
    with m.db:
        m._move(c2, "correction", S1, None, "dropped")
    catalog.rebuild_placement(m.db)
    m._set_height(S1, None)
    m = Machine(twin, m.db)
    assert pickplace.resumable(m.db) == (A, S1, S2)
    if off:
        with m.db:
            corrections.write_off(m.db, str(c2))
    assert m.reverify(A) == 1 and m._cards(A) == [c1] and catalog.diff(twin, m.db) == {}
    assert m.db.execute("SELECT card_id FROM missing").fetchall() == ([] if off else [(c2,)])


@pytest.mark.parametrize("hand", ["took", "added"])
def test_a_hold_that_no_longer_reads_its_cards_stops_the_going_on(hand):
    """The touch before it goes on finds a card gone from the hold, or one more: the readings are dropped, the hold keeps its doubt,
    and the pocket's re-verify begins again on two other pockets with what is left."""
    twin, m = stopped_after(["a", "b", "c"], 2)
    if hand == "took":
        twin.pockets[S1].stack.pop()
    else:
        twin.load(S1, ["z"])
    with pytest.raises(Stop) as stop:
        m.reverify(A)
    assert (stop.value.kind, stop.value.pocket) == ("suspect", S1) and m.state == "IDLE" and m.reads is None
    assert causes(m) == {A: "user", S1: "reverify_stopped"} and pickplace.resumable(m.db) is None and reads_kept(m) == 0
    with pytest.raises(Stop):
        m.reverify(A)                                             # its scratch pocket is doubted now
    assert m.reverify(A, hold=S2, spare=B) == 1 and causes(m) == {S1: "reverify_stopped"}
    m.reverify(S1, hold=S2, spare=B)
    assert m.suspect == set() and catalog.diff(twin, m.db) == {}


def test_the_touch_of_the_hold_cut_short_is_made_again():
    """A firmware fault under that touch: nothing was in flight, the hold stays doubted, and it can still go on."""
    twin, m = stopped_after(["a", "b", "c"], 2)
    twin.fail_next("touch", LOST_COMMS)
    with pytest.raises(Stop):
        m.reverify(A)
    assert m.state == "FAULT" and pickplace.resumable(m.db) == (A, S1, S2)
    m.fault_cleared()
    assert m.state == "IDLE" and causes(m) == {A: "user", S1: "reverify_stopped"} and pickplace.resumable(m.db) == (A, S1, S2)
    assert m.reverify(A) == 1 and m.suspect == set() and catalog.diff(twin, m.db) == {}


def test_what_happened_to_the_three_pockets_since_decides_whether_it_can_go_on():
    """A move in or out of one of them, another doubt of the hold, or the re-verify of the hold by itself: no. A move between two
    other pockets, or a person's word that the hold is right: yes."""
    def after(do):
        twin, m = stopped_after(["a", "b", "c"], 2)
        do(twin, m)
        return pickplace.resumable(m.db)
    def elsewhere(twin, m):
        m.tray_opened(INPUT)
        twin.load(INPUT, ["q"])
        m.tray_closed(INPUT)
        m.intake(B)
        m.transfer(B, C)
    def again(twin, m):
        m._verify(S1, "user")
        m._mark(S1, "height_mismatch")
    assert after(elsewhere) == after(lambda twin, m: m._verify(S1, "user")) == (A, S1, S2)
    assert after(lambda twin, m: m.transfer(A, B, force=True)) is None
    assert after(lambda twin, m: m.transfer(S1, B, force=True)) is None
    assert after(again) is None and after(lambda twin, m: m.reverify(S1, hold=B, spare=C)) is None
    assert after(lambda twin, m: m._mark(S2, "user")) is None


@pytest.mark.parametrize("answer, goes_on", [("nothing_moved", True), ("cards_touched", False)])
def test_a_cover_stops_a_reverify_and_the_answer_says_whether_it_goes_on(answer, goes_on):
    """A cover off in the middle: with `nothing_moved` the hold is touched and it goes on. After `cards_touched` two cards of the hold may
    be the other way round, which no touch can tell, so its readings are dropped. The card in hand is set down either way."""
    twin, m = filed(["a", "b", "c"])
    m._mark(A, "user")
    with m.job():
        m.reverify_begin(A, S1, S2)
        m.reverify_one()
        open_at(twin, m, "CARRY", True)
        with pytest.raises(Stop) as stop:
            m.reverify_one()
        assert stop.value.kind == "cover_open" and m.state == "COVER" and m.reads is None
        close(twin, m)
        m.cover_answered(answer)
    assert m.state == "IDLE" and m._count(S1) == 2 and causes(m) == {A: "user", S1: "reverify_stopped"}
    assert pickplace.resumable(m.db) == ((A, S1, S2) if goes_on else None)
    if goes_on:
        assert m.reverify(A) == 1 and m.suspect == set() and catalog.diff(twin, m.db) == {}


def test_two_cards_that_came_up_together_were_read_the_lower_one_first():
    """Seed 11 of the physical soak at 50 % (T-0306). Two `name_only` cards, both filed `x` first: the lower truly `y`, the upper `x`. A
    re-verify lifts them together. The camera sees the lower one, `x` first again, and the upper one only when the pair is sorted
    out, `x` exact. Taken in the order of the readings, the exact `x` was the lower card's, and settled it wrongly."""
    twin, m = setup(["x", "y"])
    record_creation(twin, m)
    scripted(twin, [["x", "y"], ["x", "y"]])
    lower, upper = m.intake(A)["card_id"], m.intake(A)["card_id"]
    assert (m.created_as[lower], m.created_as[upper]) == ("y", "x")
    m._mark(A, "user")
    scripted(twin, [["x", "y"], ["x"]])
    twin.force_next("double")
    assert m.reverify(A) == 2
    assert settles(m) == 1 and wrong_settles(m) == 0 and identity(m, upper)[:2] == ("x", "exact")
    assert identity(m, lower)[1] == "name_only" and option_diff(twin, m.db) == {}


def test_a_catalog_made_before_the_readings_were_kept_opens_and_doubts_as_before():
    """The two tables are new and hold nothing a log needs, so `CREATE TABLE IF NOT EXISTS` is the whole migration. A re-verify the old
    service left open has no readings: its hold is doubted and it cannot go on."""
    twin, m = filed(["a", "b"])
    m.reverify_begin(A, S1, S2)
    m.reverify_one()
    m.db.executescript("DROP TABLE service_reverify_start; DROP TABLE service_reverify_read;")
    m = Machine(twin, m.db)
    assert causes(m) == {S1: "reverify_stopped"} and pickplace.resumable(m.db) is None and reads_kept(m) == 0
    assert m.reverify(S1, hold=S2, spare=B, restore=False) == 1 and m.suspect == set()


@pytest.mark.parametrize("cost, want", [
    ([[1, None], [None, 3]], [0, 1]),
    ([[0, 1], [0, 5]], [1, 0]),                                   # the cheaper whole, not the cheaper first row
    ([[None, -1, 5]], [1]),
    ([[2, 2, 0], [0, 2, 2], [2, 0, 2]], [2, 0, 1]),
])
def test_assign_finds_the_cheapest_whole_match(cost, want):
    assert pickplace.assign(cost) == want


def test_reseat_takes_a_card_from_a_pocket_it_has_not_rewritten_yet():
    """`_reseat` rewrites pockets in id order. S1's bottom place wants S2's only card, and S2's place wants S1's bottom
    card: S2 is empty when its turn comes. The log replays to the stacks wanted (T-0280; a soak at 100 % wrong guesses
    found it)."""
    twin, m = setup([])
    with m.db:
        x0, x1, y0 = (m._new_card(p, 0.9) for p in ("x", "x", "y"))
        for c, pocket in ((x0, S1), (x1, S1), (y0, S2)):
            m._move(c, "intake", None, pocket, "file")
    catalog.rebuild_placement(m.db)
    with m.db:
        m._reseat({(S1, 0): y0, (S1, 1): x1, (S2, 0): x0}, set(), None)
    assert catalog.replay(m.db) == {S1: [y0, x1], S2: [x0]}


def test_assign_refuses_when_every_whole_match_uses_a_forbidden_pair():
    with pytest.raises(ValueError):
        pickplace.assign([[1, None], [2, None]])


def test_an_exact_reading_outside_a_name_only_cards_candidates_is_a_different_card():
    """Card 1 is name_only with candidates `b-promo`, `b`, `x` and is missing. An exact `c` is not card 1, though it is
    the only missing card: a new card, and card 1 stays missing and name_only (ICD-05 3.4)."""
    twin, m, c1 = name_only_b()
    with m.db:
        m._move(c1, "correction", A, None, "dropped")
    catalog.rebuild_placement(m.db)
    twin.pockets[A].stack.pop()
    twin.load(INPUT, ["c"])
    c = m.intake(B)["card_id"]
    assert c != c1 and identity(m, c)[:2] == ("c", "exact")
    assert identity(m, c1)[:2] == ("b-promo", "name_only")
    assert [r[0] for r in m.db.execute("SELECT card_id FROM missing")] == [c1]
    assert m.db.execute("SELECT reason FROM move_log ORDER BY seq DESC").fetchone()[0] == "file"


def test_a_journal_table_from_before_t0085_gains_its_candidates_column():
    """`CREATE TABLE IF NOT EXISTS` adds no column to a database that already has the table: the service adds it."""
    twin = Twin(params=P.Params(faults=P.FaultRates()), layout=P.ENCLOSED_LAYOUT)
    db = catalog.new_db(twin.pockets.values())
    db.execute("DROP TABLE service_inflight")
    old = pickplace.SERVICE_DDL.replace("  candidates  TEXT,                         -- ICD-06 'name_only': JSON list of printing ids, best first; NULL otherwise\n", "")
    assert old != pickplace.SERVICE_DDL
    db.executescript(old)
    assert "candidates" not in [r[1] for r in db.execute("PRAGMA table_info(service_inflight)")]
    Machine(twin, db)
    assert "candidates" in [r[1] for r in db.execute("PRAGMA table_info(service_inflight)")]


def test_service_restart_with_the_card_still_on_the_cup_finishes_the_move():
    twin, m = filed(["a", "b"])
    def crash(name):
        if name == "carrying":
            raise PowerCut                                        # only the service dies; pump and firmware carry on
    m.hook = crash
    with pytest.raises(PowerCut):
        m.transfer(A, B)
    m2 = Machine(twin, m.db)
    assert m2.state == "IDLE" and twin.printings() == {A: ["a"], B: ["b"]} and catalog.diff(twin, m2.db) == {}


def test_motion_error_with_the_card_held_resumes_and_with_a_shutdown_recovers():
    twin, m = filed(["a", "b", "c"])
    real, calls = twin.goto_pocket, []
    def flaky(pocket):
        calls.append(pocket)
        if len(calls) == 2:
            raise MotionError("E_HEAD_DOWN")                      # refused (ICD-03 section 3a): nothing moved
        real(pocket)
    twin.goto_pocket = flaky
    m.transfer(A, B)                                              # refused once while carrying; the card never left the cup
    assert catalog.diff(twin, m.db) == {} and m.suspect == set()
    m.hook = lambda name: twin.fail_next("goto_pocket", LOST_COMMS) if name == "carrying" else None
    with pytest.raises(Stop) as stop:                              # the twin's own shutdown, in the travel: the card is lost
        m.transfer(A, B)
    m.hook = lambda name: None
    assert stop.value.kind == "fault" and m.state == "FAULT" and m.fault == "shutdown"
    assert m.trace[-1] == ("RECOVER", "shutdown", "FAULT") and twin.state == "shutdown" and m._inflight()
    assert m.fault_cleared() is None                              # a person looks; recovery restarts, homes, looks for it
    assert twin.state == "ready" and m.state == "LOOSE" and len(twin.lost) == 1
    m.loose_resolved()
    assert m.state == "IDLE" and catalog.diff(twin, m.db) == {}


def test_motion_error_before_anything_is_gripped_just_rehomes():
    twin, m = filed(["a"])
    real = twin.goto_pocket
    def refuse(pocket):
        twin.goto_pocket = real
        raise MotionError("E_HEAD_DOWN")
    twin.goto_pocket = refuse
    with pytest.raises(Stop):
        m.transfer(A, B)
    assert m.state == "IDLE"
    m.transfer(A, B)
    assert catalog.diff(twin, m.db) == {}


# ---- the photo station (enclosed machine, ADR-0013, T-0092) -----------------------------------------------

def record(twin, names):
    """Wrap twin methods so each call is logged in order, with its argument."""
    log = []
    for name in names:
        real = getattr(twin, name)
        def wrapped(*args, _real=real, _name=name):
            log.append((_name, *args))
            return _real(*args)
        setattr(twin, name, wrapped)
    return log


def test_intake_goes_to_the_station_and_lights_up_before_reading_the_card():
    twin, m = setup(["a", "b"])
    real_read = twin.visible_printing
    def read():
        assert twin.at_station and twin.lit, "the card was read away from the station or in the dark"
        return real_read()
    twin.visible_printing = read
    log = record(twin, ["goto_pocket", "goto_station", "lights", "visible_printing"])
    result = m.intake(A)
    assert result["printing"] == "b" and result["dst"] == A
    assert log == [("goto_pocket", INPUT), ("goto_station",), ("lights", True), ("visible_printing",), ("lights", False),
                   ("goto_pocket", A)]
    assert not twin.lit


@pytest.mark.parametrize("skipped", ["goto_station", "lights"])
def test_without_the_station_or_the_lights_every_card_goes_to_reject(skipped):
    """Why the order above matters: leave out either command and the camera reads nothing (finding T-0063)."""
    twin, m = setup(["a", "b"])
    setattr(twin, skipped, lambda *args: None)
    result = m.intake(A)
    assert result["dst"] == REJECT and result["printing"] is None


def test_power_loss_at_the_station_drops_the_card_where_no_pocket_is():
    twin, m = setup(["a", "b"])
    cut_at(m, twin, "at_station")                                 # over the station: no floor below, the card is lost
    with pytest.raises(PowerCut):
        m.intake(A)
    m2 = Machine(twin, m.db)
    assert m2.state == "LOOSE" and len(twin.lost) == 1
    assert m2.db.execute("SELECT COUNT(*) FROM move_log").fetchone()[0] == 0
    m2.loose_resolved()
    m2.intake(A)
    assert catalog.diff(twin, m2.db) == {} and m2.suspect == set()


def test_station_move_refused_with_the_card_held_resumes_through_recovery():
    twin, m = setup(["a", "b"])
    real = twin.goto_station
    def refuse():
        twin.goto_station = real
        raise MotionError("E_HEAD_DOWN")                          # refused (ICD-03 section 3a): nothing moved, card held
    twin.goto_station = refuse
    result = m.intake(A)
    assert ("CARRY", "motion_error", "RECOVER") in m.trace and ("RECOVER", "card_still_held", "CARRY") in m.trace
    assert result["printing"] == "b" and twin.printings() == {INPUT: ["a"], A: ["b"]}
    assert catalog.diff(twin, m.db) == {} and m.suspect == set()


def test_a_dig_from_the_bottom_level_goes_through_the_well():
    """The enclosed machine's own cost: levels change only in the well (ADR-0016)."""
    twin, m = setup(["a", "b", "c"])
    for _ in range(3):
        m.intake(LOW)
    trips = twin.well_trips
    target = m.db.execute("SELECT card_id FROM card_identity WHERE scryfall_id = 'b'").fetchone()[0]
    assert m.retrieve(target) == 3
    assert twin.printings() == {LOW: ["c", "a"], OUTPUT: ["b"]} and catalog.diff(twin, m.db) == {}
    assert twin.well_trips - trips == 2                           # to the tray and back: the dig stays on its level (T-0196); geometry


# ---- the transitions T-0063 made reachable ----------------------------------------------------------------

def test_a_forced_move_that_finds_the_floor_stops_with_empty():
    twin, m = filed(["a"])
    twin.pockets[A].stack.clear()                                 # taken by hand; the catalog still lists it
    m._mark(A, "user")
    with pytest.raises(Stop) as stop:
        m.transfer(A, B, force=True)
    assert stop.value.kind == "empty" and m.state == "IDLE"
    assert ("TO_SRC", "touch_floor_empty", "IDLE") in m.trace and m.suspect == {A}


def test_firmware_shutdown_while_gripping_finds_the_card_at_its_source():
    twin, m = filed(["a", "b"])
    m.hook = lambda name: twin.fail_next("lift", LOST_COMMS) if name == "gripped" else None
    with pytest.raises(Stop) as stop:                              # ICD-03 section 3 c: pump off, position lost
        m.transfer(A, B)
    assert stop.value.kind == "fault" and ("GRIP", "motion_error", "RECOVER") in m.trace
    assert m.state == "FAULT" and m.fault == "shutdown" and not twin.held
    assert m.fault_cleared() is None
    assert m.state == "IDLE" and ("RECOVER", "card_at_source", "IDLE") in m.trace
    assert m.wall_known                                            # a firmware restart forgets the count; recovery counted again before its touches (T-0233)
    assert catalog.diff(twin, m.db) == {} and m.suspect == set()
    m.hook = lambda name: None
    m.transfer(A, B)
    assert catalog.diff(twin, m.db) == {}


def test_a_blocked_mouth_is_tried_again_and_the_card_placed():
    twin, m = filed(["a", "b"])
    twin.force_next("blocked")                                    # the card stops on the mouth and stays on the cup
    result = m.transfer(A, B)
    assert ("TO_DST", "touch_mouth_card_held", "TO_DST") in m.trace
    assert result["dst"] == B and twin.printings() == {A: ["a"], B: ["b"]}
    assert catalog.diff(twin, m.db) == {} and m.suspect == set()


def test_a_mouth_blocked_twice_diverts_the_card_to_the_reject_tray():
    twin, m = filed(["a", "b"])
    twin.force_next("blocked"); twin.force_next("blocked")
    result = m.transfer(A, B)
    assert ("TO_DST", "divert_to_reject", "TO_DST") in m.trace
    assert result["dst"] == REJECT and twin.printings() == {A: ["a"], REJECT: ["b"]}
    assert catalog.diff(twin, m.db) == {} and m.suspect == {B}    # obstructed: re-verify before filing there again


def test_reject_tray_blocked_as_well_waits_for_a_person():
    twin, m = filed(["a", "b"])
    for _ in range(4):                                            # twice at B, once at the reject tray, and as it is set down there
        twin.force_next("blocked")
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)
    assert stop.value.kind == "jam" and m.state == "JAMMED" and m.trace[-1] == ("TO_DST", "reject_blocked", "JAMMED")
    assert twin.pockets[REJECT].lodged and m.suspect == {B, REJECT}
    twin.clear_jam(REJECT, "top")
    m.jam_cleared("top")
    assert m.state == "IDLE" and twin.printings() == {A: ["a"], REJECT: ["b"]}
    assert catalog.diff(twin, m.db) == {} and m.suspect == {B}    # the reject tray is trusted again; B waits for a re-verify


def test_motion_error_during_the_confirming_touch_leaves_both_pockets_suspect():
    twin, m = filed(["a", "b", "c"])
    twin.force_next("double")
    real = twin.goto_pocket
    def refuse(pocket):
        twin.goto_pocket = real
        raise MotionError("E_NOT_HOMED")
    m.hook = lambda name: setattr(twin, "goto_pocket", refuse) if name == "released" else None
    result = m.transfer(A, B)                                     # c and b go together; the touch at A is refused
    m.hook = lambda name: None
    assert result["delta"] == 1 and ("CONFIRM", "motion_error", "RECOVER") in m.trace
    assert m.state == "IDLE" and m.suspect == {A, B} and set(catalog.diff(twin, m.db)) == {A, B}
    m.reverify(B); m.reverify(A)
    assert m.suspect == set() and catalog.diff(twin, m.db) == {}


def test_motion_error_during_the_touch_after_a_jam_leaves_the_pocket_suspect():
    twin, m = filed(["a", "b"])
    twin.force_next("jam")
    with pytest.raises(Stop):
        m.transfer(A, B)
    twin.clear_jam(B, "top")
    real = twin.goto_pocket
    def refuse(pocket):
        twin.goto_pocket = real
        raise MotionError("E_NOT_HOMED")
    twin.goto_pocket = refuse
    m.jam_cleared("top")
    assert ("JAMMED", "motion_error", "RECOVER") in m.trace and m.state == "IDLE"
    assert catalog.diff(twin, m.db) == {} and m.suspect == {B}    # logged as the person said; not confirmed by a touch


# ---- the motion interface as amended (ICD-03 sections 2 to 4; T-0072, T-0104, T-0109; task T-0105) -----------

def test_touch_heights_are_read_in_icd03s_frame_with_zero_at_the_top():
    twin, m = filed(["a", "b", "c"])
    log = record(twin, ["touch"])
    m.transfer(A, B)
    assert log and twin.last_probe_z < 0                          # the service reads Z_motion, every working height negative
    top_floor = m.floors.z[A]
    assert top_floor == pytest.approx(-42.3) and m.floors.z[LOW] == pytest.approx(-142.3)   # ICD-03 section 5
    assert m.floors.z[REJECT] == pytest.approx(-42.3 + P.TRAY_FLOOR_RISE_MM)               # a tray's pile sits higher
    assert m.expected(A) == pytest.approx(2 * T, abs=1e-3) and m.expected(B) == pytest.approx(1 * T, abs=1e-3)
    assert m.suspect == set() and catalog.diff(twin, m.db) == {}


def test_a_disagreeing_touch_is_touched_again_without_a_lift():
    twin, m = filed(["a", "b", "c"])
    m._set_height(A, 3 * T + 0.5)                                 # the stored height is wrong: both touches disagree
    log = record(twin, ["touch", "lift"])
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)
    assert stop.value.kind == "suspect" and log[:3] == [("touch",), ("touch",), ("lift",)]   # ICD-03: TOUCH backs off 3 mm itself


def test_a_job_after_an_idle_park_sends_home_first():
    twin, m = filed(["a", "b"])
    twin.wait(P.IDLE_TIMEOUT_S + 1)                               # ICD-03 section 4: parked, motors off
    assert not twin.homed and m.state == "IDLE"
    log = record(twin, ["home", "goto_pocket"])
    m.transfer(A, B)
    assert log[:2] == [("home",), ("goto_pocket", A)]
    assert ("RECOVER", "motion_error", "IDLE") not in m.trace and catalog.diff(twin, m.db) == {}


def test_a_jam_cleared_after_the_idle_park_rehomes_before_its_touch():
    twin, m = filed(["a", "b"])
    twin.force_next("jam")
    with pytest.raises(Stop):
        m.transfer(A, B)
    twin.wait(3 * P.IDLE_TIMEOUT_S)                               # the person takes half an hour; the pump is off
    assert not twin.homed
    twin.clear_jam(B, "top")
    m.jam_cleared("top")
    assert m.trace[-1] == ("JAMMED", "person_cleared", "IDLE") and m.suspect == set() and catalog.diff(twin, m.db) == {}


def test_a_probe_error_with_the_card_held_homes_then_finishes_the_move():
    twin, m = filed(["a", "b"])
    real = twin.touch
    def samples_refused(*args):                                   # ICD-03 section 3 b; the service never sends SAMPLES, so stand in
        twin.touch = real
        twin._probe_failed(SAMPLES_EXCEED)                       # as the twin's own TOUCH fails: the frame stays shifted (T-0140)
    def arm(name):
        if name == "over_dst":
            m.hook = lambda name: None
            twin.touch = samples_refused
    m.hook = arm
    log = record(twin, ["home"])
    m.transfer(A, B)
    m.hook = lambda name: None
    assert ("TO_DST", "motion_error", "RECOVER") in m.trace and ("RECOVER", "card_still_held", "CARRY") in m.trace
    assert log == [("home",)] and not twin.probe_locked and not m.must_home
    assert twin.printings() == {B: ["b"], A: ["a"]} and catalog.diff(twin, m.db) == {}


def test_a_touch_that_never_trips_stops_the_machine_until_a_person_fixes_the_switch():
    twin, m = filed(["a", "b"])
    twin.force_next("no_trigger")                                 # at the source: nothing gripped yet
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)
    assert stop.value.kind == "fault" and m.state == "FAULT" and m.fault == "switch_failed"
    assert ("RECOVER", "switch_failed", "FAULT") in m.trace and twin.homed and not twin.down
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)                                          # nothing runs until a person has looked
    assert stop.value.kind == "busy"
    assert m.fault_cleared() is None and m.trace[-2:] == [("FAULT", "person_repaired", "RECOVER"), ("RECOVER", "nothing_in_flight", "IDLE")]
    m.transfer(A, B)
    assert catalog.diff(twin, m.db) == {} and m.suspect == set()


def test_a_switch_that_fails_with_a_card_held_keeps_the_card_until_it_is_fixed():
    twin, m = filed(["a", "b"])
    m.hook = lambda name: twin.force_next("no_trigger") if name == "carrying" else None
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)                                          # the touch over B never trips
    m.hook = lambda name: None
    assert stop.value.kind == "fault" and m.state == "FAULT" and [c.printing for c in twin.held] == ["b"] and twin.pump
    twin.wait(3 * P.IDLE_TIMEOUT_S)                               # never released while the pump runs (ICD-03 section 4)
    assert twin.homed and twin.held
    result = m.fault_cleared()
    assert result["dst"] == B and ("RECOVER", "card_still_held", "CARRY") in m.trace
    assert twin.printings() == {A: ["a"], B: ["b"]} and catalog.diff(twin, m.db) == {} and m.suspect == set()


def test_a_failed_home_stops_until_a_person_clears_it():
    twin, m = filed(["a", "b"])
    twin.wait(P.IDLE_TIMEOUT_S + 1)
    twin.fail_next("home", HOME_NO_TRIGGER)                       # the twin's own failed HOME (T-0184): nothing patched
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)
    assert stop.value.kind == "fault" and m.state == "FAULT" and m.fault == "home_failed"
    assert ("TO_SRC", "motion_error", "RECOVER") in m.trace and ("RECOVER", "home_failed", "FAULT") in m.trace
    m.fault_cleared()
    assert m.state == "IDLE" and twin.homed
    m.transfer(A, B)
    assert catalog.diff(twin, m.db) == {}


def test_a_feed_tray_whose_switch_lies_reads_below_its_floor_and_ends_intake():
    """T-0104: with a tray pulled out the cup lands on the bay floor, 1.8 mm under the tray's empty floor [assumed],
    instead of the old error. The model never touches a tray it read open; if the switch lies, the reading is a floor."""
    twin, m = setup(["a"])
    twin.pull_tray(INPUT)
    twin.tray_seated = lambda pocket: True                        # a seated switch stuck closed
    with pytest.raises(Stop) as stop:
        m.intake(A)
    assert stop.value.kind == "input_empty" and m.state == "IDLE"
    assert m.floors.height(INPUT, twin.last_probe_z) == pytest.approx(-P.TRAY_BAY_DROP_MM)
    assert twin.printings()[INPUT] == ["a"] and catalog.diff(twin, m.db) == {}


# ---- the mouth threshold, at the tray floor as drawn (1.8 mm, ICD-01) and at the 6.0 mm ICD-01 had before T-0094 ----

@pytest.mark.parametrize("rise", [1.8, 6.0])
def test_the_mouth_threshold_separates_a_full_pile_from_a_lodged_card_on_trays_too(rise, monkeypatch):
    monkeypatch.setattr(P, "TRAY_FLOOR_RISE_MM", rise)
    twin, m = setup(["a"])
    full = P.POCKET_CAPACITY * T
    for pocket in (A, REJECT):
        mouth = twin.pockets[pocket].mouth_mm                     # where the twin's switch trips on a lodged card
        assert full < m._mouth(pocket) < mouth
        assert min(m._mouth(pocket) - full, mouth - m._mouth(pocket)) >= 0.6     # [derived] 0.65 mm at a 6.0 mm rise
    if rise == 6.0:
        assert pickplace.IN_MOUTH_MM > twin.pockets[REJECT].mouth_mm             # one figure for every pocket would miss a tray jam
    twin.visible_printing = lambda: None                          # to the reject tray, and it lodges there
    twin.force_next("jam")
    with pytest.raises(Stop) as stop:
        m.intake(A)
    assert stop.value.kind == "jam" and m.state == "JAMMED" and REJECT in m.suspect


# ---- everything at once ----------------------------------------------------------------------------------

def soak(seed, cards=300, retrievals=15, noise=0.0, reader=None, wrong=0.0, reread=False, physical=False, sure_wrong=0.0,
         correct=0.0, repeat=None):
    """As simulation/twin/soak.py, driven by this state machine: a person clears every jam and the planner
    stand-in files only onto pockets that are not suspect. Then every suspect pocket is re-verified.

    `reader` = (name_only, none): an ICD-06 stand-in at the station that answers `name_only` and `none` at those
    rates, on its own random stream (the twin's faults draw the same as without it). Its `name_only` best guess is the
    true printing, with one other candidate, so the catalog-against-twin check still compares printings; a wrong
    best guess is a printing for the person to pick, not a card in the wrong place. `m.queue_after_filing` counts
    `review_queue` by outcome once filing ends, and `m.filed` the cards catalogued then (T-0085).

    `wrong` (T-0193): the share of `name_only` answers whose best guess is not the true printing (the true one is
    second in the list), drawn on a third random stream so that `wrong=0` changes nothing. Then a later `exact` read
    of that card (a re-verify, a found card) has to match it by its candidates: `option_diff` and `ledger` check it.
    `reread`: once the rest is done, the person takes the retrieved cards (checkout) and feeds them back (returns), then
    every storage pocket holding cards is re-verified (an audit), so every card is photographed a second time.
    `physical` (T-0241): the other candidate is a printing that is itself in the wall (`partner`: p0 with p1, p2 with p3,
    ...), not a "-other" printing that never exists. A wrong best guess is then a printing other cards really are, read
    `exact` when they come back, and an exact card of it may be lost or checked out at the same time.
    `twin.wrong_guesses` counts the `name_only` answers whose best guess was wrong. `m.created_as` (T-0280) is the true
    printing of the physical card each catalog card was made for, read from the twin when the card row is created;
    `wrong_settles(m)` compares the settles against it.

    A person's answers (T-0451), all three on random streams of their own, so that without them nothing changes:
    `sure_wrong`: the share of `exact` answers that name the other candidate, a mistake no Review entry shows. `correct`: once
    filing ends a person looks at every stored card that was not read as `exact` and right, and names this share of them
    (`answer`); `m.answers` is what he said, by catalog card. `repeat`: the chance that a card photographed before is read exactly
    as it was the last time it could be read; None: every photograph is a fresh draw. `twin.readings` keeps, by the `uid` of the physical card,
    every reading of it, for `judge_answers`."""
    twin = Twin(params=P.Params(faults=P.ASSUMED_RATES, seed=seed, touch_noise_mm=noise), layout=P.ENCLOSED_LAYOUT)
    if reader is not None:
        rng, oracle, (p_name, p_none) = random.Random(1000 + seed), twin.visible_printing, reader
        guess = random.Random(2000 + seed)
        twin.wrong_guesses = 0
        slip, again = random.Random(3000 + seed), random.Random(4000 + seed)
        twin.readings = {}
        def station():
            seen, draw = oracle(), rng.random()
            twin.last_seen = seen                                 # ground truth for `m.created_as`, never read by the service
            twin.last_uid = twin.held[0].uid if seen else None
            said = twin.readings.setdefault(twin.last_uid, [])
            before = [r for r in said if r["id"]]
            fresh = answer(seen, draw)
            if before and repeat is not None and again.random() < repeat:
                fresh = dict(before[-1])
            said.append(fresh)
            return fresh
        def answer(seen, draw):
            if seen is None or draw < p_none:
                return {"outcome": "none", "id": None, "candidates": []}
            if draw < p_none + p_name:
                ids = [seen, partner(seen) if physical else seen + "-other"]
                if wrong and guess.random() < wrong:
                    ids.reverse()                                 # the best guess is the other printing
                    twin.wrong_guesses += 1
                return {"outcome": "name_only", "id": ids[0], "confidence": 0.5, "candidates": ids}
            if sure_wrong and slip.random() < sure_wrong:
                seen = partner(seen) if physical else seen + "-other"
            return {"outcome": "exact", "id": seen, "confidence": 0.9, "candidates": [seen]}
        twin.visible_printing = station
    m = Machine(twin)
    record_creation(twin, m)
    count_unread(m)
    m.answers, m.returned = {}, set()                             # `returned`: the `uid`s of the cards fed back in
    storage = [p.pocket_id for p in twin.pockets.values() if p.role == "storage"]

    def person():
        if m.state == "JAMMED":
            twin.clear_jam(m._inflight()["at_pocket"], "top")
            m.jam_cleared("top")

    def attempt(job):
        try:
            job()
        except Stop:
            person()

    reserve = storage[-3:]                                        # the planner keeps a few pockets empty for re-verifying

    def pick_pockets():
        ok = [p for p in storage[:-3] if p not in m.suspect and m._count(p) < 60]
        return twin.rng.sample(ok, 2)

    for batch in range(0, cards, 50):
        m.tray_opened(INPUT)
        twin.load(INPUT, [f"p{i % 97}" for i in range(batch, batch + 50)])     # some printings repeat
        m.tray_closed(INPUT)
        guard = 0
        while twin.pockets[INPUT].stack and guard < 400:
            guard += 1
            attempt(lambda: m.intake(*pick_pockets()))
    m.queue_after_filing = Counter(r[0] for r in m.db.execute("SELECT outcome FROM review_queue"))
    m.filed = m.db.execute("SELECT COUNT(*) FROM placement").fetchone()[0]
    if correct:
        person_names_cards(m, storage, correct, random.Random(5000 + seed))
    for card_id in range(5, 5 + retrievals * 7, 7):
        attempt(lambda: m.retrieve(card_id))
    wrong_unmarked = set(catalog.diff(twin, m.db)) - m.suspect
    marked = len(m.suspect)

    def empties(pocket):
        """Empty, trusted pockets to re-verify `pocket` onto: the scratch pockets and the reserve first, then any other
        empty storage pocket. A re-verify that stops leaves its hold doubted with cards on it (T-0291), and a planner may
        use any empty pocket it trusts (section 6); with only the five, a few stopped jobs used them all up."""
        return [p for p in (S1, S2, *reserve, *storage) if p != pocket and p not in m.suspect and m._count(p) == 0]

    def check(pocket) -> bool:
        """Re-verify `pocket`; a stopped one that can go on comes first when `pocket` is one of its three, as the job runner has
        it (`jobs.checking`, T-0306). False: there are no two empty pockets for it."""
        kept, free = pickplace.resumable(m.db), empties(pocket)
        if kept and pocket in kept:
            m.resumed = getattr(m, "resumed", 0) + 1
            m.reverify(*kept)
        elif len(free) < 2:
            return False
        else:
            m.reverify(pocket, hold=free[0], spare=free[1])
        return True

    def clear_doubt():
        for _ in range(6):                                        # a re-verify can itself fault; go round again
            for pocket in sorted(m.suspect - {INPUT}):
                for _ in range(3):                                # a jam interrupts it; the person clears it and it carries on
                    try:
                        if pocket not in m.suspect or not check(pocket) or pocket not in m.suspect:
                            break
                    except Stop:
                        person()
    clear_doubt()
    if reread:
        back = [c for (c,) in m.db.execute("SELECT card_id FROM placement WHERE pocket_id = ? ORDER BY position DESC", (OUTPUT,))]
        m.tray_opened(OUTPUT)
        with m.db:
            for c in back:
                m._move(c, "checkout", OUTPUT, None, "taken")
        catalog.rebuild_placement(m.db)
        returned = list(twin.pockets[OUTPUT].stack)
        m.returned = {card.uid for card in returned}
        twin.pockets[OUTPUT].stack.clear()
        m.tray_closed(OUTPUT)
        m.tray_opened(INPUT)
        twin.pockets[INPUT].stack.extend(returned)                # the same physical cards, so the twin's `uid`s stay (T-0451)
        m.tray_closed(INPUT)
        guard = 0
        while twin.pockets[INPUT].stack and guard < 100:
            guard += 1
            attempt(lambda: m.intake(*pick_pockets()))
        for pocket in storage:
            for _ in range(3):
                if not m._count(pocket):
                    break
                try:
                    check(pocket)
                    break
                except Stop:
                    person()
        clear_doubt()                                             # what the re-reads themselves left in doubt
    return twin, m, wrong_unmarked, marked


def record_creation(twin, m) -> None:
    """Keep `m.created_as`: catalog card id to the true printing of the physical card it was made for (T-0280). A card row
    is made in the cycle whose photo the station just took, so the twin's `last_seen` (set by the soak's station, else
    read from the twin's oracle) is that card. Ground truth for the judge only."""
    m.created_as, m.made_for = {}, {}                              # `made_for`: the twin's `uid` of that card (T-0451)
    real = m._new_card
    def new_card(printing, confidence, candidates=None, why=None):
        card_id = real(printing, confidence, candidates, why)
        m.created_as[card_id] = getattr(twin, "last_seen", None)
        m.made_for[card_id] = getattr(twin, "last_uid", None)
        return card_id
    m._new_card = new_card


# Where the pockets' cards no reading took went, at the floors that read a card as `none` (T-0532); the first can only be that card.
UNREAD = ("one, at the place of the only `none`", "that, but a card more or fewer was read", "one, the `none` at another place", "several cards or several `none`")


def count_unread(m) -> None:
    """Keep `m.unread`: at each floor, the cards of the pocket that no reading took although a reading was `none`, by UNREAD. And `m.given`:
    [right, wrong], whether each such card of the first kind was made for the printing the unread card really is."""
    m.unread, m.given = Counter(), [0, 0]
    real = m._rematch
    def rematch(start, job):
        there = {c for c, in m.db.execute("SELECT card_id FROM placement")}
        now_is = real(start, job)
        none = [r for r in m.reads if r["printing"] is None]
        left = set(start) - {now_is.get(r["card"], r["card"]) for r in m.reads if r["printing"] is not None}
        if none and left:
            card = min(left)
            at = len(start) - 1 - start.index(card)
            kind = (3 if len(left) > 1 or len(none) > 1 else 2 if none[0]["place"] != at else
                    1 if len(m.reads) != len(start) or card not in there else 0)
            m.unread[UNREAD[kind]] += len(left)
            if kind == 0:
                m.given[m.created_as[card] != m.created_as[none[0]["card"]]] += 1
        return now_is
    m._rematch = rematch


def person_names_cards(m, storage, share, rng) -> None:
    """A person names `share` of the stored cards the camera did not read as `exact` and right, each as what it is (the row
    `corrections.py` writes). `m.answers`: card id to the printing said."""
    for card_id, printing, outcome in m.db.execute(
            f"SELECT card_id, scryfall_id, outcome FROM card_identity JOIN placement USING (card_id) "
            f"WHERE pocket_id IN ({','.join('?' * len(storage))}) ORDER BY card_id", storage).fetchall():
        true = m.created_as[card_id]
        if (printing, outcome) != (true, "exact") and rng.random() < share:
            with m.db:
                m._printing_row(true)
                m.db.execute("INSERT INTO ident_log (ts, card_id, scryfall_id, source, printing_sure) VALUES ('t', ?, ?, 'user', 1)",
                             (card_id, true))
            m.answers[card_id] = true


def _settle_rows(m) -> list:
    """Every settle (ICD-05 3.4): a `vision` row with `printing_sure` 1 written on a card whose identity until then was
    `name_only` (the row just before it on that card has `printing_sure` 0). (card_id, printing) each."""
    return m.db.execute(
        "SELECT b.card_id, b.scryfall_id FROM ident_log a JOIN ident_log b ON b.card_id = a.card_id AND b.seq > a.seq "
        "WHERE a.printing_sure = 0 AND b.printing_sure = 1 AND b.source = 'vision' "
        "AND NOT EXISTS (SELECT 1 FROM ident_log c WHERE c.card_id = a.card_id AND c.seq > a.seq AND c.seq < b.seq)").fetchall()


def settles(m) -> int:
    return len(_settle_rows(m))


def wrong_settles(m) -> int:
    """Settles that named the wrong printing (T-0280): the printing settled is not the true printing of the physical card
    that catalog card was made for (`m.created_as`). A settle is final, the card leaves the review queue: a wrong one is
    silent."""
    return sum(1 for card_id, printing in _settle_rows(m) if printing != m.created_as.get(card_id))


def partner(printing: str) -> str:
    """The soak's second printing of a name that is also in the wall (T-0241): p0 and p1, p2 and p3, ... The soak
    loads p0 to p96, so p96's partner p97 never exists and stays a printing only on paper."""
    n = int(printing[1:])
    return f"p{n ^ 1}"


def option_diff(twin, db) -> dict:
    """`catalog.diff`, except that a card matches the true printing when it is any of the card's `card_option` printings
    (a `name_only` card with a wrong best guess is a printing for a person to pick, not a card in the wrong place)."""
    options: dict[int, set] = {}
    for card_id, printing in db.execute("SELECT card_id, scryfall_id FROM card_option"):
        options.setdefault(card_id, set()).add(printing)
    truth, out = twin.printings(), {}
    for pocket_id, stack in catalog.replay(db).items():
        pocket = twin.pockets[pocket_id]
        if pocket.role == "input":
            continue
        t = truth.get(pocket_id, [])
        if len(stack) != len(t) or any(p not in options.get(c, {None}) for c, p in zip(stack, t)):
            out[pocket_id] = (stack, t)
    for pocket_id, t in truth.items():
        if t and twin.pockets[pocket_id].role != "input" and pocket_id not in catalog.replay(db):
            out[pocket_id] = ([], t)
    return out


# The first three are ICD-05 3.4's ambiguous cases; the last is the one known gap of the floor's match (STATE_MACHINE.md section 9).
# Two more were closed by T-0499 and count as wrong now: a card made by its own reading while its row was lent to another, and a card
# listed in another's place because the reading of a third was `none` and not kept.
CAUSES = ("read as none", "read in a new way", "out with another", "check never gone on with")


def judge_answers(twin, m) -> tuple[Counter, list[str]]:
    """What became of the cards after a person's answers (T-0451), against the twin: `answered`; `undone`: answered cards of
    the catalog that are no longer that printing for sure; `displaced`: answered cards that the catalog has where a card of another printing lies;
    `twice`: cards in the machine whose first row is missing or checked out, so that they have another one. The last two are
    also counted by cause (CAUSES), looked for on the card itself and on the card it changed places with: a photograph nothing could
    be read from; one that shares no printing with any before it, names a wrong one surely for the first time, or is the
    first sure right one after a sure mistake nobody corrected; two cards fed back together after both were out; and a re-verify that stopped and was never gone on with, whose cards were then checked where its hold had
    them, in the order one reading at a time had given them. Second: a line for each case with none of them, and for each pocket with more or fewer cards than its
    trusted catalog says. All of those are wrong."""
    found, bad = Counter({k: 0 for k in ("answered", "undone", "displaced", "twice", *CAUSES)}), []
    ident = {c: (p, o) for c, p, o in m.db.execute("SELECT card_id, scryfall_id, outcome FROM card_identity")}
    gone = {c for (c,) in m.db.execute("SELECT card_id FROM move_log WHERE kind = 'remove'")}
    row_at = {(p, i): c for p, stack in catalog.replay(m.db).items() for i, c in enumerate(stack)}
    card_at = {(p.pocket_id, i): card for p in twin.pockets.values() if p.role != "input" for i, card in enumerate(p.stack)}
    answered = {m.made_for[c] for c in m.answers}
    true = {m.made_for[c]: m.created_as[c] for c in m.made_for}
    place, lies = {c: at for at, c in row_at.items()}, {card.uid: at for at, card in card_at.items()}

    def cause(uids):
        for uid in uids:
            said = [r["candidates"] for r in twin.readings.get(uid, [])]
            if [] in said and len(said) > 1:
                return CAUSES[0]
            slip = [len(ids) == 1 and ids != [true.get(uid)] for ids in said]      # a sure mistake, which nobody may have put right
            if any(k and ids not in said[:k] and (set(ids).isdisjoint(sum(said[:k], [])) or slip[k]
                                                  or len(ids) == 1 and uid not in answered and any(slip[:k]))
                   for k, ids in enumerate(said)):
                return CAUSES[1]
        return CAUSES[2] if len(uids & m.returned) > 1 else None

    def count(kind, card_id, others):
        uid = m.made_for[card_id]
        why = cause({uid, *others} - {None})
        if why is None and kind == "displaced":
            moves = m.db.execute("SELECT reason, from_pocket, to_pocket FROM move_log WHERE card_id = ? AND reason != 'rematch' ORDER BY seq", (card_id,)).fetchall()
            if any(a[0] == b[0] == "reverify" and a[2] == b[1] for a, b in zip(moves, moves[1:])):   # off the hold by a check of the hold
                why = CAUSES[3]
        found.update([kind, why] if why else [kind])
        if why is None:
            read = {u: [r["candidates"] for r in twin.readings.get(u, [])] for u in (uid, *others)}
            bad.append(f"{kind} without a cause: card {card_id}, {m.created_as[card_id]}, physical card {uid}; readings {read}")

    for p in twin.pockets.values():
        listed = sum(1 for at in row_at if at[0] == p.pocket_id)
        if p.role != "input" and p.pocket_id not in m.suspect and listed != len(p.stack):
            bad.append(f"pocket {p.pocket_id} is trusted with {listed} cards and holds {len(p.stack)}")
    for card_id, said in m.answers.items():
        if card_id in gone:
            bad.append(f"answered card {card_id} was removed")
            continue
        found["answered"] += 1
        if ident[card_id] != (said, "exact"):
            found["undone"] += 1
            bad.append(f"card {card_id} is {ident[card_id]}, a person said {said}")
        here = card_at.get(place.get(card_id))
        if here and here.printing != said:
            count("displaced", card_id, {here.uid, m.made_for.get(row_at.get(lies.get(m.made_for[card_id])))})
    for card_id in sorted(ident.keys() - place.keys() - gone):
        at = lies.get(m.made_for[card_id])
        if at:                                                    # the card itself is in the machine, under another row
            count("twice", card_id, {m.made_for.get(row_at.get(at))})
    return found, bad


def ledger(twin, m) -> dict:
    """Cards the catalog has against cards there are (T-0193). `phantom_missing`: rows in ICD-05's `missing` view beyond
    the cards the twin really lost; `duplicates`: catalogued cards, removed ones left out (T-0451), beyond the physical cards that have left the feed
    tray (each was catalogued once); `open_checkouts`: checkouts never closed by a return; `none_on_reject`: cards with
    no identity on the reject tray. A card read a second time as `none` cannot be matched to anything: a returned one
    leaves its checkout open, a re-verified one leaves its catalog row `missing` when the floor is reached, and either
    is a second card on the reject tray until a person names it in the review queue. So with the matching right,
    `duplicates == phantom_missing + open_checkouts <= none_on_reject`; `queued`: `review_queue` at the end."""
    q = lambda sql: m.db.execute(sql).fetchone()[0]
    physical = twin.count() - len(twin.pockets[INPUT].stack)        # count() includes held and lost cards
    return dict(phantom_missing=q("SELECT COUNT(*) FROM missing") - len(twin.lost),
                duplicates=q("SELECT COUNT(*) FROM card WHERE card_id NOT IN (SELECT card_id FROM move_log WHERE kind = 'remove')") - physical,
                open_checkouts=q("SELECT COUNT(*) FROM checkout"),
                none_on_reject=q(f"SELECT COUNT(*) FROM review_queue WHERE pocket_id = {m.reject} AND outcome = 'none'"),
                queued=q("SELECT COUNT(*) FROM review_queue"))


@pytest.mark.parametrize("seed", range(8))
def test_soak_nothing_wrong_goes_unmarked_and_reverify_clears_everything(seed):
    twin, m, wrong_unmarked, marked = soak(seed)
    kinds = [e[0] for e in twin.events]
    assert kinds.count("double") > 0 and kinds.count("missed") > 0
    assert wrong_unmarked == set()                                # before re-verify: every wrong pocket was marked
    assert twin.count() == 300 and not twin.lost
    assert m.suspect == set()                                     # after: no doubt left
    assert catalog.diff(twin, m.db) == {}                         # and the catalog matches the machine, card for card
    assert m.db.execute("SELECT COUNT(*) FROM placement").fetchone()[0] == 300 - len(twin.pockets[INPUT].stack)


def test_soak_with_name_only_readings_files_them_and_lists_them_for_review():
    """About half the cards come back `name_only` (CI on scans, TH-R2b): every one is filed in storage, none goes to
    the reject tray, and each is in the review queue once filing ends (T-0085)."""
    twin, m, wrong_unmarked, _ = soak(0, cards=100, retrievals=3, noise=0.03, reader=(0.504, 0.011))
    q = m.queue_after_filing
    assert 35 <= q["name_only"] <= 65 and q["none"] <= 5
    on_tray = m.db.execute("SELECT COUNT(*) FROM placement p JOIN card_identity i ON i.card_id = p.card_id "
                           "WHERE p.pocket_id = ? AND i.outcome = 'name_only'", (REJECT,)).fetchone()[0]
    assert on_tray == 0 and wrong_unmarked == set()


@pytest.mark.parametrize("seed", range(4))
def test_soak_with_wrong_best_guesses_catalogues_twice_only_cards_read_as_none(seed):
    """T-0193: half the `name_only` best guesses are wrong [assumed]. Every pocket ends right by candidates, and every
    card catalogued twice is a card the station could not read at all the second time (`none`, on the reject tray for
    a person; its first row stays missing or checked out until the person names it), never a wrong best guess."""
    twin, m, _, _ = soak(seed, cards=150, retrievals=6, noise=0.03, reader=(0.504, 0.011), wrong=0.5, reread=True)
    assert twin.count() == 150 and not twin.lost
    assert m.suspect == set() and set(option_diff(twin, m.db)) <= {REJECT}
    book = ledger(twin, m)
    assert book["duplicates"] == book["phantom_missing"] + book["open_checkouts"] <= book["none_on_reject"]


@pytest.mark.parametrize("seed", range(4))
def test_soak_with_wrong_best_guesses_that_are_printings_in_the_wall_keeps_the_ledger(seed):
    """T-0241: as above, but the wrong best guess is a printing other cards in the wall really are (`partner`), so an
    exact copy of it can be lost or checked out when it comes back read exact. Every catalogued card beyond the physical
    ones is a row left missing or checked out (nothing is catalogued twice silently), and the wall ends without doubt.
    Since T-0499 those rows are all cards read `none`, as above: a `name_only` reading whose wrong best guess is an exact card in
    the same pocket takes that card, but the true copy, read exact next, gets it back at the floor."""
    twin, m, _, _ = soak(seed, cards=150, retrievals=6, noise=0.03, reader=(0.504, 0.011), wrong=0.5, reread=True,
                         physical=True)
    assert twin.count() == 150 and not twin.lost and twin.wrong_guesses > 0
    assert m.suspect == set()
    book = ledger(twin, m)
    assert book["duplicates"] == book["phantom_missing"] + book["open_checkouts"] <= book["none_on_reject"]
    assert judge_answers(twin, m)[1] == []
    assert settles(m) > 0 and wrong_settles(m) == 0                # T-0280: no settle names the wrong printing


@pytest.mark.parametrize("repeat", [1.0, 0.8])
@pytest.mark.parametrize("seed", range(4))
def test_soak_with_a_persons_answers_keeps_every_answer_and_loses_no_card(seed, repeat):
    """T-0451: a person names every stored card that was misread or not read surely, and the camera repeats itself. No answer is
    undone, and every card with a second row has one of the known causes (`judge_answers`). While the camera always repeats itself
    an answered card is also listed exactly where it lies. CI's `soak` job plays 40 seeds of 300 cards (`soak_report.py answers`)."""
    twin, m, _, _ = soak(seed, cards=150, retrievals=6, noise=0.03, reader=(0.504, 0.011), wrong=0.5, reread=True,
                         physical=True, sure_wrong=0.1, correct=1.0, repeat=repeat)
    found, bad = judge_answers(twin, m)
    assert bad == [] and found["answered"] > 50 and found["undone"] == 0 and m.suspect == set()
    book = ledger(twin, m)
    assert book["duplicates"] == book["phantom_missing"] + book["open_checkouts"]
    if repeat == 1.0:
        assert found["displaced"] == 0


# ---- every motion error during recovery, start-up and restart ends in FAULT (task T-0141) -----------------------

def broken_switch(twin):
    """A cup switch that never trips, every time (until the test puts `twin.touch` back)."""
    real = twin.touch
    def never(*args):
        twin._probe_failed(NO_TRIGGER)                            # the twin's own failure: nothing moves until HOME
    twin.touch = never
    return real


def home_fails_once(twin):
    twin.fail_next("home", HOME_NO_TRIGGER)                       # ICD-03 section 3 b: Klipper switches the motors off


def held_in_fault():
    """A transfer A -> B stopped in FAULT by a switch that failed over B, card `b` still on the cup."""
    twin, m = filed(["a", "b"])
    m.hook = lambda name: twin.force_next("no_trigger") if name == "carrying" else None
    with pytest.raises(Stop):
        m.transfer(A, B)
    m.hook = lambda name: None
    assert m.state == "FAULT" and [c.printing for c in twin.held] == ["b"]
    return twin, m


def consistent_with_card_held(twin, m):
    """The catalog still has `b` on A; the journal says it is being carried A -> B; the twin has it on the cup."""
    j = m._inflight()
    assert j and j["phase"] == "carrying" and (j["src"], j["dst"]) == (A, B)
    assert [c.printing for c in twin.held] == ["b"] and twin.pump
    assert m.db.execute("SELECT pocket_id FROM placement WHERE card_id = ?", (j["card_id"],)).fetchone()[0] == A


def test_a_fault_cleared_with_the_switch_still_broken_ends_in_fault_again_with_the_card_held():
    twin, m = held_in_fault()
    real = broken_switch(twin)
    assert m.fault_cleared() is None                              # no exception reaches the person's button
    assert m.state == "FAULT" and m.fault == "switch_failed"
    assert m.trace[-1] == ("RECOVER", "switch_failed", "FAULT")
    assert ("TO_DST", "motion_error", "RECOVER") in m.trace[m.trace.index(("FAULT", "person_repaired", "RECOVER")):]
    consistent_with_card_held(twin, m)
    twin.touch = real                                             # now it really is fixed
    result = m.fault_cleared()
    assert result["dst"] == B and twin.printings() == {A: ["a"], B: ["b"]} and catalog.diff(twin, m.db) == {}


def test_a_restart_with_the_switch_still_broken_comes_up_in_fault():
    twin, m = held_in_fault()
    real = broken_switch(twin)
    m2 = Machine(twin, m.db)                                      # does not raise
    assert m2.state == "FAULT" and m2.fault == "switch_failed"
    assert m2.trace[0] == ("BOOT", "journal_found", "RECOVER") and ("RECOVER", "switch_failed", "FAULT") == m2.trace[-1]
    consistent_with_card_held(twin, m2)
    twin.touch = real
    assert m2.fault_cleared()["dst"] == B and catalog.diff(twin, m2.db) == {}


def test_a_restart_in_fault_with_the_switch_working_again_finishes_the_move():
    """Judgment call (finding T-0141): FAULT is not kept across a restart. The restart's own recovery finds the card on
    the cup and finishes the move without asking, as after any service restart, because a broken switch or a failed
    HOME is found again by the restart itself (the two tests above and below)."""
    twin, m = held_in_fault()
    m2 = Machine(twin, m.db)
    assert m2.state == "IDLE" and ("RECOVER", "card_still_held", "CARRY") in m2.trace
    assert twin.printings() == {A: ["a"], B: ["b"]} and catalog.diff(twin, m2.db) == {}


def test_a_home_that_fails_at_start_up_ends_in_fault():
    twin = Twin(params=P.Params(faults=P.FaultRates()), layout=P.ENCLOSED_LAYOUT)
    twin.load(INPUT, ["a"])
    home_fails_once(twin)
    m = Machine(twin)                                             # does not raise
    assert m.state == "FAULT" and m.fault == "home_failed" and m.trace == [("BOOT", "home_failed", "FAULT")]
    assert m.fault_cleared() is None and m.state == "IDLE" and twin.homed
    m.intake(A)
    assert catalog.diff(twin, m.db) == {}


def test_a_home_that_fails_after_a_loose_card_is_confirmed_ends_in_fault():
    twin, m = filed(["a", "b"])
    def drop(name):
        if name == "carrying":
            twin.lost.extend(twin.held); twin.held = []
    m.hook = drop
    with pytest.raises(Stop):
        m.transfer(A, B)
    m.hook = lambda name: None
    home_fails_once(twin)
    m.loose_resolved()                                            # does not raise
    assert m.state == "FAULT" and m.fault == "home_failed" and m.trace[-1] == ("LOOSE", "home_failed", "FAULT")
    assert m._inflight() is None and catalog.diff(twin, m.db) == {}   # the person's answer is kept
    assert m.fault_cleared() is None and m.trace[-1] == ("RECOVER", "nothing_in_flight", "IDLE")


def test_recovery_that_keeps_failing_stops_in_fault_with_the_card_held():
    twin, m = held_in_fault()
    real, refusals = twin.goto_pocket, []
    def refused(pocket):                                          # the same refusal, every time
        refusals.append(pocket)
        raise MotionError("E_HEAD_DOWN")
    twin.goto_pocket = refused
    assert m.fault_cleared() is None
    assert m.state == "FAULT" and m.fault == "recovery_failed" and len(refusals) == pickplace.RECOVER_TRIES
    assert m.trace[-2:] == [("TO_DST", "motion_error", "RECOVER"), ("RECOVER", "recovery_failed", "FAULT")]
    consistent_with_card_held(twin, m)
    twin.goto_pocket = real
    assert m.fault_cleared()["dst"] == B and catalog.diff(twin, m.db) == {}


def test_stop_now_restarts_a_controller_whose_recovery_keeps_being_refused():
    """The way out a person has when `recovery_failed` comes back (ICD-04 section 2c, T-0302). Answering it sends no restart,
    because the firmware reads `ready`; Stop now and then `fault_cleared` do, so a refusal that lives in the firmware's
    memory ends there. The held card drops and is asked about, as after any Stop now; nothing is lost from the catalog."""
    twin, m = held_in_fault()
    real, log = twin.goto_pocket, sent(twin)
    def refused_until_restarted(pocket):
        if "RESTART" not in log:
            raise MotionError("E_HEAD_DOWN")
        return real(pocket)
    twin.goto_pocket = refused_until_restarted
    for _ in range(2):                                            # looking and answering again changes nothing
        assert m.fault_cleared() is None and m.fault == "recovery_failed" and "RESTART" not in log
        consistent_with_card_held(twin, m)
    m.stop()
    assert m.state == "FAULT" and m.fault == "stopped" and not twin.held
    settle(twin, m)
    assert "RESTART" in log and m.state == "IDLE" and m._inflight() is None and catalog.diff(twin, m.db) == {}


def test_a_refusal_while_recovery_searches_for_the_card_searches_again():
    twin, m = filed(["a", "b"])
    cut_at(m, twin, "carrying", "corridor")                       # the card falls into no pocket
    with pytest.raises(PowerCut):
        m.transfer(A, B)
    real, calls = twin.goto_pocket, []
    def once(pocket):
        calls.append(pocket)
        if len(calls) == 1:
            raise MotionError("E_HEAD_DOWN")                      # refused (ICD-03 section 3a) during the first probe
        real(pocket)
    twin.goto_pocket = once
    m2 = Machine(twin, m.db)                                      # does not raise
    assert ("RECOVER", "motion_error", "RECOVER") in m2.trace and m2.state == "LOOSE"
    m2.loose_resolved()
    assert m2.state == "IDLE" and catalog.diff(twin, m2.db) == {}


# ---- a touch that lies between two answers is repeated (T-0430) --------------------------------------------------

def touches_off(monkeypatch, pocket, *offs):
    """The next touches of `pocket`, by any `Machine`, read off by `offs` in turn, then right again. Returns the readings made."""
    read, made, left = Machine._read_touch, [], list(offs)
    def off(m, at):
        measured = read(m, at)
        if at == pocket:
            measured += left.pop(0) if left else 0.0
            made.append(measured)
        return measured
    monkeypatch.setattr(Machine, "_read_touch", off)
    return made


HALF = pickplace.T / 2


def test_the_limits_for_a_clear_answer_leave_room_for_neither():
    assert pickplace.CLEAR_MM == pytest.approx(pickplace.MISMATCH_MM / 2)
    assert pickplace.CLEAR_MM < pickplace.SETTLED_MM < pickplace.MISMATCH_MM < pickplace.T / 2


@pytest.mark.parametrize("end", (A, B))
@pytest.mark.parametrize("offs,doubted,touches", [((0.07,), False, 1), ((HALF,), False, 3), ((HALF,) * 3, True, 3)])
def test_a_recovery_touch_between_two_answers_is_repeated_and_then_doubted(end, offs, doubted, touches, monkeypatch):
    """The card fell in the corridor. A clear touch is made once; one half a card off is outvoted by two more; three that
    lie half a card off leave the pocket in doubt."""
    twin, m = filed(["a", "b", "c"])
    m.transfer(A, B)
    cut_at(m, twin, "carrying", "corridor")
    with pytest.raises(PowerCut):
        m.transfer(A, B)
    made = touches_off(monkeypatch, end, *offs)
    m2 = Machine(twin, m.db)
    assert m2.state == "LOOSE" and len(made) == touches
    assert m2.suspect == ({end} if doubted else set())
    m2.loose_resolved()
    assert catalog.diff(twin, m2.db) == {}
    assert m2.expected(end) == pytest.approx(sum(made) / touches)


@pytest.mark.parametrize("offs,suspect,touches", [((HALF,), {B}, 3), ((HALF,) * 3, {A, B}, 3)])
def test_the_check_of_a_double_touches_again_between_two_answers(offs, suspect, touches, monkeypatch):
    twin, m = filed(["a", "b", "c"])
    twin.load(B, ["z"])                                           # the surprise is B's: A lost its one card
    made = []
    m.hook = lambda name: made.append(touches_off(monkeypatch, A, *offs)) if name == "released" else None
    m.transfer(A, B)
    assert len(made[0]) == touches and m.suspect == suspect and m.state == "IDLE"
    assert (("CONFIRM", "source_unclear", "IDLE") in m.trace) == (A in suspect)


@pytest.mark.parametrize("end", (A, B))
def test_a_motion_error_in_the_added_touch_of_recovery_starts_recovery_again(end, monkeypatch):
    twin, m = filed(["a", "b"])
    cut_at(m, twin, "carrying", "corridor")
    with pytest.raises(PowerCut):
        m.transfer(A, B)
    made = touches_off(monkeypatch, end, HALF)
    fail_at(twin, "touch", 1 if end == A else 2, "E_NOT_HOMED")  # the second touch of that pocket
    m2 = Machine(twin, m.db)
    assert ("RECOVER", "motion_error", "RECOVER") in m2.trace and m2.state == "LOOSE" and len(made) == 2
    m2.loose_resolved()
    assert m2.suspect == set() and catalog.diff(twin, m2.db) == {}


def test_a_motion_error_in_the_added_touch_of_a_doubles_check_leaves_both_in_doubt(monkeypatch):
    twin, m = filed(["a", "b", "c"])
    twin.force_next("double")
    def released(name):
        if name == "released":
            touches_off(monkeypatch, A, HALF)
            fail_at(twin, "touch", 1, "E_NOT_HOMED")
    m.hook = released
    m.transfer(A, B)
    assert ("CONFIRM", "motion_error", "RECOVER") in m.trace and m.state == "IDLE" and m.suspect == {A, B}


@pytest.mark.parametrize("dz", (-0.45, -HALF, HALF, 0.45))
def test_a_tray_that_is_a_new_seat_and_was_never_lowered_onto_is_touched_once(dz, monkeypatch):
    """Its height answers nothing, so there is nothing to make clear (T-0347)."""
    twin, m, w, feed = calibrated_wall(["a", "b"], columns=2)
    m.intake(A), m.intake(A)
    reseat(twin, m, m.output, dz)
    cut_at(m, twin, "carrying", "corridor")
    with pytest.raises(PowerCut):
        m.transfer(A, m.output, "deliver")
    made = touches_off(monkeypatch, m.output)
    m2 = Machine(twin, m.db)
    assert m2.state == "LOOSE" and len(made) == 1


@pytest.mark.parametrize("offs,doubted", [((-HALF,), False), ((-HALF,) * 3, True)])
def test_a_tray_the_card_was_set_down_on_is_touched_again_against_that_touch(offs, doubted, monkeypatch):
    twin, m, w, feed = calibrated_wall(["a", "b"], columns=2)
    m.intake(A), m.intake(A)
    reseat(twin, m, m.output, 0.3)
    cut_at(m, twin, "released")
    with pytest.raises(PowerCut):
        m.transfer(A, m.output, "deliver")
    made = touches_off(monkeypatch, m.output, *offs)
    m2 = Machine(twin, m.db)
    assert len(made) == 3 and m2.suspect == ({m2.output} if doubted else set())
    assert m2.state == ("LOOSE" if doubted else "IDLE")


# ---- no answer from the firmware: a timeout, a dropped connection, anything else (task T-0149) -------------------

LINK_COMMANDS = ("home", "goto_pocket", "goto_station", "touch", "grip", "release", "lift", "lights")
# Not `vacuum_ok`: the vacuum sensor is on the Pi's I2C bus (ICD-03 section 2) and still answers when Moonraker does not.
# A failed sensor read is `sensor_failed` (T-0156), tested below.


class Link:
    """Moonraker stops answering. While `down`, each command named raises `error` (the service's own timeout per
    command, a dropped websocket, anything that is not the firmware's reply) and does nothing on the twin; `up()`
    brings it back. Installed over whatever the twin's methods are at the time."""

    def __init__(self, twin, error=None, names=LINK_COMMANDS):
        self.down, self.error, self.calls = False, error or TimeoutError("no answer from Moonraker in 30 s"), []
        for name in names:
            real = getattr(twin, name)
            def guarded(*args, _real=real, _name=name, **kwargs):
                if self.down:
                    self.calls.append(_name)
                    raise self.error
                return _real(*args, **kwargs)
            setattr(twin, name, guarded)

    def drop(self, error=None):
        self.down, self.error = True, error or self.error

    def up(self):
        self.down = False


def test_no_answer_to_the_home_at_start_up_ends_in_fault():
    twin = Twin(params=P.Params(faults=P.FaultRates()), layout=P.ENCLOSED_LAYOUT)
    twin.load(INPUT, ["a"])
    link = Link(twin)
    link.drop()
    m = Machine(twin)                                             # does not raise
    assert m.state == "FAULT" and m.fault == "link_lost" and m.trace == [("BOOT", "link_lost", "FAULT")]
    assert m.fault_cleared() is None                              # pressed too soon: still no answer, still FAULT
    assert m.state == "FAULT" and m.fault == "link_lost" and m.trace[-1] == ("RECOVER", "link_lost", "FAULT")
    link.up()
    assert m.fault_cleared() is None and m.state == "IDLE" and twin.homed
    m.intake(A)
    assert catalog.diff(twin, m.db) == {}


def test_a_dropped_connection_while_carrying_ends_in_fault_with_the_card_held():
    twin, m = filed(["a", "b"])
    link = Link(twin)
    m.hook = lambda name: link.drop(ConnectionResetError("websocket closed")) if name == "carrying" else None
    with pytest.raises(Stop) as stop:                             # Stop, never ConnectionResetError
        m.transfer(A, B)
    m.hook = lambda name: None
    assert stop.value.kind == "fault" and m.state == "FAULT" and m.fault == "link_lost"
    assert m.trace[-2:] == [("TO_DST", "motion_error", "RECOVER"), ("RECOVER", "link_lost", "FAULT")]
    consistent_with_card_held(twin, m)
    with pytest.raises(Stop) as stop:
        m.transfer(A, C)                                          # nothing starts until a person has looked
    assert stop.value.kind == "busy"
    assert m.fault_cleared() is None and m.state == "FAULT"      # the connection is still down
    consistent_with_card_held(twin, m)
    link.up()
    result = m.fault_cleared()                                    # works once the transport is back
    assert result["dst"] == B and ("RECOVER", "card_still_held", "CARRY") in m.trace
    assert twin.printings() == {A: ["a"], B: ["b"]} and catalog.diff(twin, m.db) == {} and m.suspect == set()


def test_a_restart_with_no_answer_comes_up_in_fault_with_the_journal_kept():
    twin, m = filed(["a", "b"])
    def crash(name):
        if name == "carrying":
            raise PowerCut                                        # the service dies; pump and firmware carry on
    m.hook = crash
    with pytest.raises(PowerCut):
        m.transfer(A, B)
    link = Link(twin)
    link.drop()
    m2 = Machine(twin, m.db)                                      # does not raise
    assert m2.state == "FAULT" and m2.fault == "link_lost"
    assert m2.trace == [("BOOT", "journal_found", "RECOVER"), ("RECOVER", "link_lost", "FAULT")]
    consistent_with_card_held(twin, m2)
    link.up()
    assert m2.fault_cleared()["dst"] == B and catalog.diff(twin, m2.db) == {}


def test_no_answer_to_the_home_after_an_idle_park_ends_in_fault():
    twin, m = filed(["a", "b"])
    twin.wait(P.IDLE_TIMEOUT_S + 1)                               # ICD-03 section 4: parked, motors off
    link = Link(twin, names=("home",))
    link.drop()
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)
    assert stop.value.kind == "fault" and m.state == "FAULT" and m.fault == "link_lost" and link.calls == ["home"]
    assert m.trace[-2:] == [("TO_SRC", "motion_error", "RECOVER"), ("RECOVER", "link_lost", "FAULT")]
    assert m._inflight() is None                                  # nothing was gripped
    link.up()
    assert m.fault_cleared() is None and m.trace[-1] == ("RECOVER", "nothing_in_flight", "IDLE")
    m.transfer(A, B)
    assert catalog.diff(twin, m.db) == {}


def test_any_other_exception_from_a_command_is_no_answer_too():
    twin, m = filed(["a", "b"])
    real = twin.touch
    def broken(*args, **kwargs):                                  # not the firmware's answer: a bug in the client, say
        twin.touch = real
        raise RuntimeError("unexpected reply")
    twin.touch = broken
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)                                          # at the source: nothing gripped
    assert stop.value.kind == "fault" and m.fault == "link_lost"
    assert m.trace[-2:] == [("TO_SRC", "motion_error", "RECOVER"), ("RECOVER", "link_lost", "FAULT")]
    m.fault_cleared()
    m.transfer(A, B)
    assert catalog.diff(twin, m.db) == {}


def test_no_answer_to_the_home_after_a_loose_card_is_confirmed_ends_in_fault():
    twin, m = filed(["a", "b"])
    def drop(name):
        if name == "carrying":
            twin.lost.extend(twin.held); twin.held = []
    m.hook = drop
    with pytest.raises(Stop):
        m.transfer(A, B)
    m.hook = lambda name: None
    link = Link(twin, error=OSError("network is unreachable"))
    link.drop()
    m.loose_resolved()                                            # does not raise
    assert m.state == "FAULT" and m.fault == "link_lost" and m.trace[-1] == ("LOOSE", "link_lost", "FAULT")
    assert m._inflight() is None and catalog.diff(twin, m.db) == {}   # the person's answer is kept
    link.up()
    assert m.fault_cleared() is None and m.state == "IDLE"


def test_three_errors_in_a_row_count_the_one_that_started_recovery():
    """T-0141 counted RECOVER_TRIES errors after the first when recovery began from a cycle (4 in all) and RECOVER_TRIES
    when it began from a person's answer; both are RECOVER_TRIES now (T-0149)."""
    twin, m = filed(["a", "b"])
    real, refusals = twin.goto_pocket, []
    def refused(pocket):                                          # the same refusal, every time
        refusals.append(pocket)
        raise MotionError("E_HEAD_DOWN")
    m.hook = lambda name: setattr(twin, "goto_pocket", refused) if name == "carrying" else None
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)
    m.hook = lambda name: None
    assert stop.value.kind == "fault" and m.fault == "recovery_failed" and len(refusals) == pickplace.RECOVER_TRIES
    consistent_with_card_held(twin, m)
    twin.goto_pocket = real
    assert m.fault_cleared()["dst"] == B and catalog.diff(twin, m.db) == {}


def test_a_card_held_in_fault_stays_on_the_cup_with_the_pump_on_until_a_person_answers():
    """Judgment call (finding T-0149): no time limit. After every FAULT the head is at HOME over the well, or cannot
    be moved or reached at all, so releasing would drop the card into the base; holding it costs only pump running."""
    twin, m = filed(["a", "b"])
    link = Link(twin)
    m.hook = lambda name: link.drop() if name == "carrying" else None
    with pytest.raises(Stop):
        m.transfer(A, B)
    m.hook = lambda name: None
    sent = len(m.trace)
    twin.wait(12 * 3600)                                          # overnight: the firmware never parks with the pump on
    assert m.state == "FAULT" and len(m.trace) == sent and link.calls == ["goto_pocket"]   # the service sent nothing more
    assert twin.pump and [c.printing for c in twin.held] == ["b"] and twin.homed
    link.up()
    assert m.fault_cleared()["dst"] == B and catalog.diff(twin, m.db) == {}


def test_a_lodged_card_is_met_by_the_switch_with_or_without_expect():
    """T-0140 built the case; T-0137 closed it. The service sends no `EXPECT` yet, and its touch reads the lodged card
    at the mouth. Since T-0137 the same touch with `EXPECT` at the stored height does the same: the finding probe meets
    the card with the switch live, so nothing is driven into it and nothing reads like a failed switch."""
    twin, m = filed(["a", "b", "c"])
    twin.pockets[A].lodged.append(twin.pockets[A].stack.pop())
    touches = []
    real = twin.touch
    def touch(*args, **kwargs):
        touches.append((args, kwargs))
        return real(*args, **kwargs)
    twin.touch = touch
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)
    assert stop.value.kind == "jam_at_source" and touches and all(t == ((), {}) for t in touches)
    assert not re.search(r"touch\([^)]*expect", Path(pickplace.__file__).read_text())   # nowhere in the model yet
    twin.lift()
    assert real(expect=m.floors.z[A] + m.expected(A)) == pytest.approx(twin.pockets[A].mouth_mm)
    assert not twin.probe_locked and not [e for e in twin.events if "crash" in e[0]]


# ---- status reads, the Pi's sensors and cancellation (task T-0156) -------------------------------------------

class Fails:
    """One of the service's reads stops answering. Installed in front of the twin inside the service's own
    `motion.Link`, so the service reads through it and nothing else does. `fail(name, error, after=n)` makes reading
    `name` raise `error` after `n` more good reads, until `clear()`: a value such as `homed` raises as it is read, a
    method such as `tray_seated` as it is called."""

    def __init__(self, m):
        object.__setattr__(self, "twin", m.twin._twin)
        object.__setattr__(self, "failing", {})
        object.__setattr__(m.twin, "_twin", self)

    def fail(self, name, error, after=0):
        self.failing[name] = [error, after]

    def clear(self):
        self.failing.clear()

    def _check(self, name):
        rule = self.failing.get(name)
        if rule is None:
            return
        if rule[1] > 0:
            rule[1] -= 1
            return
        raise rule[0]

    def __getattr__(self, name):
        value = getattr(self.twin, name)
        if name not in self.failing:
            return value
        if callable(value):
            def call(*args, **kwargs):
                self._check(name)
                return value(*args, **kwargs)
            return call
        self._check(name)
        return value

    def __setattr__(self, name, value):
        setattr(self.twin, name, value)


def test_no_answer_to_the_homed_read_during_intake_ends_in_fault():
    """The reviewer's probe on #150: `toolhead.homed_axes` (ICD-03 section 2) times out as intake starts. It escaped
    raw, left the state at `TO_SRC`, and every later call answered `busy`."""
    twin, m = setup(["a", "b"])
    reads = Fails(m)
    reads.fail("homed", TimeoutError("no answer from Moonraker in 30 s"))
    with pytest.raises(Stop) as stop:                             # Stop, never TimeoutError
        m.intake(A)
    assert stop.value.kind == "fault" and m.state == "FAULT" and m.fault == "link_lost"
    assert m.trace[-2:] == [("TO_SRC", "motion_error", "RECOVER"), ("RECOVER", "link_lost", "FAULT")]
    assert m._inflight() is None and not twin.held
    with pytest.raises(Stop) as stop:
        m.intake(A)
    assert stop.value.kind == "busy"
    reads.clear()
    assert m.fault_cleared() is None and m.state == "IDLE"
    m.intake(A); m.intake(A)
    assert twin.printings() == {A: ["b", "a"]} and catalog.diff(twin, m.db) == {}


def test_no_answer_to_the_touch_height_read_with_a_card_held_ends_in_fault():
    """`_CC.touch_z` (ICD-03 section 2) cannot be read after the touch over the destination."""
    twin, m = filed(["a", "b"])
    reads = Fails(m)
    m.hook = lambda name: reads.fail("last_probe_z", ConnectionResetError("websocket closed")) if name == "over_dst" else None
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)
    m.hook = lambda name: None
    assert stop.value.kind == "fault" and m.state == "FAULT" and m.fault == "link_lost"
    assert m.trace[-2:] == [("TO_DST", "motion_error", "RECOVER"), ("RECOVER", "link_lost", "FAULT")]
    consistent_with_card_held(twin, m)
    reads.clear()
    assert m.fault_cleared()["dst"] == B
    assert twin.printings() == {A: ["a"], B: ["b"]} and catalog.diff(twin, m.db) == {} and m.suspect == set()


@pytest.mark.parametrize("error, cause, raised", [
    (OSError("GPIO read failed"), "sensor_failed", Stop),
    (asyncio.CancelledError(), "cancelled", asyncio.CancelledError),
])
def test_a_tray_switch_read_that_raises_ends_in_fault(error, cause, raised):
    twin, m = filed(["a", "b"])
    reads = Fails(m)
    reads.fail("tray_seated", error)
    with pytest.raises(raised):
        m.transfer(A, B)
    assert m.state == "FAULT" and m.fault == cause and m.trace[-1] == ("IDLE", cause, "FAULT")
    assert m._inflight() is None and not twin.held and m.cancel is None
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)
    assert stop.value.kind == "busy"
    reads.clear()
    assert m.fault_cleared() is None and m.state == "IDLE"
    m.transfer(A, B)
    assert catalog.diff(twin, m.db) == {}


def test_a_tray_switch_read_that_raises_with_a_tray_already_open_ends_in_fault():
    twin, m = filed(["a", "b"])
    twin.pull_tray(INPUT)
    reads = Fails(m)
    reads.fail("tray_seated", OSError("GPIO read failed"), after=1)   # the feed tray reads open, the next switch raises
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)
    assert stop.value.kind == "fault" and m.fault == "sensor_failed"
    assert m.trace[-2:] == [("IDLE", "tray_open", "TRAY_OPEN"), ("TRAY_OPEN", "sensor_failed", "FAULT")]
    reads.clear()
    twin.push_tray(INPUT)
    assert m.fault_cleared() is None and m.state == "IDLE"
    m.transfer(A, B)
    assert catalog.diff(twin, m.db) == {}


def test_the_camera_raising_at_the_station_with_the_card_held_ends_in_fault():
    """The reviewer's second probe on #150: `visible_printing` (ICD-06) raises at `STATION` with the card held."""
    twin, m = setup(["a", "b"])
    reads = Fails(m)
    reads.fail("visible_printing", RuntimeError("camera: no frame"))
    with pytest.raises(Stop) as stop:
        m.intake(A)
    assert stop.value.kind == "fault" and m.state == "FAULT" and m.fault == "sensor_failed"
    assert m.trace[-2:] == [("STATION", "motion_error", "RECOVER"), ("RECOVER", "sensor_failed", "FAULT")]
    j = m._inflight()
    assert j["phase"] == "carrying" and j["scryfall_id"] is None and j["card_id"] is None
    assert len(twin.held) == 1 and twin.pump and not twin.lit       # the lights went off; the card stays on the cup
    held = twin.held[0].printing
    reads.clear()
    result = m.fault_cleared()                                    # photographed again, then filed
    assert result["dst"] == A and result["printing"] == held
    assert catalog.diff(twin, m.db) == {} and m.suspect == set()


def test_the_vacuum_read_raising_over_the_destination_ends_in_fault():
    """The vacuum sensor is on the Pi's I2C bus (ICD-03 section 2): a failed read is `sensor_failed`, not `link_lost`."""
    twin, m = filed(["a", "b"])
    reads = Fails(m)
    m.hook = lambda name: reads.fail("vacuum_ok", OSError("I2C bus error")) if name == "carrying" else None
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)
    m.hook = lambda name: None
    assert stop.value.kind == "fault" and m.fault == "sensor_failed"
    assert m.trace[-2:] == [("TO_DST", "motion_error", "RECOVER"), ("RECOVER", "sensor_failed", "FAULT")]
    consistent_with_card_held(twin, m)
    assert m.fault_cleared() is None and m.fault == "sensor_failed"   # still failing: recovery reads it first
    consistent_with_card_held(twin, m)
    reads.clear()
    assert m.fault_cleared()["dst"] == B and catalog.diff(twin, m.db) == {}


def test_a_cancelled_command_ends_in_fault_and_the_cancellation_reaches_the_caller():
    """The reviewer saw the state wedged at `TO_DST`: `asyncio.CancelledError` is a `BaseException` and passed every
    `except Exception`. Judgment call (finding T-0156): stop in `FAULT` (`cancelled`) with the journal kept, then
    let the cancellation go on, so the cancelled task ends cancelled and the machine is left where a person or the
    app can resume it."""
    twin, m = filed(["a", "b"])
    real = twin.goto_pocket
    def cancelled(pocket):
        twin.goto_pocket = real
        raise asyncio.CancelledError()
    m.hook = lambda name: setattr(twin, "goto_pocket", cancelled) if name == "carrying" else None
    with pytest.raises(asyncio.CancelledError):
        m.transfer(A, B)
    m.hook = lambda name: None
    assert m.state == "FAULT" and m.fault == "cancelled" and m.cancel is None
    assert m.trace[-2:] == [("TO_DST", "motion_error", "RECOVER"), ("RECOVER", "cancelled", "FAULT")]
    consistent_with_card_held(twin, m)
    with pytest.raises(Stop) as stop:
        m.transfer(A, C)
    assert stop.value.kind == "busy"
    assert m.fault_cleared()["dst"] == B
    assert twin.printings() == {A: ["a"], B: ["b"]} and catalog.diff(twin, m.db) == {}


def test_a_cancelled_photo_is_still_a_cancellation_when_the_lights_fail_to_switch_off():
    """Review of T-0156: the station's `finally: lights(False)` replaced a cancellation with the lights' own error when
    both failed, and the job ended `link_lost` with the cancellation lost. The first error now wins (T-0174)."""
    twin, m = setup(["a"])
    real_read, real_lights = twin.visible_printing, twin.lights
    def cancelled():
        twin.visible_printing = real_read
        raise asyncio.CancelledError()
    def dead(on):
        if on:
            return real_lights(on)
        twin.lights = real_lights
        raise TimeoutError("no answer")
    twin.visible_printing, twin.lights = cancelled, dead
    with pytest.raises(asyncio.CancelledError):
        m.intake(A)
    assert m.state == "FAULT" and m.fault == "cancelled" and m.cancel is None


def test_a_cancelled_job_in_an_asyncio_task_ends_cancelled():
    """The same, from a real task: the task reports cancelled, not failed, and the machine is in `FAULT`."""
    twin, m = filed(["a", "b"])
    real = twin.lift
    def cancelled():
        twin.lift = real
        raise asyncio.CancelledError()
    m.hook = lambda name: setattr(twin, "lift", cancelled) if name == "gripped" else None

    async def job():
        m.transfer(A, B)

    async def main():
        task = asyncio.ensure_future(job())
        await asyncio.wait([task])
        return task.cancelled()

    assert asyncio.run(main()) is True
    m.hook = lambda name: None
    assert m.state == "FAULT" and m.fault == "cancelled" and m._inflight()["phase"] == "picking"
    assert m.fault_cleared() is None and m.trace[-1] == ("RECOVER", "card_at_source", "IDLE")   # the lift never ran
    assert twin.printings() == {A: ["a", "b"]} and catalog.diff(twin, m.db) == {}


def test_a_cancelled_home_at_start_up_ends_in_fault_and_a_restart_comes_up():
    twin = Twin(params=P.Params(faults=P.FaultRates()), layout=P.ENCLOSED_LAYOUT)
    twin.load(INPUT, ["a"])
    made = []
    class Kept(Machine):
        def _startup(self):
            made.append(self)
            super()._startup()
    real = twin.home
    def cancelled():
        twin.home = real
        raise asyncio.CancelledError()
    twin.home = cancelled
    with pytest.raises(asyncio.CancelledError):
        Kept(twin)
    m = made[0]
    assert m.state == "FAULT" and m.fault == "cancelled" and m.trace == [("BOOT", "cancelled", "FAULT")]
    m2 = Machine(twin, m.db)                                      # started again: nothing was in flight
    assert m2.state == "IDLE"
    m2.intake(A)
    assert catalog.diff(twin, m2.db) == {}


def test_a_cancelled_home_after_a_loose_card_is_confirmed_ends_in_fault():
    twin, m = filed(["a", "b"])
    def drop(name):
        if name == "carrying":
            twin.lost.extend(twin.held); twin.held = []
    m.hook = drop
    with pytest.raises(Stop):
        m.transfer(A, B)
    m.hook = lambda name: None
    link = Link(twin, error=asyncio.CancelledError())
    link.drop()
    with pytest.raises(asyncio.CancelledError):
        m.loose_resolved()
    assert m.state == "FAULT" and m.fault == "cancelled" and m.trace[-1] == ("LOOSE", "cancelled", "FAULT")
    assert m._inflight() is None and catalog.diff(twin, m.db) == {}
    link.up()
    assert m.fault_cleared() is None and m.state == "IDLE"


def test_no_answer_to_the_touch_after_a_jam_is_cleared_ends_in_fault():
    """`jam_cleared` under link loss (the review of #150 read it only)."""
    twin, m = filed(["a", "b"])
    twin.force_next("jam")
    with pytest.raises(Stop):
        m.transfer(A, B)
    twin.clear_jam(B, "top")
    link = Link(twin)
    link.drop()
    m.jam_cleared("top")                                          # does not raise
    assert m.trace[-2:] == [("JAMMED", "motion_error", "RECOVER"), ("RECOVER", "link_lost", "FAULT")]
    assert m.fault == "link_lost" and m._inflight() is None
    assert catalog.diff(twin, m.db) == {} and m.suspect == {B}    # logged as the person said; not confirmed by a touch
    link.up()
    assert m.fault_cleared() is None and m.trace[-1] == ("RECOVER", "nothing_in_flight", "IDLE")
    m.reverify(B)
    assert m.suspect == set() and catalog.diff(twin, m.db) == {}


def test_no_answer_to_the_confirming_touch_ends_in_fault_with_both_pockets_suspect():
    """`_confirm_double` under link loss (the review of #150 read it only). The move itself was logged before."""
    twin, m = filed(["a", "b", "c"])
    twin.force_next("double")
    link = Link(twin, names=("goto_pocket",))
    m.hook = lambda name: link.drop() if name == "released" else None
    result = m.transfer(A, B)                                     # c and b go together; the touch at A gets no answer
    m.hook = lambda name: None
    assert result["delta"] == 1
    assert m.trace[-2:] == [("CONFIRM", "motion_error", "RECOVER"), ("RECOVER", "link_lost", "FAULT")]
    assert m.fault == "link_lost" and m._inflight() is None and m.suspect == {A, B}
    link.up()
    assert m.fault_cleared() is None and m.state == "IDLE"
    m.reverify(B); m.reverify(A)
    assert m.suspect == set() and catalog.diff(twin, m.db) == {}


# ---- the wall's columns (ADR-0027 sections 6 and 7, T-0170; STATE_MACHINE.md section 11) -----------------------------

import wall  # noqa: E402


def by_column(columns=3, cards=(), noise=0.0, calibrated=None, build=None, seed=0):
    """A machine on a wall numbered by column (ADR-0027, ICD-01 section 2), the enclosed layout renumbered for it. The
    service's own calibration job runs (T-0226); `calibrated`, a list, is given the pockets of each job."""
    w = P.Wall(columns, "column")
    twin = Twin(params=P.Params(faults=P.FaultRates(), touch_noise_mm=noise, seed=seed), layout=P.ENCLOSED_LAYOUT, wall=w,
                build=build, build_seed=seed)
    feed = w.from_icd01(INPUT)
    twin.load(feed, list(reversed(cards)))
    m = Machine(twin)
    watch(m, [] if calibrated is None else calibrated)
    return twin, m, w, feed


def watch(m, asked):
    """Record the pockets of every calibration job `m` runs, and run it."""
    job = m.calibrate
    m.calibrate = lambda pockets: (asked.append(None if pockets is None else list(pockets)), job(pockets))[1]
    return asked


def placement(m):
    return dict(m.db.execute("SELECT card_id, pocket_id FROM placement"))


def change_wall(twin, m, act):
    """A person adds or takes a column (ADR-0027 section 3): the retriever parked, the cap off, the cover loop open."""
    m.add_column()
    m.cover_opened()
    out = act()
    return out, m.cover_closed()


def test_start_up_counts_the_columns_and_carries_on_when_they_match():
    twin, m = setup([])
    assert m.trace[:2] == [("BOOT", "journal_empty", "WALL"), ("WALL", "wall_counted", "IDLE")]
    assert m.wall_notice["event"] == "first" and m.wall_known and twin.events[-1][0] == "measure_wall"
    for n, pockets in ((2, 17), (3, 29), (4, 41)):                # ADR-0027 section 7
        _, mw, _, _ = by_column(n)
        status = mw.wall_status()
        assert status["columns"] == n and status["capacity"]["storage_pockets"] == pockets
        assert status["capacity"]["cards"] == 100 * pockets and status["capacity"]["planned"] == int(85 * pockets)
        assert [c["state"] for c in status["column_states"]] == ["ready"] * n
        assert mw.count_wall()["event"] == "same" and mw.trace[-2:] == [("IDLE", "count_wall", "WALL"), ("WALL", "wall_counted", "IDLE")]


def test_the_service_counts_as_the_twin_and_the_adr_do():
    for travel in [None, 420.0, 427.9, 428.1, 438.0, 448.0, 448.2, 546.0, 654.25, 870.0, 880.5, 1086.0, 1300.0]:
        try:
            want = P.columns_from_travel(travel)
        except ValueError:
            want = None
        try:
            got = wall.columns_from_travel(travel)
        except wall.WallError:
            got = None
        assert got == want, travel
    assert [wall.pocket_id(c, k, r, lv) for c, k, r, lv in [(0, 0, 0, 0), (1, 2, 1, 1), (3, 2, 1, 1)]] == \
           [P.Wall(4, "column").pocket_id(3 * c + k, r, lv) for c, k, r, lv in [(0, 0, 0, 0), (1, 2, 1, 1), (3, 2, 1, 1)]]


def test_adding_a_column_keeps_every_filed_card_at_its_id():
    asked = []
    twin, m, w, feed = by_column(3, ["a", "b", "c"], calibrated=asked)
    early, late = w.pocket_id(3, 0, 1), w.pocket_id(7, 1, 0)     # column 1 top, column 2 bottom
    m.intake(early), m.intake(late), m.intake(late)
    before, ids = placement(m), sorted(p.pocket_id for p in twin.pockets.values())
    _, notice = change_wall(twin, m, twin.add_column)
    assert notice["event"] == "more" and notice["added"] == [3] and placement(m) == before
    assert sorted(p.pocket_id for p in twin.pockets.values())[:len(ids)] == ids    # the twin agrees: nothing renumbered
    assert asked == [sorted(wall.column_pockets(3) + wall.third_pockets(2))]     # ADR-0027 Amendment 1
    assert ("WALL", "columns_checked", "IDLE") in m.trace and wall.states(m.db)[3] == "ready" and m.suspect == set()
    status = m.wall_status()
    assert status["columns"] == 4 and status["capacity"]["storage_pockets"] == 41 and status["capacity"]["filed"] == 3
    twin.load(feed, ["d"])
    assert m.intake(48)["dst"] == 48 and catalog.diff(twin, m.db) == {}


def test_a_new_column_that_is_not_bare_leaves_that_pocket_suspect():
    twin, m, w, _ = by_column(2)
    def add_with_a_card():
        twin.add_column()
        twin.load(30, ["stray"])                                  # column 2, someone's card left in the new bin
    change_wall(twin, m, add_with_a_card)
    assert m.suspect == {30} and m.db.execute("SELECT cause FROM pocket_state WHERE pocket_id = 30").fetchone()[0] == "wall_changed"
    assert wall.states(m.db)[2] == "ready" and m.wall_status()["capacity"]["storage_pockets"] == 29


def test_until_a_new_column_is_checked_nothing_is_filed_there():
    twin, m, w, feed = by_column(2, ["a"])
    m.add_column()
    m.cover_opened()
    twin.add_column()
    m.must_home = True
    job = m.calibrate
    def stops(pockets):
        raise pickplace.calibration.CalibrationStopped(25, "no land within the reach")
    m.calibrate = stops                                           # the check starts by itself and its calibration stops
    m.count_wall()
    assert m.trace[-1] == ("WALL", "calibration_stopped", "IDLE") and "pocket 25" in m.calibration_error
    assert wall.states(m.db)[2] == "uncalibrated" and 25 in m.unusable
    with pytest.raises(Stop) as stop:
        m.intake(25)
    assert stop.value.kind == "column" and m.trace[-1] == ("IDLE", "refused_column", "IDLE")
    assert m.wall_status()["capacity"]["storage_pockets"] == 17
    m.calibrate = job
    m.check_columns()
    assert m.intake(25)["dst"] == 25 and catalog.diff(twin, m.db) == {}


def test_a_column_taken_off_keeps_its_cards_as_not_connected_and_takes_them_back():
    twin, m, w, feed = by_column(3, ["a", "b"])
    far = w.pocket_id(8, 0, 1)                                    # column 2
    m.intake(far), m.intake(far)
    before = placement(m)
    taken, notice = change_wall(twin, m, twin.remove_column)
    assert notice["absent"] == [2] and notice["ask_which"] == [] and placement(m) == before   # nothing dropped
    assert wall.states(m.db)[2] == "absent" and far in m.unusable
    status = m.wall_status()
    assert status["columns"] == 2 and status["not_connected"] == 2 and status["capacity"]["storage_pockets"] == 17
    with pytest.raises(Stop) as stop:
        m.transfer(far, w.pocket_id(3, 0, 1), force=True)        # not even a forced move
    assert stop.value.kind == "column" and m.trace[-1] == ("IDLE", "refused_column", "IDLE")
    _, notice = change_wall(twin, m, lambda: twin.add_column(taken))
    assert notice["returned"] == [2] and wall.states(m.db)[2] == "ready" and m.suspect == set()
    assert placement(m) == before and catalog.diff(twin, m.db) == {}


def test_a_middle_column_taken_is_asked_for_and_the_catalog_follows():
    twin, m, w, feed = by_column(4, ["a", "b", "c"])
    two, three = w.pocket_id(6, 0, 1), w.pocket_id(9, 0, 1)       # same pocket of columns 2 and 3
    m.intake(two), m.intake(three), m.intake(three)
    taken, notice = change_wall(twin, m, lambda: twin.remove_column(2))
    assert notice["absent"] == [3] and notice["ask_which"] == [2, 3]
    assert set(wall.column_pockets(2)) <= m.suspect and m.wall_status()["ask_which"] == [2, 3]
    moved = m.column_answer("taken", 2)                           # ICD-04 2b: the shifted pockets are touched at once
    assert moved == wall.column_pockets(2) and ("IDLE", "check_columns", "WALL") in m.trace[-4:]
    assert [r[0] for r in m.db.execute("SELECT reason FROM move_log WHERE kind = 'correction'")] == ["column_shift"] * 4
    assert m.suspect == set() and m.check_columns() == [] and m.wall_status()["ask_which"] == []
    assert catalog.diff(twin, m.db) == {} and m.wall_status()["not_connected"] == 1   # card "a" waits in the absent end
    change_wall(twin, m, lambda: twin.add_column(taken))         # put back at the right-hand end (ADR-0027 section 3)
    assert wall.states(m.db)[3] == "ready" and m.suspect == set() and catalog.diff(twin, m.db) == {}


def test_a_column_gone_for_good_makes_its_cards_missing_and_its_place_new_again():
    twin, m, w, feed = by_column(3, ["a"])
    far = w.pocket_id(8, 1, 0)
    m.intake(far)
    change_wall(twin, m, twin.remove_column)
    gone = m.column_answer("gone")
    assert len(gone) == 1 and m.db.execute("SELECT reason FROM missing").fetchall() == [("column_gone",)]
    assert wall.states(m.db)[2] == "gone" and m.wall_status()["columns"] == 2
    _, notice = change_wall(twin, m, twin.add_column)             # a new, empty column in its place
    assert notice["added"] == [2] and wall.states(m.db)[2] == "ready" and m.suspect == set()


def test_a_column_emptied_by_the_service_comes_off_with_nothing_in_it():
    twin, m, w, feed = by_column(3, ["a", "b", "c"])
    far, near = w.pocket_id(8, 0, 1), w.pocket_id(6, 1, 0)        # two pockets of column 2
    m.intake(far), m.intake(far), m.intake(near)
    assert m.empty_column(2) == 3 and catalog.diff(twin, m.db) == {}
    assert all(not m._count(p) for p in wall.column_pockets(2))
    assert twin.x_mm > 0.0                                        # where the last card went: the cart may reach into the column beside it
    m.take_column_off(2)
    assert twin.x_mm == 0.0 and m.parked and m.taking_off == 2 and m.state == "IDLE"
    m.cover_opened()
    twin.remove_column()
    notice = m.cover_closed()
    assert notice["absent"] == [2] and m.wall_status()["not_connected"] == 0
    twin2, m2, w2, _ = by_column(3, ["a"])
    m2.intake(w2.pocket_id(8, 0, 1))
    for p in m2.db.execute("SELECT pocket_id FROM pocket WHERE role = 'storage' AND column_no < 2").fetchall():
        m2._mark(p[0], "height_mismatch")                         # nowhere trusted to put the card
    with pytest.raises(Stop) as stop:
        m2.empty_column(2)
    assert stop.value.kind == "wall_full" and catalog.diff(twin2, m2.db) == {}

def test_a_wall_that_cannot_be_counted_ends_in_fault_until_it_can():
    twin = Twin(params=P.Params(faults=P.FaultRates()), layout=P.ENCLOSED_LAYOUT)
    twin.wall_closed = False                                      # the end cap is off: no trip (ADR-0027 section 6)
    m = Machine(twin)
    assert m.state == "FAULT" and m.fault == "wall_count" and m.trace[-1] == ("WALL", "wall_count", "FAULT") and m.wall_error
    twin.wall_closed = True
    m.fault_cleared()
    assert m.state == "IDLE" and m.wall_known and m.trace[-1] == ("WALL", "wall_counted", "IDLE")
    twin.seams_mm[0] = 15.0                                       # a joint 15 mm apart: no whole number of columns
    m.cover_opened()
    m.cover_closed()
    assert m.state == "FAULT" and m.fault == "wall_count" and "whole column count" in m.wall_error   # the firmware's words (T-0229)


def test_a_change_of_width_on_a_catalog_numbered_by_row_is_a_fault():
    twin = Twin(params=P.Params(faults=P.FaultRates()), layout=P.ENCLOSED_LAYOUT, wall=P.Wall(3, "row"))
    m = Machine(twin)                                             # the twin's default until T-0177, and still offered
    assert m.state == "IDLE"                                      # at its own width it carries on
    change_wall(twin, m, twin.remove_column)
    assert m.state == "FAULT" and m.fault == "wall_count" and "by row" in m.wall_error


def test_a_home_or_a_count_that_fails_when_the_cover_closes_ends_in_fault():
    twin, m, _, _ = by_column(3)
    m.cover_opened()
    twin.fail_next("home", HOME_NO_TRIGGER)
    m.cover_closed()
    assert m.state == "FAULT" and m.fault == "home_failed" and m.trace[-1] == ("WALL", "home_failed", "FAULT")
    m.fault_cleared()
    assert m.state == "IDLE" and m.wall_known
    m.cover_opened()
    def no_answer():
        raise TimeoutError("Moonraker did not answer")
    twin.measure_wall = no_answer
    m.cover_closed()
    assert m.state == "FAULT" and m.fault == "link_lost" and m.trace[-1] == ("WALL", "link_lost", "FAULT")


def test_a_refusal_while_checking_a_new_column_rehomes_and_leaves_it_uncalibrated():
    """T-0226: the pockets to calibrate again (the new column's and the third pocket column before it, ADR-0027
    Amendment 1) are read from the catalog each time the check runs. Before, only `cover_closed` passed the third
    pocket column on, so a second check after a refusal, a re-home or a restart calibrated the new column alone."""
    asked = []
    twin, m, _, _ = by_column(2, calibrated=asked)
    want = sorted(wall.column_pockets(2) + wall.third_pockets(1))
    m.add_column()
    m.cover_opened()
    twin.add_column()
    twin.fail_next("goto_pocket", "E_NOT_HOMED")                  # the first touch after the calibration is refused
    m.cover_closed()
    assert asked == [want] and ("WALL", "motion_error", "RECOVER") in m.trace
    assert m.state == "IDLE" and wall.states(m.db)[2] == "uncalibrated"
    assert m.check_columns() == [] and asked == [want, want] and wall.states(m.db)[2] == "ready"
    twin2, m2, _, _ = by_column(2, calibrated=asked)              # the same, with the service restarted in between
    m2.add_column()
    m2.cover_opened()
    twin2.add_column()
    twin2.fail_next("goto_pocket", "E_NOT_HOMED")
    m2.cover_closed()
    assert wall.states(m2.db)[2] == "uncalibrated"
    restarted = []

    class Seen(Machine):
        def _calibrate(self, pockets):
            restarted.append(list(pockets))
            super()._calibrate(pockets)
    m3 = Seen(twin2, db=m2.db)                                    # start-up counts and checks the column by itself
    assert restarted == [want] and wall.states(m3.db)[2] == "ready" and m3.state == "IDLE"


# ---- the service's calibration job (ICD-03 section 6; T-0226) ------------------------------------------------------

import calibrate as CAL  # noqa: E402  the twin's job: its ground-truth judge `errors`, and BASE's errors below
import as_built  # noqa: E402
from dataclasses import replace as _replace  # noqa: E402

BUILT = _replace(as_built.ASSUMED, tray_mm=0.0)     # test_calibration.py's BASE: the assumed build, trays seated
WORST_MM = 0.5                                       # [derived from assumed] T-0131's bar, test_calibration.WORST_MM


def worst(twin, pockets=None):
    """Ground truth, for judging: the farthest any pocket (not the station) is from where the firmware now goes."""
    e = CAL.errors(twin)
    st = twin.layout.station[0]
    return max(v for p, v in e.items() if p != st and (pockets is None or p in pockets))


@pytest.mark.parametrize("columns", (2, 3, 4))
def test_the_service_calibrates_a_built_wall_through_its_motion_port(columns):
    """The service's job (`calibration.py`, ported from the twin's `calibrate.Job`) on walls built with the assumed
    errors, at two, three and four columns: every pocket within T-0131's 0.5 mm, each level
    raised to its highest wall top, the floors it touched empty in the floor table, and all of it kept across a
    restart (ICD-05 3.11)."""
    for seed in range(3):
        twin, m, w, _ = by_column(columns, noise=0.030, build=BUILT, seed=seed)
        rec = m.calibrate_wall(job_id="cal")
        assert m.trace[-2:] == [("IDLE", "calibrate", "WALL"), ("WALL", "calibrated", "IDLE")], (seed, m.calibration_error)
        assert worst(twin) <= WORST_MM, (columns, seed)
        assert set(rec["offsets"]) >= set(twin.pockets) and set(rec["level_dz"]) == {0, 1} and rec["r_eff"] > 0
        assert {k: round(v, 3) for k, v in twin.level_dz.items()} == rec["level_dz"]       # what the firmware holds
        assert {p: tuple(v) for p, v in twin.offsets.items()} == {p: tuple(v) for p, v in rec["offsets"].items()}
        storage = [p for p in twin.pockets.values() if p.role == "storage"]
        assert all(m.floors.z[p.pocket_id] == rec["floors"][p.pocket_id] for p in storage)
        again = Machine(twin, db=m.db)                             # a restart reads the floors back
        assert all(again.floors.z[p.pocket_id] == m.floors.z[p.pocket_id] for p in storage)
        assert again.calibration_record() == rec


@pytest.mark.parametrize("columns", (2, 3))
def test_a_new_column_and_the_pockets_its_rack_places_are_calibrated_where_they_really_are(columns):
    """ADR-0027 Amendment 1 on a built wall: the new column's bins sit off their drawing and its joint is 0.4 mm, which
    moves the third pocket column of the column before it as well (placed from the new base's rack). The check
    calibrates both, keeps the cup's radius and never lowers a level; every pocket ends within 0.5 mm."""
    asked = []
    twin, m, w, _ = by_column(columns, noise=0.030, build=BUILT, seed=1, calibrated=asked)
    m.calibrate_wall()
    before = m.calibration_record()
    m.add_column()
    m.cover_opened()
    twin.add_column()
    twin.seams_mm[columns - 1] = 0.4                              # the joint the new base makes with the column before
    for p in wall.column_pockets(columns):
        twin.misplaced[p] = (0.9, -0.6)                            # the new bins seated 0.9 mm right, 0.6 mm forward
    m.cover_closed()
    sub = sorted(wall.column_pockets(columns) + wall.third_pockets(columns - 1))
    assert asked[-1] == sub and wall.states(m.db)[columns] == "ready" and m.suspect == set()
    assert worst(twin) <= WORST_MM and worst(twin, sub) <= WORST_MM
    after = m.calibration_record()
    assert all(after["level_dz"][lv] >= before["level_dz"][lv] for lv in before["level_dz"])   # never lowered
    third = wall.third_pockets(columns - 1)[0]
    assert after["offsets"][third][0] - before["offsets"][third][0] == pytest.approx(0.4, abs=0.15)


def test_a_card_left_in_a_new_bin_is_not_taken_for_its_floor():
    """The calibration touches a new pocket's floor and the check then touches it for a bare floor (ICD-05 3.10). A
    card left there would read as the floor both times; the land beside it says how deep the floor really is."""
    twin, m, w, _ = by_column(2, noise=0.030, build=BUILT, seed=2)
    m.calibrate_wall()
    m.add_column()
    m.cover_opened()
    twin.add_column()
    twin.load(30, ["stray"])
    m.cover_closed()
    assert m.suspect == {30} and wall.states(m.db)[2] == "ready"
    tops = m.calibration_record()["tops"]
    assert m.floors.z[30] == pytest.approx(tops[30] - CAL.LAND_ABOVE_FLOOR, abs=1e-3)


def test_a_column_found_at_start_up_is_checked_by_itself():
    """ICD-04: the service starts `check_columns` "after a count that added or brought back a column": the start-up
    count too, not only the cover loop closing (T-0226)."""
    twin, m, w, _ = by_column(2)
    m.add_column()
    m.cover_opened()
    twin.add_column()                                             # added while the service was off
    m2 = Machine(twin, db=m.db)
    assert m2.trace[:4] == [("BOOT", "journal_empty", "WALL"), ("WALL", "wall_counted", "IDLE"),
                            ("IDLE", "check_columns", "WALL"), ("WALL", "columns_checked", "IDLE")]
    assert wall.states(m2.db)[2] == "ready" and m2.unusable == set()


def test_a_column_found_at_a_jobs_first_cycle_is_checked_before_the_cycle():
    """The cover loop's closing was not seen (the service counts at the job's first cycle instead, T-0170): the count
    that finds the new column checks it, and the job's card goes into it."""
    twin, m, w, feed = by_column(2, ["a"])
    m.add_column()
    m.cover_opened()
    twin.add_column()
    m.must_home = True
    out = m.intake(25)
    assert out["dst"] == 25 and ("WALL", "columns_checked", "IDLE") in m.trace and catalog.diff(twin, m.db) == {}


def test_the_question_which_column_was_taken_survives_a_restart():
    """`ask_which` is read from the catalog (ICD-05 3.10), not kept in memory: a service restarted between the
    question and the answer asks it again, takes the answer, and then stops asking (T-0226)."""
    twin, m, w, feed = by_column(4, ["a", "b", "c"])
    two, three = w.pocket_id(6, 0, 1), w.pocket_id(9, 0, 1)
    m.intake(two), m.intake(three), m.intake(three)
    taken, _ = change_wall(twin, m, lambda: twin.remove_column(2))
    m2 = Machine(twin, db=m.db)                                    # restarted: no notice in memory
    assert m2.wall_notice["event"] == "same" and m2.wall_status()["ask_which"] == [2, 3]
    m2.column_answer("put_back")                                   # nothing written: still asked
    assert m2.wall_status()["ask_which"] == [2, 3]
    m2.column_answer("taken", 2)
    assert m2.wall_status()["ask_which"] == [] and catalog.diff(twin, m2.db) == {}
    assert Machine(twin, db=m2.db).wall_status()["ask_which"] == []
    twin3, m3, _, _ = by_column(4)
    change_wall(twin3, m3, twin3.remove_column)
    m3.column_answer("taken", 3)                                   # the last one: nothing shifted, the question closes
    assert m3.wall_status()["ask_which"] == [] and Machine(twin3, db=m3.db).wall_status()["ask_which"] == []


# ---- the calibration job's floors, levels, stops and faults (ICD-05 3.11; T-0265) ---------------------------------

import math  # noqa: E402


def fail_at(twin, command, after, error):
    """The twin's own `fail_next(command, error)` armed just before the `after`+1-th `command` from now: nothing in the
    service is patched."""
    real, seen = twin._command, [0]
    def armed(name):
        if name == command:
            if seen[0] == after:
                twin._command = real
                twin.fail_next(command, error)
            seen[0] += 1
        real(name)
    twin._command = armed


def new_column_bins(twin, m):
    """A person adds a column with the service running: parked, cover loop open, the column on, nothing counted yet."""
    m.add_column()
    m.cover_opened()
    twin.add_column()


def test_the_floor_a_calibration_keeps_is_the_rule_icd05_states():
    """ICD-05 3.11, the schema comment on `floor_z` and `Machine.floor_from` state one rule (T-0265). Review of #300
    measured an occupied third pocket's floor go from -141.7936 to -141.7378 when a column was added: the land's own
    scatter had become the floor. It now stays as it was, to the digit, and moves only with a land moved further than
    TH-H1 (a bin taken off and seated again), at the depth the record gives."""
    twin, m, w, _ = by_column(2, ["a", "b", "c"], noise=0.030, build=BUILT, seed=1)
    m.calibrate_wall()
    p = next(q for q in wall.third_pockets(1) if twin.pockets[q].role == "storage")
    for _ in range(3):
        m.intake(p)
    before = m.calibration_record()
    new_column_bins(twin, m)
    m.cover_closed()
    after = m.calibration_record()
    assert wall.states(m.db)[2] == "ready" and p in [q for q in wall.third_pockets(1)]
    assert after["tops"][p] != before["tops"][p]                  # touched again: the land's scatter, under TH-H1
    assert abs(after["tops"][p] - before["tops"][p]) <= pickplace.MISMATCH_MM
    assert after["floors"][p] == before["floors"][p] == m.floors.z[p]           # rule 2: stays as it was
    assert Machine(twin, db=m.db).floors.z[p] == before["floors"][p]           # and across a restart
    top, floor, drawn = -100.0, -137.85, round(-100.0 - CAL.LAND_ABOVE_FLOOR, 4)
    empty = next(q for q in wall.column_pockets(0) if q in twin.pockets and twin.pockets[q].role == "storage" and not m._count(q))
    rules = [   # pocket, land, touched, earlier (top_z, floor_z, floor_top_z), want (floor_z, floor_top_z)
        (empty, top, drawn + 0.10, None, (drawn + 0.10, top)),    # 1: empty, touched within TH-H1 of the land: the touch
        (empty, top, drawn + 0.305, None, (drawn, top)),          # 1 fails (a card left in it), nothing earlier: 3
        (empty, top, None, None, (drawn, top)),                   # "No trigger", nothing earlier: 3
        (p, top, drawn, None, (drawn, top)),                      # cards in it, nothing earlier: 3, whatever the touch read
        (p, top + 0.10, None, (top, floor, top), (floor, top)),   # cards in it, land within TH-H1: 2, as it was
        (p, top + 0.40, None, (top, floor, top), (round(floor + 0.40, 4), top + 0.40)),   # land moved 0.4 mm: 2, moves
        (empty, top - 0.40, None, (top, floor, top), (round(floor - 0.40, 4), top - 0.40)),  # "No trigger", empty: 2 too
        (p, top + 0.20, None, (top + 0.10, floor, top), (round(floor + 0.20, 4), top + 0.20)),  # T-0268: against the
                                                                  # land the floor was set at, not the last top_z
        (p, top + 0.10, None, (top + 0.30, floor, top), (floor, top)),  # and held while within TH-H1 of that land
        (p, top + 0.10, None, (top, floor, None), (floor, top)),  # a row from before T-0268: its top_z stands in
        (p, None, None, (top, floor, top), (None, None)),         # no land: 4, the record's row is left as it is
    ]
    for pocket, t, touched, earlier, want in rules:
        got = m.floor_from(pocket, t, touched, earlier)
        assert [g is None for g in got] == [w is None for w in want], (pocket, t, touched, earlier, got)
        assert all(g == pytest.approx(w, abs=1e-9) for g, w in zip(got, want) if w is not None), (pocket, t, touched, earlier, got)


def test_a_land_that_creeps_less_than_th_h1_a_job_still_moves_the_floor():
    """Review of #309 (T-0268): rule 2 compared each job's land with the last job's `top_z`, which every job rewrites,
    so a land creeping +0.1 mm a job never moved the floor: after four jobs the kept depth read 38.2 mm against 37.8.
    It now compares with `floor_top_z`, the land the floor was set against, so the kept depth never drifts from the
    depth it was set at by more than TH-H1, however many jobs and however small each step. The same through a
    restart (the reference is in the record, not in memory) and for a record from before the column existed."""
    twin, m, w, _ = by_column(2, ["a", "b", "c"], noise=0.030, build=BUILT, seed=1)
    m.calibrate_wall()
    p = next(q for q in wall.column_pockets(0) if q in twin.pockets and twin.pockets[q].role == "storage")
    for _ in range(3):
        m.intake(p)
    top0, floor0 = m.calibration_record()["tops"][p], m.calibration_record()["floors"][p]
    depth0 = top0 - floor0

    def job(machine, land):                                       # one calibration that touched only p's land
        machine._keep(types.SimpleNamespace(offsets={}, tops={p: land}, floors={p: None}, level_dz={}, r_eff=math.nan))
        rec = machine.calibration_record()
        return rec["tops"][p] - rec["floors"][p], rec["floors"][p]

    for k in range(1, 9):
        if k == 5:
            m = Machine(twin, db=m.db)                            # restarted half-way: the reference is the record's
        depth, floor = job(m, round(top0 + 0.1 * k, 4))
        assert abs(depth - depth0) <= pickplace.MISMATCH_MM + 1e-9, (k, depth, depth0)
        assert m.floors.z[p] == floor
    assert floor > floor0 + 0.5                                   # it followed the land: 0.8 mm up, not held at floor0
    m.db.execute("UPDATE service_pocket_cal SET floor_top_z = NULL")   # a record from before T-0268: top_z stands in
    depth, _ = job(m, round(top0 + 0.1 * 9, 4))
    assert abs(depth - depth0) <= pickplace.MISMATCH_MM + 1e-9


def test_a_calibration_record_from_before_t0268_gains_its_floor_top_z_column():
    """`CREATE TABLE IF NOT EXISTS` adds no column to a table that is already there: the service adds `floor_top_z`."""
    twin = Twin(params=P.Params(faults=P.FaultRates()), layout=P.ENCLOSED_LAYOUT)
    db = catalog.new_db(twin.pockets.values())
    db.execute("DROP TABLE service_pocket_cal")
    line = next(x for x in pickplace.SERVICE_DDL.splitlines(keepends=True) if x.startswith("  floor_top_z REAL,"))
    db.executescript(pickplace.SERVICE_DDL.replace(line, ""))
    assert "floor_top_z" not in [r[1] for r in db.execute("PRAGMA table_info(service_pocket_cal)")]
    Machine(twin, db)
    assert "floor_top_z" in [r[1] for r in db.execute("PRAGMA table_info(service_pocket_cal)")]


def test_a_journal_from_before_t0347_gains_its_dst_h_column():
    """The service adds `dst_h` to a `service_inflight` that is already there, and a cycle in it is recovered as before."""
    twin, m = filed(["a", "b"])
    cut_at(m, twin, "released")
    with pytest.raises(PowerCut):
        m.transfer(A, B)
    m.db.execute("ALTER TABLE service_inflight DROP COLUMN dst_h")
    m.db.commit()
    m2 = Machine(twin, m.db)
    assert "dst_h" in [r[1] for r in m2.db.execute("PRAGMA table_info(service_inflight)")]
    assert m2.state == "IDLE" and catalog.diff(twin, m2.db) == {} and m2._count(B) == 1


def test_the_level_record_is_written_as_each_level_is_sent_so_a_later_partial_run_cannot_lower_it():
    """ICD-05 3.11: `service_level_cal` is written when a job sends `SET_LEVEL_OFFSET`, not when the job ends (T-0265).
    Stop now pressed as the second level is sent: the first is held by the firmware and by the record, the second by
    neither; `FAULT` (`stopped`), no restart until a person answers. A partial run afterwards never sends a level lower
    than the firmware holds. Before T-0265 the record here was `{}`."""
    twin, m, w, _ = by_column(2, noise=0.030, build=BUILT, seed=1)
    log = sent(twin)
    stop_now_at(twin, m, "set_level_offset", after=1)
    assert m.calibrate_wall() is None
    assert m.state == "FAULT" and m.fault == "stopped" and "RESTART" not in log and log[-1] == "set_level_offset"
    held = dict(twin.level_dz)
    assert list(held) == [0] and m.calibration_record()["level_dz"] == held
    assert Machine(twin, db=m.db).calibration_record()["level_dz"] == held  # kept, not only in memory (a new service reads it)
    settle(twin, m)
    assert m.state == "IDLE" and "RESTART" in log
    for column in (0, 1):                                          # each bottom bin alone: its own tops only
        m.calibrate_wall(pockets=[q for q in wall.column_pockets(column) if wall.level_of(q) == 0])
        assert m.trace[-1] == ("WALL", "calibrated", "IDLE"), m.calibration_error
        assert twin.level_dz[0] >= held[0] and m.calibration_record()["level_dz"][0] == twin.level_dz[0]


@pytest.mark.parametrize("how, cause", [("shutdown", "shutdown"), ("stop", "stopped")])
def test_a_shutdown_or_stop_now_in_a_columns_calibration_ends_in_fault_and_fault_cleared_checks_it_again(how, cause):
    """The real job, not a stand-in (T-0265): the firmware shuts down, or a person presses Stop now, on the tenth
    `CAL_TOUCH` of a new column's check. `FAULT` with that cause, nothing sent after the refused touch, the column
    `uncalibrated`. A person's `fault_cleared` restarts the firmware, homes, counts the wall again (a restart forgets the
    count) and checks the column again, whole, by itself."""
    asked = []
    twin, m, _, _ = by_column(2, calibrated=asked)
    want = sorted(wall.column_pockets(2) + wall.third_pockets(1))
    new_column_bins(twin, m)
    log = sent(twin)
    if how == "stop":
        stop_now_at(twin, m, "cal_touch", after=9)
    else:
        fail_at(twin, "cal_touch", 9, LOST_COMMS)
    m.cover_closed()
    assert m.state == "FAULT" and m.fault == cause and asked == [want], m.trace[-3:]
    assert log.count("cal_touch") == 10 and log[-1] == "cal_touch" and "RESTART" not in log
    assert wall.states(m.db)[2] == "uncalibrated" and set(wall.column_pockets(2)) <= m.unusable
    n = len(log)
    assert m.fault_cleared() is None
    assert log[n] == "RESTART" and first_move(log[n + 1:]) == "home" and "measure_wall" in log[n:]
    assert asked == [want, want] and wall.states(m.db)[2] == "ready" and m.state == "IDLE" and m.unusable == set()


# ---- the firmware's saved calibration against the record (ICD-03 section 6 "Restore", ICD-05 3.11; T-0323) ----------

def lose_the_file(twin):
    """The firmware's variables file is gone and Klipper has started again: every offset and level reads as the drawing's."""
    twin.firmware_restart()
    twin.offsets.clear()
    twin.level_dz.clear()


def calibrated_wall(cards=(), columns=3, seed=1):
    twin, m, w, feed = by_column(columns, cards, noise=0.030, build=BUILT, seed=seed)
    m.calibrate_wall()
    assert worst(twin) <= WORST_MM and any(twin.level_dz.values()), m.calibration_error
    return twin, m, w, feed


def aims(twin):
    """Ground truth: how far off the pocket's real centre the head is sent, at each `GOTO_POCKET` from now."""
    out, real = [], twin.goto_pocket
    def go(pocket):
        out.append(CAL.errors(twin)[pocket])
        return real(pocket)
    twin.goto_pocket = go
    return out


# ---- where a tray's floor comes from (ICD-05 3.8 and 3.11; T-0339) --------------------------------------------------

def reseat(twin, m, tray, dz=0.0, take=0):
    """A person takes the tray out and puts it back: its pile now sits `dz` higher than before (TH-Y3), and `take` cards
    were taken off the top. The seat is the twin's own (`push_tray`, T-0368)."""
    twin.pull_tray(tray)
    m.tray_opened(tray)
    for _ in range(take):
        twin.pockets[tray].stack.pop()
    twin.push_tray(tray, seat_dz=dz)
    m.tray_closed(tray)                                           # the retrieved tray is looked at here, on its new seat


def doubts(m):
    """Every doubt ever written, cleared since or not."""
    return m.db.execute("SELECT pocket_id, cause FROM pocket_check_log WHERE event = 'suspect'").fetchall()


@pytest.mark.parametrize("columns", (2, 3, 4))
@pytest.mark.parametrize("seed", range(6))
def test_a_correct_job_on_a_built_wall_doubts_no_tray(columns, seed):
    """Finding T-0323: one `retrieve` on a calibrated wall whose bins stand high or low marked the retrieved tray and the
    source. All three trays here: the feed to its last card, the retrieved and the reject tray, each again after it was
    taken out and put back."""
    twin, m, w, feed = calibrated_wall(["a", "b", "c", "d", "e", "f"], columns=columns, seed=seed)
    for _ in range(4):
        m.intake(A)
    m.retrieve(card(m, "b"))
    m.transfer(A, m.reject, "reject")
    m.transfer(m.reject, B)
    for tray in (m.input, m.output, m.reject):
        reseat(twin, m, tray)
    m.retrieve(card(m, "a"))
    m.transfer(B, m.reject, "reject")
    m.intake(A)
    m.intake(A)
    with pytest.raises(Stop) as stop:
        m.intake(A)
    assert stop.value.kind == "input_empty" and not twin.pockets[feed].stack
    assert doubts(m) == [] and m.suspect == set() and catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("dz", (-0.45, -0.3, 0.3, 0.45))
@pytest.mark.parametrize("seed", range(4))
def test_a_tray_put_back_higher_or_lower_is_not_doubted(seed, dz):
    """TH-Y3: a tray's floor may move by up to 0.5 mm at each seating. The first card set down on it, or taken off it (one
    card on a tray that sits low reads under half a card, which is no floor), becomes the baseline."""
    twin, m, w, feed = calibrated_wall(["a", "b", "c", "d"], columns=2, seed=seed)
    for _ in range(4):
        m.intake(A)
    reseat(twin, m, m.output, dz)
    reseat(twin, m, m.reject, dz)
    m.retrieve(card(m, "b"))                                      # set down on an empty tray
    m.retrieve(card(m, "a"))                                      # and on what is now touch against touch
    m.transfer(A, m.reject, "reject")
    reseat(twin, m, m.reject, -dz)
    m.transfer(m.reject, B)                                       # taken off: one card, the tray now off the other way
    reseat(twin, m, m.output, -dz)
    if dz > 0:                                                    # lower than it was: were cards taken? (T-0342)
        assert m.tray_answered("put_back")
    m.transfer(m.output, B)                                       # two cards
    m.transfer(m.output, B)
    assert doubts(m) == [] and catalog.diff(twin, m.db) == {} and m.state == "IDLE"


@pytest.mark.parametrize("dz", (0.0, 0.3, 0.45))
def test_two_cards_at_once_on_a_tray_just_put_back_are_told_from_its_seat_at_the_source(dz):
    """The reading alone cannot tell a tray 0.3 mm higher from a second card: the source can. The job puts the extra card
    back, as it does on a tray whose height is known."""
    twin, m, w, feed = calibrated_wall(["a", "b", "c"], columns=2)
    for _ in range(3):
        m.intake(A)
    reseat(twin, m, m.output, dz)
    double_on_move(twin, m, 1)
    m.retrieve(card(m, "c"))
    assert ("CONFIRM", "source_confirms_double", "IDLE") in m.trace
    assert twin.printings()[m.output] == ["c"] and m.suspect == set() and catalog.diff(twin, m.db) == {}


def cut_in_the_source_touch(twin, m, act):
    """`act()` as the empty cup reaches the source for `_settle_seat`'s touch: the card is down and not yet logged."""
    real, seen = m._probe, []
    def probe(pocket):
        if m.state == "TO_DST" and not seen:
            seen.append(pocket)
            act()
        return real(pocket)
    m._probe = probe
    return seen


def cut(twin):
    cut_power(twin)
    raise PowerCut


def set_down_on(twin, m, tray, dz, earlier):
    """Two cards filed, the tray put back `dz` off, and, with `earlier`, one card already taken to it since."""
    reseat(twin, m, tray, dz)
    if earlier:
        m.transfer(A, tray, "deliver")


@pytest.mark.parametrize("earlier", (False, True))
@pytest.mark.parametrize("tray", (OUTPUT, REJECT))
@pytest.mark.parametrize("dz", (-0.45, -0.3, 0.3, 0.45))
@pytest.mark.parametrize("point", ("at_dst_down", "released", "source touch"))
def test_a_cut_after_a_card_is_down_on_a_tray_put_back_off_logs_it_once(point, dz, tray, earlier):
    """The power goes with the card on the tray and its move not logged. The tray sits up to TH-Y3 off, more than a card's
    thickness, and a restart forgets every tray's height: recovery compares the tray with the touch that set the card
    down (`dst_h`), not with the catalog's count (T-0347). `earlier`: the tray had its baseline, which the restart lost."""
    twin, m, w, feed = calibrated_wall(["a", "b", "c", "d"], columns=2)
    for _ in range(4):
        m.intake(A)
    set_down_on(twin, m, tray, dz, earlier)
    if point == "source touch":
        seen = cut_in_the_source_touch(twin, m, lambda: cut(twin))
        if earlier:                                               # touch against touch: no source touch to cut
            m.transfer(A, tray, "deliver")
            assert not seen
            return
    else:
        cut_at(m, twin, point)
    with pytest.raises(PowerCut):
        m.transfer(A, tray, "deliver")
    before = m.db.execute("SELECT COUNT(*) FROM move_log").fetchone()[0]
    m2 = Machine(twin, m.db)
    assert m2.state == "IDLE" and m2._inflight() is None and not twin.lost
    assert ("RECOVER", "card_at_destination", "IDLE") in m2.trace
    assert m2.db.execute("SELECT COUNT(*) FROM move_log").fetchone()[0] == before + 1
    assert m2.db.execute("SELECT COUNT(*) FROM missing").fetchone()[0] == 0
    assert doubts(m2) == [] and catalog.diff(twin, m2.db) == {}
    m2.transfer(A, tray, "deliver")                               # the tray's baseline is the touch recovery made
    m2.transfer(tray, B)
    assert doubts(m2) == [] and catalog.diff(twin, m2.db) == {}


@pytest.mark.parametrize("dz", (-0.45, -0.3, 0.0, 0.3, 0.45))
@pytest.mark.parametrize("point", ("released", "second look"))
def test_a_cut_after_an_unread_card_is_down_on_the_reject_tray_logs_it_there(point, dz):
    """What the reject tray is mostly for: intake could not read the card. The touch says the card got there, so its row is
    written as the cycle would have written it: a new card, no printing. `second look`: the feed tray's last card, the power
    gone as the feed tray is touched again to see that a card had left it (`_nothing_picked`, T-0346)."""
    twin, m, w, tray = calibrated_wall([None], columns=2)
    reseat(twin, m, m.reject, dz)
    if point == "released":
        cut_at(m, twin, point)
    else:
        seen = cut_in_the_source_touch(twin, m, lambda: cut(twin))
    with pytest.raises(PowerCut):
        m.intake(A)
    assert point == "released" or seen == [tray]
    m2 = Machine(twin, m.db)
    assert m2.state == "IDLE" and doubts(m2) == [] and not twin.lost
    assert m2._count(m2.reject) == 1 == len(twin.pockets[m2.reject].stack)
    assert m2.db.execute("SELECT kind, to_pocket, reason FROM move_log").fetchall() == [("intake", m2.reject, "reject")]


@pytest.mark.parametrize("dz", (-0.45, 0.0, 0.45))
def test_a_cut_in_the_second_look_after_vacuum_with_no_card_logs_nothing(dz):
    """The same moment with no card at all: the feed tray is as high as before, so recovery logs none either."""
    twin, m, w, tray = calibrated_wall([], columns=2)
    reseat(twin, m, m.reject, dz)
    seals_on_nothing(twin, m, "released")
    seen = cut_in_the_source_touch(twin, m, lambda: cut(twin))
    with pytest.raises(PowerCut):
        m.intake(A)
    m2 = Machine(twin, m.db)
    assert seen == [tray] and m2.state == "IDLE" and doubts(m2) == []
    assert m2.db.execute("SELECT COUNT(*) FROM card").fetchone()[0] == 0 and catalog.diff(twin, m2.db) == {}


@pytest.mark.parametrize("dz", (-0.45, -0.3, 0.0, 0.3, 0.45))
@pytest.mark.parametrize("point", ("carrying", "over_dst"))
def test_a_card_that_never_reached_a_tray_put_back_off_is_not_logged_there(point, dz):
    """A tray 0.3 mm high reads like the card: with no touch of it in the journal, that is not proof (T-0347)."""
    twin, m, w, feed = calibrated_wall(["a", "b"], columns=2)
    m.intake(A), m.intake(A)
    reseat(twin, m, m.output, dz)
    cut_at(m, twin, point, "corridor")
    with pytest.raises(PowerCut):
        m.transfer(A, m.output, "deliver")
    m2 = Machine(twin, m.db)
    assert m2.state == "LOOSE" and len(twin.lost) == 1
    m2.loose_resolved()
    assert m2._count(m2.output) == 0 and catalog.diff(twin, m2.db) == {}


@pytest.mark.parametrize("dz", (-0.3, 0.0, 0.3))
def test_a_cut_after_two_cards_are_down_on_a_tray_still_doubts_both_ends(dz):
    """The source is two cards low: one move is logged, and both pockets wait for their re-verify."""
    twin, m, w, feed = calibrated_wall(["a", "b", "c"], columns=2)
    for _ in range(3):
        m.intake(A)
    reseat(twin, m, m.output, dz)
    twin.force_next("double")
    cut_at(m, twin, "released")
    with pytest.raises(PowerCut):
        m.transfer(A, m.output, "deliver")
    m2 = Machine(twin, m.db)
    assert m2.state == "IDLE" and m2.suspect == {A, m2.output} and m2._count(m2.output) == 1


@pytest.mark.parametrize("dz", (-0.3, 0.0, 0.3))
def test_a_card_a_person_took_off_the_tray_during_the_cut_is_not_logged_there(dz):
    """The tray reads one card under the touch that set the card down: the card is not on it, whatever the catalog's count
    would make of the reading. A person is asked, and the card is missing (T-0347)."""
    twin, m, w, feed = calibrated_wall(["a", "b"], columns=2)
    m.intake(A), m.intake(A)
    reseat(twin, m, m.output, dz)
    cut_at(m, twin, "released")
    with pytest.raises(PowerCut):
        m.transfer(A, m.output, "deliver")
    twin.pockets[m.output].stack.pop()
    m2 = Machine(twin, m.db)
    assert m2.state == "LOOSE" and m2._count(m2.output) == 0
    assert m2.db.execute("SELECT COUNT(*) FROM missing").fetchone()[0] == 1


def test_two_cards_left_on_a_tray_are_still_a_doubt_when_the_power_goes_as_a_third_is_down():
    """As without the cut: past the seat error, the source right, so only the tray is doubted."""
    twin, m, w, feed = calibrated_wall(["a", "b"], columns=2)
    m.intake(A), m.intake(A)
    reseat(twin, m, m.output)
    twin.load(m.output, ["x", "x"])
    cut_at(m, twin, "released")
    with pytest.raises(PowerCut):
        m.transfer(A, m.output, "deliver")
    m2 = Machine(twin, m.db)
    assert m2.state == "IDLE" and m2.suspect == {m2.output} and m2._count(m2.output) == 1


def test_a_card_still_held_after_its_touch_forgets_that_touch_before_it_travels():
    """Only the service stopped, between the touch and the release: the card is carried on, and until it is down again the
    journal must not say it was. A divert would otherwise compare the reject tray with another tray's touch."""
    twin, m, w, feed = calibrated_wall(["a", "b"], columns=2)
    m.intake(A), m.intake(A)
    def die(name):
        if name == "at_dst_down":
            raise PowerCut                                        # the service only: the pump stays on
    m.hook = die
    with pytest.raises(PowerCut):
        m.transfer(A, m.output, "deliver")
    assert m._inflight()["dst_h"] is not None
    seen, real = [], twin.goto_pocket
    def go(pocket):
        row = m.db.execute("SELECT dst_h FROM service_inflight").fetchone()
        seen.append((pocket, row and row[0]))
        return real(pocket)
    twin.goto_pocket = go
    m2 = Machine(twin, m.db)
    assert (m2.output, None) in seen and m2.state == "IDLE" and catalog.diff(twin, m2.db) == {}


@pytest.mark.parametrize("told", (True, False))
@pytest.mark.parametrize("tray", (OUTPUT, REJECT))
@pytest.mark.parametrize("dz", (-0.45, -0.3, 0.3, 0.45))
def test_a_cover_opened_in_the_source_touch_after_a_seating_logs_the_card_once(dz, tray, told):
    """The same window, the cover loop instead of the power: `COVER`, the answer, and the card is where it was set down."""
    twin, m, w, feed = calibrated_wall(["a", "b", "c", "d"], columns=2)
    for _ in range(4):
        m.intake(A)
    reseat(twin, m, tray, dz)
    def opened():
        twin.open_cover()
        if told:
            m.cover_opened()
    seen = cut_in_the_source_touch(twin, m, opened)
    before = m.db.execute("SELECT COUNT(*) FROM move_log").fetchone()[0]
    with pytest.raises(Stop) as stop:
        m.transfer(A, tray, "deliver")
    assert stop.value.kind == "cover_open" and seen == [A] and m.state == "COVER"
    close(twin, m)
    m.cover_answered("nothing_moved")
    assert m.state == "IDLE" and m._inflight() is None and not twin.lost
    assert m.db.execute("SELECT COUNT(*) FROM move_log").fetchone()[0] == before + 1
    assert m.db.execute("SELECT COUNT(*) FROM missing").fetchone()[0] == 0
    assert doubts(m) == [] and catalog.diff(twin, m.db) == {}
    m.transfer(A, tray, "deliver")
    assert doubts(m) == [] and catalog.diff(twin, m.db) == {}


def test_two_cards_on_a_tray_that_sits_one_card_low_are_found_at_the_sources_next_touch():
    """The one case the tray hides: it sits lower by just the second card's thickness, so it reads right."""
    twin, m, w, feed = calibrated_wall(["a", "b", "c"], columns=2)
    for _ in range(3):
        m.intake(A)
    reseat(twin, m, m.output, -T)
    twin.force_next("double")
    m.transfer(A, m.output, "deliver")
    assert doubts(m) == []
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)
    assert stop.value.kind == "suspect" and m.suspect == {A, m.output}


def test_a_card_left_on_a_tray_is_its_baseline_two_are_a_doubt():
    """A person closes the tray with cards the catalog does not have there. One card is within the tray's own seat error, so it
    is taken for that; two are not. Cards missing from a tray are asked about before it is used again (T-0342, T-0382)."""
    for tray in (OUTPUT, REJECT):
        for left, doubted in ((1, False), (2, True)):
            twin, m, w, feed = calibrated_wall(["a", "b"], columns=2)
            m.intake(A)
            m.intake(A)
            reseat(twin, m, tray)
            twin.load(tray, ["x"] * left)
            m.transfer(A, tray, "deliver")
            assert m.suspect == ({tray} if doubted else set())    # the source was touched and is right


@pytest.mark.parametrize("columns", (2, 3, 4))
@pytest.mark.parametrize("seed", range(6))
def test_a_first_calibration_with_cards_stored_doubts_no_pocket(columns, seed):
    """Cards stored and touched before the wall was ever calibrated: every pocket's height was measured from its drawn floor.
    The calibration moves the floor, not the pile, so the height moves with it and the next touch agrees (T-0347). An
    uncalibrated wall seldom takes a card cleanly, so the cards are put in and logged by hand and the pockets touched."""
    twin, m, w, feed = by_column(columns, ["a"], noise=0.030, build=BUILT, seed=seed)
    for pocket, cards in ((A, "bcd"), (B, "ef")):
        twin.load(pocket, list(cards))
        for c in cards:
            m._move(m._new_card(c, 1.0), "intake", None, pocket, "file")
    m.db.commit()
    catalog.rebuild_placement(m.db)
    for pocket in (A, B, C):                                      # C is empty: its height is its own floor's error
        m._set_height(pocket, m._probe(pocket))
    assert catalog.diff(twin, m.db) == {} and m.calibration_record()["floors"] == {}
    m.calibrate_wall()
    assert m.calibration_error is None
    m.transfer(A, B)
    m.transfer(B, C)
    m.transfer(C, A)
    m.intake(B)
    assert doubts(m) == [] and m.state == "IDLE" and catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("moved", (-0.4, 0.4))
def test_a_bin_seated_again_keeps_its_piles_height_through_a_calibration(moved):
    """The other case: the floor is in the record and the bin itself was seated `moved` higher. Its pile went with it, so the
    height above the floor is the same and must not be moved as well (ICD-05 3.11 rule 2, T-0347)."""
    twin, m, w, feed = calibrated_wall(["a", "b", "c"], columns=2)
    for pocket in (A, A, B):
        m.intake(pocket)
    held, rec = {p: m.expected(p) for p in (A, B)}, m.calibration_record()
    m._keep(types.SimpleNamespace(offsets={}, tops={p: rec["tops"][p] + moved for p in held}, floors=dict.fromkeys(held),
                                  level_dz={}, r_eff=math.nan))
    after = m.calibration_record()["floors"]
    assert all(after[p] == pytest.approx(rec["floors"][p] + moved, abs=1e-3) and m.expected(p) == held[p] for p in held)


def test_an_empty_pocket_whose_floor_is_touched_at_last_forgets_the_height_it_had_from_the_old_floor():
    """Its first calibration found cards in it, so the floor kept was the land less the drawn depth, 0.3 mm high here. It was
    emptied and touched since; the next calibration touches the real floor, and an empty pocket reads 0 above it."""
    twin, m, w, feed = calibrated_wall(["a"], columns=2)
    rec = m.calibration_record()
    m.db.execute("UPDATE service_pocket_cal SET floor_z = floor_z + 0.3 WHERE pocket_id = ?", (C,))
    m.floors.set(C, rec["floors"][C] + 0.3)
    m._set_height(C, m._probe(C))
    m._keep(types.SimpleNamespace(offsets={}, tops={C: rec["tops"][C]}, floors={C: rec["floors"][C]}, level_dz={}, r_eff=math.nan))
    assert m.floors.z[C] == rec["floors"][C]
    m.intake(C)
    assert doubts(m) == [] and catalog.diff(twin, m.db) == {}


def test_one_card_too_many_or_too_few_is_still_a_doubt_once_a_tray_has_been_touched():
    """After the first touch a tray is touch against touch, and so is the source, on a calibrated built wall too."""
    for change in (lambda stack: stack.pop(), lambda stack: stack.append(stack[0])):
        for where, as_source in (("tray", False), ("tray", True), ("source", True)):
            twin, m, w, feed = calibrated_wall(["a", "b", "c", "d"], columns=2)
            for _ in range(4):
                m.intake(A)
            m.transfer(A, m.output, "deliver")
            m.transfer(A, m.output, "deliver")
            pocket = m.output if where == "tray" else A
            change(twin.pockets[pocket].stack)
            if as_source:
                with pytest.raises(Stop) as stop:
                    m.transfer(pocket, B)
                assert stop.value.kind == "suspect"
            else:
                m.transfer(A, pocket, "deliver")
            assert pocket in m.suspect, (where, as_source)


def test_a_trays_floor_is_kept_by_the_calibration_and_survives_a_restart():
    """ICD-05 3.11: the trays' floors are kept like the pockets', a tray's drawn depth being 36.0 mm. Cards on the feed
    tray are not taken for its floor, nor is the bay of a tray left open; a height measured from the old floor is
    forgotten."""
    twin, m, w, feed = calibrated_wall(["a", "b"], columns=2)
    drawn = Machine(Twin(layout=P.ENCLOSED_LAYOUT, wall=w)).floors.z
    real = {t: drawn[t] + twin._bin_dz(twin.pockets[t]) for t in m.trays}
    assert max(abs(real[t] - drawn[t]) for t in real) > 0.15      # this wall is off its drawing where the trays are
    assert all(m.floors.z[t] == pytest.approx(real[t], abs=0.15) for t in real)      # the feed's with two cards on it
    assert {t: Machine(twin, db=m.db).floors.z[t] for t in real} == {t: m.floors.z[t] for t in real}
    top, floor = m.calibration_record()["tops"][m.reject], real[m.reject]
    assert m.floor_from(m.reject, top, floor)[0] == floor
    from_land = pytest.approx(top - 36.0)
    assert m.floor_from(m.reject, top, floor - P.TRAY_BAY_DROP_MM)[0] == from_land   # left open
    assert m.floor_from(m.input, top, top - 36.0 + T)[0] == from_land                # one card on the feed tray
    m.intake(A)
    m.intake(A)
    m.transfer(A, m.output, "deliver")
    m.calibrate_wall(pockets=[m.input])
    assert m.expected(m.input) is None and m.expected(m.output) is not None          # only what was calibrated again


@pytest.mark.parametrize("how", ("service_start", "silent_restart", "shutdown"))
def test_a_lost_variables_file_is_sent_again_from_the_record_before_anything_moves_over_a_pocket(how):
    """Finding T-0293: nothing was sent again, so the head went to every pocket's drawn centre, unnoticed."""
    twin, m, w, feed = calibrated_wall(["a", "b"])
    offsets, levels = dict(twin.offsets), dict(twin.level_dz)
    far = 27                                                      # the last column; the starter's pockets are in the walk too
    m.intake(far)
    if how == "shutdown":
        twin.emergency_stop()
    lose_the_file(twin)
    assert worst(twin) > 1.0                                      # what the next pick would have met
    off = aims(twin)
    if how == "service_start":
        m = Machine(twin, db=m.db)
        assert m.state == "IDLE" and twin.offsets == offsets      # at start-up, before any job is asked for
    m.transfer(far, B)
    m.intake(A)
    assert twin.offsets == offsets and twin.level_dz == levels
    assert off and max(off) <= WORST_MM and catalog.diff(twin, m.db) == {} and m.suspect == set()
    assert set(m.calibration_resent["pockets"]) == set(offsets) and m.calibration_resent["levels"] == [0, 1]


def test_a_restart_in_the_middle_of_a_check_sends_the_calibration_again_before_a_starter_pocket():
    """A pocket of the starter needs no count, so a check that goes on after a silent restart would not come through
    `MEASURE_WALL`: `_to_pocket` compares there too."""
    twin, m, w, feed = calibrated_wall()
    lose_the_file(twin)
    off = aims(twin)
    m._probe(A)
    assert len(off) == 1 and off[0] <= WORST_MM and worst(twin) <= WORST_MM and not m.wall_known


def test_the_calibration_is_sent_again_only_where_the_firmware_differs():
    """An older file put back: one pocket and one level differ, one pocket is missing; those three are sent and no more."""
    twin, m, w, feed = calibrated_wall()
    offsets, levels = dict(twin.offsets), dict(twin.level_dz)
    log = sent_with(twin, ("set_pocket_offset", "set_level_offset", "home", "measure_wall"))
    m = Machine(twin, db=m.db)
    assert log == [("home", None), ("measure_wall", None)] and m.calibration_resent is None     # nothing lost, nothing sent
    twin.firmware_restart()
    twin.offsets[A] = (offsets[A][0], offsets[A][1] + 0.01)
    del twin.offsets[B]
    twin.level_dz[1] = levels[1] - 0.01
    log.clear()
    m = Machine(twin, db=m.db)
    assert log == [("home", None), ("set_level_offset", 1), ("set_pocket_offset", A), ("set_pocket_offset", B),
                   ("measure_wall", None)]
    assert twin.offsets == offsets and twin.level_dz == levels


def test_an_absent_columns_pockets_are_not_sent_again():
    """The firmware refuses their ids once it has counted, and a column put back is calibrated before it is used."""
    twin, m, w, feed = calibrated_wall()
    change_wall(twin, m, twin.remove_column)
    assert wall.states(m.db)[2] == "absent"
    lose_the_file(twin)
    m = Machine(twin, db=m.db)
    assert m.state == "IDLE" and not set(wall.column_pockets(2)) & set(twin.offsets) and worst(twin) <= WORST_MM
    m.count_wall()
    assert m.state == "IDLE"                                      # counted already: still nothing refused


def test_a_lost_record_is_filled_from_the_firmware_and_a_part_run_lowers_no_level():
    """The catalog is lost and the variables file kept: nothing is overwritten with the drawing's. The firmware's values
    go into the record, so a part run whose own tops ask for less cannot lower a level it had no row for."""
    twin, m, w, feed = calibrated_wall(["a"])
    offsets, levels = dict(twin.offsets), dict(twin.level_dz)
    off = aims(twin)
    m = Machine(twin)                                             # a new, empty catalog
    rec = m.calibration_record()
    assert twin.offsets == offsets == rec["offsets"] and twin.level_dz == levels == rec["level_dz"]
    assert rec["tops"] == {} and rec["r_eff"] is None and m.calibration_resent is None
    m.intake(A)
    assert off and max(off) <= WORST_MM
    twin.pockets[A].stack.clear()
    twin.set_level_offset(1, P.LEVEL_DZ_MAX_MM)                   # higher than any bin of the level asks for
    m = Machine(twin)
    m.calibrate_wall(pockets=[q for q in wall.column_pockets(1) if wall.level_of(q) == 1])
    assert m.trace[-1] == ("WALL", "calibrated", "IDLE"), m.calibration_error
    assert twin.level_dz[1] == P.LEVEL_DZ_MAX_MM == m.calibration_record()["level_dz"][1]


def test_a_full_run_sends_every_level_so_none_is_left_at_0_after_a_loss():
    """T-0293 counted 37 of 200 levels left at 0 after a full run: only a changed `dz` was sent. The job alone is run here,
    with the record as its prior and no re-send before it, so it is the job that must send them."""
    for seed in range(4):
        twin, m, w, feed = calibrated_wall(columns=2, seed=seed)
        prior = m.calibration_record()
        lose_the_file(twin)
        twin.home(), twin.measure_wall()
        rec = calibration.run(m.twin, None, prior)
        assert set(twin.level_dz) == {0, 1} and twin.level_dz == rec.level_dz, seed
        for level, dz in twin.level_dz.items():
            assert abs(dz - prior["level_dz"][level]) <= 0.2, seed


def no_answer():
    def silent(*args):
        raise TimeoutError("30 s")
    return silent


def test_a_value_the_firmware_will_not_take_back_stops_the_machine_with_a_plain_message():
    """Going on would mean the drawn centre. No answer to the command is `link_lost`, as for any command."""
    for error, cause in ("E_BAD_PARAMETER", "wall_count"), (None, "link_lost"):
        twin, m, w, feed = calibrated_wall(columns=2)
        lose_the_file(twin)
        if error:
            fail_at(twin, "set_pocket_offset", 3, error)
        else:
            real, twin.set_pocket_offset = twin.set_pocket_offset, no_answer()
        off = aims(twin)
        m = Machine(twin, db=m.db)
        assert (m.state, m.fault, off) == ("FAULT", cause, [])
        assert cause != "wall_count" or "would not take back the place of pocket" in m.wall_error
        if not error:
            twin.set_pocket_offset = real
        m.fault_cleared()                                         # what is still missing is sent on the next try
        assert m.state == "IDLE" and worst(twin) <= WORST_MM


def test_a_silent_restart_before_the_cameras_calibration_puts_the_stations_offset_back(cards_on_camera, tmp_path):
    """"Calibrate the camera" goes to the station before its first cycle, so it reads the count itself (T-0323)."""
    twin, m = with_camera(cards_on_camera, tmp_path, [0, 1, 2, 3, 4])
    twin.set_pocket_offset(7, 0.4, -0.3)
    m = with_camera(cards_on_camera, tmp_path, None, db=m.db, twin=twin)[1]           # taken into the record
    lose_the_file(twin)
    log = record(twin, ["set_pocket_offset", "measure_wall", "goto_station"])
    assert m.calibrate_camera("J1")["calibrated"]
    assert log[:3] == [("set_pocket_offset", 7, 0.4, -0.3), ("measure_wall",), ("goto_station",)]


def test_a_part_run_keeps_the_walls_r_unless_the_cup_was_changed():
    """The cup's radius is the head's: a bin alone reads it worse than the wall did (T-0293). A part run places its
    pockets with the record's and leaves that as it is; past KEEP_R_MM it takes its own, which replaces the record's."""
    bin_ = [q for q in wall.column_pockets(1) if wall.level_of(q) == 0]
    twin, m, w, feed = calibrated_wall()
    r = m.calibration_record()["r_eff"]
    stamp = m.db.execute("SELECT ts FROM service_cup_cal").fetchone()
    seen = []
    real = calibration.Job.run
    try:
        calibration.Job.run = lambda self, *a, **k: (real(self, *a, **k), seen.append((self.own_r, self.rec.r_eff)))[0]
        m.calibrate_wall(pockets=bin_)
        assert seen[-1][0] != r and seen[-1][1] == r and 0 < abs(seen[-1][0] - r) <= calibration.KEEP_R_MM
        assert m.calibration_record()["r_eff"] == r and m.db.execute("SELECT ts FROM service_cup_cal").fetchone() == stamp
        assert worst(twin, bin_) <= WORST_MM
        twin.built.lip_r -= 0.8                                   # another cup
        m.calibrate_wall(pockets=bin_)
        assert seen[-1][0] == seen[-1][1] == m.calibration_record()["r_eff"] != r
        assert abs(seen[-1][0] - r) > calibration.KEEP_R_MM and worst(twin, bin_) <= WORST_MM
    finally:
        calibration.Job.run = real


def test_no_trigger_on_a_calibrations_first_touch_homes_measures_again_and_finishes():
    """Klipper's "No trigger" (ICD-03 section 3 b) on the job's very first `CAL_TOUCH`, the first wall top: the job
    sends `HOME` straight after it, reads the touch as "the floor, or lower", and the bin's check (step 5) measures that
    pocket again. The job finishes with every pocket within 0.5 mm and no top or floor left infinite (T-0265)."""
    twin, m, w, _ = by_column(2, noise=0.030, build=BUILT, seed=0)
    log = sent(twin)
    twin.fail_next("cal_touch", NO_TRIGGER)
    rec = m.calibrate_wall()
    assert m.trace[-2:] == [("IDLE", "calibrate", "WALL"), ("WALL", "calibrated", "IDLE")], m.calibration_error
    first = log.index("cal_touch")
    assert log[first:first + 3] == ["cal_touch", "home", "cal_touch"]
    assert worst(twin) <= WORST_MM
    assert all(math.isfinite(z) for z in rec["tops"].values()) and all(math.isfinite(z) for z in rec["floors"].values())
    assert {k: round(v, 3) for k, v in twin.level_dz.items()} == rec["level_dz"]


def test_a_refusal_in_a_columns_calibration_rehomes_to_idle_and_leaves_it_uncalibrated():
    """A `CAL_TOUCH` the firmware refuses (`E_NOT_HOMED`, ICD-03 section 3 a) in the real job: recovery re-homes and
    the service is `IDLE`, the column `uncalibrated` and nothing filed there; no count follows, so nothing starts the
    check again by itself until the next count or the app asks (T-0265)."""
    asked = []
    twin, m, _, _ = by_column(2, calibrated=asked)
    want = sorted(wall.column_pockets(2) + wall.third_pockets(1))
    new_column_bins(twin, m)
    log = sent(twin)
    fail_at(twin, "cal_touch", 4, "E_NOT_HOMED")
    m.cover_closed()
    assert ("WALL", "motion_error", "RECOVER") in m.trace and m.state == "IDLE" and asked == [want]
    i = log.index("cal_touch")
    assert log[i:].count("cal_touch") == 5 and "home" in log[i:] and "RESTART" not in log
    assert wall.states(m.db)[2] == "uncalibrated" and m.check_stops == 0
    assert m.check_columns() == [] and asked == [want, want] and wall.states(m.db)[2] == "ready"


def test_a_tray_is_read_four_times_at_most_and_the_last_reading_counts():
    """ICD-03 section 6 step 5 (T-0210): a tray is read twice, then up to twice more until two readings agree within
    0.5 mm, and takes their mean. Four readings in all: the fourth is checked like the others before the job stops
    (T-0265; it used to take a fifth and never look at it)."""
    import calibration
    assert calibration.TRAY_READS == 4
    twin, m = setup([])
    def job(readings):
        j = calibration.Job(m.twin)
        it = iter(readings)
        j.walls = lambda pid: None
        j.centre = lambda pid: next(it)
        return j, it
    j, it = job([(1.0, 0.0), (2.0, 0.0), (2.4, 0.0), (9.0, 9.0)])
    assert j.tray(INPUT, (0.0, 0.0)) == pytest.approx((2.2, 0.0)) and next(it) == (9.0, 9.0)    # third and fourth agree
    j, it = job([(1.0, 0.0), (2.0, 0.0), (3.0, 0.0), (9.0, 9.0)])
    with pytest.raises(calibration.CalibrationStopped) as stop:
        j.tray(INPUT, (0.0, 0.0))
    assert "no two of 4 readings" in str(stop.value) and next(it) == (9.0, 9.0)             # never read a fifth
    j, _ = job([None, (0.3, 0.0)])
    assert j.tray(INPUT, (0.0, 0.0)) == pytest.approx((0.15, 0.0))                          # a reading that found nothing


def test_a_check_whose_calibration_keeps_stopping_is_tried_twice_then_waits_for_a_person():
    """A new column's bins seated 3.5 mm off, past `SET_POCKET_OFFSET`'s +-3.0 mm: the real job stops (ICD-03 section 6
    step 5). The check is started by itself at most CHECK_TRIES (2) times in a row, the first try and one more; after
    that no count starts it, not a job's first cycle either, and the column waits for a person with
    `calibration_error` saying why. A person's own `check_columns` always runs; one that finishes gives the tries back.
    A service restart gives them back too (T-0265)."""
    assert pickplace.CHECK_TRIES == 2
    asked = []
    twin, m, w, feed = by_column(2, ["a"], calibrated=asked)
    new_column_bins(twin, m)
    for p in wall.column_pockets(2):
        twin.misplaced[p] = (3.5, 0.0)
    m.cover_closed()                                              # try 1
    assert m.trace[-1] == ("WALL", "calibration_stopped", "IDLE") and len(asked) == 1 and m.check_stops == 1
    m.must_home = True
    m.count_wall()                                                # try 2
    assert len(asked) == 2 and m.check_stops == 2 and "past +-3.0 mm" in m.calibration_error
    m.must_home = True
    m.count_wall()                                                # not again
    m.must_home = True
    m.intake(next(q for q in wall.column_pockets(1) if q in twin.pockets and twin.pockets[q].role == "storage"))
                                                                  # a job's first cycle counts: not again either
    assert len(asked) == 2 and wall.states(m.db)[2] == "uncalibrated" and m.calibration_error
    m2 = Machine(twin, db=m.db)                                   # a restart: one more pair of tries, then quiet
    m2.must_home = True
    m2.count_wall()
    m2.must_home = True
    m2.count_wall()
    assert m2.check_stops == 2 and wall.states(m2.db)[2] == "uncalibrated"
    for p in wall.column_pockets(2):
        twin.misplaced[p] = (0.9, -0.6)                            # a person seats the bins properly
    m2.check_columns()                                            # and asks: it runs whatever the count of stops
    assert wall.states(m2.db)[2] == "ready" and m2.check_stops == 0 and m2.calibration_error is None


# ---- how intake ends (STATE_MACHINE.md section 4, ICD-05 3.8; T-0346) -------------------------------------------------

def intake_all(m, dst=A):
    """Intake until it stops. Returns the stop."""
    with pytest.raises(Stop) as stop:
        for _ in range(50):
            m.intake(dst)
    assert m.state == "IDLE" and m._inflight() is None
    return stop.value


def feed(twin, m, tray, cards, dz):
    """A person loads the feed tray, `cards` bottom first, and it goes in `dz` higher than it was calibrated."""
    reseat(twin, m, tray, dz)
    twin.load(tray, cards)


@pytest.mark.parametrize("columns", (2, 3, 4))
@pytest.mark.parametrize("dz", (-0.5, -0.45, -0.3, 0.0, 0.3, 0.45, 0.5))
@pytest.mark.parametrize("seed", range(4))
def test_intake_files_the_last_card_wherever_the_feed_tray_sits(seed, dz, columns):
    """TH-Y3: every load of the feed tray is a new seating. Two loads, the second off the other way, and one empty one."""
    twin, m, w, tray = calibrated_wall([], columns=columns, seed=seed)
    for cards, off in ((["a", "b", "c"], dz), (["d"], -dz), ([], dz)):
        feed(twin, m, tray, cards, off)
        stop = intake_all(m)
        assert (stop.kind, twin.pockets[tray].stack) == ("input_empty", [])
    assert twin.printings() == {A: ["c", "b", "a", "d"]}
    assert doubts(m) == [] and m.suspect == set() and catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("dz", (-0.45, -0.3, 0.0))
def test_a_last_card_that_cannot_be_gripped_is_not_called_an_empty_tray_without_a_word(dz):
    """The height cannot tell it from the tray's own floor, so the stop says what the person should look for."""
    twin, m, w, tray = calibrated_wall([], columns=2)
    feed(twin, m, tray, ["a", "b"], dz)
    m.intake(A)
    for _ in range(pickplace.PICK_ATTEMPTS):
        twin.force_next("missed")
    stop = intake_all(m)
    assert stop.kind == "input_empty" and len(twin.pockets[tray].stack) == 1
    assert stop.message == pickplace.FEED_EMPTY and "If a card is still lying on it" in stop.message
    assert catalog.diff(twin, m.db) == {} and m.suspect == set()
    assert intake_all(m).kind == "input_empty" and twin.printings() == {A: ["b", "a"]}      # started again: it is filed


def test_a_card_higher_than_any_empty_tray_that_cannot_be_gripped_is_missed():
    twin, m, w, tray = calibrated_wall([], columns=2)
    feed(twin, m, tray, ["a", "b", "c"], 0.0)
    for _ in range(pickplace.PICK_ATTEMPTS):
        twin.force_next("missed")
    stop = intake_all(m)
    assert stop.kind == "missed" and len(twin.pockets[tray].stack) == 3 and m.suspect == set()


def test_no_grip_is_tried_below_the_lowest_a_tray_can_sit():
    """The bay's floor, 1.8 mm down: there is no tray, so nothing to pull at, and nothing to look for (T-0104)."""
    twin, m = setup(["a"])
    twin.pull_tray(INPUT)
    twin.tray_seated = lambda pocket: True
    log = sent(twin)
    stop = intake_all(m)
    assert stop.kind == "input_empty" and stop.message is None and "grip" not in log


def seals_on_nothing(twin, m, until=None):
    """The vacuum reads a card whenever the pump runs, card or not, until the hook `until` (None: until `RELEASE`)."""
    real, lost = twin.vacuum_ok, []
    m.hook = lambda name: lost.append(name) if name == until else lost.clear() if name == "gripped" else None
    twin.vacuum_ok = lambda: real() or (twin.pump and not twin.held and not lost)


@pytest.mark.parametrize("until", (None, "at_station", "over_dst"))
@pytest.mark.parametrize("dz", (-0.45, 0.0, 0.45))
def test_vacuum_with_no_card_on_the_bare_tray_floor_ends_intake_and_logs_nothing(dz, until):
    """The cup seals on the tray's floor [assumed: B-002 will show]. The feed tray, as high as before, says nothing left it,
    also when the reject tray was just put back and its own height says nothing."""
    twin, m, w, tray = calibrated_wall([], columns=2)
    feed(twin, m, tray, ["a", "b"], dz)
    reseat(twin, m, m.reject, -dz)
    seals_on_nothing(twin, m, until)
    for _ in range(2):                                            # and again, with nothing loaded
        stop = intake_all(m)
        assert stop.kind == "input_empty" and stop.message == pickplace.FEED_EMPTY
    assert twin.printings() == {A: ["b", "a"]} and not twin.pump
    assert m.db.execute("SELECT COUNT(*) FROM card").fetchone()[0] == 2
    assert doubts(m) == [] and catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("dz", (-0.45, 0.0, 0.45))
def test_a_last_card_the_camera_cannot_read_still_goes_to_the_reject_tray(dz):
    twin, m, w, tray = calibrated_wall([], columns=2)
    feed(twin, m, tray, ["a", None], dz)
    m.intake(A)
    feed(twin, m, tray, [None], -dz)
    twin.pockets[tray].stack.pop(0)
    assert intake_all(m).kind == "input_empty"
    assert len(twin.pockets[m.reject].stack) == 2 and not twin.pockets[tray].stack
    assert doubts(m) == [] and catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("point", ("at_station", "over_dst"))
def test_a_last_card_dropped_on_the_way_is_still_a_loose_card(point):
    twin, m, w, tray = calibrated_wall([], columns=2)
    feed(twin, m, tray, [None], -0.45)
    def drop(name):
        if name == point:
            twin.at = None
            twin.release()
    m.hook = drop
    with pytest.raises(Stop) as stop:
        m.intake(A)
    assert stop.value.kind == "loose" and m.state == "LOOSE" and len(twin.lost) == 1


@pytest.mark.parametrize("point", ("gripped", "lifted"))
def test_the_power_going_while_the_bare_tray_floor_is_tried_leaves_nothing_in_flight(point):
    twin, m, w, tray = calibrated_wall([], columns=2)
    feed(twin, m, tray, [], -0.3)
    cut_at(m, twin, point)
    with pytest.raises(PowerCut):
        m.intake(A)
    twin.firmware_restart()
    m2 = Machine(twin, m.db)
    assert m2.state == "IDLE" and m2._inflight() is None and intake_all(m2).kind == "input_empty"


# ---- the count after a firmware restart (T-0233; ICD-03 section 1 "The measured wall", T-0223) -----------------------

SHUTDOWN = "Shutdown: Lost communication with MCU 'mcu'"           # Klipper's text (ICD-03 section 3 c); classified `other`


def shutdown_at(m, twin, point):
    """In the cycle, at `point`: mains goes with the head between pockets, and Klipper answers with its shutdown text
    (as `simulation/e2e/harness.shutdown_in_transit`). The service carries on running: it recovers inside the cycle."""
    def hook(name):
        if name == point:
            m.hook = lambda name: None
            cut_power(twin, "corridor")
            raise MotionError(None, SHUTDOWN)
    m.hook = hook


FAR, FAR2 = 31, 34              # column 2, top level: beyond the starter (wall.column_pockets(2))


@pytest.mark.parametrize("columns", [3, 4])
def test_a_shutdown_recovered_in_a_cycle_counts_the_wall_before_any_pocket_beyond_the_starter(columns):
    twin, m, w, feed = by_column(columns, ["a", "b", "c"])
    m.intake(FAR), m.intake(FAR)
    shutdown_at(m, twin, "carrying")
    with pytest.raises(Stop) as stop:
        m.transfer(FAR, FAR2)                                     # the card falls in the corridor: a loose card
    assert stop.value.kind == "fault" and m.state == "LOOSE", m.trace[-4:]
    assert len(refusals(m)) == 1 and counts(twin) == 2            # the shutdown itself; the twin refused no move uncounted
    assert m.wall_known and m.fault is None
    m.loose_resolved()
    m.tray_opened(feed)                                           # the person puts it back on the feed pile
    twin.load(feed, [twin.lost.pop().printing])
    m.tray_closed(feed)
    m.intake(FAR2)
    assert catalog.diff(twin, m.db) == {} and m.suspect == set() and twin.count() == 3


def test_a_shutdown_with_nothing_in_flight_counts_before_the_next_cycle():
    twin, m, w, feed = by_column(3, ["a", "b", "c"])
    m.intake(FAR), m.intake(FAR)
    goto = twin.goto_pocket
    def shut(pocket):                                             # on the way to the source, nothing gripped yet
        twin.goto_pocket = goto
        cut_power(twin, "corridor")
        raise MotionError(None, SHUTDOWN)
    twin.goto_pocket = shut
    with pytest.raises(Stop):
        m.transfer(FAR, FAR2)
    assert m.trace[-1] == ("RECOVER", "nothing_in_flight", "IDLE") and twin.wall_columns == 0   # HOME only: no pocket
                                                                  # visited; the firmware has forgotten, the service reads it next
    m.transfer(FAR, FAR2)                                         # the next cycle counts first (section 11)
    assert len(refusals(m)) == 1 and counts(twin) == 2 and m.wall_known and catalog.diff(twin, m.db) == {}


def test_a_power_cut_that_restarts_the_service_with_a_journal_beyond_the_starter_counts_before_its_touches():
    twin, m, w, feed = by_column(4, ["a", "b"])
    m.intake(FAR), m.intake(FAR)
    cut_at(m, twin, "lifted", "corridor")
    with pytest.raises(PowerCut):
        m.transfer(FAR, FAR2)
    m2 = Machine(twin, m.db)                                      # power returns: both start again; the journal is found
    assert m2.state == "LOOSE" and not refusals(m2)
    assert counts(twin) == 2                                      # once in recovery, not again after it
    m2.loose_resolved()
    assert m2.state == "IDLE" and catalog.diff(twin, m2.db) == {}


def test_a_wall_that_cannot_be_counted_after_a_restart_ends_in_fault_with_the_journal_kept():
    twin, m, w, feed = by_column(3, ["a", "b"])
    m.intake(FAR), m.intake(FAR)
    shutdown_at(m, twin, "carrying")
    twin.wall_closed = False                                      # the cap knocked off in the dark: no trip
    with pytest.raises(Stop):
        m.transfer(FAR, FAR2)
    assert m.state == "FAULT" and m.fault == "wall_count" and m.wall_error and m._inflight() is not None
    assert m.trace[-1] == ("RECOVER", "wall_count", "FAULT") and len(refusals(m)) == 1
    twin.wall_closed = True                                       # a person puts the cap back and says so
    m.fault_cleared()
    assert m.state == "LOOSE" and m.wall_known and len(refusals(m)) == 1
    m.loose_resolved()
    assert catalog.diff(twin, m.db) == {}


def test_a_journal_pocket_whose_column_came_off_in_the_dark_ends_in_fault():
    twin, m, w, feed = by_column(3, ["a", "b"])
    m.intake(A), m.intake(A)
    cut_at(m, twin, "carrying", "corridor")
    with pytest.raises(PowerCut):
        m.transfer(A, FAR)
    twin.x_mm = 0.0                                               # the power is off: someone pushes the cart into the
    twin.remove_column()                                          # tower and takes column 2 away
    m2 = Machine(twin, m.db)
    assert m2.state == "FAULT" and m2.fault == "wall_count" and f"Pocket {FAR}" in m2.wall_error
    assert m2._inflight() is not None and wall.states(m2.db)[2] == "absent"


@pytest.mark.parametrize("cap_on", [True, False])
def test_a_jam_waiting_through_a_power_cut_counts_the_wall_before_its_touch(cap_on):
    twin, m, w, feed = by_column(3, ["a", "b"])
    m.intake(FAR), m.intake(FAR)
    twin.force_next("jam")
    with pytest.raises(Stop):
        m.transfer(FAR, FAR2)
    assert m.state == "JAMMED"
    twin.power_loss()                                             # the power goes while the machine waits for a person
    m2 = Machine(twin, m.db)
    assert m2.state == "JAMMED" and not m2.wall_known             # HOME only: the prompt is shown again (section 7, 2)
    twin.clear_jam(FAR2, "top")
    twin.wall_closed = cap_on
    m2.jam_cleared("top")
    if cap_on:
        assert m2.state == "IDLE" and not refusals(m2) and m2.suspect == set() and catalog.diff(twin, m2.db) == {}
    else:                                                         # the person's answer is kept; the touch waits for a count
        assert m2.trace[-1] == ("JAMMED", "wall_count", "FAULT") and not refusals(m2)
        assert catalog.diff(twin, m2.db) == {} and m2._inflight() is None
        twin.wall_closed = True
        m2.fault_cleared()
        assert m2.state == "IDLE" and m2.wall_known


# ---- every route a firmware restart can take (T-0235; ICD-03 section 2 `_CC.wall_columns`) ------------------------------

def test_a_restart_seen_as_a_dropped_link_counts_before_any_pocket_beyond_the_starter():
    """Gap 1 of T-0233: the board restarts under a command and Moonraker drops the connection meanwhile, so the service
    sees no answer (`link_lost`), not a shutdown. When the person says it is fixed, the firmware is `ready` again but has
    forgotten its count: `_CC.wall_columns` reads 0, so recovery counts after its `HOME` and before its first touch."""
    twin, m, w, feed = by_column(4, ["a", "b", "c"])
    m.intake(FAR), m.intake(FAR)
    link = Link(twin)
    def hook(name):
        if name == "carrying":
            m.hook = lambda name: None
            cut_power(twin, "corridor")                           # the board restarts; the card falls in the corridor
            link.drop(ConnectionResetError("websocket closed"))
    m.hook = hook
    with pytest.raises(Stop) as stop:
        m.transfer(FAR, FAR2)
    assert stop.value.kind == "fault" and m.state == "FAULT" and m.fault == "link_lost"
    assert twin.state == "ready" and twin.wall_columns == 0
    link.up()
    m.fault_cleared()
    assert m.state == "LOOSE" and not refusals(m), m.trace[-3:]
    assert counts(twin) == 2 and m.wall_known
    assert ("RECOVER", "recovery_failed", "FAULT") not in m.trace
    m.loose_resolved()
    m.tray_opened(feed)
    twin.load(feed, [twin.lost.pop().printing])
    m.tray_closed(feed)
    m.intake(FAR2)
    assert catalog.diff(twin, m.db) == {} and m.suspect == set() and twin.count() == 3


@pytest.mark.parametrize("how", ["power_loss", "firmware_restart"])
def test_a_restart_while_idle_counts_before_the_next_cycle_goes_beyond_the_starter(how):
    """Gap 2 of T-0233: the firmware restarts while the service waits in `IDLE` and nothing is reported (a brown-out
    of the board alone, or a restart made by hand from Mainsail). The next cycle reads `_CC.wall_columns` 0 before it
    starts, so it homes and counts first; nothing is refused and the service never thinks it knows a count it lost."""
    twin, m, w, feed = by_column(4, ["a", "b", "c"])
    m.intake(FAR), m.intake(FAR)
    assert m.wall_status()["counted"]
    getattr(twin, how)()
    assert m.state == "IDLE" and m.wall_known                     # the service has not heard,
    assert not m.wall_status()["counted"]                         # but /status reads the firmware and says so at once
    m.transfer(FAR, FAR2)
    assert m.state == "IDLE" and m.wall_known and m.trace[-1][2] == "IDLE"
    assert ("WALL", "wall_counted", "IDLE") in m.trace[-12:] and not any(s[1] == "motion_error" for s in m.trace[-12:])
    assert catalog.diff(twin, m.db) == {} and m.suspect == set()


# ---- one helper reads the count before any pocket beyond the starter (T-0242) -------------------------------------

def counts(twin):
    """How many times the wall was measured. The twin refuses a pocket beyond the starter until it has been since the
    firmware started (T-0245), as machine.cfg does, so a move sent too early shows as one of the `refusals`."""
    return [e[0] for e in twin.events].count("measure_wall")


def refusals(m):
    """The steps where a command was refused and recovery began."""
    return [s for s in m.trace if s[1] == "motion_error"]


def test_check_columns_after_an_idle_restart_counts_before_touching_a_pocket_beyond_the_starter():
    """Review of T-0235: `check_columns` trusted the service's own count. With pocket 34 doubted for `wall_changed` and
    the firmware restarted while the service sat in `IDLE`, it sent `GOTO_POCKET 34` with no `MEASURE_WALL`, was refused,
    went back to `IDLE` with `wall_known` still true, and did the same on every call until a card cycle ran. Now it reads
    `_CC.wall_columns` first, counts, and touches 34."""
    twin, m, w, feed = by_column(4, ["a", "b", "c"])
    m._mark(FAR2, "wall_changed")
    twin.firmware_restart()
    assert m.state == "IDLE" and m.wall_known                     # nothing told the service
    before = len(m.trace)
    left = m.check_columns()
    assert not any(s[1] == "motion_error" for s in m.trace[before:]), m.trace[before:]
    assert left == [] and FAR2 not in m.suspect and m.state == "IDLE" and m.wall_known and twin.wall_columns == 4
    assert ("WALL", "columns_checked", "IDLE") == m.trace[-1]


@pytest.mark.parametrize("how", ["power_loss", "firmware_restart"])
def test_a_silent_restart_in_a_cycle_before_the_grip_counts_before_the_source_and_finishes_the_move(how):
    """Review of T-0235: the firmware restarts after the cycle has read the count and before the head reaches the
    source, and nothing reports it. The pick used to `HOME` (the firmware was not homed), send `GOTO_POCKET 31`, be
    refused beyond the starter, and recover by homing alone: the job stopped and `wall_known` stayed true until the next
    cycle. Now the move to the source reads the count first, so it homes, counts and carries on, with nothing refused."""
    twin, m, w, feed = by_column(4, ["a", "b", "c"])
    m.intake(FAR), m.intake(FAR)
    real_go = m._go
    def go(state, signal):
        real_go(state, signal)
        if state == "TO_SRC":
            m._go = real_go
            getattr(twin, how)()                                  # nothing held yet: no card can fall
    m._go = go
    before = len(m.trace)
    out = m.transfer(FAR, FAR2)
    assert out["dst"] == FAR2
    assert not any(s[1] == "motion_error" for s in m.trace[before:]), m.trace[before:]
    assert m.state == "IDLE" and m.wall_known and twin.wall_columns == 4
    assert catalog.diff(twin, m.db) == {} and m.suspect == set()


def test_a_silent_restart_before_the_grip_with_no_count_to_be_had_ends_in_fault_wall_count():
    """As above, but the count fails (the cap is off: `MEASURE_WALL` finds no trip). Nothing is in flight, so the job
    stops in `FAULT` (`wall_count`) with nothing moved beyond the starter; when the cap is back and a person says so,
    the next cycle counts and the move is made."""
    twin, m, w, feed = by_column(4, ["a", "b", "c"])
    m.intake(FAR), m.intake(FAR)
    real_go = m._go
    def go(state, signal):
        real_go(state, signal)
        if state == "TO_SRC":
            m._go = real_go
            twin.firmware_restart()
            twin.wall_closed = False
    m._go = go
    with pytest.raises(Stop) as stop:
        m.transfer(FAR, FAR2)
    assert stop.value.kind == "fault" and m.state == "FAULT" and m.fault == "wall_count", m.trace[-4:]
    assert m.trace[-1] == ("TO_SRC", "wall_count", "FAULT") and not refusals(m) and m._inflight() is None
    twin.wall_closed = True
    m.fault_cleared()
    assert m.state == "IDLE" and m.wall_known
    m.transfer(FAR, FAR2)
    assert catalog.diff(twin, m.db) == {} and m.suspect == set()


def test_a_silent_restart_while_carrying_sends_no_move_the_firmware_would_refuse():
    """The firmware restarts with a card on the cup, on its way to the destination, and nothing reports it: the pump
    stopped, the card fell. The move to the destination reads the count first, finds 0, and sends nothing:
    recovery homes, counts and looks for the card, as after any restart in a cycle."""
    twin, m, w, feed = by_column(4, ["a", "b", "c"])
    m.intake(FAR), m.intake(FAR)
    def hook(name):
        if name == "carrying":
            m.hook = lambda name: None
            cut_power(twin, "corridor")
    m.hook = hook
    log = sent_with(twin, ("measure_wall", "goto_pocket", "power_loss"))
    with pytest.raises(Stop):
        m.transfer(FAR, FAR2)
    after = log[log.index(("power_loss", None)):]
    assert after[1] == ("measure_wall", None), log   # nothing sent before the count
    assert any(s[1:] == ("count_lost", "RECOVER") for s in m.trace) and not refusals(m), m.trace[-8:]
    assert m.state == "LOOSE" and m.wall_known and twin.wall_columns == 4
    settle(twin, m)
    assert m.state == "IDLE"


def sent_with(twin, names=("home", "measure_wall", "goto_pocket", "cal_touch", "release")):
    """Log the commands in `names` as they are sent to the twin, each with its first argument (T-0281)."""
    log = []
    for name in names:
        real = getattr(twin, name)
        def call(*args, _real=real, _name=name, **kwargs):
            log.append((_name, args[0] if args else None))
            return _real(*args, **kwargs)
        setattr(twin, name, call)
    return log


def first_of(log, name, pred=lambda arg: True):
    return next((i for i, (c, a) in enumerate(log) if c == name and pred(a)), None)


def test_calibrate_after_an_idle_restart_counts_before_any_touch_beyond_the_starter():
    """Review of T-0242, point 1: `calibrate_wall` tested `wall_known` only. Four columns, counted; the firmware restarts
    while the service sits in `IDLE`; `calibrate_wall` on the last column sent `CAL_TOUCH` beyond the starter, was refused,
    went `WALL` -> `motion_error` -> `RECOVER` -> `IDLE` with `wall_known` still true, on every call. Now it reads
    `_CC.wall_columns` first and counts."""
    twin, m, w, feed = by_column(4)
    log = sent_with(twin)
    twin.firmware_restart()
    assert m.state == "IDLE" and m.wall_known                     # nothing told the service
    before = len(m.trace)
    rec = m.calibrate_wall(wall.column_pockets(3))
    far = lambda p: wall.beyond_starter(p)
    assert first_of(log, "measure_wall") is not None and first_of(log, "measure_wall") < first_of(log, "cal_touch", far), log[:6]
    assert not any(s[1] == "motion_error" for s in m.trace[before:]), m.trace[before:]
    assert rec is not None and m.trace[-1] == ("WALL", "calibrated", "IDLE") and m.wall_known and twin.wall_columns == 4


def test_check_columns_counts_first_before_it_calibrates_after_an_idle_restart():
    """Review of T-0242, point 2: the up-front count in `check_columns` could be removed with every test green, since
    `_probe` counts anyway. It matters when the check calibrates before it touches: here a pocket column beyond the
    starter to recalibrate (column 2), after the firmware restarted unseen. Without the count the first `CAL_TOUCH` is refused."""
    twin, m, w, feed = by_column(3)
    log = sent_with(twin)
    twin.firmware_restart()
    before = len(m.trace)
    left = m.check_columns(recalibrate=wall.column_pockets(2))
    assert first_of(log, "measure_wall") is not None and first_of(log, "measure_wall") < first_of(log, "cal_touch"), log[:6]
    assert not any(s[1] == "motion_error" for s in m.trace[before:]), m.trace[before:]
    assert m.trace[before:before + 2] == [("IDLE", "count_wall", "WALL"), ("WALL", "wall_counted", "IDLE")]
    assert left == [] and m.trace[-1] == ("WALL", "columns_checked", "IDLE") and twin.wall_columns == 3


@pytest.mark.parametrize("told", [False, True])
def test_a_cover_opened_and_closed_with_a_card_held_sets_it_down_counts_and_carries_it_on(told):
    """Review of T-0242, point 3: the cover loop opens and closes while a card is carried to pocket 34. The firmware
    forgets the count (and its position) but the pump stays on, so the card is still held. The service read the 0 as a
    restart, sent `RELEASE` and dropped the card (`LOOSE`). Now it never releases a card the vacuum switch says is held:
    it homes, sets the card down on a scratch pocket, counts, and moves it on to 34. `told`: the service is also told of
    the loop (`cover_opened`, `cover_closed`), as when Klipper's button is read: then nothing moves until a person has
    answered (`COVER`, T-0298). Not told (an opening shorter than Moonraker's status interval), it carries on by itself.
    Either way the touches are owed and done."""
    twin, m, w, feed = by_column(4, ["a", "b", "c"])
    m.intake(FAR), m.intake(FAR)
    def hook(name):
        if name == "carrying":
            m.hook = lambda name: None
            twin.open_cover()
            if told:
                m.cover_opened()
            assert twin.vacuum_ok()                               # the pump is on: the card is still on the cup
            twin.close_cover()
            if told:
                m.cover_closed()
    m.hook = hook
    log = sent_with(twin)
    card = m._top(FAR)
    if told:
        with pytest.raises(Stop) as stop:
            m.transfer(FAR, FAR2, job_id=5)
        assert stop.value.kind == "cover_open" and m.state == "COVER" and m.covers()["closed"] and len(twin.held) == 1
        assert [c for c, _ in log if c != "goto_pocket"] == []    # one refused move at most, no HOME, no RELEASE
        moved = m.cover_answered("nothing_moved")
    else:
        moved = m.transfer(FAR, FAR2, job_id=5)
    assert ("WALL", "cover_touched", "IDLE") in m.trace and m.touched is None
    assert ("TO_DST", "count_lost_held", "TO_DST") in m.trace and (("TO_DST", "count_lost", "RECOVER") in m.trace) == told
    assert not any(e[0] in ("dropped", "dropped_by_restart") for e in twin.events), twin.events[-6:]
    park = S2                                                     # on the source's level (T-0447)
    i_park, i_count = first_of(log, "goto_pocket", lambda p: p == park), first_of(log, "measure_wall")
    assert first_of(log, "home") < i_park < i_count < first_of(log, "goto_pocket", lambda p: p == FAR2), log
    assert moved["dst"] == FAR2 and moved["card_id"] == card and m._top(FAR2) == card and m._count(park) == 0
    assert catalog.diff(twin, m.db) == {} and m.state == "IDLE" and m.wall_known and twin.wall_columns == 4
    assert m.db.execute("SELECT kind, from_pocket, to_pocket FROM move_log WHERE card_id = ? ORDER BY seq DESC LIMIT 2",
                        (card,)).fetchall() == [("transfer", park, FAR2), ("transfer", FAR, park)]


def test_a_card_held_with_no_scratch_pocket_to_wait_on_goes_to_the_reject_tray():
    """The same with both scratch pockets doubted: nowhere in the starter to wait but the reject tray. The card is placed
    there and logged, the job stops there, and nothing is dropped."""
    twin, m, w, feed = by_column(4, ["a", "b", "c"])
    m.intake(FAR), m.intake(FAR)
    for p in m.scratch:
        m._mark(p, "jam")
    def hook(name):
        if name == "carrying":
            m.hook = lambda name: None
            twin.open_cover()
            twin.close_cover()
    m.hook = hook
    card = m._top(FAR)
    moved = m.transfer(FAR, FAR2)
    assert moved["dst"] == m.reject and m._top(m.reject) == card and catalog.diff(twin, m.db) == {}
    assert not any(e[0] in ("dropped", "dropped_by_restart") for e in twin.events) and m.state == "IDLE"


def test_a_count_inside_a_cycle_is_logged_under_that_cycle_s_job():
    """Review of T-0242, point 4: `_to_pocket` logged a count under `_job_id`, which only `check_columns` and
    `calibrate_wall` set and nothing cleared. A check under job 7, then a transfer under job 9 during which a person adds
    a column unseen: the column's `added` row named job 7. Now it names 9, and `_job_id` is cleared after each job."""
    twin, m, w, feed = by_column(3, ["a", "b", "c"])
    m.intake(FAR), m.intake(FAR)
    m.check_columns(job_id=7)
    assert m._job_id is None
    real_go = m._go
    def go(state, signal):
        real_go(state, signal)
        if state == "TO_SRC":
            m._go = real_go
            twin.home()                                           # the head parked in the well, the cup empty
            twin.add_column()
            twin.close_cover()
    m._go = go
    m.transfer(FAR, FAR2, job_id=9)
    rows = m.db.execute("SELECT column_no, event, job_id FROM column_log WHERE column_no = 3").fetchall()
    assert rows == [(3, "added", "9")], rows            # job ids are text (ICD-05)
    assert m._job_id is None and twin.wall_columns == 4


def test_a_count_inside_a_cycle_that_finds_the_source_s_column_gone_sends_no_move_there():
    """Review of T-0242, point 5: a count made inside `_to_pocket` did not re-check that the pocket's column is still on
    the wall, as `_wall_before_move` does. A person takes the last column off unseen while a cycle from it is starting:
    the count finds three columns, and the service used to send `GOTO_POCKET` to a pocket of the absent column, which the
    firmware refuses. Now nothing is sent there: `FAULT` (`wall_count`) saying which pocket, nothing in flight."""
    twin, m, w, feed = by_column(4, ["a", "b", "c"])
    gone = wall.column_pockets(3)[0]
    m.intake(gone)
    real_go = m._go
    def go(state, signal):
        real_go(state, signal)
        if state == "TO_SRC":
            m._go = real_go
            twin.home()
            twin.remove_column()
            twin.close_cover()
    m._go = go
    log = sent_with(twin)
    with pytest.raises(Stop) as stop:
        m.transfer(gone, FAR2)
    assert stop.value.kind == "fault" and m.state == "FAULT" and m.fault == "wall_count", m.trace[-4:]
    assert first_of(log, "goto_pocket", lambda p: p == gone) is None and f"Pocket {gone}" in m.wall_error
    assert not refusals(m) and m._inflight() is None and gone in m.unusable


def test_the_count_s_timeout_allows_the_longest_measure_wall_with_a_margin():
    """T-0249 / T-0281 amendment: `MEASURE_WALL` takes about 18, 49 and 80 s at two, three and four columns, and longer
    with a dead switch searching every window and going back by `HOME`. The service's per-command timeout (30 s) would
    call a four-column count no answer (`link_lost`); the count has its own, which allows the longest with a quarter
    to spare. The times are the twin's (`movetime.measure_wall_plan`, `simulation/twin/TIMES.md`)."""
    import movetime as M
    longest = max([M.measure_wall_plan(M.WALL_SEARCH.striker(n)).wall_s for n in (2, 3, 4)]
                  + [M.measure_wall_plan(None).wall_s])
    assert 79 < M.measure_wall_plan(M.WALL_SEARCH.striker(4)).wall_s < 81
    assert motion.timeout_s("measure_wall") >= 1.25 * longest, (motion.timeout_s("measure_wall"), longest)
    assert motion.timeout_s("lift") == motion.COMMAND_TIMEOUT_S < motion.timeout_s("goto_pocket") < longest


def test_home_s_timeout_allows_a_home_from_the_far_end_of_the_widest_wall():
    """T-0353: from the far pocket of any wall, the cup down on the lower level, `HOME` takes longer than the 30 s of the other
    commands, and a probe error leaves the machine just there."""
    import movetime as M
    far = [M.home_s(P.Wall(n).travel_x_mm, 107.0, M.LIMITS.plunge, 1) for n in (2, 3, 4)]
    assert min(far) > motion.COMMAND_TIMEOUT_S and motion.timeout_s("home") >= 1.25 * max(far), far


def test_no_answer_to_the_count_read_before_a_cycle_ends_in_link_lost():
    """`_CC.wall_columns` is read through the link like `homed` (T-0235): no answer is `link_lost`, nothing moves."""
    twin, m = filed(["a", "b"])
    real = pickplace.motion.Twin.wall_columns
    try:
        pickplace.motion.Twin.wall_columns = property(lambda t: (_ for _ in ()).throw(TimeoutError("no answer")))
        with pytest.raises(Stop) as stop:
            m.transfer(A, B)
    finally:
        pickplace.motion.Twin.wall_columns = real
    assert stop.value.kind == "fault" and m.state == "FAULT" and m.fault == "link_lost"
    settle(twin, m)
    m.transfer(A, B)
    assert catalog.diff(twin, m.db) == {}


def stop_now_at(twin, m, command, after=0):
    """A person presses Stop now just as the service sends `command` (the `after`+1-th time from now): `m.stop()` runs,
    the firmware shuts down, and the command is refused by it, as Klipper refuses anything in `shutdown`. `m` may be a
    dict whose "m" is filled in later (a `Machine` still starting up)."""
    real, seen = twin._command, [0]
    def pressed(name):
        if name == command:
            if seen[0] == after:
                twin._command = real
                (m["m"] if isinstance(m, dict) else m).stop()
            seen[0] += 1
        real(name)
    twin._command = pressed


def link_lost_with_the_card_held():
    """A filed machine in `FAULT` (`link_lost`) with a card on the cup, the link back up: the next `fault_cleared`
    starts a recovery with the firmware `ready` (so nothing to restart at its first read)."""
    twin, m = filed(["a", "b"])
    link = Link(twin)
    m.hook = lambda name: link.drop(ConnectionResetError("websocket closed")) if name == "carrying" else None
    with pytest.raises(Stop):
        m.transfer(A, B)
    m.hook = lambda name: None
    link.up()
    assert m.state == "FAULT" and m.fault == "link_lost" and twin.held and twin.state == "ready"
    return twin, m


@pytest.mark.parametrize("command", ["goto_pocket", "touch", "home"])
def test_stop_now_during_a_recovery_a_person_began_ends_in_fault_stopped_with_no_restart(command):
    """Gap 3 of T-0184: Stop now pressed while `fault_cleared`'s recovery runs. The firmware was `ready` when recovery
    began, so nothing may restart it: `FAULT` (`stopped`), and no `firmware_restart` and no `HOME` is sent until a person
    answers. Answering clears `stopping`, so a later real shutdown is `shutdown`, not `stopped`."""
    twin, m = link_lost_with_the_card_held()
    if command == "home":                                         # recovery homes first only when it must
        m.must_home = True
    log = sent(twin)
    stop_now_at(twin, m, command)
    assert m.fault_cleared() is None
    assert m.state == "FAULT" and m.fault == "stopped" and m.stopping, m.trace[-3:]
    assert "RESTART" not in log and log[-1] == command, log                # nothing at all after the stopped command
    assert twin.state == "shutdown" and not twin.held
    n = len(log)
    m.fault_cleared()                                             # the person answers: restart, HOME first, then recovery
    assert not m.stopping and log[n] == "RESTART" and first_move(log[n + 1:]) == "home"
    settle(twin, m)
    assert catalog.diff(twin, m.db) == {}
    src = next(p for p in (A, B) if twin.printings().get(p))
    twin.fail_next("goto_pocket", LOST_COMMS)                     # a real shutdown, later: not Stop now
    with pytest.raises(Stop):
        m.transfer(src, C)
    assert m.state == "FAULT" and m.fault == "shutdown"


def test_stop_now_during_a_recovery_at_service_start_ends_in_fault_stopped_with_no_restart(monkeypatch):
    """The other recovery that may restart the firmware: the one the service runs when it starts and finds a cycle in
    the journal. Stop now pressed during its touches ends in `FAULT` (`stopped`): no restart, no `HOME` after the stop."""
    twin, m = filed(["a", "b"])
    cut_at(m, twin, "carrying", "corridor")
    with pytest.raises(PowerCut):
        m.transfer(A, B)
    holder = {}
    real_startup = Machine._startup
    def startup(self):
        holder["m"] = self
        real_startup(self)
    monkeypatch.setattr(Machine, "_startup", startup)
    log = sent(twin)
    stop_now_at(twin, holder, "touch")
    m2 = Machine(twin, m.db)
    assert m2.state == "FAULT" and m2.fault == "stopped" and m2.stopping, m2.trace[-3:]
    assert "RESTART" not in log and log[-1] == "touch" and twin.state == "shutdown"
    n = len(log)
    m2.fault_cleared()
    assert not m2.stopping and log[n] == "RESTART" and first_move(log[n + 1:]) == "home"
    settle(twin, m2)
    assert catalog.diff(twin, m2.db) == {}


def test_a_shutdown_during_a_recovery_ends_in_fault_shutdown_with_no_restart():
    """T-0184's first judgment call: a second shutdown is a person's to look at. A recovery begun by `fault_cleared`
    with the firmware `ready` that meets a shutdown is not restarted: `FAULT` (`shutdown`)."""
    twin, m = link_lost_with_the_card_held()
    log = sent(twin)
    twin.fail_next("goto_pocket", LOST_COMMS)
    assert m.fault_cleared() is None
    assert m.state == "FAULT" and m.fault == "shutdown" and "RESTART" not in log and log[-1] == "goto_pocket"
    n = len(log)
    m.fault_cleared()
    assert log[n] == "RESTART" and first_move(log[n + 1:]) == "home"
    settle(twin, m)
    assert catalog.diff(twin, m.db) == {}


def test_stop_now_during_recoverys_last_command_still_ends_in_fault_stopped():
    """Stop now pressed during the last command recovery sends (the lift after the touch that finds the card at its
    destination), with nothing sent after it to be refused: recovery still ends in `FAULT` (`stopped`), not `IDLE`."""
    twin, m = filed(["a", "b"])
    m.hook = lambda name: twin.fail_next("lift", LOST_COMMS) if name == "released" else None
    with pytest.raises(Stop):
        m.transfer(A, B)
    m.hook = lambda name: None
    assert m.state == "FAULT" and m.fault == "shutdown"
    real, lifts, log = twin.lift, [], sent(twin)
    def lift(*args, **kwargs):
        out = real(*args, **kwargs)
        lifts.append(out)
        if len(lifts) == 2:                                       # the lift after the destination's touch: recovery's last
            m.stop()                                              # command, done before the stop lands
        return out
    twin.lift = lift
    m.fault_cleared()
    twin.lift = real
    assert log[-2:] == ["touch", "lift"] and log.count("RESTART") == 1   # nothing was sent after the stop to be refused
    assert m.state == "FAULT" and m.fault == "stopped", m.trace[-3:]
    settle(twin, m)
    assert catalog.diff(twin, m.db) == {} and not m.stopping


# ---- a real firmware shutdown, from the twin (ICD-03 section 3 c; T-0184) -----------------------------------------------

class Log(list):
    inject = None


def sent(twin):
    """Record every firmware command the twin carries out (its `_command`, which each command calls first) and every
    `firmware_restart`, in order. `log.inject = (n, error)` makes the n-th command from now fail with the twin's own
    `fail_next`: nothing in the service is patched."""
    log = Log()
    real_command, real_restart = twin._command, twin.firmware_restart
    def command(name):
        if log.inject and log.inject[0] == len(log):
            twin.fail_next(name, log.inject[1])
            log.inject = None
        log.append(name)
        real_command(name)
    def restart():
        log.append("RESTART")
        real_restart()
    twin._command, twin.firmware_restart = command, restart
    return log


def first_move(log):
    """The first command after a restart that moves a motor (`RELEASE` and `LIGHTS` only switch outputs)."""
    return next(c for c in log if c not in ("release", "lights", "grip"))


def settle(twin, m):
    """A person answers whatever the machine asks until it is `IDLE`: says a fault is fixed, pushes a lodged card in,
    looks for a lost one."""
    for _ in range(6):
        try:
            if m.state == "FAULT":
                m.fault_cleared()
            elif m.state == "JAMMED":
                twin.clear_jam(m._inflight()["at_pocket"], "top")
                m.jam_cleared("top")
            elif m.state == "LOOSE":
                m.loose_resolved()
        except Stop:
            pass
        if m.state == "IDLE":
            return
    raise AssertionError(f"not settled: {m.state} {m.trace[-3:]}")


def filing():
    twin, m = setup(["a", "b"])
    return twin, m, lambda: m.intake(A)


def retrieving():
    twin, m = filed(["a", "b", "c"])                              # `a` at the bottom of A: the job digs two cards first
    card = m.db.execute("SELECT card_id FROM card_identity WHERE scryfall_id = 'a'").fetchone()[0]
    return twin, m, lambda: m.retrieve(card)


@pytest.mark.parametrize("job", [filing, retrieving])
def test_a_shutdown_at_any_command_of_filing_or_retrieving_ends_in_fault_and_then_recovers(job):
    """The twin's own shutdown (`fail_next(command, LOST_COMMS)`) at every command a filing or a retrieval sends, in
    turn. Each ends in `FAULT` (`shutdown`) with nothing more sent; the person says it is fixed and recovery restarts
    the firmware, reads it `ready`, homes before anything else, and looks for the card (STATE_MACHINE.md section 7).
    After the prompts the catalog matches the machine, and the job run again finishes."""
    twin, m, run = job()
    log = sent(twin)
    run()
    steps = len(log)
    assert steps > 8 and "RESTART" not in log
    for n in range(steps):
        twin, m, run = job()
        log = sent(twin)
        log.inject = (n, LOST_COMMS)
        with pytest.raises(Stop) as stop:
            run()
        shut = len(log)                                           # nothing is sent after the command that shut down
        assert stop.value.kind == "fault", n
        assert m.state == "FAULT" and m.fault == "shutdown" and twin.state == "shutdown", (n, m.trace[-2:])
        assert not twin.held and not twin.pump
        settle(twin, m)
        assert log[shut] == "RESTART" and first_move(log[shut + 1:]) == "home", (n, log[shut:shut + 3])
        assert log.count("RESTART") == 1 and twin.state == "ready"
        assert catalog.diff(twin, m.db) == {}, n
        try:
            run()                                                 # the machine works again; a lost card stays lost
        except Stop as again:
            assert again.kind in ("empty", "input_empty"), (n, again.kind)
        assert catalog.diff(twin, m.db) == {}, n


def test_a_shutdown_found_at_start_up_is_restarted_before_home():
    """The service starts with the firmware already shut down (it shut down while the service was off): a person who
    starts the service wants it to carry on (section 10), so start-up restarts it, reads `ready`, then homes."""
    twin, m = filed(["a"])
    twin.shutdown(LOST_COMMS)
    log = sent(twin)
    m2 = Machine(twin, m.db)
    assert m2.state == "IDLE" and log[0] == "RESTART" and first_move(log[1:]) == "home" and twin.state == "ready"
    assert ("BOOT", "journal_empty", "WALL") in m2.trace and m2.wall_known
    twin.unplug_usb()                                             # again, and this time the board does not come back
    m3 = Machine(twin, m.db, pause=twin.wait)                     # does not raise
    assert m3.state == "FAULT" and m3.fault == "shutdown" and m3.trace == [("BOOT", "shutdown", "FAULT")]
    assert motion.NO_BOARD in m3.fault_message
    twin.plug_in_usb()
    assert m3.fault_cleared() is None and m3.state == "IDLE" and twin.homed


def test_a_restart_that_never_reads_ready_ends_in_fault_shutdown():
    """`firmware_restart` was sent, but the state stays `startup`: after RESTART_POLLS reads the service stops in `FAULT`
    (`shutdown`) without sending a command; it waits between reads. Asked again it only waits: nothing is sent to a Klipper
    that is starting (T-0349)."""
    twin, m = filed(["a", "b"])
    m.hook = lambda name: twin.fail_next("goto_pocket", LOST_COMMS) if name == "carrying" else None
    with pytest.raises(Stop):
        m.transfer(A, B)
    m.hook = lambda name: None
    real = twin.firmware_restart
    def stays_in_startup():
        real()
        twin.state = "startup"
    twin.firmware_restart = stays_in_startup
    waits = []
    m.pause = waits.append
    log = sent(twin)
    assert m.fault_cleared() is None
    assert m.state == "FAULT" and m.fault == "shutdown" and m.trace[-1] == ("RECOVER", "shutdown", "FAULT")
    assert log == ["RESTART"] and waits == [pickplace.RESTART_POLL_S] * pickplace.RESTART_POLLS
    def pause(seconds):                                           # it comes back by itself while the service waits
        twin.state = "ready"
    m.pause = pause
    settle(twin, m)
    assert log.count("RESTART") == 1 and catalog.diff(twin, m.db) == {}


def test_no_answer_to_the_restart_or_the_state_read_ends_in_link_lost():
    """`firmware_restart` and the state read go through the link (T-0184): no answer is `link_lost`, as for a command."""
    twin, m = filed(["a", "b"])
    m.hook = lambda name: twin.fail_next("lift", LOST_COMMS) if name == "gripped" else None
    with pytest.raises(Stop):
        m.transfer(A, B)
    m.hook = lambda name: None
    real = twin.firmware_restart
    def no_answer():
        raise TimeoutError("Moonraker did not answer in 30 s")
    twin.firmware_restart = no_answer
    assert m.fault_cleared() is None
    assert m.state == "FAULT" and m.fault == "link_lost" and m.trace[-1] == ("RECOVER", "link_lost", "FAULT")
    twin.firmware_restart = real
    settle(twin, m)
    assert catalog.diff(twin, m.db) == {}


# ---- Klipper that cannot start, and a board that comes and goes (ICD-03 section 3 c; T-0349) ------------------------------

def asked(twin, since=0):
    """The restarts Moonraker was asked for, in order; `since`: a `len(twin.events)` from before."""
    return [kind for kind, *_ in twin.events[since:] if kind in motion.ENDPOINTS_LINKED]


def back(twin, board="kept"):
    """The board's USB cable goes in again. `board`: it "kept" its power and ran on, had "shut_down", or lost its power ("off")."""
    if board == "shut_down":
        twin.board_shuts_down()
    elif board == "off":
        twin.board_loses_power()
    twin.plug_in_usb()


def faulted(cause=LOST_COMMS):
    """Two cards filed and the firmware shut down with a card between two pockets: `FAULT`, the journal open. `LOST_COMMS`: the
    board's USB cable is out, and nothing else happened to it."""
    twin, m = filed(["a", "b"])
    m.pause = twin.wait
    def hook(name):
        if name == "carrying":
            m.hook = lambda name: None
            twin.unplug_usb() if cause == LOST_COMMS else twin.shutdown(cause)
    m.hook = hook
    with pytest.raises(Stop):
        m.transfer(A, B)
    assert m.state == "FAULT" and m.fault == "shutdown" and m._inflight()
    return twin, m


TOO_CLOSE = "MCU 'mcu' shutdown: Timer too close"


def test_after_a_shutdown_the_service_sends_firmware_restart_and_nothing_else():
    twin, m = faulted(TOO_CLOSE)
    assert m.fault_message == TOO_CLOSE
    m.fault_cleared()
    assert asked(twin) == ["firmware_restart"] and m.fault_message is None
    settle(twin, m)
    assert catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("where", ["over_a_pocket", "between_pockets"])
@pytest.mark.parametrize("board", ["kept", "shut_down", "off"])
def test_a_card_stays_on_the_cup_while_only_the_usb_cable_is_out_and_the_service_finds_it_when_it_drops(where, board):
    """ICD-03 section 3 (c): the board does not know that its cable came out, so the pump runs on, through the fault and a restart
    that finds no board. The card drops when a restart reaches the board, or when the board itself stops; the service, which
    saw it on the cup when it stopped, then looks for it (T-0381)."""
    twin, m = filed(["a", "b"])
    m.pause = twin.wait
    def hook(name):
        if name == "carrying":
            m.hook = lambda name: None
            twin.unplug_usb(mid_travel=where == "between_pockets")
    m.hook = hook
    with pytest.raises(Stop):
        m.transfer(A, B)
    held = lambda: [c.printing for c in twin.held]
    assert m.state == "FAULT" and m.fault == "shutdown" and held() == ["b"] and twin.vacuum_ok()
    m.fault_cleared()                                             # too early: there is no board
    assert m.fault == "shutdown" and held() == ["b"] and twin.pump
    m.stop()                                                      # nor does Stop now reach it
    assert m.fault == "stopped" and held() == ["b"] and twin.pump
    back(twin, board)
    assert held() == (["b"] if board == "kept" else [])           # a board that stopped let go of it; plugging in changes nothing
    m.fault_cleared()
    assert not twin.held and not twin.pump and twin.state == "ready"
    assert m.state == ("JAMMED" if where == "over_a_pocket" else "LOOSE"), m.trace[-3:]
    settle(twin, m)
    assert catalog.diff(twin, m.db) == {}
    assert len(twin.lost) == (where == "between_pockets")


@pytest.mark.parametrize("lag", [0, 3])
def test_in_the_state_error_the_service_sends_restart_and_never_silences_moonraker(lag):
    """Klipper cannot read its variables file: `restart`, once per answer from the person, whether or not the board is there.
    `firmware_restart` there with the board unplugged would leave Moonraker silent (T-0340). `lag`: Moonraker still serves the
    old state a few times after the restart was asked for."""
    twin, m = faulted(TOO_CLOSE)
    twin.stale_reads = lag
    twin.variables_ok = False
    m.fault_cleared()
    assert m.state == "FAULT" and m.fault == "shutdown" and m.fault_message.startswith("Unable to parse existing variable file")
    assert asked(twin) == ["firmware_restart", "restart"]         # the board's shutdown first, then the state it left
    twin.unplug_usb()
    since = len(twin.events)
    m.fault_cleared()
    assert asked(twin, since) == ["restart"] and not twin.silent and m.fault == "shutdown"
    twin.variables_ok = True                                      # the file moved aside, the cable back
    twin.plug_in_usb()
    since = len(twin.events)
    m.fault_cleared()
    assert asked(twin, since) == ["restart"] and twin.state == "ready"
    settle(twin, m)
    assert catalog.diff(twin, m.db) == {}


def test_while_klipper_is_starting_the_service_waits_and_sends_nothing():
    twin, m = faulted()
    back(twin, "off")
    twin.start_in_time = True
    twin.firmware_restart()                                       # somebody else asked for it
    since, began = len(twin.events), twin.clock_s
    m.fault_cleared()
    assert asked(twin, since) == [] and twin.state == "ready" and m.fault != "shutdown"
    assert twin.clock_s - began >= P.FIRMWARE_RESTART_S
    settle(twin, m)
    assert catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("in_time", [False, True])
@pytest.mark.parametrize("board", ["kept", "shut_down", "off"])
@pytest.mark.parametrize("when", ["before", "after"])
def test_a_board_that_comes_back_needs_one_answer_from_the_person(board, when, in_time):
    """The USB cable was out and is in again, the board having kept its power, shut down, or lost its power. One "it is
    fixed" brings the machine back, whatever order of restarts that takes (measured in CI, T-0349); a person who answers
    before the cable is in is told what Klipper says, after the 91 s it looks for the board, and Moonraker never falls silent."""
    twin, m = faulted()
    twin.start_in_time = in_time
    if when == "after":
        began = twin.clock_s
        m.fault_cleared()
        assert asked(twin) == ["firmware_restart"] and m.fault == "shutdown" and motion.NO_BOARD in m.fault_message
        assert P.KLIPPER_LOOKS_S <= twin.clock_s - began <= pickplace.RESTART_POLLS * pickplace.RESTART_POLL_S
    since = len(twin.events)
    back(twin, board)
    m.fault_cleared()
    assert asked(twin, since) == {("kept", "before"): ["firmware_restart", "restart"], ("kept", "after"): ["restart"],
                                  ("shut_down", "before"): ["firmware_restart", "firmware_restart"],
                                  ("shut_down", "after"): ["restart", "firmware_restart"],
                                  ("off", "before"): ["firmware_restart"], ("off", "after"): ["restart"]}[board, when]
    assert twin.state == "ready" and not twin.silent and m.fault != "shutdown"
    settle(twin, m)
    assert catalog.diff(twin, m.db) == {}


def test_stop_now_in_the_state_error_does_not_make_it_a_shutdown_to_the_next_restart():
    """Klipper that never started reads `shutdown` after an emergency stop, with the message it had (measured in CI):
    `firmware_restart` would still silence Moonraker with no board there."""
    twin, m = faulted()
    m.fault_cleared()
    assert twin.state == "error"
    m.stop()
    assert twin.state == "shutdown" and motion.NO_BOARD in twin.shutdown_message and m.fault == "stopped"
    since = len(twin.events)
    m.fault_cleared()
    assert asked(twin, since) == ["restart"] and not twin.silent and m.fault == "shutdown"


def test_stop_now_while_the_service_waits_for_klipper_ends_the_wait():
    twin, m = faulted()
    began = twin.clock_s
    def pause(seconds):
        twin.wait(seconds)
        if twin.clock_s - began >= 5:
            m.stopping = True                                     # `stop_now`, from the request's thread
    m.pause = pause
    m.fault_cleared()
    assert m.state == "FAULT" and m.fault == "stopped" and twin.clock_s - began == pytest.approx(5) and asked(twin) == ["firmware_restart"]


@pytest.mark.parametrize("cable", ["out", "in"])
def test_stop_now_that_found_klipper_starting_is_followed_by_restart_first(cable):
    """Stop now while Klipper is starting reads as any other emergency stop, but Klipper has not read who the board is:
    `firmware_restart` with no board there would silence Moonraker (T-0353). The service knows that it was never `ready`
    since the restart, and sends `restart` first (T-0381)."""
    twin, m = faulted()
    if cable == "in":
        back(twin, "off")
    twin.start_in_time = True
    def pause(seconds):
        twin.wait(seconds)
        m.pause = twin.wait
        m.stop_now()                                              # from the request's thread
    m.pause = pause
    m.fault_cleared()
    assert m.state == "FAULT" and m.fault == "stopped"
    assert twin.state == "shutdown" and twin.shutdown_message == EMERGENCY_STOP
    since = len(twin.events)
    m.fault_cleared()
    assert not twin.silent and asked(twin, since) == ["restart"]
    if cable == "out":
        assert m.fault == "shutdown" and motion.NO_BOARD in m.fault_message
        back(twin)
        m.fault_cleared()
    assert twin.state == "ready"
    settle(twin, m)
    since = len(twin.events)
    m.stop()                                                      # `ready` was read since: an ordinary stop again
    m.fault_cleared()
    assert m.state == "IDLE" and asked(twin, since) == ["firmware_restart"] and catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("when", ["fault_cleared", "after_the_restart", "service_start"])
def test_a_moonraker_that_never_answers_ends_in_link_lost_within_the_stated_time(when, monkeypatch):
    """T-0340: Moonraker can answer nothing about Klipper until Klipper's process is restarted. Every request has a limit
    (ICD-03 section 3 c), and the first that gets no answer ends in `FAULT` (`link_lost`)."""
    twin, m = faulted()
    if when == "after_the_restart":                               # a service that asks for the wrong one, or somebody else does
        m.fault_cleared()
        assert twin.state == "error"
        monkeypatch.setattr(motion, "next_restart", lambda *_, **__: ("firmware_restart", "wrong"))
    else:
        twin.silent = True
    began = twin.clock_s
    if when == "service_start":
        m = Machine(twin, m.db, pause=twin.wait)
    else:
        m.fault_cleared()
    assert m.state == "FAULT" and m.fault == "link_lost" and twin.silent
    assert twin.clock_s - began == pytest.approx(motion.READ_TIMEOUT_S)
    monkeypatch.undo()
    back(twin, "off")
    twin.restart_klipper_process()
    settle(twin, m)
    assert catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("which", ["offsets", "level_dz"])
def test_a_saved_calibration_that_reads_null_stores_and_sends_nothing(which, monkeypatch):
    """Moonraker answers `null` for `save_variables` outside `ready` (T-0340): not known, never "nothing stored". Nothing is
    sent to the firmware or written into the record because of it, and what is wrong is told by the state. The twin serves
    `null` in the state `error`; here the state still read `ready` a moment before."""
    twin, m = filed(["a"])
    m.calibrate_wall()
    record, resent = m.calibration_record(), m.calibration_resent
    log = sent(twin)
    with monkeypatch.context() as gone:
        gone.setattr(Twin, which, property(lambda self: None))
        m.wall_known = False
        m.count_wall()
        assert not {"set_pocket_offset", "set_level_offset", "measure_wall"} & set(log)
        assert m.calibration_record() == record and m.calibration_resent == resent and not m.wall_known
    m.count_wall()
    assert m.state == "IDLE" and m.wall_known and "measure_wall" in log


def test_the_wall_s_fault_says_why_too():
    twin, m = filed(["a"])
    m.wall_known = False
    twin.measure_wall = lambda: (_ for _ in ()).throw(MotionError("E_WALL_COUNT", "no striker"))
    m.count_wall()
    assert m.fault == "wall_count" and m.fault_message == m.wall_error and "no striker" in m.fault_message


def test_a_shutdown_under_home_or_the_count_is_shutdown_not_home_failed():
    """A `HOME` or a `MEASURE_WALL` that the firmware answers by shutting down is not a failed `HOME` or a failed count:
    the state says `shutdown` (ICD-03 section 3 c), and that is the cause (T-0184)."""
    twin, m = filed(["a"])
    m.cover_opened()
    twin.fail_next("home", LOST_COMMS)
    m.cover_closed()
    assert m.state == "FAULT" and m.fault == "shutdown" and m.trace[-1] == ("WALL", "shutdown", "FAULT")
    settle(twin, m)
    assert m.wall_known and twin.state == "ready"
    m.cover_opened()
    twin.fail_next("measure_wall", LOST_COMMS)
    m.cover_closed()
    assert m.state == "FAULT" and m.fault == "shutdown"
    settle(twin, m)
    m.transfer(A, B)
    assert catalog.diff(twin, m.db) == {}


def test_stop_now_ends_in_fault_stopped_and_a_person_carries_on():
    """ICD-04 `POST /stop`: Moonraker's emergency stop. In a cycle the next command is refused and recovery ends in
    `FAULT` (`stopped`), not `shutdown`; while idle it is `FAULT` (`stopped`) at once. `fault_cleared` restarts, homes
    and finds the card that dropped."""
    twin, m = filed(["a", "b"])
    m.hook = lambda name: m.stop() if name == "carrying" else None
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)
    m.hook = lambda name: None
    assert stop.value.kind == "fault" and m.state == "FAULT" and m.fault == "stopped"
    assert m.trace[-1] == ("RECOVER", "stopped", "FAULT") and twin.shutdown_message == EMERGENCY_STOP
    settle(twin, m)
    assert catalog.diff(twin, m.db) == {} and not m.stopping
    m.stop()                                                      # idle: at once
    assert m.state == "FAULT" and m.fault == "stopped" and m.trace[-1] == ("IDLE", "stopped", "FAULT")
    log = sent(twin)
    assert m.fault_cleared() is None and m.state == "IDLE" and log[0] == "RESTART" and first_move(log[1:]) == "home"
    m.transfer(A, B)
    assert catalog.diff(twin, m.db) == {}


def test_a_failed_home_from_the_twin_ends_in_home_failed():
    """`fail_next("home", HOME_NO_TRIGGER)`: Klipper's own failed `HOME` (ICD-03 section 3 b), firmware still `ready`.
    Nothing patched: `home_failed`, and no restart is sent for it (T-0184)."""
    twin, m = filed(["a", "b"])
    m.must_home = True
    twin.fail_next("home", HOME_NO_TRIGGER)
    log = sent(twin)
    with pytest.raises(Stop):
        m.transfer(A, B)
    assert m.state == "FAULT" and m.fault == "home_failed" and twin.state == "ready" and "RESTART" not in log
    settle(twin, m)
    m.transfer(A, B)
    assert catalog.diff(twin, m.db) == {} and "RESTART" not in log


def test_every_fault_cause_the_service_ends_in_is_a_row_of_icd04_section_2c():
    """ICD-04 section 2c names each `fault` cause the app shows; the service ends in exactly those (T-0184)."""
    icd = (Path(__file__).resolve().parents[2] / "docs/interfaces/ICD-04-service-api.md").read_text()
    table = icd.split("### 2c. Fault causes")[1].split("### 2d.")[0]
    listed = set(re.findall(r"^\| `([a-z_]+)` \|", table, re.M)) - {"cause"}          # less the header
    model = (Path(__file__).parent / "pickplace.py").read_text()
    used = set(re.findall(r'_fault\("([a-z_]+)"\)|_go\("FAULT", "([a-z_]+)"\)|"([a-z_]+)" if self\.stopping else "([a-z_]+)"', model))
    used = {c for group in used for c in group if c}
    used |= {motion.fault_cause(e("x", OSError())) for e in (motion.LinkError, motion.SensorError, motion.Cancelled)}
    assert {"shutdown", "stopped", "link_lost", "home_failed"} <= used
    assert used == listed, f"in the service only: {sorted(used - listed)}; in ICD-04 only: {sorted(listed - used)}"


# ---- the camera's station calibration (ICD-06 section 1a, ICD-05 3.12; T-0295) ---------------------------------------
# The real recognition code on the simulated camera (`simulation/camera`, `software/recognition`): numpy and OpenCV.

SCALE = 0.3                      # of the sensor's 4608 x 2592 px: 9.5 px/mm, quick enough and still read


@pytest.fixture(scope="module")
def cards_on_camera():
    """Eight stand-in cards: their pictures and the recognition index over them. The twin's printings are their ids."""
    sys.path[:0] = [str(Path(__file__).resolve().parents[2] / p) for p in ("software/recognition", "simulation/camera")]
    import recog
    import synth
    recs, specs = synth.make_collection(8, seed=23)
    images = {r["id"]: synth.render(**specs[r["id"]]) for r in recs}
    index = recog.Index([recog.record_from_scryfall(r) for r in recs],
                        [recog.hash_card(synth.reference_image(images[r["id"]])) for r in recs])
    return [r["id"] for r in recs], images, index


def with_camera(cards_on_camera, folder, feed, db=None, twin=None):
    """A machine whose camera is the simulated one, at ICD-06's placement tolerance. `m.set` is what the camera is set to."""
    import camera
    import station
    ids, images, index = cards_on_camera
    if twin is None:
        twin = Twin(params=P.Params(faults=P.FaultRates(), touch_noise_mm=0.0), layout=P.ENCLOSED_LAYOUT)
        twin.load(INPUT, [ids[i] if isinstance(i, int) else i for i in feed])
    level = camera.LEVELS["expected"].replace(shift_mm=1.45, height_mm=0.5, tilt_deg=0.3)
    cam = camera.TwinCamera(twin, images.get, level, seed=5, scale=SCALE)
    settings = {"px_per_mm": camera.F_PX * SCALE / camera.DISTANCE_MM, "exposure_us": 20000, "gain": 1.0, "lens_position": 9.0}
    m = Machine(twin, db, station=station.Station(cam, index, lambda: settings, folder, use_ocr=False))
    m.set = settings
    return twin, m


def empty_the_retrieved_tray(twin, m):
    m.tray_opened(OUTPUT)
    twin.pockets[OUTPUT].stack.clear()
    m.tray_closed(OUTPUT)


def refused(m, job):
    """`job` is refused for want of a calibration before anything moves."""
    before = m.db.execute("SELECT COUNT(*) FROM move_log").fetchone()[0]
    with pytest.raises(Stop) as stop:
        job()
    assert stop.value.kind == "camera_uncalibrated" and m.trace[-1] == ("IDLE", "refused_camera", "IDLE")
    assert m.db.execute("SELECT COUNT(*) FROM move_log").fetchone()[0] == before and m._inflight() is None
    return True


def test_the_camera_is_calibrated_from_the_feed_tray_and_then_reads_cards(cards_on_camera, tmp_path):
    """The whole of it: refused without one, taken with five cards the catalog never hears of, kept across a restart."""
    ids = cards_on_camera[0]
    twin, m = with_camera(cards_on_camera, tmp_path, [6, 7, 0, 1, 2, 3, 4])
    assert m.station.status() == {"calibrated": False, "why": "not_taken"}
    assert refused(m, lambda: m.intake(A)) and len(twin.pockets[INPUT].stack) == 7
    log = record(twin, ["goto_pocket", "goto_station", "lights"])
    done = m.calibrate_camera("J1")
    assert done["calibrated"] and m.calibration_error is None and m.state == "IDLE" and not twin.lit
    assert log[:3] == [("goto_station",), ("lights", True), ("lights", False)]         # the empty station first
    assert log[3:8] == [("goto_pocket", INPUT), ("goto_station",), ("lights", True), ("lights", False), ("goto_pocket", OUTPUT)]
    assert sum(c == ("goto_station",) for c in log) == 1 + 5
    assert len(twin.pockets[OUTPUT].stack) == 5 and len(twin.pockets[INPUT].stack) == 2
    assert not m.db.execute("SELECT * FROM card").fetchall() and not m.db.execute("SELECT * FROM move_log").fetchall()
    assert m._inflight() is None and m.suspect == set()
    assert [f.name for f in tmp_path.iterdir()] == [m.db.execute("SELECT file FROM service_station_cal").fetchone()[0]]
    empty_the_retrieved_tray(twin, m)
    assert m.intake(A)["printing"] == ids[7]
    _, m2 = with_camera(cards_on_camera, tmp_path, None, db=m.db, twin=twin)            # the service starts again
    m2.intake(A)
    assert twin.printings() == {A: [ids[7], ids[6]]} and catalog.diff(twin, m2.db) == {} and m2.suspect == set()
    m2.transfer(A, B)                                             # a transfer passes no camera


def test_a_picture_taken_with_no_card_on_the_cup_is_not_counted_for_the_calibration(cards_on_camera, tmp_path):
    """Four cards, then the cup seals on the feed tray's bare floor (T-0346): the fifth picture shows no card."""
    twin, m = with_camera(cards_on_camera, tmp_path, [0, 1, 2, 3])
    seals_on_nothing(twin, m)
    assert m.calibrate_camera() is None and m.state == "IDLE" and m._inflight() is None
    assert "ran out after 4 of 5 cards" in m.calibration_error and not m.station.status()["calibrated"]
    assert len(twin.pockets[OUTPUT].stack) == 4 and m.suspect == set()


def test_a_changed_setting_or_a_damaged_file_asks_for_the_calibration_again(cards_on_camera, tmp_path):
    twin, m = with_camera(cards_on_camera, tmp_path, [5, 0, 1, 2, 3, 4])
    m.calibrate_camera()
    for key in ("exposure_us", "gain", "lens_position", "px_per_mm"):
        was, m.set[key] = m.set[key], m.set[key] * 1.1
        assert m.station.status()["why"] == "settings" and m.station.status()["changed"] == [key]
        assert refused(m, lambda: m.intake(A))
        m.set[key] = was
        assert m.station.status()["calibrated"]                   # set back: the calibration is of this state again
    m._level_sent(1, 0.4)                                         # the station's level travels higher: the card moved in the picture
    assert m.station.status()["changed"] == ["level_offset_mm"] and refused(m, lambda: m.reverify(A))
    m._level_sent(1, 0.0)
    m._level_sent(0, 0.4)                                         # the other level is none of the camera's business
    assert m.station.status()["calibrated"]
    path = next(tmp_path.iterdir())
    data = path.read_bytes()
    for damage in (lambda: path.write_bytes(data[:-100]), path.unlink):
        damage()
        _, again = with_camera(cards_on_camera, tmp_path, None, db=m.db, twin=twin)
        assert again.station.status()["why"] == "unreadable" and refused(again, lambda: again.intake(A))


def test_a_picture_that_no_longer_fits_the_calibration_is_a_sensor_fault_and_the_card_goes_to_reject(cards_on_camera, tmp_path):
    """The camera's picture size changed: recog says "retake the calibration". The card is held in `FAULT`; when a person
    answers it is set down on the reject tray unread, not photographed into the same fault for ever."""
    twin, m = with_camera(cards_on_camera, tmp_path, [5, 6, 0, 1, 2, 3, 4])
    m.calibrate_camera()
    empty_the_retrieved_tray(twin, m)
    m.station.camera.scale = SCALE / 2
    with pytest.raises(Stop) as stop:
        m.intake(A)
    assert stop.value.kind == "fault" and m.state == "FAULT" and m.fault == "sensor_failed" and not twin.lit
    assert len(twin.held) == 1 and m._inflight()["phase"] == "carrying"
    assert m.station.status()["why"] == "picture_size"
    result = m.fault_cleared()
    assert ("CARRY", "unread", "TO_DST") in m.trace and m.state == "IDLE"
    assert result["dst"] == REJECT and result["printing"] is None and set(catalog.diff(twin, m.db)) == {REJECT}   # no name
    m.station.camera.scale = SCALE                                # even set back: the row says so until one is taken
    assert refused(m, lambda: m.intake(A))
    twin.load(INPUT, [cards_on_camera[0][i] for i in range(5)])
    m.tray_opened(INPUT)
    m.tray_closed(INPUT)
    assert m.calibrate_camera()["calibrated"] and m.intake(A)["dst"] == A


def test_a_camera_calibration_that_does_not_finish_keeps_the_earlier_one_and_says_why(cards_on_camera, tmp_path):
    twin, m = with_camera(cards_on_camera, tmp_path, [0, 1, 2, 0, 1, 2, 3, "blank", 0, 1, 2, 3, 4])
    m.calibrate_camera()
    first = m.station.status()
    empty_the_retrieved_tray(twin, m)
    assert m.calibrate_camera() is None and "no card found" in m.calibration_error and m.state == "IDLE"   # "blank" is not in the picture
    assert m.station.status() == first
    twin.load(INPUT, [cards_on_camera[0][i] for i in range(5)])
    m.tray_opened(INPUT)
    m.tray_closed(INPUT)
    m.hook = lambda name: m.set.update(gain=2.0)
    assert m.calibrate_camera() is None and "settings changed" in m.calibration_error
    m.hook = lambda name: None
    m.set["gain"] = 1.0
    assert m.calibrate_camera() is None and "ran out after 3 of 5" in m.calibration_error    # three were left
    assert m.station.status() == first and m.state == "IDLE" and len(list(tmp_path.iterdir())) == 1


def test_a_camera_calibration_is_refused_over_someone_elses_cards(cards_on_camera, tmp_path):
    twin, m = with_camera(cards_on_camera, tmp_path, [5, 0, 1, 2, 3, 4])
    m.calibrate_camera()
    empty_the_retrieved_tray(twin, m)
    m.intake(A)
    m.transfer(A, OUTPUT)
    with pytest.raises(Stop) as stop:
        m.calibrate_camera()
    assert stop.value.kind == "tray_not_empty" and m.state == "IDLE"


@pytest.mark.parametrize("point, state", [("carrying", "LOOSE"), ("over_dst", "LOOSE"), ("released", "IDLE")])
def test_power_loss_in_a_camera_calibration_leaves_no_catalog_rows(cards_on_camera, tmp_path, point, state):
    twin, m = with_camera(cards_on_camera, tmp_path, [0, 1, 2, 3, 4])
    cut_at(m, twin, point, where="here" if point == "released" else "corridor")
    with pytest.raises(PowerCut):
        m.calibrate_camera()
    _, m2 = with_camera(cards_on_camera, tmp_path, None, db=m.db, twin=twin)
    assert m2.state == state
    if state == "LOOSE":
        m2.loose_resolved()
    assert m2.state == "IDLE" and m2._inflight() is None and m2.station.why_not() == "not_taken"
    assert not m2.db.execute("SELECT * FROM card").fetchall() and not m2.db.execute("SELECT * FROM move_log").fetchall()


def test_power_loss_as_two_calibration_cards_are_down_doubts_nothing(cards_on_camera, tmp_path):
    twin, m = with_camera(cards_on_camera, tmp_path, [0, 1, 2, 3, 4])
    twin.force_next("double")
    cut_at(m, twin, "released")
    with pytest.raises(PowerCut):
        m.calibrate_camera()
    _, m2 = with_camera(cards_on_camera, tmp_path, None, db=m.db, twin=twin)
    assert m2.state == "IDLE" and m2.suspect == set() and not m2.db.execute("SELECT * FROM card").fetchall()


def test_a_service_restart_with_a_calibration_card_on_the_cup_sets_it_on_the_retrieved_tray(cards_on_camera, tmp_path):
    twin, m = with_camera(cards_on_camera, tmp_path, [0, 1, 2, 3, 4])
    def die(name):
        if name == "carrying":
            raise PowerCut                                        # the service only: the pump stays on
    m.hook = die
    with pytest.raises(PowerCut):
        m.calibrate_camera()
    _, m2 = with_camera(cards_on_camera, tmp_path, None, db=m.db, twin=twin)
    assert m2.state == "IDLE" and len(twin.pockets[OUTPUT].stack) == 1 and not m2.db.execute("SELECT * FROM card").fetchall()


# ---- no card data (ICD-06 section 5; T-0324): what is in the folder is `test_card_data.py`'s -------------------------

def test_without_card_data_nothing_is_read_and_retrievals_still_work(cards_on_camera, tmp_path):
    """The index comes from the folder the install fills. Without it the service starts, refuses what reads a card before
    anything moves and brings cards out (a dig included); once it is back, cards are read again."""
    import hashlib
    import json
    import card_data
    ids, images, index = cards_on_camera
    pair = tmp_path / "index"
    pair.mkdir()
    index.save(pair / "index.npz")
    (pair / "index.json").write_text(json.dumps({
        "format": 1, "hash_version": 1, "bulk_file": "default-cards-20261204100628.jsonl.gz", "printings": 8,
        "sha256": hashlib.sha256((pair / "index.npz").read_bytes()).hexdigest()}))
    data = card_data.CardData(tmp_path)
    photos = tmp_path / "service"
    twin, m = with_camera((ids, images, data.load()), photos, [5, 6, 7, 0, 1, 2, 3, 4])
    m.calibrate_camera()
    empty_the_retrieved_tray(twin, m)
    m.intake(A)
    m.intake(A)
    assert twin.printings()[A] == [ids[7], ids[6]]                # card 5 waits on the feed tray

    pair.rename(tmp_path / "gone")
    _, m = with_camera((ids, images, data.load()), photos, None, db=m.db, twin=twin)     # the service starts again
    assert data.status() == {"loaded": False, "why": "none"} and m.state == "IDLE" and m.station.status()["calibrated"]
    for job in (lambda: m.intake(A), lambda: m.reverify(A)):
        before = m.db.execute("SELECT COUNT(*) FROM move_log").fetchone()[0]
        log = record(twin, ["goto_pocket", "goto_station", "lights"])
        with pytest.raises(Stop) as stop:
            job()
        assert stop.value.kind == "no_card_data" and m.trace[-1] == ("IDLE", "refused_card_data", "IDLE")
        assert log == [] and m._inflight() is None
        assert m.db.execute("SELECT COUNT(*) FROM move_log").fetchone()[0] == before
    under = m.db.execute("SELECT card_id FROM placement WHERE pocket_id = ? ORDER BY position LIMIT 1", (A,)).fetchone()[0]
    m.retrieve(under)                                             # below the other card: a dig, the delivery, the restore
    assert twin.printings() == {A: [ids[6]], OUTPUT: [ids[7]], INPUT: [ids[5]]} and catalog.diff(twin, m.db) == {} and m.suspect == set()

    (tmp_path / "gone").rename(pair)
    m.station.index = data.load()
    assert data.tag == "index-20261204" and m.intake(A)["printing"] == ids[5]


def test_a_card_on_the_cup_when_the_service_starts_without_card_data_goes_to_reject_unread(cards_on_camera, tmp_path):
    ids, images, index = cards_on_camera
    twin, m = with_camera(cards_on_camera, tmp_path, [5, 0, 1, 2, 3, 4])
    m.calibrate_camera()
    empty_the_retrieved_tray(twin, m)
    def die(name):
        if name == "carrying":
            raise PowerCut                                        # the service only: the pump stays on
    m.hook = die
    with pytest.raises(PowerCut):
        m.intake(A)
    _, m2 = with_camera((ids, images, None), tmp_path, None, db=m.db, twin=twin)
    assert m2.state == "IDLE" and ("CARRY", "unread", "TO_DST") in m2.trace and not twin.held
    assert len(twin.pockets[REJECT].stack) == 1 and not twin.pockets[A].stack and m2._inflight() is None


def test_the_camera_can_be_calibrated_without_card_data_and_still_reads_nothing(cards_on_camera, tmp_path):
    _, m = with_camera((*cards_on_camera[:2], None), tmp_path, [0, 1, 2, 3, 4])
    assert m.calibrate_camera()["calibrated"]                     # pictures need no index
    with pytest.raises(motion.SensorError):
        m.station.identify()


def test_two_calibration_cards_at_once_doubt_nothing(cards_on_camera, tmp_path):
    twin, m = with_camera(cards_on_camera, tmp_path, [5, 0, 1, 2, 3, 4])
    twin.force_next("double")
    assert m.calibrate_camera()["calibrated"] and m.suspect == set()
    assert len(twin.pockets[OUTPUT].stack) == 6


def test_a_refusal_with_a_calibration_card_held_takes_one_card_more(cards_on_camera, tmp_path):
    twin, m = with_camera(cards_on_camera, tmp_path, [5, 0, 1, 2, 3, 4])
    real, n = twin.goto_station, {"n": 0}
    def refuse():
        n["n"] += 1
        if n["n"] == 3:
            raise MotionError("E_HEAD_DOWN")
        real()
    twin.goto_station = refuse
    assert m.calibrate_camera()["calibrated"] and len(twin.pockets[OUTPUT].stack) == 6


def test_the_camera_failing_in_a_calibration_ends_in_fault(cards_on_camera, tmp_path):
    """At the empty station (nothing held), then with a card held: it is set on the tray when the fault is answered."""
    twin, m = with_camera(cards_on_camera, tmp_path, [0, 1, 2, 3, 4])
    capture = m.station.camera.capture
    def fail():
        raise RuntimeError("no frame")
    m.station.camera.capture = fail
    assert m.calibrate_camera() is None and m.fault == "sensor_failed" and not twin.lit and not twin.held
    m.fault_cleared()
    shots = iter([capture, fail])
    m.station.camera.capture = lambda: next(shots)()
    with pytest.raises(Stop) as stop:
        m.calibrate_camera()
    assert stop.value.kind == "fault" and m.fault == "sensor_failed" and len(twin.held) == 1
    m.fault_cleared()
    assert m.state == "IDLE" and len(twin.pockets[OUTPUT].stack) == 1 and m.station.why_not() == "not_taken"


def test_the_stations_offset_ends_the_cameras_calibration_when_it_moves_more_than_a_millimetre(cards_on_camera, tmp_path):
    """T-0325: `dx` and `dy` of position 7 (ICD-05 3.11), each against what it was when the camera was calibrated."""
    import station
    twin, m = with_camera(cards_on_camera, tmp_path, [5, 0, 1, 2, 3, 4])
    def store(dx, dy, pocket=station.POSITION):
        m._keep(calibration.C.Record(offsets={pocket: (dx, dy)}))
    store(1.7, -0.4)
    m.calibrate_camera()
    assert json.loads(m.db.execute("SELECT settings FROM service_station_cal").fetchone()[0])["station_dx_mm"] == 1.7
    for dx, dy, changed in ((1.7, -0.4, None), (0.8, 0.5, None), (2.6, -1.3, None), (0.6, -0.4, ["station_dx_mm"]),
                            (1.7, 0.7, ["station_dy_mm"]), (2.8, -1.5, ["station_dx_mm", "station_dy_mm"]), (1.7, -0.4, None)):
        store(dx, dy)
        assert m.station.status().get("changed") == changed and m.station.status()["calibrated"] == (changed is None)
        assert changed is None or refused(m, lambda: m.intake(A))
    store(-2.0, 2.0, A)                                            # another pocket's offset is none of the camera's business
    assert m.station.status()["calibrated"]


def test_calibrating_the_same_wall_again_moves_the_stations_offset_and_keeps_the_cameras_calibration(cards_on_camera, tmp_path):
    """Every full calibration writes the station's offset afresh, a few tenths off: without the millimetre each would end it."""
    twin, m = with_camera(cards_on_camera, tmp_path, [0, 1, 2, 3, 4])
    twin.params.touch_noise_mm = 0.05
    m.calibrate_wall()
    before = m._station_offset()
    m.calibrate_camera()
    m.calibrate_wall()
    assert m._station_offset() != before and before != (0.0, 0.0) and m.station.status()["calibrated"]


def test_the_station_calibration_is_icd06s_record_and_position():
    import station
    recog = station._recog()
    assert set(station.CAMERA_KEYS) | {station.LEVEL_KEY, *station.OFFSET_KEYS, "taken_at"} == set(recog.CALIBRATION_SETTINGS)
    assert station.POSITION == P.ENCLOSED_LAYOUT.station[0] and wall.level_of(station.POSITION) == 1
    assert station.RETAKE in Path(recog.__file__).read_text()


# ---- the cover loop (STATE_MACHINE.md section 12, T-0298) -----------------------------------------------------------

def open_at(twin, m, where, told, times=1):
    """The loop opens as the state machine enters `where` (a command already sent has finished, ICD-03 section 4)."""
    real_go, left = m._go, [times]
    def go(state, signal):
        real_go(state, signal)
        if state == where and left[0]:
            left[0] -= 1
            twin.open_cover()
            if told:
                m.cover_opened()
    m._go = go


def close(twin, m):
    twin.close_cover()
    return m.cover_closed()


def fell(twin):
    return [e for e in twin.events if e[0] in ("dropped", "dropped_by_restart") or "crash" in e[0]]


def storage_with_cards(m):
    return [p for (p,) in m.db.execute("SELECT DISTINCT k.pocket_id FROM pocket k JOIN placement USING (pocket_id) "
                                       "WHERE k.role = 'storage' ORDER BY k.pocket_id")]


def owed_touches(twin, m):
    """Watch the touches owed: `went`, the pockets visited for them, and `due`, the storage pockets that held cards then."""
    went, due, on = [], [], []
    real_go, goto = m._go, twin.goto_pocket
    def go(state, signal):
        real_go(state, signal)
        if signal == "cover_touches":
            on.append(1)
            due.extend(storage_with_cards(m))
        elif state != "WALL":
            on.clear()
    def visit(pocket):
        if on:
            went.append(pocket)
        return goto(pocket)
    m._go, twin.goto_pocket = go, visit
    return went, due


@pytest.mark.parametrize("told", [True, False])
@pytest.mark.parametrize("job", ["intake", "transfer", "beyond"])
@pytest.mark.parametrize("where", ["TO_SRC", "GRIP", "CARRY", "STATION", "TO_DST"])
def test_a_cover_opened_at_any_state_of_a_cycle_waits_in_cover_and_the_job_carries_on(where, job, told):
    """Before T-0298 every one of these ended in `FAULT`: `home_failed`, the refused `HOME` taken for a broken one, and
    for some the card released over the mouth it was held at. Now nothing is sent while the loop is open, a card on the
    cup stays on it, the person is asked to close the cover, and the cycle is finished from the journal."""
    if where == "STATION" and job != "intake":
        pytest.skip("a transfer does not pass the camera")
    twin, m, w, feed = by_column(4, ["a", "b", "c", "d"])
    m.intake(FAR), m.intake(FAR), m.intake(A)
    dst = FAR2 if job == "beyond" else B
    act = (lambda: m.intake(dst)) if job == "intake" else (lambda: m.transfer(FAR, dst))
    open_at(twin, m, where, told)
    with pytest.raises(Stop) as stop:
        act()
    assert stop.value.kind == "cover_open" and m.state == "COVER" and m.fault is None and m.cover_item["opened_at"], m.trace[-4:]
    held = len(twin.held)
    assert held == (where in ("CARRY", "STATION", "TO_DST")) and twin.pump == (where != "TO_SRC") and not fell(twin)
    assert m.covers()["closed"] is False
    log = sent_with(twin)
    for refused in (lambda: m.cover_answered("nothing_moved"), act):   # an answer, or another request, while it is open
        with pytest.raises(Stop) as stop:
            refused()
        assert stop.value.kind == "cover_open" and m.state == "COVER" and log == []
    close(twin, m)
    assert m.state == "COVER" and log == [] and len(twin.held) == held   # closing alone does not answer it
    went, due = owed_touches(twin, m)
    done = m.cover_answered("nothing_moved")
    assert m.state == "IDLE" and [s[1] for s in m.trace].count("cover_touched") == 1 and m.touched is None, m.trace[-6:]
    assert went == due and len(due) >= 2                          # one visit each, nearest the tower first
    if done is None:                                              # nothing was on the cup: the job asks for the card again
        assert where in ("TO_SRC", "GRIP")
        done = act()
    assert done["dst"] == dst and m._count(dst) == 1 and not fell(twin) and not twin.lost
    assert catalog.diff(twin, m.db) == {} and m.suspect == set() and m._inflight() is None and not twin.held


def test_a_cover_opened_again_and_again_in_one_cycle_is_never_counted_as_a_failure():
    """The refusal is not one of the RECOVER_TRIES errors in a row: a person may lift a cover as often as they like."""
    twin, m = filed(["a", "b"])
    open_at(twin, m, "TO_DST", True, times=pickplace.RECOVER_TRIES + 2)
    with pytest.raises(Stop):
        m.transfer(A, B)
    for _ in range(pickplace.RECOVER_TRIES + 1):
        close(twin, m)
        assert m.cover_answered("nothing_moved") is None
        assert m.state == "COVER" and m.cover_item and len(twin.held) == 1 and not fell(twin)
    close(twin, m)
    assert m.cover_answered("nothing_moved")["dst"] == B and m.state == "IDLE" and catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("told", [True, False])
def test_a_cover_opened_between_two_cycles_of_a_job_pauses_it_and_the_job_run_again_finishes(told):
    """Told, the job pauses as the loop opens; not told, the next cycle's read finds it. The retrieve is asked for again
    after the answer, as after any prompt, and ends with exactly the wanted card on the tray."""
    twin, m = filed(["a", "b", "c", "d"])
    real, n = m.transfer, []
    def transfer(*args, **kwargs):
        if len(n) == 1:
            twin.open_cover()
            if told:
                m.cover_opened()
        n.append(args)
        return real(*args, **kwargs)
    m.transfer = transfer
    with pytest.raises(Stop) as stop:
        m.retrieve(card(m, "b"))
    assert stop.value.kind == "cover_open" and ("IDLE", "cover_opened_in_job", "COVER") == m.trace[-1] and m._inflight() is None
    close(twin, m)
    assert m.cover_answered("cards_touched") is None and m.state == "IDLE"
    m.retrieve(card(m, "b"))
    assert twin.printings() == {A: ["a", "c", "d"], OUTPUT: ["b"]} and catalog.diff(twin, m.db) == {} and m.suspect == set()


def test_a_job_of_many_calls_is_one_job_to_the_cover_loop():
    """The job runner files a pile with one `intake` a card inside `job()`: an opening between two of them is unasked."""
    twin, m = setup(["a", "b", "c"])
    with m.job():
        m.intake(A)
        m.tray_opened(OUTPUT)
        twin.open_cover()
        m.cover_opened()
        assert m.trace[-1] == ("TRAY_OPEN", "cover_opened_in_job", "COVER") and m.cover_item
        m.tray_closed(OUTPUT)
        close(twin, m)
        m.cover_answered("nothing_moved")
        m.intake(A), m.intake(A)
    assert m.state == "IDLE" and twin.count() == 3 and catalog.diff(twin, m.db) == {}


def test_the_touches_after_a_cover_find_a_card_taken_added_or_left_in_a_mouth():
    """What a hand did while the cover was off: a card taken from one pocket, one added to another, one left across a
    third's mouth. The first two read wrong twice (`height_mismatch`), the third is a `jam`; a pocket nobody touched stays
    trusted, and one already doubted is not visited."""
    twin, m = setup(list("abcdefgh"))
    p = [19, 20, 21, 22, 15]
    for pocket in p + p[:3]:
        m.intake(pocket)
    m._mark(p[4], "user")
    open_at(twin, m, "CARRY", True)
    with pytest.raises(Stop):
        m.transfer(p[3], 23)
    twin.pockets[p[0]].stack.pop()
    twin.pockets[p[1]].stack.append(twin.pockets[p[0]].stack.pop())
    twin.pockets[p[2]].lodged.append(twin.pockets[p[2]].stack.pop())
    close(twin, m)
    went, _ = owed_touches(twin, m)
    done = m.cover_answered("cards_touched")
    assert done["dst"] == 23 and m.state == "IDLE" and went == [p[0], p[1], p[2], 23]
    why = dict(m.db.execute("SELECT pocket_id, cause FROM pocket_state WHERE state = 'suspect'"))
    assert why == {p[0]: "height_mismatch", p[1]: "height_mismatch", p[2]: "jam", p[4]: "user"}


@pytest.mark.parametrize("journal", [False, True])
def test_the_service_started_with_a_cover_off_waits_for_it_and_sends_nothing(journal):
    twin, m = filed(["a", "b"])
    if journal:
        cut_at(m, twin, "carrying", "corridor")
        with pytest.raises(PowerCut):
            m.transfer(A, B)
    twin.open_cover()
    log = sent_with(twin)
    m2 = Machine(twin, m.db)
    assert m2.trace == [("BOOT", "cover_open_at_start", "BOOT")] and log == [] and m2.covers() == {"closed": False, "opened_at": None}
    with pytest.raises(Stop):
        m2.intake(A)
    m2.cover_opened()                                             # the edge arriving late changes nothing
    assert m2.state == "BOOT" and log == []
    close(twin, m2)
    assert m2.state == ("LOOSE" if journal else "IDLE") and m2.wall_known and m2.touched is None
    assert catalog.diff(twin, m2.db) == {}


def test_a_service_restart_in_cover_with_the_card_held_finishes_the_move_and_owes_no_touches():
    """Only the service restarts: the firmware still holds the card. `COVER` is not kept; the loop is read again."""
    twin, m = filed(["a", "b"])
    open_at(twin, m, "CARRY", True)
    with pytest.raises(Stop):
        m.transfer(A, B)
    m2 = Machine(twin, m.db)
    assert m2.state == "BOOT" and len(twin.held) == 1
    close(twin, m2)
    assert m2.state == "IDLE" and twin.printings() == {A: ["a"], B: ["b"]} and catalog.diff(twin, m2.db) == {}
    assert not any(s[1] == "cover_touches" for s in m2.trace)


def test_a_loop_a_stopped_firmware_reports_is_not_believed():
    """A firmware that has shut down answers with the button as it was. Believed, a service started then would wait for a
    cover that is already on. It restarts the firmware first (nothing moves) and lets `HOME` say whether one is off."""
    twin, m = setup(["a"])
    twin.shutdown()
    twin.open_cover()
    assert m.covers()["closed"] is None
    m2 = Machine(twin, m.db)
    assert twin.state == "ready" and m2.trace == [("BOOT", "cover_open_at_start", "BOOT")]
    close(twin, m2)
    assert m2.state == "IDLE" and m2.wall_known


def test_a_loop_that_cannot_be_read_at_start_is_link_lost_and_refuses_no_answer():
    twin, m = filed(["a", "b"])
    f = Fails(m)
    f.fail("cover_open", TimeoutError("no answer"))
    assert m.covers() == {"closed": None, "opened_at": None}
    m.state = "BOOT"
    m._begin()
    assert m.trace[-1] == ("BOOT", "link_lost", "FAULT") and m.fault == "link_lost"
    m.fault_cleared()                                             # the answer is taken; recovery finds the link still down
    assert m.trace[-1] == ("RECOVER", "link_lost", "FAULT")
    f.clear()
    m.fault_cleared()
    assert m.state == "IDLE" and m.wall_known
    f.fail("cover_open", asyncio.CancelledError())
    with pytest.raises(asyncio.CancelledError):
        m.covers()
    with pytest.raises(asyncio.CancelledError):
        m.calibrate_wall()
    assert m.state == "IDLE"                                      # nothing had been sent


def test_a_cover_opened_in_a_recovery_no_job_runs_waits_for_the_loop_alone():
    """`fault_cleared` finishes a move with nobody's job running: no item and no touches; the loop closing is enough."""
    twin, m = held_in_fault()[:2]
    open_at(twin, m, "CARRY", False)
    assert m.fault_cleared() is None
    assert m.trace[-1] == ("RECOVER", "cover_open", "COVER") and m.cover_item is None and len(twin.held) == 1
    with pytest.raises(Stop):
        m.cover_answered("nothing_moved")
    close(twin, m)
    assert m.state == "IDLE" and not twin.held and catalog.diff(twin, m.db) == {}
    assert ("COVER", "cover_closed_answered", "RECOVER") in m.trace and not any(s[1] == "cover_touches" for s in m.trace)


def test_a_cover_opened_and_closed_in_a_recovery_no_job_runs_homes_and_goes_on():
    """The loop is closed again by the time recovery's next command is refused: nothing would ever close it a second
    time, so there is nothing to wait for."""
    twin, m = held_in_fault()[:2]
    real_go = m._go
    def go(state, signal):
        real_go(state, signal)
        if state == "TO_DST":
            m._go = real_go
            twin.open_cover(), m.cover_opened(), twin.close_cover(), m.cover_closed()
    m._go = go
    m.fault_cleared()
    assert m.state == "IDLE" and not twin.held and not fell(twin) and catalog.diff(twin, m.db) == {}
    assert not any("COVER" in s for s in m.trace)


def test_a_cover_lifted_because_a_prompt_asked_costs_no_touches_and_the_answer_waits_for_it():
    twin, m = filed(["a", "b", "c"])
    twin.force_next("jam")
    with pytest.raises(Stop):
        m.transfer(A, B)
    twin.open_cover(), m.cover_opened()
    assert m.trace[-1] == ("JAMMED", "cover_opened_asked", "JAMMED")
    twin.clear_jam(B, "top")
    with pytest.raises(Stop) as stop:
        m.jam_cleared("top")
    assert stop.value.kind == "cover_open" and m.state == "JAMMED" and m._inflight()
    close(twin, m)
    m.jam_cleared("top")
    assert m.state == "IDLE" and m.suspect == set() and catalog.diff(twin, m.db) == {}

    shutdown_at(m, twin, "carrying")
    with pytest.raises(Stop):
        m.transfer(A, B)
    assert m.state == "LOOSE"
    twin.open_cover(), m.cover_opened()
    assert m.trace[-1] == ("LOOSE", "cover_opened_asked", "LOOSE")
    with pytest.raises(Stop) as stop:
        m.loose_resolved()
    assert stop.value.kind == "cover_open" and m.state == "LOOSE" and m._inflight()
    m._need_cover_closed = lambda: None                           # lifted again between the read and the `HOME`
    with pytest.raises(Stop) as stop:
        m.loose_resolved()
    assert stop.value.kind == "cover_open" and m.state == "LOOSE" and m._inflight()
    del m._need_cover_closed
    close(twin, m)
    m.loose_resolved()
    assert m.state == "IDLE" and m._inflight() is None and not any(s[1] == "cover_touches" for s in m.trace)


@pytest.mark.parametrize("cause", ["link_lost", "cancelled"])
def test_a_fault_is_not_cleared_with_a_cover_off(cause):
    """`fault_cleared` is refused until the loop closes, except after `cancelled`, where nobody was sent to the machine: that
    answer is taken and recovery waits for the loop by itself."""
    twin, m = held_in_fault()[:2]
    m.fault = cause
    twin.open_cover(), m.cover_opened()
    assert m.trace[-1] == ("FAULT", "cover_opened_asked", "FAULT")
    if cause == "cancelled":
        assert m.fault_cleared() is None and m.state == "COVER" and m.cover_item is None
        close(twin, m)
    else:
        with pytest.raises(Stop) as stop:
            m.fault_cleared()
        assert stop.value.kind == "cover_open" and m.state == "FAULT" and m.fault == cause
        close(twin, m)
        m.fault_cleared()
    assert m.state == "IDLE" and not twin.held and not fell(twin) and catalog.diff(twin, m.db) == {}


def test_a_cover_opened_between_jobs_costs_a_count_and_refuses_every_job_until_it_closes():
    twin, m = filed(["a", "b"])
    twin.open_cover(), m.cover_opened()
    assert m.trace[-1] == ("IDLE", "cover_opened", "IDLE") and m.covers()["closed"] is False and m.covers()["opened_at"]
    log = sent_with(twin)
    jobs = [lambda: m.transfer(A, B), lambda: m.intake(A), lambda: m.reverify(A), lambda: m.retrieve(m._top(A) - 1),
            lambda: m.check_columns(), lambda: m.calibrate_wall(), lambda: m.add_column()]
    for job in jobs:
        with pytest.raises(Stop) as stop:
            job()
        assert stop.value.kind == "cover_open" and m.state == "IDLE" and log == []
    assert ("IDLE", "refused_cover", "IDLE") in m.trace
    assert close(twin, m)["event"] == "same" and m.wall_known and m.covers() == {"closed": True, "opened_at": None}
    m.tray_opened(OUTPUT)
    twin.open_cover(), m.cover_opened()
    assert m.trace[-1] == ("TRAY_OPEN", "cover_opened", "TRAY_OPEN")
    close(twin, m)
    m.tray_closed(OUTPUT)
    m.transfer(A, B)                                              # counts first: the loop closed with a tray out
    assert catalog.diff(twin, m.db) == {} and not any(s[1] == "cover_touches" for s in m.trace)


@pytest.mark.parametrize("job", [False, True])
def test_a_cover_opened_during_the_count_waits_and_counts_again(job):
    """`MEASURE_WALL` is the one command that reads the loop while it runs (ICD-03 section 1): the search stops where it
    is. That is a cover off, not a wall that cannot be counted (`wall_count`)."""
    twin, m, w, feed = by_column(3, ["a", "b"])
    m.intake(FAR)
    twin.firmware_restart()
    twin.open_cover(during="measure_wall")
    if job:
        with pytest.raises(Stop) as stop:
            m.transfer(FAR, FAR2)
        assert stop.value.kind == "cover_open"
    else:
        assert m.count_wall() is None
    assert m.trace[-2:] == [("WALL", "motion_error", "RECOVER"), ("RECOVER", "cover_open", "COVER")] and bool(m.cover_item) == job
    close(twin, m)
    if job:
        m.cover_answered("nothing_moved")
    assert m.state == "IDLE" and m.wall_known and twin.wall_columns == 3 and m.fault is None
    m.transfer(FAR, FAR2)
    assert catalog.diff(twin, m.db) == {} and m.suspect == set()


def test_a_cover_off_for_a_moment_between_the_home_and_the_count_is_not_a_wall_that_cannot_be_counted():
    """`MEASURE_WALL` is refused `E_NOT_HOMED`: the head's place is lost, the wall is not. `HOME`, and the next cycle counts."""
    twin, m = filed(["a", "b"])
    twin.firmware_restart()
    home = twin.home
    def then_lifted():
        twin.home = home
        home(), twin.open_cover(), twin.close_cover()
    twin.home = then_lifted
    assert m.count_wall() is None and m.fault is None
    assert m.trace[-2:] == [("WALL", "motion_error", "RECOVER"), ("RECOVER", "nothing_in_flight", "IDLE")]
    m.transfer(A, B)
    assert m.wall_known and catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("command", ["home", "cal_touch"])
def test_a_cover_opened_during_a_calibration_waits_and_the_calibration_is_asked_for_again(command):
    twin, m, w, feed = by_column(2)
    m.must_home = True
    real = getattr(twin, command)
    def opened(*args, **kwargs):
        setattr(twin, command, real)
        twin.open_cover()
        return real(*args, **kwargs)
    setattr(twin, command, opened)
    assert m.calibrate_wall() is None and m.state == "COVER" and m.cover_item
    close(twin, m)
    m.cover_answered("nothing_moved")
    assert m.state == "IDLE" and m.calibrate_wall() is not None


def test_a_check_after_an_idle_restart_with_the_cover_lifted_under_its_home_waits():
    twin, m, w, feed = by_column(3)
    twin.firmware_restart()
    real = twin.home
    def home():
        twin.home = real
        twin.open_cover()
        return real()
    twin.home = home
    m.check_columns()
    assert m.state == "COVER"
    close(twin, m)
    m.cover_answered("nothing_moved")
    assert m.state == "IDLE" and m.check_columns() == []


def test_a_cover_opened_again_as_it_closes_waits_again():
    """`cover_closed` counts; the loop opens again before its `HOME`. Then a new column's check meets the same."""
    twin, m, w, feed = by_column(2)
    m.cover_opened()                                              # the edges only: the loop reads open when `HOME` is sent
    twin.open_cover()
    assert m.cover_closed() is None and m.trace[-1] == ("RECOVER", "cover_open", "COVER") and m.cover_item is None
    close(twin, m)
    assert m.state == "IDLE" and m.wall_known
    m.add_column(), m.cover_opened()
    twin.add_column()
    m._count_wall_real, m._count_wall = m._count_wall, lambda job_id=None: (m._count_wall_real(job_id), twin.open_cover())
    m.cover_closed()                                              # counted, and lifted again before the check starts
    assert m.state == "IDLE" and wall.states(m.db)[2] == "uncalibrated"
    m._count_wall = m._count_wall_real
    close(twin, m)
    assert m.state == "IDLE" and wall.states(m.db)[2] == "ready"


@pytest.mark.parametrize("where", ["COVER", "BOOT"])
def test_stop_now_while_waiting_for_a_cover_is_fault_stopped(where):
    twin, m = filed(["a", "b"])
    open_at(twin, m, "CARRY", True)
    with pytest.raises(Stop):
        m.transfer(A, B)
    if where == "BOOT":
        m = Machine(twin, m.db)
    m.stop()
    assert m.trace[-1] == (where, "stopped", "FAULT") and m.cover_item is None and not twin.held
    close(twin, m)
    assert m.state == "FAULT"                                     # the loop closing restarts nothing
    m.fault_cleared()
    settle(twin, m)
    assert m.state == "IDLE" and m.wall_known


def test_a_cover_opened_under_a_job_s_last_command_owes_the_touches_and_asks_nothing():
    """The loop opens as the last card is let go: no command is left to refuse and no cycle to pause. The touches come
    before the next cycle, whichever job asks for it."""
    twin, m = filed(["a", "b", "c"])
    lift, n = twin.lift, []
    def last():
        lift()
        n.append(1)
        if len(n) == 2:
            twin.open_cover(), m.cover_opened()
    twin.lift = last
    m.transfer(A, B)
    assert m.state == "IDLE" and m.touched == set() and not m.cover_event
    twin.lift = lift
    close(twin, m)
    m.transfer(A, B)
    assert ("IDLE", "cover_touches", "WALL") in m.trace and m.touched is None and catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("fails", ["refused", "home", "count", "cover"])
def test_touches_cut_short_stay_owed_and_are_finished_before_the_next_cycle(fails):
    twin, m, w, feed = by_column(3, ["a", "b", "c", "d"])
    m.intake(A), m.intake(B), m.intake(C), m.intake(FAR)
    m._owe_touches()
    if fails == "home":
        m.must_home = True
        twin.fail_next("home", HOME_NO_TRIGGER)
        twin.firmware_restart()
    elif fails == "count":
        twin.firmware_restart()
        twin.wall_closed = False
    else:
        real, n = twin.goto_pocket, []
        def goto(pocket):
            n.append(pocket)
            if len(n) == 2:
                twin.goto_pocket = real
                if fails == "cover":
                    twin.open_cover()
                else:
                    raise MotionError("E_NOT_AT_POCKET")
            return real(pocket)
        twin.goto_pocket = goto
    with m.job():
        m._cover_touches()
    state = {"refused": "IDLE", "home": "FAULT", "count": "FAULT", "cover": "COVER"}[fails]
    assert m.state == state and m.touched == ({A} if fails == "refused" else set())
    twin.wall_closed = True
    if fails == "cover":
        close(twin, m)
        m.cover_answered("nothing_moved")
    elif state == "FAULT":
        m.fault_cleared()
    log = sent_with(twin)
    m.transfer(A, B)
    visits = [p for c, p in log if c == "goto_pocket"]
    assert visits == {"refused": [B, C, FAR], "cover": []}.get(fails, [A, B, C, FAR]) + [A, B] and m.touched is None
    assert m.state == "IDLE" and catalog.diff(twin, m.db) == {} and m.suspect == set()


def test_a_next_cycle_whose_owed_touches_fail_does_not_start():
    twin, m = filed(["a", "b"])
    m._owe_touches()
    twin.fail_next("goto_pocket", LOST_COMMS)
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)
    assert stop.value.kind == "fault" and m.fault == "shutdown" and m._inflight() is None


def test_a_card_set_down_for_the_count_stays_on_scratch_when_the_touches_doubt_where_it_was_going():
    twin, m, w, feed = by_column(4, ["a", "b", "c"])
    m.intake(FAR), m.intake(FAR), m.intake(FAR2)
    open_at(twin, m, "CARRY", True)
    with pytest.raises(Stop):
        m.transfer(FAR, FAR2)
    taken = twin.pockets[FAR2].stack.pop()                        # by the person at the open cover
    close(twin, m)
    with pytest.raises(Stop) as stop:
        m.cover_answered("cards_touched")
    assert (stop.value.kind, stop.value.pocket) == ("suspect", FAR2) and m.state == "IDLE" and m.suspect == {FAR2}
    assert twin.printings()[S2] == ["b"] and m._count(S2) == 1 and taken.printing == "c"
    assert m._inflight() is None and m.touched is None


@pytest.mark.parametrize("seed", range(12))
def test_covers_lifted_at_random_drop_nothing_and_lose_nothing(seed):
    """The loop opens at random commands of random jobs, told or not, closed at once or left open; nobody moves a card. After
    every answer the catalog is the machine, nothing has fallen, no pocket is doubted, and no `FAULT` was ever seen.

    Right after the touch that sets a card down too: `RELEASE` still works with a cover off, and lays the card on the pile
    the head rests on (the twin since T-0314)."""
    rng = random.Random(seed)
    twin, m, w, feed = by_column(4, [f"c{i}" for i in range(12)])
    pockets = [A, B, FAR, FAR2, LOW, 43]
    for i in range(12):
        m.intake(pockets[i % 6])
    opened = []
    for name in ("home", "goto_pocket", "goto_station", "touch", "lift", "grip", "release", "measure_wall"):
        real = getattr(twin, name)
        def call(*args, _real=real, _name=name, **kwargs):
            out = _real(*args, **kwargs)
            if not twin.cover_open and rng.random() < 0.04:
                told, stays = rng.random() < 0.7, rng.random() < 0.6
                opened.append((told, stays))
                twin.open_cover()
                if told:
                    m.cover_opened()
                if not stays:
                    twin.close_cover()
                    if told:
                        m.must_home = True                        # the event's own work waits until this call returns
            return out
        setattr(twin, name, call)
    for _ in range(40):
        if not any(m._count(p) for p in pockets):                 # every card has been retrieved
            break
        src = rng.choice([p for p in pockets if m._count(p)])
        try:
            if rng.random() < 0.2:
                m.retrieve(rng.choice(m._cards(src)))
            else:
                m.transfer(src, rng.choice([p for p in pockets if p != src]))
        except Stop as stop:
            assert stop.kind in ("cover_open", "fault", "empty", "busy"), stop
        for _ in range(200):
            if m.state == "IDLE" and not twin.cover_open:
                break
            twin.close_cover()
            m.cover_closed()
            if m.state == "COVER" and m.cover_item:
                try:
                    m.cover_answered("nothing_moved")
                except Stop as stop:
                    assert stop.kind in ("cover_open", "fault"), stop   # `fault`: refused on the way on from scratch
        assert m.state == "IDLE" and catalog.diff(twin, m.db) == {} and m._inflight() is None and not twin.held, m.trace[-8:]
        assert not fell(twin) and not twin.lost and m.suspect == set() and not any(s[2] == "FAULT" for s in m.trace)
    assert len(opened) >= 5


# ---- the retrieved tray after a person had it (ICD-04 2b, ICD-05 3.5; STATE_MACHINE.md section 8; T-0342) -------------

def delivered(names, **kwargs):
    """Cards filed in `A` and then all delivered to the retrieved tray, the last of `names` first."""
    twin, m = filed(list(names), **kwargs)
    for _ in names:
        m.transfer(A, OUTPUT, "deliver", job_id="J1")
    return twin, m


def person_at_tray(twin, m, take=0, put=()):
    """Pull the retrieved tray, take cards off the top, put some on, push it in."""
    twin.pull_tray(OUTPUT)
    m.tray_opened(OUTPUT)
    taken = [twin.pockets[OUTPUT].stack.pop() for _ in range(take)]
    twin.pockets[OUTPUT].stack.extend(put)
    assert twin.push_tray(OUTPUT)
    m.tray_closed(OUTPUT)
    return taken


def checked_out(m):
    return {p for p, in m.db.execute("SELECT i.scryfall_id FROM checkout c JOIN card_identity i USING (card_id)")}


def owed(m):
    return m.db.execute("SELECT COUNT(*) FROM service_tray_look").fetchone()[0]


def moves_logged(m):
    return m.db.execute("SELECT COUNT(*) FROM move_log").fetchone()[0]


def test_an_emptied_retrieved_tray_lets_the_camera_be_calibrated(cards_on_camera, tmp_path):
    """T-0324's observation: a retrieval, an emptied tray, and "Calibrate the camera" was still refused `tray_not_empty`."""
    ids = cards_on_camera[0]
    twin, m = with_camera(cards_on_camera, tmp_path, [0, 1, 2, 3, 4, 5, 0, 1, 2, 3, 4])
    m.calibrate_camera()
    empty_the_retrieved_tray(twin, m)
    m.intake(A)
    m.retrieve(card(m, ids[5]))
    person_at_tray(twin, m, take=1)
    assert m.calibrate_camera()["calibrated"]                     # `Stop("tray_not_empty")` before T-0342
    assert checked_out(m) == {ids[5]} and m._count(OUTPUT) == 0


@pytest.mark.parametrize("n", (1, 2, 3, 12))
def test_an_emptied_retrieved_tray_checks_every_delivered_card_out(n):
    names = [f"c{i}" for i in range(n)]
    twin, m = delivered(names)
    burn = m.db.execute("INSERT INTO deck (name) VALUES ('Burn')").lastrowid
    m.deck_of = lambda job_id, card_id: burn if job_id == "J1" else None
    m.db.commit()
    log = record(twin, ["goto_pocket", "grip"])
    person_at_tray(twin, m, take=n)
    assert log == [("goto_pocket", OUTPUT)] + [("grip",)] * 3     # three tries to pick from it, none of them a card
    assert checked_out(m) == set(names) and m._count(OUTPUT) == 0 and owed(m) == 0 and m.tray_item is None
    rows = m.db.execute("SELECT DISTINCT kind, from_pocket, to_pocket, reason, job_id, deck_id FROM move_log WHERE kind = 'checkout'").fetchall()
    assert rows == [("checkout", OUTPUT, None, "taken", "J1", 1)]
    assert m.state == "IDLE" and m._inflight() is None and m.suspect == set() and catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("n", (1, 2, 3, 12))
def test_a_retrieved_tray_put_back_untouched_changes_nothing(n):
    twin, m = delivered([f"c{i}" for i in range(n)])
    before, stack = moves_logged(m), twin.printings()[OUTPUT]
    person_at_tray(twin, m)
    assert moves_logged(m) == before and twin.printings()[OUTPUT] == stack and catalog.diff(twin, m.db) == {}
    assert m.state == "IDLE" and m._inflight() is None and owed(m) == 0 and m.tray_item is None and m.suspect == set()
    m.transfer(OUTPUT, B)                                         # and the tray is in use again
    assert m.suspect == set() and catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("n, take", ((2, 1), (3, 1), (5, 1), (5, 3), (5, 4)))
def test_a_partly_emptied_retrieved_tray_asks_and_took_all_checks_out_only_once_it_is_empty(n, take):
    twin, m = delivered([f"c{i}" for i in range(n)])
    before = moves_logged(m)
    person_at_tray(twin, m, take=take)
    assert m.tray_item["cards_estimate"] == n - take and m.tray_item["job_id"] == "J1" and moves_logged(m) == before
    for job in (lambda: m.transfer(OUTPUT, B), lambda: m.transfer(OUTPUT, A)):
        with pytest.raises(Stop) as stop:
            job()
        assert (stop.value.kind, m.state) == ("tray_unsettled", "IDLE")
    since = m.tray_item["opened_at"]
    assert m.tray_answered("took_all") is False                   # not so: some are still there
    assert m.tray_item["opened_at"] == since and moves_logged(m) == before
    twin.pockets[OUTPUT].stack.clear()                            # taken with the tray's opening seen by nobody
    assert m.tray_answered("took_all") is True
    assert len(checked_out(m)) == n and m.tray_item is None and catalog.diff(twin, m.db) == {} and m.suspect == set()
    with pytest.raises(Stop) as stop:
        m.tray_answered("took_all")                               # nothing is asked any more
    assert stop.value.kind == "busy"


def test_put_back_leaves_every_card_delivered():
    twin, m = delivered(["a", "b", "c"])
    before = moves_logged(m)
    twin.pull_tray(OUTPUT)
    m.tray_opened(OUTPUT)
    top = twin.pockets[OUTPUT].stack.pop()
    twin.push_tray(OUTPUT)
    m.tray_closed(OUTPUT)
    assert m.tray_item
    twin.pockets[OUTPUT].stack.append(top)
    log = record(twin, ["goto_pocket", "touch"])
    assert m.tray_answered("put_back") is True and log == []      # nothing moves
    assert moves_logged(m) == before and owed(m) == 0 and m.tray_item is None and catalog.diff(twin, m.db) == {}
    with pytest.raises(ValueError):
        m.tray_answered("some")


@pytest.mark.parametrize("rest", ("taken", "back", "nothing"))
def test_opening_the_tray_again_answers_the_question_by_itself(rest):
    """The person goes back for the rest, or puts the card back, without touching the app: the pile is compared with what
    was delivered, not with what the first look found."""
    twin, m = delivered(["a", "b", "c", "d"])
    card_taken = person_at_tray(twin, m, take=1)
    assert m.tray_item
    if rest == "taken":
        person_at_tray(twin, m, take=3)
        assert checked_out(m) == {"a", "b", "c", "d"}
    elif rest == "back":
        person_at_tray(twin, m, put=card_taken)
        assert checked_out(m) == set()
    else:
        person_at_tray(twin, m)                                   # one is still missing: asked again
        assert m.tray_item and owed(m) == 1 and checked_out(m) == set()
        return
    assert m.tray_item is None and owed(m) == 0 and catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("dz", (-0.45, -0.3, 0.0, 0.3, 0.45))
@pytest.mark.parametrize("n", (1, 2, 4))
def test_a_tray_that_sits_higher_or_lower_never_checks_out_a_card_that_is_there(n, dz):
    """TH-Y3: a seating moves the floor by more than a card. The height alone would read a low tray with a card on it as
    empty, and an empty high one as holding a card; the cup tells them apart."""
    names = [f"c{i}" for i in range(n)]
    for take in range(n + 1):
        twin, m = delivered(names)
        reseat(twin, m, OUTPUT, dz, take)
        if take == n:
            assert checked_out(m) == set(names) and m.tray_item is None and catalog.diff(twin, m.db) == {}
            continue
        assert checked_out(m) == set() and m._count(OUTPUT) == n and len(twin.pockets[OUTPUT].stack) == n - take
        if take == 0:                                             # asked only when it reads lower than it was
            assert (m.tray_item is None) == (dz >= 0 or n == 1)
        elif dz <= 0:
            assert m.tray_item is not None
        elif m.tray_item is None:                                 # the limit: a card taken and a tray a card higher
            assert take == 1


def test_a_missed_grip_does_not_make_a_tray_empty():
    twin, m = delivered(["a"])
    twin.force_next("missed"), twin.force_next("missed")
    person_at_tray(twin, m)
    assert checked_out(m) == set() and m.tray_item is None and catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("n", (1, 3))
def test_a_power_cut_while_checking_out_leaves_all_the_cards_out_or_none(n, tmp_path):
    """The database's files as they lie on the disk at each step are what a power cut leaves. The next start looks again."""
    import shutil
    import sqlite3
    names = [f"c{i}" for i in range(n)]
    twin, m0 = delivered(names)
    twin.pull_tray(OUTPUT)
    twin.pockets[OUTPUT].stack.clear()
    twin.push_tray(OUTPUT)
    disk = sqlite3.connect(tmp_path / "catalog.db")
    m0.db.backup(disk)
    disk.execute("PRAGMA journal_mode = WAL")
    m = Machine(twin, disk)
    copies = []
    def copy(name=None):
        if name not in ("checking_out", None):
            return
        to = tmp_path / f"cut{len(copies)}"
        to.mkdir()
        for f in tmp_path.glob("catalog.db*"):
            shutil.copy(f, to)
        copies.append(to)
    m.hook = copy
    m.look_at_tray()                                              # start-up owed it: the tray may have been out meanwhile
    copy()
    assert len(copies) == n + 1
    for i, folder in enumerate(copies):
        db = sqlite3.connect(folder / "catalog.db")
        assert db.execute("SELECT COUNT(*) FROM checkout").fetchone()[0] == (n if i == n else 0)
        again = Machine(twin, db)
        again.look_at_tray()
        assert checked_out(again) == set(names) and catalog.diff(twin, again.db) == {} and again.state == "IDLE"
        assert db.execute("SELECT COUNT(*) FROM move_log WHERE kind = 'checkout'").fetchone()[0] == n


@pytest.mark.parametrize("point", ("felt", "over_dst", "at_dst_down", "released"))
@pytest.mark.parametrize("cut", ("power", "service", "error"))
def test_a_look_cut_short_with_the_card_on_the_cup_puts_it_back(point, cut):
    twin, m = delivered(["a"])
    twin.pull_tray(OUTPUT)
    m.tray_opened(OUTPUT)
    twin.push_tray(OUTPUT)
    def hook(name):
        if name == point:
            m.hook = lambda name: None
            if cut == "power":
                cut_power(twin, "own")
            if cut == "error":
                raise MotionError("E_NOT_AT_POCKET")
            raise PowerCut
    m.hook = hook
    if cut == "error":
        m.tray_closed(OUTPUT)
    else:
        with pytest.raises(PowerCut):
            m.tray_closed(OUTPUT)
        m = Machine(twin, m.db)
        if m.state == "JAMMED":                                   # it fell from above the pocket into its mouth
            assert cut == "power" and m.suspect == {OUTPUT}
            twin.clear_jam(OUTPUT, "top")
            m.jam_cleared("top")
        m.look_at_tray()
    assert m.suspect == set()
    assert m.state == "IDLE" and not twin.held and m._inflight() is None, m.trace[-6:]
    assert checked_out(m) == set() and twin.printings() == {OUTPUT: ["a"]} and catalog.diff(twin, m.db) == {}
    assert (m.tray_item is not None) == (cut == "error")          # a look an error stopped is not believed: a person is asked
    if m.tray_item:
        assert m.tray_answered("took_all") is True and checked_out(m) == set()    # looked again: as it was


def test_a_card_felt_on_the_tray_that_falls_away_or_is_taken_from_the_mouth_is_a_persons():
    """The look's card falls beside the wall (`LOOSE`), or stands in the tray's mouth and the person takes it: either way
    it is in the person's hand, the tray is empty at the next look, and the card is out."""
    for where, prompt in (("corridor", "LOOSE"), ("own", "JAMMED")):
        twin, m = delivered(["a"])
        twin.pull_tray(OUTPUT)
        m.tray_opened(OUTPUT)
        twin.push_tray(OUTPUT)
        cut_at(m, twin, "felt", where)
        with pytest.raises(PowerCut):
            m.tray_closed(OUTPUT)
        m = Machine(twin, m.db)
        assert m.state == prompt and checked_out(m) == set() and owed(m) == 1
        if prompt == "LOOSE":
            m.loose_resolved()
        else:
            twin.clear_jam(OUTPUT, "out")
            m.jam_cleared("out")
        m.look_at_tray()
        assert m.state == "IDLE" and checked_out(m) == {"a"} and m.suspect == set() and catalog.diff(twin, m.db) == {}


def test_a_checked_out_card_fed_in_again_is_matched_to_its_checkout():
    twin, m = delivered(["a", "b"])
    a, b = card(m, "a"), card(m, "b")
    person_at_tray(twin, m, take=2)
    assert checked_out(m) == {"a", "b"}
    twin.load(INPUT, ["a"])
    m.tray_opened(INPUT), m.tray_closed(INPUT)
    assert m.intake(B)["card_id"] == a and checked_out(m) == {"b"} and catalog.diff(twin, m.db) == {}
    assert m.db.execute("SELECT reason FROM move_log ORDER BY seq DESC LIMIT 1").fetchone() == ("return",)
    assert m.db.execute("SELECT COUNT(*) FROM card").fetchone()[0] == 2 and b != a


@pytest.mark.parametrize("seen_by", ("job", "watch"))
def test_a_tray_emptied_in_the_middle_of_a_retrieval_still_gets_its_scratch_cards_home(seen_by):
    """The wanted card is delivered and taken while the cards above it wait in scratch."""
    twin, m = filed(["a", "b", "c", "d"])
    real, n = m.transfer, []
    def transfer(*args, **kwargs):
        out = real(*args, **kwargs)
        n.append(1)
        if len(n) == 3:                                           # dig, dig, deliver
            twin.pull_tray(OUTPUT)
            twin.pockets[OUTPUT].stack.clear()
            if seen_by == "job":                                  # out and in between two cycles: only the events say so
                m.tray_opened(OUTPUT)
                twin.push_tray(OUTPUT)
                m.tray_closed(OUTPUT)
        return out
    m.transfer = transfer
    want = card(m, "b")
    if seen_by == "job":
        assert m.retrieve(want) == 5
    else:
        with pytest.raises(Stop) as stop:
            m.retrieve(want)
        assert stop.value.kind == "tray_open"
        twin.push_tray(OUTPUT)
        m.tray_closed(OUTPUT)
        assert checked_out(m) == {"b"} and m._count(S2) == 2
        assert m.retrieve(want) == 2                              # run again: only the restores are left
    assert checked_out(m) == {"b"} and twin.printings() == {A: ["a", "c", "d"]} and catalog.diff(twin, m.db) == {}
    with pytest.raises(Stop) as stop:
        m.retrieve(want)
    assert stop.value.kind == "empty"


def test_a_retrieval_is_refused_before_its_first_dig_while_the_tray_is_asked_about():
    twin, m = filed(["a", "b", "c", "d", "e"])
    m.transfer(A, OUTPUT), m.transfer(A, OUTPUT)
    twin.pull_tray(OUTPUT)
    m.tray_opened(OUTPUT)
    twin.pockets[OUTPUT].stack.pop()
    twin.push_tray(OUTPUT)                                        # no event: the job reads the switch itself
    before = moves_logged(m)
    with pytest.raises(Stop) as stop:
        m.retrieve(card(m, "a"))
    assert stop.value.kind == "tray_unsettled" and moves_logged(m) == before and m.state == "IDLE"
    m.transfer(A, B)                                              # what does not touch the tray goes on
    assert m.tray_answered("put_back")


def test_a_look_waits_for_the_covers_and_comes_after_them():
    twin, m = delivered(["a", "b"])
    twin.pull_tray(OUTPUT)
    m.tray_opened(OUTPUT)
    twin.pockets[OUTPUT].stack.clear()
    twin.push_tray(OUTPUT)
    twin.open_cover(), m.cover_opened()
    m.tray_closed(OUTPUT)
    assert m.state == "IDLE" and owed(m) == 1 and checked_out(m) == set()
    close(twin, m)
    m.look_at_tray()                                              # `serve.py` asks between two calls
    assert checked_out(m) == {"a", "b"} and owed(m) == 0


def test_a_look_waits_while_a_person_adds_a_column():
    """Parked in the tower, a person at the end cap: pushing the retrieved tray in moves nothing (T-0352 with T-0342)."""
    twin, m = delivered(["a", "b"])
    m.add_column()
    log = record(twin, ["home", "goto_pocket", "touch"])
    person_at_tray(twin, m, take=2)
    m.look_at_tray()
    assert log == [] and m.parked and owed(m) == 1 and checked_out(m) == set()
    twin.open_cover(), m.cover_opened()
    close(twin, m)
    m.look_at_tray()
    assert not m.parked and checked_out(m) == {"a", "b"} and owed(m) == 0


@pytest.mark.parametrize("fails", ("home", "refused", "switch", "link", "wall"))
def test_a_look_that_fails_checks_nothing_out(fails):
    twin, m = delivered(["a", "b"])
    twin.pull_tray(OUTPUT)
    m.tray_opened(OUTPUT)
    twin.pockets[OUTPUT].stack.clear()
    twin.push_tray(OUTPUT)
    if fails == "home":
        m.must_home = True
        twin.fail_next("home", HOME_NO_TRIGGER)
    elif fails == "refused":
        twin.fail_next("goto_pocket", "E_NOT_AT_POCKET")
    elif fails == "switch":
        twin.fail_next("touch", "No trigger on probe after full movement")
    elif fails == "link":
        twin.fail_next("goto_pocket", LOST_COMMS)
    else:
        m._to_pocket = lambda pocket: (_ for _ in ()).throw(pickplace.WallUncounted("lost"))
    m.tray_closed(OUTPUT)
    assert checked_out(m) == set() and owed(m) == 1 and not m.looking
    if fails == "refused":                                        # nothing is broken: ask, rather than try for ever
        assert m.state == "IDLE" and m.tray_item["cards_estimate"] is None
        assert m.tray_answered("took_all")
    else:
        assert m.state == "FAULT"
        if fails == "wall":
            del m._to_pocket
        m.fault_cleared()
        m.look_at_tray()
    assert m.state == "IDLE" and checked_out(m) == {"a", "b"} and catalog.diff(twin, m.db) == {}


# ---- a tray pulled out under a held card (STATE_MACHINE.md section 4; T-0377) ------------------------------------------

def pull_at(m, twin, point, tray=OUTPUT):
    """A person pulls the tray, once, as a cycle reaches `point`. Nobody tells the machine: it reads the switch."""
    once = []
    m.hook = lambda name: name == point and not once and (once.append(1), twin.pull_tray(tray))


def held_over(twin, m, act, tray=OUTPUT):
    with pytest.raises(Stop) as stop:
        act()
    assert (stop.value.kind, stop.value.pocket, m.state) == ("tray_held", tray, "TRAY_HELD"), m.trace[-4:]
    assert len(twin.held) == 1 and twin.pump and not twin.down and not fell(twin) and m._inflight()["dst_h"] is None
    assert (m.prompt["kind"], m.prompt["over"]) == ("tray_open", tray)


def put_in(twin, m, tray=OUTPUT):
    assert twin.push_tray(tray)
    m.tray_closed(tray)


@pytest.mark.parametrize("point", ["carrying", "over_dst", "at_dst_down"])
def test_a_tray_pulled_under_a_held_card_holds_it_until_the_tray_is_in(point):
    twin, m = filed(["a", "b"])
    log = record(twin, ["touch", "release"])
    pull_at(m, twin, point)
    held_over(twin, m, lambda: m.transfer(A, OUTPUT, "deliver"))
    assert log == [("touch",)] * (2 if point == "at_dst_down" else 1)      # the source's; the tray's only if it was in
    with pytest.raises(Stop) as stop:                             # no other cycle meanwhile
        m.transfer(A, B)
    assert stop.value.kind == "tray_held" and len(twin.held) == 1
    twin.wait(3600)                                               # no time limit: the motors stay on while the pump runs
    first = m.prompt["key"]
    m.hook = lambda name: name == "over_dst" and m.prompt is None and twin.pull_tray(OUTPUT)
    with pytest.raises(Stop):                                     # put in and pulled again under the same card: asked again
        put_in(twin, m)
    assert m.state == "TRAY_HELD" and m.prompt["key"] != first and len(twin.held) == 1
    m.hook = lambda name: None
    put_in(twin, m)
    assert m.state == "IDLE" and m.prompt is None and m.over_tray is None and m._inflight() is None
    assert twin.printings() == {A: ["a"], OUTPUT: ["b"]} and catalog.diff(twin, m.db) == {} and m.suspect == set() and not twin.lost


def test_another_tray_pulled_meanwhile_does_not_hold_the_card_and_stops_the_next_cycle():
    twin, m = filed(["a", "b"])
    pull_at(m, twin, "carrying")
    held_over(twin, m, lambda: m.transfer(A, OUTPUT))
    twin.pull_tray(REJECT), m.tray_opened(REJECT)
    twin.pull_tray(INPUT), m.tray_opened(INPUT)
    put_in(twin, m, INPUT)
    assert m.state == "TRAY_HELD" and len(twin.held) == 1
    put_in(twin, m)
    assert m.state == "TRAY_OPEN" and m.trays_open == {REJECT} and catalog.diff(twin, m.db) == {}
    put_in(twin, m, REJECT)
    assert m.state == "IDLE"


@pytest.mark.parametrize("take", [0, 1, 2, 3])
def test_what_a_person_took_from_the_tray_while_a_card_was_held_over_it_is_asked_about_once(take):
    """Three delivered cards lie on it. The card is set down on what is left, and the look asks: no doubt is marked beside it."""
    twin, m = filed(["a", "b", "c", "d"])
    for _ in range(3):
        m.transfer(A, OUTPUT, "deliver", job_id="J1")
    pull_at(m, twin, "carrying")
    held_over(twin, m, lambda: m.transfer(A, OUTPUT, "deliver", job_id="J1"))
    for _ in range(take):
        twin.pockets[OUTPUT].stack.pop()
    put_in(twin, m)
    assert m.state == "IDLE" and m.suspect == set() and m._count(OUTPUT) == 4 and len(twin.pockets[OUTPUT].stack) == 4 - take
    if not take:
        assert m.tray_item is None and owed(m) == 0 and catalog.diff(twin, m.db) == {}
        return
    assert m.tray_item["cards_estimate"] == 4 - take
    twin.pull_tray(OUTPUT), m.tray_opened(OUTPUT)
    twin.pockets[OUTPUT].stack.clear()
    put_in(twin, m)
    assert checked_out(m) == {"a", "b", "c", "d"} and catalog.diff(twin, m.db) == {} and m.suspect == set()


@pytest.mark.parametrize("in_job", [True, False])
def test_a_cover_opened_while_a_card_is_held_over_a_tray_comes_first(in_job):
    twin, m = filed(["a", "b"])
    pull_at(m, twin, "carrying")
    with m.job() if in_job else contextlib.nullcontext():
        held_over(twin, m, lambda: m.transfer(A, OUTPUT))
        twin.open_cover(), m.cover_opened()
        assert m.trace[-1] == ("TRAY_HELD", "cover_opened_in_job" if in_job else "cover_opened", "COVER")
        assert bool(m.cover_item) == in_job and len(twin.held) == 1 and not fell(twin)
        twin.close_cover()
        with pytest.raises(Stop) as stop:                         # the tray is still out: the card waits over it again
            m.cover_closed()
            m.cover_answered("nothing_moved")
        assert stop.value.kind == "tray_held" and m.state == "TRAY_HELD" and len(twin.held) == 1
        put_in(twin, m)
    assert m.state == "IDLE" and m.wall_known and catalog.diff(twin, m.db) == {} and m.suspect == set()


@pytest.mark.parametrize("tray_in", [None, 0.0, 0.3, "stuck"])
def test_stop_now_with_a_card_held_over_a_tray(tray_in):
    """The card drops into the bay and lies loose there, at neither end (T-0397). A tray that is still out is not touched: the
    bay's floor is no pile, and the tray is not doubted. A tray pushed in over the card is touched and has no card more: not a
    jam. Sitting 0.3 mm high on the card, it reads as one card more would: the card is still not logged there, and the tray is
    doubted. Stopped by the card, its switch reads open and it is a tray that is out."""
    twin, m = filed(["a", "b"])
    pull_at(m, twin, "carrying")
    held_over(twin, m, lambda: m.transfer(A, OUTPUT))
    m.stop()
    assert m.trace[-1] == ("TRAY_HELD", "stopped", "FAULT") and not twin.held and m.over_tray is None
    if tray_in == "stuck":
        twin.force_next("unseated")
        assert not twin.push_tray(OUTPUT)
    elif tray_in is not None:
        twin.push_tray(OUTPUT, seat_dz=tray_in)
        m.tray_closed(OUTPUT)
    log = record(twin, ["goto_pocket"])
    m.fault_cleared()
    assert m.state == "LOOSE" and len(twin.lost) == 1 and not twin.pockets[OUTPUT].lodged
    assert ("goto_pocket", OUTPUT) in log if tray_in in (0.0, 0.3) else len(log) == 1    # else the source's touch only
    m.loose_resolved()
    twin.lost.clear()                                             # the person takes the tray out, and the card out of the bay
    twin.pull_tray(OUTPUT)
    m.tray_opened(OUTPUT)
    put_in(twin, m)
    assert m.state == "IDLE" and m.suspect == ({OUTPUT} if tray_in == 0.3 else set()) and catalog.diff(twin, m.db) == {}
    assert m._count(OUTPUT) == 0 and m._count(A) == 1


def test_stop_now_with_a_tray_out_comes_back_to_the_open_tray():
    twin, m = filed(["a", "b"])
    twin.pull_tray(INPUT), m.tray_opened(INPUT)
    m.stop()
    assert m.trace[-1] == ("TRAY_OPEN", "stopped", "FAULT")
    m.fault_cleared()
    m._read_tray_switches()                                       # `serve.py` asks between two calls
    assert m.state == "TRAY_OPEN" and m.wall_known
    put_in(twin, m, INPUT)
    assert m.state == "IDLE" and catalog.diff(twin, m.db) == {}


def test_a_tray_switch_that_cannot_be_read_while_a_card_is_held_ends_in_fault_with_the_card_held():
    twin, m = filed(["a", "b"])
    pull_at(m, twin, "carrying")
    held_over(twin, m, lambda: m.transfer(A, OUTPUT))
    m.watch_held_tray()
    assert m.state == "TRAY_HELD"                                 # still out: nothing happens
    real = twin.tray_seated
    twin.tray_seated = lambda pocket: (_ for _ in ()).throw(OSError("gpio"))
    m.watch_held_tray()
    assert m.trace[-1] == ("TRAY_HELD", "sensor_failed", "FAULT") and m.prompt["sensor"] == "tray_seated" and len(twin.held) == 1
    twin.tray_seated = real
    with pytest.raises(Stop) as stop:
        m.fault_cleared()
    assert stop.value.kind == "tray_held" and len(twin.held) == 1
    twin.push_tray(OUTPUT)
    m.watch_held_tray()
    assert m.state == "IDLE" and catalog.diff(twin, m.db) == {} and m.suspect == set()


def test_power_lost_with_the_card_set_down_and_the_tray_then_pulled_doubts_the_tray():
    twin, m = filed(["a", "b"])
    cut_at(m, twin, "released")
    with pytest.raises(PowerCut):
        m.transfer(A, OUTPUT)
    twin.pull_tray(OUTPUT)
    m = Machine(twin, m.db)
    assert m.state == "LOOSE" and m.suspect == {OUTPUT} and m._count(OUTPUT) == 0       # it is on the tray: a person looks
    m.loose_resolved()
    put_in(twin, m)
    assert m.state == "IDLE" and set(catalog.diff(twin, m.db)) == {OUTPUT}


# ---- recovery with the tray the card came from out (STATE_MACHINE.md section 7; T-0398) --------------------------------

def bay_left_alone(twin, m, tray):
    """The service starts after a cut with `tray` out. Returns it, having checked that the bay was neither visited nor measured."""
    twin.pull_tray(tray)
    log = record(twin, ["goto_pocket"])
    m = Machine(twin, m.db)
    assert ("goto_pocket", tray) not in log and tray in m.trays_open
    assert m.db.execute("SELECT 1 FROM service_pocket_height WHERE pocket_id = ?", (tray,)).fetchone() is None
    return m


def person_answers(twin, m, tray):
    """Whatever recovery asks: a lodged card is pushed in, a loose one looked for. One in the mouth of `tray` goes on its pile."""
    if m.state == "JAMMED":
        twin.clear_jam(m._inflight()["at_pocket"], "top")
        m.jam_cleared("top")
    elif m.state == "LOOSE":
        twin.clear_jam(tray, "top")
        m.loose_resolved()
    assert m.state == "IDLE" and m._inflight() is None


@pytest.mark.parametrize("read", [True, False])                   # an unread card goes to the reject tray
@pytest.mark.parametrize("where", ["here", "corridor"])
@pytest.mark.parametrize("point", ["gripped", "lifted", "carrying", "photographed", "over_dst", "at_dst_down", "released"])
def test_power_lost_in_an_intake_and_the_feed_tray_then_out_leaves_its_bay_alone(point, where, read):
    twin, m = setup(["a", "b", "c", "d"])
    m.intake(A)
    see = twin.visible_printing
    if not read:
        twin.visible_printing = lambda: None
    cut_at(m, twin, point, where)
    with pytest.raises(PowerCut):
        m.intake(A)
    twin.visible_printing = see
    m = bay_left_alone(twin, m, INPUT)
    down = point == "released" or (point, where) == ("at_dst_down", "here")
    lodged = (point, where) == ("over_dst", "here")
    assert m.state == ("IDLE" if down else "JAMMED" if lodged else "LOOSE")
    person_answers(twin, m, INPUT)
    # Set down on a tray that was a new seat: whether one card or two came is the source's to say, and it is out.
    assert m.suspect == ({REJECT} if down and not read else set())
    assert agree(twin, m) and twin.count() == 4 and in_catalog(m) == 1 + (down or lodged)
    m._read_tray_switches()
    assert m.state == "TRAY_OPEN"
    twin.load(INPUT, ["e"])                                       # the person adds a card while the tray is out
    put_in(twin, m, INPUT)
    left = len(twin.pockets[INPUT].stack)
    for _ in range(left):                                         # no height was kept: the pile as it is now raises no doubt
        m.intake(B)
    with pytest.raises(Stop) as stop:
        m.intake(B)
    assert stop.value.kind == "input_empty" and m._count(B) == left and agree(twin, m)
    assert m.suspect == ({REJECT} if down and not read else set())


def test_two_cards_set_down_and_the_feed_tray_then_out_doubt_the_pocket():
    twin, m = setup(["a", "b", "c"])
    twin.force_next("double")
    cut_at(m, twin, "released")
    with pytest.raises(PowerCut):
        m.intake(A)
    m = bay_left_alone(twin, m, INPUT)
    assert m.state == "LOOSE" and m.suspect == {A} == set(catalog.diff(twin, m.db))


@pytest.mark.parametrize("where", ["here", "corridor"])
@pytest.mark.parametrize("point", ["gripped", "lifted", "carrying", "over_dst", "at_dst_down", "released"])
def test_power_lost_in_a_move_from_the_retrieved_tray_and_that_tray_then_out(point, where):
    """That tray has a catalog. It is doubted only where the card was found nowhere: it may have fallen back and gone out with it."""
    twin, m = filed(["a", "b", "c"])
    m.transfer(A, OUTPUT, "deliver"), m.transfer(A, OUTPUT, "deliver")
    cut_at(m, twin, point, where)
    with pytest.raises(PowerCut):
        m.transfer(OUTPUT, B)
    m = bay_left_alone(twin, m, OUTPUT)
    found = point == "released" or (where == "here" and point in ("over_dst", "at_dst_down"))
    assert m.state == ("LOOSE" if not found else "JAMMED" if point == "over_dst" else "IDLE")
    person_answers(twin, m, OUTPUT)
    put_in(twin, m)
    assert m.state == "IDLE" and m.suspect == (set() if found else {OUTPUT}) and m._count(OUTPUT) == 1 and m._count(B) == int(found)
    fell_back = point == "gripped" or (where == "here" and point in ("lifted", "carrying"))
    assert set(catalog.diff(twin, m.db)) == ({OUTPUT} if fell_back else set())     # a doubted tray, never a silent error


def test_power_lost_as_a_look_holds_a_card_and_the_tray_then_out_is_looked_at_again():
    """The look's card never left the catalog, so nothing is doubted: the look is still owed."""
    twin, m = filed(["a", "b"])
    m.transfer(A, OUTPUT, "deliver")
    cut_at(m, twin, "felt")
    with pytest.raises(PowerCut):
        twin.pull_tray(OUTPUT), m.tray_opened(OUTPUT)
        put_in(twin, m)
    m = bay_left_alone(twin, m, OUTPUT)
    assert m.state == "LOOSE" and m.suspect == set() and m._count(OUTPUT) == 1 and owed(m) == 1
    person_answers(twin, m, OUTPUT)
    put_in(twin, m)
    m.look_at_tray()
    assert m.state == "IDLE" and owed(m) == 0 and catalog.diff(twin, m.db) == {} and m.suspect == set()


@pytest.mark.parametrize("back", [True, False])
def test_a_card_still_held_after_a_fault_keeps_no_height_of_a_feed_tray_that_was_out_meanwhile(back):
    """The link drops right after the lift: the card is still on the cup and is carried on, but the pile may be another by now."""
    twin, m = setup(["a", "b"])
    real, broken = twin.lift, []
    def lift():
        real()
        if twin.held and not broken:
            broken.append(1)
            raise motion.LinkError("no answer")
    twin.lift = lift
    with pytest.raises(Stop):
        m.intake(A)
    assert m.state == "FAULT" and len(twin.held) == 1 and m._inflight()["phase"] == "picking"
    twin.pull_tray(INPUT), m.tray_opened(INPUT)
    twin.load(INPUT, ["c", "d"])
    if back:
        put_in(twin, m, INPUT)
    m.fault_cleared()
    assert m.state in ("IDLE", "TRAY_OPEN") and m.expected(INPUT) is None and m._count(A) == 1
    if not back:
        m._read_tray_switches()
        put_in(twin, m, INPUT)
    for _ in range(3):
        m.intake(A)
    assert m.suspect == set() and catalog.diff(twin, m.db) == {}


def test_a_reverify_whose_unread_card_waits_over_the_reject_tray_is_given_up():
    """As at any other stop before its floor (section 5, rule 9): the hold is doubted once the card is down."""
    twin, m = filed(["a", "b", "c"])
    m.reverify_begin(A, S1, S2)
    assert m.reverify_one() == 1
    twin.visible_printing = lambda: None
    pull_at(m, twin, "photographed", REJECT)
    held_over(twin, m, m.reverify_one, REJECT)
    assert m.reads is None and m.suspect == set()
    put_in(twin, m, REJECT)
    assert m.state == "IDLE" and m.suspect == {S1} and m._count(REJECT) == 1 == len(twin.pockets[REJECT].stack)


# ---- the source tray pulled out before a cycle touches it again (STATE_MACHINE.md section 4; T-0487) -------------------

def never_in_the_bay(twin):
    """From now a touch in the bay of a tray that is out fails the test."""
    real = twin.touch
    def touch(*args):
        assert twin.at not in (INPUT, OUTPUT, REJECT) or twin.tray_seated(twin.at), "touched the bay's floor"
        return real(*args)
    twin.touch = touch


def no_height(m, tray):
    return m.db.execute("SELECT 1 FROM service_pocket_height WHERE pocket_id = ?", (tray,)).fetchone() is None


def three_on(tray):
    """Three cards on `tray`, and the call that takes the top one to B."""
    twin, m = filed(["a", "b", "c"]) if tray != INPUT else setup(["a", "b", "c"])
    if tray != INPUT:
        for _ in range(3):
            m.transfer(A, tray, "deliver")
    return twin, m, (lambda: m.intake(B)) if tray == INPUT else (lambda: m.transfer(tray, B))


@pytest.mark.parametrize("tray", [INPUT, OUTPUT, REJECT])
@pytest.mark.parametrize("missed", [0, 1, 2, 3])                  # 0: on the way there, before the first touch
def test_a_source_tray_pulled_between_two_tries_to_pick_waits_and_nothing_is_doubted(missed, tray):
    """Before: the bay's floor ended the intake as `input_empty`, or put the tray and the pocket before it in doubt."""
    twin, m, move = three_on(tray)
    never_in_the_bay(twin)
    tries, name = [], "goto_pocket" if not missed else "grip"
    real = getattr(twin, name)
    def act(*args):
        if not missed:
            real(*args)
            twin.pull_tray(tray)
            return
        tries.append(1)
        twin.force_next("missed")
        real()
        if len(tries) == missed:
            twin.lift()
            twin.pull_tray(tray)
    setattr(twin, name, act)
    logged = moves_logged(m)
    with pytest.raises(Stop) as stop:
        move()
    setattr(twin, name, real)
    assert (stop.value.kind, stop.value.pocket, m.state) == ("tray_open", tray, "TRAY_OPEN") and len(tries) == missed
    assert m.suspect == set() == set(doubts(m)) and no_height(m, tray) and m._inflight() is None and moves_logged(m) == logged
    put_in(twin, m, tray)
    for _ in range(3):                                            # as if the cycle had never begun
        move()
    assert m._count(B) == 3 and m.state == "IDLE" and doubts(m) == [] and catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("tray", [INPUT, OUTPUT])
def test_a_source_tray_pulled_as_the_cup_comes_down_is_out_not_empty_or_wrong(tray):
    twin, m, move = three_on(tray)
    real = twin.touch
    def touch(*args):
        twin.pull_tray(tray)
        return real(*args)
    twin.touch = touch
    with pytest.raises(Stop) as stop:
        move()
    twin.touch = real
    assert stop.value.kind == "tray_open" and m.state == "TRAY_OPEN" and not twin.down and no_height(m, tray)
    put_in(twin, m, tray)
    move()
    assert m._count(B) == 1 and doubts(m) == [] and catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("dz, sure", [(-0.45, True), (-0.3, True), (0.0, True), (0.3, False), (0.45, False)])
@pytest.mark.parametrize("src, dst", [(INPUT, REJECT), (OUTPUT, REJECT), (REJECT, OUTPUT)])
def test_the_first_card_on_a_tray_put_back_with_its_source_out_is_doubted_only_where_two_would_read_alike(src, dst, dz, sure):
    """`_settle_seat`. One card on a tray 0.3 mm high reads as two on one that sits right: only the source could say."""
    twin, m = setup(["a", "b", "c", "d"])
    if src != INPUT:
        m.intake(A), m.intake(A)
        m.transfer(A, src, "deliver"), m.transfer(A, src, "deliver")
    reseat(twin, m, dst, dz)
    never_in_the_bay(twin)
    pull_at(m, twin, "released", src)
    if src == INPUT:
        twin.visible_printing = lambda: None                      # to the reject tray
        m.intake(A)
    else:
        m.transfer(src, dst)
    doubted = set() if sure else {dst} if src == INPUT else {src, dst}      # the feed tray has no catalog to doubt
    assert m.suspect == doubted and agree(twin, m) and m._count(dst) == 1
    m._read_tray_switches()
    assert m.state == "TRAY_OPEN" and no_height(m, src)
    put_in(twin, m, src)
    assert m.state == "IDLE" and m.suspect == doubted and agree(twin, m)


@pytest.mark.parametrize("dz", (0.0, 0.2, 0.45))
@pytest.mark.parametrize("src", [INPUT, OUTPUT])
def test_two_cards_on_a_tray_put_back_with_their_source_out_leave_a_doubt(src, dz):
    twin, m = setup(["a", "b", "c", "d"])
    if src == OUTPUT:
        m.intake(A), m.intake(A)
        m.transfer(A, src, "deliver"), m.transfer(A, src, "deliver")
    reseat(twin, m, REJECT, dz)
    pull_at(m, twin, "released", src)
    twin.force_next("double")
    if src == INPUT:
        twin.visible_printing = lambda: None
        m.intake(A)
    else:
        m.transfer(src, REJECT)
    assert REJECT in m.suspect and m.suspect <= {src, REJECT} and INPUT not in m.suspect and no_height(m, src)
    assert not set(catalog.diff(twin, m.db)) - m.suspect          # wrong only where it is doubted


@pytest.mark.parametrize("dz", (None, -0.45, 0.0, 0.45))          # None: the reject tray's height is known
@pytest.mark.parametrize("there", [True, False])
def test_the_last_card_or_none_with_the_feed_tray_out_is_told_by_the_reject_tray_or_doubted(there, dz):
    """`_nothing_picked` as the cup is released: a card nobody could read, or vacuum with no card."""
    twin, m = setup([None] if there else [])
    if dz is not None:
        reseat(twin, m, REJECT, dz)
    else:
        twin.load(REJECT, ["z"])                                  # one lies there, touched since it was put in
        m._move(m._new_card("z", 1.0), "intake", None, REJECT, "reject")
        catalog.rebuild_placement(m.db)
        m._set_height(REJECT, pickplace.T)
    before = m._count(REJECT)
    see, twin.visible_printing = twin.visible_printing, lambda: None
    if not there:
        seals_on_nothing(twin, m)
    never_in_the_bay(twin)
    seals, once = m.hook, []
    def hook(name):
        seals(name)
        if name == "released" and not once:
            once.append(1), twin.pull_tray(INPUT)
    m.hook = hook
    if dz is None and not there:                                  # touch against touch: the cup came down bare
        with pytest.raises(Stop) as stop:
            m.intake(A)
        assert stop.value.kind == "tray_open" and m._inflight() is None and m._count(REJECT) == before
    else:
        m.intake(A)
        assert m._count(REJECT) == before + 1
    assert m.suspect == (set() if dz is None else {REJECT}) and no_height(m, INPUT)
    assert agree(twin, m) if there or dz is None else set(catalog.diff(twin, m.db)) == {REJECT}
    m.hook = lambda name: None
    twin.load(INPUT, ["b"])
    m._read_tray_switches()
    put_in(twin, m, INPUT)
    twin.visible_printing = see
    m.intake(A)
    assert m._count(A) == 1 and twin.printings()[A] == ["b"]


@pytest.mark.parametrize("point", ["at_station", "over_dst"])
@pytest.mark.parametrize("there", [True, False])
def test_vacuum_gone_on_the_way_with_the_feed_tray_out_asks_for_a_loose_card(there, point):
    """Whether there was a card is the feed tray's to say, and it is out: a person looks."""
    twin, m = setup([None] if there else [])
    if not there:
        seals_on_nothing(twin, m, point)
    never_in_the_bay(twin)
    seals = m.hook
    def hook(name):
        seals(name)
        if name == point and twin.tray_seated(INPUT):
            twin.pull_tray(INPUT)
            if there:
                twin.at = None
                twin.release()
    m.hook = hook
    with pytest.raises(Stop) as stop:
        m.intake(A)
    assert stop.value.kind == "loose" and m.state == "LOOSE" and len(twin.lost) == int(there)
    m.loose_resolved()
    assert doubts(m) == [] and moves_logged(m) == 0 and no_height(m, INPUT)


@pytest.mark.parametrize("tray", [OUTPUT, REJECT])
def test_two_cards_off_a_tray_that_is_then_out_stay_in_doubt_at_both_ends(tray):
    """`_confirm_double`: the second card is really in B and the catalog has it on the tray."""
    twin, m, move = three_on(tray)
    never_in_the_bay(twin)
    go = m._go
    def then_pulled(state, signal):
        go(state, signal)
        if state == "CONFIRM":
            twin.pull_tray(tray)
    m._go = then_pulled
    twin.force_next("double")
    assert move()["delta"] == 1
    assert m.trace[-1] == ("CONFIRM", "source_unclear", "IDLE") and m.suspect == {tray, B} == set(catalog.diff(twin, m.db))
    assert no_height(m, tray)


def test_a_double_filed_on_a_tray_that_goes_before_the_second_look_is_doubted():
    """The touch after a `resolve`. No job files on a tray (`jobs.filing`), and a re-verify's hold and spare are scratch pockets;
    a caller that did would leave both in doubt."""
    twin, m = setup(["a", "b", "c"])
    never_in_the_bay(twin)
    went = []
    m.hook = lambda name: name == "released" and (went.append(1), len(went) == 2 and twin.pull_tray(REJECT))
    twin.force_next("double")
    m.intake(REJECT, B)
    assert len(went) == 2 and m.suspect == {REJECT, B} and no_height(m, REJECT)
    from jobs import filing
    assert not {p for p in filing(m.db) if p is not None} & m.trays and not set(m.scratch) & m.trays


@pytest.mark.parametrize("cards", [["a"], ["a", "b", "c"]])
@pytest.mark.parametrize("dz", (-0.3, 0.0, 0.4))
def test_a_feed_pile_changed_while_a_card_waited_over_the_reject_tray_is_not_compared_with_the_old_one(dz, cards):
    """The feed tray is in again, with another pile. Before: as high as before the pick was read as "no card had left it", and
    the card just set down was in no catalog; with a pile above the grip's doubt, `_settle_seat` raised a `TypeError`."""
    twin, m = setup(cards)
    see, twin.visible_printing = twin.visible_printing, lambda: None
    pull_at(m, twin, "over_dst", REJECT)
    held_over(twin, m, lambda: m.intake(A), REJECT)
    twin.pull_tray(INPUT), m.watch_held_tray()
    twin.load(INPUT, ["x"]), twin.push_tray(INPUT), m.watch_held_tray()
    twin.push_tray(REJECT, seat_dz=dz)
    m.tray_closed(REJECT)
    assert m.state == "IDLE" and m._count(REJECT) == 1 and agree(twin, m)
    assert m.suspect == (set() if len(cards) > 1 and dz < 0.3 else {REJECT})
    twin.visible_printing = see
    while twin.pockets[INPUT].stack:                              # and the new pile raises no doubt of its own
        m.intake(A)
    assert agree(twin, m) and m.suspect <= {REJECT}


@pytest.mark.parametrize("cards", [["a"], ["a", "b", "c", "d"]])
@pytest.mark.parametrize("dz", (-0.4, 0.0, 0.4))
def test_a_restart_with_an_unread_card_held_over_a_reject_tray_put_back_off_settles_it_at_the_feed_tray(dz, cards):
    """The restart forgot the feed pile's height, not that of the pick (`src_h0`). Before: a `TypeError` in start-up."""
    twin, m = setup(cards)
    reseat(twin, m, REJECT, dz)
    twin.visible_printing = lambda: None
    def die(name):
        if name == "over_dst":
            raise PowerCut                                        # only the service: the pump holds the card
    m.hook = die
    with pytest.raises(PowerCut):
        m.intake(A)
    m = Machine(twin, m.db)
    assert m.state == "IDLE" and m._count(REJECT) == 1 and agree(twin, m) and doubts(m) == []


@pytest.mark.parametrize("tries", [1, 2, 3])
def test_a_tray_pulled_while_the_machine_looks_whether_it_is_empty_is_not_taken_for_emptied(tries):
    """The look's own second touch. Before: three grips at the bay's floor, and the cards still on the tray were checked out."""
    twin, m = filed(["a", "b"])
    m.transfer(A, OUTPUT, "deliver")
    twin.pull_tray(OUTPUT), m.tray_opened(OUTPUT)
    grip, n = twin.grip, []
    def miss():
        n.append(1)
        twin.force_next("missed")
        grip()
        if len(n) == tries:
            twin.lift()
            twin.pull_tray(OUTPUT)
    twin.grip = miss
    never_in_the_bay(twin)
    twin.push_tray(OUTPUT), m.tray_closed(OUTPUT)
    twin.grip = grip
    assert m.trace[-1] == ("WALL", "tray_open", "TRAY_OPEN") and len(n) == tries and m._inflight() is None
    assert owed(m) == 1 and checked_out(m) == set() and catalog.diff(twin, m.db) == {}
    with pytest.raises(Stop) as stop:
        m.transfer(A, B)
    assert stop.value.kind == "tray_open"
    put_in(twin, m, OUTPUT)
    assert m.state == "IDLE" and owed(m) == 0 and checked_out(m) == set() and catalog.diff(twin, m.db) == {} and doubts(m) == []


# ---- the reject tray after it was out (T-0382) -------------------------------------------------------------------------

def rejected(names):
    """A machine that has put `names` on the reject tray, last on top: "" is a card the camera could not read, any other was
    read and set down there because its pocket was blocked twice."""
    twin, m = setup(list(reversed(names)))
    real = twin.visible_printing
    twin.visible_printing = lambda: real() or None
    real_mouth = m._mouth
    for name in names:
        m._mouth = (lambda pocket: -1.0 if pocket == A else real_mouth(pocket)) if name else real_mouth
        assert m.intake(A, job_id="J1")["dst"] == REJECT
        for p in m.suspect:                                       # the block is not what is under test
            m._verify(p, "user")
    m._mouth = real_mouth
    twin.visible_printing = real
    return twin, m


def person_at_reject(twin, m, take=0, put=()):
    twin.pull_tray(REJECT)
    m.tray_opened(REJECT)
    taken = [twin.pockets[REJECT].stack.pop() for _ in range(take)]
    twin.pockets[REJECT].stack.extend(put)
    assert twin.push_tray(REJECT)
    m.tray_closed(REJECT)
    return taken


def feed_again(twin, m, cards):
    twin.pull_tray(INPUT)
    m.tray_opened(INPUT)
    twin.load(INPUT, cards)
    twin.push_tray(INPUT)
    m.tray_closed(INPUT)


def agree(twin, m):
    """The catalog has every card where it lies, in order; one it never read is a card it cannot name."""
    return all(believed is None or believed == real for lists in catalog.diff(twin, m.db).values() for believed, real in zip(*lists, strict=True))


def in_catalog(m):
    """Cards the catalog believes exist: in the machine, out, or lost."""
    return m.db.execute("SELECT (SELECT COUNT(*) FROM placement) + (SELECT COUNT(*) FROM checkout) + (SELECT COUNT(*) FROM missing)").fetchone()[0]


@pytest.mark.parametrize("was", ("", "a"))
def test_a_card_taken_off_the_reject_tray_and_fed_in_again_is_counted_once(was):
    """Finding T-0351, played: before T-0382 it was two cards, one of them on the reject tray for good."""
    twin, m = rejected([was])
    old = m._top(REJECT)
    person_at_reject(twin, m, take=1)
    feed_again(twin, m, ["a"])
    again = m.intake(B)["card_id"]
    assert in_catalog(m) == 1 and agree(twin, m) and m.suspect == set()
    assert (again == old) == (was == "a")                         # never read: nothing says which card it was
    assert m.db.execute("SELECT COUNT(*) FROM review_queue").fetchone()[0] == 0


@pytest.mark.parametrize("names", (["", "", ""], ["a"], ["", "a", "", "b"], ["", "n", "a"] + [""] * 9))
def test_an_emptied_reject_tray_leaves_the_catalog_and_every_card_comes_back_once(names):
    """Known by printing or by name: checked out, to no deck, and the same row when it is fed in again. Never read: written off."""
    twin, m = rejected(names)
    known = {n: card(m, n) for n in names if n}
    assert m.db.execute("SELECT COUNT(*) FROM review_queue").fetchone()[0] == len(names)
    log = record(twin, ["goto_pocket", "grip"])
    person_at_reject(twin, m, take=len(names))
    assert log == [("goto_pocket", REJECT)] + [("grip",)] * 3     # one look, three tries to pick, none of them a card
    assert m._count(REJECT) == 0 and owed(m) == 0 and not m.tray_items and m.state == "IDLE" and m._inflight() is None
    assert checked_out(m) == set(known) and in_catalog(m) == len(known)
    assert m.db.execute("SELECT (SELECT COUNT(*) FROM review_queue), (SELECT COUNT(*) FROM missing)").fetchone() == (0, 0)
    rows = m.db.execute("SELECT kind, COUNT(*), COUNT(job_id), COUNT(deck_id) FROM move_log WHERE reason = 'taken' GROUP BY kind").fetchall()
    assert dict((k, n) for k, n, _, _ in rows) == {k: n for k, n in (("checkout", len(known)), ("remove", len(names) - len(known))) if n}
    assert all(jobs == decks == 0 for _, _, jobs, decks in rows)  # the taking is no part of the intake that rejected them
    back = [n or f"x{i}" for i, n in enumerate(names)]            # this time each is read
    feed_again(twin, m, back)
    ids = {n: m.intake(B)["card_id"] for n in reversed(back)}
    assert {n: ids[n] for n in known} == known and len(set(ids.values())) == len(names)
    assert in_catalog(m) == m._count(B) == len(names) and checked_out(m) == set()
    assert agree(twin, m) and m.suspect == set()


def test_a_card_not_read_the_second_time_either_is_still_one_card():
    twin, m = rejected(["", ""])
    for _ in range(3):
        person_at_reject(twin, m, take=m._count(REJECT))
        assert in_catalog(m) == 0
        feed_again(twin, m, ["", ""])
        real = twin.visible_printing
        twin.visible_printing = lambda: None
        assert [m.intake(A)["dst"] for _ in range(2)] == [REJECT] * 2
        twin.visible_printing = real
        assert in_catalog(m) == 2 and agree(twin, m)


def test_a_name_only_card_from_the_reject_tray_is_known_by_its_candidates():
    twin, m = rejected(["a"])
    old = card(m, "a")
    with m.db:
        m._ident(old, "a", 0.5, '["a", "a2"]')                    # what it is when only the name was certain
    person_at_reject(twin, m, take=1)
    assert m.db.execute("SELECT COUNT(*) FROM review_queue").fetchone()[0] == 0 and checked_out(m) == {"a"}
    feed_again(twin, m, ["a2"])
    assert m.intake(B)["card_id"] == old and in_catalog(m) == 1
    assert m.db.execute("SELECT scryfall_id, outcome FROM card_identity WHERE card_id = ?", (old,)).fetchone() == ("a2", "exact")


@pytest.mark.parametrize("dz", (0.0, 0.3, 0.45))
@pytest.mark.parametrize("n", (1, 2, 5))
def test_a_reject_tray_put_back_untouched_changes_nothing_and_intake_goes_on(n, dz):
    twin, m = rejected([""] * n)
    before = moves_logged(m)
    reseat(twin, m, REJECT, dz)
    assert moves_logged(m) == before and m._count(REJECT) == n and owed(m) == 0 and not m.tray_items
    feed_again(twin, m, ["b"])
    m.intake(B)
    m.transfer(B, REJECT, "reject")
    assert agree(twin, m) and m.suspect == set()


@pytest.mark.parametrize("dz", (-0.45, 0.0, 0.45))
@pytest.mark.parametrize("n", (1, 2, 6))
def test_an_emptied_reject_tray_is_found_empty_wherever_it_sits(n, dz):
    twin, m = rejected([""] * n)
    reseat(twin, m, REJECT, dz, take=n)
    assert in_catalog(m) == 0 and not m.tray_items and agree(twin, m) and m.suspect == set()


@pytest.mark.parametrize("restart", (False, True))
@pytest.mark.parametrize("seen", (False, True))
def test_a_partly_emptied_reject_tray_asks_and_only_intake_waits(seen, restart):
    twin, m = rejected(["", "a", "", ""])
    before, was = moves_logged(m), m._cards(REJECT)
    twin.pull_tray(REJECT)
    if seen:
        m.tray_opened(REJECT)
    taken = [twin.pockets[REJECT].stack.pop() for _ in range(3)]
    if restart:                                                   # between the opening and the answer
        m = Machine(twin, m.db)
    twin.push_tray(REJECT)
    if seen and not restart:
        m.tray_closed(REJECT)
    elif not seen and not restart:
        m.tray_opened(REJECT), m.tray_closed(REJECT)
    m.look_at_tray()
    assert m.tray_items[REJECT]["cards_estimate"] == 1 and m.tray_item is None
    assert m._cards(REJECT) == was and moves_logged(m) == before
    feed_again(twin, m, ["a", "c", "b"])                          # the person feeds the ones they took, with the question open
    with pytest.raises(Stop) as stop:
        m.intake(B)
    assert (stop.value.kind, stop.value.pocket, m.state) == ("tray_unsettled", REJECT, "IDLE")
    assert m.tray_answered("took_all", REJECT) is False and moves_logged(m) == before
    twin.pockets[REJECT].stack.clear()
    if restart:
        m = Machine(twin, m.db)
        m.look_at_tray()                                          # the look is still owed: the answer is found without the question
    else:
        assert m.tray_answered("took_all", REJECT) is True
    assert not m.tray_items and owed(m) == 0 and checked_out(m) == {"a"} and len(taken) == 3
    for _ in range(3):
        m.intake(B)
    assert in_catalog(m) == 3 and checked_out(m) == set() and agree(twin, m) and m.suspect == set()


def test_a_card_diverted_to_the_reject_tray_during_the_question_is_counted_into_it():
    """Moves that need neither tray go on, and one whose pocket is blocked twice ends on the reject tray."""
    twin, m = rejected(["", "", "", ""])
    feed_again(twin, m, ["b", "c"])
    m.intake(B), m.intake(B)
    top = twin.pockets[REJECT].stack[-1]
    person_at_reject(twin, m, take=1)
    assert REJECT in m.tray_items
    real = m._mouth
    m._mouth = lambda pocket: -1.0 if pocket == C else real(pocket)
    assert m.transfer(B, C)["dst"] == REJECT
    m._mouth = real
    assert REJECT in m.tray_items and m._count(REJECT) == 5 and REJECT not in m.suspect
    person_at_reject(twin, m)                                     # the tray out and in again, nothing put back: four lie there, of five
    assert m.tray_items[REJECT]["cards_estimate"] == 4
    twin.pockets[REJECT].stack.insert(3, top)                     # the person puts theirs back
    person_at_reject(twin, m)                                     # by opening the tray again, not by answering
    assert not m.tray_items and owed(m) == 0 and m._count(REJECT) == 5 and agree(twin, m)


def test_a_reject_tray_emptied_while_the_service_was_off_is_known_before_the_next_card():
    """No watch, no event: the first cycle itself looks, whatever it moves."""
    twin, m = rejected(["", "a"])
    feed_again(twin, m, ["b"])
    m.intake(B)
    twin.pockets[REJECT].stack.clear()
    again = Machine(twin, m.db)
    assert again._count(REJECT) == 2 and owed(again) == 1
    again.transfer(B, C)
    assert checked_out(again) == {"a"} and in_catalog(again) == 2 and agree(twin, again)


@pytest.mark.parametrize("take", (0, 1, 3))
def test_cards_taken_from_the_reject_tray_while_one_is_held_over_it_are_asked_about(take):
    """T-0377's wait on the reject tray: the card is set down on what is left, then one question, and no doubt beside it."""
    twin, m = rejected(["", "", ""])
    feed_again(twin, m, ["b", ""])                                # the unread one on top
    real = twin.visible_printing
    twin.visible_printing = lambda: real() or None
    pull_at(m, twin, "carrying", REJECT)
    held_over(twin, m, lambda: m.intake(B), REJECT)
    for _ in range(take):
        twin.pockets[REJECT].stack.pop()
    put_in(twin, m, REJECT)
    assert m.state == "IDLE" and m.suspect == set() and m._count(REJECT) == 4
    assert (REJECT in m.tray_items) == bool(take) and owed(m) == bool(take)
    if take:
        person_at_reject(twin, m, take=len(twin.pockets[REJECT].stack))
        assert in_catalog(m) == 0
    assert agree(twin, m) and m.intake(B)["dst"] == B             # and the intake goes on


def test_both_trays_out_at_once_are_each_settled_by_themselves():
    twin, m = rejected(["", "", ""])
    feed_again(twin, m, ["b", "c"])
    m.intake(B), m.intake(B)
    m.transfer(B, OUTPUT, "deliver"), m.transfer(B, OUTPUT, "deliver")
    for tray in (OUTPUT, REJECT):
        twin.pull_tray(tray)
        m.tray_opened(tray)
    twin.pockets[OUTPUT].stack.clear()
    twin.pockets[REJECT].stack.pop()
    for tray in (OUTPUT, REJECT):
        twin.push_tray(tray)
        m.tray_closed(tray)
    assert checked_out(m) == {"b", "c"} and m._count(REJECT) == 3 and set(m.tray_items) == {REJECT} and owed(m) == 1
    with pytest.raises(Stop) as stop:                             # the other tray's question is not open
        m.tray_answered("took_all")
    assert stop.value.kind == "busy"


@pytest.mark.parametrize("n", (1, 4))
def test_a_power_cut_while_the_reject_tray_is_written_off_leaves_all_or_none(n):
    twin, m = rejected((["", "a"] * n)[:n])
    twin.pull_tray(REJECT), m.tray_opened(REJECT)
    twin.pockets[REJECT].stack.clear()
    twin.push_tray(REJECT)
    seen = []
    def hook(name):
        seen.extend([name] if name == "checking_out" else [])
        if len(seen) == n:                                        # every row written, none committed
            raise PowerCut
    m.hook = hook
    with pytest.raises(PowerCut):
        m.tray_closed(REJECT)
    assert m._count(REJECT) == n and owed(m) == 1 and checked_out(m) == set()
    again = Machine(twin, m.db)
    again.look_at_tray()
    assert again._count(REJECT) == 0 and in_catalog(again) == n // 2 and owed(again) == 0 and agree(twin, again)


def test_a_catalog_made_before_the_reject_trays_look_keeps_the_look_it_owes():
    twin, m = delivered(["a", "b", "c"])
    m.db.executescript("""DROP TABLE service_tray_look; CREATE TABLE service_tray_look (one INTEGER PRIMARY KEY CHECK (one = 1),
                          height_mm REAL, ts TEXT NOT NULL); INSERT INTO service_tray_look VALUES (1, 0.93, '2026-12-23T10:00:00+00:00');""")
    again = Machine(twin, m.db)
    assert again.db.execute("SELECT * FROM service_tray_look").fetchall() == [(OUTPUT, 0.93, "2026-12-23T10:00:00+00:00")]
    twin.pockets[OUTPUT].stack.clear()
    again.look_at_tray()
    assert checked_out(again) == {"a", "b", "c"} and owed(again) == 0


# ---- a catalog made before a check cause was added (ICD-05 3.6; T-0298) ----------------------------------------------

def test_a_catalog_made_before_reverify_stopped_opens_keeps_its_log_and_can_be_marked():
    """`CREATE TABLE IF NOT EXISTS` changes no `CHECK`: in a catalog from before T-0291 the mark of a stopped re-verify
    was refused by SQLite, inside start-up too. The service rebuilds the table as it opens the catalog."""
    import sqlite3
    twin, m = filed(["a", "b"])
    ddl = catalog._block("sql")
    old = sqlite3.connect(":memory:")
    old.execute("PRAGMA foreign_keys = ON")
    old.executescript(ddl.replace(",'reverify_stopped'", ""))
    assert "reverify_stopped" not in old.execute("SELECT sql FROM sqlite_master WHERE name = 'pocket_check_log'").fetchone()[0]
    for table in ("pocket", "card", "printing", "move_log", "ident_log", "ident_candidate", "column_log"):
        rows = m.db.execute(f"SELECT * FROM {table}").fetchall()
        if rows:
            old.executemany(f"INSERT INTO {table} VALUES ({','.join('?' * len(rows[0]))})", rows)
    log = [(3, "t0", A, "suspect", "jam", "7"), (4, "t1", A, "verified", "user", None), (9, "t2", B, "suspect", "pick_failed", None)]
    old.executemany("INSERT INTO pocket_check_log VALUES (?, ?, ?, ?, ?, ?)", log)
    old.executescript(pickplace.SERVICE_DDL)
    old.execute("INSERT INTO service_reverify VALUES (1, ?, ?, ?, NULL, 't3')", (C, A, S2))    # stopped when the power went
    old.commit()
    with pytest.raises(sqlite3.IntegrityError):
        old.execute("INSERT INTO pocket_check_log (ts, pocket_id, event, cause) VALUES ('t', ?, 'suspect', 'reverify_stopped')", (A,))
    old.rollback()

    m2 = Machine(twin, old)                                       # start-up itself makes the mark
    assert m2.state == "IDLE" and m2.suspect == {A, B}
    assert old.execute("SELECT * FROM pocket_check_log WHERE seq < 10").fetchall() == log
    assert old.execute("SELECT seq, pocket_id, cause FROM pocket_check_log WHERE seq > 9").fetchall() == [(10, A, "reverify_stopped")]
    shape = lambda db: sorted((t, n, re.sub(r'[\s"]+', " ", s or "")) for t, n, s in db.execute(
        "SELECT type, name, sql FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'"))
    assert shape(old) == shape(m.db)                              # views, index and append-only triggers as in a new catalog
    for sql in ("DELETE FROM pocket_check_log", "UPDATE pocket_check_log SET ts = 'x'"):
        with pytest.raises(sqlite3.IntegrityError):
            old.execute(sql)
        old.rollback()
    assert old.execute("PRAGMA foreign_key_check").fetchall() == [] and old.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    before = old.total_changes
    m2._migrate()
    assert old.total_changes == before                            # once is enough


# ---- the document and the model say the same thing ----------------------------------------------------------

def spec_rows():
    text = (Path(__file__).parent / "STATE_MACHINE.md").read_text()
    rows = re.findall(r"^\| *`([A-Z_]+)` *\| *`([a-z_0-9]+)` *\| *`([A-Z_]+)` *\|.*\| *([^|]*?) *\|$", text, re.M)
    return {(a, s, b): how for a, s, b, how in rows}


def test_a_calibration_and_a_columns_check_are_cancelled_between_two_pockets():
    """`Machine.checkpoint` (T-0352) raises `Stop("cancelled")` between two pockets, as the job runner's does: back in `IDLE`,
    head up, no offset sent, the column not made usable; asked for again, both finish."""
    twin, m, w, feed = by_column(3)
    asked = []

    def cancel(done, total):
        asked.append((done, total))
        if done == 3:
            raise Stop("cancelled")
    m.checkpoint = cancel
    offsets = dict(twin.offsets)
    with pytest.raises(Stop, match="cancelled"):
        m.calibrate_wall()
    assert m.state == "IDLE" and m.trace[-1] == ("WALL", "calibration_cancelled", "IDLE")
    assert dict(twin.offsets) == offsets and asked[-1] == (3, len(twin.pockets)) and m.calibration_error is None
    m.add_column()
    m.cover_opened()
    twin.add_column()
    assert m.cover_closed()["added"] == [3]                       # the count stands; only the check it began was cancelled
    assert m.state == "IDLE" and wall.states(m.db)[3] == "uncalibrated" and m.check_stops == 0
    m.checkpoint = lambda done, total: None
    m.check_columns()
    assert wall.states(m.db)[3] == "ready" and m.calibrate_wall() is not None


def test_stop_now_before_start_up_has_moved_anything_is_not_undone_by_start_up():
    """The service answers from before its start-up moves (T-0341). Stop now pressed then stops the firmware, and start-up
    used to restart a firmware it found down, and home (T-0352)."""
    twin, m = filed(["a"])
    log = sent(twin)
    m = Machine(twin, m.db, announce=lambda started: started.stop_now())
    assert m.state == "FAULT" and m.fault == "stopped" and log == [] and twin.state == "shutdown"
    m.fault_cleared()
    settle(twin, m)
    assert m.state == "IDLE" and m.wall_known
    twin.shutdown()                                               # and in a fault with another cause, it is `stopped` from then on
    with pytest.raises(Stop):
        m.transfer(A, B)
    assert m.fault == "shutdown"
    m.stop()
    assert m.fault == "stopped" and m.trace[-1] == ("FAULT", "stopped", "FAULT")
    m.stop()
    assert m.trace[-2] != m.trace[-1]


def test_stop_now_voids_an_answer_given_before_it():
    """T-0359: the person answered the jam, or then the fault, and Stop now was pressed before the answer ran."""
    twin, m = filed(["a", "b"])
    twin.force_next("jam")
    with pytest.raises(Stop):
        m.transfer(A, B)
    jam = m.prompt
    assert (jam["kind"], jam["at_pocket"]) == ("jam", B)
    m.stop()
    assert m.state == "FAULT" and m.fault == "stopped" and m.trace[-1] == ("JAMMED", "stopped", "FAULT")
    seen = m.stops
    m.stop()                                                      # again, in the same fault: no transition, but it counts
    with pytest.raises(Stop) as stop:
        m.fault_cleared(seen)
    assert stop.value.kind == "stopped" and m.state == "FAULT" and m.stopping and twin.state == "shutdown"
    m.fault_cleared(m.stops)
    assert m.state == "JAMMED" and m.prompt["key"] == jam["key"] and not m.stopping
    twin.clear_jam(B, "top")
    m.jam_cleared("top")
    assert m.state == "IDLE" and m.prompt is None and catalog.diff(twin, m.db) == {}


# ---- a stalled track motor (section 15; ICD-03 section 4; T-0390) ----------------------------------------------------

def marked(m):
    """(the number the calibration goes by, why it counts as lost)"""
    return m.db.execute("SELECT slips, cause FROM service_track_cal").fetchone()


def worst_mm(twin):
    """Ground truth: how far the worst pocket's stored place is from where the cup really comes down over it."""
    out = 0.0
    for p, (dx, dy) in twin.offsets.items():
        x, y, _ = twin.pockets[p].xyz if p in twin.pockets else (None, None, None)
        if x is None:
            continue
        turn = twin.bridge_turn_mm * (P.BRIDGE_LEVER_REAR_MM + y - P.REACH_HOME_TO_REAR_ROW_MM) / (P.BRIDGE_LEVER_REAR_MM + P.PITCH_Y_MM)
        mx, my = twin.misplaced.get(p, (0.0, 0.0))
        out = max(out, abs(dx + turn - mx), abs(dy - my))
    return out


def full_calibrations(m):
    """Record what every calibration of `m` was asked to measure; None: the whole wall."""
    return watch(m, [])


def test_the_number_of_stalls_is_kept_with_each_full_calibration_and_a_higher_one_loses_it():
    twin, m, w, feed = calibrated_wall(["a", "b"], columns=2)
    assert marked(m) == (0, None) and "calibration_lost" not in m.wall_status()
    asked = full_calibrations(m)
    twin.track_slips = 3
    m._home()
    assert marked(m) == (0, "track_stalled") and m.wall_status()["calibration_lost"]["cause"] == "track_stalled"
    since = m.calibration_lost()["since"]
    m._home()
    assert m.calibration_lost()["since"] == since                 # one stall, however often it is read
    m.calibrate_wall(wall.column_pockets(1)[:6])
    assert m.calibration_lost()                                   # a part of the wall is not the wall
    m = Machine(twin, m.db)
    assert m.calibration_lost()["since"] == since                 # kept across a restart
    asked = full_calibrations(m)
    m.intake(14)
    assert asked == [None] and marked(m) == (3, None) and catalog.diff(twin, m.db) == {}
    m.intake(14)
    assert asked == [None]


def test_a_lower_or_missing_number_of_stalls_is_taken_and_nothing_follows():
    twin, m, w, feed = calibrated_wall(["a"], columns=2)
    twin.track_slips = 4
    m.calibrate_wall()
    assert marked(m) == (4, None)
    twin.track_slips = 0                                          # the variables file was lost (T-0348)
    asked = full_calibrations(m)
    m._home()
    assert marked(m) == (0, None) and m.calibration_lost() is None
    twin.track_slips = 1                                          # and the count goes on from there
    m._home()
    assert marked(m) == (0, "track_stalled")
    twin.track_slips = 0                                          # lost again, with the doubt standing: it goes on standing
    m._home()
    assert marked(m) == (0, "track_stalled")
    m.intake(14)
    assert asked == [None] and marked(m) == (0, None)
    m.db.execute("DELETE FROM service_track_cal")                 # a catalog from before T-0390: no number was kept
    twin.track_slips = 7
    m = Machine(twin, m.db)
    assert marked(m) == (7, None)


def test_a_number_of_stalls_that_reads_null_is_not_known_and_nothing_follows():
    twin, m, w, feed = calibrated_wall([], columns=2)
    twin.track_slips = 2
    m.calibrate_wall()
    twin.track_slips = None                                       # `variables` reads null: the firmware is in `error`
    m._home()
    assert marked(m) == (2, None)
    twin.track_slips = 3
    m._home()
    assert marked(m) == (2, "track_stalled")
    twin.track_slips = None
    m._home()
    assert marked(m) == (2, "track_stalled")


def test_a_wall_never_calibrated_has_nothing_to_lose():
    twin, m = filed(["a"])
    twin.track_slips = 5
    m._home()
    assert marked(m) == (5, None)
    m.transfer(A, B)
    assert twin.offsets == {}


@pytest.mark.parametrize("switched_off", [False, True])
def test_a_home_that_never_found_the_track_switch_loses_the_calibration_at_once(switched_off):
    """The firmware counts it at the next `HOME`, but forgets it if the machine is switched off before that (ICD-03 section 4)."""
    twin, m, w, feed = calibrated_wall(["a"], columns=2)
    twin.fail_next("home", HOME_NO_TRIGGER_X)
    m.must_home = True
    with pytest.raises(Stop):
        m.intake(14)
    assert m.state == "FAULT" and m.fault == "home_failed" and marked(m) == (0, "track_not_found")
    if switched_off:
        twin.power_loss()
        m = Machine(twin, m.db)
        assert twin.track_slips == 0
    else:
        m.fault_cleared()
        assert twin.track_slips == 1
    asked = full_calibrations(m)
    m.intake(14)
    assert asked == [None] and marked(m) == (twin.track_slips, None) and catalog.diff(twin, m.db) == {}
    twin.fail_next("home", HOME_NO_TRIGGER)                       # the lift's switch says nothing about the track
    m.must_home = True
    with pytest.raises(Stop):
        m.transfer(14, 8)
    assert m.fault == "home_failed" and m.calibration_lost() is None


def test_a_cart_that_jams_in_a_job_is_calibrated_again_before_the_next_card():
    """The whole story on the twin: the cart jams on its way with a card, the motor loses two pole pairs and the bridge turns, the
    card is stripped off by the pocket's mouth; a person opens a cover, frees it and shuts the cover again."""
    twin, m, w, feed = calibrated_wall(["a", "b", "c", "d"], columns=2, seed=2)        # there the card is 3.9 mm off at the mouth, well past the 2.5 that strips it (T-0516)
    asked = full_calibrations(m)
    assert worst_mm(twin) < 0.5
    m.intake(14)
    m.hook = lambda at: twin.stall_track(2) if at == "photographed" else None
    with m.job():
        with pytest.raises(Stop) as stop:
            m.intake(17)
        assert stop.value.kind == "jam" and ("track_stall", None, ()) in twin.events and twin.track_slips == 0
        m.hook = lambda at: None
        assert worst_mm(twin) > 0.75                              # the budget for placing a card (ADR-0003)
        twin.open_cover(), m.cover_opened()
        twin.clear_jam(17, "top")
        twin.close_cover(), m.cover_closed()
        m.jam_cleared("top")
        assert m.state == "IDLE" and twin.track_slips == 1 and m.calibration_lost() and asked == []
        for pocket in (17, 14):
            m.intake(pocket)
    assert asked == [None] and marked(m) == (1, None) and worst_mm(twin) < 0.5
    assert catalog.diff(twin, m.db) == {} and m.suspect == set() and twin.count() == 4 and not twin.lost


def test_a_card_on_the_cup_waits_in_a_scratch_pocket_while_the_wall_is_calibrated():
    twin, m, w, feed = calibrated_wall(["a", "b", "c"], columns=2)
    m.intake(14)
    asked = full_calibrations(m)
    for move, dst in ((lambda: m.intake(17), 17), (lambda: m.transfer(14, m.output), m.output)):
        def jam(at):
            if at == "over_dst" and twin.held:
                m.hook = lambda at: None
                twin.stall_track(1, turn_mm=0.4)
                twin.fail_next("touch", "E_NOT_HOMED")            # any refusal that makes recovery send `HOME`, the card held
                twin._jams(-1)                                    # the move there was the one that jammed
        m.hook = jam
        before = len(asked)
        assert move()["dst"] == dst
        assert ("TO_DST", "calibration_lost_held", "TO_DST") in m.trace and asked[before:] == [None]
        places = [r[0] for r in m.db.execute("SELECT to_pocket FROM move_log ORDER BY seq DESC LIMIT 2")]
        assert places[0] == dst and places[1] in m.scratch
        assert catalog.diff(twin, m.db) == {} and m.suspect == set() and m.calibration_lost() is None
    assert twin.track_slips == 2


def test_a_card_on_the_cup_goes_where_it_was_going_when_no_scratch_pocket_is_free_of_doubt():
    twin, m, w, feed = calibrated_wall(["a"], columns=2)
    for p in m.scratch:
        m._mark(p, "user")
    m.intake(14)
    twin.load(feed, ["b"])
    m.hook = lambda at: at == "over_dst" and (setattr(m, "hook", lambda at: None), setattr(twin, "track_slips", 1),
                                              twin.fail_next("touch", "E_NOT_HOMED"))
    assert m.intake(14)["dst"] == 14 and m.calibration_lost() and catalog.diff(twin, m.db) == {}


def test_a_stall_the_idle_timeout_counted_is_found_before_the_next_pick():
    twin, m, w, feed = calibrated_wall(["a", "b"], columns=2)
    m.intake(14)
    asked = full_calibrations(m)
    twin.stall_track(1)
    twin.goto_pocket(14)
    twin.wait(P.IDLE_TIMEOUT_S + 1)
    assert twin.track_slips == 1 and not twin.homed and m.calibration_lost() is None
    m.intake(14)
    assert ("TO_SRC", "calibration_lost", "IDLE") in m.trace and asked == [None]
    assert catalog.diff(twin, m.db) == {} and worst_mm(twin) < 0.5


def test_the_service_calibrates_twice_by_itself_then_refuses_cards_until_a_person_asks():
    twin, m, w, feed = calibrated_wall(["a", "b"], columns=2)
    real, tried = m.calibrate, []

    def stops(pockets):
        tried.append(pockets)
        raise calibration.CalibrationStopped(9, "still wrong")
    m.calibrate = stops
    twin.track_slips = 1
    m._home()
    for n in (1, 2, 2):
        with pytest.raises(Stop) as stop:
            m.intake(14)
        assert stop.value.kind == "wall_uncalibrated" and m.state == "IDLE" and len(tried) == n
        assert m.trace[-1] == ("IDLE", "refused_calibration", "IDLE")
        assert m.wall_status()["calibration_lost"]["waits_for_person"] is (n == 2)
    assert twin.count() == 2 and "pocket 9" in m.calibration_error and not twin.held
    m.calibrate = real
    assert m.calibrate_wall() is not None and m.calibration_lost() is None
    assert m.intake(14)["dst"] == 14


def test_a_stall_during_the_calibration_is_found_by_the_next_home():
    """The number kept is the one read at the `HOME` the calibration began with."""
    twin, m, w, feed = calibrated_wall(["a"], columns=2)
    real = m.calibrate

    def jams(pockets):
        real(pockets)
        twin.stall_track(1)
        twin.goto_pocket(14)
    m.calibrate = jams
    m.calibrate_wall()
    assert m.calibration_lost() is None
    m.calibrate = real
    m._home()
    assert marked(m) == (0, "track_stalled")


# ---- when `HOME` is sent though nothing asks for it (section 15; T-0489) -----------------------------------------------

def homes(twin):
    """Record how many cards had been set down at each `HOME` from now on."""
    seen, real = [], twin.home

    def home():
        seen.append(sum(e[0] == "place" for e in twin.events) - before)
        real()
    before, twin.home = sum(e[0] == "place" for e in twin.events), home
    return seen


@pytest.mark.parametrize("dst, drawn_out", ((OUTPUT, True), (REJECT, True), (OUTPUT, False), (17, False)))
def test_a_jam_from_a_stalled_track_is_asked_about_once_wherever_it_was(dst, drawn_out):
    """T-0489: no cover comes off, so nothing but the answer itself makes the service send `HOME`. Before, the check of a tray that had
    been drawn out picked the card up, set it down in the same wrong place, and it jammed again (finding T-0420)."""
    twin, m, w, feed = calibrated_wall(["a", "b", "c"], columns=2)
    for _ in range(3):
        m.intake(14)
    asked = full_calibrations(m)
    twin.stall_track(3, turn_mm=0.2)                             # turned further, a bin of this wall is past what can be calibrated
    with pytest.raises(Stop) as stop:
        m.transfer(14, dst)
    assert stop.value.kind == "jam" and twin.pockets[dst].lodged and twin.track_slips == 0 and twin.track_off_mm
    sent = homes(twin)
    if drawn_out:
        twin.pull_tray(dst), m.tray_opened(dst)
    twin.clear_jam(dst, "top")
    if drawn_out:
        while not twin.push_tray(dst):
            pass
    m.jam_cleared("top")
    assert m.state == "IDLE" and sent == [0] and twin.track_slips == 1 and m.calibration_lost()
    assert sum(e[0] == "jam" for e in twin.events) == 1 and catalog.diff(twin, m.db) == {}
    m.transfer(14, dst)
    assert asked == [None] and sum(e[0] == "jam" for e in twin.events) == 1 and catalog.diff(twin, m.db) == {} and not twin.lost


def test_a_home_after_a_jam_that_fails_stops_the_machine_and_keeps_the_answer():
    twin, m = filed(["a", "b"])
    twin.force_next("jam")
    with pytest.raises(Stop):
        m.transfer(A, B)
    twin.clear_jam(B, "top")
    twin.fail_next("home", HOME_NO_TRIGGER)
    m.jam_cleared("top")
    assert m.state == "FAULT" and m.fault == "home_failed" and m._inflight() is None and B in m.suspect
    m.fault_cleared()
    assert m.state == "IDLE" and catalog.diff(twin, m.db) == {}


def test_a_home_is_sent_after_every_so_many_cards_but_not_to_find_the_feed_tray_empty(monkeypatch):
    monkeypatch.setattr(pickplace, "HOME_EVERY", 3)
    twin, m = setup([f"c{i}" for i in range(6)])
    sent = homes(twin)
    for _ in range(6):
        m.intake(A)
    assert sent == [3]
    with pytest.raises(Stop, match="input_empty"):
        m.intake(A)
    assert sent == [3]                                            # six cards since the start: owed, and only a look was left
    m.transfer(A, B)
    assert sent == [3, 6]
    m.must_home = True                                            # any other `HOME` starts the count afresh
    for _ in range(4):
        m.transfer(A, B)
    assert sent == [3, 6, 7, 10]


def test_a_new_pile_after_the_feed_tray_ran_empty_is_not_taken_for_an_empty_tray(monkeypatch):
    monkeypatch.setattr(pickplace, "HOME_EVERY", 2)
    twin, m = setup(["a", "b"])
    sent = homes(twin)
    m.intake(A), m.intake(A)
    twin.pull_tray(m.input), m.tray_opened(m.input)
    twin.load(m.input, ["c"])
    while not twin.push_tray(m.input):
        pass
    m.tray_closed(m.input)
    m.intake(A)
    assert sent == [2] and catalog.diff(twin, m.db) == {}


def test_a_double_is_sorted_out_before_the_home_that_is_owed(monkeypatch):
    monkeypatch.setattr(pickplace, "HOME_EVERY", 1)
    twin, m = setup(["a", "b", "c"])
    sent = homes(twin)
    twin.force_next("double")
    m.intake(A, B)
    assert sent == [] and m.moved >= 2 and catalog.diff(twin, m.db) == {} and m.suspect == set()
    m.intake(A, B)
    assert len(sent) == 1


# ---- a jam cleared on a tray that was put back (T-0364; STATE_MACHINE.md section 5, "Jam") ------------------------------------

def jammed_at(tray, dz, *, two=False, on_tray=0, restart=False, seed=1):
    """Cards filed, `on_tray` of them taken to `tray`, which was put back `dz` off, and the next one stuck in its mouth (`two`: with the
    card under it). `restart`: the service starts again before the person answers, and has forgotten every tray's height."""
    twin, m, w, feed = calibrated_wall(["a", "b", "c", "d", "e"], columns=2, seed=seed)
    for _ in range(5):
        m.intake(A)
    reseat(twin, m, tray, dz)
    for _ in range(on_tray):
        m.transfer(A, tray, "deliver")
    if two:
        twin.force_next("double")
    twin.force_next("jam")
    with pytest.raises(Stop) as stop:
        m.transfer(A, tray, "deliver")
    assert stop.value.kind == "jam" and m.suspect == {tray} and len(twin.pockets[tray].lodged) == 1 + two
    if restart:
        m = Machine(twin, m.db)
        assert m.state == "JAMMED"
    return twin, m


@pytest.mark.parametrize("on_tray, restart", ((0, False), (0, True), (1, True)))
@pytest.mark.parametrize("how", ("top", "out"))
@pytest.mark.parametrize("tray", (OUTPUT, REJECT))
@pytest.mark.parametrize("dz", (-0.45, -0.3, 0.0, 0.3, 0.45))
def test_a_jam_cleared_as_said_on_a_tray_put_back_off_leaves_no_doubt(dz, tray, how, on_tray, restart):
    twin, m = jammed_at(tray, dz, on_tray=on_tray, restart=restart)
    twin.clear_jam(tray, how)
    m.jam_cleared(how)
    assert m.state == "IDLE" and m._inflight() is None and m.suspect == set() and m.looking is None
    assert [d[0] for d in doubts(m)] == [tray] and catalog.diff(twin, m.db) == {}          # the jam's own mark, and no other
    assert not twin.held and not twin.pump
    m.transfer(A, tray, "deliver")                                # the tray's height is known again, and the next card is right
    m.transfer(tray, B)
    assert m.suspect == set() and [d[0] for d in doubts(m)] == [tray] and catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("how", ("top", "out"))
@pytest.mark.parametrize("tray", (OUTPUT, REJECT))
@pytest.mark.parametrize("dz", (-0.45, -0.3, 0.0, 0.3, 0.45))
def test_two_cards_in_the_mouth_of_a_tray_put_back_off_are_found(dz, tray, how):
    """The source is one card shorter than the move explains, whatever the tray reads: 0.3 mm low, two cards read as one."""
    twin, m = jammed_at(tray, dz, two=True)
    twin.clear_jam(tray, how)
    m.jam_cleared(how)
    wrong = set(catalog.diff(twin, m.db))
    assert m.state == "IDLE" and wrong == ({A, tray} if how == "top" else {A}) and m.suspect == wrong


@pytest.mark.parametrize("said, did", (("top", "out"), ("out", "top")))
@pytest.mark.parametrize("tray", (OUTPUT, REJECT))
@pytest.mark.parametrize("dz", (-0.45, -0.3, 0.0, 0.3, 0.45))
def test_a_wrong_answer_on_a_tray_put_back_off_is_found_by_a_try_to_pick(dz, tray, said, did):
    twin, m = jammed_at(tray, dz)
    twin.clear_jam(tray, did)
    m.jam_cleared(said)
    assert m.state == "IDLE" and m.suspect == {tray} == set(catalog.diff(twin, m.db))      # the source lost its one card


@pytest.mark.parametrize("seed", range(4))
@pytest.mark.parametrize("tray", (OUTPUT, REJECT))
def test_an_empty_tray_as_high_as_it_may_sit_is_still_tried(tray, seed):
    """0.5 mm high (TH-Y3's limit) and with the bay a little higher than drawn, an empty tray reads up to 0.65 mm: too high for a look, not for this."""
    twin, m = jammed_at(tray, 0.5, seed=seed)
    twin.clear_jam(tray, "out")
    m.jam_cleared("top")
    assert m.suspect == {tray}


@pytest.mark.parametrize("how", ("top", "out"))
@pytest.mark.parametrize("on_tray", (0, 2))
@pytest.mark.parametrize("dz", (-0.45, 0.0, 0.45))
def test_a_tray_taken_out_to_reach_the_stuck_card_is_a_new_seat(dz, on_tray, how):
    """The answer waits until the tray is in again. The cards that were on it are then looked at, as after any opening."""
    twin, m = jammed_at(OUTPUT, 0.0, on_tray=on_tray)
    twin.pull_tray(OUTPUT)
    with pytest.raises(Stop) as stop:
        m.jam_cleared(how)
    assert stop.value.kind == "tray_open" and m.state == "JAMMED" and m._inflight()
    twin.clear_jam(OUTPUT, how)
    reseat(twin, m, OUTPUT, dz)
    m.jam_cleared(how)
    assert m.state == "IDLE" and m.suspect == set() and catalog.diff(twin, m.db) == {} and not m.trays_open
    assert (m.db.execute("SELECT 1 FROM service_tray_look").fetchone() is not None) == (on_tray > 0)
    m.look_at_tray()
    if m.tray_items:                                              # it reads lower than it was: a tap, as for any tray (section 8)
        assert dz < 0 and on_tray
        m.tray_answered("put_back")
    m.transfer(A, OUTPUT, "deliver")
    assert m.suspect == set() and catalog.diff(twin, m.db) == {}


def test_a_tray_only_the_answer_finds_out_is_read_again_by_the_next_answer():
    """Nothing reads the switches while a jam waits: the answer does."""
    twin, m = jammed_at(OUTPUT, 0.0)
    twin.pull_tray(OUTPUT)
    twin.clear_jam(OUTPUT, "out")
    with pytest.raises(Stop):
        m.jam_cleared("out")
    assert m.trays_open == {OUTPUT}
    twin.push_tray(OUTPUT)
    m.jam_cleared("out")
    assert m.state == "IDLE" and m.trays_open == set() and m.suspect == set() and catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("dz", (-0.45, 0.0, 0.45))
def test_a_wrong_answer_on_a_tray_with_cards_is_asked_about_at_the_look(dz):
    """No try to pick tells three cards from two. After a restart the tray's own look is owed, against the pile it had."""
    twin, m = jammed_at(OUTPUT, dz, on_tray=2, restart=True)
    twin.clear_jam(OUTPUT, "out")
    m.jam_cleared("top")
    m.look_at_tray()
    assert OUTPUT in m.suspect or OUTPUT in m.tray_items


@pytest.mark.parametrize("how", ("top", "out"))
@pytest.mark.parametrize("on_tray", (1, 3))
@pytest.mark.parametrize("dz", (-0.45, 0.0, 0.45))
def test_a_card_stuck_in_the_tray_it_was_picked_from_and_the_tray_put_back_off(dz, on_tray, how):
    """The power goes over the retrieved tray; the person takes the tray out to free the card."""
    twin, m, w, feed = calibrated_wall(["a", "b", "c"], columns=2)
    for _ in range(3):
        m.intake(A)
    for _ in range(on_tray):
        m.transfer(A, OUTPUT, "deliver")
    cut_at(m, twin, "lifted")
    with pytest.raises(PowerCut):
        m.transfer(OUTPUT, B)
    m = Machine(twin, m.db)
    assert m.state == "JAMMED" and m._inflight()["at_pocket"] == OUTPUT
    twin.clear_jam(OUTPUT, how)
    reseat(twin, m, OUTPUT, dz)
    m.jam_cleared(how)
    assert m.state == "IDLE" and m.suspect == set() and catalog.diff(twin, m.db) == {}


@pytest.mark.parametrize("dz", (-0.45, 0.45))
def test_a_feed_tray_taken_out_to_free_a_card_is_not_doubted(dz):
    twin, m, w, tray = calibrated_wall(["a", "b"], columns=2)
    cut_at(m, twin, "lifted")
    with pytest.raises(PowerCut):
        m.intake(A)
    m = Machine(twin, m.db)
    assert m.state == "JAMMED" and m._inflight()["at_pocket"] == tray
    twin.clear_jam(tray, "top")
    reseat(twin, m, tray, dz)
    m.jam_cleared("top")
    assert m.state == "IDLE" and m.suspect == set()
    m.intake(A), m.intake(A)
    assert catalog.diff(twin, m.db) == {} and m._count(A) == 2


@pytest.mark.parametrize("fault", ("jam", "power", "error", "error and jam"))
@pytest.mark.parametrize("dz", (-0.3, 0.0))
def test_the_card_picked_up_to_check_a_tray_is_never_lost_from_the_catalog(dz, fault):
    """It sticks again on its way back, or the power goes, or a command fails, with that card on the cup."""
    twin, m = jammed_at(OUTPUT, dz)
    twin.clear_jam(OUTPUT, "top")
    once = []
    def hook(name):
        if name == "felt" and not once:
            once.append(1)
            if "jam" in fault:
                twin.force_next("jam")
            if fault == "jam":
                return
            if fault == "power":
                cut(twin)
            else:
                raise MotionError("Printer is not ready")
    m.hook = hook
    if fault == "power":
        with pytest.raises(PowerCut):
            m.jam_cleared("top")
        m = Machine(twin, m.db)
    else:
        m.jam_cleared("top")
    assert once and (m.state == "JAMMED") == (fault != "error")     # a cut drops it across the mouth
    if m.state == "JAMMED":                                       # and this time the person takes it
        twin.clear_jam(OUTPUT, "out")
        m.jam_cleared("out")
        assert m.state == "IDLE" and m._look_owed(OUTPUT)
        m.look_at_tray()                                          # empty: the card is checked out
        assert m._count(OUTPUT) == 0
    assert m.state == "IDLE" and catalog.diff(twin, m.db) == {} and not twin.lost


@pytest.mark.parametrize("dz", (-0.45, 0.0, 0.45))
def test_a_jam_from_a_tray_that_came_out_too_is_judged_by_the_tray_alone(dz):
    """From the retrieved tray to the reject tray, both forgotten by a restart: the source proves nothing. Only a height that agrees clears
    the reject tray after "pushed in"; the retrieved tray has its own look."""
    twin, m, w, feed = calibrated_wall(["a", "b"], columns=2)
    m.intake(A), m.intake(A)
    m.transfer(A, OUTPUT, "deliver")
    reseat(twin, m, REJECT, dz)
    twin.force_next("jam")
    with pytest.raises(Stop):
        m.transfer(OUTPUT, REJECT, "reject")
    m = Machine(twin, m.db)
    twin.clear_jam(REJECT, "top")
    m.jam_cleared("top")
    assert m.state == "IDLE" and catalog.diff(twin, m.db) == {} and m.suspect == (set() if dz == 0.0 else {REJECT})


def test_every_transition_the_model_takes_is_in_the_document_and_the_reverse():
    rows = spec_rows()
    assert len(rows) > 30
    seen = set(pickplace.SEEN)
    assert seen, "run the whole file: this test reads what the others did"
    assert seen - set(rows) == set(), "the model took a transition the document does not list"
    unexercised = {step for step, how in rows.items() if "not exercised" in how}
    if len(seen) > 30:                                            # only meaningful when the whole file ran
        assert set(rows) - seen == unexercised, "a documented transition was never taken, or is wrongly marked"
    known = "".join((Path(__file__).parent / f"{name}.py").read_text() for name in ("test_pickplace", "test_moonraker", "test_corrections", "test_photos", "test_focus")) + (Path(__file__).resolve().parents[2] / "simulation/twin/test_controller.py").read_text()
    cited = set(re.findall(r"`(test_\w+)`", (Path(__file__).parent / "STATE_MACHINE.md").read_text()))
    assert len(cited) > 25
    for name in cited:                                            # every test the document cites exists
        assert f"def {name}(" in known, name
