"""The station calibration (ICD-06 section 1a, "How the card is found"; T-0237).

The card is found in the station's picture at its calibrated place and the places round it, and against a picture
of the empty station, instead of by `locate` on the whole picture, which the gap round the card defeats. Stand-in
cards in the synthetic station (`synth.station_photo`); `lanes/vision/BACKGROUND-SWEEP.md` section 7 has the
figures on 100 photos a row.
"""
import dataclasses

import cv2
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
    shots = [synth.station_photo(masters[recs[i]["id"]], rng) for i in range(recog.CALIBRATION_CARDS)]
    empty, nominal = shots[0][1], shots[0][2]
    cal = recog.calibrate(empty, [s[0] for s in shots], PX, settings={"exposure_us": 20000, "gain": 1.0})
    return recs, masters, index, cal, empty, nominal


def test_calibration_finds_the_cards_place_and_the_window(station):
    recs, masters, index, cal, empty, nominal = station
    place = cal.place + np.array(cal.window[:2], np.float32)
    assert np.abs(place - nominal).max() < 1.45 * PX         # inside the span of the grid, at every corner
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


def test_calibration_with_the_cards_long_side_across_the_picture():
    """As the station's camera sees it: turns of +1 and -1 degree lie either side of +-90, and must not average to 0."""
    empty = np.full((1500, 2000, 3), 20, np.uint8)
    photos = []
    for turn in (1.5, -1.5, 1.0, -1.0, 0.5):
        box = cv2.boxPoints(((1000, 750), (88.9 * PX, 63.5 * PX), turn))
        photos.append(cv2.fillPoly(empty.copy(), [np.round(box).astype(np.int32)], (200, 200, 200)))
    for some in (photos, photos[::-1], photos[:2]):
        cal = recog.calibrate(empty, some, PX)
        across, along = np.ptp(cal.place[:, 1]) / PX, np.ptp(cal.place[:, 0]) / PX
        assert along == pytest.approx(88.9, abs=1.0) and across == pytest.approx(63.5, abs=1.7)
        assert cal.window[2] > cal.window[3]


def test_calibration_takes_the_middle_of_the_cards_and_refuses_one_far_from_the_others():
    empty = np.full((2000, 1500, 3), 20, np.uint8)
    w, h = int(63.5 * PX), int(88.9 * PX)

    def card(dx_mm):
        photo = empty.copy()
        x, y = int(750 - w / 2 + dx_mm * PX), int(1000 - h / 2)
        photo[y:y + h, x:x + w] = 200
        return photo

    def centre(cal):
        return (cal.place.mean(axis=0) + cal.window[:2] - [750, 1000]) / PX

    # the mean, not the median: 0.29 mm here, where the median would say 1.4
    cal = recog.calibrate(empty, [card(d) for d in (1.4, 1.4, 1.4, -1.4, -1.35)], PX)
    assert centre(cal) == pytest.approx([0.29, 0.0], abs=0.12)
    with pytest.raises(ValueError, match="picture 5 found .* from the others"):
        recog.calibrate(empty, [card(d) for d in (1.4, 1.4, 0.0, -1.4, 6.0)], PX)


# ---------------------------------------------------------------- cards with black parts at the calibration (T-0548)

def _blackened(master, top, bottom):
    """The card with this band of it (shares of its length from its top) as black as its border."""
    m = master.copy()
    m[int(top * len(m)):int(bottom * len(m))] = 18
    return m


def _five(station, changed, **kw):
    """The empty station and five pictures, the same poses and noise each time; `changed`: {picture: (its card, keywords)}."""
    recs, masters, *_ = station
    shots = []
    for i in range(5):
        card, more = changed.get(i, (masters[recs[i]["id"]], {}))
        shots.append(synth.station_photo(card, np.random.default_rng((548, i)), margin=1.36, bridge=synth.StationBridge(), **more))
    return shots[0][1], [s[0] for s in shots], shots[0][2]


def _off(cal, nominal):
    return np.abs(cal.place + np.array(cal.window[:2], np.float32) - nominal).max() / PX


@pytest.mark.parametrize("top, bottom", [(0.0, 0.25), (0.8, 1.0), (0.6, 1.0), (0.45, 1.0)])
def test_a_card_black_at_one_end_is_left_out_of_the_place(station, top, bottom):
    """As "Ballista Watcher" with its dark text box: the outline ends where the black begins, its middle 5 to 20 mm off."""
    dark = _blackened(station[1][station[0][3]["id"]], top, bottom)
    empty, photos, nominal = _five(station, {3: (dark, {})})
    cal = recog.calibrate(empty, photos, PX)
    assert np.array_equal(cal.place, recog.calibrate(empty, photos[:3] + photos[4:], PX).place)
    assert _off(cal, nominal) < 1.45


