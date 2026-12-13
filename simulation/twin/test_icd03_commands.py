"""The commands, refusals, heights and idle rule ICD-03 added in T-0072, as the twin now keeps them (T-0104).

Each test names the ICD-03 section it holds the twin to. `test_icd.py` checks the names and numbers against the
ICD's text; this file checks what the twin does with them.
"""
import pytest

import movetime as M
import params as P
from twin import NO_TRIGGER, SAMPLES_EXCEED, TRIGGERED_PRIOR, Card, KlipperError, MotionError, Twin

L = P.ENCLOSED_LAYOUT
FEED, OUT = 10, 11
LOW, HIGH = 15, 32                      # storage, bottom level and top level
T = P.CARD_THICKNESS_MM


def machine(noise=0.0, place_error=0.0, **faults):
    t = Twin(params=P.Params(faults=P.FaultRates(**faults), touch_noise_mm=noise, place_error_mm=place_error, seed=1), layout=L)
    t.load(LOW, ["a", "b", "c"])
    t.home(); t.measure_wall()    # counted, as the service does after HOME (T-0245)
    return t


def refused(code, fn, *args, **kwargs):
    with pytest.raises(MotionError) as e:
        fn(*args, **kwargs)
    assert e.value.code == code, e.value
    return e.value


# ---- Z in ICD-03's frame (sections 2 and 5) ----------------------------------------------------------------

def test_heights_are_negative_from_a_zero_at_the_top():
    t = machine()
    assert t.z_mm == P.travel_z(1) == -1.0                       # HOME ends at the top level's travel height
    t.goto_pocket(LOW)
    assert t.z_mm == P.travel_z(0) == -101.0
    assert t.touch() == pytest.approx(3 * T)                     # the service's view: height above the floor
    assert t.last_probe_z == pytest.approx(-142.3 + 3 * T)       # Klipper's: the trip, from the switch at the top
    assert t.z_mm == pytest.approx(t.last_probe_z)
    empty = machine()
    empty.goto_pocket(HIGH)
    empty.touch()
    assert empty.last_probe_z == pytest.approx(-42.3)            # top level, empty storage floor: -1.0 - 41.3
    assert all(P.Z_MIN_MM < p.xyz[2] < 0 for p in empty.pockets.values())


def test_a_tray_touch_is_higher_by_its_floor():
    t = machine()
    t.load(FEED, ["x"])
    t.goto_pocket(FEED)
    assert t.touch() == pytest.approx(T)
    assert t.last_probe_z == pytest.approx(-42.3 + P.TRAY_FLOOR_RISE_MM + T)


# ---- TOUCH (section 1) --------------------------------------------------------------------------------------

def test_touch_refusals_in_the_firmwares_order():
    t = Twin(params=P.Params(faults=P.FaultRates()), layout=L)
    refused("E_NOT_HOMED", t.touch)
    t.home()
    refused("E_NOT_AT_POCKET", t.touch)                          # in the well
    t.goto_pocket(LOW)
    refused("E_BAD_PARAMETER", t.touch, samples=0)
    refused("E_BAD_PARAMETER", t.touch, samples=P.TOUCH_SAMPLES_MAX + 1)
    assert not t.down                                            # a refusal moves nothing
    t.tray_release(OUT)
    refused("E_NOT_AT_POCKET", t.touch)                          # after a tray release: GOTO_POCKET first
    t.goto_pocket(OUT)
    t.touch()


def test_a_second_touch_backs_off_3_mm_and_needs_no_lift():
    t = machine()
    t.goto_pocket(LOW)
    first = t.touch()
    depth, before = t.depth_mm, t.clock_s
    assert t.touch() == first                                    # the same surface again (no noise here)
    assert t.depth_mm == depth and t.down
    assert t.clock_s - before == pytest.approx(M.lift_s(P.TOUCH_BACKOFF_MM) + M.touch_s(P.TOUCH_BACKOFF_MM))
    t.grip(); t.lift()                                           # the pick still happens at LIFT
    assert [c.printing for c in t.held] == ["c"]


