"""Calibration in the twin (T-0131; ICD-03 sections 1, 5 and 6).

Three things: the two calibration commands behave as ICD-03 and machine.cfg say; a twin built from the drawing touches
exactly as before; and ICD-03 section 6's method, run through the twin's commands (`calibrate.py`), puts every pocket
within 0.5 mm of where it really is on walls built with the errors `lanes/fw/calibration_sim.py` sweeps.
"""
import math
import random
import re
import sys
from collections import Counter
from dataclasses import replace
from pathlib import Path

import pytest

import as_built as B
import calibrate as C
import head
import params as P
import sweeps as S
import twin as T

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "software" / "service"))
import calibration as SV  # noqa: E402  the job the machine runs (test_icd.py runs both too)

WORST_MM = 0.5         # [derived from assumed] T-0131's bar: ICD-03 section 6 b step 5's 0.5 mm, well inside ICD-01's +-0.75
LOW, HIGH = 14, 20     # storage pockets: level 0 rear row col 4; level 1 rear row col 4 (ICD-01 section 2, by column)


def twin(build=None, seed=0, noise=0.0, layout=P.ENCLOSED_LAYOUT, **kw) -> T.Twin:
    return T.Twin(layout=layout, params=P.Params(faults=P.FaultRates(), touch_noise_mm=noise, place_error_mm=0.0, seed=seed),
                  build=build, build_seed=seed, **kw)


def refused(code, fn, *args, detail=""):
    with pytest.raises(T.MotionError) as e:
        fn(*args)
    assert e.value.code == code and detail in str(e.value), e.value
    return e.value


# ---- the commands (ICD-03 section 1) -----------------------------------------------------------------------------

def test_cal_touch_reads_the_floor_the_slope_and_the_land_of_the_drawing():
    t = twin()
    t.home()
    floor = P.travel_z(0) - P.LIFT_REACH_ABOVE_LEVEL_MM                  # -142.3
    assert t.cal_touch(LOW, 0.0, 0.0) == pytest.approx(floor)
    assert t.touch_z == t.last_probe_z == pytest.approx(floor)
    land = floor + P.POCKET_WALL_TOP_MM - P.POCKET_FLOOR_MM                # the wall top: 37.8 above the floor
    assert t.cal_touch(LOW, 36.0, 0.0) == pytest.approx(land)
    h = P.LEAD_IN_WIDTH_MM / math.tan(math.radians(30))
    def slope(q):                                                          # q: how far past the slope's foot
        return land - h + h * q / P.LEAD_IN_WIDTH_MM
    q = 27.2 + P.CUP_LIP_RADIUS_MM - P.POCKET_HALF_INSIDE_MM["x"]          # the lip's edge, 27.2 mm out: 0.05 short of the slope
    assert t.cal_touch(LOW, 27.2 + 0.5, 0.0) == pytest.approx(slope(q + 0.5)) and t.landed_on == "slope"
    # T-0516: there the lip would go down to the floor, but the head does not end at the lip: a leg comes down on the next pocket's slope
    leg = head.DRAWN["LEG_SPACING"] / 2 - head.DRAWN["LEG"] / 2 + 27.2
    past = P.PITCH_X_MM - leg - P.POCKET_HALF_INSIDE_MM["x"]
    assert -0.1 < q < 0 and t.cal_touch(LOW, 27.2, 0.0) == pytest.approx(slope(past) - head.DRAWN["LEG_Z0"]) and t.landed_on == "leg"


def test_cal_touch_ignores_the_stored_offset_and_leaves_the_head_down_where_touch_is_refused():
    t = twin()
    t.home()
    t.set_pocket_offset(LOW, 1.5, -2.0)
    t.cal_touch(LOW, 0.0, 0.0)
    assert (t.x_mm, t.y_mm) == t.pockets[LOW].xyz[:2], "the drawing's centre, not the stored one"
    assert t.down and t.cal_down and not t.over_pocket
    refused("E_NOT_AT_POCKET", t.touch)                                  # ICD-03 section 1 and 3 (a)
    t.lift()
    refused("E_NOT_AT_POCKET", t.touch)                                  # still: only GOTO_POCKET allows a TOUCH
    t.cal_touch(LOW, 27.2, 0.0)
    t.goto_pocket(HIGH)                                                  # rises by itself, another level through the well
    assert not t.down and t.at == HIGH and t.level == 1
    t.touch()
    t.cal_touch(HIGH, -36.0, 0.0)                                        # down after a TOUCH: LIFT first, as machine.cfg
    t.park()                                                             # rises by itself
    assert t.x_mm == 0.0 and not t.down


def test_cal_touch_refusals_move_nothing():
    t = twin()
    refused("E_NOT_HOMED", t.cal_touch, LOW, 0.0, 0.0)
    t.home()
    t.measure_wall()                                                     # pocket 27 is beyond the starter: count the wall (T-0229)
    before = (t.x_mm, t.y_mm, t.level, t.clock_s)
    for bad in (0, 37, 7, 1):                                            # 7 and 1: the photo station's grid positions
        refused("E_UNKNOWN_POCKET", t.cal_touch, bad, 0.0, 0.0)
    for dx, dy in ((36.1, 0), (-36.1, 0), (0, 48.6), (0, -48.6)):
        refused("E_BAD_PARAMETER", t.cal_touch, 17, dx, dy, detail="half a pitch")
    refused("E_BAD_PARAMETER", t.cal_touch, LOW, 0.0, -39.9, detail="outside the reach")   # rear row's back wall
    refused("E_BAD_PARAMETER", t.cal_touch, 17, 0.0, 39.9, detail="outside the reach")     # front row's front wall
    refused("E_BAD_PARAMETER", t.cal_touch, 27, 27.2, 0.0, detail="outside the reach")      # last column's right wall
    t.grip()
    refused("E_CARD_HELD", t.cal_touch, LOW, 0.0, 0.0)
    t.release()
    assert (t.x_mm, t.y_mm, t.level) == before[:3]
    t.cal_touch(17, 0.0, -44.15)                                         # the walls the reach does get to, where a search starts
    t.cal_touch(LOW, 0.0, 44.15)


