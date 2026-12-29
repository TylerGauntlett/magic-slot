"""The service's motion adapter: how it reads what the firmware says (ICD-03 sections 2 and 3; task T-0105).

Three things the state machine (`pickplace.py`) needs from ICD-03 and must not get wrong:

1. **Which error it was.** A refusal is reported inside Klipper's own wrapper, for example
   ``Error evaluating 'gcode_macro TOUCH:gcode': gcode.CommandError: E_NOT_AT_POCKET``, so the `E_` name is searched
   for anywhere in the text, never matched at the start. Klipper's own command errors carry no `E_` name and are
   recognised by their wording (section 3 b). A shutdown is told by the firmware state, not by text (section 3 c), so
   it is not classified here: the state machine reads `homed` and the vacuum.
2. **What a touch height means.** `_CC.touch_z` is Z_motion: 0 at the lift's home switch at the top of the tower and
   every working height negative (section 2, section 5). The service turns it into millimetres above the pocket's
   floor with its own floor table (section 2; section 6 items e and f).
3. **When `HOME` must come first**: after any probe error (T-0109: everything answers `E_NOT_HOMED` until `HOME`),
   after the firmware released the motors on idle (section 4), and after an `E_NOT_HOMED` refusal.
4. **When no answer came at all** (T-0149). A timeout, a dropped Moonraker connection, or any other exception that is
   not the firmware's answer is turned by `Link` into a `LinkError`, a `MotionError` the state machine catches like any
   other and classifies as `link`. Without it such an error escaped raw and left the state machine mid-cycle.
   Since T-0156 the two Moonraker status reads the service makes (`homed`, `last_probe_z`) are wrapped the same way,
   the Pi's own sensors (vacuum on I2C, the tray switches, the camera) raise `SensorError`, and a cancelled call
   (`asyncio.CancelledError`, a `BaseException`) raises `Cancelled`. All three are `LinkError`s, so every path that
   catches one catches the others; `fault_cause()` gives the `FAULT` cause each ends in.
5. **When the firmware has shut down** (ICD-03 section 3 c; T-0184). The state (`/printer/info`: `ready`, `startup`,
   `error`, `shutdown`) is read through the link like `homed`, and so are Klipper's reason (`shutdown_message`, which
   stands for `/printer/info`'s `state_message`) and Moonraker's `restart`, `firmware_restart` and `emergency_stop`: a call
   to any of them that gets no answer is a `LinkError` (`link_lost`), never a raw exception. `next_restart` says which of
   the two restarts the firmware needs next, and in which state either would make things worse (T-0349).
6. **Whether the firmware still has the wall's count** (ICD-03 section 2 `_CC.wall_columns`; T-0235). It reads 0 after
   any firmware restart (a power loss, `Lost communication with MCU`, `firmware_restart`, however the service heard of
   it) and after the cover loop opens; the service reads it before every cycle and before recovery's touches, and
   forgets its own count when it reads 0. Read through the link like `homed`.
7. **Whether a cover is off** (ICD-03 section 2 `gcode_button cover_loop`, T-0298): read before every cycle, at start-up
   and at each step of recovery; the changes also arrive as events (`Machine.cover_opened`, `cover_closed`).

8. **What the firmware holds of the calibration** (ICD-03 section 2, Klipper's `save_variables`; T-0323): the twin's
   `offsets` and `level_dz`, which stand for `p<id>_dx`, `p<id>_dy` and `l<level>_dz`. The service compares them with its
   own record before every count of the wall, so before anything moves over a pocket after a start or a restart. Either may
   be `None`, as Moonraker serves it outside `ready`: "not known", never "nothing stored" (`NotServed`, T-0349).

`test_icd03.py` holds `ERROR_NAMES` equal to section 3 (a) and every phrase in `KLIPPER_PHRASES` to a row of 3 (b).
The real client is `moonraker.MoonrakerMotion` (T-0353). The twin (`simulation/twin`) stands in for it: its `MotionError` text carries the `E_` name as the firmware's
would, its `KlipperError` carries Klipper's text, and `last_probe_z` is `_CC.touch_z`.
"""
from __future__ import annotations

import asyncio
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "simulation" / "twin"))

import params as P  # noqa: E402
import wall  # noqa: E402
from twin import COMMANDS, MotionError, Twin  # noqa: E402

# ICD-03 section 3 (a): every name a named command refuses with. Nothing moved; the pump is as it was.
ERROR_NAMES = ("E_NOT_HOMED", "E_HEAD_DOWN", "E_NOT_AT_POCKET", "E_UNKNOWN_POCKET", "E_CARD_HELD",
               "E_BAD_PARAMETER", "E_REACH_LIMIT", "E_COVER_OPEN", "E_WALL_COUNT")

