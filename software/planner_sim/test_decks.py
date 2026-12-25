"""Tests of the deck planner (T-0062): copy choice, station visits, scratch roles, filing order, timing."""
from collections import Counter

import pytest

import decks as D
import movetime as M

DECKS = D.real_decks()


@pytest.fixture(scope="module")
def names():
    return D.collection(DECKS, 2465, seed=0)


def test_the_three_real_decks_are_whole():
    assert set(DECKS) == {"draconic_dissent", "exit_from_exile", "first_flight"}
    for name, deck in DECKS.items():
        assert sum(deck.values()) == 100, name
        assert max(n for card, n in deck.items() if card not in D.BASICS) == 1, name     # Commander: singleton but basics


def test_the_collection_holds_every_deck_with_spare_copies(names):
    have = Counter(names)
    assert len(names) == 2465
    for deck in DECKS.values():
        assert all(have[n] >= k for n, k in deck.items())
    assert sum(1 for k in have.values() if k > 1) > 300                    # many names come in several copies
    assert D.collection(DECKS, 2465, seed=0) == names                       # deterministic


def test_copy_choice_never_digs_more_than_taking_the_first_copy(names):
    for deck in DECKS.values():
        wall = D.make_wall(names, "returns")
        first, best = wall.choose(deck, "first"), wall.choose(deck, "best")
        assert wall.dig_cost(best) <= wall.dig_cost(first)
        assert Counter(n for s in wall.spots.values() for u, n in s.stack if u in best) == deck


def test_copy_choice_prefers_two_wanted_cards_in_one_pocket():
    wall = D.DeckWall()
    a, b = wall.storage[:2]
    # pocket a: A at the bottom, B above it, then 3 others; pocket b: a second A under 2 others
    wall.spots[a].stack = [(0, "A"), (1, "B"), (2, "x"), (3, "x"), (4, "x")]
    wall.spots[b].stack = [(5, "A"), (6, "y"), (7, "y")]
    wall.where = {u: p for p in (a, b) for u, _ in wall.spots[p].stack}
    deck = Counter({"A": 1, "B": 1})
    # taking B alone costs 3; with A from pocket b it is 3 + 2 = 5; with A from under B it is 3 + 0 = 3
    assert wall.choose(deck, "best") == {0, 1} and wall.dig_cost({0, 1}) == 3


def test_relocate_and_restore_move_counts_are_the_closed_forms(names):
    deck = DECKS["first_flight"]
    for dig, per in (("relocate", 1), ("restore", 2)):
        wall = D.make_wall(names, "returns", D.ROLES_SCRATCH_EACH_LEVEL)
        before = wall.names()
        r = D.pull(wall, deck, "best", dig)
        assert r["moves"] == per * r["planned_dig"] + 100
        assert wall.names() + Counter(n for _, n in wall.spots[wall.out].stack) == before     # no card lost or made


def test_relocate_keeps_cards_on_their_level_and_out_of_the_returns_pockets(names):
    wall = D.make_wall(names, "returns", D.ROLES_SCRATCH_EACH_LEVEL)
    start = {u: p for u, p in wall.where.items()}
    D.pull(wall, DECKS["draconic_dissent"], "best", "relocate")
    moved = [(start[u], p) for u, p in wall.where.items() if u in start and p != start[u] and p != wall.out]
    assert moved and all(p not in wall.returns for _, p in moved)
    same = sum(wall.spots[a].level == wall.spots[b].level for a, b in moved)
    assert same / len(moved) > 0.95


def test_station_checks_photograph_every_delivered_card_and_cost_time(names):
    deck = DECKS["exit_from_exile"]
    plain, checked = D.make_wall(names, "returns"), D.make_wall(names, "returns")
    a, b = D.pull(plain, deck), D.pull(checked, deck, verify=True)
    assert a["photos"] == 0 and b["photos"] == 100 and a["moves"] == b["moves"] and b["s"] > a["s"]


def test_one_scratch_pocket_per_level_cuts_level_changes_on_a_restore_dig(names):
    deck = DECKS["first_flight"]
    on_top = D.pull(D.make_wall(names, "returns", D.ROLES_SCRATCH_ON_TOP), deck, "best", "restore")
    each = D.pull(D.make_wall(names, "returns", D.ROLES_SCRATCH_EACH_LEVEL), deck, "best", "restore")
    assert each["level_changes"] * 5 < on_top["level_changes"]


def test_a_move_costs_what_the_twin_says(names):
    wall = D.make_wall(names[:300], "balanced")
    src = max(wall.storage, key=lambda p: len(wall.spots[p].stack))
    a, b = wall.spots[src], wall.spots[wall.out]
    want = M.card_move_s(a.pos, b.pos, len(a.stack) * 0.305, 0.0, start=wall.head, station=wall.station, dst_floor_rise_mm=b.rise)
    wall.move(src, wall.out, station=True)
    assert wall.clock_s == pytest.approx(want) and wall.photos == 1


def test_top_first_filing_fills_the_top_level_to_the_line_first():
    wall = D.DeckWall()
    wall.load([f"c{i}" for i in range(300)], "top-first")
    top = [p for p in wall.storage if wall.spots[p].level == wall.top]
    bottom = [p for p in wall.storage if wall.spots[p].level != wall.top]
    assert all(len(wall.spots[p].stack) == 0 for p in bottom) and sum(len(wall.spots[p].stack) for p in top) == 300


def test_a_returned_deck_goes_to_the_returns_pockets_and_comes_back_without_digging(names):
    deck = DECKS["draconic_dissent"]
    wall = D.make_wall(names, "returns", D.ROLES_SCRATCH_EACH_LEVEL)
    D.pull(wall, deck, verify=True)
    wall.return_deck("returns")
    wall.file([f"n{i}" for i in range(200)], "returns")
    again = D.pull(wall, deck, verify=True)
    assert again["moves"] == 100 and again["planned_dig"] == 0
