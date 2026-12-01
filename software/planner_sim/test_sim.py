"""Tests for the retrieval simulator. Run: python3 -m pytest software/planner_sim"""
import copy
import random

import pytest

from sim import Wall, build, single_card_moves


def stack_wall(stacks, depth=10, placement="balanced"):
    """A wall with the given stacks (bottom first)."""
    wall = Wall(pockets=len(stacks), depth=depth, placement=placement)
    for p, stack in enumerate(stacks):
        for c in stack:
            wall._push(p, c)
    wall.moves = 0
    return wall


def test_top_card_is_one_move():
    wall = stack_wall([[1, 2, 3], []])
    assert wall.retrieve([3], "restore") == 1
    assert wall.stacks[0] == [1, 2]


def test_restore_costs_2k_plus_1_and_keeps_order():
    wall = stack_wall([[1, 2, 3, 4, 5], []])
    assert wall.retrieve([2], "restore") == 2 * 3 + 1
    assert wall.stacks == [[1, 3, 4, 5], []]
    assert wall.scratch_stacks == [[], []]


def test_relocate_costs_k_plus_1_and_moves_cards_away():
    wall = stack_wall([[1, 2, 3, 4, 5], []])
    assert wall.retrieve([2], "relocate") == 3 + 1
    assert wall.stacks == [[1], [5, 4, 3]]


def test_relocate_falls_back_to_scratch_when_no_storage_space():
    wall = stack_wall([[1, 2, 3], [4, 5, 6]], depth=3)
    assert wall.retrieve([1], "relocate") == 2 * 2 + 1
    assert wall.stacks == [[2, 3], [4, 5, 6]]


def test_batch_takes_all_targets_of_a_pocket_in_one_dig():
    wall = stack_wall([[1, 2, 3, 4, 5, 6], []])
    # targets 2 and 5: non-targets above the deepest target are 3, 4, 6
    assert wall.retrieve([2, 5], "restore") == 2 * 3 + 2
    assert wall.stacks[0] == [1, 3, 4, 6]


def test_batch_never_buries_a_pending_target_when_it_can_avoid_it():
    wall = stack_wall([[1, 20, 21, 22], [2, 30], []])
    moves = wall.retrieve([1, 2], "relocate")
    # pocket 1 is cheapest (1 dig + 1 deliver), then pocket 0 (3 digs + 1 deliver)
    assert moves == 2 + 4
    # 30 went to the empty pocket, not on top of pocket 0 where target 1 was still waiting
    assert wall.stacks == [[], [22, 21], [30, 20]]


def test_closed_form_matches_simulation():
    rng = random.Random(1)
    for dig in ("restore", "relocate"):
        for placement in ("sequential", "balanced"):
            wall = build(pockets=8, depth=20, cards=120, placement=placement, seed=3)
            for card in rng.sample(range(120), 25):
                trial = copy.deepcopy(wall)
                assert trial.retrieve([card], dig) == single_card_moves(wall, card, dig)


@pytest.mark.parametrize("dig", ["restore", "relocate"])
@pytest.mark.parametrize("placement", ["sequential", "balanced", "returns-pocket"])
def test_cards_are_conserved_and_capacity_respected(dig, placement):
    wall = build(pockets=10, depth=20, cards=170, placement=placement, seed=5)
    rng = random.Random(7)
    present = set(range(170))
    for _ in range(30):
        deck = rng.sample(sorted(present), 12)
        wall.retrieve(deck, dig)
        present -= set(deck)
        assert wall.count() == len(present)
        assert set(wall.where) == present
        assert all(len(s) <= wall.depth for s in wall.stacks)
        assert all(not s for s in wall.scratch_stacks)
        for c in deck:                      # the deck comes back
            wall.intake(c, is_return=True)
        present |= set(deck)
    for p, stack in enumerate(wall.stacks):
        assert all(wall.where[c] == p for c in stack)


def test_sequential_fills_one_pocket_before_the_next():
    wall = build(pockets=4, depth=10, cards=25, placement="sequential")
    assert [len(s) for s in wall.stacks] == [10, 10, 5, 0]


def test_balanced_keeps_heights_within_one():
    wall = build(pockets=4, depth=10, cards=26, placement="balanced")
    heights = [len(s) for s in wall.stacks]
    assert max(heights) - min(heights) <= 1


def test_returns_pocket_keeps_returned_cards_together():
    wall = build(pockets=5, depth=10, cards=20, placement="returns-pocket")
    assert [len(s) for s in wall.stacks[3:]] == [0, 0]
    deck = [0, 1, 2, 3]
    wall.retrieve(deck, "restore")
    for c in deck:
        wall.intake(c, is_return=True)
    assert sorted(wall.stacks[3] + wall.stacks[4]) == deck
    # a returned deck sitting alone on the return pockets comes back out with no digging
    assert wall.retrieve(deck, "restore") == len(deck)


def test_full_wall_rejects_intake():
    wall = build(pockets=2, depth=3, cards=6, placement="balanced")
    with pytest.raises(RuntimeError):
        wall.intake(99)
