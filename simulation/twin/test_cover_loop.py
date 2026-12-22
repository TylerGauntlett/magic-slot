"""The cover loop and MEASURE_WALL as machine.cfg runs them (T-0229; ICD-03 section 1 "The cover loop", sections 2 and 4).

The firmware refuses every motor command `E_COVER_OPEN` first while the loop is open, lets a command already running
finish (Klipper runs `cover_loop`'s press_gcode between commands), and leaves the head not homed and the wall uncounted.
MEASURE_WALL is a stepped search whose clock the twin now charges move by move (`movetime.measure_wall_plan`);
`simulation/klipper/replay.py` holds the planned part to Klipper's own planner in every end-to-end stream.
"""
from pathlib import Path

import pytest

import catalog
import movetime as M
import params as P
import twin as T

ROOT = Path(__file__).resolve().parents[2]
MOVERS = {                                    # one call of each motor command, with arguments that would otherwise pass
    "home": (), "park": (), "goto_pocket": (2,), "goto_station": (), "touch": (), "lift": (), "cal_touch": (2, 0.0, 0.0),
    "tray_release": (10,), "measure_wall": (),
}


def machine(n: int = 3) -> T.Twin:
    t = T.Twin(layout=P.ENCLOSED_LAYOUT, wall=P.Wall(n),
               params=P.Params(faults=P.FaultRates(), touch_noise_mm=0.0, place_error_mm=0.0))
    t.home()
    t.measure_wall()
    return t


def refused(fn, *args) -> T.MotionError:
    with pytest.raises(T.MotionError) as e:
        fn(*args)
    return e.value


def test_the_commands_that_check_the_loop_are_icd03s():
    icd = " ".join(next((ROOT / "docs" / "interfaces").glob("ICD-03-*.md")).read_text().split())
    assert ("Every command that moves a motor (`HOME`, `PARK`, `GOTO_POCKET`, `GOTO_STATION`, `TOUCH`, `LIFT`, `CAL_TOUCH`, "
            "`TRAY_RELEASE`, `MEASURE_WALL`) refuses `E_COVER_OPEN` **before any other check**") in icd
    assert set(T.COVER_COMMANDS) == set(MOVERS) and set(T.COVER_COMMANDS) <= set(T.COMMANDS)
    assert "E_COVER_OPEN" not in T.FIRMWARE_ONLY_ERRORS


@pytest.mark.parametrize("command", sorted(MOVERS))
def test_every_motor_command_refuses_first_and_moves_nothing(command):
    """Open, each one is `E_COVER_OPEN` before anything else: before `E_NOT_HOMED` (the loop made the head not homed)
    and before `E_CARD_HELD` (a card on the cup). Nothing moves, no time passes, the pump stays on."""
    t = machine()
    t.goto_pocket(2)
    t.grip()
    t.open_cover()
    before = (t.x_mm, t.y_mm, t.level, t.depth_mm, t.pump, round(t.clock_s, 9))
    assert refused(getattr(t, command), *MOVERS[command]).code == "E_COVER_OPEN"
    assert (t.x_mm, t.y_mm, t.level, t.depth_mm, t.pump, round(t.clock_s, 9)) == before


def test_the_rest_still_work_with_the_loop_open():
    """GRIP, RELEASE, LIGHTS, SET_POCKET_OFFSET and SET_LEVEL_OFFSET move no motor (ICD-03)."""
    t = machine()
    t.open_cover()
    t.grip()
    t.release()
    t.lights(True)
    t.lights(False)
    t.set_pocket_offset(2, 0.1, -0.1)
    t.set_level_offset(0, 0.2)
    assert t.offsets[2] == (0.1, -0.1) and t.level_dz[0] == 0.2


def test_a_command_running_when_it_opens_finishes_and_the_head_holds_there():
    """The person lifts a lid while GOTO_POCKET runs: the move ends over the pocket (the twin's commands are whole, which
    is Klipper's case: press_gcode runs between commands); the head stays there, the pump as it was. Then not homed,
    the count forgotten: `E_COVER_OPEN` while open, `E_NOT_HOMED` after it closes until HOME, and a pocket beyond the
    starter refused until MEASURE_WALL."""
    t = machine(4)
    far = max(t.pockets, key=lambda pid: t.pockets[pid].xyz[0])
    t.goto_pocket(far)
    x = t.x_mm
    t.open_cover()
    assert t.cover_open and not t.homed and t.wall_columns == 0 and t.x_mm == x
    assert ("cover_opened", far, ()) in t.events and t.at == far
    assert refused(t.goto_pocket, 2).code == "E_COVER_OPEN"
    t.close_cover()
    assert not t.cover_open and t.events[-1][0] == "cover_closed"
    assert refused(t.goto_pocket, 2).code == "E_NOT_HOMED"
    t.home()
    assert t.x_mm == 0.0
    e = refused(t.goto_pocket, far)
    assert e.code == "E_UNKNOWN_POCKET" and "MEASURE_WALL first" in str(e)
    t.measure_wall()
    t.goto_pocket(far)


