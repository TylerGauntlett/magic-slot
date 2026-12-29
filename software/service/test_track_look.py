"""The firmware's own look at the track on a level change (T-0494, T-0519; ICD-03 section 4, STATE_MACHINE.md section 15): what the service
makes of a stall it finds there, and of a home switch it does not find. The twin has no such look yet (T-0520), so `Look` acts it out."""
import re
import types
from pathlib import Path

import pytest

import catalog
import motion
import movetime as M
import params as P
import pickplace
import wall
from pickplace import Stop
from test_pickplace import calibrated_wall, full_calibrations, marked, setup, worst_mm
from twin import HOME_NO_TRIGGER_X, NO_TRIGGER, KlipperError

NOT_FOUND = "No trigger on stepper_x after full movement"
STILL = "Endstop stepper_x still triggered after retract"
ARGS = {"goto_pocket": (14,), "goto_station": (), "cal_touch": (14, 0.0, 0.0)}


class Look:
    """machine.cfg `_TRACK_LOOK`: every `every`th level change with the pump off homes the track alone, in the tower, before the lift moves.
    `says`: the next look fails with this. `looks`: how many ended."""

    def __init__(self, twin, every=5):
        self.twin, self.every, self.changes, self.looks, self.says = twin, every, 0, 0, None
        for name in motion.LOOKS:
            setattr(twin, name, self.looking(getattr(twin, name)))

    def looking(self, travel):
        def command(*args):
            t = self.twin
            pocket = args[0] if args else t.layout.station[0]
            if t.homed and not t.pump and wall.level_of(pocket) != t.level:
                self.changes += 1
                if self.changes >= self.every:
                    self.look()
            return travel(*args)
        return command

    def look(self):
        t, self.changes = self.twin, 0
        if self.says:
            said, self.says = self.says, None
            t.homed, t._track_known, t._track_home_failed = False, False, True
            t.at, t.over_pocket = None, False
            raise KlipperError(said)
        self.looks += 1
        t._track_homed()


def other_level(twin, m, pocket):
    """A command that has to change level to reach `pocket`."""
    m._home()
    if wall.level_of(pocket) == twin.level:
        m.twin.goto_pocket(2)                                     # scratch, on the bottom level


# ---- a switch that is not found --------------------------------------------------------------------------------------

@pytest.mark.parametrize("said", (NOT_FOUND, STILL))
@pytest.mark.parametrize("name", sorted(motion.LOOKS))
def test_a_travel_that_does_not_find_the_track_switch_is_a_failed_home(name, said):
    twin, m, w, feed = calibrated_wall(["a"], columns=2)
    look = Look(twin, every=1)
    args = ARGS.get(name, (m.input,))
    other_level(twin, m, args[0] if args else twin.layout.station[0])
    look.says = said
    with pytest.raises(motion.HomeFailed) as failed:
        getattr(m.twin, name)(*args)
    assert motion.classify(failed.value) == "home_failed" and said in str(failed.value) and name.upper() in str(failed.value)
    assert marked(m) == (0, "track_not_found") and m.must_home
    assert look.says is None and not twin.homed


@pytest.mark.parametrize("name", ("touch", "home"))
def test_the_same_words_in_reply_to_another_command_keep_their_meaning(name):
    twin, m = setup(["a"])
    said = "No trigger on probe after full movement" if name == "touch" else NOT_FOUND
    if name == "touch":
        m.twin.goto_pocket(14)

    def fails(*args):
        raise KlipperError(said)
    setattr(twin, name, fails)
    with pytest.raises(motion.MotionError) as err:
        getattr(m.twin, name)()
    assert motion.classify(err.value) == {"touch": "no_trigger", "home": "home_failed"}[name]


