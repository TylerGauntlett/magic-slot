"""The state-machine model against ICD-03 (motion commands and errors), read from the ICD's own text (T-0092).

Before this file nothing in the service read ICD-03, so a command renamed there would not turn `service` red
(finding T-0096). The model talks to the firmware through the twin, whose methods are ICD-03's commands in lower
case (`simulation/twin/test_icd.py` holds the twin to the same document). Here: every twin method the model calls
is either an ICD-03 command or one of the few signals that do not come through the firmware, each with its source
named; and every error name the model or its tests mention is one ICD-03 section 3 lists. Since T-0105 the motion
adapter (`motion.py`) matches error text: its names are exactly section 3 (a)'s and its Klipper phrases are rows of
3 (b), so a name added, renamed or dropped in the ICD turns this file red.
"""
import asyncio
import re
from pathlib import Path

import calibration
import motion
import pickplace
import twin
from twin import KlipperError, MotionError

ROOT = Path(__file__).resolve().parents[2]
ICD03 = (ROOT / "docs" / "interfaces" / "ICD-03-motion.md").read_text()
MODEL = Path(pickplace.__file__).read_text()
ADAPTER = Path(motion.__file__).read_text()
TESTS = (Path(__file__).parent / "test_pickplace.py").read_text()

# What the model reads that is not a firmware command, and where the real service gets it.
SIGNALS = {
    "vacuum_ok": "ICD-02 section 3: the vacuum sensor on the Pi's I2C bus, not through the firmware (ICD-03 section 2)",
    "tray_seated": "ICD-02: a seated switch per front tray, read by the Pi (ADR-0015 addendum 2)",
    "visible_printing": "ICD-06: the camera's identification of the card over the station",
    "homed": "ICD-03 section 2: `toolhead.homed_axes`",
    "last_probe_z": "ICD-03 section 2: `gcode_macro _CC` variable `touch_z` after `TOUCH`, negative Z (T-0109)",
    "pockets": "ICD-01 section 3: which pocket is which (the model reads roles, levels and trays: the floor table's seed)",
    "state": "ICD-03 section 2: Moonraker `/printer/info` state (`ready`, `startup`, `error`, `shutdown`); T-0184",
    "shutdown_message": "ICD-03 section 2: Moonraker `/printer/info` `state_message`, Klipper's reason (T-0349)",
    "wall_columns": "ICD-03 section 2: `gcode_macro _CC` variable `wall_columns`, 0 after any restart and after the cover loop opens; T-0235",
    "cover_open": "ICD-03 section 2: `gcode_button cover_loop` `state`, `PRESSED` = open; T-0298",
    "offsets": "ICD-03 section 2: `save_variables` `variables`, `p<id>_dx` and `p<id>_dy`, as `SET_POCKET_OFFSET` stored them; T-0323",
    "level_dz": "ICD-03 section 2: `save_variables` `variables`, `l<level>_dz`, as `SET_LEVEL_OFFSET` stored them; T-0323",
    "track_slips": "ICD-03 section 2: `save_variables` `variables`, `track_slips`, missing counts as 0; T-0390",
}

# Moonraker's own endpoints the model calls: not firmware commands, each named in ICD-03 section 3 (c) (T-0184).
ENDPOINTS = {
    "firmware_restart": "POST /printer/firmware_restart",
    "restart": "POST /printer/restart",
    "emergency_stop": "POST /printer/emergency_stop",
}


def section(heading: str) -> str:
    match = re.search(rf"^### {re.escape(heading)}.*?\n(.*?)(?=^### |^## |\Z)", ICD03, re.S | re.M)
    assert match, f"ICD-03 has no section {heading!r}"
    return match.group(1)


def names(text: str) -> set[str]:
    return set(re.findall(r"^\| `([A-Z_0-9]+)` \|", text, re.M))


def calls(source: str) -> set[str]:
    """Twin attributes the model uses: `self.twin.x`, `t.x` (t is always the twin in pickplace.py)."""
    return set(re.findall(r"\b(?:self\.twin|t)\.([a-z_]+)", source))


