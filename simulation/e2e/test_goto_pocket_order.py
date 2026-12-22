"""GOTO_POCKET's answers that differed between the twin and machine.cfg (T-0279), and a wall count straight after an offset.

Found by the review of T-0264 with the real Klipper: with the head down and an id no wall has, machine.cfg answers
`E_UNKNOWN_POCKET` (`_GOTO` looks at the id before the head) where the twin said `E_HEAD_DOWN`; and machine.cfg carried
out GOTO_POCKET to the photo station's two grid positions (7, and the camera bay 1), where there is no floor to touch.
Since T-0313 both refuse those two with the id. Each command goes through the service's own `motion.Link`, as a job
with that bug would send it, so it lands in the scenario's stream, and `simulation/klipper/replay.py` holds Klipper to the same answer, name and
text, on the same line. Every number is the `[assumed]` twin's (`simulation/twin/params.py`).
"""
from harness import P
from test_e2e import as_full_as_the_mvp, filed_world
from test_offsets_before_a_count import LARGEST, answer
from test_refusals import QUIET, carry_on, where


def test_with_the_head_down_an_id_no_wall_has_is_unknown_before_the_head_is_looked_at(columns):
    world = filed_world(columns, 38, QUIET, cards=as_full_as_the_mvp(20, columns))
    link, twin = world.m.twin, world.twin
    pocket = min(world.storage, key=world.m._count)
    link.goto_pocket(pocket)
    link.touch()
    before = where(twin)
    for pocket_id in (0, LARGEST + 1):
        assert answer(link.goto_pocket, pocket_id) == ("E_UNKNOWN_POCKET", ""), pocket_id
    station, bay = twin.layout.station                           # no pockets either: refused with the ids (T-0313)
    assert answer(link.goto_pocket, station) == ("E_UNKNOWN_POCKET", "")
    assert answer(link.goto_pocket, bay) == ("E_UNKNOWN_POCKET", "the camera bay has no floor")
    # A pocket some wall has: the head first, whether it is on this wall or past it (2 and 3 columns).
    for pocket_id in (max(world.storage), LARGEST):
        assert answer(link.goto_pocket, pocket_id) == ("E_HEAD_DOWN", ""), pocket_id
    assert where(twin) == before
    link.lift()
    assert answer(link.goto_pocket, LARGEST + 1) == ("E_UNKNOWN_POCKET", "")
    carry_on(world, 4, 380)


def test_goto_pocket_refuses_the_stations_two_positions(columns):
    """T-0313. Neither the photo station nor the camera bay under it has a floor: GOTO_POCKET answers CAL_TOUCH's texts and
    nothing moves, before the wall is counted and after, empty and with a card held. GOTO_STATION still goes."""
    world = filed_world(columns, 39, QUIET, cards=as_full_as_the_mvp(20, columns))
    link, twin = world.m.twin, world.twin
    station, bay = twin.layout.station

    def both_refused():
        before = where(twin)
        assert answer(link.goto_pocket, station) == answer(link.cal_touch, station, 0.0, 0.0) == ("E_UNKNOWN_POCKET", "")
        assert (answer(link.goto_pocket, bay) == answer(link.cal_touch, bay, 0.0, 0.0)
                == ("E_UNKNOWN_POCKET", "the camera bay has no floor"))
        assert where(twin) == before and not twin.probe_locked

    both_refused()
    link.goto_station()
    both_refused()
    assert twin.at_station
    twin.power_loss()
    assert answer(link.goto_pocket, station) == ("E_NOT_HOMED", "")
    link.home()
    both_refused()                                               # before a count
    link.measure_wall()
    pocket = next(p for p in world.storage if twin.pockets[p].stack)
    link.goto_pocket(pocket)
    link.touch()
    link.grip()
    link.lift()
    assert twin.held
    both_refused()                                               # with a card on the cup: it stays there
    link.goto_pocket(pocket)
    link.touch()
    link.release()
    link.lift()
    for position in (station, bay):
        assert f"GOTO_POCKET POCKET={position}\n" in world.stream.text()
    carry_on(world, 4, 390)


def test_a_wall_count_straight_after_home_and_a_stored_offset_keeps_the_clock(columns):
    """`HOME; SET_POCKET_OFFSET; MEASURE_WALL`, as a calibration job may send them. SAVE_VARIABLE lets Klipper flush its
    steps, which put 0.252 s into the replay's clock until `_SIM_CLOCK` took its first reading after a `G4 P0`; the
    machine's search is no longer. The replay's `clock` kind checks it on this stream."""
    world = filed_world(columns, 40, QUIET, cards=as_full_as_the_mvp(8, columns))
    link, twin = world.m.twin, world.twin
    pocket = min(world.storage)
    twin.power_loss()
    link.home()
    link.set_pocket_offset(pocket, *twin.offsets.get(pocket, (0.0, 0.0)))
    link.measure_wall()
    assert twin.wall_columns == columns
    lines = [line for line in world.stream.text().splitlines() if not line.startswith("_SIM_S")]
    i = max(n for n, line in enumerate(lines) if line == "MEASURE_WALL")
    assert lines[i - 3] == "HOME" and lines[i - 2].startswith("SET_POCKET_OFFSET ") and lines[i - 1] == "_SIM_CLOCK"
    carry_on(world, 4, 400)
