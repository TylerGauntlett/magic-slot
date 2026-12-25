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
import jobs
import motion
import moonraker
import serve
import wall
import params as P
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
    assert link.homed is False and link.cover_open is False and link.offsets == {} and link.level_dz == {} and link.track_slips == 0


@pytest.mark.parametrize("gone", [Refuse(503, "Klippy Host not connected"), Refuse(-32601, "Method not found"), None])
def test_with_no_klipper_or_null_the_reads_say_a_firmware_that_is_not_there(stand, link, gone):
    stand.reply = lambda method, params: gone or ({"state": "error", "state_message": "Printer is halted"} if method == "printer.info"
                                                  else status(**dict.fromkeys(params["objects"])))
    assert (link.homed, link.wall_columns, link.cover_open, link.offsets, link.level_dz, link.track_slips) == (False, 0, False, None, None, None)
    assert (link.state, link.shutdown_message) == (("startup", "") if gone else ("error", "Printer is halted"))
    with pytest.raises(moonraker.KlipperGone):                   # never a number that was not read
        link.last_probe_z
    if gone:
        with pytest.raises(moonraker.KlipperGone) as e:
            link.home()
        assert not isinstance(e.value, motion.LinkError)
        link.restart(), link.firmware_restart()                  # one is under way


def test_a_refusal_by_name_and_klipper_s_own_error_are_told_apart_and_keep_their_text(stand, link):
    """As the twin raises them: a caller that asks for `.code`, or catches `KlipperError`, must find the same (T-0407)."""
    said = "Error evaluating 'gcode_macro TOUCH:gcode': gcode.CommandError: E_NOT_AT_POCKET\n"
    stand.reply = lambda *a: Refuse(400, said)
    with pytest.raises(MotionError) as e:
        link.touch()
    assert not isinstance(e.value, KlipperError) and e.value.code == "E_NOT_AT_POCKET"
    assert motion.text(e.value) == said and motion.classify(e.value) == "refused:E_NOT_AT_POCKET"
    stand.reply = lambda *a: Refuse(400, "No trigger on probe after full movement")
    with pytest.raises(KlipperError) as e:
        link.touch()
    assert e.value.code is None and motion.classify(e.value) == "no_trigger"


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
    link = moonraker.MoonrakerMotion(stand.path, Wires)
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
        self.link = moonraker.MoonrakerMotion(self.path, wires)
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


# ---- a wall that is not three columns (T-0407) ------------------------------------------------------------------------


class Behind:
    """The twin's machine as Moonraker would show it: what `Stand` answers with, so that the service meets it through the client."""
    WHOLE = ("POCKET", "LEVEL", "SAMPLES", "ON")                 # the parameters that are whole numbers

    def __init__(self, columns):
        self.twin = Twin(params=P.Params(faults=P.FaultRates(), touch_noise_mm=0.0), layout=P.ENCLOSED_LAYOUT, wall=P.Wall(columns))
        self.scripts = []

    def reply(self, method, params):
        t = self.twin
        if method == "printer.info":
            return {"state": t.state, "state_message": t.shutdown_message or ""}
        if method == "printer.objects.query":
            saved = {f"p{n}_d{axis}": d[i] for n, d in t.offsets.items() for i, axis in enumerate("xy")}
            saved |= {f"l{n}_dz": dz for n, dz in t.level_dz.items()} | {"track_slips": t.track_slips}
            return status(**{"toolhead": {"homed_axes": "xyz" if t.homed else ""}, "save_variables": {"variables": saved},
                             "gcode_macro _CC": {"touch_z": t.last_probe_z, "wall_columns": t.wall_columns,
                                                 "wall_travel": t.wall_travel_mm or 0.0},
                             "gcode_button cover_loop": {"state": "PRESSED" if t.cover_open else "RELEASED"}})
        assert method == "printer.gcode.script", method
        name, *given = params["script"].split()
        self.scripts.append(params["script"])
        arguments = {"pocket_id" if k == "POCKET" else k.lower(): (int if k in self.WHOLE else float)(v)
                     for k, v in (g.split("=") for g in given)}
        try:
            getattr(t, name.lower())(**arguments)
        except MotionError as err:
            return Refuse(400, f"Error evaluating 'gcode_macro {name}:gcode': gcode.CommandError: {err}\n" if err.code else str(err))
        return "ok"


