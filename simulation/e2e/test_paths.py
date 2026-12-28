"""Paths the first scenarios never took (T-0176): a real suspect pocket repaired, an `E_` refusal, a `FAULT` and its
recovery, `PARK`, the idle timeout, and `SET_POCKET_OFFSET`.

The review of T-0045 found the suite proved "the catalog is right" but hardly "a mismatch is reported": with
`Machine._mark` made a no-op, 20 of 21 tests still passed [measured: T-0176 session]. Each scenario here makes the
catalog really wrong in some pocket, or makes the service stop, and asserts that the service said so (the pocket is
suspect, or the state is `FAULT`), that a person or the repair job put it right, and that the catalog then equals the
twin. `coverage.py` lists what every ICD gets from the suite as a whole.

The service has no park job and no calibration job yet (lane `app`). Where a scenario needs `PARK` or
`SET_POCKET_OFFSET`, `World.park()` and `World.set_pocket_offset()` send them through the service's own `motion.Link`,
as such a job would.

Every rate, limit and wait is `[assumed]` (simulation/twin/params.py); nothing here is measured on a machine.
"""
import pytest

from harness import P, World, printings_for
from pickplace import PICK_ATTEMPTS, Stop
from report import storage_cards
from test_e2e import filed_world, settled
from twin import HOME_NO_TRIGGER, LOST_COMMS, NO_TRIGGER

QUIET = P.FaultRates()          # no random faults: each scenario forces exactly the one it is about


def _stacked(world: World, n: int = 3) -> list[int]:
    """Storage pockets holding at least `n` cards, fullest first."""
    return sorted((p for p in world.storage if world.m._count(p) >= n), key=lambda p: -world.m._count(p))


# ---- a real suspect pocket, three ways --------------------------------------------------------------------------

def test_a_card_moved_by_hand_is_caught_where_the_machine_touches(columns):
    """Unclear source: a person takes the top card of pocket a and drops it on pocket b, telling no one. The catalog is
    now wrong in both. The service can only find out where it touches: a retrieval from a finds a one card short,
    marks it and stops (b is still wrong and unknown, the honest limit); the next card filed into b finds b one card
    high and marks it. The repair job re-verifies both, finds the card in b, and the catalog equals the twin."""
    world = filed_world(columns, 21, QUIET, cards=120)
    a, b = _stacked(world)[:2]
    card = world.twin.pockets[a].stack.pop()
    world.twin.pockets[b].stack.append(card)                         # ground truth only: the service was not told
    assert world.verdict().undetected == {a, b}                      # wrong, and nobody knows yet
    with pytest.raises(Stop) as stop:
        world.m.retrieve(world.m._top(a))
    assert stop.value.kind == "suspect" and a in world.m.suspect
    assert world.verdict().undetected == {b}                          # b is found only when the machine touches it
    world.person.fill_feed(printings_for(1, 210))
    world.m.intake(b, None)
    assert b in world.m.suspect
    v = world.verdict()
    assert v.wrong and v.ok, f"undetected: {sorted(v.undetected)}"
    settled(world)
    assert {a, b} <= set(world.repairs)


def test_a_jam_cleared_with_the_wrong_answer_is_marked_and_repaired(columns):
    """A card jams in a pocket mouth; the person takes it out but presses "pushed it onto the stack". The service's
    check touch disagrees with the answer, so the pocket stays suspect (and the source with it); the repair job finds
    the card is not there and the catalog lists it missing."""
    world = filed_world(columns, 22, QUIET, cards=120)
    src, dst = _stacked(world)[0], next(p for p in world.storage if world.m._count(p) == min(map(world.m._count, world.storage)))
    world.twin.force_next("jam")
    with pytest.raises(Stop) as stop:
        world.m.transfer(src, dst)
    assert stop.value.kind == "jam" and world.m.state == "JAMMED"
    world.twin.clear_jam(dst, "out")                                 # the card leaves the machine in a hand
    world.m.jam_cleared("top")                                       # … and the wrong button
    assert world.m.state == "IDLE" and dst in world.m.suspect
    v = world.verdict()
    assert v.ok, f"undetected: {sorted(v.undetected)}"
    world.repair()
    assert dst in world.repairs
    v = world.verdict()
    assert not v.wrong and not v.suspect