@pytest.mark.parametrize("error", (T.NO_TRIGGER, T.TRIGGERED_PRIOR))
def test_a_cal_touch_probe_error_locks_motion_until_home(error):
    t = twin()
    t.home()
    t.fail_next("cal_touch", error)
    with pytest.raises(T.KlipperError):
        t.cal_touch(LOW, 0.0, 0.0)
    assert t.touch_z is None
    for name, args in (("goto_pocket", (LOW,)), ("cal_touch", (LOW, 0.0, 0.0)), ("lift", ()), ("park", ())):
        refused("E_NOT_HOMED", getattr(t, name), *args)
    t.set_level_offset(0, -0.5)                                          # section 3 (b): still works after a probe error
    t.set_pocket_offset(LOW, 0.1, 0.1)
    t.home()
    t.cal_touch(LOW, 0.0, 0.0)


def test_set_level_offset_refuses_and_survives_a_restart():
    t = twin()
    for level, dz in ((2, 0.0), (-1, 0.0), (0, 0.91), (1, -2.01)):
        refused("E_BAD_PARAMETER", t.set_level_offset, level, dz)
    assert t.level_dz == {}
    t.set_level_offset(0, -1.25)                                         # before HOME: moves nothing
    t.power_loss()
    t.firmware_restart()
    assert t.level_dz == {0: -1.25}


def test_a_level_offset_moves_every_travel_height_and_touch_on_that_level():
    """As test_macros.py's `test_a_level_offset_is_used_by_every_travel_height`: a bottom level 1.5 mm low and a top
    level 0.6 mm high, the offsets set, every height follows; the floors stay where the bins are."""
    t = twin(B.BuildErrors())
    for column, level in t.built.bin_dz:                                 # ground truth: each level's bins that far off
        t.built.bin_dz[(column, level)] = {0: -1.5, 1: 0.6}[level]
    t.set_level_offset(0, -1.5)
    t.set_level_offset(1, 0.6)
    t.home()
    assert t.z_mm == pytest.approx(-1.0 + 0.6)
    t.goto_pocket(17)
    assert t.z_mm == pytest.approx(-101.0 - 1.5)
    t.touch()
    assert t.touch_z == pytest.approx(-101.0 - 1.5 - 41.3)
    t.lift()
    assert t.z_mm == pytest.approx(-102.5)
    t.park()
    assert t.z_mm == pytest.approx(-0.4)
    t.goto_pocket(HIGH)
    t.touch()
    assert t.touch_z == pytest.approx(-0.4 - 41.3)


def test_set_level_offset_moves_a_waiting_head_and_leaves_a_lowered_one():
    t = twin()
    t.home()
    t.set_level_offset(1, 0.5)
    assert t.z_mm == pytest.approx(-0.5) and not t.down
    t.goto_pocket(HIGH)                                                  # not "down": it is at the new travel height
    t.touch()
    z = t.z_mm
    t.set_level_offset(1, 0.2)                                           # the head is down: it stays where it is
    assert t.z_mm == pytest.approx(z) and t.down
    t.set_level_offset(0, -0.3)                                          # another level: nothing moves
    assert t.z_mm == pytest.approx(z)


def test_a_bottom_level_set_low_never_probes_past_the_lift_s_end():
    t = twin()
    t.set_level_offset(0, -2.0)
    t.home()
    t.goto_pocket(17)
    t.force_next("no_trigger")
    with pytest.raises(T.KlipperError, match="No trigger"):
        t.touch()
    assert t.z_mm >= P.Z_MIN_MM - 1e-9


# ---- the drawing is unchanged (acceptance criterion 1: "with no errors every existing test still passes") ---------

def test_a_twin_built_without_errors_touches_exactly_as_before():
    def run(t):
        t.load(LOW, ["a", "b", "c"])
        t.home()
        out = []
        for p in (LOW, HIGH, 17):
            t.goto_pocket(p)
            out.append(t.touch())
            out.append(t.touch_z)
            t.lift()
        return out, round(t.clock_s, 9)
    assert run(twin()) == run(twin(B.BuildErrors(), seed=3))
    exact = twin(B.BuildErrors()).built
    assert all(m == (0.0, 0.0) for m in exact.misplaced.values()) and set(exact.bin_dz.values()) == {0.0}


def test_a_built_wall_moves_its_pockets_and_its_floors():
    t = twin(B.ASSUMED, seed=4)
    assert any(abs(v) > 0.5 for m in t.misplaced.values() for v in m)
    t.home()
    t.goto_pocket(LOW)
    t.touch()
    p = t.pockets[LOW]
    assert t.touch_z == pytest.approx(P.travel_z(0) - P.LIFT_REACH_ABOVE_LEVEL_MM + t._bin_dz(p))


# ---- the method (acceptance criterion 2) ------------------------------------------------------------------------

# The sweeps (calibration_sim.py's, and T-0216's magnitudes) live in `sweeps.py` since T-0264, so `calibrate.py`'s
# tables need not import this test file. Every row holds the bar; the two where it stops holding are pinned in `LIMITS`.
BASE, SWEEPS = S.BASE, S.SWEEPS
# Walls a case is run on: 48 each (T-0259; review of #287 found the station's bar passed only because a case ran 16).
# The calibration of one wall takes about 20 ms in the twin, so every case is judged over as many walls as `LIMITS`.
SEEDS = 48
MIN_FINISHED = 4       # [assumed] the bar is judged on at least this many finished walls in every case
NEAR_MM = 0.3          # [derived from assumed: finding T-0131, a touched pocket's own reading is off by at most 0.30 mm at
                       # the assumed unknowns] a stop names a touched pocket truly within this of the limit: its reading's
                       # error can carry it past
STATION_MM = 1.0       # [assumed] the station's bar: it is fitted, never touched, and its view needs far less (ICD-03
                       # section 6 j: the card is found by software in the picture; ICD-01's height budget is +-2.5 mm)
NEAR_STATION_MM = STATION_MM   # [assumed] a stop naming the station is the method working when the station truly sits
                               # within its own bar of the limit: its fitted value can be off by that much
# The one row of SWEEPS whose station passes STATION_MM: pocket print sd 0.15 holds the 0.5 mm bar but its station
# reaches 1.021 mm on some of its finished walls. It is the station's pinned first-fails magnitude (`STATION_LIMIT`), held there.
STATION_PAST = {"pocket print error sd 0.15"}
# Sound walls of 48 that the judgement of the last reading stops for nothing (T-0483, `calibrate.STILL_OFF_MM`): every
# pocket the job may use is good, but one's own reading is over 0.8 mm from the fit of the other five. None at the assumed
# errors; every case not named here has none [computed from assumed].
FALSE_STOPS = {"bellows give unequal +-0.9": 1, "pocket print error sd 0.15": 9}


