"""The service's program and its first routes (T-0341): `serve.py`, `api.py`, `catalog_file.py`, `hardware.py`.

Every test goes through a real socket: `Running` starts the service as `serve.main` does, on the twin and the simulated
camera, with uvicorn on a free port of this computer. Answers are held to `software/app/openapi.yaml`, made stricter:
a field the file does not list fails too.
"""
import contextlib
import copy
import http.client
import json
import os
import re
import signal
import subprocess
import sys
import threading
import time
from importlib import metadata
from pathlib import Path

import jsonschema
import pytest
import yaml

import api
import catalog_file
import hardware
import params as P
import serve
import sqlite3

HERE = Path(__file__).resolve().parent
SPEC = yaml.safe_load((HERE.parents[0] / "app/openapi.yaml").read_text())


def closed(node):
    """The schema with `additionalProperties: false` wherever properties are listed."""
    if isinstance(node, dict):
        node = {k: closed(v) for k, v in node.items()}
        if "properties" in node:
            node.setdefault("additionalProperties", False)
    elif isinstance(node, list):
        node = [closed(v) for v in node]
    return node


def validate(body, name):
    jsonschema.Draft202012Validator({"$ref": f"#/components/schemas/{name}", **closed(copy.deepcopy(SPEC))}).validate(body)


class Running:
    """The service, listening."""

    def __init__(self, folder, cards=False, before=lambda hw: None):
        self.hw = hardware.build("twin", folder, cards)
        before(self.hw)
        self.service = serve.Service(self.hw, folder)
        self.thread = self.service.machine_thread
        self.sock = serve.listen("127.0.0.1", 0)
        self.port = self.sock.getsockname()[1]
        self.sock.listen(128)
        self.server = serve.Server(self.service.app)
        self.serving = threading.Thread(target=self.server.run, kwargs={"sockets": [self.sock]})
        self.serving.start()

    def get(self, path, timeout=20, method="GET", body=None, headers={}):
        """(status, content type, body), the path sent as it is written."""
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=timeout)
        try:
            c.request(method, path, body, headers)
            r = c.getresponse()
            return r.status, r.getheader("content-type"), r.read()
        finally:
            c.close()

    def status(self):
        code, kind, body = self.get("/api/v1/status")
        assert code == 200 and kind == "application/json", body
        body = json.loads(body)
        validate(body, "Status")
        return body

    def do(self, fn):
        return self.thread.call(fn).result(timeout=60)

    def until(self, what, seconds=20):
        end = time.monotonic() + seconds
        while not what(got := self.status()):
            assert time.monotonic() < end, got
            time.sleep(0.05)
        return got

    def close(self):
        self.server.should_exit = True
        self.serving.join(20)
        self.service.close()
        self.sock.close()


@pytest.fixture
def running(tmp_path):
    started = []

    def start(folder=tmp_path, **kw):
        started.append(Running(folder, **kw))
        return started[-1]
    yield start
    for r in started:
        r.close()


def storage(db):
    return [p for (p,) in db.execute("SELECT pocket_id FROM pocket WHERE role = 'storage' ORDER BY pocket_id")]


# ---- GET /status -----------------------------------------------------------------------------------------------------