def test_a_double_the_service_cannot_confirm_stays_suspect_until_repaired(columns):
    """Two cards come up on a transfer between storage pockets. The service catches the pair one card high at the
    destination and goes back to the source to confirm (`_confirm_double`), but the firmware refuses that move with
    `E_NOT_HOMED` (injected: ICD-03 section 3 a). Nothing is in flight, so the service homes and leaves both pockets
    suspect; the repair job settles them."""
    world = filed_world(columns, 23, QUIET, cards=120)
    src = _stacked(world, 3)[0]
    dst = min((p for p in world.storage if p != src), key=world.m._count)
    real = world.m._confirm_double

    def confirm(*args, **kwargs):
        world.twin.fail_next("goto_pocket", "E_NOT_HOMED")
        return real(*args, **kwargs)

    world.m._confirm_double = confirm
    world.twin.force_next("double")
    world.m.transfer(src, dst)
    world.m._confirm_double = real
    assert world.events("double") == 1
    assert ("CONFIRM", "motion_error", "RECOVER") in world.m.trace
    assert {src, dst} <= world.m.suspect and world.m.state == "IDLE"
    v = world.verdict()
    assert v.wrong and v.ok, f"undetected: {sorted(v.undetected)}"   # really wrong, and reported
    settled(world)
    assert {src, dst} <= set(world.repairs)


@pytest.mark.parametrize("job", ["filing", "reverify"])
def test_one_card_that_only_read_high_is_not_catalogued_twice(columns, job):
    """T-0403. Both touches as one card is set down read a card too high (planted between the twin and the service; the
    stack is right). The service takes the card to a second pocket as if it were the upper of two, touches the first again,
    finds it as high as before, and moves the card's row: no card appears in the catalog that does not exist."""
    world = filed_world(columns, 27, QUIET, cards=40)
    m, real, high = world.m, world.m._read_touch, {"left": 2}

    def read(pocket):
        measured = real(pocket)
        if world.twin.held and high["left"] and pocket not in m.trays:
            high["left"] -= 1
            return measured + P.CARD_THICKNESS_MM
        return measured

    known = lambda: m.db.execute("SELECT COUNT(*) FROM card").fetchone()[0]
    m._read_touch = read
    if job == "filing":
        world.file(printings_for(3, 270))
        assert known() == 43
    else:
        pocket = _stacked(world, 1)[0]
        m._mark(pocket, "user")
        world.repair()
        assert known() == 40 and world.repairs == [pocket]
    assert high["left"] == 0 and not world.events("double")
    v = world.verdict()
    assert not v.wrong and v.lost is None and not v.suspect
    assert not m.db.execute("SELECT 1 FROM missing").fetchone()


# ---- FAULT and its recovery ------------------------------------------------------------------------------------

@pytest.mark.parametrize("cause", ["switch_failed", "link_lost"])
def test_a_fault_with_a_card_on_the_cup_is_recovered_after_a_person_looks(columns, cause):
    """With a card on the cup: the cup switch never trips on the place (Klipper's "No trigger", no EXPECT sent, so the
    switch has failed: ICD-03 section 3 b), or Moonraker stops answering (the service's own timeout, T-0149). The
    service stops in `FAULT` with the cause, the pump on and the journal kept; a person says it is fixed; recovery
    homes and carries the card on to where it was going."""
    world = filed_world(columns, 24, QUIET, cards=20)
    world.person.fill_feed(printings_for(3, 240))
    twin, fired = world.twin, {"n": 0}

    def hook(name):
        if name == "lifted" and world.m.state == "GRIP" and not fired["n"]:
            fired["n"] = 1
            if cause == "switch_failed":
                twin.fail_next("touch", NO_TRIGGER)
            else:
                real = twin.goto_pocket

                def no_answer(*args, **kwargs):
                    twin.goto_pocket = real
                    raise TimeoutError("Moonraker did not answer in 30 s")
                twin.goto_pocket = no_answer

    world.m.hook = hook
    dst, alt = world.filing_pockets()
    with pytest.raises(Stop) as stop:
        world.m.intake(dst, alt)
    world.m.hook = lambda name: None
    assert stop.value.kind == "fault" and fired["n"]
    assert world.m.state == "FAULT" and world.m.fault == cause
    assert twin.held and twin.pump and world.m._inflight() is not None  # card kept on the cup, journal kept
    world.person.attend()                                             # a person looks, says it is fixed
    assert world.m.state == "IDLE" and not twin.held
    assert ("FAULT", "person_repaired", "RECOVER") in world.m.trace
    settled(world)
    assert world.m.db.execute("SELECT COUNT(*) FROM placement").fetchone()[0] == 21


