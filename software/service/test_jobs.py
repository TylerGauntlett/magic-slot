"""Jobs and Stop now over HTTP (T-0352): `jobs.py`, the routes of `api.py`, and whose requests they answer.

As in `test_serve.py` every test asks a running service through a socket, on the twin and the simulated camera, and every
answer is held to `openapi.yaml`, a field it does not list failing too.
"""
import json
import socket
import threading
import time
from pathlib import Path

import api
import catalog
import catalog_file
import jobs
import params as P
import pickplace
import wall
from test_serve import Running, running, storage, validate  # noqa: F401  (`running` is a fixture)

JSON = {"Content-Type": "application/json"}


def ask(r, method, path, body=None, schema=None, want=200, headers=None):
    text = json.dumps(body) if body is not None else None
    code, _, got = r.get(api.BASE + path, method=method, body=text, headers=JSON if headers is None else headers)
    assert code == want, (code, got)
    got = json.loads(got) if got else None
    if code >= 400:
        validate(got, "Error")
    elif schema:
        validate(got, schema)
    return got


def start(r, **request):
    return ask(r, "POST", "/jobs", request, "JobCreated", 201)["job_id"]


def refused(r, code, want=409, **request):
    got = ask(r, "POST", "/jobs", request, want=want)
    assert got["error"] == code, got
    return got.get("detail")


def job(r, job_id):
    return ask(r, "GET", f"/jobs/{job_id}", schema="Job")


def ended(r, job_id, seconds=60):
    end = time.monotonic() + seconds
    while "ended_at" not in (got := job(r, job_id)):
        assert time.monotonic() < end, (got, r.thread.machine.trace[-5:])
        time.sleep(0.02)
    return got


def waiting(r, job_id):
    end = time.monotonic() + 30
    while (got := job(r, job_id))["state"] != "waiting_for_person":
        assert "ended_at" not in got and time.monotonic() < end, (got, r.thread.machine.trace[-5:])
        time.sleep(0.02)
    return got


def ready(running, folder=None, calibrated=True, **kw):
    """Idle, with the camera calibrated on five of the eight cards and the retrieved tray emptied: three cards to file."""
    r = running(cards=True, **kw) if folder is None else running(folder, cards=True, **kw)
    r.until(lambda s: s["state"] == "idle")
    if calibrated:
        assert ended(r, start(r, kind="calibrate", what="camera"))["state"] == "finished"
        empty(r)
    return r


def test_over_http_a_new_machine_says_what_to_do_first_and_the_twin_s_demo_needs_nothing(running, tmp_path):
    """The twin starts as a machine calibrated at set-up (`hardware._twin`); without that record it is a new one (T-0426)."""
    r = running(tmp_path / "new", cards=True, before=lambda hw: hw.motion.offsets.clear())
    r.until(lambda s: s["state"] == "idle")
    assert "calibration_lost" not in r.status()["wall"]
    got = ask(r, "POST", "/jobs", {"kind": "intake"}, want=409)
    assert (got["error"], got["message"]) == ("wall_uncalibrated", jobs.NEVER_CALIBRATED)
    refused(r, "wall_uncalibrated", kind="calibrate", what="camera")          # the wall's comes first, as in the setup guide
    assert ended(r, start(r, kind="calibrate", what="full"))["state"] == "finished"
    refused(r, "camera_uncalibrated", kind="intake")
    assert ended(r, start(r, kind="calibrate", what="camera"))["state"] == "finished"
    r = running(tmp_path / "demo", cards=True)
    r.until(lambda s: s["state"] == "idle")
    assert ended(r, start(r, kind="calibrate", what="camera"))["state"] == "finished"


def empty(r):
    out = r.hw.motion.pockets[r.thread.machine.output]
    r.do(lambda m: (m.tray_opened(m.output), out.stack.clear(), m.tray_closed(m.output)))


class Held:
    """The machine's thread, stopped where `Machine.hook` says `name`, until `go`."""

    def __init__(self, r, name):
        self.r, self.there, self.free = r, threading.Event(), threading.Event()

        def hook(at):
            if at == name and not self.free.is_set():
                self.there.set()
                assert self.free.wait(60)
        r.do(lambda m: setattr(m, "hook", hook))

    def go(self):
        self.free.set()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.go()


