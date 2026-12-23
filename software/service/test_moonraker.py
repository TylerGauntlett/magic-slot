"""The motion client (`moonraker.py`, T-0353) against a stand-in for Moonraker's socket: what it sends, what it makes of every kind
of answer, and that one thread's wait holds up no other. The real Moonraker and Klipper answer it in `moonraker_live/live.py`
(workflow `service-moonraker`)."""
from __future__ import annotations

import inspect
import json
import socket
import threading
import time

import pytest

import api
import catalog_file
import hardware
import motion
import moonraker
import serve
from pickplace import Machine
from twin import KlipperError, MotionError, Twin


class Stand:
    """A socket that answers with `reply(method, params)`: a result, a `Refuse`, or None for silence."""
    def __init__(self, path, reply=lambda method, params: "ok"):
        self.path, self.reply, self.asked, self.opened, self.conns = str(path), reply, [], 0, []
        self.server = socket.socket(socket.AF_UNIX)
        self.server.bind(self.path)
        self.server.listen()
        threading.Thread(target=self._accept, daemon=True).start()

    def _accept(self):
        while True:
            try:
                conn, _ = self.server.accept()
            except OSError:
                return
            self.opened += 1
            self.conns.append(conn)
            threading.Thread(target=self._serve, args=(conn,), daemon=True).start()

    def _serve(self, conn):
        rest = b""
        while True:
            try:
                got = conn.recv(65536)
            except OSError:
                return
            if not got:
                return
            *whole, rest = (rest + got).split(b"\x03")
            for message in whole:
                threading.Thread(target=self._answer, args=(conn, json.loads(message)), daemon=True).start()

    def _answer(self, conn, m):
        self.asked.append((m["method"], m["params"]))
        got = self.reply(m["method"], m["params"])
        if got is None:
            return
        if isinstance(got, bytes):
            conn.sendall(got)
            return
        body = {"error": {"code": got.args[0], "message": got.args[1]}} if isinstance(got, Refuse) else {"result": got}
        try:
            conn.sendall(json.dumps({"jsonrpc": "2.0", "id": m["id"], **body}).encode() + b"\x03")
        except OSError:
            pass

    def hang_up(self):
        for c in self.conns:
            c.shutdown(socket.SHUT_RDWR)
        self.conns.clear()

    def close(self):
        self.server.close()
        self.hang_up()


class Refuse(Exception):
    pass


@pytest.fixture
def stand(tmp_path):
    s = Stand(tmp_path / "moonraker.sock")
    yield s
    s.close()


@pytest.fixture
def link(stand):
    m = moonraker.MoonrakerMotion(stand.path, timeout_s=lambda name: 0.4)
    yield m
    m.close()


def status(**objects):
    return {"eventtime": 1.0, "status": objects}


def test_the_client_has_every_name_the_service_uses_with_the_twin_s_parameters():
    ours = set(dir(moonraker.MoonrakerMotion))
    assert motion.LINKED - motion.SENSORS <= ours
    for name in (motion.COMMANDS_LINKED | motion.ENDPOINTS_LINKED) - {"restart"}:   # the twin never needs it
        mine, twins = (list(inspect.signature(getattr(c, name)).parameters) for c in (moonraker.MoonrakerMotion, Twin))
        assert mine == twins, name


def test_each_command_is_sent_as_icd03_writes_it(stand, link):
    stand.reply = lambda method, params: status(**{"gcode_macro _CC": {"touch_z": -42.3, "wall_travel": 654.0}}) \
        if method == "printer.objects.query" else "ok"
    for call, line in [
            (link.home, "HOME"), (link.park, "PARK"), (lambda: link.goto_pocket(14), "GOTO_POCKET POCKET=14"),
            (link.goto_station, "GOTO_STATION"), (link.touch, "TOUCH SAMPLES=1"),
            (lambda: link.touch(3, -61.2), "TOUCH SAMPLES=3 EXPECT=-61.2000"), (link.grip, "GRIP"), (link.release, "RELEASE"),
            (link.lift, "LIFT"), (lambda: link.lights(True), "LIGHTS ON=1"), (lambda: link.lights(False), "LIGHTS ON=0"),
            (lambda: link.set_pocket_offset(14, 0.00005, -0.25), "SET_POCKET_OFFSET POCKET=14 DX=0.0001 DY=-0.2500"),
            (lambda: link.set_level_offset(0, -1.25), "SET_LEVEL_OFFSET LEVEL=0 DZ=-1.2500"),
            (lambda: link.tray_release(10), "TRAY_RELEASE POCKET=10"),
            (lambda: link.cal_touch(14, 1, -2.5), "CAL_TOUCH POCKET=14 DX=1.0000 DY=-2.5000"), (link.measure_wall, "MEASURE_WALL")]:
        stand.asked.clear()
        got = call()
        assert stand.asked[0] == ("printer.gcode.script", {"script": line})
        assert got == {"CAL_TOUCH": -42.3, "MEASURE_WALL": 654.0}.get(line.split()[0])
    assert stand.opened == 1, "one connection for all of them"


