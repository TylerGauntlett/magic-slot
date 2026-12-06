"""Tests for the synthetic station camera (T-0042). Run: python3 -m pytest simulation/camera -q"""
import math
import pathlib
import shutil
import sys

import numpy as np
import pytest

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "software" / "recognition"))
sys.path.insert(0, str(ROOT / "simulation" / "twin"))

import camera as C  # noqa: E402
import synth  # noqa: E402

SCALE = 0.25                                   # 1152 x 648 frames keep the tests quick


@pytest.fixture(scope="module")
def stand_ins():
    recs, specs = synth.make_collection(6, seed=3)
    return recs, specs, {r["id"]: synth.render(**specs[r["id"]]) for r in recs}


def _card(images, cid):
    return lambda: (images[cid], {"id": cid})


# ---------------------------------------------------------------- determinism

def test_same_seed_gives_the_same_bytes(stand_ins):
    recs, _, images = stand_ins
    cid = recs[0]["id"]
    a = C.SyntheticCamera(_card(images, cid), "expected", seed=11, scale=SCALE)
    b = C.SyntheticCamera(_card(images, cid), "expected", seed=11, scale=SCALE)
    for _ in range(3):
        fa, fb = a.capture(), b.capture()
        assert np.array_equal(fa.image, fb.image)
        assert fa.truth["pose"] == fb.truth["pose"]


def test_different_seeds_and_successive_captures_differ(stand_ins):
    recs, _, images = stand_ins
    cid = recs[0]["id"]
    a = C.SyntheticCamera(_card(images, cid), "expected", seed=1, scale=SCALE)
    b = C.SyntheticCamera(_card(images, cid), "expected", seed=2, scale=SCALE)
    f1, f2 = a.capture(), a.capture()
    assert not np.array_equal(f1.image, f2.image)
    assert not np.array_equal(f1.image, b.capture().image)


def test_the_nth_capture_does_not_depend_on_earlier_ones(stand_ins):
    """Capture n is seeded by (seed, n): a test that takes one extra picture does not shift any other."""
    recs, _, images = stand_ins
    a = C.SyntheticCamera(_card(images, recs[0]["id"]), "expected", seed=5, scale=SCALE)
    b = C.SyntheticCamera(_card(images, recs[0]["id"]), "expected", seed=5, scale=SCALE)
    a.capture()
    b.count = 1
    assert np.array_equal(a.capture().image, b.capture().image)


# ---------------------------------------------------------------- geometry against ADR-0006 / ICD-06

def test_a_flat_centred_card_is_seen_at_31_5_px_per_mm():
    o = C.card_outline_px(C.Pose())
    long_px = np.linalg.norm(o[1] - o[0])
    short_px = np.linalg.norm(o[3] - o[0])
    assert long_px / 88.0 == pytest.approx(31.5, abs=0.05)        # ICD-06 section 1
    assert short_px / 63.0 == pytest.approx(31.5, abs=0.05)
    assert long_px > short_px                                     # long side along the sensor's long side


def test_the_card_fits_the_frame_at_the_worst_allowed_position():
    """ICD-06: centred within ±5 mm, height within ±2.5 mm. The whole card must still be in the 4608 x 2592 frame."""
    for x in (-5, 5):
        for y in (-5, 5):
            for dz in (-2.5, 2.5):
                o = C.card_outline_px(C.Pose(x_mm=x, y_mm=y, dz_mm=dz, tilt_x_deg=1.5, tilt_y_deg=1.5))
                assert o[:, 0].min() > 0 and o[:, 0].max() < C.SENSOR_PX[0]
                assert o[:, 1].min() > 0 and o[:, 1].max() < C.SENSOR_PX[1]


def test_tilt_makes_a_keystone():
    o = C.card_outline_px(C.Pose(tilt_y_deg=5))
    left, right = np.linalg.norm(o[3] - o[0]), np.linalg.norm(o[2] - o[1])
    assert abs(left - right) > 5                                  # pixels: the nearer short edge looks longer


