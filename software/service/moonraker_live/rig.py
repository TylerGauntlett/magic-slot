"""The real Moonraker and the real Klipper on one simulated board, started and broken by a test (T-0353).

    client -- Moonraker's socket --> Moonraker --> Klipper -- a cable that can be pulled --> board (board_gpio.c)

The board is Klipper's own "Linux process" controller, which steps in real time, with the machine's switches answering from
where the steps have taken it (`Board`). Where things are comes from the environment (`run.sh` sets it): KLIPPER and MOONRAKER
(their folders), KLIPPER_PY and MOONRAKER_PY (their Python), MOONRAKER_CONF (the installed file, or none).
"""
from __future__ import annotations

import ctypes
import json
import mmap
import os
import pty
import re
import select
import signal
import socket
import subprocess
import sys
import threading
import time
import tty
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CONFIG = ROOT / "simulation" / "klipper" / "config"
PER_MM = (3200 / 62.61, 3200 / 32, 3200 / 8)     # steps a mm: machine.cfg's rotation_distance and microsteps, X, Y, Z
PUMP, VALVE, LIGHTS = 14, 15, 17                 # mcu-linux.cfg
FLOOR_MM = {0: -142.3, 1: -42.3}                 # ICD-03 section 5: where the empty cup trips on an empty floor, by level


class State(ctypes.Structure):
    _fields_ = [("pos", ctypes.c_int32 * 3), ("steps", ctypes.c_int32), ("floor", ctypes.c_int32), ("striker", ctypes.c_int32),
                ("cover_open", ctypes.c_int32), ("boots", ctypes.c_int32), ("out", ctypes.c_uint8 * 32), ("stop", ctypes.c_int32),
                ("slips", ctypes.c_int32), ("driver", ctypes.c_uint32 * 2 * 4)]


def until(what, seconds: float, every: float = 0.05):
    """What `what()` gives once it is true, or its last answer after `seconds`."""
    end = time.monotonic() + seconds
    while True:
        got = what()
        if got or time.monotonic() > end:
            return got
        time.sleep(every)


