"""Failures on demand, a failed HOME and the firmware's shutdown (T-0100; ICD-03 section 3).

`fail_next(command, error)` makes the next call fail as ICD-03 says that error leaves the machine; `shutdown()` and
`firmware_restart()` are section 3 (c). The drop rule in a shutdown is `power_loss()`'s, held equal here.
"""
import copy
import re

import pytest

import params as P
import twin as T
from test_icd import ERRORS, ICD03, names, section

STORAGE_LOW = 2           # level 0, rear row, enclosed layout: a storage pocket
CALL = {"home": (), "park": (), "goto_pocket": (STORAGE_LOW,), "goto_station": (), "touch": (), "grip": (), "release": (),
        "lift": (), "lights": (True,), "set_pocket_offset": (STORAGE_LOW, 0.1, 0.1), "tray_release": (10,), "measure_wall": (),
        "cal_touch": (STORAGE_LOW, 0.0, 0.0), "set_level_offset": (0, 0.0)}


def machine(cards: int = 5) -> T.Twin:
    t = T.Twin(layout=P.ENCLOSED_LAYOUT, params=P.Params(faults=P.FaultRates(), touch_noise_mm=0.0))
    t.load(STORAGE_LOW, [f"c{i}" for i in range(cards)])
    t.home()
    return t


def refused(code, fn, *args):
    with pytest.raises(T.MotionError) as e:
        fn(*args)
    assert e.value.code == code, e.value
    return e.value


def holding(t: T.Twin) -> T.Twin:
    """Pick the top card of STORAGE_LOW and come back up with it."""
    t.goto_pocket(STORAGE_LOW)
    t.touch()
    t.grip()
    t.lift()
    assert t.held
    return t


def test_every_command_can_be_named_and_the_list_of_names_is_icd03s():
    assert set(CALL) == set(T.COMMANDS)
    assert set(T.ERROR_NAMES) == set(names(ERRORS))
    for message in T.SHUTDOWN_MESSAGES:                   # section 3 (c) names both, as Klipper writes them
        stem = message.split("'")[0].strip()
        assert stem in section(ICD03, "3. Errors").split("**(c) Shutdown.**")[1]


# ---- refusals on demand ------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("code", T.ERROR_NAMES)
def test_an_injected_refusal_moves_nothing_and_is_used_once(code):
    t = holding(machine())
    before = (t.x_mm, t.y_mm, t.level, t.at, t.pump, [c.uid for c in t.held], t.clock_s)
    t.fail_next("goto_pocket", code)
    refused(code, t.goto_pocket, 14)
    assert (t.x_mm, t.y_mm, t.level, t.at, t.pump, [c.uid for c in t.held], t.clock_s) == before
    assert t.state == "ready" and t.homed
    t.goto_pocket(14)                                      # once only
    assert t.at == 14


def test_failures_queue_per_command_in_order():
    t = machine()
    t.fail_next("lights", "E_BAD_PARAMETER")
    t.fail_next("lights", "E_NOT_HOMED")
    t.goto_pocket(STORAGE_LOW)                             # another command does not use them
    refused("E_BAD_PARAMETER", t.lights, True)
    refused("E_NOT_HOMED", t.lights, True)
    t.lights(True)
    assert t.lit


def test_a_failure_that_cannot_happen_to_that_command_is_refused_by_the_test_harness():
    t = machine()
    for command, error in (("goto_pocket", T.HOME_NO_TRIGGER), ("home", T.NO_TRIGGER), ("grip", T.OUT_OF_RANGE),
                           ("touch", "E_NOT_A_NAME"), ("dance", "E_NOT_HOMED"), ("home", "Lost communication")):
        with pytest.raises(ValueError):
            t.fail_next(command, error)


# ---- HOME fails (ICD-03 section 3 b: the motors go off, position unknown) ---------------------------------------------

@pytest.mark.parametrize("message", T.HOME_MESSAGES)
def test_a_failed_home_switches_the_motors_off_and_keeps_the_card_on_the_cup(message):
    t = holding(machine())
    held = [c.uid for c in t.held]
    t.fail_next("home", message)
    with pytest.raises(T.KlipperError) as e:
        t.home()
    assert e.value.code is None and e.value.message == message
    assert re.search(r"No trigger on .+ after full movement|Endstop .+ still triggered after retract", message)
    assert not t.homed and t.state == "ready"              # a command error, not a shutdown
    assert [c.uid for c in t.held] == held and t.pump      # the pump is not a motor
    for name in ("park", "goto_pocket", "goto_station", "touch", "lift", "measure_wall"):
        refused("E_NOT_HOMED", getattr(t, name), *CALL[name])
    t.home()                                               # the next HOME is an ordinary one
    assert t.homed and [c.uid for c in t.held] == held


