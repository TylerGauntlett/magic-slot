"""The twin and an ICD-05 catalog together: intake, dig, and what each fault does to the catalog.

On the enclosed machine, named explicitly (T-0091). One test at the end is pinned to the open wall on purpose.
Test names here are cited by software/service/STATE_MACHINE.md; do not rename one without changing it there."""
import pytest

import catalog
import movetime as M
import params as P
from controller import Controller, Fault
from soak import run_soak
from twin import Twin

L = P.ENCLOSED_LAYOUT
A, B = 21, 31                    # storage pockets on the top level, where the trays, the scratch pockets and the station are:
                                 # no level change, so a move costs exactly `seconds_per_move`
LOW = 15                         # a storage pocket on the bottom level
INPUT, OUTPUT, SCRATCH = 10, 11, 8       # ICD-01 section 3: feed tray, retrieved tray, first scratch pocket


def setup(cards, noise=0.0, **options):
    twin = Twin(params=P.Params(faults=P.FaultRates(), touch_noise_mm=noise), layout=L)
    twin.load(INPUT, cards)
    return twin, Controller(twin, **options)


def test_schema_and_replay_come_from_the_icd():
    twin, c = setup([])
    assert c.db.execute("SELECT COUNT(*), SUM(role = 'storage') FROM pocket").fetchone() == (34, 29)   # no row for the station
    assert (c.input, c.output, c.scratch) == (INPUT, OUTPUT, [SCRATCH, SCRATCH + 1])
    assert catalog.replay(c.db) == {}


def test_intake_files_cards_and_the_catalog_matches():
    twin, c = setup(["a", "b", "c"])                # "c" is on top of the input stack
    ids = [c.intake(A) for _ in range(3)]
    assert ids == [1, 2, 3]
    assert catalog.believed_printings(c.db) == {A: ["c", "b", "a"]} == twin.printings()
    assert catalog.diff(twin, c.db) == {}
    kinds = c.db.execute("SELECT kind, from_pocket, to_pocket FROM move_log").fetchall()
    assert kinds == [("intake", None, A)] * 3       # ICD-05 3.2: the input pocket is never a from_pocket


def test_dig_delivers_the_card_and_restores_the_rest():
    twin, c = setup(["a", "b", "c", "d"])
    for _ in range(4):
        c.intake(A)                                 # A is now d, c, b, a from the bottom
    target = c.db.execute("SELECT card_id FROM card_identity WHERE scryfall_id = 'c'").fetchone()[0]
    before = twin.clock_s
    assert c.retrieve(target) == 5                  # 2 cards above: 2 out, 1 delivered, 2 back
    assert twin.printings() == {A: ["d", "b", "a"], OUTPUT: ["c"]}
    assert catalog.diff(twin, c.db) == {}
    a, s, o = twin.pockets[A], twin.pockets[SCRATCH], twin.pockets[OUTPUT]
    pos = lambda p: (*p.xyz[:2], p.level)
    t = P.CARD_THICKNESS_MM                         # five card moves, each priced from where the head is and the stack heights
    want = (M.card_move_s(pos(a), pos(s), 4 * t, 0, start=pos(a)) + M.card_move_s(pos(a), pos(s), 3 * t, t, start=pos(s))
            + M.card_move_s(pos(a), pos(o), 2 * t, 0, start=pos(s), dst_floor_rise_mm=o.floor_mm - P.POCKET_FLOOR_MM)   # onto a tray
            + M.card_move_s(pos(s), pos(a), 2 * t, t, start=pos(o)) + M.card_move_s(pos(s), pos(a), t, 2 * t, start=pos(a)))
    assert twin.clock_s - before == pytest.approx(want)
    reasons = [r[0] for r in c.db.execute("SELECT reason FROM move_log WHERE kind = 'transfer'")]
    assert reasons == ["dig", "dig", "deliver", "restore", "restore"]
    assert c.suspect == set()


def test_dig_from_the_bottom_level_changes_level_eight_times_and_takes_longer():
    """Scratch and the retrieved tray are on the top level, so the same dig from a bottom-level pocket goes through
    the well on 8 of its 10 travels. The count comes from the layout; how many seconds it costs is [assumed] speeds."""
    def dig(pocket):
        twin, c = setup(["a", "b", "c", "d"])
        for _ in range(4):
            c.intake(pocket)
        target = c.db.execute("SELECT card_id FROM card_identity WHERE scryfall_id = 'c'").fetchone()[0]
        before, trips = twin.clock_s, twin.well_trips
        assert c.retrieve(target) == 5
        assert twin.printings() == {pocket: ["d", "b", "a"], OUTPUT: ["c"]} and catalog.diff(twin, c.db) == {}
        return twin.clock_s - before, twin.well_trips - trips
    top_s, top_trips = dig(A)
    low_s, low_trips = dig(LOW)
    assert (top_trips, low_trips) == (0, 8)
    assert low_s > top_s


def test_missed_pick_is_retried_and_the_catalog_stays_right():
    twin, c = setup(["a", "b"])
    twin.force_next("missed")
    c.intake(A)
    assert c.retries == 1 and catalog.diff(twin, c.db) == {}


def test_repeated_misses_stop_the_job_without_logging():
    twin, c = setup(["a"])
    for _ in range(3):
        twin.force_next("missed")
    with pytest.raises(Fault) as e:
        c.intake(A)
    assert e.value.kind == "missed"
    assert c.db.execute("SELECT COUNT(*) FROM move_log").fetchone()[0] == 0
    assert catalog.diff(twin, c.db) == {}


def test_empty_pocket_is_reported():
    twin, c = setup([])
    with pytest.raises(Fault) as e:
        c.intake(A)
    assert e.value.kind == "empty"


