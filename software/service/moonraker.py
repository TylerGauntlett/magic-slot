"""The motion client that drives the real firmware (ADR-0008 `MoonrakerMotion`; ICD-03 sections 1 to 3; T-0353).

`MoonrakerMotion(socket_path, inputs)` has the commands, status reads and endpoints of ICD-03 under the names the
twin gives them (`motion.LINKED`), so `pickplace.Machine` drives either. It speaks JSON-RPC over Moonraker's Unix socket, each
message ended by ETX (0x03).

**One connection, many requests at once.** A command's answer comes when the command has finished, which can take a minute;
Moonraker answers what else is asked on the same connection meanwhile. So any thread may read, or stop the machine, while the
machine's thread waits. A thread of this module hands each answer to whoever asked. A connection that ends fails everything
that waits on it, and the next request opens a new one.

**What is raised.**

| What came back | Raised |
| --- | --- |
| An error with one of the macros' `E_` names in it (HTTP code 400; ICD-03 section 3 a) | `NamedRefusal`, a `MotionError`: `.code` the name, nothing moved |
| Any other of Klipper's (400; section 3 b) | `KlipperError`, a `MotionError` with no `.code`: the head has moved. In both `.message` is Klipper's text unchanged, for `motion.classify` |
| Moonraker has no Klipper (503; -32601 before its first): one of them is restarting | a status read answers what is true of a firmware that is not there (below); a command raises `KlipperGone`, a `MotionError`: Klipper is not running it, or not any more |
| Nothing within `motion.timeout_s`, a closed or missing socket, a reply that is no reply, any other error of Moonraker's | `LinkError` |

With no Klipper `state` reads `startup`, `homed` and `cover_open` read False, `wall_columns` 0, the saved calibration None. The
state machine reads `state` beside each of them.

**The wall is as wide as the machine last counted** (T-0407). `pockets`, `wall` and `layout` are `hardware.drawn_wall(columns)` of the
last `MEASURE_WALL`. Before the first count, and after one that failed, they are the two-column starter's: what every machine has, and
all that the firmware lets the head go to until it has counted (ICD-03 section 1). A travel that is no count of columns is an error.
"""
from __future__ import annotations

import itertools
import json
import re
import socket
import threading
import time
from pathlib import Path

import hardware
import motion
import wall
from twin import KlipperError, MotionError

SOCKET = Path("~/printer_data/comms/moonraker.sock")   # where Moonraker's data folder (install.sh) has it
END = b"\x03"
STOP_RETRY_S = 0.1               # between two tries at an emergency stop that reached no Klipper
# Moonraker's codes for having no Klipper: "Klippy Host not connected" and "Klippy Disconnected", and "Method not found" for every
# `printer.` method until it has first reached a Klipper since Moonraker itself started.
NO_KLIPPER = (503, -32601)
KLIPPER_SAID = 400               # Moonraker's code for an error Klipper answered with


class NamedRefusal(MotionError):
    """A command one of our macros refused by name. Klipper wraps it as it wraps its own errors, but it must not be taken for one:
    the calibration skips a point that is out of reach (`E_BAD_PARAMETER`) and homes after a probe error (T-0407)."""

    def __init__(self, code: str, message: str):
        super().__init__(code, message)
        self.message = message


class KlipperGone(KlipperError):
    """Moonraker answers, but Klipper is not connected to it (it is restarting): the command was not run, or was cut short
    because Klipper ended. The state machine takes it as any refused command: it reads `state`, waits, and homes."""


class Refused(Exception):
    """An error in Moonraker's answer, before it is sorted: its code and message."""

    def __init__(self, code, message: str):
        super().__init__(f"{code}: {message}")
        self.code, self.message = code, message