class Rig:
    def __init__(self, folder: Path, port: int = 7126, config: str | None = None):       # 7125 is an installed Moonraker's own
        """`config`: Klipper's configuration beside the board's port and the saved variables; None: the machine's, without motor drivers."""
        self.folder = Path(folder)
        for part in ("comms", "config", "logs"):
            (self.folder / part).mkdir(parents=True, exist_ok=True)
        self.api, self.klippy = self.folder / "comms" / "moonraker.sock", self.folder / "comms" / "klippy.sock"
        self.port, self.mcu = self.folder / "board", self.folder / "mcu"
        self.log = self.folder / "logs" / "klippy.log"
        self.variables = self.folder / "config" / "card-catalog-variables.cfg"
        # `command` is what Klipper chooses for this board and for the real one (USB, no baud rate) once it has read who they are.
        # Before that it would pull the port's DTR line, which a real USB port has and this pseudo-terminal has not.
        (self.folder / "config" / "printer.cfg").write_text(
            (config or f"[include {CONFIG}/mcu-linux.cfg]\n[include {CONFIG}/machine.cfg]\n") +
            f"[mcu]\nserial: {self.port}\nrestart_method: command\n[save_variables]\nfilename: {self.variables}\n")
        installed = os.environ.get("MOONRAKER_CONF")
        text = Path(installed).read_text() if installed else "[server]\nhost: 127.0.0.1\nport: 7125\nklippy_uds_address: x\n"
        text = re.sub(r"(?m)^port:.*", f"port: {port}", re.sub(r"(?m)^klippy_uds_address:.*", f"klippy_uds_address: {self.klippy}", text))
        (self.folder / "config" / "moonraker.conf").write_text(text)
        state = self.folder / "board.state"
        state.write_bytes(bytes(ctypes.sizeof(State)))
        self._file = open(state, "r+b")
        self.board = State.from_buffer(mmap.mmap(self._file.fileno(), ctypes.sizeof(State)))
        self.stand(x=60.0, y=40.0, z=-20.0)
        self.board.floor, self.board.striker = round(FLOOR_MM[1] * PER_MM[2]), round(654.0 * PER_MM[0])   # three columns
        self.procs: dict[str, subprocess.Popen] = {}
        self._plugged, self._closing = threading.Event(), False
        self._cable = threading.Thread(target=self._keep_cable, daemon=True)
        self._cable.start()

    # ---- the machine under the board ---------------------------------------------------------------
    def stand(self, **mm) -> None:
        """Put the machine somewhere by hand: x, y, z in mm from the home switches."""
        for axis, at in mm.items():
            self.board.pos["xyz".index(axis)] = round(at * PER_MM["xyz".index(axis)])

    @property
    def mm(self) -> tuple[float, float, float]:
        return tuple(round(self.board.pos[i] / PER_MM[i], 2) for i in range(3))

    def moving(self, over: float = 0.2) -> int:
        """Steps made in the next `over` seconds."""
        before = self.board.steps
        time.sleep(over)
        return self.board.steps - before

    # ---- processes ----------------------------------------------------------------------------------
    def start(self, name: str, *command, **env) -> None:
        self.stop(name)
        out = open(self.folder / "logs" / f"{name}.out", "ab")
        self.procs[name] = subprocess.Popen([str(c) for c in command], stdout=out, stderr=subprocess.STDOUT,
                                            env={**os.environ, **env}, start_new_session=True)
        out.close()

    def stop(self, name: str, how=signal.SIGKILL) -> None:
        p = self.procs.pop(name, None)
        if p is not None and p.poll() is None:
            p.send_signal(signal.SIGCONT)
            p.send_signal(how)
            p.wait(20)

    def freeze(self, name: str) -> None:
        self.procs[name].send_signal(signal.SIGSTOP)

    def thaw(self, name: str) -> None:
        self.procs[name].send_signal(signal.SIGCONT)

    def board_on(self) -> None:
        self.start("mcu", os.environ["BOARD_ELF"], "-I", self.mcu, BOARD_STATE=str(self.folder / "board.state"))
        assert until(self.mcu.exists, 5), "the board did not start"

    def board_off(self) -> None:
        self.stop("mcu")
        self.mcu.unlink(missing_ok=True)

    def cable_in(self) -> None:
        self._plugged.set()
        assert until(self.port.exists, 5), "no cable"

    def cable_out(self) -> None:
        self._plugged.clear()
        assert until(lambda: "cable" not in self.procs, 5)
        self.port.unlink(missing_ok=True)

    def _keep_cable(self) -> None:
        """The cable while it is in: joined again when the board resets, as USB does."""
        while not self._closing:
            self._plugged.wait()
            if self._closing:
                return
            self.start("cable", sys.executable, HERE / "rig.py", self.port, self.mcu)
            p = self.procs["cable"]
            while self._plugged.is_set() and p.poll() is None:
                time.sleep(0.05)
            self.stop("cable")
            time.sleep(0.1)

    def klipper_on(self) -> None:
        k = os.environ["KLIPPER"]
        self.start("klipper", os.environ["KLIPPER_PY"], f"{k}/klippy/klippy.py", self.folder / "config" / "printer.cfg",
                   "-I", self.folder / "comms" / "klippy.serial", "-l", self.log, "-a", self.klippy)

    def moonraker_on(self) -> None:
        self.start("moonraker", os.environ["MOONRAKER_PY"], f"{os.environ['MOONRAKER']}/moonraker/moonraker.py", "-d", self.folder)

    def up(self) -> "Rig":
        self.board_on()
        self.cable_in()
        self.klipper_on()
        self.moonraker_on()
        return self

    def close(self) -> None:
        self._closing = True
        self._plugged.clear()
        for name in ("moonraker", "klipper", "cable", "mcu"):
            self.stop(name)
        self._plugged.set()

    # ---- another pair of eyes: Klipper's own socket, past Moonraker and the client ---------------------
    def klipper_says(self) -> dict:
        s = socket.socket(socket.AF_UNIX)
        s.settimeout(5)
        try:
            s.connect(str(self.klippy))
            s.sendall(json.dumps({"id": 1, "method": "info"}).encode() + b"\x03")
            got = b""
            while b"\x03" not in got:
                more = s.recv(65536)
                if not more:
                    return {}
                got += more
            return json.loads(got.split(b"\x03")[0]).get("result", {})
        except OSError:
            return {}
        finally:
            s.close()


def cable(port: str, mcu: str) -> None:
    """A serial port at `port` whose bytes go to the board's and back, until either end goes."""
    here, there = pty.openpty()
    tty.setraw(here)
    tty.setraw(there)
    board = os.open(mcu, os.O_RDWR | os.O_NOCTTY)
    tty.setraw(board)
    if os.path.lexists(port):
        os.unlink(port)
    os.symlink(os.ttyname(there), port)
    while True:
        for fd in select.select([here, board], [], [])[0]:
            data = os.read(fd, 4096)
            if not data:
                return
            os.write(board if fd == here else here, data)


if __name__ == "__main__":
    try:
        cable(sys.argv[1], sys.argv[2])
    except OSError as err:
        print("cable:", err)