# ---- probe errors on demand (ICD-03 section 3 b; the review of T-0104) --------------------------------------------------

@pytest.mark.parametrize("again", (False, True), ids=("from travel height", "head already down"))
def test_no_trigger_on_demand_then_every_touch_fails_until_home(again):
    t = machine()
    t.goto_pocket(STORAGE_LOW)
    if again:
        t.touch()
    t.fail_next("touch", T.NO_TRIGGER)
    with pytest.raises(T.KlipperError) as e:
        t.touch()
    assert e.value.message == T.NO_TRIGGER and t.last_probe_z is None and t.down
    refused("E_NOT_HOMED", t.touch)                        # never a stale height after "No trigger" (review of T-0104)
    refused("E_NOT_HOMED", t.lift)
    assert t.touch_z is None
    t.home()
    t.goto_pocket(STORAGE_LOW)
    assert t.touch() == pytest.approx(5 * P.CARD_THICKNESS_MM)


def test_triggered_prior_on_demand_moves_nothing():
    t = machine()
    t.goto_pocket(STORAGE_LOW)
    z, clock = t.z_mm, t.clock_s
    t.fail_next("touch", T.TRIGGERED_PRIOR)
    with pytest.raises(T.KlipperError) as e:
        t.touch()
    assert e.value.message == T.TRIGGERED_PRIOR and t.z_mm == z and t.clock_s == clock
    refused("E_NOT_HOMED", t.touch)


def test_samples_exceed_on_demand_leaves_the_head_down_on_the_stack():
    t = machine()
    t.goto_pocket(STORAGE_LOW)
    t.fail_next("touch", T.SAMPLES_EXCEED)
    with pytest.raises(T.KlipperError) as e:
        t.touch(samples=3)
    assert e.value.message == T.SAMPLES_EXCEED and t.down and t.probe_locked
    t2 = machine()
    t2.goto_pocket(STORAGE_LOW)
    t2.fail_next("touch", T.SAMPLES_EXCEED)
    with pytest.raises(ValueError):
        t2.touch(samples=1)                               # one sample cannot spread


def test_a_probe_error_waits_for_a_touch_that_reaches_the_probe():
    t = machine()
    t.fail_next("touch", T.NO_TRIGGER)
    refused("E_NOT_AT_POCKET", t.touch)                    # refused before the probe: the failure is still owed
    t.goto_pocket(STORAGE_LOW)
    with pytest.raises(T.KlipperError):
        t.touch()


@pytest.mark.parametrize("message", T.GUARD_MESSAGES)
def test_klippers_guards_move_nothing(message):
    t = machine()
    t.goto_pocket(STORAGE_LOW)
    here = (t.x_mm, t.y_mm, t.level, t.at, t.clock_s)
    t.fail_next("goto_pocket", message)
    with pytest.raises(T.KlipperError):
        t.goto_pocket(12)
    assert (t.x_mm, t.y_mm, t.level, t.at, t.clock_s) == here and t.homed and t.state == "ready"


# ---- shutdown (ICD-03 section 3 c) ---------------------------------------------------------------------------------------

def outcome(t: T.Twin) -> tuple:
    return (t.stacks(), {p: [c.uid for c in q.lodged] for p, q in t.pockets.items() if q.lodged},
            sorted(c.uid for c in t.lost), [c.uid for c in t.held], t.pump, t.lit, t.homed)


def scenes():
    """Where the head can be with a card on the cup, each as a fresh twin."""
    def resting():                                         # cup down on the stack, pump on, before LIFT
        t = machine()
        t.goto_pocket(STORAGE_LOW)
        t.touch()
        t.grip()
        return t

    def up_over_a_pocket():
        t = holding(machine())
        t.goto_pocket(14)
        return t

    def in_the_well():
        t = holding(machine())
        t.park()
        return t

    def over_the_station():
        t = holding(machine())
        t.goto_station()
        t.lights(True)
        return t

    return {"resting on the stack": resting, "up over a pocket": up_over_a_pocket, "in the well": in_the_well,
            "over the station": over_the_station}


