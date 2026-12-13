"""The wall changes while a collection is in it, end to end (T-0229; ADR-0027 sections 3 and 6; T-0170's events).

Two scenarios at four columns, the widest wall a starter serves:

1. **A column added mid-collection.** Three columns are filed into; a person adds the fourth ("Add a column", the cap
   off, the bin on, the cap back). The service homes, counts four columns, calibrates and checks the new one, and
   filing carries on into it.
2. **A middle column taken off and put back.** Four columns are filed into; a person takes column 2 off (the last one
   is pushed up against the rest) and tells the app which column went; the catalog follows the shifted column and the
   taken column's cards wait as not connected. Later the person puts it back, at the right-hand end as ADR-0027 section
   3 adds every column.

After each, every card the catalog files is where the twin has it (`settled`), every card is still found by the
app's lookup, and one card from every column is retrieved to the tray. The streams go through Klipper by the replay
like every other scenario's, the cover loop's edges included (`_SIM_BUTTON`), and each `MEASURE_WALL` is timed against
Klipper's planner (`_SIM_CLOCK`). Every rate and time is `[assumed]`.
"""
from harness import P, THRESHOLD_RATES, World, printings_for
from test_e2e import settled

import wall  # noqa: E402  (software/service is on the path through harness)

QUIET = P.FaultRates()


def every_card_found(world: World) -> int:
    """Every catalogued card in a storage pocket is where the twin has it, and the app's lookup finds each printing."""
    rows = world.m.db.execute(
        "SELECT p.card_id, p.pocket_id, i.scryfall_id FROM placement p JOIN card_identity i ON i.card_id = p.card_id "
        "JOIN pocket k ON k.pocket_id = p.pocket_id WHERE k.role = 'storage'").fetchall()
    truth = world.twin.printings()
    for card, pocket, printing in rows:
        assert printing in truth.get(pocket, []), (card, pocket, printing)
        assert world.card_of(printing) is not None, printing
    return len(rows)


def retrieve_one_per_column(world: World) -> list[int]:
    """One card from every column the wall has, delivered to the retrieved tray (left there, as the other scenarios do)."""
    got = []
    for c in range(world.twin.wall.columns):
        row = world.m.db.execute(
            "SELECT p.card_id FROM placement p JOIN pocket k ON k.pocket_id = p.pocket_id "
            "WHERE k.role = 'storage' AND k.column_no = ? ORDER BY p.pocket_id, p.position DESC LIMIT 1", (c,)).fetchone()
        assert row, f"no card filed in column {c}"
        assert world.retrieve(row[0]) is not None
        assert row[0] in {c for (c,) in world.m.db.execute("SELECT card_id FROM placement WHERE pocket_id = ?", (world.m.output,))}
        got.append(c)
    return got


def test_a_column_added_mid_collection_is_counted_checked_and_filed_into():
    world = World(faults=THRESHOLD_RATES, seed=60, columns=3)
    first = printings_for(60, 600)
    world.file(first)
    before = dict(world.m.db.execute("SELECT card_id, pocket_id FROM placement"))

    _, notice = world.change_wall(world.twin.add_column)
    assert notice["event"] == "more" and notice["added"] == [3]
    assert world.twin.wall.columns == 4 and world.twin.wall_columns == 4 and world.m.wall_known
    assert wall.states(world.m.db) == {0: "ready", 1: "ready", 2: "ready", 3: "ready"}
    moved = {c: p for c, p in world.m.db.execute("SELECT card_id, pocket_id FROM placement") if c in before}
    assert moved == before                                        # no filed card changed pocket id (ICD-05 3.2)

    world.file(printings_for(60, 601))
    new = set(wall.column_pockets(3))
    assert any(world.m._count(p) for p in new), "nothing was filed into the new column"
    settled(world)
    assert every_card_found(world) >= 100
    assert retrieve_one_per_column(world) == [0, 1, 2, 3]
    settled(world)
    kinds = [e[0] for e in world.twin.events]
    assert kinds.count("cover_opened") == kinds.count("cover_closed") == 1
    assert "_SIM_BUTTON BUTTON=cover_loop STATE=1" in world.stream.text()


def test_a_middle_column_taken_off_and_put_back_keeps_every_card():
    world = World(faults=QUIET, seed=61, columns=4)
    assert world.file(printings_for(90, 610)) == 90
    columns_before = {c: n for c, n in world.m.db.execute(
        "SELECT k.column_no, COUNT(*) FROM placement p JOIN pocket k ON k.pocket_id = p.pocket_id "
        "WHERE k.role = 'storage' GROUP BY k.column_no")}
    assert set(columns_before) == {0, 1, 2, 3}
    in_two = {c for (c,) in world.m.db.execute(
        "SELECT p.card_id FROM placement p JOIN pocket k ON k.pocket_id = p.pocket_id WHERE k.column_no = 2")}

    taken, notice = world.change_wall(lambda: world.twin.remove_column(2))
    assert notice["absent"] == [3] and notice["ask_which"] == [2, 3]
    shifted = world.m.column_answer("taken", 2)                   # the person says column 2 went
    assert shifted == wall.column_pockets(2)
    assert world.m.check_columns() == [] and not world.m.suspect
    assert world.m.wall_status()["not_connected"] == len(in_two)  # the taken column's cards wait at the absent end
    assert world.twin.wall.columns == 3 and world.twin.wall_columns == 3
    settled(world)
    assert retrieve_one_per_column(world) == [0, 1, 2]           # column 2 now holds what was column 3

    world.file(printings_for(20, 611))                            # the collection grows meanwhile, on three columns
    _, notice = world.change_wall(lambda: world.twin.add_column(taken))
    assert notice["returned"] == [3] and wall.states(world.m.db)[3] == "ready" and not world.m.suspect
    assert world.twin.wall.columns == 4 and world.twin.wall_columns == 4
    assert world.m.wall_status()["not_connected"] == 0
    settled(world)
    assert every_card_found(world) >= 90
    assert retrieve_one_per_column(world) == [0, 1, 2, 3]
    settled(world)
    kinds = [e[0] for e in world.twin.events]
    assert kinds.count("cover_opened") == kinds.count("cover_closed") == 2
