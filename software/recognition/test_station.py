"""The station calibration (ICD-06 section 1a, "How the card is found"; T-0237).

The card is found in the station's picture at its calibrated place and the places round it, and against a picture
of the empty station, instead of by `locate` on the whole picture, which the gap round the card defeats. Stand-in
cards in the synthetic station (`synth.station_photo`); `lanes/vision/BACKGROUND-SWEEP.md` section 7 has the
figures on 100 photos a row.
"""
import numpy as np
import pytest

import recog
import synth

PX = synth.PX_PER_MM


@pytest.fixture(scope="module")
def station():
    recs, specs = synth.make_collection(40, seed=23)
    masters = {r["id"]: synth.render(**specs[r["id"]]) for r in recs}
    index = recog.Index([recog.record_from_scryfall(r) for r in recs],
                        [recog.hash_card(synth.reference_image(masters[r["id"]])) for r in recs])
    rng = np.random.default_rng(7)
    shots = [synth.station_photo(masters[recs[i]["id"]], rng) for i in range(3)]
    empty, nominal = shots[0][1], shots[0][2]
    cal = recog.calibrate(empty, [s[0] for s in shots], PX, settings={"exposure_us": 20000, "gain": 1.0})
    return recs, masters, index, cal, empty, nominal


def test_calibration_finds_the_cards_place_and_the_window(station):
    recs, masters, index, cal, empty, nominal = station
    place = cal.place + np.array(cal.window[:2], np.float32)
    assert np.abs(place - nominal).max() < 1.0 * PX          # within 1 mm at every corner
    x, y, w, h = cal.window
    assert abs(w - (63.5 + 2 * 5.13) * PX) < 0.05 * w and abs(h - (88.9 + 2 * 5.88) * PX) < 0.05 * h
    assert cal.empty.shape[:2] == (h, w) and cal.frame == empty.shape[:2]
    assert cal.tolerance_px == pytest.approx(1.45 * PX) and cal.grid == 5 and len(cal.places()) == 25
    assert cal.settings["px_per_mm"] == pytest.approx(PX) and cal.settings["exposure_us"] == 20000


def test_with_the_calibration_the_card_is_found_where_locate_alone_fails(station):
    recs, masters, index, cal, empty, nominal = station
    rng = np.random.default_rng(31)
    n, conf, today, name = 10, 0, 0, 0
    for i in range(n):
        r = recs[(5 * i + 2) % len(recs)]
        photo, _, _ = synth.station_photo(masters[r["id"]], rng)
        res = index.identify(photo, station=cal)
        assert not (res.confident and res.card_id != r["id"])              # never confident and wrong
        conf += res.confident
        name += res.name == r["name"]
        today += index.identify(photo).confident
    assert name == n and conf >= n - 1
    assert today < conf                                                  # what the station's gap does to `locate`


def test_the_empty_station_is_none(station):
    recs, masters, index, cal, empty, nominal = station
    assert index.identify(empty, station=cal).outcome == "none"


def test_a_picture_cut_to_the_window_is_accepted_and_another_size_is_a_capture_error(station):
    recs, masters, index, cal, empty, nominal = station
    photo, _, _ = synth.station_photo(masters[recs[4]["id"]], np.random.default_rng(3))
    x, y, w, h = cal.window
    assert index.identify(photo[y:y + h, x:x + w], station=cal).name == recs[4]["name"]
    with pytest.raises(recog.CaptureError, match="retake the calibration"):
        index.identify(photo[:-10], station=cal)


def test_vision_carries_the_calibration(station):
    recs, masters, index, cal, empty, nominal = station
    photo, _, _ = synth.station_photo(masters[recs[6]["id"]], np.random.default_rng(4))
    cam = type("Cam", (), {"capture": lambda self: photo})()
    rec = recog.Vision(cam, index, station=cal).identify()
    assert tuple(rec) == recog.RECORD_FIELDS and rec["name"] == recs[6]["name"]


def test_the_record_round_trips_through_a_file(station, tmp_path):
    cal = station[3]
    cal.save(tmp_path / "station.npz")
    back = recog.StationCalibration.load(tmp_path / "station.npz")
    assert back.frame == cal.frame and back.window == cal.window and back.grid == cal.grid
    assert np.array_equal(back.place, cal.place) and np.array_equal(back.empty, cal.empty)
    assert back.tolerance_px == cal.tolerance_px and back.settings == cal.settings
    assert back.format == recog.CALIBRATION_FORMAT
    z = dict(np.load(tmp_path / "station.npz"))
    assert set(z) == set(recog.CALIBRATION_FIELDS)
    z["format"] = np.array(99)
    np.savez(tmp_path / "future.npz", **z)
    with pytest.raises(ValueError, match="format 99"):
        recog.StationCalibration.load(tmp_path / "future.npz")


def test_calibration_refuses_a_picture_with_no_card(station):
    empty = station[4]
    with pytest.raises(ValueError, match="no card found"):
        recog.calibrate(empty, [empty.copy()], PX)