def calibrated(errors, noise, seed, columns=3, seams=0.0, plant=None):
    t = twin(errors, seed=seed, noise=noise, wall=P.Wall(columns))
    t.seams_mm = [seams] * columns
    if plant:
        plant(t)
    try:
        rec = C.calibrate(t)
    except C.CalibrationStopped as e:
        return t, None, e
    return t, rec, None


def true_offset(t, p):
    """Ground truth: where pocket `p` really is against its drawing, with what the joints the pinion crossed add."""
    mx, my = t.misplaced.get(p, (0.0, 0.0))
    return mx + t.seam_shift_mm(C.drawn_x(t, p)), my


def worse_by(k):
    """A plant (T-0259): the method made `k` times worse. Every offset the job stores is `k` times as far from the
    pocket's true one as the job worked out, so every pocket's error, the worst and the station's grow by that factor.
    Clamped to SET_POCKET_OFFSET's limit so the firmware never refuses it."""
    def plant(t):
        real = t.set_pocket_offset

        def sent(p, dx, dy):
            tx, ty = true_offset(t, p)
            lim = P.MAX_POCKET_OFFSET_MM
            real(p, *(max(-lim, min(lim, v + k * (d - v))) for d, v in ((dx, tx), (dy, ty))))
        t.set_pocket_offset = sent
    return plant


def skip_offsets(t):
    """A plant (T-0259, review of #287): the job never tells the firmware its offsets."""
    t.set_pocket_offset = lambda p, dx, dy: None


def judge(errors, noise, seeds, columns=3, seams=0.0, station_mm=STATION_MM, plant=None, false_stops=0):
    """Run the job on each seed's wall. The 0.5 mm bar is asserted on each finished wall FIRST, before anything else
    (review of #235: a mutation used to trip the station's 1.0 mm assert before the bar), on the offsets the twin holds
    after the job (`calibrate.errors`, T-0259). Every stop must name a pocket that truly sits at the +-3.0 mm
    SET_POCKET_OFFSET can store, or within NEAR_MM of it (NEAR_STATION_MM for the station): a stop is then the method
    working (section 6 b step 5), not a share of walls allowed to fail. `station_mm` None leaves the station unjudged
    (the one case pinned past its bar). These walls are sound, so a stop by the last reading's judgement (`still_off`,
    T-0483) is one for nothing: `false_stops` of them are expected, no more and no fewer.
    Returns (worst over the finished walls, the seeds it stopped on, finished)."""
    worst, stops, finished, still_off = 0.0, [], 0, []
    for seed in seeds:
        t, rec, stop = calibrated(errors, noise, seed, columns, seams, plant)
        station = t.layout.station[0]
        if stop and stop.still_off is not None:
            still_off.append((seed, stop.pocket_id, round(stop.still_off, 2)))
            stops.append(seed)
            continue
        if stop:
            near = NEAR_STATION_MM if stop.pocket_id == station else NEAR_MM
            true = true_offset(t, stop.pocket_id)
            assert max(map(abs, true)) > P.MAX_POCKET_OFFSET_MM - near, f"seed {seed}: stopped on {stop} with the pocket really at {true}"
            stops.append(seed)
            continue
        e = C.errors(t)
        w = max(v for p, v in e.items() if p != station)
        assert w <= WORST_MM, f"seed {seed}: worst pocket {w:.3f} mm from its true centre"
        if station_mm is not None:
            assert e[station] < station_mm, f"seed {seed}: the station {e[station]:.3f} mm off; it is fitted, not touched, and its view needs far less (ICD-03 section 6)"
        worst, finished = max(worst, w), finished + 1
    assert len(still_off) == false_stops, f"sound walls stopped by the last reading (seed, pocket, mm): {still_off}"
    return worst, stops, finished


@pytest.mark.parametrize("case", SWEEPS)
def test_the_section_6_method_finds_every_pocket_within_half_a_millimetre(case):
    errors, noise = SWEEPS[case]
    station_mm = None if case in STATION_PAST else STATION_MM
    worst, stops, finished = judge(errors, noise, range(SEEDS), station_mm=station_mm, false_stops=FALSE_STOPS.get(case, 0))
    assert finished >= MIN_FINISHED, f"{case}: only {finished} walls finished ({len(stops)} stopped): the bar is judged on too few"


LEAD_INS = [(14, ("y", 1)), (14, ("x", -1)), (20, ("y", 1)), (28, ("y", -1)), (32, ("x", -1))]   # walls the job reads


@pytest.mark.parametrize("job", [C.Job, SV.Job], ids=["twin", "service"])
@pytest.mark.parametrize("pid, wall", LEAD_INS)
def test_a_lead_in_two_millimetres_off_stops_the_job_and_names_its_pocket(job, pid, wall, monkeypatch):
    """T-0483: before, the third reading was not judged, and the pocket went into its bin's fit and took the whole bin past
    the bar. The same wall without the damage calibrates."""
    def run(damaged):
        t = twin(BASE, seed=3, noise=0.030)
        if damaged:
            w = t.built.walls[pid][wall]
            t.built.walls[pid][wall] = replace(w, edge=w.edge + 2.0)
        t.home(), t.measure_wall()
        job(t).run()
        return max(v for p, v in C.errors(t).items() if p not in t.layout.station)
    assert run(damaged=False) <= WORST_MM
    with pytest.raises(C.CalibrationStopped) as stop:
        run(damaged=True)
    assert stop.value.pocket_id == pid and stop.value.still_off > C.STILL_OFF_MM
    monkeypatch.setattr(C, "STILL_OFF_MM", math.inf)
    assert run(damaged=True) > WORST_MM                         # what the job did before: accepted, and past the bar