class Real:
    """The service's machine on the client, with its catalog in a file, as `serve.Service` makes them."""

    def __init__(self, tmp_path, columns):
        self.path, self.firmware = tmp_path / "catalog.db", Behind(columns)
        self.twin = self.firmware.twin
        self.stand = Stand(tmp_path / "m.sock", self.firmware.reply)
        self.link = self.machine = None

    def start(self):
        """The service starts, or starts again: a new client, which has counted nothing."""
        self.stop()
        self.link = moonraker.MoonrakerMotion(self.stand.path, self.twin)       # the twin's vacuum and tray switches: the Pi's inputs
        self.link.visible_printing = self.twin.visible_printing                 # and its eye: no camera here
        self.machine = Machine(self.link, catalog_file.open_catalog(self.path, self.link.pockets.values()))
        return self.machine

    def stop(self):
        if self.link is not None:
            self.machine.db.close()
            self.link.close()

    def change(self, act):
        """A person changes the wall (ADR-0027 section 3)."""
        self.machine.add_column()
        self.machine.cover_opened()
        act()
        return self.machine.cover_closed()

    def lies_as(self, columns):
        drawn = hardware.drawn_wall(columns)
        return (self.link.pockets, self.link.wall, self.link.layout) == (drawn.pockets, drawn.wall, drawn.layout)


@pytest.fixture
def real(tmp_path):
    made = []

    def make(columns):
        made.append(Real(tmp_path, columns))
        return made[-1]
    yield make
    for r in made:
        r.stop()
        r.stand.close()


def rows(m):
    return m.db.execute("SELECT pocket_id, label, role, capacity, column_no FROM pocket ORDER BY pocket_id").fetchall()


@pytest.mark.parametrize("columns", (2, 3, 4))
def test_a_new_catalog_is_made_with_the_columns_the_machine_counted(real, columns):
    r = real(columns)
    m = r.start()
    assert m.state == "IDLE" and r.lies_as(columns)
    assert rows(m) == [(p.pocket_id, p.label, p.role, p.capacity, p.column) for p in hardware.drawn_wall(columns).pockets.values()]
    notice = m.wall_notice
    assert (notice["event"], notice["columns"]) == ("first", columns)
    assert not any(notice[k] for k in ("added", "returned", "absent", "ask_which", "recalibrate"))
    assert wall.states(m.db) == {c: "ready" for c in range(columns)} and m.unusable == set() == m.suspect
    assert set(m.floors.z) == set(r.link.pockets)
    assert [s for s in r.firmware.scripts if s != "HOME"] == ["MEASURE_WALL"]
    m = r.start()                                                # the next start finds nothing changed
    assert m.wall_notice["event"] == "same" and r.lies_as(columns) and set(wall.states(m.db).values()) == {"ready"}


@pytest.mark.parametrize("columns", (2, 3))
def test_an_added_column_is_calibrated_through_the_client_and_ends_ready(real, columns):
    """The defect of T-0386's finding: the new column's pockets were dropped as unknown, and nothing said so."""
    r = real(columns)
    m = r.start()
    del r.firmware.scripts[:]
    r.change(r.twin.add_column)
    assert (m.state, m.calibration_error, m.suspect) == ("IDLE", None, set()) and r.lies_as(columns + 1)
    assert wall.states(m.db)[columns] == "ready"
    sent = {int(s.split()[1].split("=")[1]) for s in r.firmware.scripts if s.startswith("SET_POCKET_OFFSET")}
    assert sent == set(wall.column_pockets(columns)) | set(wall.third_pockets(columns - 1)) == set(r.twin.offsets)
    control = Behind(columns).twin                               # the same wall and the same person, with no client between
    alone = Machine(control)
    alone.add_column(), alone.cover_opened(), control.add_column(), alone.cover_closed()
    assert set(control.offsets) == sent and wall.states(alone.db) == wall.states(m.db)
    for pocket, found in r.twin.offsets.items():
        assert found == pytest.approx(control.offsets[pocket], abs=0.01)
    far = wall.pocket_id(columns, 2, 1, 1)
    r.twin.load(m.input, ["a"])
    assert m.intake(far)["dst"] == far and [c.printing for c in r.twin.pockets[far].stack] == ["a"]


