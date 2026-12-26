#!/usr/bin/env python3
"""HOME's look for a stalled track motor, and the idle timeout, on the real Klipper with a board that steps (T-0369).

    python3 simulation/klipper/live_track.py WORK      WORK: run.sh's folder (Klipper checked out, its Python, a build)

test_macros.py checks the same rules on our own model. This runs machine.cfg on Klipper itself, in real time, on the
simulated board of T-0353 (`software/service/moonraker_live/`, used as it is, without Moonraker): its switches answer from
where the steps have taken the cart, so taking 64 microsteps away from the cart is what a stalled motor does.

One thing differs from the machine: this controller has no TMC driver, and without one Klipper keeps no step count for the
bare `[endstop_phase]` in machine.cfg. `[endstop_phase stepper_x]`, added here, makes it keep the same number. That the
bare one is enough with the real board's drivers is release/firmware/build.sh's check. No hardware: how a real motor stalls
is not shown here. About three minutes.
The last scene (T-0466) is the lift's: how far Klipper drives it when its home switch never trips.
"""
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIVE = ROOT / "software" / "service" / "moonraker_live"
sys.path.insert(0, str(LIVE))
from rig import Rig, until  # noqa: E402

POLE_PAIR = 64                     # microsteps: 4 full steps, what a stalled stepper loses or a multiple [derived]


class Klipper:
    """Klipper's own socket: one request at a time."""
    def __init__(self, rig):
        self.rig = rig

    def ask(self, method, seconds=90, **params):
        with socket.socket(socket.AF_UNIX) as s:
            s.settimeout(seconds)
            s.connect(str(self.rig.klippy))
            s.sendall(json.dumps({"id": 1, "method": method, "params": params}).encode() + b"\x03")
            got = b""
            while b"\x03" not in got:
                more = s.recv(65536)
                if not more:
                    raise ConnectionError(method)
                got += more
        return json.loads(got.split(b"\x03")[0])

    def refusal(self, line):
        """Klipper's error for one command, or None."""
        t0 = time.monotonic()
        said = self.ask("gcode/script", script=line).get("error", {}).get("message")
        print(f"    {line}: {'ok' if said is None else said.splitlines()[0]} ({time.monotonic() - t0:.1f} s)", flush=True)
        return said

    def run(self, *lines):
        for line in lines:
            said = self.refusal(line)
            assert said is None, (line, said)

    def status(self, thing):
        return self.ask("objects/query", objects={thing: None})["result"]["status"][thing]

    @property
    def slips(self):
        return self.status("save_variables")["variables"].get("track_slips", 0)

    @property
    def homed(self):
        return self.status("toolhead")["homed_axes"]

    def ready(self):
        return until(lambda: self.rig.klippy.exists() and self.rig.klipper_says().get("state") == "ready", 60)

    def idle(self):
        """The idle timeout, after 2 s instead of 600: Klipper runs machine.cfg's own [idle_timeout] gcode."""
        self.run("SET_IDLE_TIMEOUT TIMEOUT=2")
        assert until(lambda: self.homed == "", 60, 0.2), "the motors never let go"
        self.run("SET_IDLE_TIMEOUT TIMEOUT=600")


def main(work):
    os.environ.update(KLIPPER=str(work / "klipper"), KLIPPER_PY=str(work / "venv/bin/python"))
    with tempfile.TemporaryDirectory(prefix="track.") as tmp:       # short: a Unix socket's path may have 107 characters
        tmp = Path(tmp)
        subprocess.run([str(LIVE / "build_board.sh"), str(work / "klipper"), str(tmp / "board")], check=True)
        os.environ["BOARD_ELF"] = str(tmp / "board/out/klipper.elf")
        rig = Rig(tmp / "rig")
        cfg = rig.folder / "config" / "printer.cfg"
        cfg.write_text(cfg.read_text() + "[endstop_phase stepper_x]\n")
        k = Klipper(rig)
        try:
            rig.board_on(), rig.cable_in(), rig.klipper_on()
            assert k.ready(), "Klipper did not start"
            check(rig, k)
        except BaseException:
            if rig.log.exists():
                print("".join(ln for ln in rig.log.read_text(errors="replace").splitlines(True) if not ln.startswith("Stats"))[-6000:])
            raise
        finally:
            rig.close()
    print("ok: a stall of the track motor is counted by the next HOME or by the idle timeout, and nothing else is; a lift with nothing over its switch ends HOME")