def test_a_second_touch_with_a_card_keeps_it_where_the_first_put_it():
    t = machine()
    t.load(HIGH, ["x"])
    t.goto_pocket(LOW); t.touch(); t.grip(); t.lift()
    t.goto_pocket(HIGH)
    assert t.touch() == pytest.approx(2 * T)                     # one card in the pocket, one on the cup
    assert t.touch() == pytest.approx(2 * T)
    t.release(); t.lift()
    assert [c.printing for c in t.pockets[HIGH].stack] == ["x", "c"]


def test_touch_samples_returns_the_mean_and_charges_each_touch():
    t = machine()
    t.goto_pocket(LOW)
    before = t.clock_s
    assert t.touch(samples=3) == pytest.approx(3 * T)
    one = M.touch_travel_s(t.depth_mm)                           # find, rise, measure (T-0137)
    assert t.clock_s - before == pytest.approx(one + 2 * 2 * M.touch_s(P.SAMPLE_RETRACT_MM))   # rise at lift_speed = 5 mm/s


def test_touch_samples_that_disagree_twice_give_klippers_message_with_the_head_down():
    t = machine(noise=1.0)                                       # far over the 0.05 mm tolerance: every set disagrees
    t.goto_pocket(LOW)
    e = refused(None, t.touch, samples=3)
    assert isinstance(e, KlipperError) and e.message == SAMPLES_EXCEED and t.down and t.last_probe_z is None
    refused("E_NOT_HOMED", t.lift)                               # T-0109: after any probe error, nothing but HOME
    t.home()
    assert not t.down


def test_how_often_touch_samples_3_is_refused_at_the_assumed_noise(monkeypatch):
    """Klipper refuses SAMPLES=3 when three touches span more than samples_tolerance twice running. Since T-0137 the
    tolerance is TH-H1's 0.15 mm: at the twin's default touch noise (0.05 mm sd) the range of three normal samples
    exceeds it 8.6 % of the time, so 0.73 % of touches are refused after the retry, and at 0.030 mm about 1 in 10^6
    [derived from assumed: finding T-0137]. The old 0.05 mm refused more than half (finding T-0104): kept as the check
    that this test can tell the two apart."""
    def rate(noise, n=1500):
        t = machine(noise=noise)
        refusals = 0
        for _ in range(n):
            t.goto_pocket(LOW)
            try:
                t.touch(samples=3)
            except KlipperError:
                refusals += 1
                t.home()                                         # T-0109: a refused probe needs HOME
                t.goto_pocket(LOW)
            t.lift()
        return refusals / n
    assert P.SAMPLES_TOLERANCE_MM == 0.15 and P.SAMPLES_RETRIES == 1
    assert rate(0.03) == 0.0
    assert rate(0.05) < 0.02                                     # expected 0.0073; 0.02 is 3.9 standard errors above
    monkeypatch.setattr(P, "SAMPLES_TOLERANCE_MM", 0.05)
    assert rate(0.05, 400) > 0.4


def test_a_switch_that_never_trips_stops_2_mm_under_the_levels_floor_and_needs_home():
    """ICD-03 sections 1 and 3 b (T-0109): bounded, not to the bottom of the travel; then everything but HOME refuses."""
    t = machine()
    t.force_next("no_trigger")
    t.goto_pocket(HIGH)                                          # top level: before T-0109 this ran about 100 mm through the floor
    before = t.clock_s
    e = refused(None, t.touch)
    assert isinstance(e, KlipperError) and e.message == NO_TRIGGER
    floor = P.travel_z(1) - P.LIFT_REACH_ABOVE_LEVEL_MM          # -42.3
    assert t.down and t.z_mm == pytest.approx(floor - M.LIMITS.touch_over) == -44.3 and t.last_probe_z is None
    assert t.clock_s - before == pytest.approx(M.find_s(P.LIFT_REACH_ABOVE_LEVEL_MM + M.LIMITS.touch_over))   # at touch_fast
    assert t.events[-1] == ("no_trigger", HIGH, ())
    for command, args in (("goto_pocket", (LOW,)), ("goto_station", ()), ("touch", ()), ("lift", ()), ("park", ()), ("tray_release", (OUT,))):
        refused("E_NOT_HOMED", getattr(t, command), *args)
    t.home()                                                     # safe from the cup down
    assert t.z_mm == -1.0 and not t.down and not t.probe_locked


