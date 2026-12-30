"""The enclosed machine of ADR-0015 and ADR-0016 in the twin (T-0063): photo station, level change in the well,
front trays, power loss and a card that stays on the cup at a blocked mouth."""
import pytest

import calibrate
import catalog
import movetime as M
import params as P
from controller import Controller, Fault
from twin import MotionError, Twin, default_pockets

L = P.ENCLOSED_LAYOUT
FEED, OUT, REJECT = 10, 11, 12
STATION, BAY = L.station
LOW, LOW2, HIGH = 15, 25, 32           # storage: two on the bottom level, one on the top level


def machine(cards=("a", "b", "c"), **faults):
    t = Twin(params=P.Params(faults=P.FaultRates(**faults), touch_noise_mm=0.0), layout=L)
    t.load(FEED, list(cards))
    t.home(); t.measure_wall()    # counted, as the service does after HOME (T-0245)
    return t


def pick(t, pocket):
    t.goto_pocket(pocket); t.touch(); t.grip(); t.lift()


def place(t, pocket):
    t.goto_pocket(pocket); h = t.touch(); t.release(); t.lift()
    return h


# ---- layout ---------------------------------------------------------------------------------------------

def test_enclosed_layout_has_29_storage_pockets_and_no_station_pockets():
    pockets = default_pockets(layout=L)
    assert len(pockets) == 34 and sum(p.role == "storage" for p in pockets) == 29
    assert {p.pocket_id for p in pockets if p.tray} == {FEED, OUT, REJECT}
    assert {p.role for p in default_pockets(layout=L, with_station=True) if p.pocket_id in L.station} == {"station"}


@pytest.mark.parametrize("position, text", [(STATION, ""), (BAY, "the camera bay has no floor")])
def test_a_station_position_is_no_pocket_and_holds_no_card_and_is_not_catalogued(position, text):
    """There is no floor there, so GOTO_POCKET and CAL_TOUCH refuse both positions with one text each, before anything
    moves (T-0313; machine.cfg's `_GOTO` and `CAL_TOUCH`). Only GOTO_STATION goes to the station."""
    t = machine()
    t.set_pocket_offset(position, 0.4, -0.3)                             # stored all the same: calibration sends the station's
    t.load(LOW, ["p"]); t.goto_pocket(LOW); t.touch(); t.grip(); t.lift()
    before, clock = (t.x_mm, t.y_mm, t.z_mm, t.at, t.over_pocket), t.clock_s
    for call in (lambda: t.goto_pocket(position), lambda: t.cal_touch(position, 0.0, 0.0)):
        with pytest.raises(MotionError) as e:
            call()
        assert (e.value.code, e.value.detail) == ("E_UNKNOWN_POCKET", text)
    assert (t.x_mm, t.y_mm, t.z_mm, t.at, t.over_pocket) == before and t.clock_s == clock
    assert t.held and not t.probe_locked
    t.goto_station()
    with pytest.raises(MotionError) as e:                                # and not from the station either
        t.goto_pocket(position)
    assert (e.value.code, e.value.detail) == ("E_UNKNOWN_POCKET", text) and t.at_station
    with pytest.raises(KeyError):
        t.load(position, ["x"])
    db = catalog.new_db(t.pockets.values())
    assert db.execute("SELECT COUNT(*) FROM pocket WHERE pocket_id = ?", (position,)).fetchone()[0] == 0


def test_bare_roles_still_build_all_36_positions_for_cad():
    pockets = default_pockets(P.ENCLOSED_ROLES)                  # cad/parts/bin_shell.py calls it this way
    assert len(pockets) == 36 and not any(p.tray for p in pockets)


def test_a_tray_floor_is_higher_so_its_mouth_reads_lower():
    t = machine()
    assert t.pockets[FEED].floor_mm - t.pockets[LOW].floor_mm == pytest.approx(P.TRAY_FLOOR_RISE_MM)
    assert t.pockets[LOW].mouth_mm == P.POCKET_MOUTH_MM == 37.8
    assert t.pockets[FEED].mouth_mm == 36.0
    assert t.pockets[FEED].mouth_mm > P.POCKET_CAPACITY * P.CARD_THICKNESS_MM      # a full tray is still below its mouth


# ---- photo station --------------------------------------------------------------------------------------