def test_the_stop_says_where_the_pocket_is_and_what_to_look_for():
    """In the app's words for a place, so nobody has to work out a pocket's number (the service's test_jobs.py holds the two together)."""
    t = twin()
    assert C.place(t, 1) == "column 1, bottom level, back row, the left-hand pocket"
    assert C.place(t, 36) == "column 3, top level, front row, the right-hand pocket"
    j = C.Job(t)
    j.walls, j.centre = lambda pid: None, lambda pid: (0.0, 2.0) if pid == 14 else (0.0, 0.0)
    ids = [p for p, q in t.pockets.items() if (q.column, q.level) == (1, 0)]
    with pytest.raises(C.CalibrationStopped) as stop:
        j.check((1, 0), {p: j.centre(p) for p in ids})
    assert str(stop.value) == ("pocket 14: after the last reading it is still 2.00 mm from where the rest of its bin puts it (0.8 mm is allowed). "
                               "It is in column 2, bottom level, back row, the middle pocket. Take that column's lid off and look at the "
                               "sloped mouth of the pocket: a card or a tool across it, a blob of plastic, or damage.")


def test_a_job_that_never_stores_its_offsets_fails_the_bar_itself():
    """Review of #287: the bar judged the job's record, so skipping SET_POCKET_OFFSET passed it. It is judged on what
    the twin holds (T-0259); planted here, the 0.5 mm bar is what fails, not a later check."""
    with pytest.raises(AssertionError, match="worst pocket"):
        judge(BASE, 0.030, range(4), plant=skip_offsets)


# Where the bar stops holding (review of #235 measured 0.66 mm at touch sd 0.100 and 0.55 at give +-1.2). Over 48
# walls each: the last magnitude that holds 0.5 mm and the first that does not [computed from assumed]. The failing
# side is held to its figure (T-0259): the worst finished wall over the 48, within BAND of it either way. Worse than
# that and the method got worse; better, and the pair should move.
BAND = 0.05            # [assumed] +-5 % of the figure: a method 10 % worse (or better) leaves it; seeds are fixed, so the
                       # figure itself is reproducible to the digit
LIMITS = {   # unknown -> (last magnitude that holds, first that fails, the failing side's worst mm)
    "touch sd": ((BASE, 0.070), (BASE, 0.080), 0.552),
    "bellows give unequal": ((replace(BASE, give_diff_mm=0.9), 0.030), (replace(BASE, give_diff_mm=1.2), 0.030), 0.553),
}
PAST = {     # a magnitude well past the limit, its worst mm (review of #235 measured 0.66 on its own walls)
    "touch sd 0.100": ((BASE, 0.100), 0.706),
}


def failing_side(case, plant=None):
    """(worst pocket over the finished walls, walls over the 0.5 mm bar, station's worst) over 48 walls."""
    errors, noise = case
    worst, over, station = 0.0, 0, 0.0
    for seed in range(48):
        t, rec, stop = calibrated(errors, noise, seed, plant=plant)
        if rec is not None:
            e = C.errors(t)
            s = t.layout.station[0]
            w = max(v for p, v in e.items() if p != s)
            worst, over, station = max(worst, w), over + (w > WORST_MM), max(station, e[s])
    return worst, over, station


def in_band(value, figure):
    return abs(value - figure) <= BAND * figure


@pytest.mark.parametrize("unknown", LIMITS)
def test_the_magnitude_at_which_the_bar_stops_holding_is_pinned(unknown):
    """Touch sd: holds at 0.070 mm (TH-H2's fail line is 0.050), fails at 0.080 (worst 0.55 mm, 2 of 45 finished walls
    over the bar). Unequal give: holds at +-0.9 mm, fails at +-1.2 (worst 0.55, 2 of 40; 3 of 47 before T-0483). Both told to fw (T-0210) and
    qa in finding T-0216. If the method improves, move the pair."""
    good, bad, figure = LIMITS[unknown]
    worst, _, finished = judge(*good, range(48), false_stops=2 if unknown == "bellows give unequal" else 0)
    assert worst <= WORST_MM and finished >= 40
    worst, over, _ = failing_side(bad)
    assert over >= 1, f"{unknown}: the bar held on all 48 walls at the magnitude pinned as its limit"
    assert in_band(worst, figure), f"{unknown}: worst {worst:.3f} mm at the failing magnitude, pinned {figure} +-{BAND:.0%}"


@pytest.mark.parametrize("magnitude", PAST)
def test_the_bar_past_its_limit_is_held_to_its_figure(magnitude):
    case, figure = PAST[magnitude]
    worst, over, _ = failing_side(case)
    assert over >= 1 and in_band(worst, figure), f"{magnitude}: worst {worst:.3f} mm, pinned {figure} +-{BAND:.0%}"


# The station's bar (T-0259), pinned on two axes (T-0264, review of #295). It is fitted from its bin, so its error grows
# with what the fit cannot see: each pocket's own print error, and the touches' own noise. Over 48 walls
# [computed from assumed]:
# * pocket print sd: 0.14 holds STATION_MM (worst 0.970), 0.15 fails (1.021, on 2 of 37 finished walls; of 46 before T-0483);
# * touch sd: 0.085 holds (worst 0.979 over 45 finished walls), 0.090 fails (1.040, on 1 of 45). Past the pocket's
#   0.5 mm bar there (it fails from 0.080), so the holding side is judged on the station alone.
# Every other row of SWEEPS keeps the station under 0.81 mm over 48 walls.
STATION_LIMITS = {   # axis -> (last magnitude that holds, first that fails, the station's worst mm on the failing side)
    "pocket print sd": ((replace(BASE, pocket_sd=0.14), 0.030), (replace(BASE, pocket_sd=0.15), 0.030), 1.021),
    "touch sd": ((BASE, 0.085), (BASE, 0.090), 1.040),
}
STATION_LIMIT = STATION_LIMITS["pocket print sd"]    # the name T-0259 gave the first pair


def station_holds(errors, noise, seeds=range(48)):
    """The station's 1.0 mm bar alone on each finished wall (the pockets' 0.5 mm bar may fail there). Returns finished."""
    finished = 0
    for seed in seeds:
        t, rec, stop = calibrated(errors, noise, seed)
        if rec is None:
            continue
        s = t.layout.station[0]
        e = C.errors(t)
        assert e[s] < STATION_MM, f"seed {seed}: the station {e[s]:.3f} mm off at the magnitude pinned as holding"
        finished += 1
    return finished