# ---- the five kinds ------------------------------------------------------------------------------------------------------

def test_calibrate_the_camera_then_file_the_feed_tray(running):
    r = ready(running, calibrated=False)
    refused(r, "camera_uncalibrated", kind="intake")
    first = start(r, kind="calibrate", what="camera")
    got = ended(r, first)
    assert (got["state"], got["done"], got["total"], got["results"]) == ("finished", 5, 5, []) and "stopped_because" not in got
    empty(r)
    second = start(r, kind="intake")
    got = ended(r, second)
    assert (got["state"], got["stopped_because"], got["done"], got["total"]) == ("finished", "input_empty", 3, None)
    assert got["message"] == pickplace.FEED_EMPTY                  # the person is told what to look for (T-0346)
    assert {(x["outcome"], x["placed"]) for x in got["results"]} == {("name_only", "pocket")}         # no OCR here
    pockets = [x["pocket_id"] for x in got["results"]]
    assert pockets == r.do(lambda m: storage(m.db))[:3]            # spread evenly, nearest the tower first
    s = r.status()
    assert s["job"] is None and s["last_job"] == {k: got[k] for k in ("job_id", "kind", "state", "ended_at")} and s["state"] == "idle"
    listed = ask(r, "GET", "/jobs", schema="JobList")["jobs"]
    assert [x["job_id"] for x in listed] == [second, first] and listed[0] == got
    assert len(ask(r, "GET", "/jobs?limit=1", schema="JobList")["jobs"]) == 1
    for bad in ("0", "101", "-1", "x", "", "1.5", "%C2%B2"):
        assert ask(r, "GET", f"/jobs?limit={bad}", want=400)["error"] == "invalid"
    for method, path in (("GET", "/jobs/job-99"), ("POST", "/jobs/job-99/cancel"), ("POST", f"/jobs/{second}/cancel")):
        assert ask(r, method, path, want=404, headers={})["error"] == "not_found"


def test_a_job_homes_once_before_its_first_card(running):
    """T-0489: what a stall late in the last job left behind ends here; not again for each card, and not for an empty feed tray."""
    r = ready(running)
    sent, real = [], r.hw.motion.home

    def home():
        sent.append((r.thread.machine._job_id, len(r.hw.motion.pockets[r.thread.machine.input].stack)))
        real()
    r.do(lambda m: setattr(r.hw.motion, "home", home))
    first = start(r, kind="intake")
    assert ended(r, first)["done"] == 3
    assert sent == [(first, 3)]
    assert ended(r, start(r, kind="intake"))["stopped_because"] == "input_empty" and len(sent) == 1


def test_a_column_is_added_emptied_and_checked(running):
    r = ready(running)
    twin = r.hw.motion
    columns = r.status()["wall"]["columns"]
    adding = start(r, kind="add_column")
    waiting(r, adding)
    s = r.status()
    assert s["state"] == "waiting_for_person" and s["job"]["job_id"] == adding and s["counts"]["attention"] == 1
    twin.open_cover()
    r.until(lambda s: "opened_at" in s["covers"])
    twin.close_cover()
    twin.add_column()                                             # the twin's own person lifts and shuts the covers again
    got = ended(r, adding)
    assert (got["state"], got["results"]) == ("finished", [{"column": columns, "state": "ready"}]), got
    assert r.status()["wall"]["columns"] == columns + 1 and got["done"] == got["total"] == 16

    there = r.do(lambda m: [p for p in storage(m.db) if p in wall.column_pockets(columns)])[:2]
    r.do(lambda m: [m.intake(there[0]), m.intake(there[1]), m.intake(there[1])])
    cards = r.do(lambda m: m._cards(there[1])[::-1] + m._cards(there[0])[::-1])
    emptying = start(r, kind="empty_column", column=columns)
    waiting(r, emptying)                                          # empty and parked: the column can come off, and may stay on
    ask(r, "POST", f"/jobs/{emptying}/cancel", want=202, headers={})
    got = ended(r, emptying)
    assert (got["state"], got["done"], got["total"]) == ("cancelled", 3, 3) and about(got) == {"column": columns}
    s = r.status()
    assert s["wall"]["columns"] == columns + 1 and s["wall"]["counted"] and s["counts"]["attention"] == 0 and s["state"] == "idle"
    assert {x["card_id"] for x in got["results"]} == set(cards) and all(x["placed"] == "pocket" for x in got["results"])
    assert not {x["pocket_id"] for x in got["results"]} & set(wall.column_pockets(columns))
    assert ended(r, start(r, kind="check_columns"))["state"] == "finished"