@pytest.mark.parametrize("said", (NOT_FOUND, STILL))
@pytest.mark.parametrize("job", ("transfer", "calibrate", "camera"))
def test_the_person_is_sent_to_the_track_not_to_the_cups_switch(job, said):
    """Before T-0519 a transfer ended in `switch_failed`, "check that the cup moves up and down", and `CAL_TOUCH` took the message for a
    pocket with no floor and went on."""
    twin, m, w, feed = calibrated_wall(["a", "b"], columns=2)
    m.intake(14), m.intake(14)
    if job == "camera":
        m.station = types.SimpleNamespace(settings=lambda: None, capture=lambda: None)
        other_level(twin, m, twin.layout.station[0])
    look = Look(twin, every=1)
    if job == "transfer":
        other_level(twin, m, 14)
    look.says = said
    if job == "transfer":
        with pytest.raises(Stop) as stop:
            m.transfer(14, 17)
        assert stop.value.kind == "fault"
    elif job == "calibrate":
        m.calibrate_wall()
    else:
        m.calibrate_camera()
    assert look.says is None and m.state == "FAULT" and m.fault == "home_failed" and m.trace[-1][1] == "home_failed", m.trace[-3:]
    assert marked(m)[1] == "track_not_found" and m._inflight() is None
    m.station = None
    asked = full_calibrations(m)
    m.fault_cleared()
    assert m.state == "IDLE" and twin.homed and twin.track_slips == 1
    m.transfer(14, 17)
    assert asked == [None] and m.calibration_lost() is None and catalog.diff(twin, m.db) == {} and m.suspect == set()


def test_a_home_of_the_calibration_job_that_does_not_find_the_track_is_not_the_cups_switch_either():
    """The job sends `HOME` itself after a probe error; its answer went to `classify` as a bare "No trigger"."""
    twin, m, w, feed = calibrated_wall([], columns=2)
    real = m.calibrate

    def fails(pockets):
        twin.fail_next("cal_touch", NO_TRIGGER)
        twin.fail_next("home", HOME_NO_TRIGGER_X)
        return real(pockets)
    m.calibrate = fails
    m.calibrate_wall()
    assert m.state == "FAULT" and m.fault == "home_failed" and marked(m)[1] == "track_not_found"


# ---- how long it is waited for --------------------------------------------------------------------------------------------

def test_the_wait_for_a_travel_is_longer_than_the_longest_look():
    """The worst is a switch that is never found: from the far end of the widest wall with the cup down, back to the tower, then all of
    Klipper's search (`homing.py`: 1.5 times the way from the switch to `position_max`), after which the command fails. The travel of a cart
    that is found late takes less."""
    cfg = (Path(P.__file__).parents[1] / "klipper" / "config" / "machine.cfg").read_text()
    x = cfg[cfg.index("[stepper_x]"):cfg.index("[stepper_y]")]
    travel, speed = (float(re.search(rf"^{k}: ([\d.]+)", x, re.M).group(1)) for k in ("position_max", "homing_speed"))
    search = 1.5 * travel / speed
    lim, far = M.LIMITS, P.Wall(P.COLUMNS_MAX).travel_x_mm
    deep = lim.plunge + lim.touch_over
    lost = M.lift_s(deep) + M.move_s(dx=far) + search
    r = lim.homing_retract_xy
    late = (M.lift_s(deep) + M.move_s(dx=far) + far / speed + r / speed + r / (speed * lim.second_homing_speed_ratio_xy)
            + M.move_s(dz=lim.pitch_z) + M.move_s(dx=far, dy=P.TRAVEL_Y_MM) + max(M.press_s(), M.find_s(deep) + M.touch_s(lim.touch_back) + 1))
    assert 38 < lost < 39 and late < lost, (lost, late)
    assert motion.COMMAND_TIMEOUT_S < lost and all(motion.timeout_s(n) >= 1.5 * lost for n in motion.LOOKS), lost
    for name in motion.COMMANDS_LINKED - motion.LOOKS - {"home", "measure_wall"}:
        assert motion.timeout_s(name) == motion.COMMAND_TIMEOUT_S, name


def test_the_commands_that_look_are_those_of_machine_cfg():
    """Every macro that goes by way of `_GOTO`, and no other: `PARK` changes level without it."""
    cfg = (Path(P.__file__).parents[1] / "klipper" / "config" / "machine.cfg").read_text()
    macros = re.split(r"^\[gcode_macro (\w+)\]", cfg, flags=re.M)
    found = {name for name, body in zip(macros[1::2], macros[2::2]) if re.search(r"^ *_GOTO ", re.split(r"^\[", body, flags=re.M)[0], re.M)}
    assert {n.lower() for n in found} == motion.LOOKS


# ---- a stall that is found --------------------------------------------------------------------------------------------------

def reads(twin):
    """Count the reads of `track_slips` from now on."""
    n = []
    kind = type(twin)
    twin.__class__ = type("Read", (kind,), {"track_slips": property(lambda t: (n.append(1), t.__dict__["track_slips"])[1],
                                                                    lambda t, v: t.__dict__.__setitem__("track_slips", v))})
    return n