def test_a_column_taken_off_leaves_the_client_s_wall_too_and_comes_back(real):
    r = real(4)
    m = r.start()
    taken = []
    r.change(lambda: taken.append(r.twin.remove_column()))
    assert r.lies_as(3) and wall.states(m.db)[3] == "absent"
    r.change(lambda: r.twin.add_column(taken[0]))
    assert r.lies_as(4) and wall.states(m.db)[3] == "ready" and m.unusable == set()


def test_a_restarted_service_finds_the_cards_of_the_last_column(real):
    """Its client starts with the starter's wall, its catalog with four columns: the heights there are read all the same."""
    r = real(4)
    m = r.start()
    low, high = wall.pocket_id(3, 0, 1, 0), wall.pocket_id(3, 1, 0, 1)
    r.twin.load(m.input, ["a", "b"])
    m.intake(low), m.intake(high)
    m = r.start()
    assert r.lies_as(4) and m.transfer(low, high)["dst"] == high and len(r.twin.pockets[high].stack) == 2
    assert (m.state, m.suspect) == ("IDLE", set())


def test_before_a_count_the_wall_is_the_starter_s_and_a_failed_one_makes_it_so_again(real):
    r = real(4)
    m = r.start()
    assert r.lies_as(4)
    r.twin.wall_closed = False                                   # the cap is off: the firmware finds no striker
    m.must_home = True
    assert m.count_wall() is None
    assert (m.state, m.fault) == ("FAULT", "wall_count") and "E_WALL_COUNT" in m.wall_error
    assert r.lies_as(2), "never the last width, nor three"
    m = r.start()                                                # and one that starts so says the same
    assert (m.state, m.fault, m.wall_known) == ("FAULT", "wall_count", False) and m.wall_error and r.lies_as(2)


@pytest.mark.parametrize("travel, said", [(222.0, "which is 1 columns"), (1086.0, "which is 5 columns"), (700.0, "whole number of columns")])
def test_a_travel_that_is_no_count_is_an_error_that_is_told(stand, travel, said):
    wires = type("Wires", (), {"vacuum_ok": staticmethod(lambda: False), "tray_seated": staticmethod(lambda pocket: True)})
    link = moonraker.MoonrakerMotion(stand.path, wires)
    stand.reply = lambda method, params: {"state": "ready", "state_message": ""} if method == "printer.info" else "ok" \
        if method == "printer.gcode.script" else status(**{
            "toolhead": {"homed_axes": "xyz"}, "save_variables": {"variables": {}}, "gcode_button cover_loop": {"state": "RELEASED"},
            "gcode_macro _CC": {"wall_columns": 0, "wall_travel": travel}})
    with pytest.raises(MotionError, match=said):
        link.measure_wall()
    machine = Machine(link)
    assert (machine.state, machine.fault) == ("FAULT", "wall_count") and said in machine.wall_error
    assert link.wall.columns == 2 and wall.states(machine.db) == {}
    link.close()


@pytest.mark.parametrize("columns", (2, 3, 4))
def test_the_whole_wall_is_calibrated_through_the_client(real, columns):
    """The outer walls are out of the reach: the job is refused there by name and goes on."""
    r = real(columns)
    m = r.start()
    assert m.calibrate_wall() is not None and m.calibration_error is None
    assert set(r.twin.offsets) == set(hardware.drawn_wall(columns).pockets) | {7}         # with the photo station


def test_a_calibration_of_a_pocket_the_wall_does_not_have_says_so(real):
    r = real(2)
    m = r.start()
    assert m.calibrate_wall([13, 25]) is None
    assert "pocket 25" in m.calibration_error and "2 columns" in m.calibration_error


# ---- a wall that was never calibrated (T-0426) ------------------------------------------------------------------------------------

MOVES_CARDS = ({"kind": "intake"}, {"kind": "retrieve", "wanted": []}, {"kind": "empty_column", "column": 2}, {"kind": "reverify", "pocket": 13},
               {"kind": "calibrate", "what": "camera"})


def why_not(m, request):
    return jobs.refusal(m, m.db, request, True)


def refused_all(m):
    got = [why_not(m, request) for request in MOVES_CARDS]
    return all(why and (why.code, str(why)) == ("wall_uncalibrated", jobs.NEVER_CALIBRATED) for why in got)


