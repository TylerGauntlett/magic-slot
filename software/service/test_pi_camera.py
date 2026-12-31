"""`pi_camera.py` against a stand-in for Picamera2 and libcamera (T-0396). The stand-in has the library's names, arguments and errors
as Picamera2 0.3.39's source has them; `pi_camera.py --check` holds the names to the real library on the Pi OS image (`service install`).
What only a camera can show is B-001's: that the picture is sharp, lit and the right way round in colour."""
import subprocess
import sys
import threading
import time
import types
from pathlib import Path

import numpy as np
import pytest

import hardware
import motion
import pi_camera
import station

HERE = Path(__file__).resolve().parent
SHAPE = (2592, 4608, 3)


class Camera:
    """What is plugged in, and every `Picamera2` made for it."""

    def __init__(self):
        self.there, self.size, self.settable = True, None, {"ColourTemperature"}
        self.opened, self.open_now, self.controls = 0, 0, []
        self.image = np.zeros(SHAPE, np.uint8)
        self.exposures = []                    # what the next frames were exposed for, before the asked one
        self.frames = True                     # False: no frame ever comes
        self.hold = None                       # an Event the driver waits for inside `start`
        self.held = 0                          # requests not given back
        self.flushed = []
        self.moved = []                        # what was set on a camera that runs


@pytest.fixture
def cam(monkeypatch):
    c = Camera()

    class Request:
        def __init__(self, exposure):
            self.exposure = exposure
            c.held += 1

        def make_array(self, name):
            assert name == "main"
            if isinstance(c.image, Exception):
                raise c.image
            return c.image

        def get_metadata(self):
            return {"ExposureTime": self.exposure}

        def release(self):
            c.held -= 1

    class Job:
        def __init__(self, result):
            self.result = result

        def get_result(self, timeout=None):
            if self.result is None:
                assert timeout is not None, "would wait for ever"
                time.sleep(timeout)
                raise TimeoutError
            return self.result

    class Picamera2:
        def __init__(self):
            if not c.there:
                raise RuntimeError('No camera number 0 found - use "rpicam-hello --list-cameras" to check connected cameras')
            assert c.open_now == 0, "opened twice"
            c.opened, c.open_now, self.open, self.asked = c.opened + 1, c.open_now + 1, True, None
            self.started = False

        @property
        def camera_controls(self):
            return {k: (0, 1, 0) for k in {"AfMode", "LensPosition", "AeEnable", "ExposureTime", "AnalogueGain", "AwbEnable"} | c.settable}

        def create_still_configuration(self, main={}):
            return {"main": dict(main)}

        def configure(self, camera_config=None):
            self.config = {"main": {**camera_config["main"], **({"size": c.size} if c.size else {})}}

        def camera_configuration(self):
            return self.config

        def set_controls(self, controls):
            assert set(controls) <= set(self.camera_controls), "Control is not advertised by libcamera"
            if self.started:
                c.moved.append(controls)
                self.asked = {**self.asked, **controls}
            else:
                self.asked = controls

        def start(self):
            if c.hold:
                c.hold.wait(20)
            c.controls.append(self.asked)
            self.started = True

        def capture_request(self, wait=None, signal_function=None, flush=None):
            assert wait is False
            c.flushed.append(flush)
            if not c.frames:
                return Job(None)
            return Job(Request(c.exposures.pop(0) if c.exposures else self.asked["ExposureTime"] - 9))

        def close(self):
            if self.open:
                self.open, c.open_now = False, c.open_now - 1

    controls = types.SimpleNamespace(AfModeEnum=types.SimpleNamespace(Manual="manual"))
    monkeypatch.setitem(sys.modules, "picamera2", types.SimpleNamespace(Picamera2=Picamera2))
    monkeypatch.setitem(sys.modules, "libcamera", types.SimpleNamespace(controls=controls))
    for name, seconds in (("LIGHTS_S", 0), ("LENS_S", 0), ("FRAME_S", 0.2), ("DEADLINE_S", 5)):
        monkeypatch.setattr(pi_camera, name, seconds)
    return c


def test_a_picture_is_the_whole_sensor_in_blue_green_red_with_the_settings_as_last_set(cam):
    cam.image[..., 0] = 200
    a = pi_camera.Picamera2Camera({"lens_position": 9.1})
    assert cam.opened == 0
    frame = a.capture()
    assert frame.image.shape == SHAPE and frame.image.dtype == np.uint8 and frame.image[0, 0].tolist() == [200, 0, 0]
    assert cam.controls == [{"AfMode": "manual", "LensPosition": 9.1, "AeEnable": False, "ExposureTime": 20000, "AnalogueGain": 1.0,
                             "AwbEnable": False, "ColourTemperature": 4000}]
    a.capture()
    assert cam.opened == 1 and cam.flushed == [True, True] and cam.held == 0     # kept open; only frames begun after the call
    a.set(exposure_us=15000, gain=2)
    assert a.settings() == {"px_per_mm": 30.1, "exposure_us": 15000, "gain": 2, "lens_position": 9.1}
    a.capture()
    assert cam.open_now == 1 and cam.controls[-1]["ExposureTime"] == 15000 and cam.controls[-1]["AnalogueGain"] == 2.0
    a.close()
    assert cam.open_now == 0