@pytest.mark.parametrize("axis", STATION_LIMITS)
def test_the_magnitude_at_which_the_stations_bar_stops_holding_is_pinned(axis):
    good, bad, figure = STATION_LIMITS[axis]
    if axis == "touch sd":
        assert station_holds(*good) >= 40                                # past the pockets' bar: the station alone
    else:
        assert judge(*good, range(48), false_stops=8)[2] >= 36           # both bars on every finished wall (39; T-0483)
    _, _, station = failing_side(bad)
    assert station >= STATION_MM, f"{axis}: the station held its bar at the magnitude pinned as its limit: move the pair"
    assert in_band(station, figure), f"{axis}: the station's worst {station:.3f} mm at the failing magnitude, pinned {figure} +-{BAND:.0%}"


PINNED = {f"limit {k}": (v[1], v[2], 0) for k, v in LIMITS.items()} | {k: (v[0], v[1], 0) for k, v in PAST.items()} \
    | {f"station {k}": (v[1], v[2], 2) for k, v in STATION_LIMITS.items()}


@pytest.mark.parametrize("figure", PINNED)
def test_a_method_ten_percent_worse_leaves_every_pinned_figure(figure):
    """The bands catch a worsening of the method, not only a bar that starts holding (T-0259): planted, the job's
    every error 10 % larger takes each failing-side figure out of its band."""
    case, pinned, which = PINNED[figure]
    value = failing_side(case, plant=worse_by(1.10))[which]
    assert not in_band(value, pinned) and value > pinned, f"{figure}: {value:.3f} mm with the method 10 % worse, pinned {pinned}"


# T-0177's amendment: every joint off the same way, at each width, on walls built at the assumed errors. The stop
# counts (of 24 walls) are pinned: a stop is a pocket truly past +-3.0 mm once the joints are added, so they grow
# with the joints and the width [computed from assumed]. T-0177 measured 0 / 0 / 1, 0 / 2 / 2-3, 5-10 / 12 / 18 with
# the affine fit; the joint-aware fit (T-0216) stops on as many, and where it finishes it holds the bar (worst 0.36 mm
# against the affine fit's 0.49 at +-0.45, over 48 walls a case).
JOINT_STOPS = {   # (columns, joint mm) -> walls of 24 the job stops on
    (2, 0.0): 0, (2, 0.15): 0, (2, -0.15): 0, (2, 0.45): 8, (2, -0.45): 4,
    (3, 0.0): 0, (3, 0.15): 3, (3, -0.15): 2, (3, 0.45): 12, (3, -0.45): 10,
    (4, 0.0): 1, (4, 0.15): 3, (4, -0.15): 2, (4, 0.45): 18, (4, -0.45): 18,
}


@pytest.mark.parametrize("columns, seam", JOINT_STOPS)
def test_joints_on_built_walls_hold_the_bar_and_stop_where_a_pocket_is_past_the_limit(columns, seam):
    worst, stops, finished = judge(BASE, 0.030, range(24), columns, seam)
    assert len(stops) == JOINT_STOPS[(columns, seam)], f"{columns} columns, joints {seam}: stopped on {len(stops)} of 24"


def test_after_calibration_the_firmware_goes_to_the_true_centres_at_the_true_heights():
    t, rec, stop = calibrated(BASE, 0.030, seed=1)
    assert stop is None
    for p in t.pockets:
        t.goto_pocket(p)
        assert math.hypot(*t.xy_error_mm) <= WORST_MM                    # place_error 0: the error is the calibration's
    station = t.layout.station[0]
    t.goto_station()                                                     # T-0314: the picture's, by the offset the job stored
    assert math.hypot(*t.xy_error_mm) == pytest.approx(C.errors(t)[station]) and math.hypot(*t.xy_error_mm) <= WORST_MM
    t.set_pocket_offset(station, 0.0, 0.0)
    t.goto_station()                                                     # the offset lost: off by all the wall is off there
    assert math.hypot(*t.xy_error_mm) == pytest.approx(math.hypot(*t.misplaced[station])) and math.hypot(*t.xy_error_mm) > WORST_MM
    for level in range(P.BLOCKS_HIGH):                                   # the lip over the level's highest wall top as drawn
        tops = [t._bin_dz(q) for q in t.pockets.values() if q.level == level]
        lip_over_top = t._tz(level) - (P.travel_z(level) - P.LIFT_REACH_ABOVE_LEVEL_MM + P.POCKET_WALL_TOP_MM
                                        - P.POCKET_FLOOR_MM + max(tops))
        assert lip_over_top == pytest.approx(P.LIFT_REACH_ABOVE_LEVEL_MM - C.LAND_ABOVE_FLOOR, abs=0.15)   # 3.5 as drawn
    assert rec.touches < 500 and t.offsets.keys() >= set(t.pockets)


@pytest.mark.parametrize("columns", (2, 3, 4))
@pytest.mark.parametrize("sign", (-1, 1))
def test_the_job_takes_each_joints_step_into_the_offsets(columns, sign):
    """T-0177, T-0216: every joint at the seam tolerance (0.45 mm, all the same way) on a wall otherwise as drawn. The
    cup stops short by the joints the pinion has crossed (`Twin.seam_shift_mm`). The job knows from the drawing alone
    (`params.rack_under_pinion`) which rack each of its readings and each pocket's centre is on: the second pocket of
    a column is read from its left-hand wall, its right-hand wall is a reading of the joint, and each bin's fit takes
    the joint as a step. After it the firmware goes to every pocket, and the station, within 0.01 mm. With the affine
    fit of T-0131 the worst was 0.225 to 0.29 mm, two thirds of a joint, and the station was wrong by a whole joint
    once its bin's second pocket stopped giving a midpoint. The offsets add up along the wall: the whole of ADR-0027's
    joints at four columns is 1.8 of the 3.0 mm `SET_POCKET_OFFSET` takes, before any print error."""
    seam = sign * P.SEAM_TOLERANCE_MM
    t = twin(wall=P.Wall(columns))
    t.seams_mm = [seam] * columns
    rec = C.calibrate(t)
    e = C.errors(t)
    assert max(e.values()) <= 0.01, {p: round(v, 3) for p, v in e.items() if v > 0.01}
    for p in t.pockets:
        t.goto_pocket(p)
        assert math.hypot(*t.xy_error_mm) <= 0.01                         # place_error 0: what is left is the calibration's
    t.goto_station()
    assert math.hypot(*t.xy_error_mm) <= 0.01                             # and at the station (T-0314)
    last = t.wall.pocket_id(3 * columns - 1, 0, 0)                       # the last column's third pocket: every joint behind it
    assert t.offsets[last][0] == pytest.approx(columns * seam, abs=0.01)
    assert P.COLUMNS_MAX * P.SEAM_TOLERANCE_MM == pytest.approx(1.8) and 1.8 < P.MAX_POCKET_OFFSET_MM


