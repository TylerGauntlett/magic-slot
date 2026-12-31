"""The photo station's camera on a Raspberry Pi: ADR-0008's `Picamera2Camera` (T-0396).

`capture()` returns one picture as ICD-06 section 1 has it: the whole sensor, 2592 x 4608 x 3, 8 bits, blue-green-red, autofocus
off, with the lens, exposure and gain last given to `set()`. It either returns such a picture or raises `CameraFailed` with a reason a
person can read, within `DEADLINE_S`. It never returns a doubtful one and never hangs. `recog.Vision` turns the error into a
`CaptureError`, and the service stops in `FAULT` (`sensor_failed`) with the card still on the cup (ICD-06, "When it fails", rule 2).

**How a card cycle cannot hang.** Everything that touches the camera runs on a thread of its own, and `capture()` waits for that thread
no longer than `DEADLINE_S`. After any failure the next capture closes the camera and opens it afresh. While a thread is still stuck
inside the driver no second one is started: the captures after it fail at once, until it comes back or the service is restarted.

**Which frame is taken.** The camera runs all the time between pictures, so the frame at hand may have been exposed before the lights came
on. `capture()` waits `LIGHTS_S`, then takes the first frame that began after that (`flush`).

**Where each name comes from.** Two sources, both read 2026-12-24:
- "manual": the Picamera2 manual, release 8,
  https://pip-assets.raspberrypi.com/categories/786-raspberry-pi-camera-module-3/documents/RP-008156-DS-2-picamera2-manual.pdf
- "source": `picamera2.py`, `request.py`, `job.py` and `controls.py` of Picamera2 0.3.39, https://pypi.org/project/picamera2/0.3.39/
libcamera's controls are described in https://git.libcamera.org/libcamera/pinchartl/libcamera.git/tree/src/libcamera/control_ids_core.yaml
("controls"). `NAMES` lists all of them; CI holds that list to the library on the Pi OS image (`python3 pi_camera.py --check`).

The library is imported when a `Picamera2Camera` is made, never when this module is.
"""
from __future__ import annotations

import inspect
import sys
import threading
import time
from dataclasses import dataclass, field

import numpy as np

SIZE = (4608, 2592)                    # the whole sensor, width x height (ICD-06 section 1)
# What the camera is set to until somebody calls `set()`: ICD-06 section 1's figures. B-001 part A measures the real ones.
DEFAULTS = {"px_per_mm": 30.1,         # [derived from assumed] ICD-06 section 1, "Field at the card": of a card the head holds, 2.5 mm up (T-0508)
            "exposure_us": 20000,      # [assumed] ICD-06 section 1, "Why polarisers"
            "gain": 1.0,               # [assumed] the same row
            "lens_position": 8.7}      # dioptres [derived] ICD-06 section 1, "Focus": 2.0 mm beyond a flat card, which the head bows (T-0508)
# What `for_height` works the scale and the focus out from, mm and px/mm (ICD-06 section 1; lanes/vision/station_geometry.py): all [derived from assumed].
FLAT_MM, FLAT_PX_PER_MM = 112.8, 30.73 # a flat card at the drawing's height: how far from the lens, and how large in the picture
HELD_MM = 2.5                          # a card the head holds is drawn up to the posts' tips, this much further: the scale is for there
FOCUS_MM = 2.0                         # the focus lies this far beyond a flat card
COLOUR_K = 4000                        # the station's strips (ICD-06 section 1, "Lights")
LIGHTS_S = 0.3                         # [assumed] Klipper answers `LIGHTS` when the pin's change is queued, not when it is made
LENS_S = 0.5                           # [assumed] for the lens to arrive, after the camera starts with a new position or is sent to one
FRAME_S = 5.0                          # [assumed] for one frame; the sensor gives about 14 a second at this size
DEADLINE_S = 15.0                      # [assumed] for a whole capture, opening included; under the 30 s a motion command gets
EXPOSURE_TOLERANCE = 0.05              # the sensor exposes whole lines, so it answers with a time near the one asked for

# Every name used of the library: {where: {name: the arguments it must take}}.
NAMES = {
    "Picamera2": {
        "create_still_configuration": ("main",),                        # manual 4.1
        "configure": ("camera_config",),                               # source
        "camera_configuration": (),                                    # source
        "set_controls": ("controls",),                                 # manual 5.1; while it runs they go with the next request (source)
        "start": (),                                                   # manual 3.4
        "close": (),                                                   # source
        "capture_request": ("wait", "flush"),                          # manual 6.4; source
    },
    "CompletedRequest": {"make_array": ("name",), "get_metadata": (), "release": ()},          # manual 6.4; source
    "Job": {"get_result": ("timeout",)},                               # manual 6.5; source
    "controls": {name: () for name in (                                # controls; LensPosition also manual 5.3
        "AfMode", "LensPosition", "AeEnable", "ExposureTime", "AnalogueGain", "AwbEnable", "ColourTemperature")},
}