def run_job(m, **request):
    """One job from its request to its end, as `serve.MachineThread` runs it."""
    runner = jobs.Jobs()
    runner.attach(m)
    job_id = runner.start(request, True)
    for _ in range(1000):
        if runner.job_id is None:
            return jobs.get(m.db, m, job_id)
        runner.step()
    raise AssertionError(jobs.get(m.db, m, job_id))


@pytest.mark.parametrize("columns", (2, 3, 4))
def test_a_new_machine_moves_no_card_until_its_wall_is_calibrated(real, columns):
    r = real(columns)
    m = r.start()
    r.twin.load(m.input, ["a"])
    assert set(wall.states(m.db).values()) == {"ready"} and refused_all(m)
    with pytest.raises(jobs.Refused, match="Calibrate the wall"):
        run_job(m, kind="intake")
    assert len(r.twin.pockets[m.input].stack) == 1
    for request in ({"kind": "calibrate", "what": "full"}, {"kind": "calibrate", "what": "bin", "column": 1, "level": 0},
                    {"kind": "check_columns"}, {"kind": "add_column"}):
        assert why_not(m, request) is None, request
    m = r.start()                                                # a restart is no calibration
    assert refused_all(m)
    assert run_job(m, kind="calibrate", what="bin", column=1, level=0)["state"] == "finished" and refused_all(m)    # nor is one bin
    r.twin.pockets[m.input].stack.clear()                        # as the setup guide says before step 7.2
    assert run_job(m, kind="calibrate", what="full")["state"] == "finished"
    for _ in range(2):                                           # and a restart keeps it
        assert not wall.never_calibrated(m.db) and why_not(m, {"kind": "intake"}) is None
        m = r.start()
    r.twin.load(m.input, ["a"])
    got = run_job(m, kind="intake")
    assert (got["state"], got["done"]) == ("finished", 1)


def test_a_column_added_to_a_wall_never_calibrated_does_not_make_up_for_the_others(real):
    r = real(2)
    m = r.start()
    r.change(r.twin.add_column)
    assert wall.states(m.db)[2] == "ready" and set(wall.column_pockets(2)) <= set(m.calibration_record()["offsets"]) and refused_all(m)
    assert run_job(m, kind="calibrate", what="full")["state"] == "finished" and why_not(m, {"kind": "intake"}) is None
    r.change(r.twin.add_column)                                  # a calibrated machine that grows goes on
    assert run_job(m, kind="check_columns")["state"] == "finished"
    assert wall.states(m.db)[3] == "ready" and why_not(m, {"kind": "intake"}) is None


@pytest.mark.parametrize("command, after", [("CAL_TOUCH", 40), ("SET_POCKET_OFFSET", 0), ("SET_POCKET_OFFSET", 10)])
def test_a_calibration_that_stopped_half_way_leaves_the_refusal(real, command, after):
    """While it measures, before the first offset is sent, and with some of them in the firmware: a restart takes those into the record."""
    r = real(3)
    m = r.start()
    answer, seen = r.stand.reply, []

    def fails(method, params):
        if params and params.get("script", "").startswith(command):
            seen.append(params["script"])
            if len(seen) > after:
                return Refuse(400, "Error evaluating 'gcode_macro X:gcode': gcode.CommandError: E_BAD_PARAMETER\n")
        return answer(method, params)
    r.stand.reply = fails
    got = run_job(m, kind="calibrate", what="full")
    assert (got["state"], got["stopped_because"]) == ("failed", "calibration_stopped") and refused_all(m)
    r.stand.reply = answer
    m = r.start()
    assert len(r.twin.offsets) == (after if command == "SET_POCKET_OFFSET" else 0) and refused_all(m)
    assert set(m.calibration_record()["offsets"]) == set(r.twin.offsets)
    assert run_job(m, kind="calibrate", what="full")["state"] == "finished" and why_not(m, {"kind": "intake"}) is None


def test_a_machine_whose_catalog_was_lost_takes_its_calibration_from_the_firmware(real):
    r = real(2)
    m = r.start()
    assert run_job(m, kind="calibrate", what="full")["state"] == "finished"
    r.stop()
    r.link = None
    r.path.unlink()
    m = r.start()
    assert why_not(m, {"kind": "intake"}) is None and set(m.calibration_record()["offsets"]) == set(r.twin.offsets)