def test_the_number_is_read_after_every_travel_that_changed_level_and_after_no_other():
    twin, m, w, feed = calibrated_wall([], columns=2)
    top, low = [[p for p in range(13, 25) if wall.level_of(p) == n][:2] for n in (1, 0)]
    m._home()
    n = reads(twin)
    m.twin.goto_pocket(top[0]), m.twin.goto_pocket(top[1]), m.twin.park()
    assert n == []
    for pocket in (low[0], top[0], low[1]):
        before = len(n)
        m.twin.goto_pocket(pocket)
        assert len(n) == before + 1
    m.twin.goto_pocket(low[0]), m.twin.park(), m.twin.goto_pocket(top[1])
    assert len(n) == 3


def test_a_stall_found_on_the_way_to_a_card_is_calibrated_before_the_card_is_picked_and_counted_once():
    twin, m, w, feed = calibrated_wall([f"c{i}" for i in range(6)], columns=2)
    top, low = [next(p for p in (14, 20) if wall.level_of(p) == n) for n in (1, 0)]
    for dst in (top, low, top, low):
        m.intake(dst)
    asked, look = full_calibrations(m), Look(twin, every=1)
    picked = lambda: sum(e[0] == "pick" for e in twin.events)
    other_level(twin, m, low)
    twin.track_off_mm, twin.bridge_turn_mm = 2 * P.TRACK_POLE_PAIR_MM, 0.4      # it jammed just now; every card still went in
    before = picked()
    seen = []
    real = m.calibrate
    m.calibrate = lambda pockets: (seen.append(picked()), real(pockets))[1]
    m.transfer(low, top)
    assert twin.track_slips == 1 and asked == [None] and seen == [before]
    assert ("TO_SRC", "calibration_lost", "IDLE") in m.trace and marked(m) == (1, None) and worst_mm(twin) < 0.5
    for _ in range(2):                                            # looks and `HOME`s after it read the same number
        m.transfer(top, low), m.transfer(low, top)
    m._home()
    assert look.looks > 3 and twin.track_slips == 1 and asked == [None] and marked(m) == (1, None)
    assert catalog.diff(twin, m.db) == {} and m.suspect == set() and not twin.lost


@pytest.mark.parametrize("stalls", (1, 2))
def test_a_stall_the_look_finds_during_a_calibration_makes_it_again_not_good(stalls):
    """The numbers read in the middle must not become the one the calibration goes by: what was measured before the stall is off."""
    twin, m, w, feed = calibrated_wall(["a"], columns=2)
    asked, look, left = full_calibrations(m), Look(twin), [stalls]
    real = m.calibrate

    def jams(pockets):
        if left[0]:
            left[0] -= 1
            twin.stall_track(1, turn_mm=0.1)                      # turned twice as far as 0.2, a bin of this wall is past what can be calibrated
            look.changes = look.every - 1                         # the job's first change of level looks
        return real(pockets)
    m.calibrate = jams
    m.calibrate_wall()
    assert twin.track_slips == 1 and marked(m) == (0, "track_stalled") and asked == [None]
    m.intake(14)
    assert twin.track_slips == stalls and asked == [None] * (stalls + 1) and marked(m) == (stalls, None)
    assert worst_mm(twin) < 0.5 and catalog.diff(twin, m.db) == {}


def test_a_motor_that_stalls_in_every_calibration_ends_with_a_person():
    twin, m, w, feed = calibrated_wall(["a"], columns=2)
    asked, real = full_calibrations(m), m.calibrate
    m.calibrate = lambda pockets: (real(pockets), setattr(twin, "track_slips", twin.track_slips + 1))[0]
    twin.track_slips = 1
    m._home()
    with pytest.raises(Stop) as stop:
        m.intake(14)
    assert stop.value.kind == "wall_uncalibrated" and m.state == "IDLE" and len(asked) == pickplace.CAL_TRIES
    assert m.calibration_lost()["waits_for_person"] and twin.count() == 1 and not twin.held


def test_a_wall_never_calibrated_goes_on_after_a_look_that_failed():
    twin, m = setup(["a"])
    look = Look(twin, every=1)
    look.says = NOT_FOUND
    low = next(p for p in twin.pockets if wall.level_of(p) != twin.level)
    with pytest.raises(motion.HomeFailed):
        m.twin.goto_pocket(low)
    assert m.calibration_lost() is None and m.must_home