def test_jam_stops_the_job_until_a_person_clears_it():
    twin, c = setup(["a", "b"])
    c.intake(A)
    twin.force_next("jam")
    with pytest.raises(Fault) as e:
        c.intake(A)
    assert e.value.kind == "jam" and e.value.pocket_id == A
    assert catalog.believed_printings(c.db) == {A: ["b"]}     # the jammed move is not in the log yet
    with pytest.raises(Fault):                                # and the pocket cannot be used meanwhile
        c.transfer(A, B)
    twin.clear_jam(A, "top")
    c.jam_cleared()
    assert catalog.diff(twin, c.db) == {}


def test_unchecked_double_pick_corrupts_the_catalog_silently():
    twin, c = setup(["a", "b", "c"], check_height=False)
    twin.force_next("double")
    c.intake(A)                                               # takes c and b; the camera sees b
    assert catalog.diff(twin, c.db) == {A: (["b"], ["b", "c"])}
    assert c.suspect == set()                                 # nothing noticed: this is the top risk


def test_source_height_finds_a_double_pick_one_visit_late():
    twin, c = setup(["a", "b", "c", "d"], check_height_on_place=False)
    c.intake(A)                                               # d; also gives the input pocket a known height
    twin.force_next("double")
    c.intake(A)                                               # c and b go together
    assert catalog.diff(twin, c.db) and c.suspect == set()    # wrong, and not yet noticed (ADR-0002 D3)
    c.intake(B)                                               # next touch of the input: one card too low
    assert INPUT in c.suspect
    c.sweep()
    assert set(catalog.diff(twin, c.db)) <= c.suspect         # every wrong pocket is now marked


def test_place_height_finds_a_double_pick_before_the_next_move():
    twin, c = setup(["a", "b", "c", "d"])
    c.intake(A)
    twin.force_next("double")
    c.intake(A)
    assert c.suspect == {A}                                   # two cards landed where one was expected


def test_camera_in_transit_finds_a_double_pick_from_storage():
    twin, c = setup(["a", "b", "c"], check_height=False, verify_in_transit=True)
    for _ in range(3):
        c.intake(A)                                           # A is c, b, a from the bottom
    twin.force_next("double")
    c.transfer(A, B)                                          # catalog expects "a"; the camera sees "b" under it
    assert c.suspect == {A, B}                                # the source, and where its card went


def test_camera_in_transit_cannot_see_a_double_of_the_same_printing():
    twin, c = setup(["a", "a", "a"], check_height=False, verify_in_transit=True)
    for _ in range(3):
        c.intake(A)
    twin.force_next("double")
    c.transfer(A, B)
    assert c.suspect == set() and catalog.diff(twin, c.db)


@pytest.mark.parametrize("seed", range(5))
def test_soak_no_fault_goes_unnoticed(seed):
    twin, c, stopped = run_soak(seed)
    assert twin.count() == 300                                # no card created or destroyed
    kinds = [e[0] for e in twin.events]
    assert kinds.count("double") > 0 and kinds.count("missed") > 0
    c.sweep()
    wrong = set(catalog.diff(twin, c.db))
    assert wrong, "with doubles at 1 % the catalog should have gone wrong somewhere"
    assert wrong <= c.suspect                                 # but never without the pocket being marked


def test_a_card_from_a_suspect_pocket_makes_its_destination_suspect():
    twin, c = setup(["a", "b"])
    c.intake(A); c.intake(A)
    c.suspect.add(A)
    c.transfer(A, B)
    assert B in c.suspect


def test_noisy_touch_raises_false_alarms_on_a_faultless_machine():
    """The height check compares two touches, so its noise is sqrt(2) x the touch noise. See the finding."""
    def false_alarms(noise):
        total = 0
        for seed in range(5):
            twin = Twin(params=P.Params(faults=P.FaultRates(), seed=seed, touch_noise_mm=noise), layout=L)
            twin.load(INPUT, ["x"] * 100)
            c = Controller(twin)
            for i in range(100):
                c.intake((19, 20, 21, 31, 32)[i % 5])         # five storage pockets on the top level
            assert catalog.diff(twin, c.db) == {}             # nothing is actually wrong
            total += len(c.suspect)
        return total
    assert false_alarms(0.02) == 0
    assert false_alarms(0.05) > 0


def test_open_wall_intake_reads_the_card_without_a_station():
    """Pinned to the open wall on purpose: the controller's branch for a layout with no station, which
    software/service still relies on until T-0092. Delete with `P.OPEN_WALL_LAYOUT`."""
    twin = Twin(params=P.Params(faults=P.FaultRates(), touch_noise_mm=0.0), layout=P.OPEN_WALL_LAYOUT)
    twin.load(1, ["a", "b"])
    c = Controller(twin)
    assert (c.input, c.output, c.scratch) == (1, 2, [13, 14])
    c.intake(15); c.intake(15)
    assert twin.printings() == {15: ["b", "a"]} and catalog.diff(twin, c.db) == {}
    assert [e[0] for e in twin.events].count("level_change") == 1     # only the first move down from HOME's top level


def test_the_second_touch_rule_cuts_false_alarms_and_needs_no_lift():
    """STATE_MACHINE.md section 1 in the reference controller (T-0104, from T-0090): a first disagreement is touched
    again with ICD-03's back-off TOUCH, compared with the same stored height. No faults, so every alarm is false."""
    from soak import run_soak
    one = sum(run_soak(s, cards=100, noise=0.05, faults=P.FaultRates())[1].alarms for s in range(3))
    two = [run_soak(s, cards=100, noise=0.05, faults=P.FaultRates(), second_touch=True)[1] for s in range(3)]
    assert sum(c.retouches for c in two) > 0
    assert sum(c.alarms for c in two) < one / 3
    for c in two:
        assert catalog.diff(c.twin, c.db) == {}