# ---- LIFT, TRAY_RELEASE (section 1) -------------------------------------------------------------------------

def test_lift_is_refused_only_before_home():
    t = Twin(params=P.Params(faults=P.FaultRates()), layout=L)
    refused("E_NOT_HOMED", t.lift)
    t.home()
    t.lift()                                                     # in the well: already at travel height
    t.goto_station(); t.lift()                                   # over the station: likewise


def test_tray_release_is_refused_with_the_pump_on():
    t = machine()
    t.grip()
    refused("E_CARD_HELD", t.tray_release, OUT)
    refused("E_UNKNOWN_POCKET", t.tray_release, LOW)             # not a tray: checked first, as machine.cfg does
    t.release()
    t.tray_release(OUT)


# ---- SET_POCKET_OFFSET (sections 1 and 6) -------------------------------------------------------------------

def test_set_pocket_offset_moves_the_goto_and_survives_a_power_loss():
    t = machine()
    t.set_pocket_offset(LOW, 1.2, -0.8)
    t.goto_pocket(LOW)
    x, y, _ = t.pockets[LOW].xyz
    assert (t.x_mm, t.y_mm) == pytest.approx((x + 1.2, y - 0.8))
    t.power_loss(); t.home()
    assert t.offsets[LOW] == (1.2, -0.8)                         # saved variables, kept across restarts


def test_set_pocket_offset_refusals():
    t = Twin(params=P.Params(faults=P.FaultRates()), layout=L)   # needs no HOME: it moves nothing
    refused("E_UNKNOWN_POCKET", t.set_pocket_offset, 0, 0.0, 0.0)
    refused("E_UNKNOWN_POCKET", t.set_pocket_offset, 49, 0.0, 0.0)  # past the largest wall a starter serves (T-0264)
    t.set_pocket_offset(37, 0.0, 0.0)                            # before a count: every id of the largest wall, as machine.cfg
    refused("E_BAD_PARAMETER", t.set_pocket_offset, LOW, P.MAX_POCKET_OFFSET_MM + 0.01, 0.0)
    refused("E_BAD_PARAMETER", t.set_pocket_offset, LOW, 0.0, -P.MAX_POCKET_OFFSET_MM - 0.01)
    t.set_pocket_offset(7, 0.5, 0.5)                             # the station's grid position: accepted, as machine.cfg does
    assert LOW not in t.offsets


def test_a_misplaced_pocket_jams_until_its_offset_is_stored():
    t = machine()
    t.load(HIGH, ["x"])
    t.misplaced[LOW] = (2.8, 0.0)                                # the bin sits 2.8 mm right of its drawing
    t.goto_pocket(HIGH); t.touch(); t.grip(); t.lift()
    t.goto_pocket(LOW); t.touch()
    assert t.pockets[LOW].lodged and not t.held                  # beyond the 2.5 mm lead-in: stripped off in the mouth
    t2 = machine()
    t2.load(HIGH, ["x"])
    t2.misplaced[LOW] = (2.8, 0.0)
    t2.set_pocket_offset(LOW, 2.8, 0.0)
    t2.goto_pocket(HIGH); t2.touch(); t2.grip(); t2.lift()
    t2.goto_pocket(LOW); t2.touch(); t2.release(); t2.lift()
    assert [c.printing for c in t2.pockets[LOW].stack][-1] == "x" and not t2.pockets[LOW].lodged


# ---- idle (section 4) ---------------------------------------------------------------------------------------

