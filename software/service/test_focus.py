"""The photo station's scale and focus follow the machine at "Calibrate the camera", and both outlive a restart (T-0547; ICD-06 section 1).

The cards are drawn as the head holds them, bent, seen from the lens and out of focus (`synth.StationBow`); where the lens should stop comes
from `lanes/vision/bowed_focus.py`, the file ICD-06's row "Focus" quotes. How a real lens and a real card behave is B-001's and B-002's.
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / p) for p in ("software/recognition", "lanes/vision", "lanes/mech")]
import numpy as np  # noqa: E402

import bowed_focus  # noqa: E402
import focus  # noqa: E402
import params as P  # noqa: E402
import pi_camera  # noqa: E402
import recog  # noqa: E402
import station  # noqa: E402
import synth  # noqa: E402
from pickplace import Machine, Stop  # noqa: E402
from twin import MotionError, Twin  # noqa: E402

INPUT, OUTPUT = 10, 11
BOWS = (0.0, 1.0, 2.0, 3.0, 4.3)               # mm, one a card: from not bent to as far as the head can bend one
DRAWN: dict = {}                               # {(card, focus, a pixel of it): picture}: every machine here holds the same cards in the same way
FRAME = (int(synth.MH * 1.3), int(synth.MW * 1.35))
SMALLER = synth.PX_PER_MM / pi_camera.FLAT_PX_PER_MM     # the drawn picture against the sensor's


class Held(synth.StationBow):
    """`StationBow` with the lens's own blur (`bowed_focus.LENS_PX`), which no focus takes away."""
    def sigma_mm(self, height_mm):
        return np.hypot(super().sigma_mm(height_mm), bowed_focus.LENS_PX / pi_camera.FLAT_PX_PER_MM)


def beyond(dioptres, offset=0.0):
    """mm beyond a flat card at the station's height."""
    return 1000 / dioptres - pi_camera.FLAT_MM - offset


class Lens:
    """The station's camera on the twin: `pi_camera.py`'s settings and its `for_height`, and a picture that is only sharp where the lens is
    set. `offset`: how much higher than drawn the level really stands."""

    def __init__(self, twin, images, offset=0.0):
        self.twin, self.images, self.offset = twin, images, offset
        self.now = {**pi_camera.DEFAULTS, "px_per_mm": pi_camera.DEFAULTS["px_per_mm"] * SMALLER}
        self.shots, self.during = [], lambda: None

    def settings(self):
        return dict(self.now)

    def set(self, **changes):
        assert set(changes) <= set(self.now)
        self.now = {**self.now, **changes}

    def for_height(self, offset):
        out = pi_camera.Picamera2Camera.for_height(offset)
        return {**out, "px_per_mm": out["px_per_mm"] * SMALLER}

    def capture(self):
        self.during()
        card = self.twin.visible_printing()
        self.shots.append((card, self.now["lens_position"]))
        n = 0 if card is None else list(self.images).index(card)
        focus_mm = round(beyond(self.now["lens_position"], self.offset), 4)
        master = self.images[card] if card else next(iter(self.images.values()))
        key = (card, focus_mm if card else None, int(master[700, 500].sum()))
        if key not in DRAWN:
            photo, empty, _ = synth.station_photo(master, np.random.default_rng(n), bow=Held(BOWS[n % 5], focus_mm=focus_mm), frame=FRAME)
            DRAWN[key] = photo if card else empty
        return pi_camera.Frame(DRAWN[key].copy())


@pytest.fixture(scope="module")
def images():
    recs, specs = synth.make_collection(5, seed=5)
    yield {r["id"]: synth.render(**specs[r["id"]]) for r in recs}
    DRAWN.clear()


def machine(images, folder, db=None, twin=None, offset=0.0, cards=None):
    if twin is None:
        twin = Twin(params=P.Params(faults=P.FaultRates(), touch_noise_mm=0.0), layout=P.ENCLOSED_LAYOUT)
        twin.load(INPUT, list(images) if cards is None else cards)
    cam = Lens(twin, images, offset)
    m = Machine(twin, db, station=station.Station(cam, None, cam.settings, folder, use_ocr=False))
    return twin, m, cam


