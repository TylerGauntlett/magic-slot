#!/usr/bin/env python3
"""Run check-motors.py against a stand-in Moonraker and a person who answers it (T-0448).

    python3 release/firmware/test-check-motors.py

The stand-in answers the four requests the script makes and keeps a small machine: which switches are pressed, which way each
motor turns. It is evidence about the script's logic. That Moonraker and Klipper answer so, that CHECK_MOTOR runs and that a
reversed direction is loaded is test-install.sh's (section 4c), on the installed ones. Standard library only.
"""
import builtins
import contextlib
import importlib.util
import io
import json
import re
import sys
import tempfile
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("check_motors", HERE / "check-motors.py")
cm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cm)


class Stand:
    """The machine behind the stand-in. `hand`: what the person does each time the switches are read, a list of sets of names."""

    def __init__(self):
        self.down, self.hand, self.scripts = set(), [], []
        self.state, self.cover, self.config = "ready", "RELEASED", None
        self.words, self.after, self.resets = "why", "ready", 0        # `after`: what a new start of Klipper ends in
        self.pins = {a: a.upper() + "_DIR" for a in "xyz"}

    def answer(self, path, data):
        path = urllib.parse.unquote(path)
        if path == "/printer/info":
            return {"state": self.state, "state_message": self.words}
        if path == "/printer/query_endstops/status":
            if self.hand:
                self.down = self.hand.pop(0)
            return {k: "TRIGGERED" if n in self.down else "open" for n, k in (("track", "stepper_x"), ("reach", "stepper_y"), ("lift", "stepper_z"))}
        if path == "/printer/objects/query?gcode_button wall_end":
            return {"status": {"gcode_button wall_end": {"state": "PRESSED" if "wall end" in self.down else "RELEASED"}}}
        if path == "/printer/objects/query?gcode_button cover_loop":
            return {"status": {"gcode_button cover_loop": {"state": self.cover}}}
        if path == "/printer/objects/query?configfile":
            return {"status": {"configfile": {"settings": {"stepper_" + a: {"dir_pin": p} for a, p in self.pins.items()}}}}
        if path == "/printer/gcode/script":
            self.scripts.append(data["script"][0])
            return "ok"
        if path == "/printer/firmware_restart":          # Klipper reads the files again; the last one named wins
            self.resets += 1
            if self.state != "ready":
                self.state = "ready"
            for f in sorted(self.config.glob("card-catalog-direction-*.cfg")):
                m = re.search(r"^\[stepper_(.)\]\ndir_pin: (\S+)$", f.read_text(), re.M)
                self.pins[m[1]] = m[2]
            return "ok"
        raise AssertionError(path)


class Handler(BaseHTTPRequestHandler):
    def do(self):
        data = urllib.parse.parse_qs(self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode())
        body = json.dumps({"result": self.server.stand.answer(self.path, data)}).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    do_GET = do_POST = do

    def log_message(self, *args):
        pass


server = HTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
cm.API = f"http://127.0.0.1:{server.server_port}"
cm.POLL_S = 0
cm.time.sleep = lambda s: None
cm.os.geteuid = lambda: 1000                             # CI's container runs this as root


class World:
    def __init__(self, folder):
        self.stand = server.stand = Stand()
        root = Path(folder)
        self.stand.config = cm.CONFIG = root / "config"
        cm.CONFIG.mkdir()
        cm.DATA = root / "card-catalog"
        cm.DATA.mkdir()
        cm.PASSED, cm.CHECKED, cm.UNIT = cm.DATA / "motors-check", cm.DATA / "motors-checked", root / "unit"
        self.unit_runs, self.systemctl = False, []
        cm.running = lambda: self.unit_runs
        cm.service = self.service
        cm.WAIT_S, cm.START_S = 180, 0.3

    def service(self, *words, unit="card-catalog"):
        if unit == "klipper":
            self.systemctl.append("klipper " + words[0])
            self.stand.state = self.stand.after
            return True
        self.systemctl.append(words[0])
        self.unit_runs = {"start": True, "stop": False}.get(words[0], self.unit_runs)
        return True

    def run(self, part, *answers):
        answers = list(answers)

        def typed(prompt=""):
            print(prompt)
            if not answers:
                raise EOFError
            return answers.pop(0)
        builtins.input, real, out = typed, builtins.input, io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                rc = cm.main([part])
        finally:
            builtins.input = real
        assert not answers, f"not asked for: {answers}"
        return rc, out.getvalue()

    def passed(self):
        return {p.name for p in cm.PASSED.glob("*")} if cm.PASSED.exists() else set()


