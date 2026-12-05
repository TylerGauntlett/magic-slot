"""The carried-card travel rule in the twin (ADR-0016 Amendment 1, A2; T-0123). Run: python3 -m pytest simulation/twin

While the pump is on, the track and the lift move only with the cup at or behind the rear-row centre plus the 0.75 mm
placing budget (motion Y grows toward the front). A held card forward of that line is drawn back first, and reaches
forward again after the track. An empty head travels as before.
"""
import random

import pytest

import movetime as M
import params as P
from controller import Controller
from twin import Twin

REAR, FRONT = M.REAR_ROW_Y_MM, M.REAR_ROW_Y_MM + P.PITCH_Y_MM     # motion Y of the two rows: 10 and 107


def at(twin: Twin, pocket_id: int) -> tuple[float, float, int]:
    p = twin.pockets[pocket_id]
    return (p.xyz[0], p.xyz[1], p.level)


def track_moves_forward_of_the_line(path) -> list:
    """Every straight move of a path that moves the track or the lift with the cup forward of the rule's line."""
    return [(a, b) for a, b in zip(path, path[1:]) if (a[0] != b[0] or a[2] != b[2]) and max(a[1], b[1]) > M.RULE_LINE_Y_MM]


def enclosed() -> Twin:
    return Twin(params=P.Params(faults=P.FaultRates(), touch_noise_mm=0.0), layout=P.ENCLOSED_LAYOUT)


# ---- movetime: the path ---------------------------------------------------------------------------------------

def test_the_line_is_the_one_cad_and_the_sweep_use():
    # finding T-0121: bin-frame y >= 144.75 = rear-row centre 145.5 - 0.75; motion Y = 155.5 - bin y
    assert M.RULE_LINE_Y_MM == pytest.approx(P.REAR_ROW_Y_BIN_MM + P.REACH_HOME_TO_REAR_ROW_MM - 144.75)


def test_a_carried_card_goes_rear_row_track_then_reach():
    a, b = (73.0, FRONT, 0), (433.0, FRONT, 0)
    assert M.travel_path(a, b, carrying=True) == [a, (73.0, REAR, 0), (433.0, REAR, 0), b]
    assert [k for k, _ in M.travel_segments(a, b, carrying=True)] == ["reach", "track", "reach"]
    assert M.travel_s(a, b, carrying=True) == pytest.approx(2 * M.move_s(dy=P.PITCH_Y_MM) + M.move_s(dx=360))


def test_an_empty_head_travels_as_before():
    a, b = (73.0, FRONT, 0), (433.0, FRONT, 0)
    assert M.travel_path(a, b) == [a, b]
    assert M.travel_segments(a, b) == [("track", M.move_s(dx=360))]
    assert M.travel_path((433.0, REAR, 0), (577.0, FRONT, 1)) == [(433.0, REAR, 0), (0.0, REAR, 0), (0.0, REAR, 1), (577.0, FRONT, 1)]


def test_a_carried_level_change_draws_back_before_the_well_and_reaches_last():
    a, b = (433.0, FRONT, 0), (577.0, FRONT, 1)
    assert M.travel_path(a, b, carrying=True) == [a, (433.0, REAR, 0), (0.0, REAR, 0), (0.0, REAR, 1), (577.0, REAR, 1), b]
    assert [k for k, _ in M.travel_segments(a, b, carrying=True)] == ["reach", "track", "lift", "track", "reach"]


def test_along_one_column_or_behind_the_line_nothing_changes():
    same_column = ((73.0, FRONT, 0), (73.0, REAR, 0))
    assert M.travel_path(*same_column, carrying=True) == M.travel_path(*same_column) == list(same_column)
    behind = ((73.0, REAR, 0), (433.0, REAR + 0.5, 0))           # inside the 0.75 mm slack: a diagonal is still allowed
    assert M.travel_path(*behind, carrying=True) == list(behind)
    from_home = ((0.0, 0.0, 1), (433.0, REAR, 1))
    assert M.travel_path(*from_home, carrying=True) == list(from_home)


def test_a_carried_travel_costs_what_mech_derived():
    """ADR-0016 Amendment 1: 0.64 s longer on average between storage pockets, 1.37 s at worst (section_check.py)."""
    twin = enclosed()
    storage = [at(twin, p.pocket_id) for p in twin.pockets.values() if p.role == "storage"]
    extra = [M.travel_s(a, b, carrying=True) - M.travel_s(a, b) for a in storage for b in storage if a != b]
    assert sum(extra) / len(extra) == pytest.approx(0.64, abs=0.005)
    assert max(extra) == pytest.approx(2 * M.move_s(dy=P.PITCH_Y_MM)) == pytest.approx(1.37, abs=0.005)
    assert min(extra) == 0.0                                       # rear row to rear row, or one column