class CameraFailed(RuntimeError):
    """No picture; the text says why."""


@dataclass
class Frame:
    """One picture, the shape of `simulation/camera/camera.py`'s: the service reads `image` only."""
    image: np.ndarray
    truth: dict = field(default_factory=dict)


def _library():
    from libcamera import controls  # noqa: PLC0415
    from picamera2 import Picamera2  # noqa: PLC0415
    return Picamera2, controls


class Picamera2Camera:
    """`hardware.Hardware(camera=cam, camera_settings=cam.settings)`. One thread at a time may call `capture()` (the machine's);
    `settings()` may be called from any, also during a capture."""

    def __init__(self, settings: dict | None = None):
        self._settings = dict(DEFAULTS)
        self.set(**(settings or {}))
        self._cam = None
        self._running: dict | None = None      # the settings the open camera was started with
        self._suspect = False                  # the last capture failed: open it afresh for the next
        self._worker: threading.Thread | None = None
        self._lib, self._why = None, None
        try:
            self._lib = _library()
        except Exception as err:               # noqa: BLE001  the rest of the service runs without a camera; `capture` says why
            self._why = f"the camera's library does not load ({type(err).__name__}: {err})"

    # ---- settings ----------------------------------------------------------------------------------------------------

    def settings(self) -> dict:
        """What the camera is set to (`station.CAMERA_KEYS`), without asking it."""
        return dict(self._settings)

    def set(self, **changes) -> None:
        """Used from the next capture on. ValueError for a name or a value that makes no sense; nothing is changed then."""
        for key, value in changes.items():
            if key not in DEFAULTS:
                raise ValueError(f"no camera setting {key!r}: one of {', '.join(DEFAULTS)}")
            # Zero exposure or gain would hand it back to the automatic exposure (controls).
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 < value < float("inf"):
                raise ValueError(f"{key} must be a number over 0, not {value!r}")
        self._settings = {**self._settings, **changes}

    @staticmethod
    def for_height(offset_mm: float) -> dict:
        """The scale of a card the head holds, and where the lens is expected to be sharpest on it, with the station's level `offset_mm`
        higher than drawn (ICD-05 3.11, `dz` of level 1). The lens stays where it is, so a higher card is smaller and further off (T-0547)."""
        return {"px_per_mm": FLAT_PX_PER_MM * FLAT_MM / (FLAT_MM + HELD_MM + offset_mm),
                "lens_position": 1000 / (FLAT_MM + FOCUS_MM + offset_mm)}

    # ---- a picture ---------------------------------------------------------------------------------------------------

    def capture(self) -> Frame:
        if self._lib is None:
            raise CameraFailed(self._why)
        if self._worker is not None and self._worker.is_alive():
            raise CameraFailed("the camera has not come back from an earlier picture; restart the service if this stays")
        box: dict = {}
        want = self.settings()

        def work():
            try:
                box["image"] = self._take(want)
            except BaseException as err:       # noqa: BLE001  it has nowhere else to go on this thread
                self._suspect = True
                box["error"] = err

        self._worker = threading.Thread(target=work, name="camera", daemon=True)
        self._worker.start()
        self._worker.join(DEADLINE_S)
        if "image" in box:
            return Frame(box["image"])
        if "error" not in box:
            self._suspect = True               # should it still come back, its picture is dropped and the camera opened afresh
            raise CameraFailed(f"the camera gave no picture within {DEADLINE_S:g} s")
        err = box["error"]
        if isinstance(err, CameraFailed):
            raise err
        raise CameraFailed(f"the camera failed ({type(err).__name__}: {err})") from err

    def close(self) -> None:
        """Let the camera go. The next `capture()` opens it again."""
        cam, self._cam, self._running = self._cam, None, None
        if cam is not None:
            cam.close()

    # ---- on the camera's thread --------------------------------------------------------------------------------------

    def _take(self, want: dict) -> np.ndarray:
        changed = None if self._running is None else {k for k in want if k != "px_per_mm" and self._running[k] != want[k]}
        if not self._suspect and changed == {"lens_position"}:         # the lens alone, as at a calibration: no need to open it again
            self._cam.set_controls({"LensPosition": float(want["lens_position"])})
            self._running = dict(want)
            time.sleep(LENS_S)
        elif self._suspect or changed is None or changed:              # (the scale is a number about the picture: the camera has no such setting)
            self._suspect = False              # first: `capture` may mark it again while this thread is stuck below
            self.close()
            self._open(want)
        time.sleep(LIGHTS_S)
        until = time.monotonic() + FRAME_S
        while True:
            image, exposed = self._frame(until)
            if abs(exposed - want["exposure_us"]) <= EXPOSURE_TOLERANCE * want["exposure_us"]:
                break
            if time.monotonic() >= until:
                raise CameraFailed(f"the camera exposes for {exposed:g} us, not the {want['exposure_us']:g} us it was set to")
        shape = (SIZE[1], SIZE[0], 3)
        if not isinstance(image, np.ndarray) or image.shape != shape or image.dtype != np.uint8:
            raise CameraFailed(f"the camera gave a broken picture: {getattr(image, 'shape', type(image).__name__)} "
                               f"{getattr(image, 'dtype', '')}, not {shape} uint8")
        return image

    def _open(self, want: dict) -> None:
        """Open and start with these settings. New ones, but for the lens's, mean opening again: a second `start()` of the same camera would lose the
        controls its configuration brought (source)."""
        picamera2, controls = self._lib
        cam = picamera2()                      # RuntimeError when no camera is connected (source)
        try:
            # "RGB888" is ordered blue, green, red (manual 4.2.2).
            cam.configure(cam.create_still_configuration(main={"size": SIZE, "format": "RGB888"}))
            got = cam.camera_configuration()["main"]
            if tuple(got["size"]) != SIZE or got["format"] != "RGB888":
                raise CameraFailed(f"this camera gives {tuple(got['size'])} {got['format']}, not {SIZE} RGB888: "
                                   "is it a Camera Module 3?")
            asked = {"AfMode": controls.AfModeEnum.Manual, "LensPosition": float(want["lens_position"]),
                     # The gain that comes back is not checked: the sensor's lowest may lie a little over 1, and is then the same every time.
                     "AeEnable": False, "ExposureTime": max(1, round(want["exposure_us"])), "AnalogueGain": float(want["gain"]),
                     # The automatic white balance would settle in the dark between two cards, then follow each card's colours.
                     "AwbEnable": False}
            # libcamera leaves it to each camera whether this may be set; where not, the colour gains stay as they were at the start.
            if "ColourTemperature" in cam.camera_controls:
                asked["ColourTemperature"] = COLOUR_K
            cam.set_controls(asked)            # before the start, so that the first frame has them (manual 5.1.2)
            cam.start()
        except BaseException:
            cam.close()
            raise
        self._cam, self._running = cam, dict(want)
        time.sleep(LENS_S)

    def _frame(self, until: float):
        """(picture, its exposure in us) of the first frame that begins after now."""
        job = self._cam.capture_request(wait=False, flush=True)
        try:
            request = job.get_result(timeout=max(0.1, until - time.monotonic()))
        except TimeoutError:
            raise CameraFailed(f"no frame from the camera in {FRAME_S:g} s: is its cable seated at both ends?") from None
        try:
            return request.make_array("main"), request.get_metadata()["ExposureTime"]
        finally:
            request.release()