def test_a_four_column_wall_as_drawn_first_stops_at_joints_of_three_quarters_of_a_millimetre():
    """T-0177's question: the joint error at which a four-column wall first stops. On a wall otherwise as drawn, every
    joint the same way: 0.75 mm, a quarter of SET_POCKET_OFFSET's 3.0 (the last pocket is behind four joints), 1.67
    times ADR-0027's 0.45 tolerance. Any bin placement error comes off that margin (on built walls, JOINT_STOPS)."""
    for seam in (0.74, -0.74):
        t = twin(wall=P.Wall(4))
        t.seams_mm = [seam] * 4
        C.calibrate(t)
    for seam in (0.76, -0.76):
        t = twin(wall=P.Wall(4))
        t.seams_mm = [seam] * 4
        with pytest.raises(C.CalibrationStopped):
            C.calibrate(t)


def test_a_fitted_offset_past_the_limit_stops_the_job_by_name():
    """A bin's fit can put a pocket past +-3.0 mm where no single reading was (T-0177: joints of 1.1 mm at three columns
    do it). The job stops as section 6 b step 5 says, naming the pocket; before, SET_POCKET_OFFSET's refusal escaped it."""
    t = twin()
    t.seams_mm = [1.1] * 3
    with pytest.raises(C.CalibrationStopped) as stop:
        C.calibrate(t)
    assert stop.value.pocket_id in t.pockets and t.pockets[stop.value.pocket_id].column == 2


def test_the_method_needs_the_bin_fit_and_the_lead_ins():
    """The bar must be able to fail: with the offsets left at zero the same walls are millimetres out."""
    t = twin(BASE, seed=1)
    worst = max(math.hypot(*m) for p, m in t.misplaced.items() if p in t.pockets)
    assert worst > 1.0


def test_every_pocket_of_a_fitted_bin_takes_the_fit_not_its_own_reading():
    """T-0131's judgment call: in a bin with three or more measured pockets, each stores the bin's fit, not its own
    reading (its Y rests on one wall and carries that wall's give, which the fit over six pockets averages out). Fails
    if the fit is removed: the stored offsets must be the fit's, and over the same walls the fit must do better than
    the pockets' own readings would have (worst pocket, summed over 16 walls with unequal give +-0.6)."""
    errors = replace(BASE, give_diff_mm=0.6)
    fitted_total, own_total = 0.0, 0.0
    for seed in range(16):
        t = twin(errors, seed=seed, noise=0.030)
        job = C.Job(t)
        try:
            rec = job.run()
        except C.CalibrationStopped:
            continue
        trays = set(t.layout.trays)
        for b, ids in job.bins().items():
            own = {p: rec.measured[p] for p in ids if p not in trays}
            if len(own) >= 3:
                fit = C.fit_bin(t, own, job.far)
                for p in own:
                    assert rec.offsets[p] == pytest.approx(fit(p)), f"pocket {p} stores {rec.offsets[p]}, not its bin's fit"
        station = t.layout.station[0]
        fitted_total += max(v for p, v in C.errors(t).items() if p != station)
        own_total += max(v for p, v in C.errors(t, offsets=rec.measured).items() if p in rec.measured)
    assert fitted_total < own_total, (fitted_total, own_total)


# ---- the head-shape rule (acceptance criterion 3) ---------------------------------------------------------------

def _consts(path: Path) -> dict:
    """The plain numeric assignments of a cad file, read from its text (build123d is not needed to read them)."""
    out = {}
    for line in path.read_text().splitlines():
        m = re.match(r"^([A-Z_]+(?:, [A-Z_]+)?) = ([0-9.]+(?:, [0-9.]+)?)\s", line + " ")
        if m:
            out.update(zip(m.group(1).split(", "), map(float, m.group(2).split(", "))))
    return out


def test_the_twins_lead_in_and_cup_are_cads():
    study = _consts(REPO / "cad/parts/pocket_study.py")
    head = _consts(REPO / "cad/parts/pick_head.py")
    assert P.POCKET_HALF_INSIDE_MM["x"] == pytest.approx((study["CARD_W"] + 2 * study["CLEARANCE"]) / 2)
    assert P.POCKET_HALF_INSIDE_MM["y"] == pytest.approx((study["CARD_L"] + 2 * study["CLEARANCE"]) / 2)
    assert (P.LEAD_IN_WIDTH_MM, P.LEAD_IN_ANGLE_DEG) == (study["LEAD_IN"], study["LEAD_ANGLE_DEG"])
    assert P.CUP_LIP_RADIUS_MM == head["CUP_LIP_D"] / 2
    lo, hi = SWEEPS["lip radius 4.0 to 6.5"][0].lip_r
    assert lo <= P.CUP_LIP_RADIUS_MM <= hi, "the sweep must cover the cup cad draws"
    assert (head["RULE_R"], head["RULE_Z"]) == (14.0, 5.0), "ICD-03 section 6's head rule, as cad checks it"


def test_the_job_never_touches_a_wall_where_a_peel_post_lands_first():
    """cad's scan_clearance (finding T-0060) finds the posts, on the head's x axis, land on the outer side walls of the
    first and last pocket columns before the lip reaches the lead-in. The job must leave those walls alone."""
    t = twin()
    t.home(); t.measure_wall()                                          # else CAL_TOUCH is held to the starter (T-0245)
    job = C.Job(t)
    touched = []
    real = t.cal_touch
    def spy(p, dx, dy):                                                 # only touches made, not ones refused
        z = real(p, dx, dy)
        touched.append((p, dx, dy))
        return z
    t.cal_touch = spy
    for p in (4, 30, 14):                                               # first column, last column, an interior one
        job.walls(p)
    assert not [1 for p, dx, _ in touched if p == 4 and dx < -20], "touched the first column's outer wall"
    assert not [1 for p, dx, _ in touched if p == 30 and dx > 20], "touched the last column's outer wall"
    assert [1 for p, dx, _ in touched if p == 14 and dx < -20] and [1 for p, dx, _ in touched if p == 14 and dx > 20]