def test_the_camera_sees_a_card_only_at_the_station_with_the_lights_on():
    t = machine()
    pick(t, FEED)
    assert t.visible_printing() is None                          # over the feed tray
    t.goto_station()
    assert t.at_station and t.at is None
    assert t.visible_printing() is None                          # dark
    t.lights(True)
    assert t.visible_printing() == "c"
    t.goto_pocket(HIGH)
    assert not t.at_station and t.visible_printing() is None


def test_the_picture_is_off_centre_as_a_pocket_is_by_what_the_offset_leaves():
    """T-0314: GOTO_STATION goes to the drawn centre plus the station's stored offset (machine.cfg `_GOTO`), so the
    picture's error is the station's real misplacement less that offset, plus the placing error, as over a pocket. The
    placing error is drawn from a stream of its own: a visit to the station moves no other draw of a seeded run."""
    t = machine()
    e = t.params.place_error_mm
    assert e > 0
    t.misplaced[STATION] = (0.8, -0.5)
    for offset, left in (((0.0, 0.0), (-0.8, 0.5)), ((0.8, -0.5), (0.0, 0.0)), ((1.8, -0.5), (1.0, 0.0))):
        t.set_pocket_offset(STATION, *offset)
        stream, seen = t.rng.getstate(), set()
        for _ in range(20):
            t.goto_station()
            assert abs(t.xy_error_mm[0] - left[0]) <= e and abs(t.xy_error_mm[1] - left[1]) <= e, (offset, t.xy_error_mm)
            seen.add(t.xy_error_mm)
        assert len(seen) == 20 and t.rng.getstate() == stream
    before = t.x_mm, t.y_mm
    t.set_pocket_offset(STATION, 0.0, 0.0)                       # storing moves nothing; the next visit uses it
    assert (t.x_mm, t.y_mm) == before and before != (t.goto_station(), (t.x_mm, t.y_mm))[1]


@pytest.mark.parametrize("axis, sign", [(0, 1), (0, -1), (1, 1), (1, -1)])
def test_the_camera_reads_nothing_once_a_wall_hides_an_edge_of_the_card(axis, sign):
    """T-0335: up to ICD-06 section 1's limit, across or along, the card is read; past it the answer is that of a picture
    nothing can be read from. The card stays on the cup, and looking draws nothing from any random stream."""
    t = machine()
    t.params.place_error_mm = 0.0
    pick(t, FEED)
    limit = P.STATION_CARD_IN_VIEW_MM[axis]
    for off, seen in ((limit - 0.01, "c"), (limit + 0.01, None)):
        t.misplaced[STATION] = tuple(sign * off if a == axis else 0.0 for a in (0, 1))
        t.goto_station(); t.lights(True)
        streams = t.rng.getstate(), t._station_rng.getstate()
        assert t.visible_printing() == seen, (axis, sign, off)
        assert (t.rng.getstate(), t._station_rng.getstate()) == streams and [c.printing for c in t.held] == ["c"]


def test_a_card_from_a_tray_left_out_is_that_much_further_along_in_the_picture():
    """The tray slides out to the front, the way the reach grows, so its cards hang that far to the front of the cup."""
    t = machine()
    t.params.place_error_mm = 0.0
    t.pull_tray(FEED)
    t.force_next("unseated"); t.push_tray(FEED)
    pick(t, FEED)
    assert t.hang_mm == (0.0, P.TRAY_UNSEATED_MM) and P.TRAY_UNSEATED_MM < P.STATION_CARD_IN_VIEW_MM[1]
    room = P.STATION_CARD_IN_VIEW_MM[1] - P.TRAY_UNSEATED_MM
    for cup, seen in ((0.0, "c"), (room - 0.01, "c"), (room + 0.01, None), (-room - 0.01, "c")):
        t.misplaced[STATION] = (0.0, -cup)
        t.goto_station(); t.lights(True)
        assert t.visible_printing() == seen, cup