def test_every_firmware_command_the_model_sends_is_in_icd03_section_1():
    commands = names(section("1. Commands"))
    assert {"GOTO_POCKET", "GOTO_STATION", "TOUCH", "GRIP", "RELEASE", "LIFT", "LIGHTS", "HOME"} <= commands
    used = calls(MODEL)
    sent = used - set(SIGNALS) - set(ENDPOINTS)
    assert sent, "found no commands: the pattern no longer matches pickplace.py"
    # MEASURE_WALL (ADR-0027 section 6) is sent since T-0170. Until T-0169 puts it in section 1 it may only be a command
    # the twin lists as proposed; once it is in the ICD, PROPOSED_COMMANDS is empty and this allows nothing more.
    proposed = {c.upper() for c in twin.PROPOSED_COMMANDS}
    assert {c.upper() for c in sent} <= commands | proposed, f"not ICD-03 commands: {sorted(c for c in sent if c.upper() not in commands | proposed)}"
    assert {"goto_station", "lights", "measure_wall", "park"} <= sent  # the enclosed machine's two (T-0092); the wall's (T-0170)


def test_every_signal_the_model_reads_has_a_named_source():
    assert calls(MODEL) - {c.lower() for c in names(section("1. Commands"))} - set(twin.PROPOSED_COMMANDS) <= set(SIGNALS) | set(ENDPOINTS)


def test_the_shutdown_endpoints_and_states_the_model_uses_are_icd03s():
    """T-0184: the model restarts a shut-down firmware and stops it with Moonraker's endpoints, and reads the four
    states of section 2; each is in the ICD's text, so renaming one there turns this red."""
    errors = section("3. Errors")
    for name, endpoint in ENDPOINTS.items():
        assert f"self.twin.{name}()" in MODEL and endpoint in errors, name
    states = re.search(r"Firmware state \| Moonraker `/printer/info`: ([^|]*)\|", ICD03).group(1)
    assert set(re.findall(r"`([a-z]+)`", states)) == set(motion.FIRMWARE_STATES) and motion.READY in motion.FIRMWARE_STATES


def test_every_error_name_the_model_or_its_tests_use_is_in_icd03_section_3():
    listed = names(section("3. Errors"))
    assert {"E_NOT_HOMED", "E_HEAD_DOWN", "E_NOT_AT_POCKET", "E_UNKNOWN_POCKET"} <= listed
    used = set(re.findall(r"\bE_[A-Z_]+\b", MODEL + TESTS + ADAPTER))
    assert used <= listed, f"not in ICD-03 section 3: {sorted(used - listed)}"
    # The state machine itself matches no error text: names are found only by the adapter, and a shutdown is told
    # by `homed` and the vacuum, as ICD-03 section 3 says ("by the firmware state, not by text").
    assert not re.findall(r"\bE_[A-Z_]+\b", MODEL)


def test_the_adapter_knows_exactly_the_names_of_section_3a():
    match = re.search(r"\*\*\(a\) Refused by a command\.\*\*(.*?)\*\*\(b\)", section("3. Errors"), re.S)
    assert match, "ICD-03 section 3 no longer has part (a)"
    assert set(motion.ERROR_NAMES) == names(match.group(1))
    assert "E_NO_TOUCH" not in ADAPTER + MODEL and "E_HOME_FAILED" not in ADAPTER + MODEL   # gone since T-0072


def test_every_klipper_phrase_the_adapter_knows_is_a_row_of_section_3b():
    match = re.search(r"\*\*\(b\) Klipper's own command errors\.\*\*(.*?)\*\*\(c\)", section("3. Errors"), re.S)
    assert match, "ICD-03 section 3 no longer has part (b)"
    rows = re.findall(r"^\| ([^|]+) \|", match.group(1), re.M)
    for phrase in motion.KLIPPER_PHRASES:
        assert any(phrase in row for row in rows), f"{phrase!r} is not in a row of ICD-03 section 3 (b)"


def test_a_refusal_is_found_inside_klippers_wrapper_and_after_it_detail():
    wrapped = "Error evaluating 'gcode_macro TOUCH:gcode': gcode.CommandError: E_NOT_AT_POCKET"   # ICD-03 section 3 (a)
    assert motion.error_name(wrapped) == "E_NOT_AT_POCKET"
    internal = "Error evaluating 'gcode_macro _GOTO:gcode': gcode.CommandError: E_REACH_LIMIT y 109.0 > 108.2"
    assert motion.classify(MotionError(None, internal)) == "refused:E_REACH_LIMIT"
    assert motion.classify(MotionError("E_HEAD_DOWN", "LIFT before travelling")) == "refused:E_HEAD_DOWN"
    assert motion.error_name("gcode.CommandError: E_NOT_A_NAME") is None              # looks like one, is not listed
    assert motion.error_name("E_NOT_HOMEDX") is None                                   # no prefix matching
    assert motion.classify(MotionError(None, "Lost communication with MCU 'mcu'")) == "other"   # a shutdown: by state


