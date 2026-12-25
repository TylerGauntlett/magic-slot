"""Move times from distance and the firmware limits (T-0082). Run: python3 -m pytest simulation/twin"""
import re
from dataclasses import fields, replace
from pathlib import Path

import pytest

import movetime as M
import params as P
from controller import Controller
from twin import Twin

L = M.LIMITS
ICD03 = (Path(__file__).resolve().parents[2] / "docs" / "interfaces" / "ICD-03-motion.md").read_text()


# ---- the limits ---------------------------------------------------------------------------------------------

def test_every_limit_has_an_evidence_tag():
    assert set(M.LIMIT_TAGS) == {f.name for f in fields(M.Limits)}
    assert all(re.match(r"\[(assumed|derived|measured: |verified: )", tag) for tag in M.LIMIT_TAGS.values())


def test_the_limits_are_the_ones_icd03_section_5_lists():
    row = lambda name: re.search(rf"^\| {name} \| (.*?) \|", ICD03, re.M).group(1)
    assert row("`max_velocity`, `max_accel`") == f"{L.max_velocity:g} mm/s, {L.max_accel:g} mm/s²"
    assert row("`max_z_velocity`, `max_z_accel`") == f"{L.max_z_velocity:g} mm/s, {L.max_z_accel:g} mm/s²"
    assert row("Touch speed") == f"{L.touch_speed:g} mm/s"
    assert row("Homing speed X, Y; Z first and second approach") == (
        f"{L.homing_speed_x:g} mm/s; {L.homing_speed_z:g} and {L.second_homing_speed_z:g} mm/s")
    assert L.homing_speed_x == L.homing_speed_y
    assert "waits 300 ms" in ICD03 and L.release_dwell == 0.3


def test_the_config_and_the_twin_agree_on_geometry_and_on_the_two_speeds_other_lanes_read():
    assert (L.plunge, L.pitch_z) == (P.LIFT_REACH_ABOVE_LEVEL_MM, P.PITCH_Z_MM)
    assert (L.max_velocity, L.max_z_velocity) == (P.TRACK_SPEED_MM_S, P.LIFT_SPEED_MM_S)
    assert (L.feed_xy, L.feed_z) == (L.max_velocity, L.max_z_velocity)       # the commands ask for the limit itself


# ---- one move ---------------------------------------------------------------------------------------------------

def test_a_long_move_is_cruise_plus_one_acceleration():
    assert M.move_s(dx=576) == pytest.approx(576 / 200 + 200 / 1000)         # 3.08 s end to end of the wall
    assert M.move_s(dz=100) == pytest.approx(100 / 50 + 50 / 300)            # 2.17 s for one level


def test_a_short_move_never_reaches_the_asked_speed():
    # 5 mm: Klipper caps the cruise speed at sqrt(5 x 500) = 50 mm/s (half the acceleration, minimum_cruise_ratio 0.5):
    # 0.05 s up, 2.5 mm at 50 mm/s, 0.05 s down
    assert M.move_s(dx=5) == pytest.approx(0.15)
    assert M.move_s(dx=P.PITCH_X_MM) == pytest.approx(72 / math_sqrt(72 * 500) + math_sqrt(72 * 500) / 1000)
    assert M.move_s(dx=P.PITCH_X_MM) < 0.6 < M.move_s(dx=2 * P.PITCH_X_MM) < 1.0


def math_sqrt(x):
    return x ** 0.5


def test_direction_does_not_matter_nothing_takes_no_time_and_further_takes_longer():
    assert M.move_s() == 0
    assert M.move_s(dx=-72, dy=97) == M.move_s(dx=72, dy=-97) == M.move_s(dx=(72 ** 2 + 97 ** 2) ** 0.5)
    times = [M.move_s(dx=d) for d in range(1, 650)] + [M.move_s(dz=d) for d in (0.5, 1, 3, 41.3, 100, 141.3)]
    assert times[:649] == sorted(times[:649]) and times[649:] == sorted(times[649:])


def test_a_move_with_a_lift_component_is_held_to_the_lifts_limits():
    assert M.move_s(dz=40) == pytest.approx(40 / 50 + 50 / 300)
    assert M.move_s(dx=30, dz=40) == pytest.approx(50 / 62.5 + 62.5 / 375)   # 50 mm of path, limits scaled by 50 / 40
    assert M.move_s(dx=300, dz=1) == pytest.approx(M.move_s(dx=(300 ** 2 + 1) ** 0.5))   # the lift's share is too small to bind


def test_a_slower_firmware_gives_longer_moves():
    slow = replace(L, max_velocity=100, max_accel=500)
    assert M.move_s(dx=576, lim=slow) == pytest.approx(576 / 100 + 100 / 500)
    assert M.card_move_s((73, 10, 0), (649, 107, 1), 10.0, 10.0, lim=slow) > M.card_move_s((73, 10, 0), (649, 107, 1), 10.0, 10.0)


