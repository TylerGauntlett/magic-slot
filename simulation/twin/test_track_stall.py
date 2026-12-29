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


def pick(t, pocket):
    t.goto_pocket(pocket)
    t.touch(), t.grip(), t.lift()
    assert len(t.held) == 1


def place(t, pocket):
    t.goto_pocket(pocket)
    t.touch(), t.release(), t.lift()
    return "jam" if t.pockets[pocket].lodged else "in"


@pytest.mark.parametrize("pairs, second", [(1, "in"), (3, "jam")])
def test_a_card_picked_with_the_cart_off_hangs_off_by_as_much_and_lands_where_it_should(pairs, second):
    """T-0493: 1.25 mm (inside the lead-in) and 3.75 mm (past it). Pick and place with the same error: it goes in. Picked with the
    error and set down after a `HOME` has ended it: it lands off by the whole of it, the other way."""
    t, off = machine(), pairs * P.TRACK_POLE_PAIR_MM
    t.load(2, ["a", "b"])
    pick(t, 2)
    assert t.hang_mm == (0.0, 0.0)
    t.release()                                                   # over pocket 2: lodged there, and off the cup
    t.clear_jam(2)
    jam(t, pairs)                                                 # the cart moved right, so it stands `off` short, to the left
    pick(t, 2)
    assert t.xy_error_mm == pytest.approx((-off, 0.0)) and t.hang_mm == pytest.approx((off, 0.0))
    assert place(t, 14) == "in" and t.hang_mm == (0.0, 0.0)
    pick(t, 2)
    t.home()
    assert t.track_slips == 1 and t.hang_mm == pytest.approx((off, 0.0)), "the card does not move on the cup"
    assert place(t, 3) == second


def test_a_card_in_the_air_when_the_motor_stalls_lands_off_by_the_whole_of_it():
    t = machine()
    t.load(2, ["a", "b"])
    pick(t, 2)
    t.stall_track(3, 0.0)
    assert place(t, 14) == "jam"
    pick(t, 2)                                                    # the next is picked as far off as it is set down
    assert place(t, 3) == "in"


def test_the_card_hangs_off_over_the_camera_too_and_a_calibrated_turn_leaves_it_straight():
    t = machine()
    jam(t, 3)
    t.load(2, ["a", "b"])
    pick(t, 2)
    t.goto_station(), t.lights(True)
    assert abs(t.xy_error_mm[0]) > P.STATION_CARD_IN_VIEW_MM[0] and t.visible_printing() == "b"
    t = machine()
    jam(t, 1, P.BRIDGE_TURN_MM)
    t.home()
    front = next(p.pocket_id for p in t.pockets.values() if p.row == 1 and not p.tray)
    t.load(front, ["a", "b"])
    pick(t, front)
    assert t.hang_mm[0] == pytest.approx(P.BRIDGE_TURN_MM)        # the bridge is still turned
    assert place(t, front) == "in"
    t.set_pocket_offset(front, P.BRIDGE_TURN_MM, 0.0)
    pick(t, front)
    assert t.hang_mm == pytest.approx((0.0, 0.0)), "the stored offset answers the turn: the cup is over the pile's middle"


def test_the_chance_part_of_the_picks_error_is_left_out():
    """With no build error and no stall a card hangs straight, whatever the pick's own chance error (ADR-0003: +-0.75 mm a visit)."""
    t = machine(place_error=0.75)
    t.load(2, ["a", "b"])
    t.goto_pocket(2)
    assert t.xy_error_mm != (0.0, 0.0)
    t.touch(), t.grip()
    t.lift()
    assert t.hang_mm == (0.0, 0.0)