def test_klippers_own_messages_are_told_apart_and_probe_errors_need_home():
    for message, kind in [("No trigger on probe after full movement", "no_trigger"),
                          ("Probe triggered prior to movement", "triggered_prior"),
                          ("Probe samples exceed samples_tolerance", "samples"),
                          ("Endstop stepper_z still triggered after retract", "endstop_stuck"),
                          ("Move out of range: 10.000 20.000 -150.000 [0.000]", "out_of_range")]:
        kind_found = motion.classify(KlipperError(message))
        assert kind_found == kind, message
        assert motion.needs_home(kind_found) == (kind in ("no_trigger", "triggered_prior", "samples", "endstop_stuck"))
    assert motion.needs_home("refused:E_NOT_HOMED") and not motion.needs_home("refused:E_HEAD_DOWN")
    assert motion.classify(motion.HomeFailed(KlipperError("No trigger on z after full movement"))) == "home_failed"


def test_no_answer_is_its_own_kind_and_never_a_failed_home():
    """T-0149: a timeout or a dropped connection is not the firmware's answer, so it carries no `E_` name or Klipper
    phrase; the adapter calls it `link`, and a `HOME` that got no answer is not `home_failed` (`pickplace._home`)."""
    err = motion.LinkError("home", TimeoutError("no answer from Moonraker in 30 s"))
    assert isinstance(err, MotionError) and motion.classify(err) == "link" and not motion.needs_home("link")
    assert motion.classify(motion.LinkError("touch", RuntimeError("E_NOT_HOMED in a log line"))) == "link"


def test_what_the_link_wraps_and_the_cause_each_ends_in():
    """T-0156: Moonraker serves the commands and the two status reads (ICD-03 sections 1 and 2); the vacuum sensor,
    the tray switches and the camera are the Pi's own (ICD-03 section 2: "Vacuum is not read through the firmware").
    A cancelled call is its own cause. All are `link` to the state machine, which never needs a `HOME` for them."""
    from twin import COMMANDS
    assert motion.READS_LINKED == {"homed", "last_probe_z", "state", "wall_columns", "cover_open",
                                   "offsets", "level_dz",   # T-0235: the count; T-0298: the cover loop; T-0323: the saved calibration
                                   "track_slips",           # T-0390: the stalls of the track motor
                                   "shutdown_message"}      # T-0349: Klipper's reason
    assert motion.ENDPOINTS_LINKED == set(ENDPOINTS)                                  # T-0184, T-0349
    assert motion.SENSORS == {"vacuum_ok", "tray_seated", "visible_printing"}
    assert motion.LINKED == set(COMMANDS) | motion.READS_LINKED | motion.ENDPOINTS_LINKED | motion.SENSORS
    assert not motion.SENSORS & (set(COMMANDS) | motion.READS_LINKED | motion.ENDPOINTS_LINKED)
    for name, cause, expected in [("homed", TimeoutError(), "link_lost"), ("touch", OSError(), "link_lost"),
                                  ("state", TimeoutError(), "link_lost"), ("firmware_restart", OSError(), "link_lost"),
                                  ("emergency_stop", ConnectionError(), "link_lost"),
                                  ("vacuum_ok", OSError(), "sensor_failed"), ("visible_printing", RuntimeError(), "sensor_failed"),
                                  ("goto_pocket", asyncio.CancelledError(), "cancelled"),
                                  ("tray_seated", asyncio.CancelledError(), "cancelled")]:
        err = motion._wrap(name, cause)
        assert isinstance(err, motion.LinkError) and motion.classify(err) == "link" and motion.fault_cause(err) == expected