def test_a_release_with_a_cover_off_lays_the_card_on_the_pile_the_cup_rests_on():
    """T-0314: the head holds where it is (ICD-03 section 4), so RELEASE, which still works, does what it does with the
    cover on: down on a pile the card joins it, over the pocket it falls into the mouth, at the station it is lost."""
    for where, ends in (("down", "stack"), ("up", "lodged"), ("station", "lost")):
        t = machine()
        t.load(2, ["below"])
        t.load(3, ["card"])
        t.goto_pocket(3), t.touch(), t.grip(), t.lift()
        if where == "station":
            t.goto_station(), t.lights(True)
        else:
            t.goto_pocket(2)
        if where == "down":
            t.touch()
        t.open_cover()
        assert t.held and t.at == (None if where == "station" else 2) and t.homed is False
        assert t.visible_printing() == ("card" if where == "station" else None)     # still over the camera, still lit
        t.release()
        pocket = t.pockets[2]
        assert [c.printing for c in {"stack": pocket.stack[1:], "lodged": pocket.lodged, "lost": t.lost}[ends]] == ["card"], where
        assert not t.held and t.count() == 2


@pytest.mark.parametrize("order", ("grip, open", "open, grip"))
def test_a_cup_gripping_a_pile_takes_the_card_when_home_raises_it(order):
    """T-0314: LIFT is refused with the cover off, and HOME, the first move after it closes, raises the lift with the pump
    on: that is where the card comes off the pile, and it is still on the cup in the well."""
    t = machine()
    t.load(2, ["below", "top"])
    t.goto_pocket(2), t.touch()
    for step in order.split(", "):
        t.grip() if step == "grip" else t.open_cover()
    assert refused(t.lift).code == "E_COVER_OPEN" and not t.held
    t.close_cover()
    assert refused(t.lift).code == "E_NOT_HOMED" and not t.held
    t.home()
    assert [c.printing for c in t.held] == ["top"] and t.vacuum_ok() and t.at is None and not t.down
    assert t.printings() == {2: ["below"]} and t.count() == 2


def test_opened_during_measure_wall_the_search_stops_where_it_is():
    """machine.cfg's `_WALL_COVER` reads the loop after every settle: the search stops there (fault 3), `E_COVER_OPEN`,
    the cart left at the starter's window (not taken back to the well), not homed, no count."""
    t = machine(3)
    t.open_cover(during="measure_wall")
    e = refused(t.measure_wall)
    assert e.code == "E_COVER_OPEN" and "stopped where it was" in str(e)
    ws = M.WALL_SEARCH
    assert t.x_mm == ws.striker(ws.wall_min) - ws.window == 428.0
    assert t.cover_open and not t.homed and t.wall_columns == 0 and t.wall_travel_mm is None
    t.close_cover()
    t.home()
    assert t.measure_wall() == pytest.approx(654.5) and t.wall_columns == 3
    with pytest.raises(ValueError):
        t.open_cover(during="goto_pocket")


def test_a_column_added_or_taken_off_opens_and_closes_the_loop():
    t = machine(3)
    t.park()
    t.add_column()
    kinds = [e[0] for e in t.events]
    assert kinds[-3:] == ["cover_opened", "wall_changed", "cover_closed"] and not t.cover_open
    t.home()
    t.measure_wall()
    t.park()
    t.remove_column(2)
    kinds = [e[0] for e in t.events]
    assert kinds[-4:] == ["cover_opened", "wall_changed", "column_removed", "cover_closed"] and not t.cover_open


# ---- MEASURE_WALL's clock (machine.cfg's stepped search; movetime.measure_wall_plan) -------------------------------------

def test_the_search_settings_are_machine_cfgs():
    ws = M.WALL_SEARCH
    assert (ws.window, ws.step, ws.settle_s, ws.wall_min, ws.wall_max, ws.f_wall) == (10.0, 0.5, 0.02, 2, 4, 40.0)
    assert [ws.striker(n) for n in (2, 3, 4)] == [P.Wall(n).striker_travel_mm for n in (2, 3, 4)] == [438.0, 654.0, 870.0]
    assert ws.steps == 40