def test_status_with_card_data_from_the_first_card_to_a_retrieval(running):
    """The whole path: an index, the camera calibrated on five cards, three filed, one brought out."""
    r = running(cards=True)
    s = r.until(lambda s: s["state"] == "idle")
    assert s["card_data"] == {"loaded": True, "date": "2000-01-01", "printings": 8} and s["version"]["index"] == "index-20000101"
    assert s["camera"] == {"calibrated": False, "why": "not_taken"} and s["covers"] == {"closed": True}
    assert s["wall"]["counted"] and s["pockets"] == {"storage": s["wall"]["capacity"]["storage_pockets"], "suspect": 0}
    assert [t["tray"] for t in s["trays"]] == ["feed", "retrieved", "reject"] and s["trays"][0]["state"] == "holding"
    out = r.hw.motion.pockets[r.thread.machine.output]
    assert r.do(lambda m: m.calibrate_camera())["calibrated"]
    s = r.status()
    assert s["camera"]["calibrated"] and s["trays"][1]["cards_estimate"] == 5 and s["trays"][1]["state"] == "ready_to_empty"
    r.do(lambda m: (m.tray_opened(m.output), out.stack.clear(), m.tray_closed(m.output)))
    pocket = r.do(lambda m: storage(m.db))[0]
    filed = [r.do(lambda m: m.intake(pocket)) for _ in range(3)]
    s = r.status()
    assert s["counts"] == {"stored": 3, "checked_out": 0, "missing": 0, "review": 3, "attention": 0}, filed    # no OCR here: every printing is a best guess
    assert s["wall"]["capacity"]["filed"] == 3 and s["trays"][0]["cards_estimate"] == 0 and s["trays"][0]["state"] == "empty"
    r.do(lambda m: m.retrieve(m._top(pocket)))
    s = r.status()
    assert s["counts"]["stored"] == 2 and s["trays"][1]["state"] == "ready_to_empty" and s["state"] == "idle"
    r.do(lambda m: m.retrieve(m._top(pocket)))
    shown = []
    r.do(lambda m: setattr(m, "hook", lambda name: name == "felt" and shown.append(r.status()["state"])))
    r.do(lambda m: (m.tray_opened(m.output), out.stack.pop(), m.tray_closed(m.output)))       # one of the two (T-0342)
    s = r.status()
    assert s["state"] == "waiting_for_person" and s["counts"]["attention"] == 1 and s["counts"]["checked_out"] == 0
    assert r.do(lambda m: m.tray_answered("took_all")) is False
    out.stack.clear()
    assert r.do(lambda m: m.tray_answered("took_all")) is True
    s = r.status()
    assert s["state"] == "idle" and s["counts"]["attention"] == 0 and s["counts"]["checked_out"] == 2
    assert s["trays"][1]["state"] == "empty" and set(shown) == {"running"}


def test_a_tray_emptied_while_the_service_was_off_is_looked_at_once_it_runs(running):
    """Nobody calls anything: the watch between two calls finds that a look is owed."""
    r = running(cards=True)
    r.do(lambda m: m.calibrate_camera())
    out = r.hw.motion.pockets[r.thread.machine.output]
    r.do(lambda m: (m.tray_opened(m.output), out.stack.clear(), m.tray_closed(m.output)))
    pocket = r.do(lambda m: storage(m.db))[0]
    r.do(lambda m: m.intake(pocket))
    r.do(lambda m: m.retrieve(m._top(pocket)))
    out.stack.clear()
    r.do(lambda m: m._owe_look(m.output))                                 # what a start does
    assert r.until(lambda s: s["counts"]["checked_out"] == 1)["trays"][1]["state"] == "empty"


@pytest.mark.parametrize("damage, why", [
    (lambda pair: None, "none"),
    (lambda pair: (pair / "index.npz").write_bytes(b"cut off"), "mismatched"),
    (lambda pair: (pair / "index.json").write_text("{"), "unreadable"),
])
def test_status_without_card_data_and_with_an_index_that_fails_a_check(running, tmp_path, damage, why):
    if why != "none":
        hardware.build("twin", tmp_path, stand_in_cards=True)      # writes the pair
        damage(tmp_path / "index")
    s = running().until(lambda s: s["state"] == "idle")
    assert s["card_data"] == {"loaded": False, "why": why} and s["version"]["index"] == ""


def test_status_answers_starting_while_the_wall_is_counted(running):
    """The server listens before start-up has finished: `Machine` moves for a minute or more on a real wall."""
    counting, go = threading.Event(), threading.Event()

    def slow(hw):
        real = hw.motion.measure_wall
        hw.motion.measure_wall = lambda: (counting.set(), go.wait(30), real())[2]
    r = running(before=slow)
    try:
        assert counting.wait(20)
        s = r.status()
        assert s["state"] == "starting" and not s["wall"]["counted"] and not r.thread.started_up.is_set()
    finally:
        go.set()
    assert r.until(lambda s: s["state"] == "idle")["wall"]["counted"]