def about(job) -> dict:
    return {name: job[name] for name in ("what", "column", "level") if name in job}


def test_the_wall_and_one_bin_are_calibrated(running):
    r = ready(running)
    for request, pockets in (({"what": "bin", "column": 1, "level": 0}, 6), ({"what": "full"}, len(r.hw.motion.pockets))):
        got = ended(r, start(r, kind="calibrate", **request))
        assert (got["state"], got["done"], got["total"]) == ("finished", pockets, pockets), got
        assert about(got) == request                              # any screen can say what was measured (T-0491)
    jobs = ask(r, "GET", "/jobs", schema="JobList")["jobs"]
    assert [about(j) for j in jobs if j["kind"] == "calibrate"][:3] == [{"what": "full"}, {"what": "bin", "column": 1, "level": 0}, {"what": "camera"}]
    assert about(ended(r, start(r, kind="check_columns"))) == {}


def test_a_calibration_that_stops_says_which_pocket(running):
    r = ready(running)
    r.do(lambda m: setattr(m, "calibrate", stopped))
    got = ended(r, start(r, kind="calibrate", what="full"))
    assert (got["state"], got["stopped_because"]) == ("failed", "calibration_stopped") and "pocket 9" in got["message"]


def test_a_pocket_two_millimetres_out_of_its_bins_place_stops_the_calibration_and_the_person_reads_where(running):
    """T-0483: it was read three times and then accepted. The job's own touches here, no stand-in for it."""
    r = ready(running)
    r.do(lambda m: r.hw.motion.misplaced.__setitem__(17, (0.0, 2.0)))
    got = ended(r, start(r, kind="calibrate", what="full"))
    assert (got["state"], got["stopped_because"]) == ("failed", "calibration_stopped"), got
    assert got["message"].startswith("pocket 17: ") and "column 2, bottom level, front row, the middle pocket" in got["message"]
    assert "Take that column's lid off" in got["message"]
    assert ask(r, "GET", "/calibration", schema="CalibrationRecord")["last_stop"]["pocket_id"] == 17
    r.do(lambda m: r.hw.motion.misplaced.pop(17))
    assert ended(r, start(r, kind="calibrate", what="full"))["state"] == "finished"


def test_a_stopped_calibration_names_a_place_in_the_apps_words():
    """`calibrate.place` (T-0483) against `where` in the app: a word changed there alone fails here."""
    app = (Path(__file__).resolve().parents[1] / "app" / "web" / "app.js").read_text()
    for words in ('"Top level" : "Bottom level"', '["left-hand", "middle", "right-hand"][w.k] + " pocket"', '"front row" : "back row"'):
        assert words in app, words


def stopped(pockets):
    import calibration
    raise calibration.CalibrationStopped(9, "no land within the reach")


# ---- one at a time, and what refuses a start --------------------------------------------------------------------------------

def test_a_second_job_is_refused_while_one_runs_and_two_at_once_start_one(running):
    r = ready(running)
    with Held(r, "carrying") as held:
        first = start(r, kind="intake")
        assert held.there.wait(30)
        began = time.monotonic()
        assert refused(r, "busy", kind="check_columns")["job"]["job_id"] == first
        s = r.status()
        assert s["state"] == "running" and s["job"]["state"] == "running" and s["job"]["feed_estimate"] == 2
        assert time.monotonic() - began < 5                       # with the machine's thread stopped: nothing waited for it
    ended(r, first)
    answers = []
    both = [threading.Thread(target=lambda: answers.append(r.get(api.BASE + "/jobs", method="POST", body='{"kind": "calibrate", "what": "full"}', headers=JSON)[0]))
            for _ in range(6)]
    go = threading.Event()                                        # the job that wins does not end before the last has asked
    real = r.hw.motion.cal_touch
    r.hw.motion.cal_touch = lambda *a, **k: (go.wait(30), real(*a, **k))[1]
    [t.start() for t in both], [t.join() for t in both]
    go.set()
    assert sorted(answers) == [201] + [409] * 5
    assert len(ask(r, "GET", "/jobs")["jobs"]) == 3


