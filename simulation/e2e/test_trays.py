"""The front trays in a person's hands (T-0397): a tray pulled out under a card on its way there (`TRAY_HELD`, T-0377), Stop now
while the card waits, a reject tray emptied, or partly emptied, and its cards fed in again (T-0382), and a retrieved tray that does not
hold what the catalog says (T-0404).

`Person.attend` leaves a tray under a held card out for longer than the firmware's idle timeout, so each stream has the wait in
it: `simulation/klipper/replay.py` runs machine.cfg's own idle script there (`_SIM_IDLE`) and fails unless the motors stay on
(`_SIM_STILL_ON`), or if that script names the pump or the valve. What a tray sliding out under the cup does to a real card is the bench's, not the twin's.
"""
import pytest

from harness import P, World, pull_tray_at
from pickplace import Stop
from test_e2e import a_deck, exactly, filed_world, settled

QUIET = P.FaultRates()
TRAYS = ("retrieved", "reject")


def unread(world: World, *which: int) -> None:
    """The camera cannot read the `which`th cards shown to it from now on (0 is the next)."""
    twin, real, seen = world.twin, world.twin.visible_printing, []

    def visible_printing():
        seen.append(1)
        return None if len(seen) - 1 in which else real()
    twin.visible_printing = visible_printing


def cards_known(world: World) -> int:
    """Cards the catalog believes exist: in the machine, out, or missing."""
    return world.m.db.execute("SELECT (SELECT COUNT(*) FROM placement) + (SELECT COUNT(*) FROM checkout) + (SELECT COUNT(*) FROM missing)").fetchone()[0]


def send_to(world: World, tray: str):
    """(the tray's pocket, what makes the service carry a card to it, the card's printing)."""
    if tray == "retrieved":
        card = world.twin.pockets[max(world.storage, key=world.m._count)].stack[-1].printing
        return world.m.output, lambda: world.ask({card: 1}), card
    unread(world, 0)
    return world.m.reject, lambda: world.file(["read", "never read"]), "never read"


@pytest.mark.parametrize("point", ["carrying", "over_dst"])
@pytest.mark.parametrize("tray", TRAYS)
def test_a_tray_pulled_under_a_card_on_its_way_there_gets_the_card_once_it_is_in(columns, tray, point):
    world = filed_world(columns, 31, QUIET, cards=20)
    known = cards_known(world)
    pocket, go, card = send_to(world, tray)
    pulled = pull_tray_at(world, pocket, point)
    start = world.twin.clock_s
    job = go()
    assert pulled == [point] and world.person.asked["held tray"] == 1 and world.stops == {"tray_held": 1}
    assert world.events("idle_held") == 1 and world.events("idle_off") == 0        # the timeout passed; the motors stayed on
    assert world.twin.clock_s - start > P.IDLE_TIMEOUT_S and world.twin.homed
    assert [c.printing for c in world.twin.pockets[pocket].stack] == [card] and not world.twin.lost and not world.events("jam")
    if tray == "retrieved":
        assert (job["state"], job["stopped_because"], job["done"]) == ("finished", "delivered", 1)
        exactly(world, {card: 1})
    else:
        assert cards_known(world) == known + 2 and not world.twin.pockets[world.m.input].stack
    assert ("TRAY_HELD", "tray_seated", "TO_DST") in world.m.trace
    settled(world)


@pytest.mark.parametrize("shut", ["before", "after"])
@pytest.mark.parametrize("tray", TRAYS)
def test_stop_now_with_a_card_over_an_open_tray_leaves_it_loose_in_the_bay(columns, tray, shut):
    """The card falls into the bay, in no pocket. `shut`: the tray, before or after the person says the fault is cleared. Either way
    the service finds the card at neither end and asks for it; the person takes it out of the bay and feeds it in."""
    world = filed_world(columns, 32, QUIET, cards=20)
    m, twin = world.m, world.twin
    known = cards_known(world)
    pocket, _, card = send_to(world, tray)
    pull_tray_at(world, pocket, "carrying")
    if tray == "reject":
        world.person.fill_feed([card])
    with pytest.raises(Stop) as stop:
        m.retrieve(m._top(max(world.storage, key=m._count))) if tray == "retrieved" else m.intake(*world.filing_pockets())
    assert stop.value.kind == "tray_held" and twin.held
    m.stop()
    assert [c.printing for c in twin.lost] == [card] and not twin.pockets[pocket].lodged
    if shut == "before":
        assert twin.push_tray(pocket)
    m.fault_cleared()
    assert m.state == "LOOSE" and not world.events("jam")
    v = world.verdict()
    assert not v.wrong and not v.suspect
    assert v.lost == (None if tray == "retrieved" else ([], [card]))    # missing in the catalog, unless it never got that far
    m.loose_resolved()
    if shut == "before":
        twin.pull_tray(pocket)                                    # to reach into the bay
    back = [twin.lost.pop().printing]
    assert twin.push_tray(pocket)
    world.file(back)
    assert cards_known(world) == known + (tray == "reject") and m._count(pocket) == 0
    settled(world)
    assert not m.db.execute("SELECT 1 FROM missing").fetchone()


@pytest.mark.parametrize("pile, seen", [("one more", False), ("one fewer", False), ("one fewer", True)],
                         ids=["one more, found by touch", "one fewer, found by touch", "one fewer, tray seen out"])