# What the person does at each reading, in the order the script asks: rest, press, let go, for each switch.
GOOD = [s for name in ("track", "reach", "wall end", "lift") for s in (set(), set(), {name}, {name}, set())]


def test_all_five_in_order_start_the_service(w):
    cm.UNIT.touch()
    rc, out = w.run("start")
    assert rc == 1 and "switches, track, reach, lift" in out and not cm.CHECKED.exists(), out
    rc, out = w.run("track")
    assert rc == 1 and "switches come first" in out and w.stand.scripts == [], out
    w.stand.hand = list(GOOD)
    rc, out = w.run("switches")
    assert rc == 0 and out.count("-> PRESSED") == out.count("-> LET GO") == 4 and w.passed() == {"switches"}, out
    assert w.stand.scripts == ["M84"]
    assert w.run("track", "", "1")[0] == 0
    assert w.run("reach", "", "5", "", "x", "1")[0] == 0           # not sure: once more; a slip of the finger: asked again
    w.stand.hand = [set(), set(), {"track"}]
    w.stand.down = set()
    assert w.run("lift", "", "1")[0] == 0
    assert w.stand.scripts[1:] == ["CHECK_MOTOR AXIS=" + a for a in "XYYZ"], w.stand.scripts
    assert not cm.CHECKED.exists() and w.systemctl == []           # nothing starts before the last step
    w.stand.cover = "PRESSED"
    rc, out = w.run("start")
    assert rc == 1 and "A cover is open" in out and not cm.CHECKED.exists(), out
    w.stand.cover = "RELEASED"
    assert w.run("start")[0] == 1 and not cm.CHECKED.exists()      # Enter not pressed
    rc, out = w.run("start", "")
    assert rc == 0 and cm.CHECKED.exists() and w.unit_runs, out
    w.stand.hand, w.stand.down = [], set()
    rc, out = w.run("track", "", "3")                              # a part done again: not checked from its first line on
    assert rc == 1 and not cm.CHECKED.exists() and not w.unit_runs and w.passed() == {"switches", "reach", "lift"}, out
    assert "XM" in out and "24 V" in out


def test_a_motor_that_turns_the_wrong_way_is_turned_round_and_must_be_seen_again(w):
    cm.PASSED.mkdir()
    (cm.PASSED / "switches").touch()
    rc, out = w.run("track", "", "2")
    path = cm.CONFIG / "card-catalog-direction-x.cfg"
    assert rc == 1 and str(path) in out and w.stand.pins["x"] == "!X_DIR" and w.passed() == {"switches"}, out
    assert [p.name for p in cm.CONFIG.iterdir()] == [path.name]
    assert w.run("track", "", "1")[0] == 0 and w.passed() == {"switches", "track"}
    w.run("track", "", "2")                                        # and back
    assert w.stand.pins == {"x": "X_DIR", "y": "Y_DIR", "z": "Z_DIR"}


def test_the_axis_must_be_off_its_switch_and_the_lift_in_the_tower(w):
    cm.PASSED.mkdir()
    (cm.PASSED / "switches").touch()
    w.stand.down = {"reach"}
    rc, out = w.run("reach")
    assert rc == 1 and "stands at its home switch" in out, out
    w.stand.down, cm.WAIT_S = set(), 0
    rc, out = w.run("lift")
    assert rc == 1 and "only inside the lift tower" in out and w.stand.scripts == [], out


