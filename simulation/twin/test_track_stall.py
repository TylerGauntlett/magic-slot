"""The twin's stalled track motor (T-0390): lost steps, `track_slips` as machine.cfg's `_TRACK` keeps it (T-0369), a turned bridge."""
import random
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


def at_most(t, x, y):
    """The next visit's chance error, as if drawn: (x, y) of its most."""
    e, t.params.place_error_mm = t.params.place_error_mm, 0.0

    def goto(pocket):
        type(t).goto_pocket(t, pocket)
        t.xy_error_mm = tuple(off + e * s for off, s in zip(t.xy_error_mm, (x, y)))
        t.params.place_error_mm = e
        del t.goto_pocket
    t.goto_pocket = goto


def test_the_picks_own_chance_error_is_in_the_hang_and_draws_nothing():
    """T-0518: the card hangs off by all the cup was off at that visit (ADR-0003: +-0.75 mm), by the number already drawn for it."""
    t = machine(place_error=0.75)
    t.load(2, ["a", "b"])
    t.goto_pocket(2)
    x, y = t.xy_error_mm
    assert x and y and max(abs(x), abs(y)) <= 0.75
    t.touch(), t.grip()
    stream = t.rng.getstate(), t._station_rng.getstate()
    t.pockets[2].stack.pop(0)                                     # one card: no draw for a double
    t.lift()
    assert t.held and t.hang_mm == pytest.approx((-x, -y), abs=1e-6)
    twin = random.Random()
    twin.setstate(stream[0])
    twin.random()                                                 # the pick's one draw is the missed pick's, as before
    assert t.rng.getstate() == twin.getstate() and t._station_rng.getstate() == stream[1]


@pytest.mark.parametrize("x, y", [(1, 1), (1, -1), (-1, 1), (-1, -1)])
def test_two_visits_both_off_by_their_most_the_opposite_way_still_go_in_on_a_sound_wall(x, y):
    """T-0518: 2 x 0.75 = 1.5 mm is inside the 2.5 mm lead-in and inside what the camera keeps in view."""
    t = machine(place_error=0.75)
    t.load(2, ["a"])
    at_most(t, x, y)
    pick(t, 2)
    at_most(t, -x, -y)
    t.goto_pocket(14)
    off = [e + h for e, h in zip(t.xy_error_mm, t.hang_mm)]
    assert off == pytest.approx([-1.5 * x, -1.5 * y]) and 1.5 < t.params.lead_in_mm and 1.5 < min(P.STATION_CARD_IN_VIEW_MM)
    t.touch(), t.release(), t.lift()
    assert not t.pockets[14].lodged and len(t.pockets[14].stack) == 1


def left_out(t, tray):
    t.pull_tray(tray)
    t.force_next("unseated")
    assert not t.push_tray(tray)


def test_a_card_put_back_into_the_tray_it_came_from_counts_0_off_however_far_that_stands_out():
    """T-0518: the pile and the mouth are as far out as each other, so only what changed since the pick counts."""
    t = machine()
    tray, other = t.layout.trays[:2]
    t.load(tray, ["a", "b"])
    left_out(t, tray)
    pick(t, tray)
    assert t.hang_mm == (0.0, P.TRAY_UNSEATED_MM)                 # to the front, the way the reach grows
    t.goto_pocket(tray)
    assert [e + h for e, h in zip(t._over_pile_mm(t.pockets[tray]), t.hang_mm)] == [0.0, 0.0]
    t.touch(), t.release(), t.lift()
    assert not t.pockets[tray].lodged and len(t.pockets[tray].stack) == 2
    t.trays[tray] = P.TRAY_POP_MM                                 # further out than any lead-in: still the same pile and mouth
    pick(t, tray)
    assert place(t, tray) == "in"
    t.trays[tray] = P.TRAY_UNSEATED_MM
    left_out(t, other)
    pick(t, tray)
    assert place(t, other) == "in", "two trays out by as much are in line too"


@pytest.mark.parametrize("out_at", ["pick", "place"])
@pytest.mark.parametrize("cup, went", [(0.6, {"pick": "jam", "place": "in"}), (-0.6, {"pick": "in", "place": "jam"})])
def test_a_trays_own_offset_has_a_sign_at_the_pick_and_the_opposite_one_at_the_place(out_at, cup, went):
    """T-0518: 2 mm out at the pick puts the card 2 mm to the front of the cup; at the place it puts the mouth there. A cup 0.6 mm to the front
    adds to the first and takes from the second (lead-in 2.5 mm)."""
    t = machine()
    tray = t.layout.trays[1]
    src, dst = (tray, 14) if out_at == "pick" else (2, tray)
    t.load(src, ["a"])
    left_out(t, tray)
    pick(t, src)
    t.goto_pocket(dst)
    t.xy_error_mm = (0.0, cup)
    t.touch(), t.release(), t.lift()
    assert ("jam" if t.pockets[dst].lodged else "in") == went[out_at]