def test_idle_parks_and_releases_the_motors():
    t = machine()
    t.goto_pocket(LOW); t.lights(True)
    t.wait(P.IDLE_TIMEOUT_S - 1)
    assert t.homed and t.at == LOW                               # not yet
    t.wait(1)
    assert not t.homed and not t.lit and t.x_mm == 0.0 and t.level == 1 and t.events[-1][0] == "idle_off"
    refused("E_NOT_HOMED", t.goto_pocket, LOW)


def test_idle_never_while_the_pump_runs_and_never_parks_a_lowered_head():
    t = machine()
    t.goto_pocket(LOW); t.touch(); t.grip(); t.lift()
    t.wait(10 * P.IDLE_TIMEOUT_S)
    assert t.homed and t.held                                    # a card held waits for a person with no time limit
    t.goto_pocket(HIGH); t.touch(); t.release()
    t.wait(P.IDLE_TIMEOUT_S)
    assert not t.homed and t.down and t.at == HIGH               # motors off where it is: HOME raises it first
    t.home()
    assert not t.down


def test_any_command_restarts_the_idle_clock():
    t = machine()
    t.wait(P.IDLE_TIMEOUT_S - 1)
    t.lights(False)
    t.wait(P.IDLE_TIMEOUT_S - 1)
    assert t.homed


# ---- TOUCH EXPECT= and its bounds (section 1, finding T-0109) -----------------------------------------------

def expect_z(t, pocket_id, cards):
    """The trip height the service would send for a stack of `cards` (its floor table plus the cards), Z_motion."""
    return t._floor_z(t.pockets[pocket_id]) + cards * T


def test_touch_from_travel_height_finds_fast_then_measures_slowly_with_or_without_expect():
    """T-0137: find at touch_fast with the switch live, rise touch_back, measure at the touch speed. `EXPECT` reads the
    same trip in the same time; it only bounds the probes."""
    t, slow = machine(), machine()
    for twin in (t, slow):
        twin.goto_pocket(LOW)
    before = t.clock_s
    assert t.touch(expect=expect_z(t, LOW, 3)) == pytest.approx(3 * T) == slow.touch()
    assert t.last_probe_z == pytest.approx(slow.last_probe_z) and t.touch_z == t.last_probe_z
    drop = P.LIFT_REACH_ABOVE_LEVEL_MM - 3 * T
    assert t.clock_s - before == pytest.approx(M.touch_travel_s(drop)) == pytest.approx(slow.clock_s - before)
    lim = M.LIMITS
    assert M.touch_travel_s(drop) == pytest.approx(
        drop / lim.touch_fast + lim.touch_fast / (2 * lim.max_z_accel) + M.move_s(dz=lim.touch_back) + lim.touch_back / lim.touch_speed)
    assert M.touch_travel_s(P.LIFT_REACH_ABOVE_LEVEL_MM) == pytest.approx(2.66, abs=0.01)   # finding T-0137: 8.26 s all slow
    assert M.touch_s(P.LIFT_REACH_ABOVE_LEVEL_MM) == pytest.approx(8.26)


def test_the_rise_between_find_and_measure_never_goes_above_travel_height():
    """Review of #142: something met less than touch_back under travel height. The rise stops at travel height."""
    assert M.touch_rise_mm(0.5) == 0.5 and M.touch_rise_mm(30.0) == M.LIMITS.touch_back
    assert M.touch_travel_s(0.5) == pytest.approx(M.find_s(0.5) + M.move_s(dz=0.5) + M.touch_s(0.5))


def test_touch_expect_outside_the_plunge_or_above_the_head_is_a_bad_parameter():
    t = machine()
    t.goto_pocket(LOW)
    tz = P.travel_z(0)
    refused("E_BAD_PARAMETER", t.touch, expect=tz + 0.5)                       # above travel height
    refused("E_BAD_PARAMETER", t.touch, expect=tz - P.LIFT_REACH_ABOVE_LEVEL_MM - 2.5)   # below the bound
    assert not t.down and t.clock_s == pytest.approx(t.clock_s)                # refused: nothing moved
    t.touch()                                                                  # down on 3 cards
    refused("E_BAD_PARAMETER", t.touch, expect=t.z_mm + P.TOUCH_BACKOFF_MM + 6.0)  # its slow part would end above where it starts
    assert t.touch(expect=t.last_probe_z) == pytest.approx(3 * T)              # a second touch with EXPECT is fine