# ICD-03 section 3 (b): Klipper's own command errors, by a phrase each message contains. The head has moved.
# "No trigger" also answers a failed HOME; that one is told by the command, not the text (`HomeFailed` below).
KLIPPER_PHRASES = {
    "No trigger on": "no_trigger",                         # TOUCH reached its bound: without EXPECT, the switch has failed
    "Probe triggered prior to movement": "triggered_prior",  # switch already pressed, or its wire broken (normally closed)
    "Probe samples exceed samples_tolerance": "samples",   # TOUCH SAMPLES=n disagreed twice; the head is down
    "still triggered after retract": "endstop_stuck",      # HOME only
    "Move out of range": "out_of_range",                   # should not happen through the named commands
    "Must home axis first": "out_of_range",
}

PROBE_ERRORS = {"no_trigger", "triggered_prior", "samples"}   # after any of these nothing moves until HOME (T-0109)
SWITCH_FAILED = {"no_trigger", "triggered_prior"}             # the cup switch cannot be trusted: a person must look

NOT_HOMED = "refused:E_NOT_HOMED"     # `classify`: the firmware has forgotten where it is
COVER_OPEN = "refused:E_COVER_OPEN"   # `classify`: nothing moved, a person has a cover off (section 4; `COVER`, T-0298)

_NAME = re.compile(r"(?<![A-Z0-9_])E_[A-Z0-9_]*[A-Z0-9]")


class HomeFailed(MotionError):
    """`HOME` failed (ICD-03 section 3 b: "No trigger" or "Endstop … still triggered after retract" in reply to
    `HOME`), or the look at the track that a travel command makes on some level changes did (`LOOKS`, T-0519). Klipper has
    switched the motors off and the position is unknown: a person must look. Raised by the command that failed, never guessed
    from the text alone: the same words in reply to `TOUCH` mean the cup's switch."""

    def __init__(self, cause: BaseException, command: str = "home"):
        what = "HOME failed" if command == "home" else f"{command.upper()}: the track's home switch was not found"
        super().__init__(None, f"{what}: {text(cause)}")
        self.cause, self.command = cause, command


# How long the service waits for a command's answer before calling it no answer (`LinkError`, T-0149). One figure for
# every command [assumed 30 s, STATE_MACHINE.md section 4], with these exceptions. `HOME` runs at the homing speeds from wherever the
# machine stands: 46.4 s from the far end of a four-column wall [measured: CI job 158810346275, real Klipper, a simulated board;
# T-0353], and over 30 s from the far pocket of any wall, which is where a probe error leaves it. 60 s allows that with a
# quarter to spare. The count: `MEASURE_WALL` takes about 18, 49 and 80 s
# at two, three and four columns and about 112 s with a switch that never trips (every window searched, then `HOME`)
# [derived from assumed: simulation/twin/TIMES.md, movetime.measure_wall_plan, T-0249]. 150 s allows the longest with
# more than a quarter to spare (T-0281; `test_the_count_s_timeout_allows_the_longest_measure_wall_with_a_margin`).
# The commands that may look at the track on a level change (`LOOKS`, T-0494) take 38.6 s at most, when the switch is never found: 5.6 s
# back to the tower from the far end of a four-column wall, then 33 s of Klipper's search, one and a half times the track's travel at
# 40 mm/s, whatever the wall's width [derived from assumed: movetime.py, machine.cfg; the 36 s that `live_track.py` measured on a simulated
# board fits]. 60 s allows that with half as much again (T-0519; `test_the_wait_for_a_travel_is_longer_than_the_longest_look`).
# A status read or one of Moonraker's endpoints moves nothing and answers at once, or never (ICD-03 section 3 c): 10 s
# [assumed; the reads in `release/firmware/test-install.sh` use the same]. Every request has a limit (T-0349).
COMMAND_TIMEOUT_S = 30.0          # [assumed]
# The travel commands: with nothing on the cup, every fifth level change homes the track alone, inside the command (ICD-03 section 4, T-0494).
# `PARK` changes level too and does not look.
LOOKS = frozenset({"goto_pocket", "goto_station", "tray_release", "cal_touch"})
TIMEOUT_S = {"home": 60.0, "measure_wall": 150.0} | dict.fromkeys(LOOKS, 60.0)   # [derived from assumed]
READ_TIMEOUT_S = 10.0             # [assumed]