def test_a_tray_and_the_covers_are_seen_while_nothing_runs(running):
    r = running()
    r.until(lambda s: s["state"] == "idle")
    twin, tray = r.hw.motion, r.thread.machine.reject
    seated = twin.trays[tray]
    twin.trays[tray] = P.TRAY_SEAT_TOLERANCE_MM + 5
    s = r.until(lambda s: s["state"] == "tray_open")
    assert [(t["seated"], t["state"]) for t in s["trays"]][2] == (False, "open")
    twin.trays[tray] = seated
    r.until(lambda s: s["state"] == "idle")
    twin.open_cover()
    s = r.until(lambda s: "opened_at" in s["covers"])
    assert s["covers"]["closed"] is False and not s["wall"]["counted"]
    twin.close_cover()
    r.until(lambda s: s["covers"] == {"closed": True} and s["wall"]["counted"] and s["state"] == "idle")


def test_a_service_started_with_a_cover_off_carries_on_when_it_closes(running):
    r = running(before=lambda hw: hw.motion.open_cover())
    s = r.until(lambda s: "opened_at" in s["covers"])
    assert s["state"] == "starting"
    r.hw.motion.close_cover()
    r.until(lambda s: s["state"] == "idle" and s["wall"]["counted"])


def test_stop_now_reaches_the_status_with_its_cause(running):
    r = running()
    r.until(lambda s: s["state"] == "idle")
    r.do(lambda m: m.stop())
    s = r.status()
    assert s["state"] == api.STATES["FAULT"] and s["fault_cause"] == "stopped" and s["counts"]["attention"] == 1
    assert s["covers"] == {"closed": None}


def test_a_shutdown_reaches_the_status_with_klippers_words(running):
    """T-0349: ICD-04 2a `fault_message`. `r.status()` holds the answer to openapi.yaml, unlisted fields failing."""
    r = running()
    r.until(lambda s: s["state"] == "idle")
    words = "Unable to parse existing variable file\n\nOnce the underlying issue is corrected"
    def shut_down(m):
        r.hw.motion.shutdown(words)
        m._fault("home_failed")                                  # what a `HOME` the firmware shut down under ends in
    r.do(shut_down)
    s = r.status()
    assert s["fault_cause"] == "shutdown" and s["fault_message"] == words


def test_every_state_of_the_state_machine_has_a_name_in_the_contract():
    table = (HERE / "STATE_MACHINE.md").read_text().split("## 4. States")[1].split("\n## 5. ")[0]
    states = {s for row in re.findall(r"^\| `([A-Z_]+)` \| `[^`]+` \| `([A-Z_]+)`", table, re.M) for s in row}
    states |= set(re.findall(r'_go\("([A-Z_]+)"', (HERE / "pickplace.py").read_text()))
    assert {"IDLE", "COVER", "STATION"} <= states and states == set(api.STATES)
    shown = set(SPEC["components"]["schemas"]["Status"]["properties"]["state"]["enum"])
    assert set(api.STATES.values()) == shown and set(api.UNDER_A_JOB.values()) <= shown
    assert api.VERSION == SPEC["info"]["version"]


# ---- a request during a card cycle -----------------------------------------------------------------------------------

def test_a_request_during_a_cycle_waits_for_nothing_and_holds_up_nothing(running):
    """The cycle is stopped with a card over the camera. Requests are answered meanwhile; then a reader is left open with
    its snapshot of the catalog while the cycle commits the card, and still sees the catalog as it was."""
    r = running(cards=True)
    r.do(lambda m: m.calibrate_camera())
    out = r.hw.motion.pockets[r.thread.machine.output]
    r.do(lambda m: (m.tray_opened(m.output), out.stack.clear(), m.tray_closed(m.output)))
    pocket = r.do(lambda m: storage(m.db))[0]
    there, go = threading.Event(), threading.Event()

    def hold(name):
        if name == "at_station":
            there.set()
            assert go.wait(60)
    r.do(lambda m: setattr(m, "hook", hold))
    cycle = r.thread.call(lambda m: m.intake(pocket))
    try:
        assert there.wait(30)
        for _ in range(5):
            s = r.status()
            assert s["state"] == "running" and s["counts"]["stored"] == 0 and not cycle.done()
        assert r.get("/api/v1/guide/")[0] == 404 and not cycle.done()
        for path, code in (("cards?q=a", 200), ("printings/x/copies", 404), ("decks", 200), ("decks/1", 404), ("review", 200), ("pockets", 200),
                           ("calibration", 200)):                # what only reads the catalog (T-0351)
            assert r.get(f"/api/v1/{path}", timeout=4)[0] == code and not cycle.done(), path
        with catalog_file.reading(r.service.catalog_path) as db:
            assert db.execute("SELECT COUNT(*) FROM placement").fetchone()[0] == 0
            go.set()
            assert cycle.result(timeout=4)["printing"]           # under sqlite3's 5 s busy timeout: no commit waited for the reader
            assert db.execute("SELECT COUNT(*) FROM placement").fetchone()[0] == 0
    finally:
        go.set()
    assert r.status()["counts"]["stored"] == 1