def feed_again(twin, m, images):
    for pocket in (OUTPUT, INPUT):
        m.tray_opened(pocket)
    twin.pockets[OUTPUT].stack.clear()
    twin.pockets[INPUT].stack.clear()
    twin.load(INPUT, list(images))
    for pocket in (OUTPUT, INPUT):
        m.tray_closed(pocket)


# ---- the scale -------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("offset, scale, dioptres", [(-2.0, 30.59, 8.87), (0.0, 30.06, 8.71), (0.9, 29.83, 8.64)])
def test_the_scale_and_the_expected_focus_follow_level_1s_offset(offset, scale, dioptres):
    got = pi_camera.Picamera2Camera.for_height(offset)
    assert got["px_per_mm"] == pytest.approx(30.73 * 112.8 / (115.3 + offset)) == pytest.approx(scale, abs=0.005)
    assert got["lens_position"] == pytest.approx(dioptres, abs=0.005)            # ICD-06 section 1's 8.9 to 8.6


def test_the_figures_are_the_stations_and_the_defaults_are_those_of_the_drawing():
    G, bow = bowed_focus.G, synth.StationBow
    assert pi_camera.FLAT_MM == pytest.approx(G.D) and pi_camera.FLAT_PX_PER_MM == pytest.approx(G.px_per_mm(G.D), abs=0.005)
    assert pi_camera.HELD_MM == bow().held_mm and pi_camera.FOCUS_MM == bowed_focus.FOCUS
    drawn = pi_camera.Picamera2Camera.for_height(0.0)
    assert {k: round(v, 1) for k, v in drawn.items()} == {k: pi_camera.DEFAULTS[k] for k in station.TUNED_KEYS}


# ---- one card's sweep ------------------------------------------------------------------------------------------------

def swept(curve, first=8.7):
    s = focus.Sweep(first, curve(first))
    asked = []
    while (p := s.next()) is not None:
        asked.append(p)
        s.add(p, curve(p))
    return s.peak(), asked


def test_a_sweep_goes_on_past_its_range_only_while_the_picture_still_gets_sharper():
    def at(best):
        return lambda p: 100 / (1 + ((p - best) / 0.3) ** 2) ** 2 + 5
    for best in (8.70, 8.65, 8.76, 8.4):
        peak, asked = swept(at(best))
        assert peak == pytest.approx(best, abs=0.01) and len(asked) == 6
    for best in (8.1, 9.4):
        peak, asked = swept(at(best))
        assert peak == pytest.approx(best, abs=0.01) and 6 < len(asked) <= 10
    peak, asked = swept(at(6.0))                                   # never sharp within reach: it ends, and says none
    assert peak is None and len(asked) == 6 + focus.WIDEST - focus.EACH_SIDE
    assert swept(lambda p: 50.0)[0] is None and swept(lambda p: 50 - (p - 8.7) ** 2)[0] is None      # nothing to focus on


# ---- the whole calibration -------------------------------------------------------------------------------------------

@pytest.mark.parametrize("dz", [0.0, -2.0])
def test_the_lens_stops_where_the_model_says_and_the_empty_picture_is_taken_there(images, tmp_path, dz):
    twin, m, cam = machine(images, tmp_path, offset=dz)
    m._level_sent(1, dz)
    assert cam.settings()["lens_position"] == 8.7                  # never calibrated: today's defaults
    assert m.calibrate_camera("J1")["calibrated"], m.calibration_error
    model = [bowed_focus.peak(Held(b).height(bowed_focus.X)) for b in BOWS]
    stopped = beyond(cam.now["lens_position"], dz)
    assert stopped == pytest.approx(np.mean(model), abs=0.2) and 2.4 <= stopped <= 3.0        # ICD-06: 2.5 to 2.9 for five cards
    for b, peak, want in zip(BOWS[::-1], m.station._peaks, model[::-1]):                      # the feed tray's top card is the last
        assert beyond(peak, dz) == pytest.approx(want, abs=0.3), b
    expected = cam.for_height(dz)
    assert cam.now["px_per_mm"] == expected["px_per_mm"]
    first, last = cam.shots[0], cam.shots[-1]
    assert first == (None, expected["lens_position"]) and last == (None, cam.now["lens_position"])
    assert len(cam.shots) == 1 + 5 * 7 + 1
    row = json.loads(m.db.execute("SELECT settings FROM service_station_cal").fetchone()[0])
    assert {k: row[k] for k in station.CAMERA_KEYS} == cam.now and row["level_offset_mm"] == dz
    kept = m.station._calibration(m.station._row())
    x, y, w, h = kept.window
    assert np.array_equal(kept.empty, cam.capture().image[y:y + h, x:x + w])                  # nothing is held: the last picture again
    assert m.state == "IDLE" and not twin.lit and len(twin.pockets[OUTPUT].stack) == 5