def test_the_lens_alone_is_moved_on_the_open_camera_and_the_scale_touches_it_not_at_all(cam):
    """A sweep (T-0547) takes seven pictures of a held card: opening the camera for each would cost more than the pictures."""
    a = pi_camera.Picamera2Camera()
    a.capture()
    a.set(lens_position=8.45)
    a.capture()
    assert cam.opened == 1 and cam.moved == [{"LensPosition": 8.45}]
    a.set(px_per_mm=29.9)
    a.capture()
    assert cam.opened == 1 and len(cam.moved) == 1
    a.set(lens_position=8.6, gain=2.0)                         # with anything else it is opened afresh
    a.capture()
    assert cam.opened == 2 and cam.controls[-1]["LensPosition"] == 8.6 and len(cam.moved) == 1
    cam.frames = False
    with pytest.raises(pi_camera.CameraFailed):
        a.capture()
    cam.frames = True
    a.set(lens_position=8.7)                                   # and after a failure too
    a.capture()
    assert cam.opened == 3 and cam.controls[-1]["LensPosition"] == 8.7 and len(cam.moved) == 1


def test_settings_are_the_keys_a_calibration_is_held_to_and_nonsense_changes_nothing(cam):
    a = pi_camera.Picamera2Camera()
    assert tuple(a.settings()) == station.CAMERA_KEYS
    for bad in ({"shutter": 1}, {"gain": 0}, {"exposure_us": -1}, {"lens_position": "9"}, {"gain": float("nan")}, {"gain": True},
                {"exposure_us": 100, "gain": 0}):
        with pytest.raises(ValueError):
            a.set(**bad)
    assert a.settings() == pi_camera.DEFAULTS
    a.settings()["gain"] = 5
    assert a.settings()["gain"] == 1.0


def test_a_camera_that_cannot_be_given_a_colour_temperature_still_takes_pictures(cam):
    cam.settable = set()
    pi_camera.Picamera2Camera().capture()
    assert cam.controls[0]["AwbEnable"] is False and "ColourTemperature" not in cam.controls[0]


def test_a_frame_with_another_exposure_is_passed_over_and_one_that_never_comes_right_is_a_failure(cam):
    a = pi_camera.Picamera2Camera()
    cam.exposures = [60000, 33000]
    a.capture()
    assert len(cam.flushed) == 3 and cam.held == 0
    cam.exposures = [60000] * 10**6
    with pytest.raises(pi_camera.CameraFailed, match="60000 us, not the 20000 us"):
        a.capture()
    assert cam.held == 0


@pytest.mark.parametrize("fault, reason", [
    (lambda c: setattr(c, "there", False), "No camera number 0 found"),
    (lambda c: setattr(c, "size", (2304, 1296)), "Camera Module 3"),
    (lambda c: setattr(c, "image", None), "broken picture"),
    (lambda c: setattr(c, "image", np.zeros((1296, 2304, 3), np.uint8)), "broken picture"),
    (lambda c: setattr(c, "image", np.zeros(SHAPE, np.uint16)[:]), "broken picture"),
    (lambda c: setattr(c, "image", OSError("no buffer")), "OSError: no buffer"),
    (lambda c: setattr(c, "frames", False), "no frame"),
])
def test_a_camera_that_fails_says_why_and_is_opened_afresh_for_the_next_picture(cam, fault, reason):
    a = pi_camera.Picamera2Camera()
    a.capture()
    good, opened = dict(vars(cam)), cam.opened
    fault(cam)
    if not cam.there or cam.size:
        a.close()                              # these show when the camera is opened
    with pytest.raises(pi_camera.CameraFailed, match=reason):
        a.capture()
    assert cam.held == 0
    cam.there, cam.size, cam.image, cam.frames = (good[k] for k in ("there", "size", "image", "frames"))
    assert a.capture().image.shape == SHAPE
    assert cam.opened > opened and cam.open_now == 1


def test_a_driver_that_hangs_ends_the_wait_and_is_not_asked_again_until_it_comes_back(cam, monkeypatch):
    monkeypatch.setattr(pi_camera, "DEADLINE_S", 0.2)
    cam.hold = threading.Event()
    a = pi_camera.Picamera2Camera()
    began = time.monotonic()
    with pytest.raises(pi_camera.CameraFailed, match="no picture within"):
        a.capture()
    with pytest.raises(pi_camera.CameraFailed, match="has not come back"):
        a.capture()
    assert time.monotonic() - began < 2 and cam.opened == 1
    assert a.settings() == pi_camera.DEFAULTS  # answered meanwhile
    cam.hold.set()
    a._worker.join(5)
    monkeypatch.setattr(pi_camera, "DEADLINE_S", 5)
    assert a.capture().image.shape == SHAPE and cam.opened == 2 and cam.open_now == 1


def test_the_service_sees_a_failed_picture_as_the_camera_failing_never_as_a_card(cam, tmp_path):
    """ICD-06 "When it fails", rule 2: `SensorError("camera")`, which ends in `FAULT` with the card held."""
    cam.there = False
    a = pi_camera.Picamera2Camera()
    s = station.Station(a, None, a.settings, tmp_path)
    with pytest.raises(motion.SensorError, match="No camera number 0 found") as e:
        s.capture()
    assert motion.fault_cause(e.value) == "sensor_failed"
    cam.there = True
    assert s.capture().shape == SHAPE


def test_without_the_library_the_adapter_is_made_and_every_picture_says_so(monkeypatch):
    monkeypatch.setitem(sys.modules, "picamera2", None)      # import raises ImportError
    monkeypatch.setitem(sys.modules, "libcamera", None)
    a = pi_camera.Picamera2Camera()
    with pytest.raises(pi_camera.CameraFailed, match="library does not load"):
        a.capture()


def test_importing_the_module_does_not_import_the_library():
    code = "import sys, pi_camera, hardware; print([m for m in ('picamera2', 'libcamera') if m in sys.modules])"
    assert subprocess.run([sys.executable, "-c", code], cwd=HERE, capture_output=True, text=True, check=True).stdout.strip() == "[]"


def test_the_camera_is_no_longer_missing_on_a_pi():
    assert not [part for part in hardware.MISSING_ON_A_PI if "amera" in part]