def test_a_dead_switch_a_broken_wire_and_two_swapped_plugs_are_told_apart(w):
    cm.WAIT_S = 0
    rc, out = w.run("switches")
    assert rc == 1 and "X-STOP" in out and cm.PLUG_BACK in out and "broken" not in out and "swapped" not in out, out
    w.stand.down = {"track"}
    rc, out = w.run("switches")
    assert rc == 1 and "reads pressed all the time" in out, out
    assert w.passed() == set()
    seen = set()
    cm.WAIT_S, w.stand.hand = 0.05, [set(), {"reach"}]             # the person presses the track's, the reach's answers
    with contextlib.redirect_stdout(io.StringIO()):
        assert not cm.wait_for("track", True, seen)
    assert seen == {"reach"} and "swapped" in cm.no_change("track", seen)


def test_a_firmware_that_is_not_there_or_not_ready(w):
    cm.CHECKED.touch()
    w.stand.state = w.stand.after = "error"                        # the 24 V plug is still out
    rc, out = w.run("switches")
    assert rc == 1 and "step 4.2" in out and "24 V plug is in" in out and not cm.CHECKED.exists(), out
    assert w.systemctl == ["klipper restart"] and w.stand.scripts == [], w.systemctl
    api, cm.API = cm.API, "http://127.0.0.1:9"
    try:
        rc, out = w.run("track")
    finally:
        cm.API = api
    assert rc == 1 and "does not answer" in out and w.stand.scripts == [], out


def test_after_the_24_v_plug_was_out_it_starts_the_firmware_again_and_goes_on(w):
    cm.PASSED.mkdir()
    (cm.PASSED / "switches").touch()
    rc, out = w.run("track", "", "3")
    assert rc == 1 and cm.PLUG_BACK in out and w.systemctl == [], out
    w.stand.state, w.stand.words = "shutdown", "Lost communication with MCU 'mcu'\nOnce the underlying issue is corrected, use the\n\"FIRMWARE_RESTART\" command"
    rc, out = w.run("track", "", "1")
    assert rc == 0 and w.systemctl == ["klipper restart"] and w.stand.resets == 0, out
    assert out.index("Lost communication") < out.index("The firmware runs.") < out.index("Hands out") and "FIRMWARE_RESTART" not in out, out
    assert w.run("reach", "", "1")[0] == 0 and w.systemctl == ["klipper restart"]      # it runs: left alone


def test_a_board_that_kept_its_power_and_shut_down_is_reset_once(w):
    cm.PASSED.mkdir()
    (cm.PASSED / "switches").touch()
    w.stand.state, w.stand.after, w.stand.words = "shutdown", "error", "mcu: Can not update MCU 'mcu' config as it is shutdown"
    rc, out = w.run("track", "", "1")
    assert rc == 0 and w.stand.resets == 1 and w.systemctl == ["klipper restart"], out


def test_a_firmware_that_is_starting_is_waited_for_and_not_started_again(w):
    cm.PASSED.mkdir()
    (cm.PASSED / "switches").touch()
    w.stand.state = "startup"
    rc, out = w.run("track")
    assert rc == 1 and "is starting" in out and "does not come back" in out and w.systemctl == [], out
    threading.Timer(0.1, lambda: setattr(w.stand, "state", "ready")).start()
    rc, out = w.run("track", "", "1")
    assert rc == 0 and w.systemctl == [], out


def test_start_leaves_the_firmware_alone_on_a_machine_whose_service_may_run(w):
    cm.CHECKED.touch()
    w.stand.state = "shutdown"
    rc, out = w.run("start")
    assert rc == 1 and "step 4.2" in out and w.systemctl == [] and cm.CHECKED.exists(), out


def test_the_towers_lid_is_named_before_anything_is_asked_for(w):
    w.stand.hand = list(GOOD)
    out = w.run("switches")[1]
    assert out.index(cm.BEFORE["switches"]) < out.index("The track's home switch") and out.index("with the tower's lid on") < out.index("take the lid off."), out
    assert "lid" not in w.run("start")[1]                          # parts are missing: nothing to close yet
    w.stand.down = {"track"}
    for part in ("track", "reach", "lift"):
        out = w.run(part, *([] if part == "track" else ["", "1"]))[1]
        assert cm.BEFORE[part] in out, out
    (cm.PASSED / "track").touch()
    assert cm.BEFORE["start"] in w.run("start", "")[1]


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            with tempfile.TemporaryDirectory() as folder:
                fn(World(folder))
            print("ok:", name)
    sys.exit(0)
