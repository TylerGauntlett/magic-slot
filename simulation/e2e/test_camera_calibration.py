"""T-0608: "Calibrate the camera" end to end, on a camera with a lens that can be set (`camera.LensCamera`; its optics are `[assumed]`).

The service's own job takes five cards from the feed tray, sweeps the focus over each (`software/service/focus.py`), sets the lens to
the mean and keeps it. Where it should stop is `lanes/vision/bowed_focus.py`'s, by way of the camera's `SHARPEST_MM`
(`simulation/camera/test_lens_camera.py` holds the two together). The sweep knows nothing of it: it has only the pictures.
"""
import json
import shutil

import pytest

import harness
import params as P
from harness import World
from test_e2e import settled

TOLERANCE_MM = 0.2             # the sweep's own, on the mean of five cards: `software/service/test_focus.py`
ONE_CARD_MM = 0.3              # and on one card, the same file
CARDS, POSITIONS = 5, 7        # a calibration's cards; the lens positions each is pictured at (`focus.EACH_SIDE`)


@pytest.fixture(scope="module")
def stand_ins():
    pytest.importorskip("cv2")
    if shutil.which("tesseract") is None:
        pytest.skip("tesseract not installed")
    return harness.StandIns(8, seed=23)


def watched(world: World) -> list[dict]:
    """What each picture from now on was of: the camera's own ground truth, which the service never reads."""
    shots, capture = [], world.lens.capture

    def watching():
        frame = capture()
        shots.append(frame.truth)
        return frame
    world.lens.capture = watching
    return shots


def beyond(world: World, dioptres: float) -> float:
    """mm beyond a flat card at the station's height as it is now."""
    return 1000 / dioptres - world.lens.FLAT_MM - world.twin.station_offset_mm


def calibrated(world: World, ids) -> tuple[list[dict], dict]:
    world.person.fill_feed(ids)
    world.m.look_at_tray()
    shots, clock, by = watched(world), world.twin.clock_s, dict(world.twin.time_by)
    job = world.calibrate_camera()
    assert job["state"] == "finished", job
    spent = {k: v - by.get(k, 0.0) for k, v in world.twin.time_by.items()}
    return shots, {"s": world.twin.clock_s - clock, **spent}


def check_the_sweep(world: World, shots: list[dict]) -> float:
    """Every card was pictured all round its focus, and the lens was left, and kept, where the five were sharpest. Returns how far off it stopped."""
    cards = {}
    for shot in shots:
        if shot["printing"] is not None:
            cards.setdefault(shot["visit"], []).append(shot)
    assert len(cards) == CARDS and all(len({s["lens_position"] for s in seen}) >= POSITIONS for seen in cards.values()), "the sweep was skipped"
    should = [seen[0]["sharpest_mm"] for seen in cards.values()]
    for peak, want in zip(world.m.station._peaks, should, strict=True):
        assert beyond(world, peak) == pytest.approx(want, abs=ONE_CARD_MM)
    found = world.lens.settings()["lens_position"]
    off = beyond(world, found) - sum(should) / CARDS
    assert abs(off) <= TOLERANCE_MM, f"the lens stopped {off:+.2f} mm from where the cards are sharpest"
    kept = json.loads(world.m.db.execute("SELECT settings FROM service_station_cal").fetchone()[0])
    assert kept["lens_position"] == found and world.m.station.status()["calibrated"]
    assert shots[-1]["printing"] is None and shots[-1]["lens_position"] == found        # the empty station, pictured as it will be compared
    return off


def test_the_calibration_sweeps_the_focus_keeps_it_and_the_next_cards_are_read_with_it(columns, stand_ins, tmp_path):
    world = World(faults=P.FaultRates(), seed=4, columns=columns, camera=stand_ins, station_folder=tmp_path)
    shots, spent = calibrated(world, stand_ins.ids[:CARDS])
    check_the_sweep(world, shots)

    import pi_camera                                               # the waits are the Pi's, so the clock's share of them is too
    assert P.LENS_MOVE_S == pi_camera.LENS_S and P.PICTURE_AGAIN_S >= pi_camera.LIGHTS_S
    import times
    expected = times.camera_calibration(world.wall)
    assert spent["focus"] == pytest.approx(expected["sweep_s"]) and len(shots) == expected["pictures"]
    visits = CARDS + 2                                             # `goto_station` charges an identification on each, and none was made
    assert spent["s"] - visits * P.IDENTIFY_S == pytest.approx(expected["s"], rel=0.1)     # `TIMES.md`'s figure is the service's own job's

    world.person.empty_tray(world.m.output)
    world.file(stand_ins.ids[CARDS:])                              # read from pixels, at the focus found
    assert all(s["lens_position"] == world.lens.settings()["lens_position"] for s in shots[expected["pictures"]:])
    filed = {c for p in world.storage for c in (x.printing for x in world.twin.pockets[p].stack)}
    assert filed == set(stand_ins.ids[CARDS:]) and not world.twin.pockets[world.m.reject].stack
    settled(world)


@pytest.mark.parametrize("moved", [-3.0, 3.0])
def test_the_lens_goes_where_the_cards_are_sharp_and_not_where_it_was_expected(stand_ins, tmp_path, moved):
    """Cards held so that they are sharpest 3 mm from where the model has it: the stop comes from the pictures alone."""
    world = World(faults=P.FaultRates(), seed=4, camera=stand_ins, station_folder=tmp_path)
    world.lens.SHARPEST_MM = tuple(mm + moved for mm in world.lens.SHARPEST_MM)
    shots, _ = calibrated(world, stand_ins.ids[:CARDS])
    check_the_sweep(world, shots)

    once = list({s["visit"]: s for s in reversed(shots)}.values())[::-1]                # the check itself: no sweep, or a lens left where it was expected
    with pytest.raises(AssertionError, match="sweep was skipped"):
        check_the_sweep(world, once)
    world.lens.set(lens_position=world.lens.for_height(0.0)["lens_position"])
    with pytest.raises(AssertionError, match="the lens stopped"):
        check_the_sweep(world, shots)