# ---- commands ---------------------------------------------------------------------------------------------------

def test_a_level_change_goes_by_the_well():
    kinds = [k for k, _ in M.travel_segments((433, 10, 0), (577, 107, 1))]
    assert kinds == ["track", "lift", "track"]
    assert M.travel_s((433, 10, 0), (577, 107, 1)) == pytest.approx(M.move_s(dx=433) + M.move_s(dz=100) + M.move_s(dx=577, dy=97))
    assert M.travel_segments((73, 10, 0), (73, 107, 0)) == [("reach", M.move_s(dy=97))]
    assert M.travel_segments((73, 10, 0), (73, 10, 0)) == []


def test_touch_is_slow_and_an_empty_pocket_is_the_slowest():
    assert M.touch_s(M.drop_mm(0.0)) == pytest.approx(41.3 / 5)              # 8.3 s down to an empty floor
    assert M.touch_s(M.drop_mm(100 * P.CARD_THICKNESS_MM)) == pytest.approx((41.3 - 30.5) / 5)   # 2.2 s onto a full pocket
    assert M.drop_mm(0.0, floor_rise_mm=P.TRAY_FLOOR_RISE_MM) == pytest.approx(39.5)
    assert M.lift_s(41.3) < 1.0 < M.touch_s(41.3) / 8


def test_home_is_timed_from_where_the_head_is():
    at_home = M.home_s()
    assert 3 < at_home < 4
    assert M.home_s(x_mm=649) == pytest.approx(at_home + 649 / L.homing_speed_x)
    assert M.home_s(depth_mm=41.3, levels_below_top=1) == pytest.approx(at_home + (41.3 + 100) / L.homing_speed_z)


def test_card_move_s_equals_the_twins_clock_for_an_intake_by_the_station():
    twin = Twin(params=P.Params(faults=P.FaultRates(), touch_noise_mm=0.0), layout=P.ENCLOSED_LAYOUT)
    twin.load(10, ["a", "b", "c"])
    c = Controller(twin)
    pos = lambda p: (*p.xyz[:2], p.level)
    feed, dst = twin.pockets[10], twin.pockets[15]
    col, row, level = twin.station_position
    station = (P.WELL_TO_FIRST_COLUMN_MM + col * P.PITCH_X_MM, P.REACH_HOME_TO_REAR_ROW_MM + row * P.PITCH_Y_MM, level)
    before = twin.clock_s
    c.intake(15)
    first = M.card_move_s(pos(feed), pos(dst), 3 * P.CARD_THICKNESS_MM, 0.0, start=(0.0, 0.0, P.BLOCKS_HIGH - 1), station=station,   # HOME ends on the top level
                          src_floor_rise_mm=P.TRAY_FLOOR_RISE_MM)
    assert twin.clock_s - before == pytest.approx(first)
    before = twin.clock_s
    c.intake(15)
    second = M.card_move_s(pos(feed), pos(dst), 2 * P.CARD_THICKNESS_MM, P.CARD_THICKNESS_MM, start=pos(dst), station=station,
                           src_floor_rise_mm=P.TRAY_FLOOR_RISE_MM)
    assert twin.clock_s - before == pytest.approx(second)
    assert sum(twin.time_by.values()) == pytest.approx(twin.clock_s)
    assert twin.time_by["photo"] == pytest.approx(2 * M.photo_s())


def test_power_loss_drops_the_card_without_charging_a_release():
    twin = Twin(params=P.Params(faults=P.FaultRates(), touch_noise_mm=0.0))
    twin.load(15, ["a"]); twin.home()
    twin.goto_pocket(15); twin.touch(); twin.grip(); twin.lift()
    before = twin.clock_s
    twin.power_loss()
    assert twin.clock_s == before and "release" not in twin.time_by


# ---- the two jobs (times.py) ------------------------------------------------------------------------------------

def test_the_job_report_runs_and_its_deck_pull_makes_the_planners_number_of_moves():
    import times
    filed = times.intake(per_pocket=2, cards=6)
    assert filed["moves"] == 6 and filed["by"]["photo"] == pytest.approx(6 * M.photo_s())
    assert sum(filed["by"].values()) == pytest.approx(filed["s"])
    assert filed["find_saves_s"] > filed["by"]["touch"] > 0          # T-0137: the find saves more than the touches now take
    pull = times.deck_pull(per_pocket=6, size=12)            # asserts inside that its count equals software/planner_sim's
    top = times.deck_pull(per_pocket=6, size=12, layout=times.SCRATCH_ON_TOP)      # as before T-0196: 8 and 9
    assert pull["moves"] == top["moves"] and pull["well_trips"] < top["well_trips"] and pull["s"] < top["s"]