def timeout_s(name: str) -> float:
    """The service's wait for the answer to a command, a status read or an endpoint, in seconds (the Moonraker client sets
    it per request)."""
    if name in READS_LINKED | ENDPOINTS_LINKED:
        return READ_TIMEOUT_S
    return TIMEOUT_S.get(name, COMMAND_TIMEOUT_S)


class LinkError(MotionError):
    """The service got no answer to a motion command: its own timeout per command (`timeout_s`: 30 s, `HOME` and a travel 60 s, the count 150 s;
    STATE_MACHINE.md section 4), a dropped Moonraker connection, or anything else raised that is not the firmware's reply (T-0149).
    Whether the command ran is unknown, so the state machine stops in `FAULT` (`link_lost`) and keeps the journal."""

    def __init__(self, command: str, cause: BaseException):
        super().__init__(None, f"{command}: no answer ({type(cause).__name__}: {cause})")
        self.command, self.cause = command, cause


class SensorError(LinkError):
    """A read of one of the Pi's own sensors raised: the vacuum sensor on the Pi's I2C bus, a tray's seated switch,
    or the camera (ICD-03 section 2: neither vacuum nor tray switches go through the firmware; ICD-06 for the camera).
    The firmware may be fine, but the service cannot tell whether a card is on the cup, a tray is in, or what the card
    is, so it stops in `FAULT` (`sensor_failed`) as it does for no answer (T-0156)."""


class Cancelled(LinkError):
    """The call was cancelled (`asyncio.CancelledError`): the task running the job was cancelled while it waited on a
    command or a read. Whether the command ran is as unknown as after a timeout, so the state machine ends in `FAULT`
    (`cancelled`) with the journal kept, then lets the cancellation go on to its caller (T-0156, judgment call)."""


# What the service asks Moonraker for (ICD-03 sections 1 and 2): every firmware command (the twin's list, which
# test_icd.py holds to section 1), the status reads, `toolhead.homed_axes`, `_CC.touch_z`, `_CC.wall_columns`
# (T-0235), the cover loop (`gcode_button cover_loop`, the twin's `cover_open`, T-0298), the saved calibration
# (`save_variables.variables`, the twin's `offsets` and `level_dz`, T-0323) and count of track stalls (`track_slips`, T-0390), the firmware state and its reason
# (`/printer/info` `state` and `state_message`, the twin's `state` and `shutdown_message`), and Moonraker's three endpoints
# (section 3 c): `POST /printer/firmware_restart`, `POST /printer/emergency_stop` (T-0184) and `POST /printer/restart` (T-0349).
COMMANDS_LINKED = frozenset(COMMANDS)
READS_LINKED = frozenset({"homed", "last_probe_z", "state", "wall_columns", "cover_open", "offsets", "level_dz",
                          "track_slips", "shutdown_message"})
ENDPOINTS_LINKED = frozenset({"firmware_restart", "restart", "emergency_stop"})
# What the service reads from the Pi itself, not through the firmware (ICD-03 section 2, ICD-02 section 3; ICD-06).
SENSORS = frozenset({"vacuum_ok", "tray_seated", "visible_printing"})
LINKED = COMMANDS_LINKED | READS_LINKED | ENDPOINTS_LINKED | SENSORS

# ICD-03 section 2: the firmware states `/printer/info` reports. Only `ready` takes commands; `startup` is on its way
# there (after a restart), `error` and `shutdown` need a restart: which one is `next_restart`'s (section 3 c).
READY = "ready"
STARTUP = "startup"
FIRMWARE_STATES = ("ready", "startup", "error", "shutdown")

# In reply to `HOME`: the track never found its switch (ICD-03 section 4, "A stalled track motor"; T-0390). A phrase Klipper
# words otherwise after an upgrade costs one missed doubt when the power goes off before the next `HOME`, which counts it.
NO_TRACK_SWITCH = "No trigger on stepper_x"
# In reply to one of `LOOKS`: the look at the track found no switch, or one that stays pressed (ICD-03 section 3 b; T-0519). The head is where it
# was in the tower and the motors are off, as after a `HOME` that failed.
LOOK_FAILED = (NO_TRACK_SWITCH, "Endstop stepper_x still triggered")
HOME_FAILED = ("No trigger on", "still triggered after retract")      # in reply to `HOME`: any of the three switches
HOMES_OR_TRAVELS = LOOKS | {"home", "park", "measure_wall"}           # after these the head may be on another level