def test_each_status_read_asks_for_icd03_s_field_and_takes_it_apart(stand, link):
    answers = {"toolhead": {"homed_axes": "xyz"}, "gcode_macro _CC": {"touch_z": -42.3, "wall_columns": 3},
               "gcode_button cover_loop": {"state": "PRESSED"},
               "save_variables": {"variables": {"p14_dx": 0.35, "p14_dy": -0.25, "p8_dx": 1, "l0_dz": -1.25, "other": "x"}}}
    stand.reply = lambda method, params: status(**{k: answers.get(k) for k in params["objects"]})
    assert link.homed is True and link.last_probe_z == -42.3 and link.wall_columns == 3 and link.cover_open is True
    assert link.offsets == {8: (1.0, 0.0), 14: (0.35, -0.25)} and link.level_dz == {0: -1.25}
    answers.update({"toolhead": {"homed_axes": "xy"}, "gcode_button cover_loop": {"state": "RELEASED"}, "save_variables": {"variables": {}}})
    assert link.homed is False and link.cover_open is False and link.offsets == {} and link.level_dz == {}


@pytest.mark.parametrize("gone", [Refuse(503, "Klippy Host not connected"), Refuse(-32601, "Method not found"), None])
def test_with_no_klipper_or_null_the_reads_say_a_firmware_that_is_not_there(stand, link, gone):
    stand.reply = lambda method, params: gone or ({"state": "error", "state_message": "Printer is halted"} if method == "printer.info"
                                                  else status(**dict.fromkeys(params["objects"])))
    assert (link.homed, link.wall_columns, link.cover_open, link.offsets, link.level_dz) == (False, 0, False, None, None)
    assert (link.state, link.shutdown_message) == (("startup", "") if gone else ("error", "Printer is halted"))
    with pytest.raises(moonraker.KlipperGone):                   # never a number that was not read
        link.last_probe_z
    if gone:
        with pytest.raises(moonraker.KlipperGone) as e:
            link.home()
        assert not isinstance(e.value, motion.LinkError)
        link.restart(), link.firmware_restart()                  # one is under way


def test_klipper_s_own_error_keeps_its_text(stand, link):
    said = "Error evaluating 'gcode_macro TOUCH:gcode': gcode.CommandError: E_NOT_AT_POCKET\n"
    stand.reply = lambda *a: Refuse(400, said)
    with pytest.raises(KlipperError) as e:
        link.touch()
    assert motion.text(e.value) == said and motion.classify(e.value) == "refused:E_NOT_AT_POCKET"


@pytest.mark.parametrize("answer", [Refuse(401, "Unauthorized"), Refuse(500, "Internal"), b"not json\x03", b"[1]\x03", b'{"id": 1}\x03', None],
                         ids=["unauthorized", "moonraker's fault", "no JSON", "no object", "no result", "silence"])
@pytest.mark.parametrize("name", ["home", "homed", "state", "restart", "emergency_stop"])
def test_anything_that_is_not_the_firmware_s_answer_is_no_answer(stand, link, answer, name):
    stand.reply = lambda *a: answer
    t0 = time.monotonic()
    with pytest.raises(motion.LinkError) as e:
        got = getattr(link, name)
        got()
    assert e.value.command == name and motion.classify(e.value) == "link" and time.monotonic() - t0 < 1.0


