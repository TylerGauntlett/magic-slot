"""A list of cards cancelled on the way (T-0404): `POST /jobs/{id}/cancel`, "Stop after this card", pressed with a card in the air, in a
dig, in a delivery and with a card in scratch. The job ends `cancelled` with no dig half done; the same request brings the rest.

The card in the air always reaches its place first. What the job still does depends on whether it waits for a person: if not, it
empties scratch and takes an extra card (a double) back off the tray (`jobs.TIDY`); if so, it ends at once and the prompt stays open, and
the next request, or the service's own tidy-up a quiet minute later (T-0384), empties scratch. This is not the `FAULT` cause `cancelled`,
which is a call of the service's own that was cut off (`motion.Cancelled`) and which nothing a person can press leads to.
"""
from collections import Counter

import pytest

from harness import World, cancel_at
from test_e2e import CARDS, LEGS, THRESHOLD_RATES, carrying, on_the_tray, ready_for_a_list, the_same_request_brings_the_rest


def in_scratch(world: World) -> int:
    return sum(len(world.twin.pockets[p].stack) for p in world.m.scratch)


def cut_short(world: World, answer: dict, pressed: dict) -> list[tuple[int, int]]:
    """The job ended `cancelled`, and the card in the air reached its place. Returns the moves the job still made after that one."""
    assert (answer["state"], answer["stopped_because"]) == ("cancelled", "cancelled")
    made = world.moves_of(answer["job_id"])
    assert made[pressed["before"]] == pressed["move"] and not world.twin.lost
    return made[pressed["before"] + 1:]


@CARDS
@pytest.mark.parametrize("leg", LEGS)
def test_a_list_cancelled_with_a_card_in_the_air_sets_it_down_and_the_same_request_brings_the_rest(columns, leg, cards):
    world, deck = ready_for_a_list(columns, 13)
    pressed = cancel_at(world, "carrying", carrying(world, leg, cards))
    first = world.ask(deck)
    after = cut_short(world, first, pressed)
    assert in_scratch(world) == 0
    if cards == 1:
        assert not after
    if (leg, cards) == ("deliver", 2):                                  # the wanted card steps aside to scratch, the one under it goes to
        assert [(a in world.m.scratch, b in world.m.scratch) for a, b in after] == [(False, True), (False, False), (True, False)]     # storage, it goes back
    assert first["done"] == sum(on_the_tray(world).values())
    assert not on_the_tray(world) - deck                                # a double's extra card is not left there either
    assert 0 < sum((deck - on_the_tray(world)).values())                # it really was cut short
    the_same_request_brings_the_rest(world, deck, [])


def a_list_that_needs_scratch(columns) -> tuple[World, Counter]:
    """The bottom card of every storage pocket (`test_a_card_from_every_pocket_goes_by_way_of_scratch`)."""
    world = World(faults=THRESHOLD_RATES, seed=12, columns=columns)
    world.file([f"only-{i:03d}" for i in range(3 * len(world.storage))])
    world.repair()
    return world, Counter(s[0] for pid, s in world.twin.printings().items() if pid in world.storage)


@pytest.mark.parametrize("way", ["in", "out"])
def test_a_list_cancelled_with_a_card_in_scratch_empties_it_before_the_job_ends(columns, way):
    """`in`: pressed as a second card is on its way to scratch. `out`: as one is on its way back, with another still there."""
    world, deck = a_list_that_needs_scratch(columns)
    scratch = world.m.scratch
    pressed = cancel_at(world, "carrying", lambda src, dst: (dst if way == "in" else src) in scratch and in_scratch(world) > 0)
    first = world.ask(deck)
    after = cut_short(world, first, pressed)
    assert after and all(src in scratch and dst in world.storage for src, dst in after) and in_scratch(world) == 0
    the_same_request_brings_the_rest(world, deck, [])


@pytest.mark.parametrize("then", ["asked again", "left alone"])
def test_a_list_cancelled_while_a_person_is_needed_leaves_scratch_to_the_next_job(columns, then):
    """The second card into scratch jams in the pocket's mouth, and the person cancels before they see to it: the job ends at once with the
    prompt open and cards in scratch. The next request empties it, or the service does by itself."""
    world, deck = a_list_that_needs_scratch(columns)
    scratch = world.m.scratch

    def second_one_jams(src, dst):
        there = dst in scratch and in_scratch(world) > 0
        if there:
            world.twin.force_next("jam")
        return there
    pressed = cancel_at(world, "carrying", second_one_jams)
    first = world.ask(deck)
    assert (first["state"], first["stopped_because"]) == ("cancelled", "cancelled")
    assert world.m.state == "JAMMED" and not world.person.asked.get("jam") and len(world.moves_of(first["job_id"])) == pressed["before"]
    world.person.attend()
    assert in_scratch(world) > 0 and not world.verdict().undetected
    if then == "left alone":
        tidy = world.left_alone()
        assert (tidy["kind"], tidy["state"]) == ("tidy", "finished") and in_scratch(world) == 0
        assert world.left_alone() is None
    the_same_request_brings_the_rest(world, deck, [])