def check_library() -> list[str]:
    """What of `NAMES` the installed library lacks, in words; empty when all is there. Needs the library and no camera."""
    from importlib import import_module  # noqa: PLC0415
    picamera2, controls = _library()
    where = {"Picamera2": picamera2, "CompletedRequest": import_module("picamera2.request").CompletedRequest,
             "Job": import_module("picamera2.job").Job, "controls": controls}
    wrong = []
    for owner, names in NAMES.items():
        for name, arguments in names.items():
            thing = getattr(where[owner], name, None)
            if thing is None:
                wrong.append(f"{owner}.{name} is missing")
                continue
            if arguments:
                takes = inspect.signature(thing).parameters
                wrong += [f"{owner}.{name} takes no {a!r}" for a in arguments if a not in takes]
    if not isinstance(inspect.getattr_static(picamera2, "camera_controls", None), property):
        wrong.append("Picamera2.camera_controls is not a property")
    if not hasattr(getattr(controls, "AfModeEnum", None), "Manual"):
        wrong.append("controls.AfModeEnum.Manual is missing")
    return wrong


if __name__ == "__main__":
    if sys.argv[1:] != ["--check"]:
        sys.exit("usage: pi_camera.py --check   (is the installed camera library the one this file was written for?)")
    problems = check_library()
    print("\n".join(problems) or "every name this file uses is in the installed library")
    sys.exit(1 if problems else 0)