def test_an_answer_that_comes_too_late_is_dropped_and_the_next_one_is_right(stand, link):
    late = threading.Event()
    stand.reply = lambda method, params: ("late" if late.wait(5) else None) if method == "printer.gcode.script" else {"state": "ready"}
    with pytest.raises(motion.LinkError):
        link.home()
    late.set()
    time.sleep(0.1)
    assert link.state == "ready" and stand.opened == 1


def test_a_closed_connection_fails_what_waits_and_the_next_request_opens_another(stand):
    link = moonraker.MoonrakerMotion(stand.path, timeout_s=lambda name: 5.0)
    stand.reply = lambda method, params: None if method == "printer.gcode.script" else {"state": "ready"}
    failed = []

    def command():
        try:
            link.home()
        except motion.LinkError as err:
            failed.append(err)
    t = threading.Thread(target=command)
    t.start()
    while not stand.asked:
        time.sleep(0.01)
    stand.hang_up()
    t.join(1)
    assert failed and isinstance(failed[0].cause, ConnectionError)
    assert link.state == "ready" and stand.opened == 2
    link.close()


def test_no_socket_is_no_answer(tmp_path):
    with pytest.raises(motion.LinkError):
        moonraker.MoonrakerMotion(tmp_path / "none", timeout_s=lambda name: 0.4).home()


def test_reads_and_a_stop_go_past_a_command_that_waits(stand):
    link = moonraker.MoonrakerMotion(stand.path)
    stopped = threading.Event()

    def reply(method, params):
        if method == "printer.gcode.script":
            stopped.wait(10)
            return Refuse(400, "Shutdown due to webhooks request")
        if method == "printer.emergency_stop":
            stopped.set()
            return "ok"
        return {"state": "ready"}
    stand.reply = reply
    ended = []

    def command():
        with pytest.raises(MotionError) as e:
            link.goto_pocket(14)
        ended.append(motion.text(e.value))
    t = threading.Thread(target=command)
    t.start()
    t0 = time.monotonic()
    assert [link.state for _ in range(20)] == ["ready"] * 20 and not ended
    link.emergency_stop()
    t.join(1)
    assert ended == ["Shutdown due to webhooks request"] and time.monotonic() - t0 < 1
    link.close()


def test_a_stop_is_sent_again_until_a_klipper_takes_it(stand, link):
    answers = [Refuse(503, "Klippy Host not connected"), Refuse(-32601, "Method not found"), "ok"]
    stand.reply = lambda *a: answers.pop(0)
    link.emergency_stop()
    assert not answers and len(stand.asked) == 3
    stand.reply = lambda *a: Refuse(503, "Klippy Host not connected")
    with pytest.raises(motion.LinkError):                        # nobody took it in the time a stop has: not known
        link.emergency_stop()
    stand.asked.clear()
    stand.reply = lambda *a: None                                # sent, not answered: it may have run, so once is enough
    with pytest.raises(motion.LinkError):
        link.emergency_stop()
    assert len(stand.asked) == 1


def test_each_request_waits_as_long_as_motion_says(stand, monkeypatch):
    waited = []
    link = moonraker.MoonrakerMotion(stand.path)
    monkeypatch.setattr(link.moonraker, "ask", lambda method, params, limit: waited.append(limit) or {"state": "ready", "status": {
        "toolhead": {"homed_axes": ""}, "gcode_macro _CC": {"wall_travel": 438.0}}})
    link.home(), link.lift(), link.measure_wall(), link.homed, link.state, link.restart()
    assert waited == [motion.timeout_s(n) for n in ("home", "lift", "measure_wall", "last_probe_z", "homed", "state", "restart")]