def test_a_retrieved_tray_that_is_not_the_list_is_emptied_and_every_card_comes_back(columns, pile, seen):
    """A hand put a card on the delivered pile, or took one off. `seen`: the service saw the tray out, looks and asks. If not, the next card
    it brings reads at the wrong height, and the tray is in doubt. The person never says that a wrong pile is right: they empty the tray,
    feed the cards in again, and the same list comes out whole. (One card more on a tray that was seen out is not noticed: it is less than
    a tray's height moves by at a seating, `Machine._look`. Such a pile is right again once it is emptied.)"""
    world = filed_world(columns, 35, QUIET, cards=60)
    m, twin, person = world.m, world.twin, world.person
    known, deck = cards_known(world), a_deck(world, 35, 6)
    world.ask(deck)
    exactly(world, deck)
    twin.pull_tray(m.output)
    if seen:
        m.tray_opened(m.output)
    if pile == "one more":
        twin.load(m.output, ["never filed"])
        kept = []
    else:
        kept = [twin.pockets[m.output].stack.pop().printing]
    while not twin.push_tray(m.output):
        pass
    if seen:
        m.tray_closed(m.output)
        assert [i["kind"] for i in world.attention()] == ["retrieved_tray_not_empty"]
    more = deck + a_deck(world, 36, 3)
    answer = world.ask(more)
    assert (answer["state"], answer["stopped_because"]) == ("finished", "unavailable") and not world.verdict().undetected
    assert (m.output in m.suspect) is not seen and person.asked.get("wrong pile", 0) == seen
    world.repair()
    v = world.verdict()
    assert not v.wrong and v.lost is None and not v.suspect and not person.in_hand
    assert person.asked["wrong pile"] == 1 and person.asked.get("doubted tray", 0) == (not seen) and "tray question" not in person.asked
    world.file(kept)                                              # the one they had taken
    assert cards_known(world) == known + (pile == "one more") == twin.count()
    assert world.bring(more)[-1]["stopped_because"] == "delivered"
    exactly(world, more)
    settled(world)


def reject_three(world: World) -> int:
    """On the reject tray, bottom first: a card never read, a read one whose pocket was blocked twice, another never read. Returns
    the read one's `card_id`."""
    m = world.m
    unread(world, 0, 2)
    world.person.fill_feed(["blank 2", "known", "blank 1"])       # the last is on top: it goes first
    m.intake(*world.filing_pockets())
    dst, _ = world.filing_pockets()
    world.twin.force_next("blocked"), world.twin.force_next("blocked")
    read = m.intake(dst, None)["card_id"]
    m.intake(*world.filing_pockets())
    assert [c.printing for c in world.twin.pockets[m.reject].stack] == ["blank 1", "known", "blank 2"]
    assert m._top(m.reject) != read and m.db.execute("SELECT scryfall_id FROM card_identity WHERE card_id = ?", (read,)).fetchone() == ("known",)
    return read


def where(world: World, printing: str) -> list[int]:
    """Every card the catalog has by this printing, wherever it is."""
    return [c for (c,) in world.m.db.execute("SELECT card_id FROM card_identity WHERE scryfall_id = ?", (printing,))]


def test_a_reject_tray_emptied_and_fed_in_again_has_every_card_once(columns):
    world = filed_world(columns, 33, QUIET, cards=20)
    known, read = cards_known(world), reject_three(world)
    m = world.m
    taken = world.person.empty_tray(m.reject)
    assert taken == ["blank 1", "known", "blank 2"] and m._count(m.reject) == 0 and not m.tray_items
    assert cards_known(world) == known + 1                        # the unread two are written off, the read one is checked out
    kinds = [k for (k,) in m.db.execute("SELECT kind FROM move_log WHERE reason = 'taken'")]
    assert sorted(kinds) == ["checkout", "remove", "remove"]
    world.file(taken)
    assert cards_known(world) == known + 3 and where(world, "known") == [read]
    assert len(where(world, "blank 1")) == len(where(world, "blank 2")) == 1
    settled(world)


def test_a_reject_tray_partly_emptied_holds_intake_until_it_is_settled(columns):
    """The person takes one of three and feeds it in: it may be any of them, so no card is taken in until the tray is empty."""
    world = filed_world(columns, 34, QUIET, cards=20)
    known, read = cards_known(world), reject_three(world)
    m = world.m
    taken = world.person.empty_tray(m.reject, take=1)
    assert taken == ["blank 2"] and m.tray_items[m.reject]["cards_estimate"] == 2 and m._count(m.reject) == 3
    asked = lambda: [i["kind"] for i in world.attention() if i["kind"] != "suspect_pocket"]      # that one is the blocked pocket's
    assert asked() == ["reject_tray_not_empty"] and m.reject not in m.suspect
    world.person.fill_feed(taken)
    for _ in range(2):
        with pytest.raises(Stop) as stop:
            m.intake(*world.filing_pockets())
        assert (stop.value.kind, stop.value.pocket, m.state) == ("tray_unsettled", m.reject, "IDLE")
    assert world.twin.pockets[m.input].stack and cards_known(world) == known + 3
    rest = world.person.empty_tray(m.reject)
    assert rest == ["blank 1", "known"] and not m.tray_items and asked() == []
    world.file(rest)                                              # on the feed tray with the one that waited
    assert cards_known(world) == known + 3 and where(world, "known") == [read]
    settled(world)