def test_what_refuses_a_start_and_nothing_moves(running):
    r = running()
    r.until(lambda s: s["state"] == "idle")
    twin, m = r.hw.motion, r.thread.machine
    refused(r, "no_card_data", kind="intake")
    for bad in ({}, {"kind": "dance"}, {"kind": ["intake"]}, {"kind": "retrieve"}, {"kind": "calibrate"},
                {"kind": "calibrate", "what": "bin", "column": 1}, {"kind": "calibrate", "what": "bin", "column": True, "level": 0},
                {"kind": "calibrate", "what": "bin", "column": 3, "level": 0}, {"kind": "empty_column", "column": 1},
                {"kind": "empty_column", "column": 3}, {"kind": "empty_column", "column": "2"}, []):
        code, _, body = r.get(api.BASE + "/jobs", method="POST", body=json.dumps(bad), headers=JSON)
        assert (code, json.loads(body)["error"]) == (400, "invalid"), bad
    for bad in ("", "{", "[" * 100_000, " " * (api.BODY_MAX + 1)):
        assert r.get(api.BASE + "/jobs", method="POST", body=bad, headers=JSON)[0] == 400
    seated = twin.trays[m.reject]
    twin.trays[m.reject] = P.TRAY_SEAT_TOLERANCE_MM + 5
    assert refused(r, "tray_open", kind="check_columns") == {"tray": "reject"}
    twin.trays[m.reject] = seated
    r.until(lambda s: s["state"] == "idle")
    twin.open_cover()
    refused(r, "cover_open", kind="check_columns")
    r.until(lambda s: "opened_at" in s["covers"])
    twin.close_cover()
    r.until(lambda s: s["wall"]["counted"] and s["state"] == "idle")
    r.do(lambda m: setattr(m, "state", "JAMMED"))
    refused(r, "needs_attention", kind="check_columns")
    r.do(lambda m: setattr(m, "state", "IDLE"))
    r.do(lambda m: m._fault("link_lost"))
    assert refused(r, "machine_fault", kind="check_columns") == {"cause": "link_lost"}
    assert ask(r, "GET", "/jobs", schema="JobList") == {"jobs": []}


def test_a_start_during_start_up_is_busy_with_no_job(running):
    counting, go = threading.Event(), threading.Event()

    def slow(hw):
        real = hw.motion.measure_wall
        hw.motion.measure_wall = lambda: (counting.set(), go.wait(30), real())[2]
    r = running(before=slow)
    try:
        assert counting.wait(20)
        assert refused(r, "busy", kind="check_columns") == {"job": None}
    finally:
        go.set()


def test_a_full_wall_or_reject_tray_ends_or_refuses_an_intake(running):
    r = ready(running)
    doubt = lambda m: [m._mark(p, "user") for p in storage(m.db)]
    settle = lambda m: [m._verify(p, "user") for p in storage(m.db)]

    def reject_one(m):
        with m.db:
            m.db.execute("UPDATE pocket SET capacity = 1 WHERE role = 'reject'")
            m._move(m._new_card(None, None), "intake", None, m.reject, "reject")
        catalog.rebuild_placement(m.db)
    r.do(doubt)
    refused(r, "wall_full", kind="intake")
    r.do(settle)
    r.do(reject_one)
    refused(r, "reject_tray_full", kind="intake")
    r.do(lambda m: (m.db.execute("UPDATE pocket SET capacity = 100 WHERE role = 'reject'"), m.db.commit()))
    with Held(r, "carrying") as held:
        going = start(r, kind="intake")
        assert held.there.wait(30)
        threading.Timer(0.3, held.go).start()
        r.do(doubt)                                               # runs between two cards
    got = ended(r, going)
    assert (got["state"], got["stopped_because"], got["done"]) == ("failed", "wall_full", 1)


# ---- a cancel, and a person's part ------------------------------------------------------------------------------------------

def test_a_cancel_ends_an_intake_after_the_card_in_hand(running):
    r = ready(running)
    with Held(r, "carrying") as held:
        going = start(r, kind="intake")
        assert held.there.wait(30)
        got = ask(r, "POST", f"/jobs/{going}/cancel", schema="Job", want=202, headers={})
        assert got["state"] == "running" and r.hw.motion.held
    got = ended(r, going)
    assert (got["state"], got["stopped_because"], got["done"]) == ("cancelled", "cancelled", 1)
    assert not r.hw.motion.held and r.status()["counts"]["stored"] == 1