def test_section_6b_says_the_services_two_calibration_limits():
    """T-0323: how far a part run's own *r* may be from the record's, and when a saved value counts as different."""
    text = " ".join(section("6. Calibration").replace("**", "").split())
    assert re.findall(r"its own pockets' \*r\* is more than ([\d.]+) mm from it", text) == [str(calibration.KEEP_R_MM)]
    assert [float(v) for v in re.findall(r"missing or more than ([\d.]+) mm different", text)] == [pickplace.SAVED_MM]


def test_the_link_wraps_a_status_value_as_it_is_read():
    class Twin:
        pockets = {}
        @property
        def homed(self):
            raise TimeoutError("no answer from Moonraker in 30 s")
        def vacuum_ok(self):
            raise asyncio.CancelledError()
    link = motion.Link(Twin())
    try:
        link.homed
    except motion.LinkError as err:
        assert err.command == "homed" and motion.fault_cause(err) == "link_lost"
    else:
        raise AssertionError("homed did not raise")
    try:
        link.vacuum_ok()
    except motion.Cancelled as err:
        assert isinstance(err.cause, asyncio.CancelledError)
    else:
        raise AssertionError("vacuum_ok did not raise")
    assert link.pockets == {}                                     # anything else is the twin's, unwrapped


def test_the_link_wraps_the_firmware_state_and_the_shutdown_endpoints():
    """T-0184: the state read, `firmware_restart` and `emergency_stop` go through the link: no answer is `link_lost`,
    and a `MotionError` (the firmware's own answer) passes through as it is."""
    class Twin:
        @property
        def state(self):
            raise TimeoutError("no answer from Moonraker in 30 s")
        def firmware_restart(self):
            raise ConnectionError("Moonraker went away")
        def emergency_stop(self):
            raise MotionError(None, "Shutdown due to webhooks request")
    link = motion.Link(Twin())
    for call in (lambda: link.state, link.firmware_restart):
        try:
            call()
        except motion.LinkError as err:
            assert motion.fault_cause(err) == "link_lost" and err.command in ("state", "firmware_restart")
        else:
            raise AssertionError("no LinkError")
    try:
        link.emergency_stop()
    except motion.LinkError:
        raise AssertionError("the firmware's answer is not a lost link")
    except MotionError:
        pass


def test_every_request_has_the_time_limit_section_3c_states():
    """T-0349: no request may wait for ever: one to a silenced Moonraker never answers. Each command, status read and
    endpoint has the limit the ICD gives it, and the waits for a restart are the ICD's too."""
    text = " ".join(section("3. Errors").replace("**", "").split())
    rows = dict(re.findall(r"\| (A status read or an endpoint|A command|A travel that may look at the track \([^)]*\)|The homing \(`HOME`\)|The count \(`MEASURE_WALL`\)) \| (\d+) s", text))
    (travel,) = [k for k in rows if k.startswith("A travel")]
    assert {n.lower() for n in re.findall(r"`(\w+)`", travel)} == motion.LOOKS
    assert float(rows.pop(travel)) == {motion.TIMEOUT_S[n] for n in motion.LOOKS}.pop()
    assert {k: float(v) for k, v in rows.items()} == {
        "A status read or an endpoint": motion.READ_TIMEOUT_S, "A command": motion.COMMAND_TIMEOUT_S,
        "The homing (`HOME`)": motion.TIMEOUT_S["home"], "The count (`MEASURE_WALL`)": motion.TIMEOUT_S["measure_wall"]}
    for name in motion.READS_LINKED | motion.ENDPOINTS_LINKED:
        assert motion.timeout_s(name) == motion.READ_TIMEOUT_S, name
    for name in motion.COMMANDS_LINKED:
        assert motion.timeout_s(name) == motion.TIMEOUT_S.get(name, motion.COMMAND_TIMEOUT_S), name
    assert re.findall(r"waits up to (\d+) s for one start", text) == [f"{pickplace.RESTART_POLLS * pickplace.RESTART_POLL_S:.0f}"]


def test_the_two_messages_that_choose_the_restart_are_quoted_in_section_3c():
    """T-0349: `motion.next_restart` reads two of Klipper's messages; the ICD quotes both, as CI measured them."""
    text = " ".join(section("3. Errors").split())
    for phrase in (motion.NO_BOARD, motion.BOARD_SHUT_DOWN):
        assert re.search(rf"`[^`]*{re.escape(phrase)}[^`]*`", text), phrase