def test_a_dark_card_as_far_aside_as_a_card_can_hang_is_not_refused(station):
    """As "Leyline of Mutation", coloured to its side edges: the way it is not cut, it is judged like any card."""
    recs, masters, *_ = station
    dark = _blackened(np.maximum(masters[recs[3]["id"]], 90), 0.8, 1.0)
    changed = {i: (masters[recs[i]["id"]], {"tol_mm": 0.0, "card_at_mm": (-0.7, 0.0)}) for i in range(5)}
    changed[3] = dark, {"tol_mm": 0.0, "card_at_mm": (1.45, 0.0)}
    empty, photos, nominal = _five(station, changed)
    assert np.array_equal(recog.calibrate(empty, photos, PX).place, recog.calibrate(empty, photos[:3] + photos[4:], PX).place)


def test_a_card_parted_by_a_dark_line_is_one_card(station):
    """As "Midnight Entourage": a dark band under the picture leaves two pieces, and the larger alone lies 20 mm off."""
    parted = _blackened(station[1][station[0][3]["id"]], 0.5, 0.58)
    empty, photos, nominal = _five(station, {3: (parted, {})})
    (_, size, _) = cv2.minAreaRect(recog.locate_on_difference(photos[3], empty)[0])
    assert max(size) / PX < 65                                                    # what the search alone finds
    whole = recog.locate_on_difference(photos[3], empty, card_px=(63.5 * PX, 88.9 * PX))[0]
    assert max(cv2.minAreaRect(whole)[1]) / PX > 80
    others = recog.calibrate(empty, photos[:3] + photos[4:], PX).place
    cal = recog.calibrate(empty, photos, PX)
    assert not np.array_equal(cal.place, others) and _off(cal, nominal) < 1.45     # it counts


@pytest.mark.parametrize("at", [(6.0, 0.0), (-6.0, 0.0), (0.0, 7.0), (0.0, -7.0), (5.0, 6.0)])
@pytest.mark.parametrize("black", [None, (0.8, 1.0)])
def test_a_card_out_of_place_in_the_station_is_refused(station, at, black):
    """The wall hides what hangs past the gap, so such a card is seen short too: it may not pass for a dark one. A dark card
    is turned so that its light end points the way it is out; the other way round, its place cannot be told, and it is left out."""
    card = station[1][station[0][3]["id"]]
    if black:
        card = _blackened(card, *black)
        flipped = np.random.default_rng((548, 3)).uniform(size=2)[1] < 0.5          # how `station_photo` lays picture 4
        if (at[1] > 0) != flipped:
            card = card[::-1, ::-1]
    empty, photos, _ = _five(station, {3: (card, {"card_at_mm": at})})
    with pytest.raises(ValueError, match="picture 4 found .* from the others"):
        recog.calibrate(empty, photos, PX)


def test_too_many_dark_cards_are_refused_and_the_words_say_what_to_change(station):
    recs, masters, *_ = station
    dark = {i: (_blackened(masters[recs[i]["id"]], 0.75, 1.0), {}) for i in (0, 2, 4)}
    empty, photos, nominal = _five(station, dark)
    with pytest.raises(ValueError, match="3 of 5 cards are too dark at one end .* use cards with a light text box"):
        recog.calibrate(empty, photos, PX)
    del dark[4]
    assert _off(recog.calibrate(*_five(station, dark)[:2], PX), nominal) < 1.8       # from three cards


# ---------------------------------------------------------------- the bar across the picture (T-0468)

def test_the_bridge_changes_only_its_own_end_of_the_picture(station):
    """Same seed, same card, pose and noise: what the comparison of `lanes/vision/bridge_sweep.py` stands on."""
    recs, masters, *_ = station
    b = synth.StationBridge()
    without, with_it = (synth.station_photo(masters[recs[2]["id"]], np.random.default_rng(5), bridge=x)[0].astype(int)
                        for x in (None, b))
    y = (np.arange(len(without)) + 0.5 - len(without) / 2) / PX
    assert np.abs(with_it - without)[y < b.light[0][0] - 1.5].max() <= 2      # the JPEG's blocks and the blur, no more
    under = with_it[(y > b.under_mm + 1.5) & (y < b.far_mm - 1.5)].mean() / without[(y > 0) & (y < 20)].mean()
    dark = without[(y > b.under_mm + 1.5) & (y < b.far_mm - 1.5)].mean() / without[(y > 0) & (y < 20)].mean()
    assert under > 1.5 * dark                                                # the bar is there, lit from below