def test_a_cancel_ends_a_calibration_at_the_next_pocket_and_add_a_column_at_once(running):
    r = ready(running)
    there, go = threading.Event(), threading.Event()
    real = r.hw.motion.cal_touch
    r.hw.motion.cal_touch = lambda *a, **k: (there.set(), go.wait(30), real(*a, **k))[2]
    going = start(r, kind="calibrate", what="full")
    assert there.wait(30)
    ask(r, "POST", f"/jobs/{going}/cancel", want=202, headers={})
    go.set()
    got = ended(r, going)
    assert got["state"] == "cancelled" and got["done"] < got["total"] and set(r.hw.motion.offsets.values()) == {(0.0, 0.0)}      # as it started
    adding = start(r, kind="add_column")
    waiting(r, adding)
    ask(r, "POST", f"/jobs/{adding}/cancel", want=202, headers={})
    assert ended(r, adding)["state"] == "cancelled"
    s = r.status()
    assert s["state"] == "idle" and s["wall"]["counted"] and s["counts"]["attention"] == 0
    assert ended(r, start(r, kind="check_columns"))["state"] == "finished"


def test_a_job_waits_for_a_tray_and_goes_on(running):
    r = ready(running)
    twin, reject = r.hw.motion, r.thread.machine.reject
    seated = twin.trays[reject]
    with Held(r, "at_dst_down") as held:
        going = start(r, kind="intake")
        assert held.there.wait(30)
        twin.trays[reject] = P.TRAY_SEAT_TOLERANCE_MM + 5
    waiting(r, going)
    assert r.status()["state"] == "tray_open"
    twin.trays[reject] = seated
    got = ended(r, going)
    assert (got["state"], got["done"]) == ("finished", 3)


def test_a_cover_opened_between_two_cards_pauses_the_job_until_it_is_answered(running):
    r = ready(running)
    with Held(r, "released") as held:
        going = start(r, kind="intake")
        assert held.there.wait(30)
        r.hw.motion.open_cover()
    waiting(r, going)
    assert r.status()["state"] == "waiting_for_person"
    r.hw.motion.close_cover()
    time.sleep(1.2)                                               # closing alone is no answer
    assert job(r, going)["state"] == "waiting_for_person"
    r.do(lambda m: m.cover_answered("nothing_moved"))             # its route comes with `/attention`
    got = ended(r, going)
    assert (got["state"], got["done"]) == ("finished", 3) and r.hw.motion.held == []


# ---- Stop now ----------------------------------------------------------------------------------------------------------------

def test_stop_now_cuts_into_a_cycle_with_a_card_held(running):
    """The machine's thread is stopped over the camera with a card on the cup. The answer, and the pump going off, do not
    wait for it. Afterwards the fault is `stopped`, the job has ended, and the card is a loose one for a person to find."""
    r = ready(running)
    with Held(r, "at_station") as held:
        going = start(r, kind="intake")
        assert held.there.wait(30) and r.hw.motion.held and r.hw.motion.pump
        assert ask(r, "POST", "/stop", want=202, headers={}) is None
        assert not r.hw.motion.held and not r.hw.motion.pump and r.hw.motion.state == "shutdown" and not held.free.is_set()
    got = ended(r, going)
    assert (got["state"], got["stopped_because"], got["done"]) == ("failed", "stopped", 0)
    s = r.until(lambda s: s["state"] == "fault")
    assert s["fault_cause"] == "stopped" and s["job"] is None and s["last_job"]["job_id"] == going
    assert refused(r, "machine_fault", kind="intake") == {"cause": "stopped"}
    r.do(lambda m: m.fault_cleared())
    assert r.status()["state"] == "waiting_for_person" and r.do(lambda m: m.state) == "LOOSE"
    refused(r, "needs_attention", kind="intake")
    r.do(lambda m: m.loose_resolved())
    got = ended(r, start(r, kind="intake"))
    assert (got["stopped_because"], got["done"]) == ("input_empty", 2)


