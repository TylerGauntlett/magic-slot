"""The firmware's count of the wall, `_CC.wall_columns`, as the twin serves it (T-0245; ICD-03 section 2; machine.cfg
since T-0223).

machine.cfg starts with `wall_columns` 0 and holds every `_GOTO` and `CAL_TOUCH` to the two-column starter's wall until
`MEASURE_WALL` counts it; Klipper forgets the count whenever it starts again (a power cut, `FIRMWARE_RESTART`) and when
the cover loop opens. Until T-0245 the twin did neither and the service patched a stand-in onto it. These tests hold
the twin to machine.cfg; `simulation/e2e/test_refusals.py` sends the same refusal through Klipper by the replay.
"""
import pytest

import params as P
import twin as T

STARTER_LAST = P.WELL_TO_FIRST_COLUMN_MM + P.PITCH_X_MM * (P.COLUMNS_MIN * P.POCKET_COLS_PER_BLOCK - 1)   # 433 mm
NOT_MEASURED = "beyond the starter: the wall is not measured, MEASURE_WALL first"     # machine.cfg `_GOTO`'s own text


def machine(n: int = 3) -> T.Twin:
    t = T.Twin(layout=P.ENCLOSED_LAYOUT, wall=P.Wall(n),
               params=P.Params(faults=P.FaultRates(), touch_noise_mm=0.0, place_error_mm=0.0))
    t.home()
    return t


def beyond(t: T.Twin) -> list[int]:
    """Every pocket of `t` past the starter's two columns."""
    return sorted(pid for pid, p in t.pockets.items() if p.column >= P.COLUMNS_MIN)


def in_starter(t: T.Twin) -> list[int]:
    return sorted(pid for pid, p in t.pockets.items() if p.column < P.COLUMNS_MIN)


def refused(fn, *args) -> T.MotionError:
    with pytest.raises(T.MotionError) as e:
        fn(*args)
    return e.value


def test_the_bound_is_machine_cfgs():
    """`x_max` is `_GOTO`'s and `CAL_TOUCH`'s: x0 + pitch_x x (columns x 3 - 1) + x_over, the starter's before a count."""
    t = machine(4)
    assert t.wall_columns == 0 and t.x_max == pytest.approx(STARTER_LAST + P.AXIS_OVERTRAVEL_MM) == pytest.approx(436.0)
    t.measure_wall()
    assert t.wall_columns == 4 and t.x_max == pytest.approx(t.wall.travel_x_mm + P.AXIS_OVERTRAVEL_MM)


@pytest.mark.parametrize("n", (2, 3, 4))
def test_zero_until_measure_wall_counts_then_the_count(n):
    t = machine(n)
    assert t.wall_columns == 0
    t.measure_wall()
    assert t.wall_columns == n


@pytest.mark.parametrize("n", (3, 4))
def test_before_a_count_only_the_starter_is_reached(n):
    """Every starter pocket is reached; every pocket beyond it is refused with machine.cfg's name and text, and nothing
    moves. After MEASURE_WALL the same pockets are reached."""
    t = machine(n)
    for pid in in_starter(t):
        t.goto_pocket(pid)
    t.park()
    far = beyond(t)
    assert far
    for pid in far:
        before = (t.x_mm, t.y_mm, t.level, t.at, round(t.clock_s, 9))
        e = refused(t.goto_pocket, pid)
        assert e.code == "E_UNKNOWN_POCKET" and NOT_MEASURED in str(e)
        assert (t.x_mm, t.y_mm, t.level, t.at, round(t.clock_s, 9)) == before
    t.measure_wall()
    for pid in far:
        t.goto_pocket(pid)
        assert t.at == pid


def test_a_stored_offset_counts_toward_the_bound():
    """`_GOTO` bounds the calibrated X (nominal plus the stored DX), as the firmware does: the starter's last pocket column
    with +3 mm is still on the wall, and nothing on it can be offset past x_over (SET_POCKET_OFFSET's max is 3 mm)."""
    t = machine(3)
    last = max(in_starter(t), key=lambda pid: (t.pockets[pid].xyz[0], -pid))
    assert t.pockets[last].xyz[0] == pytest.approx(STARTER_LAST)
    t.set_pocket_offset(last, P.MAX_POCKET_OFFSET_MM, 0.0)
    t.goto_pocket(last)
    assert t.at == last