@pytest.mark.parametrize("sign", (1, -1))
def test_a_misplaced_wall_is_unreadable_until_it_is_calibrated(sign):
    """T-0335: a wall 2.9 mm to one side of its feed tray is past what the station keeps in view across and inside what a stored
    offset can take (3.0 mm). Its cards are unreadable before calibration, read after it, and unreadable again once the station's
    offset is lost. With the feed tray off by the same 2.9 mm the card hangs off by it too, and is read uncalibrated (T-0493)."""
    off = sign * 2.9
    assert P.STATION_CARD_IN_VIEW_MM[0] < abs(off) < P.MAX_POCKET_OFFSET_MM

    def reads(calibrated, lost=False, feed=0.0):
        t = machine(cards=())
        t.params.place_error_mm = 0.0
        t.misplaced = {position: (off, 0.0) for position in (*t.pockets, *L.station)} | {FEED: (feed, 0.0)}
        if calibrated:
            calibrate.calibrate(t)                                # the machine's own job, tried on the twin (T-0131)
            assert t.offsets[STATION] == pytest.approx((off, 0.0), abs=0.05)
        if lost:
            t.set_pocket_offset(STATION, 0.0, 0.0)
        t.load(FEED, ["a", "b", "c"])
        pick(t, FEED)
        t.goto_station(); t.lights(True)
        assert [c.printing for c in t.held] == ["c"]
        return t.visible_printing()

    assert reads(calibrated=False) is None
    assert reads(calibrated=False, feed=off) == "c"
    assert reads(calibrated=True) == "c"
    assert reads(calibrated=True, lost=True) is None


def test_station_refusals():
    t = machine()
    pick(t, FEED)
    t.goto_station()
    with pytest.raises(MotionError) as e:
        t.touch()                                                # no floor under the card
    assert e.value.code == "E_NOT_AT_POCKET" and not t.down and [c.printing for c in t.held] == ["c"]   # ICD-03: nothing moved
    t.goto_pocket(HIGH); t.touch()
    with pytest.raises(MotionError) as e:
        t.goto_station()
    assert e.value.code == "E_HEAD_DOWN"


def test_a_machine_without_a_station_is_refused():
    """T-0130: the camera reads a card only at the station, so a twin without one could never read a card."""
    with pytest.raises(ValueError, match="no photo station"):
        Twin(layout=P.Layout("no station", P.ENCLOSED_ROLES))
    with pytest.raises(ValueError, match="give the layout"):     # pockets built from bare roles do not say where it is
        Twin(default_pockets(P.ENCLOSED_ROLES))


def test_a_card_released_over_the_station_is_lost_not_filed():
    t = machine()
    pick(t, FEED); t.goto_station(); t.release()
    assert [c.printing for c in t.lost] == ["c"] and t.count() == 3
    assert t.events[-1][0] == "dropped"


def test_intake_stops_over_the_station_and_files_what_the_camera_read():
    t = machine()
    seen = []
    go = t.goto_station
    t.goto_station = lambda: (seen.append(t.held[0].printing), go())[1]
    c = Controller(t)
    for _ in range(3):
        c.intake(HIGH)
    assert seen == ["c", "b", "a"]
    assert t.printings() == {HIGH: ["c", "b", "a"]} and catalog.diff(t, c.db) == {}
    assert not t.lit                                             # the controller switches the lights off again


# ---- level change in the well ---------------------------------------------------------------------------

def test_a_same_level_travel_is_timed_from_its_distance_and_makes_no_well_trip():
    t = machine()
    t.goto_pocket(LOW)                                           # from HOME on the top level: one trip down in the well
    before, trips = t.clock_s, t.well_trips
    t.goto_pocket(LOW2)                                          # the next column: one pitch of 72 mm along the track
    assert t.clock_s - before == pytest.approx(M.move_s(dx=P.PITCH_X_MM)) and t.well_trips == trips == 1


def test_a_level_change_is_a_trip_to_the_well_with_its_time():
    t = machine()
    t.goto_pocket(LOW)                                           # column 5, bottom level: 73 + 5 x 72 = 433 mm from the well
    before, trips = t.clock_s, t.well_trips
    t.goto_pocket(HIGH)                                          # column 7, top level: 577 mm from the well
    # back to the well, up one level, out again: three moves that each start and end at rest
    assert t.clock_s - before == pytest.approx(M.move_s(dx=433) + M.move_s(dz=P.PITCH_Z_MM) + M.move_s(dx=577))
    assert t.clock_s - before > M.move_s(dx=577 - 433) + M.move_s(dz=P.PITCH_Z_MM)     # dearer than a direct run would be
    assert t.well_trips == trips + 1 and t.events[-1] == ("level_change", HIGH, ())