@pytest.mark.parametrize("level", ["expected", "harsh"])
def test_the_card_is_found_and_named_with_the_bridge_in_every_picture(station, level):
    """The bar and its shadow in the empty picture, the calibration's five and the photo. Its side face is drawn 2 mm
    nearer the card than decided, so that it stands in the window and not just beside it."""
    recs, masters, index, *_ = station
    b = dataclasses.replace(synth.StationBridge(), top_mm=48.7)
    rng = np.random.default_rng(47)
    shots = [synth.station_photo(masters[recs[i]["id"]], rng, level=level, bridge=b) for i in range(recog.CALIBRATION_CARDS)]
    empty, nominal = shots[0][1], shots[0][2]
    cal = recog.calibrate(empty, [s[0] for s in shots], PX)
    assert np.abs(cal.place + np.array(cal.window[:2], np.float32) - nominal).max() < 1.8 * PX
    assert (cal.window[1] + cal.window[3] - len(empty) / 2) / PX > b.top_mm + 0.5                # the bar is in the window
    assert index.identify(empty, station=cal).outcome == "none"                                 # and is no card
    named = 0
    for i in range(8):
        r = recs[(5 * i + 3) % len(recs)]
        res = index.identify(synth.station_photo(masters[r["id"]], rng, level=level, bridge=b)[0], station=cal)
        assert not (res.confident and res.card_id != r["id"])
        named += res.outcome != "none" and res.name == r["name"]
    assert named == 8


# ---------------------------------------------------------------- what the card mirrors: the camera's flat cable (T-0474)

FOIL_CABLE = dataclasses.replace(synth.StationMirror(), light=0.11)      # a foil card's share, station_geometry.py `cable()`


def test_the_mirrored_cable_shows_on_the_card_only_and_where_it_is_drawn(station):
    """Same seed, same card, pose and noise: what the comparison of `lanes/vision/cable_sweep.py` stands on."""
    recs, masters, *_ = station
    m, dark = FOIL_CABLE, (masters[recs[2]["id"]] * 0.2).astype(np.uint8)
    (a, empty_a, _), (b, empty_b, _) = (synth.station_photo(dark, np.random.default_rng(5), mirror=x) for x in (None, m))
    assert (empty_a == empty_b).all()                                        # no card, nothing mirrored
    x, y = ((np.arange(n) + 0.5 - n / 2) / PX for n in (a.shape[1], a.shape[0]))
    diff = b.astype(int) - a.astype(int)
    inside = lambda by: np.outer((y > m.y0_mm - by) & (y < m.y1_mm + by), (x > m.x0_mm - by) & (x < m.x1_mm + by))   # noqa: E731
    assert diff[inside(-1.5)].mean() > 25
    assert np.abs(diff[~inside(2.0)]).mean() < 0.5


@pytest.mark.parametrize("level", ["expected", "harsh"])
def test_the_card_is_named_with_the_cable_mirrored_as_a_foil_card_would(station, level):
    recs, masters, index, *_ = station
    rng = np.random.default_rng(61)
    shots = [synth.station_photo(masters[recs[i]["id"]], rng, level=level, mirror=FOIL_CABLE) for i in range(recog.CALIBRATION_CARDS)]
    cal = recog.calibrate(shots[0][1], [s[0] for s in shots], PX)
    named = 0
    for i in range(8):
        r = recs[(5 * i + 3) % len(recs)]
        res = index.identify(synth.station_photo(masters[r["id"]], rng, level=level, mirror=FOIL_CABLE)[0], station=cal)
        assert not (res.confident and res.card_id != r["id"])
        named += res.outcome != "none" and res.name == r["name"]
    assert named == 8


# ---------------------------------------------------------------- the station's stored offset changes (T-0325)