@pytest.mark.parametrize("n, steps", ((2, 21), (3, 61), (4, 101)))
def test_the_plan_steps_through_each_window_and_reads_the_first_grid_point_past_the_trip(n, steps):
    """At the drawn backlash (0.45 mm) the trip is 0.45 past the nominal striker: 21 steps in the starter's window,
    40 more in each window passed (T-0169's 21, 61, 101). The reading is the next 0.5 mm point: 0.05 past the trip."""
    t = machine(n)
    plan = t.last_wall_plan
    assert plan.steps == steps and plan.fault == 0 and plan.hit == P.Wall(n).striker_travel_mm + 0.5
    assert t.wall_travel_mm == plan.hit and t.wall_columns == n
    pieces = 1 + 2 * (n - 1) + 2 * steps + 1           # G4 in the well; each run and its G4; each step and its G4; the way back
    assert len(plan.blocks) == pieces


def test_a_restarted_piece_costs_the_buffer_and_m400s_poll():
    """A piece of planned length d after an M400 and before the next: POLL x (floor((BUFFER + d) / POLL) + 1). A 20 ms
    settle or a 0.5 mm step (25 ms) takes 0.3 s; a step therefore 0.6 s with its settle."""
    assert M.restarted_s(0.02) == pytest.approx(0.3)
    step = M.move_s(dx=0.5, feed=M.WALL_SEARCH.f_wall)
    assert 0.02 < step < 0.05 and M.restarted_s(step) == pytest.approx(0.3)
    assert M.restarted_s(0.0) == pytest.approx(0.3) and M.restarted_s(0.1) == pytest.approx(0.4)


@pytest.mark.parametrize("n, low, high", ((2, 18, 19), (3, 48, 50), (4, 79, 81)))
def test_the_twins_clock_charges_the_search_as_it_runs(n, low, high):
    """18.5, 49.1, 79.7 s [derived from assumed: machine.cfg's limits, Klipper v0.14.0's buffer and poll]: about 0.6 s a
    step, not T-0169's and T-0223's 0.25 (12, 31, 50 s; ICD-03 section 1 still says so: proposed to fw)."""
    t = machine(n)
    t.park()
    mark = t.clock_s
    t.measure_wall()
    plan = t.last_wall_plan
    assert t.clock_s - mark == pytest.approx(plan.wall_s) and low < plan.wall_s < high
    assert plan.klipper_s == pytest.approx(sum(s for _, s in plan.blocks)) and plan.klipper_s < plan.wall_s / 2


def test_with_no_striker_the_search_runs_every_window_and_homes_back():
    t = machine(3)
    t.wall_closed = False
    assert t.striker_mm is None
    e = refused(t.measure_wall)
    assert e.code == "E_WALL_COUNT" and "no trip" in str(e)
    plan = t.last_wall_plan
    assert plan.steps == 3 * 40 and plan.hit == 0 and plan.home_s > 0 and t.x_mm == 0.0 and t.homed


def test_a_trip_outside_every_window_is_the_firmwares_fault():
    """A striker 15 mm past the three-column one (a joint far apart): the run to the four-column window passes it, the
    window's first reading is pressed (fault 2), back by HOME."""
    t = machine(3)
    t.seams_mm[0] = 15.0
    e = refused(t.measure_wall)
    assert e.code == "E_WALL_COUNT" and "outside every window" in str(e) and "whole column count" in str(e)
    assert t.last_wall_plan.fault == 2 and t.last_wall_plan.home_s > 0 and t.wall_columns == 0


def test_from_off_the_well_it_starts_where_the_cart_is():
    """machine.cfg does not go to the well first: Z to travel height, Y home, then the run to the starter's window from
    wherever the cart is (ICD-03 sends it after HOME; the twin follows the macro anyway)."""
    t = machine(3)
    far = max(t.pockets, key=lambda pid: t.pockets[pid].xyz[0])
    t.goto_pocket(far)
    t.measure_wall()
    plan = t.last_wall_plan
    assert plan.blocks[0][0] == "reach" and plan.hit == 654.5 and (t.x_mm, t.y_mm, t.at) == (0.0, 0.0, None)


# ---- the twin's catalog writes each pocket's column (ICD-05 section 3.2; T-0170's proposal) -----------------------------

@pytest.mark.parametrize("n", (2, 3, 4))
def test_new_db_writes_every_pockets_column(n):
    t = T.Twin(layout=P.ENCLOSED_LAYOUT, wall=P.Wall(n))
    db = catalog.new_db(t.pockets.values())
    rows = dict(db.execute("SELECT pocket_id, column_no FROM pocket"))
    assert rows == {pid: p.column for pid, p in t.pockets.items()}
    assert set(rows.values()) == set(range(n)) and None not in rows.values()