def test_cal_touch_is_held_to_the_starter_too():
    """CAL_TOUCH's own bound (machine.cfg since T-0224): a pocket beyond the starter before a count is
    `E_UNKNOWN_POCKET beyond the starter`, as GOTO_POCKET answers (T-0229; it was `E_BAD_PARAMETER outside the reach`);
    a point that DX takes past the wall is still "outside the reach"; a starter pocket is touched."""
    t = machine(3)
    far = beyond(t)[0]
    e = refused(t.cal_touch, far, 0.0, 0.0)
    assert e.code == "E_UNKNOWN_POCKET" and NOT_MEASURED in str(e)
    last = max(in_starter(t), key=lambda pid: t.pockets[pid].xyz[0])
    e = refused(t.cal_touch, last, 5.0, 0.0)                          # 433 + 5 is past 436
    assert e.code == "E_BAD_PARAMETER" and "outside the reach" in str(e)
    t.cal_touch(in_starter(t)[0], 0.0, 0.0)
    t.measure_wall()
    t.cal_touch(far, 0.0, 0.0)


def test_power_loss_forgets_the_count():
    t = machine(3)
    t.measure_wall()
    t.power_loss()
    assert t.wall_columns == 0
    t.home()
    assert t.wall_columns == 0                                      # HOME does not count
    assert refused(t.goto_pocket, beyond(t)[0]).code == "E_UNKNOWN_POCKET"
    t.measure_wall()
    t.goto_pocket(beyond(t)[0])


def test_a_shutdown_keeps_the_count_until_the_restart_forgets_it():
    """Klipper holds its variables through a shutdown; FIRMWARE_RESTART starts it again with `wall_columns` at its config
    value, 0."""
    t = machine(3)
    t.measure_wall()
    t.shutdown()
    assert t.state == "shutdown" and t.wall_columns == 3
    t.firmware_restart()
    assert t.state == "ready" and t.wall_columns == 0
    t.home()
    assert refused(t.goto_pocket, beyond(t)[0]).code == "E_UNKNOWN_POCKET"


def test_a_restart_without_a_shutdown_forgets_it_too():
    t = machine(3)
    t.measure_wall()
    t.firmware_restart()
    assert t.wall_columns == 0


def test_the_idle_timeout_does_not_forget_it():
    """`[idle_timeout]` turns the motors off (M84); it restarts nothing, so the count stands."""
    t = machine(3)
    t.measure_wall()
    t.wait(P.IDLE_TIMEOUT_S + 1.0)
    assert not t.homed and t.wall_columns == 3


def test_a_column_added_or_taken_off_forgets_it():
    """The cover loop opens when a column joins or leaves: machine.cfg's `cover_loop` press_gcode zeroes the count."""
    t = machine(3)
    t.measure_wall()
    t.park()
    t.add_column()
    assert t.wall_columns == 0
    t.home()
    t.measure_wall()
    assert t.wall_columns == 4
    t.park()
    t.remove_column()
    assert t.wall_columns == 0


def test_a_count_refused_leaves_zero_and_one_refused_before_it_starts_keeps_it():
    """MEASURE_WALL zeroes the count before its search, so a search that ends `E_WALL_COUNT` (the cap off) leaves 0; a
    refusal before the search (the pump on: `E_CARD_HELD`) changes nothing."""
    t = machine(3)
    t.measure_wall()
    t.goto_pocket(in_starter(t)[0])
    t.grip()
    assert refused(t.measure_wall).code == "E_CARD_HELD" and t.wall_columns == 3
    t.release()
    t.wall_closed = False
    assert refused(t.measure_wall).code == "E_WALL_COUNT" and t.wall_columns == 0
    t.wall_closed = True
    t.measure_wall()
    assert t.wall_columns == 3


def test_the_service_reads_the_twins_own_count():
    """The stand-in the service patched onto `Twin` (T-0235) is gone: `wall_columns` is the twin's property."""
    assert isinstance(T.Twin.__dict__["wall_columns"], property)
    assert T.Twin.wall_columns.fget.__module__ == "twin"