def test_stop_now_is_accepted_in_every_state_and_after_a_cycles_last_command(running):
    r = ready(running)
    ask(r, "POST", "/stop", want=202, headers={})                 # idle
    assert r.until(lambda s: s["state"] == "fault")["fault_cause"] == "stopped"
    ask(r, "POST", "/stop", want=202, headers={})                 # in the fault
    r.do(lambda m: m.fault_cleared())
    r.until(lambda s: s["state"] == "idle")
    lift, last = r.hw.motion.lift, threading.Event()

    def stop_after_the_last_lift():
        lift()
        if r.hw.motion.events and r.thread.machine._inflight() and not r.hw.motion.held and not last.is_set():
            last.set()
            ask(r, "POST", "/stop", want=202, headers={})
    r.hw.motion.lift = stop_after_the_last_lift
    got = ended(r, start(r, kind="intake"))
    assert last.is_set() and got["stopped_because"] == "stopped"
    assert r.until(lambda s: s["state"] == "fault")["fault_cause"] == "stopped"


# ---- a restart ------------------------------------------------------------------------------------------------------------------

def test_ended_jobs_survive_a_restart_and_one_cut_by_a_power_cut_says_so(running, tmp_path):
    r = ready(running)
    done = ended(r, start(r, kind="check_columns"))
    held = Held(r, "at_dst_down")
    going = start(r, kind="intake")
    assert held.there.wait(30)
    copy = tmp_path / "after"                                     # the disk as the power cut left it: the thread never goes on
    copy.mkdir()
    for file in tmp_path.iterdir():
        if file.is_file() and file.name != "service.lock":
            (copy / file.name).write_bytes(file.read_bytes())
    (copy / "index").mkdir()
    for file in (tmp_path / "index").iterdir():
        (copy / "index" / file.name).write_bytes(file.read_bytes())
    r.hw.motion.power_loss()
    twin = r.hw.motion
    again = running(copy, before=lambda hw: (setattr(hw, "motion", twin), setattr(hw, "camera_settings", r.hw.camera_settings)))
    s = again.until(lambda s: s["state"] == "idle")
    got = job(again, going)
    assert (got["state"], got["stopped_because"]) == ("failed", "restarted") and "fault_cause" not in got
    assert got["done"] == 1 and got["results"][0]["placed"] == "pocket"        # recovery found it set down, and it counts
    assert job(again, done["job_id"]) == done and s["last_job"]["job_id"] == going and s["job"] is None
    held.free.set()


def test_a_job_left_in_a_fault_nobody_answered_is_a_fault(running, tmp_path):
    r = ready(running)
    r.hw.motion.fail_next("lift", "Lost communication with MCU 'mcu'")
    going = start(r, kind="intake")
    waiting(r, going)
    cause = r.status()["fault_cause"]
    r.close()
    db = catalog_file.open_catalog(tmp_path / "catalog.db", [])
    jobs.close_left_open(db)
    got = jobs.get(db, None, going)
    db.close()
    validate(got, "Job")
    assert (got["state"], got["stopped_because"], got["fault_cause"]) == ("failed", "fault", cause)


# ---- another web page (ICD-04 section 1, "Whose requests") -----------------------------------------------------------------------