@pytest.mark.parametrize("scene", sorted(scenes()))
def test_a_shutdown_drops_the_card_where_a_power_loss_would(scene):
    a = scenes()[scene]()
    b = copy.deepcopy(a)
    a.shutdown()
    b.power_loss()
    assert outcome(a) == outcome(b)
    assert not a.held and not a.pump and not a.lit and not a.homed and a.state == "shutdown"
    assert a.count() == 5


def test_where_the_card_lands_in_each_scene():
    lands = {}
    for scene, make in scenes().items():
        t = make()
        uid = t.held[0].uid if t.held else t.pockets[STORAGE_LOW].stack[-1].uid   # resting: the pick happens at LIFT
        t.shutdown()
        lands[scene] = ("stack" if uid in t.stacks().get(t.at or 0, []) else
                        "mouth" if any(uid in [c.uid for c in p.lodged] for p in t.pockets.values()) else
                        "lost" if uid in [c.uid for c in t.lost] else "?")
    assert lands == {"resting on the stack": "stack", "up over a pocket": "mouth", "in the well": "lost",
                     "over the station": "lost"}


def test_a_shutdown_during_travel_loses_the_card_between_pockets():
    t = holding(machine())
    uid = t.held[0].uid
    t.fail_next("goto_pocket", T.LOST_COMMS)
    with pytest.raises(T.FirmwareShutdown) as e:
        t.goto_pocket(14)
    assert e.value.code is None and e.value.message == T.LOST_COMMS
    assert t.state == "shutdown" and t.at is None and [c.uid for c in t.lost] == [uid]
    assert not t.pockets[STORAGE_LOW].lodged and not t.pockets[14].lodged


def test_a_shutdown_while_lifting_a_gripped_card_leaves_it_on_its_stack():
    t = machine()
    t.goto_pocket(STORAGE_LOW)
    t.touch()
    t.grip()
    t.fail_next("lift", T.EMERGENCY_STOP)
    with pytest.raises(T.FirmwareShutdown):
        t.lift()
    assert len(t.pockets[STORAGE_LOW].stack) == 5 and not t.held and t.down


def test_in_shutdown_everything_is_refused_until_firmware_restart_then_home():
    t = holding(machine())
    t.set_pocket_offset(STORAGE_LOW, 0.4, -0.2)
    t.emergency_stop()
    assert t.state == "shutdown" and t.shutdown_message == T.EMERGENCY_STOP
    for name in T.COMMANDS:                                # a shutdown wins over every E_ name, HOME included
        with pytest.raises(T.FirmwareShutdown):
            getattr(t, name)(*CALL[name])
    t.wait(P.IDLE_TIMEOUT_S * 2)                           # nothing to time out
    assert t.state == "shutdown"
    clock = t.clock_s
    t.firmware_restart()
    assert t.state == "ready" and not t.homed and t.clock_s == clock + P.FIRMWARE_RESTART_S
    assert t.offsets == {STORAGE_LOW: (0.4, -0.2)}         # saved variables survive
    refused("E_NOT_HOMED", t.goto_pocket, STORAGE_LOW)
    t.home()
    t.goto_pocket(STORAGE_LOW)
    assert t.at == STORAGE_LOW


def test_a_firmware_restart_while_ready_drops_a_held_card_too():
    t = holding(machine())
    t.park()
    t.firmware_restart()
    assert not t.held and len(t.lost) == 1 and not t.pump and not t.homed


# ---- idle (the review of T-0104: machine.cfg's [idle_timeout] switches the lights off whether or not it is homed) ------

def test_idle_switches_the_lights_off_on_an_unhomed_machine_once():
    t = machine()
    t.goto_station()
    t.lights(True)
    t.power_loss()
    t.firmware_restart()                                  # back up, lights off by the restart
    t.home()
    t.goto_station()
    t.lights(True)
    t.fail_next("home", T.HOME_NO_TRIGGER)
    with pytest.raises(T.KlipperError):
        t.home()
    assert t.lit and not t.homed
    t.wait(P.IDLE_TIMEOUT_S)
    assert not t.lit
    t.wait(P.IDLE_TIMEOUT_S * 3)
    assert [e[0] for e in t.events].count("idle_off") == 1   # Klipper's idle_timeout fires once until the next command


def test_idle_still_never_acts_with_the_pump_on():
    t = holding(machine())
    t.wait(P.IDLE_TIMEOUT_S * 3)
    assert t.homed and t.held and "idle_off" not in [e[0] for e in t.events]