class _Open:
    """One connection while it lasts, and the thread that reads it."""

    def __init__(self, path: str, limit: float):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            self.sock.settimeout(limit)
            self.sock.connect(path)
            self.sock.settimeout(None)
        except BaseException:
            self.sock.close()
            raise
        self.lock = threading.Lock()                             # over `waiting` and `ended`
        self.sending = threading.Lock()                          # one message at a time on the wire
        self.waiting: dict[int, list] = {}                       # id -> [event, reply or None]
        self.ended: BaseException | None = None
        threading.Thread(target=self._read, name="moonraker", daemon=True).start()

    def _read(self) -> None:
        rest = b""
        why: BaseException = ConnectionResetError("Moonraker closed the connection")
        try:
            while True:
                got = self.sock.recv(65536)
                if not got:
                    break
                *whole, rest = (rest + got).split(END)
                for message in whole:
                    reply = json.loads(message)
                    if not isinstance(reply, dict):
                        raise ValueError(f"not a reply: {message[:80]!r}")
                    with self.lock:                              # one with no id, or nobody's any more, is dropped: a
                        slot = self.waiting.pop(reply.get("id"), None)   # notification, or an answer that came too late
                    if slot:
                        slot[1] = reply
                        slot[0].set()
        except (OSError, ValueError) as err:
            why = err
        self.end(why)

    def end(self, why: BaseException) -> None:
        with self.lock:
            if self.ended is None:
                self.ended = why
            left, self.waiting = self.waiting, {}
        try:
            self.sock.shutdown(socket.SHUT_RDWR)                 # wakes the reader if it was not the one to end it
        except OSError:
            pass
        self.sock.close()
        for slot in left.values():
            slot[0].set()

    def ask(self, number: int, message: bytes, until: float) -> dict:
        slot = [threading.Event(), None]
        with self.lock:
            if self.ended is not None:
                raise self.ended
            self.waiting[number] = slot
        try:
            if not self.sending.acquire(timeout=max(0.0, until - time.monotonic())):
                raise TimeoutError("Moonraker takes no requests")
            try:
                self.sock.sendall(message)                       # a few hundred bytes: the socket's buffer has room
            finally:
                self.sending.release()
            if not slot[0].wait(max(0.0, until - time.monotonic())):
                raise TimeoutError("no answer in time")
        finally:
            with self.lock:
                self.waiting.pop(number, None)
        if slot[1] is None:
            raise ConnectionResetError(str(self.ended))
        return slot[1]


class Connection:
    """Requests to Moonraker from any thread. `ask` returns the result, or raises `Refused` (an error in the answer) or an
    `OSError` or `ValueError` (no answer)."""

    def __init__(self, path):
        self.path = str(Path(path).expanduser())
        self._lock = threading.Lock()
        self._open: _Open | None = None
        self._numbers = itertools.count(1)

    def _connected(self, until: float) -> _Open:
        if not self._lock.acquire(timeout=max(0.0, until - time.monotonic())):
            raise TimeoutError("still connecting")
        try:
            if self._open is None or self._open.ended is not None:
                self._open = _Open(self.path, max(0.01, until - time.monotonic()))
            return self._open
        finally:
            self._lock.release()

    def ask(self, method: str, params: dict | None, limit: float):
        until = time.monotonic() + limit
        number = next(self._numbers)
        message = json.dumps({"jsonrpc": "2.0", "method": method, "params": params or {}, "id": number}).encode() + END
        reply = self._connected(until).ask(number, message, until)
        if "error" in reply:
            error = reply["error"] if isinstance(reply["error"], dict) else {"message": str(reply["error"])}
            raise Refused(error.get("code"), str(error.get("message")))
        if "result" not in reply:
            raise ValueError(f"a reply with no result: {str(reply)[:80]}")
        return reply["result"]

    def close(self) -> None:
        with self._lock:
            if self._open is not None:
                self._open.end(ConnectionAbortedError("closed by the service"))


def _number(value: float) -> str:
    """As the macros read it: never in the form `5e-05`; the firmware stores to 0.001 mm."""
    return f"{value:.4f}"