def test_cads_scan_agrees_on_which_walls_the_posts_block():
    """Runs only where cad's toolchain is installed (the `cad` workflow); `verify()` there holds the same result."""
    pytest.importorskip("build123d")
    import importlib
    import sys
    sys.path.insert(0, str(REPO / "cad" / "parts"))
    scan = importlib.import_module("pick_head").scan_clearance()
    blocked = {k for k, v in scan.items() if v < 0}
    assert blocked and all(k.startswith("x, end wall") for k in blocked)


# ---- the whole head at every touch (T-0516) -----------------------------------------------------------------------

def test_the_twins_head_is_cads():
    """`head.DRAWN` is written by `python3 simulation/twin/head.py --write` from cad's files, never typed."""
    assert head.from_cad() == head.DRAWN


FILLS = {"empty": lambda rng: 0, "part-filled": lambda rng: rng.randint(0, 100), "full": lambda rng: P.POCKET_CAPACITY}
LIPS = {"as swept": B.ASSUMED.lip_r, "as drawn": (P.CUP_LIP_RADIUS_MM,) * 2}


def filled(fill, lip, seed):
    t = twin(replace(BASE, lip_r=LIPS[lip]), seed=seed, noise=0.030)
    rng = random.Random(seed)
    for p in t.pockets:
        if p not in t.layout.trays:
            t.load(p, ["card"] * FILLS[fill](rng))
    t.home(), t.measure_wall()
    return t


def worst_pocket(t):
    return max(v for p, v in C.errors(t).items() if p not in t.layout.station)


class FromMidSlope(C.Job):
    """The search before T-0516: from the drawn mid-slope toward the wall until a touch lands on the slope."""

    def edge(self, pid, axis, side, top, floor=None):
        if axis == "x" and self.post_lands(pid, side):
            return None
        at = lambda s: self.touch(pid, s if axis == "x" else 0.0, s if axis == "y" else 0.0)  # noqa: E731
        s = side * C.start(axis)
        for _ in range(8):
            z = at(s)
            if z is None:
                return None
            kind = self.kind(z, top, floor)
            if kind == "slope":
                break
            s += side * C.STEP if kind == "floor" else -side * C.STEP
        else:
            return None
        s2 = s - side * C.PAIR if z > top - C.LEAD_H / 2 else s + side * C.PAIR
        z2 = at(s2)
        if z2 is None or self.kind(z2, top, floor) != "slope":
            s2 = 2 * s - s2
            z2 = at(s2)
        if z2 is None or self.kind(z2, top, floor) != "slope" or abs(z2 - z) < 1e-6:
            return None
        return s + (top - C.REF_BELOW_TOP - z) * (s2 - s) / (z2 - z)


@pytest.mark.parametrize("lip", LIPS)
@pytest.mark.parametrize("fill", FILLS)
def test_the_search_from_mid_slope_fails_on_the_whole_head_and_the_one_from_the_top_does_not(fill, lip):
    """T-0488's fault, on the twin itself: beside a wall the rest of the head lands before the lip does. The same walls, the
    same touch noise; only where a search begins differs."""
    bad = hits = 0
    for seed in range(8):
        t = filled(fill, lip, seed)
        try:
            FromMidSlope(t).run()
            bad += worst_pocket(t) > WORST_MM
        except C.CalibrationStopped:
            bad += 1
        hits += len(t.body_hits)
        for job in (C.Job, SV.Job):
            t = filled(fill, lip, seed)
            job(t).run()                                                 # a stop would raise here
            assert worst_pocket(t) <= WORST_MM and t.body_hits == [], (job, seed, t.body_hits)
    assert bad >= 7 and hits > 0, f"the old search did well on {8 - bad} of 8 walls, the body on a wall {hits} times"


@pytest.mark.parametrize("lip", LIPS)
@pytest.mark.parametrize("fill", FILLS)
def test_in_every_touch_of_the_job_the_lip_lands_first(fill, lip):
    """The wall top, the centre and the walls' searches, of a whole run and of one bin measured again: no other part of the head
    ever comes down first, and no search comes down on what lies in a pocket (so B-002 step 11c has no touch to stand for)."""
    for seed in range(6):
        t = filled(fill, lip, seed)
        seen, plain = Counter(), t.cal_touch

        def cal_touch(pid, dx, dy):
            z = plain(pid, dx, dy)
            which = "top" if abs(dx) == P.PITCH_X_MM / 2 else "wall" if dx or dy else "centre"
            on = "land" if abs(t._surface_mm + t.pockets[pid].floor_mm - P.POCKET_WALL_TOP_MM) < 3 * BASE.top_sd + 1.5 else "inside"
            seen[which, t.landed_on if t.landed_on != "lip" else on] += 1
            return z
        t.cal_touch = cal_touch
        first = SV.Job(t).run()
        bin_ = [p for p, q in t.pockets.items() if (q.column, q.level) == (1, 0)]
        SV.Job(t, {"r_eff": first.r_eff, "tops": first.tops, "level_dz": first.level_dz}).run(bin_)
        assert set(seen) == {("top", "land"), ("centre", "inside"), ("wall", "land"), ("wall", "slope")}, (seed, seen)


def test_the_cage_on_a_wall_trips_nothing_and_ends_the_job():
    """In the front row the head's body hangs over the back wall. Beside that wall, over an empty pocket, it lands first: Klipper
    sees only that nothing tripped, and the job stops and names the pocket. Over a full pocket the lip meets the pile before."""
    t = twin()
    t.home(), t.measure_wall()
    with pytest.raises(T.KlipperError) as e:
        t.cal_touch(17, 0.0, -39.9)
    assert e.value.message == T.NO_TRIGGER and t.last_probe_z is None and t.body_hits == [(17, 0.0, -39.9)] and t.landed_on == "cage"
    t.home()
    t.load(17, ["card"] * P.POCKET_CAPACITY)
    assert t.cal_touch(17, 0.0, -39.9) == pytest.approx(t._floor_z(t.pockets[17]) + P.POCKET_CAPACITY * P.CARD_THICKNESS_MM) and t.landed_on == "lip"
    t = twin()                                                           # a bin 8 mm out of its place: past what the search allows for
    t.home(), t.measure_wall()
    t.misplaced.update({p: (0.0, -8.0) for p, q in t.pockets.items() if (q.column, q.level) == (1, 0)})
    with pytest.raises(C.CalibrationStopped, match="nothing pressed the cup's switch") as stop:
        C.calibrate(t)
    assert t.pockets[stop.value.pocket_id].row == 1 and len(t.body_hits) == 1