def _named_after_a_move(station, mm, walls_too, n=12):
    """How many of n cards are named through a calibration taken before the card's place moved by `mm` across and along,
    toward each corner in turn. `walls_too`: the bin moved and the offset followed it; else only the card moved."""
    recs, masters, index, cal, *_ = station
    rng, named = np.random.default_rng(59), 0
    for i in range(n):
        r, at = recs[(7 * i + 3) % len(recs)], (mm * (1 - 2 * (i % 2)), mm * (1 - 2 * (i // 2 % 2)))
        photo, _, _ = synth.station_photo(masters[r["id"]], rng, card_at_mm=at, walls_at_mm=at if walls_too else (0.0, 0.0))
        res = index.identify(photo, use_ocr=False, station=cal)
        assert not (res.confident and res.card_id != r["id"])
        named += res.outcome != "none" and res.name == r["name"]
    return named


@pytest.mark.parametrize("mm", [0.5, 1.0, 2.0])
def test_a_card_held_elsewhere_over_the_same_station_is_still_named(station, mm):
    """The offset measured again: the walls stand where they stood, and the difference picture carries the card."""
    assert _named_after_a_move(station, mm, walls_too=False) == 12


def test_a_station_that_moved_loses_cards_past_the_services_millimetre(station):
    """Why `settings` holds the offset, and why it has a tolerance (`station.OFFSET_SAME_MM`, 1.0). The walls differ from the
    empty picture too, so the difference no longer outlines the card. `lanes/vision/OFFSET-SWEEP.md` has 100 photos a row."""
    named = {mm: _named_after_a_move(station, mm, walls_too=True) for mm in (0.5, 1.0, 2.0, 5.0)}
    assert named[0.5] >= 11 and named[1.0] >= 11 and named[2.0] < named[1.0] and named[5.0] <= 3, named


# ---------------------------------------------------------------- the two halves of the method (T-0282)

def _named(index, photo, cal, name):
    """Identified, as this card: a "none" carries the nearest name too, which is no identification."""
    r = index.identify(photo, use_ocr=False, station=cal)
    return r.outcome != "none" and r.name == name


def _off_centre(cal, nominal, dx, dy, **kw):
    """`cal` with its place put (dx, dy) mm from the drawn one, so a centred card is that far off its place."""
    place = nominal - np.array(cal.window[:2], np.float32) + np.array([dx, dy], np.float32) * PX
    return dataclasses.replace(cal, place=place, **kw)


def test_the_grid_carries_a_card_the_difference_picture_cannot_see(station):
    """A card as dark as the station's gap: |photo - empty| finds no card outline, so only the grid of places can. The
    card sits at a corner of the tolerance, so the grid's outer places are needed, not only the calibrated one."""
    recs, masters, index, cal, empty, nominal = station
    rng = np.random.default_rng(41)
    named, named_by_difference, named_by_one_place = 0, 0, 0
    corners = [(dx, dy) for dx in (-1.45, 1.45) for dy in (-1.45, 1.45)] * 2
    for i, (dx, dy) in enumerate(corners):
        r = recs[(5 * i + 2) % len(recs)]
        dark = np.clip(masters[r["id"]] * 0.06 + 13.4, 0, 255).astype(np.uint8)     # 13 to 29 round the gap's 20
        photo, _, _ = synth.station_photo(dark, rng, tol_mm=0.0)
        here = _off_centre(cal, nominal, dx, dy)
        named += _named(index, photo, here, r["name"])
        one = dataclasses.replace(here, grid=1)
        named_by_one_place += index.identify(photo, use_ocr=False, station=one).outcome != "none"
        difference = dataclasses.replace(here)
        difference.candidates = lambda w, c=here: recog.locate_on_difference(w, c.empty)
        named_by_difference += index.identify(photo, use_ocr=False, station=difference).outcome != "none"
    assert named == len(corners)
    assert named_by_difference == 0                                      # the case is one the difference cannot see
    assert named_by_one_place <= len(corners) // 2                       # and one the calibrated place alone cannot


def test_the_difference_carries_a_card_past_the_grid(station):
    """The place 4 mm wrong, past the grid's 1.45 mm: only the difference from the empty station can find the card."""
    recs, masters, index, cal, empty, nominal = station
    rng = np.random.default_rng(43)
    named = 0
    for i, (dx, dy) in enumerate([(-4, -4), (4, -4), (-4, 4), (4, 4)]):
        r = recs[(7 * i + 1) % len(recs)]
        photo, _, _ = synth.station_photo(masters[r["id"]], rng, tol_mm=0.0)
        here = _off_centre(cal, nominal, dx, dy)
        named += _named(index, photo, here, r["name"])
        only_grid = dataclasses.replace(here)
        only_grid.candidates = lambda w, c=here: c.places()
        assert index.identify(photo, use_ocr=False, station=only_grid).outcome == "none"
    assert named == 4


@pytest.mark.parametrize("size", [(700, 1000), (720, 1000), (740, 1000), (800, 1000)])
def test_the_difference_outline_is_centred_on_the_card(size):
    """An even closing kernel put it 2 px right and down (0.3 mm at the station), and every calibration with it."""
    w, h = size
    empty = np.full((h, w, 3), 20, np.uint8)
    photo = empty.copy()
    photo[200:h - 200, 150:w - 150] = 200
    centre = recog.locate_on_difference(photo, empty)[0].mean(axis=0)
    assert np.abs(centre - [(w - 1) / 2, (h - 1) / 2]).max() <= 0.5