class MoonrakerMotion:
    """The real `Motion` port, and with `inputs` (ADR-0008 `PiInputs`: `vacuum_ok()`, `tray_seated(pocket)`) all that
    `pickplace.Machine` reads."""

    def __init__(self, path=SOCKET, inputs=None, timeout_s=motion.timeout_s):
        self.moonraker = Connection(path)
        self.timeout_s = timeout_s
        self._drawn = hardware.drawn_wall(wall.COLUMNS_MIN)      # replaced whole by a count: no reader sees half of one
        self._inputs = inputs if hasattr(inputs, "zero") else None      # one that measures the air (`pi_inputs.PiInputs`)
        if inputs is not None:                                   # the Pi's own wires: never through Moonraker, so a command
            self.vacuum_ok, self.tray_seated = inputs.vacuum_ok, inputs.tray_seated   # that runs holds neither back
            if self._inputs is not None:
                self.vacuum_ok = self._vacuum_ok
            if hasattr(inputs, "tray_pulls"):
                self.tray_pulls = inputs.tray_pulls

    def close(self) -> None:
        self.moonraker.close()
        if self._inputs is not None:
            self._inputs.close()

    def _vacuum_ok(self) -> bool:
        if not self._inputs.zeroed:                              # only until this machine's first good measurement of the air
            self._zero()
        return self._inputs.vacuum_ok()

    def _zero(self) -> None:
        """Measure the air, if the firmware says that the pump is off (`_CC.grip`, 0 from the end of `RELEASE` to `GRIP`). With the pump
        on, or no firmware to ask, the last measurement stands."""
        if self._status("last_probe_z", "gcode_macro _CC", "grip") == 0:
            self._inputs.zero()

    # ---- the wall as drawn, at the width last counted ---------------------------------------------

    @property
    def pockets(self) -> dict:
        return self._drawn.pockets

    @property
    def wall(self) -> hardware.Grid:
        return self._drawn.wall

    @property
    def layout(self) -> hardware.Reserved:
        return self._drawn.layout

    # ---- asking ----------------------------------------------------------------------------------

    def _ask(self, name: str, method: str, params: dict | None = None, limit: float | None = None):
        """`name`: the member the service used, which sets the limit and is what a `LinkError` says."""
        try:
            return self.moonraker.ask(method, params, self.timeout_s(name) if limit is None else limit)
        except Refused as err:
            if err.code in NO_KLIPPER:
                raise KlipperGone(err.message) from err
            if err.code == KLIPPER_SAID:
                name_ = motion.error_name(err.message)
                raise (NamedRefusal(name_, err.message) if name_ else KlipperError(err.message)) from err
            raise motion.LinkError(name, err) from err
        except (OSError, ValueError) as err:                     # TimeoutError and ConnectionError are OSErrors
            raise motion.LinkError(name, err) from err

    def _run(self, name: str, line: str) -> None:
        self._ask(name, "printer.gcode.script", {"script": line})

    def _status(self, name: str, thing: str, field: str):
        """One field of one of Klipper's status objects; None if it has none now (`null`: Klipper is not `ready`), or if
        there is no Klipper."""
        try:
            status = self._ask(name, "printer.objects.query", {"objects": {thing: [field]}})["status"]
            return (status.get(thing) or {}).get(field)
        except KlipperGone:
            return None
        except (KeyError, TypeError, AttributeError) as err:
            raise motion.LinkError(name, err) from err

    # ---- ICD-03 section 1: the commands. Each returns when the firmware has finished it -----------

    def home(self) -> None:
        self._run("home", "HOME")

    def park(self) -> None:
        self._run("park", "PARK")

    def goto_pocket(self, pocket_id: int) -> None:
        self._run("goto_pocket", f"GOTO_POCKET POCKET={pocket_id}")

    def goto_station(self) -> None:
        self._run("goto_station", "GOTO_STATION")

    def touch(self, samples: int = 1, expect: float | None = None) -> None:
        self._run("touch", f"TOUCH SAMPLES={samples}" + ("" if expect is None else f" EXPECT={_number(expect)}"))

    def grip(self) -> None:
        if self._inputs is not None:                             # a sensor that cannot be read now could not tell a held card after
            try:
                self._zero()                               # either, so nothing is gripped
            except MotionError:
                raise
            except Exception as err:  # noqa: BLE001
                raise motion.SensorError("vacuum_ok", err) from err
        self._run("grip", "GRIP")

    def release(self) -> None:
        self._run("release", "RELEASE")

    def lift(self) -> None:
        self._run("lift", "LIFT")

    def lights(self, on: bool) -> None:
        self._run("lights", f"LIGHTS ON={int(bool(on))}")

    def set_pocket_offset(self, pocket_id: int, dx: float, dy: float) -> None:
        self._run("set_pocket_offset", f"SET_POCKET_OFFSET POCKET={pocket_id} DX={_number(dx)} DY={_number(dy)}")

    def set_level_offset(self, level: int, dz: float) -> None:
        self._run("set_level_offset", f"SET_LEVEL_OFFSET LEVEL={level} DZ={_number(dz)}")

    def tray_release(self, pocket_id: int) -> None:
        self._run("tray_release", f"TRAY_RELEASE POCKET={pocket_id}")

    def cal_touch(self, pocket_id: int, dx: float, dy: float) -> float:
        """Returns the trip height, as the calibration reads it."""
        self._run("cal_touch", f"CAL_TOUCH POCKET={pocket_id} DX={_number(dx)} DY={_number(dy)}")
        return self._measured("cal_touch", "touch_z")

    def measure_wall(self) -> float:
        """Returns the travel to the striker, mm, and lays the wall out at the width it means (`wall.columns_from_travel`). A travel
        that means none is a `MotionError` in plain words, as the firmware's own `E_WALL_COUNT` is."""
        self._drawn = hardware.drawn_wall(wall.COLUMNS_MIN)      # the firmware forgets its count too when it begins one
        self._run("measure_wall", "MEASURE_WALL")
        travel = self._measured("measure_wall", "wall_travel")
        try:
            columns = wall.columns_from_travel(travel)
        except wall.WallError as err:
            raise MotionError(None, str(err)) from err
        self._drawn = hardware.drawn_wall(columns)
        return travel

    def _measured(self, name: str, variable: str) -> float:
        """What a command has just measured, from the macros' own variables."""
        value = self._status("last_probe_z", "gcode_macro _CC", variable)
        if value is None:
            raise KlipperGone(f"{name}: the firmware stopped before its reading was taken")
        return float(value)

    # ---- ICD-03 section 2: the status reads, from any thread --------------------------------------

    @property
    def homed(self) -> bool:
        axes = self._status("homed", "toolhead", "homed_axes")
        return axes is not None and set("xyz") <= set(axes)

    @property
    def last_probe_z(self) -> float:
        return self._measured("last_probe_z", "touch_z")

    @property
    def wall_columns(self) -> int:
        return int(self._status("wall_columns", "gcode_macro _CC", "wall_columns") or 0)

    @property
    def cover_open(self) -> bool:
        return self._status("cover_open", "gcode_button cover_loop", "state") == "PRESSED"

    @property
    def state(self) -> str:
        return self._info("state")["state"]

    @property
    def shutdown_message(self) -> str:
        return self._info("shutdown_message").get("state_message") or ""

    def _info(self, name: str) -> dict:
        try:
            info = self._ask(name, "printer.info")
        except KlipperGone:                                      # between one Klipper and the next
            return {"state": motion.STARTUP}
        if not isinstance(info, dict) or info.get("state") not in motion.FIRMWARE_STATES:
            raise motion.LinkError(name, ValueError(f"printer.info answered {str(info)[:80]}"))
        return info

    @property
    def offsets(self) -> dict[int, tuple[float, float]] | None:
        saved = self._saved("offsets", r"p(\d+)_d[xy]")
        return None if saved is None else {n: (saved["values"].get(f"p{n}_dx", 0.0), saved["values"].get(f"p{n}_dy", 0.0))
                                           for n in saved["ids"]}

    @property
    def level_dz(self) -> dict[int, float] | None:
        saved = self._saved("level_dz", r"l(\d+)_dz")
        return None if saved is None else {n: saved["values"][f"l{n}_dz"] for n in saved["ids"]}

    @property
    def track_slips(self) -> int | None:
        """How often `HOME` has found that the track motor lost steps; None: not known (ICD-03 section 2; T-0390)."""
        values = self._status("track_slips", "save_variables", "variables")
        return None if values is None else int(values.get("track_slips", 0))

    def _saved(self, name: str, pattern: str) -> dict | None:
        values = self._status(name, "save_variables", "variables")
        if values is None:
            return None
        ids = {int(m[1]) for m in (re.fullmatch(pattern, key) for key in values) if m}
        return {"values": {key: float(v) for key, v in values.items() if re.fullmatch(pattern, key)}, "ids": sorted(ids)}

    # ---- ICD-03 section 3 (c): Moonraker's endpoints ----------------------------------------------

    def firmware_restart(self) -> None:
        self._restart("firmware_restart")

    def restart(self) -> None:
        self._restart("restart")

    def _restart(self, name: str) -> None:
        try:
            self._ask(name, f"printer.{name}")
        except KlipperGone:                                      # it is restarting already: `state` reads `startup`
            pass

    def emergency_stop(self) -> None:
        """From any thread. While there is no Klipper to take it (a restart under way, or Moonraker itself just back and not yet
        connected to a Klipper that may be moving), it is sent again until one does, for the time a stop may take; then it
        is a `LinkError`: whether anything was stopped is not known. A stop that got no answer in its time is not repeated;
        one whose connection was lost is, which does no harm to a machine already stopped."""
        until = time.monotonic() + self.timeout_s("emergency_stop")
        while True:
            left = max(0.01, until - time.monotonic())
            try:
                self._ask("emergency_stop", "printer.emergency_stop", limit=left)
                return
            except MotionError as err:
                unsent = isinstance(err, KlipperGone) or isinstance(getattr(err, "cause", None), (ConnectionError, FileNotFoundError))
                if not unsent or time.monotonic() + STOP_RETRY_S >= until:
                    raise err if isinstance(err, motion.LinkError) else motion.LinkError("emergency_stop", err)
            time.sleep(STOP_RETRY_S)