def test_the_machines_connection_is_refused_to_any_other_thread_and_a_requests_cannot_write(running):
    """What makes the test above mean something: a route that used the machine's connection would answer 500."""
    r = running()
    r.until(lambda s: s["state"] == "idle")
    with pytest.raises(sqlite3.ProgrammingError, match="thread"):
        r.thread.machine.db.execute("SELECT 1")
    with catalog_file.reading(r.service.catalog_path) as db, pytest.raises(sqlite3.OperationalError, match="readonly"):
        db.execute("DELETE FROM placement")
    assert r.do(lambda m: threading.current_thread() is r.thread)


# ---- GET /guide/{path} -----------------------------------------------------------------------------------------------

def test_the_guide_is_served_and_nothing_outside_it(running, tmp_path):
    folder = tmp_path / "data"
    r = running(folder)
    code, _, body = r.get("/api/v1/guide/index.html")
    validate(json.loads(body), "Error")
    assert code == 404 and json.loads(body)["error"] == "guide_not_installed"
    pages = folder / "guide"                                      # installed while the service runs: no restart
    (pages / "img").mkdir(parents=True)
    (pages / "index.html").write_text("<h1>Guide ä</h1>", encoding="utf-8")
    (pages / "img/one two.png").write_bytes(b"\x89PNG picture")
    (pages / ".release").write_text("guide-20261213")
    (folder / "secret.html").write_text("outside")
    for path in ("/api/v1/guide/", "/api/v1/guide/index.html"):
        code, kind, body = r.get(path)
        assert code == 200 and kind == "text/html; charset=utf-8" and body.decode() == "<h1>Guide ä</h1>"
    assert r.get("/api/v1/guide/img/one%20two.png") == (200, "image/png", b"\x89PNG picture")
    for path in ("nothing.html", "img", "img/", ".release", "../secret.html", "%2e%2e/secret.html", "..%2fsecret.html",
                 "%2e%2e%2fsecret.html", "img/%2e%2e/%2e%2e/secret.html", "%252e%252e/secret.html", "..%5csecret.html",
                 "%2e%2e/catalog.db", "%2fetc%2fpasswd", "/etc/passwd", "%00", "index.html%00.png", "%ff", "a" * 3000):
        code, _, body = r.get(f"/api/v1/guide/{path}")
        assert code == 404 and json.loads(body)["error"] == "not_found", path
        validate(json.loads(body), "Error")


def test_the_routes_are_the_contracts_and_an_unknown_one_is_not_found(running):
    r = running()
    served = {(m, route.path.removeprefix(api.BASE).replace(":path}", "}")) for route in r.service.app.routes for m in route.methods
              if m != "HEAD" and route.path.startswith(api.BASE)}       # beside them, the app's own files (the next test)
    listed = {(m.upper(), path) for path, item in SPEC["paths"].items() for m in item if m in ("get", "post", "put", "delete", "patch")}
    assert served == listed, (sorted(listed - served), sorted(served - listed))      # no path without a route, no route without a path (T-0454)
    assert SPEC["servers"][0]["url"] == api.BASE
    for method, path in served:                                   # what they answer with is listed too
        codes = {c for c in SPEC["paths"][path][method.lower()]["responses"]}
        assert codes & {"200", "201", "202"} and ("404" in codes or "{" not in path)
    code, _, body = r.get("/api/v1/nothing")
    assert code == 404 and json.loads(body)["error"] == "not_found"