def test_a_stack_that_lost_more_than_5_mm_gives_no_trigger_then_home_and_touch_without_expect():
    t = machine()
    t.goto_pocket(LOW)
    e = refused(None, t.touch, expect=expect_z(t, LOW, 3 + 20))                # the catalog thought 20 more cards were there
    assert e.message == NO_TRIGGER and t.probe_locked
    assert t.z_mm == pytest.approx(expect_z(t, LOW, 23) - M.LIMITS.touch_below)
    refused("E_NOT_HOMED", t.lift)
    t.home(); t.goto_pocket(LOW)
    assert t.touch() == pytest.approx(3 * T)                                   # without EXPECT it searches to the floor


def test_within_5_mm_a_stack_lower_than_expected_is_found_slowly():
    t = machine()
    t.goto_pocket(LOW)
    assert t.touch(expect=expect_z(t, LOW, 3 + 10)) == pytest.approx(3 * T)   # 10 cards (3 mm) lower: inside touch_below


@pytest.mark.parametrize("what", ["lodged", "blocked", "grown"])
def test_anything_higher_than_expected_is_met_by_the_switch_and_read(what):
    """T-0137's first criterion (T-0140 built the case): a lodged card, a card stopped on a blocked mouth, or a stack
    taller than the service thinks. Before T-0137 the fast part of `TOUCH EXPECT=` was a plain move that drove into
    it (up to 34.8 mm). Now the finding probe meets it with the switch live and the touch reads where it is."""
    t = machine(**({"blocked": 1.0} if what == "blocked" else {}))
    pocket = t.pockets[LOW]
    if what == "lodged":
        pocket.lodged.append(Card(999, "lodged"))
        expected, top = expect_z(t, LOW, 3), t._floor_z(pocket) + pocket.mouth_mm
    elif what == "blocked":
        t.load(FEED, ["e"])
        t.goto_pocket(FEED); t.touch(); t.grip(); t.lift()                     # a card on the cup
        assert t.held
        expected, top = expect_z(t, LOW, 4), t._floor_z(pocket) + pocket.mouth_mm
    else:
        t.load(LOW, ["d"] * 20)                                                # 20 cards the catalog does not know of
        expected, top = expect_z(t, LOW, 3), expect_z(t, LOW, 23)
    t.goto_pocket(LOW)
    before = t.clock_s
    t.touch(expect=expected)
    assert t.touch_z == pytest.approx(top) and not t.probe_locked
    assert t.clock_s - before == pytest.approx(M.touch_travel_s(P.travel_z(0) - top))
    assert not [e for e in t.events if "crash" in e[0]]
    t.lift()
    assert not t.down


def test_without_expect_a_lodged_card_is_touched_as_before():
    t = machine()
    pocket = t.pockets[LOW]
    pocket.lodged.append(Card(999, "lodged"))
    t.goto_pocket(LOW)
    assert t.touch() == pytest.approx(pocket.mouth_mm) and not t.probe_locked


def test_idle_after_a_probe_error_switches_off_without_parking():
    t = machine()
    t.force_next("no_trigger")
    t.goto_pocket(LOW)
    refused(None, t.touch)
    t.wait(P.IDLE_TIMEOUT_S + 1)
    assert not t.homed and t.down and t.events[-1][0] == "idle_off"           # PARK would be refused: the motors just go off
    t.home()
    assert t.homed and not t.probe_locked and not t.down


def test_power_loss_forgets_the_shifted_frame():
    t = machine()
    t.force_next("no_trigger")
    t.goto_pocket(LOW)
    refused(None, t.touch)
    t.power_loss()
    assert not t.homed and not t.probe_locked