def test_the_machine_starts_on_the_drawn_wall_and_waits_for_a_firmware_that_starts(stand):
    """The service's machine on the client: a Klipper still starting is waited for, in the pauses the service is given."""
    class Wires:
        vacuum_ok = staticmethod(lambda: False)
        tray_seated = staticmethod(lambda pocket: True)
    link = moonraker.MoonrakerMotion(stand.path, hardware.drawn_wall(), Wires)
    state, pauses, homed = ["startup"], [], [""]

    def pause(seconds):
        pauses.append(seconds)
        if len(pauses) == 3:
            state[0] = "ready"

    def reply(method, params):
        if method == "printer.info":
            return {"state": state[0], "state_message": ""}
        if method == "printer.objects.query":
            return status(**{"toolhead": {"homed_axes": homed[0]}, "save_variables": {"variables": {}},
                             "gcode_macro _CC": {"wall_columns": 3, "wall_travel": 654.0}, "gcode_button cover_loop": {"state": "RELEASED"}})
        if params.get("script") == "HOME":
            homed[0] = "xyz"
        return "ok"
    stand.reply = reply
    machine = Machine(link, pause=pause)
    assert (machine.state, machine.wall_travel, len(pauses)) == ("IDLE", 654.0, 3)
    assert [p["script"] for m, p in stand.asked if m == "printer.gcode.script"] == ["HOME", "MEASURE_WALL"]
    link.close()


class Rig:
    """`serve.Service` on the client, with Moonraker's socket to come: what a Pi has when it is switched on (T-0354)."""

    def __init__(self, tmp_path):
        self.path, self.homed = tmp_path / "late.sock", ""
        wires = type("Wires", (), {"vacuum_ok": staticmethod(lambda: False), "tray_seated": staticmethod(lambda pocket: True)})
        self.link = moonraker.MoonrakerMotion(self.path, hardware.drawn_wall(), wires)
        self.service = serve.Service(hardware.Hardware(self.link, None, dict), tmp_path / "data")
        self.thread, self.machine = self.service.machine_thread, self.service.machine_thread.machine

    def reply(self, method, params):
        if method == "printer.info":
            return {"state": "ready", "state_message": ""}
        if method == "printer.objects.query":
            return status(**{"toolhead": {"homed_axes": self.homed}, "save_variables": {"variables": {}},
                             "gcode_macro _CC": {"wall_columns": 3, "wall_travel": 654.0}, "gcode_button cover_loop": {"state": "RELEASED"}})
        if params.get("script") == "HOME":
            self.homed = "xyz"
        return "ok"

    def status(self):
        with catalog_file.reading(self.service.catalog_path) as db:
            return api.status(self.machine, self.service.data, db)


@pytest.fixture
def rig(tmp_path, monkeypatch):
    monkeypatch.setattr(serve, "FIRMWARE_POLL_S", 0.05)
    rigs = []

    def make():
        rigs.append(Rig(tmp_path))
        return rigs[-1]
    yield make
    for r in rigs:
        r.service.close()
        r.link.close()


def test_a_service_started_before_moonraker_waits_for_it_and_then_homes(rig):
    r = rig()
    time.sleep(0.5)                                              # ten tries at a socket that is not there
    assert not r.thread.started_up.is_set() and r.machine.fault is None
    assert r.status()["state"] == "starting" and "fault_cause" not in r.status()
    s = Stand(r.path, r.reply)
    try:
        assert r.thread.started_up.wait(20)
        assert (r.machine.state, r.machine.wall_travel) == ("IDLE", 654.0), r.machine.fault
        assert [p["script"] for m, p in s.asked if m == "printer.gcode.script"][:2] == ["HOME", "MEASURE_WALL"]
    finally:
        s.close()


def test_a_moonraker_that_never_answers_is_link_lost_after_the_stated_time(rig, monkeypatch):
    monkeypatch.setattr(serve, "FIRMWARE_WAIT_S", 0.5)
    begun = time.monotonic()
    r = rig()
    assert r.thread.started_up.wait(20) and time.monotonic() - begun >= 0.5
    assert (r.machine.state, r.machine.fault) == ("FAULT", "link_lost")
    assert r.status()["fault_cause"] == "link_lost"


def test_a_stop_of_the_service_while_it_waits_ends_at_once_and_sends_nothing(rig):
    r = rig()
    begun = time.monotonic()
    r.service.close()
    assert time.monotonic() - begun < 2 and not r.thread.is_alive() and r.thread.error is None
    assert r.machine.fault is None


def test_the_drawn_wall_is_the_twin_s():
    wall, twin = hardware.drawn_wall(), Twin()
    assert wall.wall == twin.wall and wall.layout == twin.layout and wall.pockets == twin.pockets
