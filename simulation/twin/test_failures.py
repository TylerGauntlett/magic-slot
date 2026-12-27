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
    assert [e[0] for e in t.events].count("idle_held") == 1  # the timeout fired, once, and did nothing


# ---- the board, its USB cable and Klipper's restarts (ICD-03 section 3 c; T-0381) --------------------------------------------

def test_with_only_the_usb_cable_out_the_card_stays_until_a_restart_reaches_the_board():
    """[measured: CI job 158687557702]: the pump's line stayed on with the cable out, and either restart switched it off."""
    for how in ("restart", "firmware_restart"):
        t = holding(machine())
        t.goto_pocket(14)
        t.lights(True)
        t.unplug_usb()
        assert t.state == "shutdown" and t.shutdown_message == T.LOST_COMMS and not t.homed
        with pytest.raises(T.FirmwareShutdown):
            t.release()
        assert t.held and t.pump and t.lit and t.vacuum_ok()
        t.emergency_stop()                                 # it cannot reach the board either
        assert t.held and t.pump and t.shutdown_message == T.LOST_COMMS
        t.firmware_restart()                               # no board: Klipper looks for it
        assert t.state == "startup" and t.held
        t.wait(P.KLIPPER_LOOKS_S - 1)
        assert t.state == "startup"
        t.wait(1)
        assert t.state == "error" and t.shutdown_message == T.NO_BOARD and t.held and t.pump
        t.plug_in_usb()
        assert t.state == "error" and t.held               # Klipper has stopped looking
        t.restart()
        assert t.state == "ready" and not t.held and not t.pump and not t.lit and len(t.pockets[14].lodged) == 1
        t = holding(machine())                             # and with the cable in, either switches the pump off
        getattr(t, how)()
        assert t.state == "ready" and not t.held and not t.pump and not t.homed


BOARDS = {"kept": lambda t: None, "shut down": T.Twin.board_shuts_down, "off": T.Twin.board_loses_power}


@pytest.mark.parametrize("board, first, state, message", [
    ("kept", "firmware_restart", "error", T.NO_RESET), ("kept", "restart", "ready", None),
    ("shut down", "firmware_restart", "error", T.BOARD_IS_SHUT_DOWN), ("shut down", "restart", "error", T.BOARD_IS_SHUT_DOWN),
    ("off", "firmware_restart", "ready", None), ("off", "restart", "ready", None)])
def test_what_a_first_restart_finds_when_the_cable_is_back(board, first, state, message):
    """ICD-03 section 3 (c)'s table of a board that was unplugged [measured: CI job 158676619040]."""
    t = holding(machine())
    t.unplug_usb()
    BOARDS[board](t)
    assert bool(t.held) == (board == "kept")
    t.plug_in_usb()
    getattr(t, first)()
    assert (t.state, t.shutdown_message) == (state, message)
    if state == "error":
        assert t.offsets is None and t.level_dz is None    # Moonraker's `null`, not "nothing stored"
        t.firmware_restart() if message == T.BOARD_IS_SHUT_DOWN else t.restart()
        assert t.state == "ready"
    assert not t.held and t.offsets == {} and t.wall_columns == 0
    t.home()


def test_a_firmware_restart_that_cannot_name_its_board_silences_moonraker_and_restart_does_not():
    """T-0340: Klipper that has not read who the board is pulls the port's reset line, and there is no port."""
    t = machine()
    t.set_pocket_offset(STORAGE_LOW, 0.4, -0.2)
    t.unplug_usb()
    t.firmware_restart()                                   # after a shutdown it is safe: Klipper knew the board
    t.wait(P.KLIPPER_LOOKS_S)
    t.restart()
    t.wait(P.KLIPPER_LOOKS_S)
    assert t.state == "error" and not t.silent
    t.firmware_restart()
    clock = t.clock_s
    for ask in (lambda: t.state, lambda: t.shutdown_message, t.restart, t.firmware_restart, t.emergency_stop):
        with pytest.raises(TimeoutError):
            ask()
    assert t.clock_s - clock == pytest.approx(5 * P.READ_LIMIT_S)
    clock = t.clock_s
    with pytest.raises(TimeoutError):
        t.home()
    assert t.clock_s - clock == pytest.approx(P.COMMAND_LIMIT_S)
    t.plug_in_usb()
    assert t.silent                                        # the cable alone does not help
    t.restart_klipper_process()
    assert t.state == "ready" and t.offsets == {STORAGE_LOW: (0.4, -0.2)}


def test_a_variables_file_klipper_cannot_read_keeps_it_from_starting_until_the_power_goes():
    """T-0340, T-0348: neither restart helps; before a new Klipper process the file is moved aside, and nothing is stored."""
    t = machine()
    t.set_pocket_offset(STORAGE_LOW, 0.4, -0.2)
    t.variables_ok = False
    for how in ("firmware_restart", "restart"):
        getattr(t, how)()
        assert t.state == "error" and t.shutdown_message == T.BAD_VARIABLES and t.offsets is None
    t.power_loss()
    assert t.state == "ready" and t.offsets == {}


def test_a_stop_while_klipper_starts_stands_and_an_error_keeps_its_words():
    t = machine()
    t.start_in_time = True
    t.firmware_restart()
    t.wait(P.FIRMWARE_RESTART_S - 1)
    assert t.state == "startup"
    t.emergency_stop()
    t.wait(P.KLIPPER_LOOKS_S)
    assert t.state == "shutdown" and t.shutdown_message == T.EMERGENCY_STOP
    t.unplug_usb()
    t.restart()
    t.wait(P.KLIPPER_LOOKS_S)
    t.emergency_stop()                                     # [measured: CI job 158676619040]
    assert t.state == "shutdown" and t.shutdown_message == T.NO_BOARD
    t.restart()
    t.wait(1)
    t.plug_in_usb()                                        # Klipper that is still looking finds it by itself
    t.wait(P.FIRMWARE_RESTART_S)
    assert t.state == "ready"


def test_the_messages_the_service_reads_are_the_ones_icd03_quotes():
    text = " ".join(section(ICD03, "3. Errors").split("**(c) Shutdown.**")[1].split())
    for message in (T.NO_BOARD, T.BOARD_IS_SHUT_DOWN, T.NO_RESET, T.BAD_VARIABLES):
        assert message.strip().splitlines()[0] in text and message.strip().splitlines()[-1] in text