@pytest.mark.parametrize("where", [("gripped", "lift"), ("carrying", "goto_station"), ("over_dst", "touch"),
                                   ("photographed", "stop")], ids=["grip", "travel", "place", "stop_now"])
def test_a_firmware_shutdown_mid_cycle_ends_in_fault_and_a_restart_recovers(columns, where):
    """The firmware shuts down under a command of an intake (the twin's own `fail_next(command, LOST_COMMS)`, ICD-03
    section 3 c), or a person presses Stop now (`Machine.stop`, ICD-04 `POST /stop`): the pump stops and the card
    drops. The service reads the state, stops in `FAULT` (`shutdown` or `stopped`) with nothing more sent; a person says
    it is fixed; recovery sends `firmware_restart`, reads `ready`, homes and looks for the card (T-0184). The catalog
    then equals the twin and filing goes on."""
    world = filed_world(columns, 27, QUIET, cards=20)
    world.person.fill_feed(printings_for(3, 270))
    twin, point, command = world.twin, *where

    def hook(name):
        if name == point:
            world.m.hook = lambda name: None
            if command == "stop":
                world.m.stop()
            else:
                twin.fail_next(command, LOST_COMMS)

    world.m.hook = hook
    # Into the two-column starter: recovery touches the destination before the wall is counted again, and Klipper
    # holds an uncounted wall to the starter (ICD-03, T-0223). Counting first inside recovery is T-0233's.
    dst = min((p for p in world.storage if p < 24 and p not in world.m.suspect), key=lambda p: (world.m._count(p), p))
    with pytest.raises(Stop) as stop:
        world.m.intake(dst, None)
    cause = "stopped" if command == "stop" else "shutdown"
    assert stop.value.kind == "fault" and world.m.state == "FAULT" and world.m.fault == cause
    assert twin.state == "shutdown" and not twin.held and world.m._inflight() is not None
    world.person.attend()
    assert world.m.state == "IDLE" and twin.state == "ready" and world.events("firmware_restart") == 1
    assert ("FAULT", "person_repaired", "RECOVER") in world.m.trace
    for _ in range(10):                                              # what is left on the feed pile
        dst, alt = world.filing_pockets()
        try:
            world.m.intake(dst, alt)
        except Stop as again:
            if again.kind == "input_empty":
                break
            world.person.attend()
    assert not twin.pockets[world.m.input].stack
    settled(world)


def test_the_board_s_usb_cable_out_mid_cycle_holds_the_card_until_it_is_back(columns):
    """The board's USB cable comes out with a card over its destination (`Twin.unplug_usb`, ICD-03 section 3 c; T-0381). The board
    kept its power: the card stays on the cup through the fault and through a person who answers too early (Klipper then looks for
    its board, and reads `error`). With the cable back, `restart` reaches the board, the card drops and recovery finds it."""
    world = filed_world(columns, 28, QUIET, cards=20)
    world.person.fill_feed(printings_for(3, 280))
    twin, m = world.twin, world.m
    m.pause = twin.wait

    def hook(name):
        if name == "over_dst":
            m.hook = lambda name: None
            twin.unplug_usb()

    m.hook = hook
    dst = min((p for p in world.storage if p < 24 and p not in m.suspect), key=lambda p: (m._count(p), p))   # as above
    with pytest.raises(Stop) as stop:
        m.intake(dst, None)
    assert stop.value.kind == "fault" and m.fault == "shutdown" and twin.held and twin.pump
    m.fault_cleared()
    assert m.state == "FAULT" and m.fault == "shutdown" and "Unable to connect" in m.fault_message
    assert twin.state == "error" and twin.held and twin.pump
    twin.plug_in_usb()
    world.person.attend()
    assert m.state == "IDLE" and twin.state == "ready" and not twin.held
    assert world.events("firmware_restart") == 1 and world.events("restart") == 1
    settled(world)


# ---- PARK, the idle timeout, SET_POCKET_OFFSET -----------------------------------------------------------------------

