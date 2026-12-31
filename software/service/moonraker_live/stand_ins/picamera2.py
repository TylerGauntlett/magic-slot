"""Stands for the camera's library in a bench script (T-0546): a picture is light while the simulated board has its LIGHTS output on
(BENCH_LIGHTS: file and byte)."""
import os

import numpy as np


def _lit() -> bool:
    path, at = os.environ["BENCH_LIGHTS"].rsplit(":", 1)
    with open(path, "rb") as f:
        f.seek(int(at))
        return f.read(1) != b"\0"


class _Request:
    def __init__(self, cam):
        self._cam, self._level = cam, 200 if _lit() else 10

    def make_array(self, _name):
        w, h = self._cam.config["main"]["size"]
        return np.full((h, w, 3), self._level, np.uint8)

    def get_metadata(self):
        return {"ExposureTime": self._cam.controls["ExposureTime"]}

    def release(self):
        pass


class Picamera2:
    camera_controls = ()

    def create_still_configuration(self, **config):
        return config

    def configure(self, config):
        self.config = config

    def camera_configuration(self):
        return self.config

    def set_controls(self, controls):
        self.controls = controls

    def start(self):
        pass

    def close(self):
        pass

    def capture_request(self, wait=True, flush=None):
        cam = self

        class Job:
            def get_result(self, timeout=None):
                return _Request(cam)
        return Job()
