"""Calibration in the twin (T-0131; ICD-03 sections 1, 5 and 6).

Three things: the two calibration commands behave as ICD-03 and machine.cfg say; a twin built from the drawing touches
exactly as before; and ICD-03 section 6's method, run through the twin's commands (`calibrate.py`), puts every pocket
within 0.5 mm of where it really is on walls built with the errors `lanes/fw/calibration_sim.py` sweeps.
"""
import math
import re
from dataclasses import replace
from pathlib import Path

import pytest

import as_built as B
import calibrate as C
import params as P
import twin as T

REPO = Path(__file__).resolve().parents[2]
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
    q = 27.2 + P.CUP_LIP_RADIUS_MM - P.POCKET_HALF_INSIDE_MM["x"]          # how far the lip's edge is up the slope
    expected = land - h + h * q / P.LEAD_IN_WIDTH_MM if q > 0 else floor
    assert t.cal_touch(LOW, 27.2 + 0.5, 0.0) == pytest.approx(land - h + h * (q + 0.5) / P.LEAD_IN_WIDTH_MM)
    assert t.cal_touch(LOW, 27.2, 0.0) == pytest.approx(expected)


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
    t.cal_touch(17, 0.0, -39.9)                                          # the walls the reach does get to (as test_macros.py)
    t.cal_touch(LOW, 0.0, 39.9)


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

# calibration_sim.py's sweeps (main(), section 2), each one unknown pushed and the rest at ASSUMED. Two more: the cup as
# cad draws it (lip 10.4 mm) and the trays seated off their bins (TH-Y1), which ICD-03 section 6 g leaves to the job.
BASE = replace(B.ASSUMED, tray_mm=0.0)
SWEEPS = {
    "assumed": (BASE, 0.030),
    "touch sd 0.050 (TH-H2 fail line)": (BASE, 0.050),
    "bellows give unequal +-0.3": (replace(BASE, give_diff_mm=0.3), 0.030),
    "lip radius 4.0 to 6.5": (replace(BASE, lip_r=(4.0, 6.5)), 0.030),
    "the drawn cup, lip 5.2": (replace(BASE, lip_r=(P.CUP_LIP_RADIUS_MM, P.CUP_LIP_RADIUS_MM)), 0.030),
    "wall tops sd 0.8 (sagging shelf)": (replace(BASE, top_sd=0.8), 0.030),
    "slope angle sd 5 deg": (replace(BASE, angle_sd_deg=5.0), 0.030),
    "pocket print error sd 0.15": (replace(BASE, pocket_sd=0.15), 0.030),
    "bin turn +-1.0 deg": (replace(BASE, turn_deg=1.0), 0.030),
    "print scale +-0.5 %": (replace(BASE, scale=0.005), 0.030),
    "trays seated +-0.7 (TH-Y1)": (B.ASSUMED, 0.030),
}
SEEDS = {"assumed": range(24)}


def calibrated(errors, noise, seed):
    t = twin(errors, seed=seed, noise=noise)
    try:
        rec = C.calibrate(t)
    except C.CalibrationStopped as e:
        return t, None, e
    return t, rec, None


@pytest.mark.parametrize("case", SWEEPS)
def test_the_section_6_method_finds_every_pocket_within_half_a_millimetre(case):
    errors, noise = SWEEPS[case]
    worst, stops = 0.0, []
    for seed in SEEDS.get(case, range(8)):
        t, rec, stop = calibrated(errors, noise, seed)
        if stop:
            stops.append((seed, stop))
            continue
        e = C.errors(t, rec)
        station = t.layout.station[0]
        worst = max(worst, max(v for p, v in e.items() if p != station))
        assert e[station] < 1.0, "the station is fitted, not touched; its view needs far less (ICD-03 section 6)"
    for seed, stop in stops:   # a stop is the method working (section 6 b step 5) only where a pocket really is past the
        t = twin(errors, seed=seed, noise=noise)                         # +-3.0 mm SET_POCKET_OFFSET can store
        true = t.misplaced[stop.pocket_id]
        assert max(map(abs, true)) > P.MAX_POCKET_OFFSET_MM - 0.3, f"seed {seed}: stopped on {stop} with the pocket really at {true}"
    runs = len(SEEDS.get(case, range(8)))
    assert len(stops) <= runs // 2, f"{case}: the job stopped on {len(stops)} of {runs} walls"
    assert worst <= WORST_MM, f"{case}: worst pocket {worst:.3f} mm from its true centre"


def test_after_calibration_the_firmware_goes_to_the_true_centres_at_the_true_heights():
    t, rec, stop = calibrated(BASE, 0.030, seed=1)
    assert stop is None
    for p in t.pockets:
        t.goto_pocket(p)
        assert math.hypot(*t.xy_error_mm) <= WORST_MM                    # place_error 0: the error is the calibration's
    for level in range(P.BLOCKS_HIGH):                                   # the lip over the level's highest wall top as drawn
        tops = [t._bin_dz(q) for q in t.pockets.values() if q.level == level]
        lip_over_top = t._tz(level) - (P.travel_z(level) - P.LIFT_REACH_ABOVE_LEVEL_MM + P.POCKET_WALL_TOP_MM
                                        - P.POCKET_FLOOR_MM + max(tops))
        assert lip_over_top == pytest.approx(P.LIFT_REACH_ABOVE_LEVEL_MM - C.LAND_ABOVE_FLOOR, abs=0.15)   # 3.5 as drawn
    assert rec.touches < 500 and t.offsets.keys() >= set(t.pockets)


@pytest.mark.parametrize("columns", (2, 3, 4))
@pytest.mark.parametrize("sign", (-1, 1))
def test_the_job_takes_the_joints_errors_into_the_offsets_to_within_two_thirds_of_one(columns, sign):
    """T-0177: every joint at the seam tolerance (0.45 mm, all the same way) on a wall otherwise as drawn. The cup stops
    short by the joints the pinion has crossed (`Twin.seam_shift_mm`), and the job, which knows nothing of joints,
    finds it as pocket offsets: after it the firmware goes to every pocket within 0.30 mm, two thirds of one joint's
    error (0.225, half of it, at three and four columns; 0.29 at two, where the last column's third pocket has no
    right-hand wall in reach). Not less than half, because the joint is crossed between a bin's second and third
    pocket columns (inside the second pocket's own walls) and one fit per bin spreads that step over the bin. The
    offsets it stores add up along the wall: the whole of ADR-0027's joints at four columns is 1.8 of the 3.0 mm
    `SET_POCKET_OFFSET` takes, before any print error."""
    seam = sign * P.SEAM_TOLERANCE_MM
    t = twin(wall=P.Wall(columns))
    t.seams_mm = [seam] * columns
    rec = C.calibrate(t)
    e = C.errors(t, rec)
    station = t.layout.station[0]
    worst = max(v for p, v in e.items() if p != station)
    assert abs(seam) / 2 - 0.01 <= worst <= abs(seam) * 2 / 3 < WORST_MM
    for p in t.pockets:
        t.goto_pocket(p)
        assert math.hypot(*t.xy_error_mm) <= worst + 0.001               # place_error 0: what is left is the calibration's
    last = t.wall.pocket_id(3 * columns - 1, 0, 0)                       # the last column's third pocket: every joint behind it
    assert t.offsets[last][0] == pytest.approx(columns * seam, abs=worst)
    assert P.COLUMNS_MAX * P.SEAM_TOLERANCE_MM == pytest.approx(1.8) and 1.8 < P.MAX_POCKET_OFFSET_MM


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
    t.home()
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
