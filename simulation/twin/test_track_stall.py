"""The twin's stalled track motor (T-0390): lost steps, `track_slips` as machine.cfg's `_TRACK` keeps it (T-0369), a turned bridge."""
from pathlib import Path

import pytest

import params as P
import twin as T


def machine(place_error=0.0):
    t = T.Twin(params=P.Params(faults=P.FaultRates(), place_error_mm=place_error))
    t.home()
    t.measure_wall()
    return t


def jam(t, pole_pairs=1, turn=0.0, pocket=14):
    t.stall_track(pole_pairs, turn)
    t.goto_pocket(pocket)
    return t.xy_error_mm[0]


@pytest.mark.parametrize("pairs", [1, 2, 40])
def test_a_stall_leaves_the_cart_short_until_home_counts_it_once(pairs):
    t = machine()
    assert jam(t, pairs) == pytest.approx(-pairs * P.TRACK_POLE_PAIR_MM)     # and no command failed
    t.goto_pocket(2)
    assert t.xy_error_mm[0] == pytest.approx(-pairs * P.TRACK_POLE_PAIR_MM) and t.track_slips == 0
    t.home()
    assert t.track_slips == 1
    t.home()
    t.goto_pocket(14)
    assert t.track_slips == 1 and t.xy_error_mm == (0.0, 0.0)


def test_a_turned_bridge_stays_turned_after_home_and_shifts_the_front_row_most():
    t = machine()
    jam(t, 1, P.BRIDGE_TURN_MM)
    t.home()
    shift = {}
    for p in t.pockets.values():
        t.goto_pocket(p.pocket_id)
        shift.setdefault(p.row, set()).add(round(t.xy_error_mm[0], 3))
    assert shift == {0: {-0.134}, 1: {-0.8}}
    for p in t.pockets.values():
        t.goto_pocket(p.pocket_id)
        t.set_pocket_offset(p.pocket_id, -t.xy_error_mm[0], 0.0)
        t.goto_pocket(p.pocket_id)
        assert t.xy_error_mm[0] == pytest.approx(0.0)


@pytest.mark.parametrize("how", ["power_loss", "firmware_restart", "shutdown"])
def test_a_count_from_before_the_motor_went_off_proves_nothing(how):
    t = machine()
    jam(t)
    getattr(t, how)()
    if t.state != "ready":
        t.firmware_restart()
    t.home()
    assert t.track_slips == 0 and t.track_off_mm == 0.0


def test_the_saved_number_survives_a_restart():
    t = machine()
    jam(t)
    t.home()
    t.power_loss()
    t.home()
    assert t.track_slips == 1


def test_the_idle_timeout_counts_a_stall_before_the_motors_let_go():
    t = machine()
    jam(t)
    t.wait(P.IDLE_TIMEOUT_S)
    assert not t.homed and t.track_slips == 1
    t.home()
    assert t.track_slips == 1


def test_a_cover_opened_keeps_the_count_because_the_motors_stay_on():
    t = machine()
    jam(t)
    t.open_cover()
    t.close_cover()
    t.home()
    assert t.track_slips == 1


def test_a_home_that_never_found_the_track_switch_is_counted_by_the_next_and_the_lifts_is_not():
    t = machine()
    for message, slips in ((T.HOME_NO_TRIGGER, 0), (T.HOME_STILL_TRIGGERED, 0), (T.HOME_NO_TRIGGER_X, 1)):
        t.fail_next("home", message)
        with pytest.raises(T.KlipperError):
            t.home()
        t.home()
        assert t.track_slips == slips, message
    t.fail_next("home", T.HOME_NO_TRIGGER_X)
    with pytest.raises(T.KlipperError):
        t.home()
    t.power_loss()                                                # switched off before the next one: the firmware forgets it
    t.home()
    assert t.track_slips == 1


def test_the_wall_is_counted_right_by_a_cart_that_lags():
    t = machine()
    t.measure_wall()
    travel = t.wall_travel_mm
    jam(t, 2)
    t.measure_wall()
    assert t.wall_columns == t.wall.columns and 2.0 < t.wall_travel_mm - travel <= 3.0


def test_the_twins_limit_is_the_firmwares():
    text = (Path(__file__).resolve().parents[1] / "klipper/config/machine.cfg").read_text()
    assert f"variable_slip_steps: {round(P.TRACK_SLIP_MM / P.TRACK_POLE_PAIR_MM * 64)}" in text