# What in Klipper's `state_message` decides which restart is sent (ICD-03 section 3 c; T-0349). If a Klipper upgrade words the
# first two otherwise, the service sends one `restart` too many, or stops for a person.
NO_BOARD = "Unable to connect"                    # Klipper looked for the board for 90 s and there is none
BOARD_SHUT_DOWN = "config as it is shutdown"      # the board answered: it is there, still shut down from before
# Klipper that never started ends its message in one of these. After an emergency stop (Stop now) it reads `shutdown`, message
# unchanged, but it is still the state `error` in all that matters.
NEVER_STARTED = ("Error configuring printer", "Printer is halted")


def next_restart(state: str, message: str, last: str | None, started: bool = True) -> tuple[str, str] | None:
    """(endpoint, why) for a firmware that has settled in `state` with `message` (ICD-03 section 3 c; T-0349); None when
    nothing is to be sent: it is `ready`, or only a person can help. `last` is what this recovery did last: an endpoint,
    `STARTUP` (it only waited), or None. `started`: Klipper has read `ready` since it was last asked to start.

    `firmware_restart` resets the board, but only over a link that is up. After a `shutdown` Klipper has the board's own
    reset command, so it is safe to ask for. In `error` it may not, and with no board there it leaves Moonraker silent
    until Klipper's process is restarted: `restart` comes first, and `firmware_restart` only once the board has answered
    that it is still shut down. The same holds for Klipper that Stop now caught while it was starting (`started` False): it
    reads `shutdown` with the stop's message, as any stop does, but may not have read who the board is (T-0353, T-0381)."""
    if state == READY:
        return None
    if BOARD_SHUT_DOWN in message:
        return "firmware_restart", "board_shut_down"
    if NO_BOARD in message and last is not None:                 # Klipper has just looked
        return None
    if state == "shutdown" and started and not any(text_ in message for text_ in NEVER_STARTED):
        return "firmware_restart", "shutdown"
    return "restart", "error"


class NotReady(MotionError):
    """The restarts the firmware needed were sent, but it does not read `ready` (T-0184, T-0349): the board did not come
    back (a USB cable out, the controller without power), or Klipper cannot start. A person must look (`FAULT`, `shutdown`)."""

    def __init__(self, state: str):
        super().__init__(None, f"firmware still {state!r} after a restart")
        self.state = state


class NotServed(MotionError):
    """The saved calibration was asked for and the answer was `null` (ICD-03 section 2; T-0349): the firmware is not
    `ready`, so what it holds is not known. Nothing may be stored or sent because of it. The state machine handles it as any
    refused command: it reads the firmware's state, which says why."""

    def __init__(self):
        super().__init__(None, "the saved calibration reads null: the firmware is not ready")


def fault_cause(err: LinkError) -> str:
    """The `FAULT` cause a `LinkError` ends in: `cancelled`, `sensor_failed` or `link_lost`."""
    if isinstance(err, Cancelled):
        return "cancelled"
    if isinstance(err, SensorError):
        return "sensor_failed"
    return "link_lost"


def _wrap(name: str, err: BaseException) -> LinkError:
    if isinstance(err, asyncio.CancelledError):
        return Cancelled(name, err)
    return (SensorError if name in SENSORS else LinkError)(name, err)