def test_leaving_the_well_costs_the_lift_only_for_the_bottom_level():
    t = machine()                                                # HOME leaves the lift at the top level (ICD-03, T-0104)
    before = t.clock_s
    t.goto_pocket(HIGH)                                          # rear row: 10 mm along the beam as the track runs out
    assert t.clock_s - before == pytest.approx(M.move_s(dx=577, dy=P.REACH_HOME_TO_REAR_ROW_MM)) and t.well_trips == 0
    t.park()                                                     # PARK: track to the well, already on the top level
    before = t.clock_s
    t.goto_pocket(LOW)                                           # column 5, rear row: down one level in the well, then out
    assert t.clock_s - before == pytest.approx(M.move_s(dz=P.PITCH_Z_MM) + M.move_s(dx=433))
    assert t.well_trips == 1


def test_home_and_park_end_in_the_well_on_the_top_level():
    t = machine()
    t.goto_pocket(LOW); t.touch()
    t.home()                                                     # safe with the cup down (ICD-03)
    assert (t.at, t.down, t.level, t.x_mm, t.z_mm) == (None, False, 1, 0.0, P.travel_z(1)) and P.travel_z(1) == -1.0
    t.goto_pocket(LOW)
    before = t.clock_s
    t.park()                                                     # track home, then the lift up a level in the well
    assert (t.level, t.x_mm) == (1, 0.0) and t.clock_s - before == pytest.approx(M.move_s(dx=433) + M.move_s(dz=P.PITCH_Z_MM))


# ---- trays ----------------------------------------------------------------------------------------------

def test_tray_release_pops_a_seated_tray_and_opens_its_switch():
    t = machine()
    assert t.tray_seated(OUT)
    before = t.clock_s
    t.tray_release(OUT)
    assert t.trays[OUT] == P.TRAY_POP_MM and not t.tray_seated(OUT) and t.at == OUT
    out = t.pockets[OUT]
    assert t.clock_s - before == pytest.approx(M.move_s(dx=out.xyz[0], dy=out.xyz[1]) + M.press_s())   # from HOME, on the top level
    t.tray_release(OUT)                                          # already out: nothing more happens
    assert t.trays[OUT] == P.TRAY_POP_MM
    t.pull_tray(OUT)
    assert t.trays[OUT] == P.TRAY_EJECT_MM
    assert t.push_tray(OUT) and t.tray_seated(OUT)


def test_tray_release_refusals():
    t = machine()
    with pytest.raises(MotionError) as e:
        t.tray_release(LOW)                                      # not a tray
    assert e.value.code == "E_UNKNOWN_POCKET"
    t.goto_pocket(HIGH); t.touch()
    with pytest.raises(MotionError) as e:
        t.tray_release(OUT)
    assert e.value.code == "E_HEAD_DOWN"
    with pytest.raises(ValueError):
        t.tray_seated(LOW)


def test_a_pulled_out_tray_touches_below_its_floor_and_gives_no_pick():
    t = machine()
    t.pull_tray(FEED)
    t.goto_pocket(FEED)
    assert t.touch() == -P.TRAY_BAY_DROP_MM < 0                  # the cup lands on the bay floor under where the tray was (T-0104)
    assert t.last_probe_z == pytest.approx(P.travel_z(1) - P.LIFT_REACH_ABOVE_LEVEL_MM)   # a storage floor's height on that level
    t.grip(); t.lift()
    assert not t.held and len(t.pockets[FEED].stack) == 3


def test_an_unseated_tray_reads_open_and_its_cards_ride_off_centre():
    t = machine()
    t.pull_tray(FEED)
    t.force_next("unseated")
    assert not t.push_tray(FEED)
    assert t.trays[FEED] == P.TRAY_UNSEATED_MM and not t.tray_seated(FEED)
    assert t.events[-1][0] == "tray_unseated"
    t.params.place_error_mm = 0.0
    pick(t, FEED)                                                # a controller that ignores the switch
    assert t.hang_mm == (0.0, P.TRAY_UNSEATED_MM)
    t.goto_pocket(HIGH)
    t.xy_error_mm = (0.0, 0.6)                                   # 2.0 + 0.6 along the reach is beyond the 2.5 mm lead-in
    assert t.touch() == t.pockets[HIGH].mouth_mm
    assert [c.printing for c in t.pockets[HIGH].lodged] == ["c"]