def test_another_web_page_can_start_nothing_stop_nothing_and_read_nothing(running):
    r = running()
    r.until(lambda s: s["state"] == "idle")
    here, name, body = f"127.0.0.1:{r.port}", socket.gethostname().split(".")[0].lower(), '{"kind": "check_columns"}'

    def code(method, path, **headers):
        got = r.get(api.BASE + path, method=method, body=body if method == "POST" and path == "/jobs" else None,
                    headers={k.replace("_", "-"): v for k, v in headers.items()})
        return got[0], (json.loads(got[2]).get("error") if got[2] and got[0] >= 400 else None)
    # the browser names the other page
    for origin in ("http://evil.example", "https://127.0.0.1", f"https://{here}", "http://127.0.0.1", f"http://127.0.0.1:{r.port + 1}",
                   "null", "", f"http://{here}.evil.example", f"http://evil.example/{here}"):
        for method, path in (("POST", "/jobs"), ("POST", "/stop"), ("POST", "/jobs/job-1/cancel"), ("GET", "/status")):
            assert code(method, path, Origin=origin, Content_Type="application/json") == (403, "wrong_address"), origin
    # DNS rebinding: a JSON body, and an `Origin` that agrees with `Host`
    for host in ("evil.example", f"evil.example:{r.port}", f"{name}.evil.example", "localhost.evil.example", "127.0.0.1.evil.example", "",
                 f"{name}-x.local", f"{name}-2.evil.example", f"{name}-2.local.evil.example",
                 "127.0.0.1:x", "[::1", "127.1", "0x7f000001", "2130706433"):
        assert code("POST", "/jobs", Host=host, Origin=f"http://{host}", Content_Type="application/json") == (403, "wrong_address"), host
        assert code("GET", "/status", Host=host) == (403, "wrong_address"), host
    # a form on another page, from a browser that sends no `Origin`
    for kind in ("text/plain", "application/x-www-form-urlencoded", "multipart/form-data; boundary=x", "application/jsonx", "text/plain; application/json"):
        assert code("POST", "/jobs", Content_Type=kind) == (400, "invalid"), kind
        assert code("POST", "/stop", Content_Type=kind) == (400, "invalid"), kind
    assert code("POST", "/jobs") == (400, "invalid")                # no type at all
    assert ask(r, "GET", "/jobs") == {"jobs": []} and r.status()["state"] == "idle"
    # the machine's own page, by each of its names and by number
    for host in (here, "192.168.1.50", "192.168.1.50:8080", "[fe80::1]:8080", f"localhost:{r.port}", name, f"{name}.local", f"{name.upper()}.LOCAL.:8080",
                 f"{name}.home.arpa", f"{name}-2.local", f"{name}-2.local:{r.port}"):
        assert code("GET", "/status", Host=host)[0] == 200, host
    assert ended(r, ask(r, "POST", "/jobs", {"kind": "check_columns"}, want=201,
                        headers={"Content-Type": "application/json; charset=utf-8", "Origin": f"http://{here}"})["job_id"])["state"] == "finished"


def test_the_name_with_the_number_the_network_added_is_the_machines_own(monkeypatch):
    """T-0388. A second `card-catalog` on a network is announced as `card-catalog-2.local`."""
    def answers(host_name, asked):
        monkeypatch.setattr(api.socket, "gethostname", lambda: host_name)
        return api.own_page([asked], [f"http://{asked}"], api.own_names(["shelf.example.org"]))
    for asked in ("card-catalog", "card-catalog.local", "card-catalog-2", "card-catalog-3.local", "card-catalog-10.local", "Card-Catalog-2.LOCAL.",
                  *(f"card-catalog-2.{end}" for end in api.HOME_ENDINGS), "shelf.example.org"):
        assert answers("card-catalog", asked), asked
    for asked in ("card-catalog-x.local", "card-catalog-2x.local", "card-catalog-x2.local", "card-catalog-.local", "card-catalog-0.local",
                  "card-catalog-02.local", "card-catalog--2.local", "card-catalog-2-3.local", "card-catalog-\u0662.local", "card-catalog2.local",
                  "card-catalog-2.example.org", "card-catalog-2.com", "card-catalog-2.local.example.org", "card-catalog-2.locals",
                  "card-catalog-2xlocal", "card-catalog-2.local-2", "x-card-catalog-2.local", "x.card-catalog-2.local",
                  "card-2.local", "catalog-2.local", "other-2.local", "localhost-2.local", "shelf-2.example.org", "shelf-2.local", "shelfxexample.org"):
        assert not answers("card-catalog", asked), asked
    # a host name that has a number already: the network counts on from it
    for asked in ("cards-2.local", "cards-3.local", "cards-2-2.local"):
        assert answers("cards-2", asked), asked
    for asked in ("cards.local", "cards-x.local", "cards-3.example.org", "cards-2-x.local", "card-3.local"):
        assert not answers("cards-2", asked), asked


def test_a_name_given_to_the_service_is_its_own_and_two_hosts_are_none():
    names = api.own_names(["Cards.Example.org."])
    assert api.own_page(["cards.example.org"], ["http://cards.example.org"], names)
    assert api.own_page(["cards.example.org:80"], ["http://cards.example.org"], names)
    assert not api.own_page(["example.org"], [], names)
    assert not api.own_page([], [], names) and not api.own_page(["localhost", "evil.example"], [], names)
    assert not api.own_page(["localhost"], ["http://localhost", "http://evil.example"], names)
