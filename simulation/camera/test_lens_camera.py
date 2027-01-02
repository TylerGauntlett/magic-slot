"""The twin's station camera with a lens that can be set (`camera.LensCamera`, T-0608). Run: python3 -m pytest simulation/camera -q

The whole calibration on it is `simulation/e2e/test_camera_calibration.py`."""
import pathlib
import sys

import cv2
import numpy as np
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / p) for p in ("simulation/camera", "software/recognition", "simulation/twin", "software/service", "lanes/vision", "lanes/mech")]

import bowed_focus  # noqa: E402
import camera as C  # noqa: E402
import params as P  # noqa: E402
import pi_camera  # noqa: E402
import synth  # noqa: E402
from twin import Twin  # noqa: E402

FEED, PX = 10, 0.5


@pytest.fixture(scope="module")
def images():
    recs, specs = synth.make_collection(2, seed=3)
    return {r["id"]: synth.render(**specs[r["id"]]) for r in recs}


def held(images, offset=0.0, seed=0):
    """A card of the feed tray over the lit camera, with level 1 travelling `offset` mm higher than drawn."""
    t = Twin(params=P.Params(faults=P.FaultRates(), touch_noise_mm=0.0), layout=P.ENCLOSED_LAYOUT)
    t.load(FEED, list(images))
    t.home()
    if offset:
        t.set_level_offset(t.station_position[2], offset)
    t.goto_pocket(FEED), t.touch(), t.grip(), t.lift(), t.goto_station(), t.lights(True)
    return t, C.LensCamera(t, images.get, seed=seed, scale=PX)


def sharpness(picture) -> float:
    H, W = picture.shape[:2]
    face = cv2.cvtColor(picture[H // 2 - 300:H // 2 + 300, W // 2 - 450:W // 2 + 450], cv2.COLOR_BGR2GRAY)
    return float(np.square(cv2.Laplacian(face, cv2.CV_32F)).mean())


def test_where_a_card_is_sharpest_is_what_bowed_focus_says_for_the_bent_card():
    """The model's figures, and the geometry: ICD-06's, the Pi's own and the camera's are one."""
    model = [bowed_focus.peak(synth.StationBow(b).height(bowed_focus.X)) for b in (0.0, 1.0, 2.0, 3.0, 4.3)]
    assert list(C.LensCamera.SHARPEST_MM) == pytest.approx(model, abs=0.051)
    assert C.LensCamera.FLAT_MM == pi_camera.FLAT_MM == pytest.approx(bowed_focus.G.D) and C.LensCamera.HELD_MM == pi_camera.HELD_MM


@pytest.mark.parametrize("offset", [-2.0, 0.0, 0.9])
def test_the_picture_is_sharpest_at_that_distance_and_less_so_the_further_from_it(images, offset):
    t, cam = held(images, offset)
    first = cam.capture()
    best = C.LensCamera.FLAT_MM + offset + first.truth["sharpest_mm"]
    value = {}
    for off in (-6, -4, -2, 0, 2, 4, 6):
        cam.set(lens_position=1000 / (best + off))
        value[off] = sharpness(cam.capture().image)
    for near, far in ((0, 2), (2, 4), (4, 6)):
        assert value[near] > 1.02 * value[far] and value[-near] > 1.02 * value[-far], value


@pytest.mark.parametrize("offset", [-2.0, 0.9])
def test_the_card_is_as_large_as_the_scale_for_its_height_says(images, offset):
    """What the camera draws at level 1's offset, and what the service is told of it, agree: 2 % apart between the two offsets."""
    _, cam = held(images, offset)
    told = cam.for_height(offset)["px_per_mm"]
    assert told == pytest.approx(pi_camera.Picamera2Camera.for_height(offset)["px_per_mm"] * PX)
    corners = C.card_outline_px(cam.capture().truth["pose"], PX)
    assert np.linalg.norm(corners[1] - corners[0]) / C.CARD_MM[0] == pytest.approx(told, rel=0.003)


def test_one_visit_holds_the_card_and_the_light_still_and_the_next_does_not(images):
    t, cam = held(images)
    a, b = cam.capture(), cam.capture()
    assert a.truth["pose"] == b.truth["pose"] and a.truth["visit"] == b.truth["visit"]
    assert abs(a.image.mean() - b.image.mean()) < 0.1 and not np.array_equal(a.image, b.image)        # only the noise is new
    t.goto_station()
    assert cam.capture().truth["pose"] != a.truth["pose"]
    again = held(images)[1].capture()
    assert np.array_equal(again.image, a.image)                   # the same seed, the same bytes


def test_a_second_picture_and_the_lenss_way_take_their_time_and_the_first_is_in_the_arrival(images):
    t, cam = held(images)
    def took(**changes):
        before = t.clock_s
        cam.set(**changes)
        cam.capture()
        return pytest.approx(t.clock_s - before)
    assert took() == 0.0
    assert took() == P.PICTURE_AGAIN_S
    assert took(lens_position=8.5) == P.PICTURE_AGAIN_S + P.LENS_MOVE_S
    assert took(lens_position=8.5, gain=1.0) == P.PICTURE_AGAIN_S
    t.goto_station()
    assert took() == 0.0 and t.time_by["focus"] == pytest.approx(3 * P.PICTURE_AGAIN_S + P.LENS_MOVE_S)


def test_a_dark_station_is_dark_an_empty_one_shows_no_card_and_a_wrong_setting_is_refused(images):
    t, cam = held(images)
    t.lights(False)
    dark = cam.capture()
    assert dark.truth["printing"] is None and dark.image.mean() < 10
    t.lights(True)
    t.held.clear()
    empty = cam.capture()
    assert empty.truth["pose"] is None and empty.image.mean() > 50
    with pytest.raises(ValueError, match="shutter"):
        cam.set(shutter=1)
    assert cam.settings()["lens_position"] == pi_camera.DEFAULTS["lens_position"]


@pytest.mark.parametrize("sigma", [0.1, 0.25, 0.5, 1.5])
def test_the_fine_blur_has_the_width_it_is_asked_for(sigma):
    dot = np.zeros((41, 41), np.float32)
    dot[20, 20] = 1.0
    out = C.blurred(dot, sigma)
    at = np.arange(41) - 20
    assert out.sum() == pytest.approx(1.0, abs=1e-5) and (out.sum(axis=0) * at ** 2).sum() == pytest.approx(sigma ** 2, rel=1e-3)