def test_the_controller_refuses_to_work_with_a_tray_open():
    t = machine()
    c = Controller(t)
    t.pull_tray(OUT)
    with pytest.raises(Fault) as f:
        c.intake(HIGH)
    assert f.value.kind == "tray_open" and f.value.pocket_id == OUT
    t.push_tray(OUT)
    c.intake(HIGH)
    c.present()
    assert t.trays[OUT] == P.TRAY_POP_MM


# ---- blocked mouth, power loss --------------------------------------------------------------------------

def test_a_blocked_mouth_can_leave_the_card_on_the_cup():
    t = machine()
    pick(t, FEED)
    t.goto_pocket(HIGH)
    t.force_next("blocked")
    assert t.touch() == t.pockets[HIGH].mouth_mm
    assert [c.printing for c in t.held] == ["c"] and t.vacuum_ok() and not t.pockets[HIGH].lodged
    t.lift()
    assert place(t, HIGH) == pytest.approx(P.CARD_THICKNESS_MM)  # a fresh approach goes in
    assert t.printings()[HIGH] == ["c"]


def test_letting_go_on_a_blocked_mouth_leaves_the_card_in_the_mouth():
    t = machine()
    pick(t, FEED)
    t.goto_pocket(HIGH)
    t.force_next("blocked")
    t.touch(); t.release(); t.lift()
    assert [c.printing for c in t.pockets[HIGH].lodged] == ["c"] and HIGH not in t.printings()


def test_zero_rate_new_faults_do_not_disturb_older_seeded_runs():
    def run(**faults):
        t = Twin(params=P.Params(faults=P.FaultRates(missed=0.02, double=0.01, jam=0.005, **faults), seed=3), layout=L)
        t.load(FEED, [str(i) for i in range(40)])
        t.home()
        for _ in range(30):
            pick(t, FEED)
            if t.held:
                place(t, LOW)
        return t.events
    assert run() == run(blocked=0.0, unseated=0.0)


@pytest.mark.parametrize("where, lands", [("down", "stack"), ("up", "mouth"), ("station", "lost"), ("well", "lost")])
def test_power_loss_drops_the_card_where_the_head_is(where, lands):
    t = machine()
    pick(t, FEED)
    if where == "station":
        t.goto_station(); t.lights(True)
    elif where == "well":
        t.park()
    else:
        t.goto_pocket(HIGH)
        if where == "down":
            t.touch()
    t.power_loss()
    assert not t.held and not t.pump and not t.lit and not t.homed and t.count() == 3
    assert {"stack": t.printings().get(HIGH) == ["c"], "mouth": len(t.pockets[HIGH].lodged) == 1, "lost": len(t.lost) == 1}[lands]
    assert t.down == (where == "down")                           # the lift holds; the cup is still where it was
    for command in (t.park, lambda: t.goto_pocket(LOW), t.goto_station, t.touch, lambda: t.tray_release(OUT)):
        with pytest.raises(MotionError) as e:
            command()
        assert e.value.code == "E_NOT_HOMED"
    t.home()
    assert not t.down and t.at is None
    t.goto_pocket(LOW)


# ---- consistency ----------------------------------------------------------------------------------------

def test_lost_diff_compares_dropped_cards_with_the_missing_view():
    t = machine()
    c = Controller(t)
    first = c.intake(HIGH)
    assert catalog.lost_diff(t, c.db) is None
    pick(t, HIGH); t.park(); t.release()                         # the card falls in the well
    assert catalog.diff(t, c.db) == {HIGH: (["c"], [])}
    assert catalog.lost_diff(t, c.db) == ([], ["c"])             # the catalog does not know yet
    with c.db:                                                   # what the service writes (ICD-05 section 3.7)
        c.db.execute("INSERT INTO move_log (ts, card_id, kind, from_pocket, to_pocket, reason) VALUES ('t', ?, 'correction', ?, NULL, 'dropped')", (first, HIGH))
    catalog.rebuild_placement(c.db)
    assert catalog.diff(t, c.db) == {} and catalog.lost_diff(t, c.db) is None