def test_the_app_is_served_at_the_machines_address(running):
    """`software/app/web`: the page at `/`, its script and its stylesheet, and nothing else of that folder or any other."""
    r = running()
    code, headers, body = r.get("/")
    assert code == 200 and b"<title>Card Catalog</title>" in body and b'src="app.js"' in body
    assert r.get("/app.js")[0] == 200 and r.get("/app.css")[0] == 200
    for path in ("/index.html", "/serve.py", "/..%2f..%2fservice%2fapi.py", "/app.js.map"):
        code, _, body = r.get(path)
        assert code == 404 and json.loads(body)["error"] == "not_found", path
    assert json.loads(r.get("/api/v1/status")[2])["version"]["app"] == api.APP_VERSION != ""


# ---- the catalog and the program ---------------------------------------------------------------------------------------

def test_the_catalog_is_kept_across_a_restart_and_made_whole_or_not_at_all(tmp_path, monkeypatch):
    path = tmp_path / "catalog.db"
    pockets = list(hardware.build("twin", tmp_path).motion.pockets.values())
    with pytest.raises(AttributeError):
        catalog_file.open_catalog(path, [*pockets, None])           # cut off between the schema and the last pocket
    db = catalog_file.open_catalog(path, pockets)
    assert db.execute("SELECT COUNT(*) FROM pocket").fetchone()[0] == len(pockets)
    assert [db.execute(f"PRAGMA {p}").fetchone()[0] for p in ("journal_mode", "foreign_keys", "synchronous")] == ["wal", 1, 2]
    with db:
        db.execute("INSERT INTO deck (name) VALUES ('kept')")
    db.close()
    db = catalog_file.open_catalog(path, pockets)
    assert db.execute("SELECT name FROM deck").fetchall() == [("kept",)]
    db.close()


def test_one_service_to_a_folder(running, tmp_path):
    running()
    with pytest.raises(hardware.NotBuilt, match="already running"):
        serve.Service(hardware.build("twin", tmp_path), tmp_path)


def test_a_catalog_that_cannot_be_opened_stops_the_start(tmp_path):
    (tmp_path / "catalog.db").write_bytes(b"not a database, and long enough to be read as one" * 100)
    with pytest.raises(RuntimeError) as err:
        serve.Service(hardware.build("twin", tmp_path), tmp_path)
    assert isinstance(err.value.__cause__, sqlite3.DatabaseError)


