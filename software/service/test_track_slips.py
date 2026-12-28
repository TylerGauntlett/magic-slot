"""A stalled track motor, over HTTP (T-0390; STATE_MACHINE.md section 15): who calibrates, when, and what the person is told.
The machine's own part is in `test_pickplace.py`."""
import calibration
import jobs
import pickplace
import station
from test_jobs import ask, ended, job, ready, refused, start
from test_serve import running  # noqa: F401  (a fixture)


def calibrated(running, **kw):
    r = ready(running, **kw)
    assert ended(r, start(r, kind="calibrate", what="full"))["state"] == "finished"
    assert "calibration_lost" not in r.status()["wall"]
    return r


def stall(r):
    """The cart jammed at some time, and a `HOME` has just counted it."""
    r.do(lambda m: (setattr(r.hw.motion, "track_slips", r.hw.motion.track_slips + 1), m._home()))


def newest(r):
    return ask(r, "GET", "/jobs", schema="JobList")["jobs"][0]


def begun(r, before):
    """The job the service has begun by itself since `before`, ended."""
    r.until(lambda s: newest(r)["job_id"] != before)
    return ended(r, newest(r)["job_id"])


def broken(r):
    """Every calibration stops at pocket 9 until the function returned is called."""
    def stops(pockets):
        raise calibration.CalibrationStopped(9, "still wrong")
    real = r.do(lambda m: (m.calibrate, setattr(m, "calibrate", stops))[0])
    return lambda: r.do(lambda m: setattr(m, "calibrate", real))


def test_with_no_job_running_the_service_calibrates_as_a_job_of_its_own(running):
    r = calibrated(running)
    before = newest(r)["job_id"]
    stall(r)
    got = begun(r, before)
    assert (got["kind"], got["state"], got["done"], got["total"]) == ("calibrate", "finished", got["total"], len(r.hw.motion.pockets))
    assert got["what"] == "full"
    assert "calibration_lost" not in r.status()["wall"]
    assert ended(r, start(r, kind="intake"))["done"] == 3 and newest(r)["kind"] == "intake"


def test_a_job_waits_for_the_calibration_and_goes_on(running):
    r = calibrated(running)
    seen = []

    def hook(at):
        if at == "released" and not seen:
            r.hw.motion.track_slips += 1
            r.thread.machine.must_home = True                    # any reason to home: the next card's cycle finds it
    r.do(lambda m: setattr(m, "hook", hook))
    real = r.do(lambda m: m.calibrate)
    r.do(lambda m: setattr(m, "calibrate", lambda pockets: (seen.append((pockets, r.status())), real(pockets))))
    got = ended(r, start(r, kind="intake"))
    assert (got["state"], got["done"], got["total"], got["stopped_because"]) == ("finished", 3, None, "input_empty")
    (pockets, status), = seen
    assert pockets is None and status["state"] == "running" and status["job"]["kind"] == "intake"
    lost = status["wall"]["calibration_lost"]
    assert (lost["cause"], lost["waits_for_person"]) == ("track_stalled", False)
    assert "calibration_lost" not in r.status()["wall"] and newest(r)["kind"] == "intake"


def test_after_two_tries_of_its_own_every_job_that_moves_cards_asks_for_a_calibration(running):
    r = calibrated(running)
    mended, before = broken(r), newest(r)["job_id"]
    stall(r)
    r.until(lambda s: s["job"] is None and s["wall"].get("calibration_lost", {}).get("waits_for_person"))
    own = ask(r, "GET", "/jobs", schema="JobList")["jobs"][:3]
    assert [(j["kind"], j.get("stopped_because")) for j in own[:2]] == [("calibrate", "calibration_stopped")] * 2 and own[2]["job_id"] == before
    for request in ({"kind": "intake"}, {"kind": "calibrate", "what": "camera"}, {"kind": "retrieve", "wanted": [{"name": "x", "count": 1}]}):
        refused(r, "wall_uncalibrated", **request)
    mine = ended(r, start(r, kind="calibrate", what="full"))
    assert mine["stopped_because"] == "calibration_stopped" and "pocket 9" in mine["message"]
    for _ in range(5):                                           # the person's own that failed is not followed by the service's
        r.do(lambda m: None)
    assert newest(r)["job_id"] == mine["job_id"]
    mended()
    assert ended(r, start(r, kind="calibrate", what="full"))["state"] == "finished"
    assert ended(r, start(r, kind="intake"))["done"] == 3


def test_a_job_ends_when_the_wall_cannot_be_calibrated_under_it(running):
    r = calibrated(running)
    broken(r)

    def hook(at):
        if at == "released":
            r.do_once()
    r.do_once = lambda: (setattr(r.hw.motion, "track_slips", 1), setattr(r.thread.machine, "must_home", True))
    r.do(lambda m: setattr(m, "hook", hook))
    got = ended(r, start(r, kind="intake"))
    assert (got["state"], got["stopped_because"], got["done"]) == ("failed", "wall_uncalibrated", 1) and "pocket 9" in got["message"]
    assert r.status()["wall"]["calibration_lost"]["waits_for_person"] and newest(r)["job_id"] == got["job_id"]


def test_a_cancelled_calibration_is_not_begun_again_by_the_service(running):
    r = calibrated(running)
    before = newest(r)["job_id"]
    hold = r.do(lambda m: m.calibrate)

    def cancels(pockets):
        assert r.service.machine_thread.jobs.cancel(r.service.machine_thread.jobs.job_id)
        hold(pockets)
    r.do(lambda m: setattr(m, "calibrate", cancels))
    stall(r)
    got = begun(r, before)
    assert (got["kind"], got["state"]) == ("calibrate", "cancelled")
    for _ in range(5):
        r.do(lambda m: None)
    assert newest(r)["job_id"] == got["job_id"] and r.status()["wall"]["calibration_lost"]["waits_for_person"]
    refused(r, "wall_uncalibrated", kind="intake")


def test_the_motor_that_stalls_after_every_calibration_ends_the_job_with_what_to_look_for(running):
    r = calibrated(running)

    def hook(at):
        if at == "released":
            r.hw.motion.track_slips += 1
            r.thread.machine.must_home = True
    r.do(lambda m: setattr(m, "hook", hook))
    got = ended(r, start(r, kind="intake"))
    assert (got["stopped_because"], got["message"], got["done"]) == ("wall_uncalibrated", jobs.STALLED_AGAIN, 1 + pickplace.CAL_TRIES)
    assert job(r, got["job_id"]) == got


def test_calibrating_the_wall_again_leaves_the_cameras_calibration_in_use(running):
    """Each full calibration measures the station's level afresh, a few hundredths of a millimetre off: not another height."""
    r = ready(running)
    r.do(lambda m: setattr(r.hw.motion.params, "touch_noise_mm", 0.05))
    for _ in range(2):
        assert ended(r, start(r, kind="calibrate", what="full"))["state"] == "finished"
        dz = r.do(lambda m: m._station_level_dz())
        assert 0 < abs(dz) < station.LEVEL_SAME_MM and r.status()["camera"]["calibrated"]
    assert ended(r, start(r, kind="intake"))["done"] == 3
    r.do(lambda m: m._level_sent(1, dz - 2 * station.LEVEL_SAME_MM))
    assert r.status()["camera"]["changed"] == ["level_offset_mm"]