def check(rig, k):
    print("ordinary work: nothing is counted")
    k.run("HOME", "HOME", "GOTO_POCKET POCKET=21", "PARK", "HOME")
    assert k.slips == 0
    first = k.status("endstop_phase")["last_home"]["stepper_x"]["mcu_position"]
    rig.board.pos[0] += 5                                           # the switch tripping 0.1 mm elsewhere
    k.run("HOME")
    assert k.slips == 0 and abs(k.status("endstop_phase")["last_home"]["stepper_x"]["mcu_position"] - first) in range(3, 8)

    print("a stall that loses one pole pair, 1.25 mm, over a pocket: the next HOME counts it, once")
    k.run("GOTO_POCKET POCKET=21")
    rig.board.pos[0] -= POLE_PAIR
    k.run("PARK", "HOME")
    assert k.slips == 1
    k.run("HOME")
    assert k.slips == 1

    print("a stall nobody asks about: the idle timeout looks before the motors let go; a cart pushed after that is no stall")
    k.run("GOTO_POCKET POCKET=21")
    rig.board.pos[0] += POLE_PAIR
    k.idle()
    assert k.slips == 2 and abs(rig.mm[0]) < 0.2 and rig.mm[2] == -1.0, (k.slips, rig.mm)
    rig.board.pos[0] += 10 * POLE_PAIR
    k.run("HOME")
    assert k.slips == 2

    print("a column change longer than the timeout: no error from the timeout itself, then HOME and a count are asked for")
    k.run("MEASURE_WALL", "PARK")
    rig.board.cover_open = 1
    assert until(lambda: k.status("gcode_button cover_loop")["state"] == "PRESSED", 5)
    k.idle()
    rig.stand(z=-143.0)                                             # the lift sank to the bottom of the empty well
    assert "E_COVER_OPEN" in k.refusal("HOME")
    rig.board.cover_open = 0
    assert until(lambda: k.status("gcode_button cover_loop")["state"] == "RELEASED", 5)
    assert "E_NOT_HOMED" in k.refusal("MEASURE_WALL")
    k.run("HOME", "MEASURE_WALL")
    assert k.status("gcode_macro _CC")["wall_columns"] == 3 and k.slips == 2
    assert "idle timeout gcode execution" not in rig.log.read_text(errors="replace")

    print("a cart still jammed when HOME looks for the X switch: counted by the next HOME that ends")
    rig.stand(x=5000.0)                                             # further than the whole search: the switch never trips
    assert "No trigger on stepper_x" in k.refusal("HOME") and k.homed == ""
    rig.stand(x=60.0)
    k.run("HOME")
    assert k.slips == 3

    print("a restart: the number is kept and nothing is added")
    k.ask("gcode/firmware_restart")
    assert until(lambda: rig.klipper_says().get("state") != "ready", 10) and k.ready(), "Klipper did not come back"
    rig.stand(x=100.0)
    k.run("HOME")
    assert k.slips == 3

    print("the cart half out of the tower on the bottom level, nothing over the lift's switch (ADR-0020 Amendment 1, T-0466)")
    k.run("PARK")
    k.idle()                                                        # the motors off, as after a power cut
    rig.stand(x=40.0, z=-250.0)                                     # so far down that the whole search never meets the switch
    t0 = time.monotonic()
    assert "No trigger on stepper_z after full movement" in k.refusal("HOME") and k.homed == ""
    took, drove = time.monotonic() - t0, rig.mm[2] + 250.0
    print(f"    the lift was driven {drove:.2f} mm up before Klipper gave up, {took:.1f} s")
    assert abs(drove - 216.45) < 0.05 and took > 21.6, "1.5 times the lift's range at 10 mm/s: correct ADR-0020 Amendment 1, item 3"
    assert abs(rig.mm[0] - 40.0) < 0.05, "the cart moved"
    rig.stand(x=0.0, z=-99.1)                                       # the bin above held the lift; a person slides the cart into the well
    k.run("HOME")
    assert k.homed == "xyz" and abs(rig.mm[0]) < 0.2 and rig.mm[2] == -1.0


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
