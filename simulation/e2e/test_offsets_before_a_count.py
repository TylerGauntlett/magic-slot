"""SET_POCKET_OFFSET and CAL_TOUCH past the starter before a wall count and past a counted wall (T-0264).

machine.cfg (since T-0224) takes SET_POCKET_OFFSET for every id of the largest wall a starter serves (ids 1 to 48) until
`MEASURE_WALL` counts the wall, and then only the counted wall's ids: it moves nothing, so no X limit holds it. CAL_TOUCH
moves, so it is held by X as GOTO_POCKET is: before a count to the two-column starter ("MEASURE_WALL first"), after one
to the counted wall ("beyond the measured wall"); an id past 48 is a bare `E_UNKNOWN_POCKET`. Until T-0264 the twin took
only its own wall's ids for SET_POCKET_OFFSET at any time and gave its refusals texts the firmware does not.

Each command here goes through the service's own `motion.Link`, as a calibration job with that mistake would send it,
and lands in the scenario's stream. The replay (`simulation/klipper/replay.py`) then holds Klipper with machine.cfg to
the twin's answer on every line: carried out by both, or refused by both with the same name **and the same text**
(`; text:` on each `_SIM_STEP`, its `text` kind). Every number is the `[assumed]` twin's (`simulation/twin/params.py`).
"""
import pytest

from harness import P
from test_e2e import as_full_as_the_mvp, filed_world
from test_refusals import NOT_MEASURED, QUIET, carry_on, where
from twin import MotionError

PAST_THE_WALL = "beyond the measured wall"      # machine.cfg `_GOTO` and `CAL_TOUCH`'s text after a count
LARGEST = P.COLUMNS_MAX * P.POSITIONS_PER_COLUMN  # 48: the largest wall a starter serves (machine.cfg `wall_max`)
STARTER = P.COLUMNS_MIN * P.POSITIONS_PER_COLUMN  # 24: the starter's last id


def answer(call, *args) -> tuple[str, str] | None:
    """Send one command; None if carried out, else (name, text) as machine.cfg would raise them."""
    try:
        call(*args)
    except MotionError as err:
        return err.code, err.detail
    return None


def test_offsets_and_touches_past_the_starter_before_a_count_and_past_a_counted_wall(columns):
    world = filed_world(columns, 36, QUIET, cards=as_full_as_the_mvp(20, columns))
    link, twin = world.m.twin, world.twin
    edge = columns * P.POSITIONS_PER_COLUMN               # this wall's last id
    kept = dict(twin.offsets)

    def same(p):                                           # an offset the twin already holds: storing it changes nothing
        return (p, *kept.get(p, (0.0, 0.0)))

    twin.power_loss()
    link.home()
    assert twin.wall_columns == 0                         # uncounted: the firmware forgot the wall

    # Before a count. SET_POCKET_OFFSET takes the largest wall's ids, even past this wall (at two columns, 25 to 48).
    before = where(twin)
    for p in (STARTER + 1, edge, LARGEST):
        assert answer(link.set_pocket_offset, *same(p)) is None, p
    assert answer(link.set_pocket_offset, *same(LARGEST + 1)) == ("E_UNKNOWN_POCKET", "")
    # CAL_TOUCH is held to the starter by X, as GOTO_POCKET is; past 48 it is no id at all.
    for p in (STARTER + 1, LARGEST):
        assert answer(link.cal_touch, p, 0.0, 0.0) == ("E_UNKNOWN_POCKET", NOT_MEASURED), p
    assert answer(link.cal_touch, LARGEST + 1, 0.0, 0.0) == ("E_UNKNOWN_POCKET", "")
    assert where(twin) == before                          # nothing moved
    near = min(p for p in world.storage if twin.pockets[p].column < P.COLUMNS_MIN)
    link.goto_pocket(near)                                # the starter is reached uncounted (and the replay's MEASURE_WALL
    link.park()                                           # clock starts from a move, not straight after SAVE_VARIABLE:
                                                          # see finding T-0264, "Surprises")
    link.measure_wall()
    assert twin.wall_columns == columns

    # After the count: this wall's ids and no more.
    before = where(twin)
    assert answer(link.set_pocket_offset, *same(edge)) is None
    past = ("E_UNKNOWN_POCKET", "")                       # SET_POCKET_OFFSET's refusal has no text
    assert answer(link.set_pocket_offset, *same(edge + 1)) == past
    touch_past = ("E_UNKNOWN_POCKET", "" if edge == LARGEST else PAST_THE_WALL)
    assert answer(link.cal_touch, edge + 1, 0.0, 0.0) == touch_past
    if edge < LARGEST:
        assert answer(link.cal_touch, LARGEST, 0.0, 0.0) == ("E_UNKNOWN_POCKET", PAST_THE_WALL)
    assert where(twin) == before

    assert {p: twin.offsets[p] for p in kept} == kept     # nothing the job had stored was changed
    carry_on(world, 4, 360)                               # and the service files on, the catalog held


@pytest.mark.parametrize("columns", [P.COLUMNS_MIN])
def test_the_stream_carries_each_refusals_text_for_the_replay(columns):
    """The stream holds each refusal's text where the replay reads it (`; text:` on the `_SIM_STEP`), bare ones empty."""
    world = filed_world(columns, 37, QUIET, cards=as_full_as_the_mvp(8, columns))
    link, twin = world.m.twin, world.twin
    twin.power_loss()
    link.home()
    for call, args in ((link.cal_touch, (STARTER + 1, 0.0, 0.0)), (link.set_pocket_offset, (LARGEST + 1, 0.0, 0.0))):
        with pytest.raises(MotionError):
            call(*args)
    steps = [line for line in world.stream.text().splitlines() if line.startswith("_SIM_STEP") and "TWIN=E_" in line]
    assert steps[-2].endswith(f"TWIN=E_UNKNOWN_POCKET ; text: {NOT_MEASURED}")
    assert steps[-1].endswith("TWIN=E_UNKNOWN_POCKET ; text: ")