@pytest.mark.parametrize("job", [C.Job, SV.Job], ids=["twin", "service"])
def test_a_wall_top_is_read_on_the_pockets_own_bin(job):
    """T-0516: the land right of a bin's third pocket column is half the next bin's, and the lip rests on the higher. With a bin
    1.5 mm higher next door every pocket's top is still its own; read across the joint, the lower bin's walls are lost."""
    def run(kind):
        t = twin()
        t.built.bin_dz.update({(1, 0): 0.75, (0, 0): -0.75, (2, 0): -0.75})
        t.home(), t.measure_wall()
        rec = kind(t).run()
        nominal = P.travel_z(0) - P.LIFT_REACH_ABOVE_LEVEL_MM + C.LAND_ABOVE_FLOOR
        assert all(z == pytest.approx(nominal + t._bin_dz(t.pockets[p])) for p, z in rec.tops.items() if t.pockets[p].level == 0)
        return worst_pocket(t)
    assert run(job) <= 0.01

    class RightHand(job):
        def land(self, pid):
            z = self.touch(pid, P.PITCH_X_MM / 2, 0.0)
            return self.touch(pid, -P.PITCH_X_MM / 2, 0.0) if z is None else z
    with pytest.raises((C.CalibrationStopped, AssertionError)):
        run(RightHand)


@pytest.mark.parametrize("job", [C.Job, SV.Job], ids=["twin", "service"])
def test_trays_pushed_shut_at_any_height_are_found(job):
    """T-0516: a tray's land is shared with parts that sit higher or lower by up to TH-Y3's 0.5 mm. Read against its own floor
    every tray is inside the bar; against the land beside it some are not."""
    def run(kind, seed):
        t = twin(replace(BASE, tray_z_mm=B.TRAY_Z_MM), seed=seed, noise=0.030)
        t.home(), t.measure_wall()
        for p in t.layout.trays:
            t.push_tray(p)
        try:
            kind(t).run()
        except C.CalibrationStopped:
            return math.inf
        return max(C.errors(t)[p] for p in t.layout.trays)

    class ByTheLand(job):
        def four_walls(self, pid, top, floor):
            self.rec.walls[pid] = {(a, s): self.edge(pid, a, s, top, floor) for a in ("x", "y") for s in (-1, 1)}
            return self.rec.walls[pid]
    assert max(run(job, s) for s in range(12)) <= WORST_MM
    assert sum(run(ByTheLand, s) > WORST_MM for s in range(12)) >= 1


# ---- a tray's height at each seating (TH-Y3; T-0368) --------------------------------------------------------------

SEATS = replace(B.ASSUMED, tray_z_mm=B.TRAY_Z_MM)
TRAY = P.ENCLOSED_LAYOUT.trays[0]


def test_a_seat_error_changes_nothing_of_a_wall_until_a_tray_is_pushed_shut():
    """Off by default; and a wall built with it is the same wall, touch for touch, so no seed had to change."""
    assert B.BuildErrors().tray_z_mm == B.ASSUMED.tray_z_mm == 0.0
    reads = []
    for errors in (B.ASSUMED, SEATS):
        t = twin(errors, seed=3, noise=0.030)
        t.home()
        reads.append(([t.cal_touch(p, 0.0, 0.0) for p in (TRAY, LOW, HIGH)], t.built.misplaced, t.built.walls))
    assert reads[0] == reads[1]
    t = twin(B.ASSUMED, seed=3)
    for _ in range(3):
        t.pull_tray(TRAY), t.push_tray(TRAY)
        assert t.built.tray_dz == {TRAY: 0.0}


def test_each_seating_draws_a_new_height_in_the_range_and_leaves_the_twins_own_stream_alone():
    def seats(seed):
        t = twin(SEATS, seed=seed)
        before, got = t.rng.getstate(), []
        for _ in range(40):
            t.push_tray(TRAY)
            got.append(t.built.tray_dz[TRAY])
        assert t.rng.getstate() == before
        return got
    a = seats(1)
    assert a == seats(1) != seats(2) and len(set(a)) == 40
    assert max(map(abs, a)) <= B.TRAY_Z_MM and min(a) < -0.3 and max(a) > 0.3


@pytest.mark.parametrize("dz", (-0.45, 0.3))
def test_a_trays_seat_moves_its_floor_its_pile_and_its_walls_and_nothing_else(dz):
    t = twin(B.BuildErrors())
    t.load(TRAY, ["a"])
    t.home()
    def reads(p):
        t.goto_pocket(p)
        t.touch()
        return [t.touch_z, t.cal_touch(p, 0.0, 0.0), t.cal_touch(p, 29.0, 0.0), t.cal_touch(p, 36.0, 0.0)]     # the pile twice, the slope, the land
    was, other = reads(TRAY), reads(LOW)
    t.push_tray(TRAY, seat_dz=dz)
    *own, land = reads(TRAY)
    assert own == pytest.approx([z + dz for z in was[:3]]) and reads(LOW) == other
    assert land == pytest.approx(was[3] + max(dz, 0.0))                             # half of it is the next tray's: the higher one (T-0516)
    t.goto_pocket(TRAY)
    assert t.touch() == pytest.approx(P.CARD_THICKNESS_MM)                          # above the tray's own floor, as before
    t.pull_tray(TRAY)                                                               # out: the bay's floor has no seat
    t.lift(), t.goto_pocket(TRAY), t.touch()
    assert t.touch_z == pytest.approx(was[0] - P.CARD_THICKNESS_MM - P.TRAY_BAY_DROP_MM)


def test_a_trays_seat_and_its_draws_stay_with_it_when_the_wall_grows():
    t, same = twin(SEATS, seed=2), twin(SEATS, seed=2)
    for m in (t, same):
        m.push_tray(TRAY)
    t.add_column()
    assert t.built.tray_dz == same.built.tray_dz
    t.push_tray(TRAY), same.push_tray(TRAY)
    assert t.built.tray_dz == same.built.tray_dz