def test_both_settings_outlive_a_restart_and_a_calibration_that_does_not_finish(images, tmp_path):
    twin, m, cam = machine(images, tmp_path)
    m.calibrate_camera()
    found = cam.settings()
    assert found["lens_position"] != 8.7
    _, m, cam = machine(images, tmp_path, db=m.db, twin=twin)      # the service starts again, its camera at the defaults
    assert cam.settings() == found and m.station.status()["calibrated"]

    feed_again(twin, m, images)                                    # three cards only, and the level measured a little higher
    twin.pockets[INPUT].stack[:] = twin.pockets[INPUT].stack[:3]
    m._level_sent(1, 0.1)
    seen = []
    cam.during = lambda: seen.append((cam.settings() != found, m.station.status()["calibrated"]))
    assert m.calibrate_camera() is None and "ran out after 3 of 5" in m.calibration_error
    assert cam.settings() == found and m.station.status()["calibrated"]
    assert len(seen) == 1 + 3 * 7 and all(moved and calibrated for moved, calibrated in seen)   # the app is not told of a change meanwhile


def test_a_stop_in_the_middle_of_a_sweep_gives_the_camera_its_settings_back(images, tmp_path):
    twin, m, cam = machine(images, tmp_path)
    before = cam.settings()
    def fail():
        if len(cam.shots) == 4:
            raise RuntimeError("no frame")
    cam.during = fail
    with pytest.raises(Stop) as stop:
        m.calibrate_camera()
    assert stop.value.kind == "fault" and m.fault == "sensor_failed" and cam.settings() == before


def test_a_card_with_nothing_to_focus_on_is_named_and_the_earlier_settings_stay(images, tmp_path):
    ids = list(images)
    plain = {**images, ids[2]: np.full_like(images[ids[2]], 200)}
    twin, m, cam = machine(plain, tmp_path)
    before = cam.settings()
    assert m.calibrate_camera() is None and "no sharpest focus on card 3 of 5" in m.calibration_error
    assert cam.settings() == before and m.station.why_not() == "not_taken" and m.state == "IDLE"


def test_a_setting_changed_by_someone_during_the_sweep_is_still_refused(images, tmp_path):
    twin, m, cam = machine(images, tmp_path)
    cam.during = lambda: len(cam.shots) == 9 and cam.set(gain=2.0)
    assert m.calibrate_camera() is None and "settings changed" in m.calibration_error
    assert cam.settings()["lens_position"] == 8.7 and cam.settings()["gain"] == 2.0      # theirs is left as they put it


def test_a_refused_move_to_the_empty_station_after_the_cards_is_tried_again(images, tmp_path):
    twin, m, cam = machine(images, tmp_path)
    real, n = twin.goto_station, []
    def refuse():
        n.append(1)
        if len(n) == 7:                                            # the empty station, five cards, the empty station
            raise MotionError("E_HEAD_DOWN")
        real()
    twin.goto_station = refuse
    assert m.calibrate_camera()["calibrated"] and len(n) == 8 and len(twin.pockets[OUTPUT].stack) == 5


@pytest.mark.parametrize("shot", [0, 36])
def test_an_empty_picture_taken_as_a_cover_comes_off_is_not_kept(images, tmp_path, shot):
    twin, m, cam = machine(images, tmp_path)
    before = cam.settings()
    cam.during = lambda: len(cam.shots) == shot and twin.open_cover()
    assert m.calibrate_camera() is None and m.state == "COVER"
    assert cam.settings() == before and m.station.why_not() == "not_taken"