@pytest.mark.parametrize("seed", range(20))
def test_no_path_ever_moves_the_track_with_a_card_forward_of_the_line(seed):
    rng = random.Random(seed)
    for _ in range(200):
        a = (rng.choice([0.0, 73.0, 289.0, 649.0]), rng.uniform(0, P.TRAVEL_Y_MM), rng.randint(0, 1))
        b = (rng.choice([0.0, 145.0, 433.0, 649.0]), rng.uniform(0, P.TRAVEL_Y_MM), rng.randint(0, 1))
        path = M.travel_path(a, b, carrying=True)
        assert path[0] == a and path[-1] == b
        assert not track_moves_forward_of_the_line(path), (a, b, path)
        assert M.travel_s(a, b, carrying=True) >= M.travel_s(a, b) - 1e-9


# ---- the twin -------------------------------------------------------------------------------------------------

def test_the_twin_draws_a_held_card_back_and_charges_it():
    twin = enclosed()
    twin.load(10, ["a"])                                 # front row, bottom level, column 0
    twin.home()
    twin.goto_pocket(10)
    twin.touch()
    twin.grip()
    twin.lift()
    before, reach_before = twin.clock_s, twin.time_by.get("reach", 0.0)
    twin.goto_pocket(14)                                  # front row, same level, column 4
    assert twin.path == [at(twin, 10), (at(twin, 10)[0], REAR, 0), (at(twin, 14)[0], REAR, 0), at(twin, 14)]
    assert twin.clock_s - before == pytest.approx(M.travel_s(at(twin, 10), at(twin, 14), carrying=True))
    assert twin.time_by["reach"] - reach_before == pytest.approx(2 * M.move_s(dy=P.PITCH_Y_MM))
    assert twin.carry_track_ys == [REAR]


def test_no_track_motion_with_a_card_held_and_the_head_forward_of_the_rear_row():
    """Acceptance criterion 1: a whole service session (intake by the station, then a retrieval with a dig) on the
    enclosed wall, checked at every travel the twin made with the pump on."""
    twin = enclosed()
    c = Controller(twin)
    ids = []
    twin.load(c.input, [f"card{i}" for i in range(6)])
    for dst in (10, 14, 6, 15, 15, 33):                  # front and rear rows, both levels
        ids.append(c.intake(dst))
    c.retrieve(ids[3])                                    # under one card in 15: one card dug onto scratch and back
    c.present()
    assert twin.carry_track_ys, "nothing was carried"
    assert max(twin.carry_track_ys) <= M.RULE_LINE_Y_MM
    assert any(y == REAR for y in twin.carry_track_ys)


def test_park_with_the_pump_on_draws_back_and_returns():
    twin = enclosed()
    twin.load(14, ["a"])
    twin.home()
    twin.goto_pocket(14)
    twin.touch()
    twin.grip()
    twin.lift()
    twin.park()
    x = at(twin, 14)[0]
    assert twin.path == [(x, FRONT, 0), (x, REAR, 0), (0.0, REAR, 0), (0.0, REAR, 1), (0.0, FRONT, 1)]
    assert (twin.x_mm, twin.y_mm, twin.level) == (0.0, FRONT, 1)
    assert max(twin.carry_track_ys) <= M.RULE_LINE_Y_MM


def test_card_move_s_equals_the_twins_clock_for_a_front_row_filing():
    twin = enclosed()
    twin.load(28, ["a"])
    c = Controller(twin)
    col, row, level = twin.station_position
    station = (P.WELL_TO_FIRST_COLUMN_MM + col * P.PITCH_X_MM, REAR + row * P.PITCH_Y_MM, level)
    c.intake(6)                                           # homes first; the next one starts from pocket 6
    twin.load(28, ["b"])
    before = twin.clock_s
    c.intake(14)                                          # front row, other level: draw-back at the station, reach at the end
    want = M.card_move_s(at(twin, 28), at(twin, 14), P.CARD_THICKNESS_MM, 0.0, start=at(twin, 6), station=station,
                         src_floor_rise_mm=P.TRAY_FLOOR_RISE_MM)
    assert twin.clock_s - before == pytest.approx(want)
    without = want - M.travel_s(station, at(twin, 14), carrying=True) + M.travel_s(station, at(twin, 14))
    dx = at(twin, 14)[0]                                  # station on the rear row, other level: only the diagonal out of the well splits
    assert want - without == pytest.approx(M.move_s(dx=dx) + M.move_s(dy=P.PITCH_Y_MM) - M.move_s(dx=dx, dy=P.PITCH_Y_MM))