def program(*args, **env):
    return subprocess.Popen([sys.executable, str(HERE / "serve.py"), *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, env={**{k: v for k, v in os.environ.items() if k != "MAGIC_SLOT_HARDWARE"}, **env})


def started(p):
    """What the program answers `GET /status` once it listens; it is then asked to stop, and must."""
    try:
        said = ""
        while not (at := re.search(r"listening on http://127\.0\.0\.1:(\d+)", said)):
            line = p.stdout.readline()
            assert line, said
            said += line
        c = http.client.HTTPConnection("127.0.0.1", int(at[1]), timeout=20)
        c.request("GET", "/api/v1/status")
        body = json.loads(c.getresponse().read())
        c.close()
        validate(body, "Status")
        p.send_signal(signal.SIGTERM)
        assert p.wait(20) == 0
        return body
    finally:
        with contextlib.suppress(OSError):
            p.kill()
        p.stdout.close()
        p.wait()


def test_the_documented_command_starts_answers_and_stops(tmp_path):
    body = started(program("--hardware", "twin", "--stand-in-cards", "--folder", str(tmp_path), "--host", "127.0.0.1", "--port", "0"))
    assert body["card_data"]["loaded"] and body["state"] in ("starting", "idle")


# `serve.main` on the twin, with one line of the start replaced by one that a SIGTERM meets there (T-0545). `systemctl stop` sends the same.
STOPPED_AT = """
import asyncio, os, signal, sys, threading, time
import catalog_file, hardware, serve, uvicorn
moment = sys.argv.pop(1)
build, opened, run, started, loop = hardware.build, catalog_file.open_catalog, serve.Server.run, uvicorn.Server.startup, uvicorn.Server.main_loop
handle, sent = asyncio.Handle._run, []

def stop(at):                                    # from any thread; the main one runs the handler
    if moment == at and not sent:
        sent.append(at)
        print("STOP", flush=True)
        os.kill(os.getpid(), signal.SIGTERM)
        time.sleep(0.05)

def building(*a):
    stop("building")
    try:                                         # a bare `except:` around an import, as OpenCV's own loader has
        stop("swallowed")
    except:
        pass
    hw = build(*a)
    home = hw.motion.home
    def homing():
        print("HOMES", flush=True)
        stop("homing")
        home()
    hw.motion.home = homing
    return hw

def opening(*a):                                 # on the machine's thread, while the main one waits for it
    stop("opening")
    return opened(*a)

def running(self, **kw):
    stop("before uvicorn")
    if moment == "event loop":
        sys.modules["uvloop"] = None             # Debian's uvicorn brings it, and its loop has no such step
        asyncio.Handle._run = first
    return run(self, **kw)

def first(self):                                 # the loop's first step, where asyncio keeps an exception to itself
    asyncio.Handle._run = handle
    stop("event loop")
    return handle(self)

async def starting(self, sockets=None):
    stop("uvicorn has it")
    await started(self, sockets)
    stop("listening")

async def serving(self):
    stop("serving")
    await loop(self)

hardware.build, catalog_file.open_catalog, serve.Server.run = building, opening, running
uvicorn.Server.startup, uvicorn.Server.main_loop = starting, serving
sys.exit(serve.main())
"""


@pytest.mark.parametrize("moment", ["building", "swallowed", "opening", "homing", "before uvicorn", "event loop", "uvicorn has it",
                                    "listening", "serving"])
def test_a_stop_at_any_moment_of_the_start_ends_it(tmp_path, moment):
    p = subprocess.Popen([sys.executable, "-c", STOPPED_AT, moment, "--hardware", "twin", "--folder", str(tmp_path), "--host", "127.0.0.1",
                          "--port", "0"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env={**os.environ, "PYTHONPATH": str(HERE)})
    late = threading.Timer(30, p.kill)                           # a stop that is never sent fails here instead of waiting for ever
    late.start()
    try:
        said = ""
        while "STOP" not in said:
            line = p.stdout.readline()
            assert line, said
            said += line
        began = time.monotonic()
        rest = p.communicate(timeout=10)[0]                      # today's start takes under 1 s here; systemd kills it after 30 s
    finally:
        late.cancel()
        with contextlib.suppress(OSError):
            p.kill()
        p.communicate()
    assert p.returncode == 0, said + rest
    assert time.monotonic() - began < 5, said + rest
    if moment in ("building", "swallowed", "opening"):
        assert "HOMES" not in said + rest and "listening on" not in said + rest      # nothing moved for a start that was given up


def test_the_real_machine_s_program_starts_with_nothing_connected_and_simulates_nothing(tmp_path):
    """No Moonraker, no pins, no sensor, no camera (T-0395): it answers `starting` while it waits for Moonraker."""
    body = started(program("--hardware", "pi", "--folder", str(tmp_path / "data"), "--host", "127.0.0.1", "--port", "0", HOME=str(tmp_path)))
    assert hardware.MISSING_ON_A_PI == () and body["state"] == "starting" and not body["card_data"]["loaded"]


def test_nothing_is_simulated_unasked():
    p = program()
    assert "say what to run" in p.communicate(timeout=30)[0] and p.returncode == 2


def test_the_server_library_is_the_pinned_version():
    """On x86 CI from `requirements.txt`; on the Pi's system (`sim pi parity`) Debian's packages, which must match it."""
    pins = dict(re.findall(r"^([a-z]+)==(\S+)$", (HERE / "requirements.txt").read_text(), re.M))
    assert set(pins) == {"starlette", "uvicorn"} and {n: metadata.version(n) for n in pins} == pins