class Link:
    """The service's side of the connection to Moonraker and to the Pi's sensors, standing in front of the twin. A
    command or a read in `LINKED` that raises something other than a `MotionError` (the firmware's answer) raises a
    `LinkError` instead: `SensorError` for the Pi's own sensors, `Cancelled` for a cancelled call, plain `LinkError`
    for everything Moonraker serves. `homed` and `last_probe_z` are values, not calls, so they are wrapped as they are
    read. Every other attribute (`pockets`, `trays`, …) is the twin's, read at the moment it is used, so a test may
    replace a twin method after the `Machine` is built.

    It also sees every command, the calibration job's too, so it is what knows when the firmware may have looked at the track
    (T-0519): `looked(None)` is called after every `HOME` that ended and every travel that changed level, and `looked(err)` after one that
    found no home switch, which is raised as `HomeFailed`, whichever command it was."""

    def __init__(self, twin, looked=None):
        object.__setattr__(self, "_twin", twin)
        object.__setattr__(self, "_looked", looked or (lambda failed: None))
        object.__setattr__(self, "_level", None)               # the level the last command left the head on; None: not known

    def _level_after(self, name: str, args: tuple) -> int | None:
        if name in ("home", "park"):
            return P.BLOCKS_HIGH - 1
        if name == "goto_station":
            return wall.level_of(self._twin.layout.station[0])
        return wall.level_of(args[0]) if name in LOOKS else None

    def _track(self, name: str, args: tuple) -> None:
        """A command of `HOMES_OR_TRAVELS` has ended: was it one in which the firmware may have looked?"""
        before, after = self._level, self._level_after(name, args)
        object.__setattr__(self, "_level", after)
        if name == "home" or (name in LOOKS and before != after):
            self._looked(None)

    def __getattr__(self, name: str):
        if name not in LINKED:
            return getattr(self._twin, name)
        try:
            value = getattr(self._twin, name)                  # a status read (`homed`) happens here
        except MotionError:
            raise
        except (Exception, asyncio.CancelledError) as err:    # noqa: BLE001  not the firmware's answer
            raise _wrap(name, err) from err
        if not callable(value):
            return value

        def command(*args, **kwargs):
            try:
                answer = value(*args, **kwargs)
            except MotionError as err:
                if name in HOMES_OR_TRAVELS:
                    object.__setattr__(self, "_level", None)
                    if any(said in text(err) for said in (HOME_FAILED if name == "home" else LOOK_FAILED if name in LOOKS else ())):
                        failed = HomeFailed(err, name)
                        self._looked(failed)
                        raise failed from err
                raise
            except (Exception, asyncio.CancelledError) as err:   # noqa: BLE001  not the firmware's answer: no answer at all
                object.__setattr__(self, "_level", None)
                raise _wrap(name, err) from err
            if name in HOMES_OR_TRAVELS:
                self._track(name, args)
            return answer
        return command

    def __setattr__(self, name: str, value) -> None:
        setattr(self._twin, name, value)


def text(err: BaseException) -> str:
    """What the service would read from Moonraker: Klipper's message if there is one, else the error's text."""
    return getattr(err, "message", None) or str(err)


def error_name(message: str) -> str | None:
    """The ICD-03 section 3 (a) name anywhere in `message`, or None. A name may be preceded by Klipper's wrapper and
    followed by a few words of detail; a token that only looks like one but is not listed is not a name."""
    for found in _NAME.findall(message):
        if found in ERROR_NAMES:
            return found
    return None


def classify(err: BaseException | None) -> str | None:
    """One word for what went wrong: `refused:<E_ name>`, a `KLIPPER_PHRASES` value, `home_failed`, `link` (no
    answer: `LinkError`), or `other` (a firmware shutdown and the like: the state machine tells these apart by
    `homed` and the vacuum). None when there was no error (a restart found a journal)."""
    if err is None:
        return None
    if isinstance(err, HomeFailed):
        return "home_failed"
    if isinstance(err, LinkError):                        # SensorError and Cancelled too
        return "link"
    message = text(err)
    name = error_name(message)
    if name:
        return f"refused:{name}"
    for phrase, kind in KLIPPER_PHRASES.items():
        if phrase in message:
            return kind
    return "other"


def needs_home(kind: str | None) -> bool:
    """After this error, nothing may move until `HOME` succeeds (ICD-03 sections 3 and 4)."""
    return kind in PROBE_ERRORS or kind == NOT_HOMED or kind == "endstop_stuck"


def nominal_floor_z(level: int, tray: bool) -> float:
    """Z_motion at which the empty cup trips on a pocket's floor, from the drawings: the level's travel height less
    the plunge to an empty storage floor (−42.3 top level, −142.3 bottom, ICD-03 section 5), raised by a tray's
    floor rise [derived from assumed: ICD-03 section 5, params.LIFT_REACH_ABOVE_LEVEL_MM, TRAY_FLOOR_RISE_MM 1.8 mm
    from finding T-0065]. The floor table's seed until calibration measures each floor (ICD-03 section 6 e, f)."""
    return round(P.travel_z(level) - P.LIFT_REACH_ABOVE_LEVEL_MM + (P.TRAY_FLOOR_RISE_MM if tray else 0.0), 4)


class FloorTable:
    """The service's per-pocket floor Z (ICD-03 section 2). Seeded from the drawings; `set` takes a measured floor
    (calibration, items e and f) when the service's calibration job exists."""

    def __init__(self, pockets, trays: set[int]):
        self.z = {p.pocket_id: nominal_floor_z(p.level, p.pocket_id in trays) for p in pockets}

    def set(self, pocket: int, floor_z: float) -> None:
        self.z[pocket] = floor_z

    def height(self, pocket: int, touch_z: float) -> float:
        """Millimetres above this pocket's floor of a trip at `touch_z` (ICD-03's negative Z). Below the floor is
        negative: an open tray's bay (finding T-0104) or a floor that moved."""
        return round(touch_z - self.z[pocket], 4)