def test_park_then_the_idle_timeout_then_the_next_job_homes_first(columns):
    """At the end of a job the head is parked (`PARK`); left alone for the idle timeout, the firmware switches the
    motors off (ICD-03 section 4); the next job finds the axes not homed and sends `HOME` before anything moves."""
    world = filed_world(columns, 25, QUIET, cards=10)
    world.park()
    assert world.twin.x_mm == 0.0 and world.twin.level == P.BLOCKS_HIGH - 1 and world.twin.homed
    world.twin.wait(P.IDLE_TIMEOUT_S + 1.0)
    assert not world.twin.homed and world.events("idle_off") == 1
    filed = world.file(printings_for(3, 250))
    assert filed == 3 and world.twin.homed                           # only HOME sets it again
    settled(world)


def test_a_misplaced_bin_jams_until_its_offset_is_set(columns):
    """A bin sits 3.0 mm off its drawn centre along X (inside SET_POCKET_OFFSET's ±3.0 mm, beyond the 2.5 mm lead-in
    [assumed: params.Params.lead_in_mm]): placing into it jams. Calibration stores the offset (`SET_POCKET_OFFSET`,
    ICD-03 section 6); every place after that goes in."""
    world = filed_world(columns, 26, QUIET, cards=10)
    pocket = min(world.storage, key=world.m._count)
    world.twin.misplaced[pocket] = (3.0, 0.0)
    jams = 0
    world.person.fill_feed(printings_for(4, 260))
    for _ in range(4):
        try:
            world.m.intake(pocket, None)
        except Stop as stop:                                         # the person attends
            if stop.kind == "input_empty":
                break
            jams += stop.kind == "jam"
            world._stopped(stop)
    assert jams >= 1
    world.repair()
    world.set_pocket_offset(pocket, 3.0, 0.0)
    before = world.events("jam")
    world.person.fill_feed(printings_for(6, 261))
    for _ in range(6):
        world.m.intake(pocket, None)
    assert world.events("jam") == before
    settled(world)


def test_home_that_fails_after_the_idle_timeout_faults_and_recovers(columns):
    """The motors were released on idle; the next job's `HOME` cannot find a switch (Klipper's "No trigger on
    stepper_z after full movement", ICD-03 section 3 b). The service stops in `FAULT` (`home_failed`) before anything moves; a person
    looks, says it is fixed; recovery homes and filing carries on."""
    world = filed_world(columns, 27, QUIET, cards=10)
    world.twin.wait(P.IDLE_TIMEOUT_S + 1.0)
    world.twin.fail_next("home", HOME_NO_TRIGGER)
    world.person.fill_feed(printings_for(3, 270))
    dst, alt = world.filing_pockets()
    with pytest.raises(Stop) as stop:
        world.m.intake(dst, alt)
    assert stop.value.kind == "fault" and world.m.fault == "home_failed"
    world.person.attend()
    assert world.m.state == "IDLE" and world.twin.homed
    for _ in range(3):
        dst, alt = world.filing_pockets()
        world.m.intake(dst, alt)
    settled(world)
    assert world.m.db.execute("SELECT COUNT(*) FROM placement").fetchone()[0] == 13


def test_a_pick_that_keeps_missing_marks_its_pocket(columns):
    """The cup comes up empty from a storage pocket on every attempt. The service gives up, marks the pocket
    `pick_failed` (it cannot tell a missed card from a missing one) and stops; the repair job re-verifies it."""
    world = filed_world(columns, 28, QUIET, cards=120)
    src = _stacked(world)[0]
    dst = min((p for p in world.storage if p != src), key=world.m._count)
    for _ in range(PICK_ATTEMPTS):
        world.twin.force_next("missed")
    with pytest.raises(Stop) as stop:
        world.m.transfer(src, dst)
    assert stop.value.kind == "missed" and src in world.m.suspect
    settled(world)
    assert src in world.repairs


def test_a_blocked_destination_is_marked_and_the_card_goes_to_the_reject_tray(columns):
    """A card on the cup stops on something in a pocket's mouth, twice. The service marks the pocket `obstructed` and
    sets the card down on the reject tray instead; the repair job re-verifies the pocket."""
    world = filed_world(columns, 29, QUIET, cards=120)
    src = _stacked(world)[0]
    dst = min((p for p in world.storage if p != src), key=world.m._count)
    world.twin.force_next("blocked")
    world.twin.force_next("blocked")
    world.m.transfer(src, dst)
    assert dst in world.m.suspect and world.events("blocked") == 2
    assert len(world.twin.pockets[world.m.reject].stack) == 1
    settled(world)
    assert dst in world.repairs