def test_defocus_matches_adr_0006_depth_of_field():
    """ADR-0006: a card ±2.5 mm off the focus height stays within a 2 px blur circle (sigma = diameter / 4)."""
    sharp = C.Degradation(blur_px=0.0)
    assert C.defocus_sigma_px(0.0, sharp) == pytest.approx(0.0, abs=1e-9)
    diameter = 4 * C.defocus_sigma_px(2.5, sharp)
    assert 1.6 < diameter < 2.2
    assert C.defocus_sigma_px(-2.5, sharp) > 0


# ---------------------------------------------------------------- light

def test_no_glare_on_a_flat_card_with_the_strips_where_adr_0006_puts_them():
    """ADR-0006 places the strips so their mirror image falls 44 mm from the axis, off the card."""
    _, glare = C.light_maps(C.Pose(), C.LEVELS["expected"])
    assert glare.max() < 0.01


def test_tilt_brings_the_glare_onto_the_card():
    lv = C.LEVELS["expected"]
    flat = C.light_maps(C.Pose(), lv)[1].max()
    tilted = C.light_maps(C.Pose(tilt_x_deg=6), lv)[1].max()
    assert tilted > 0.5 * lv.glare > 100 * flat


def test_the_strips_light_the_long_edges_more_than_the_centre():
    diffuse, _ = C.light_maps(C.Pose(), C.LEVELS["expected"])
    rows, cols = diffuse.shape
    assert diffuse.max() == pytest.approx(1.0, abs=0.01)          # exposure refers to the brightest point
    assert diffuse[0, cols // 2] > diffuse[rows // 2, cols // 2]  # edge nearer a strip > centre


def test_lights_off_gives_a_dark_frame(stand_ins):
    recs, _, images = stand_ins
    deg = C.LEVELS["expected"].replace(lights_on=False)
    img, pose = C.photograph(images[recs[0]["id"]], deg, np.random.default_rng(0), scale=SCALE)
    assert pose is None
    assert img.mean() < 10


def test_an_empty_station_shows_only_background():
    img, pose = C.photograph(None, C.LEVELS["expected"], np.random.default_rng(0), scale=SCALE)
    assert pose is None
    assert img.std() < 25                                         # vignetting and noise only, no card edges


def test_every_level_is_a_full_set_of_parameters():
    names = {f.name for f in C.dataclasses.fields(C.Degradation)}
    for lvl in C.LEVELS.values():
        assert {f.name for f in C.dataclasses.fields(lvl)} == names
    assert C.LEVELS["harsh"].glare > C.LEVELS["expected"].glare > C.LEVELS["clean"].glare


# ---------------------------------------------------------------- the twin's camera

def test_twin_camera_sees_the_held_card_only_at_the_lit_station():
    class FakeTwin:
        lit = True
        printing = "p1"

        def visible_printing(self):
            return self.printing if self.lit else None

    seen = []

    def source(printing):
        seen.append(printing)
        return np.full((680, 488, 3), 200, np.uint8)

    twin = FakeTwin()
    cam = C.TwinCamera(twin, source, "expected", seed=0, scale=SCALE)
    f = cam.capture()
    assert f.truth["printing"] == "p1" and seen == ["p1"]
    twin.lit = False
    f = cam.capture()
    assert f.truth["printing"] is None and f.image.mean() < 10
    twin.lit, twin.printing = True, None
    f = cam.capture()
    assert f.truth["printing"] is None and f.truth["pose"] is None
    assert cam.degradation.lights_on                              # switching the lights off was for one picture


def test_twin_camera_runs_on_the_real_twin():
    twin_mod = pytest.importorskip("twin")
    t = twin_mod.Twin()
    cam = C.TwinCamera(t, lambda p: np.full((680, 488, 3), 200, np.uint8), "expected", seed=0, scale=SCALE)
    f = cam.capture()                                             # nothing held: the empty station or the dark
    assert f.truth["printing"] is None
    assert f.image.shape == (round(2592 * SCALE), round(4608 * SCALE), 3)


# ---------------------------------------------------------------- recognition on the synthetic camera

@pytest.mark.skipif(shutil.which("tesseract") is None, reason="tesseract not installed")
def test_recognition_names_stand_in_cards_through_the_station_camera(stand_ins):
    import recog
    recs, specs, images = stand_ins
    hashes = [recog.hash_card(synth.reference_image(images[r["id"]])) for r in recs]
    index = recog.Index([recog.record_from_scryfall(r) for r in recs], hashes)
    right = 0
    for i, r in enumerate(recs):
        cam = C.SyntheticCamera(_card(images, r["id"]), "expected", seed=i, scale=0.5)
        res = index.identify(cam.capture().image)
        right += res.name == r["name"]
    assert right == len(recs)


def test_drop_in_for_synth_photograph_has_its_call_shape(stand_ins):
    recs, _, images = stand_ins
    img = C.synth_compatible_photograph(images[recs[0]["id"]], "expected", np.random.default_rng(0), background=110,
                                        scale=SCALE)
    assert img.dtype == np.uint8 and img.ndim == 3
    assert not math.isnan(float(img.mean()))


# ---------------------------------------------------------------- which side is bright (T-0157)

def _grey_photo(pose, glare=None):
    """A uniform grey card through the camera with no noise, blur, tint or vignette: only light and glare remain."""
    deg = C.LEVELS["expected"].replace(exposure_ev=0.0, tint=0.0, vignette=0.0, blur_px=0.0, full_well=1e12,
                                       read_noise=0.0, jpeg_quality=100)
    if glare is not None:
        deg = deg.replace(glare=glare)
    card = np.full((936, 672, 3), 128, np.uint8)
    img, _ = C.photograph(card, deg, np.random.default_rng(0), scale=SCALE, pose=pose)
    return img.astype(np.float32).mean(axis=2)


def _side_means(img, pose):
    """Mean brightness in a band just inside each long edge: (the +v edge, the -v edge), sampled where the model
    says those edges are, so the test does not assume which image side is which."""
    out = []
    for v in (+1, -1):
        u = np.linspace(-30, 30, 41)
        vv = np.full_like(u, v * (C.CARD_MM[1] / 2 - 6))
        pts, _ = C.card_points(pose, u, vv)
        px = C.project(pts, SCALE)
        out.append(float(np.mean([img[int(round(y)), int(round(x))] for x, y in px])))
    return out


def test_glare_appears_where_the_model_puts_it():
    """tilt_x = 6 degrees: the light map puts the strips' mirror image near v = +31.5 mm. The picture must be bright
    on that edge, not on the opposite one (review of #151: it was at image y about 75 instead of about 563)."""
    pose = C.Pose(tilt_x_deg=6)
    _, glare = C.light_maps(pose, C.LEVELS["expected"])
    rows = glare.max(axis=1)
    assert rows[-1] > 10 * rows[0]                                # the model: glare on the +v side
    img = _grey_photo(pose)
    plus, minus = _side_means(img, pose)
    assert plus > minus + 30
    # and in pixels: the +v edge of an untilted-yaw card lies at large image y
    y_plus = C.project(C.card_points(pose, np.array([0.0]), np.array([31.5]))[0], SCALE)[0, 1]
    assert y_plus > C.SENSOR_PX[1] * SCALE / 2
    bright_y = np.unravel_index(np.argmax(img), img.shape)[0]
    assert abs(bright_y - y_plus) < 60


def test_an_off_centre_card_is_brighter_on_the_side_nearer_a_strip():
    """A flat card moved +12 mm along world Y brings its +v edge nearer the +Y strip: that edge is lit more, in the
    light map and in the picture. A mirrored map would light the far edge instead."""
    pose = C.Pose(y_mm=12)
    diffuse, _ = C.light_maps(pose, C.LEVELS["expected"])
    assert diffuse[-1].mean() > diffuse[0].mean()                 # rows run v ascending
    img = _grey_photo(pose, glare=0.0)
    plus, minus = _side_means(img, pose)
    assert plus > minus + 3
