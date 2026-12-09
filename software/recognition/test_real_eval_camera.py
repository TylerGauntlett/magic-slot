"""T-0160: `real_eval.py camera` on a stand-in "Scryfall sample" written to disk, so the CI job's code path is run
by the unit tests (which every recognition workflow runs) and not only on the runner that can reach Scryfall."""
import json
import os
import pathlib
import subprocess
import sys

import cv2
import numpy as np
import pytest

import real_eval
import recog
import synth

HERE = pathlib.Path(__file__).parent


@pytest.fixture(scope="module")
def fake_data(tmp_path_factory):
    """sample.json, stats.json, normal/ and large/ laid out as `real_eval.py sample` and `fetch` leave them."""
    d = tmp_path_factory.mktemp("scryfall")
    (d / "normal").mkdir()
    (d / "large").mkdir()
    recs, specs = synth.make_collection(12, seed=7)
    sample = []
    for r in recs:
        master = synth.render(**specs[r["id"]])
        cv2.imwrite(str(d / "normal" / (r["id"] + ".jpg")), synth.reference_image(master))
        cv2.imwrite(str(d / "large" / (r["id"] + ".jpg")), cv2.resize(master, (672, 936), interpolation=cv2.INTER_AREA))
        sample.append(dict(r, frame="2015", layout="normal", released_at="2020-01-01", image_status="highres_scan",
                           faces=[{"normal": "x", "large": "x"}], stratum="random", printings_of_name=1))
    (d / "sample.json").write_text(json.dumps(sample))
    (d / "stats.json").write_text(json.dumps({"bulk_file": "stand-in"}))
    return d


def test_station_camera_photo_of_a_card_image_is_identified(fake_data):
    sample, _, _, _ = real_eval.load_sample(fake_data, None)
    rows, index, missing, _ = real_eval.build_index(fake_data, sample)
    assert missing == 0 and len(rows) == 12
    large = cv2.imread(str(fake_data / "large" / real_eval.face_file(rows[0], 0)))
    res, t_make, t_id = real_eval.score_one(index, large, "camera", "clean", seed=(1, 2), scale=0.35)
    assert res.name == rows[0]["name"]
    assert t_make > 0 and t_id > 0


def test_the_photo_is_the_same_for_the_same_seed_and_differs_by_model(fake_data):
    large = cv2.imread(str(next((fake_data / "large").iterdir())))
    a = real_eval.photograph_with("camera", large, "expected", np.random.default_rng((3, 4)), scale=0.25)
    b = real_eval.photograph_with("camera", large, "expected", np.random.default_rng((3, 4)), scale=0.25)
    s = real_eval.photograph_with("synth", large, "expected", np.random.default_rng((3, 4)))
    assert np.array_equal(a, b)
    assert a.shape == (648, 1152, 3)                  # the sensor's 4608 x 2592 at a quarter
    assert s.shape != a.shape


def test_tilt_override_is_for_the_station_camera_only(fake_data):
    large = cv2.imread(str(next((fake_data / "large").iterdir())))
    with pytest.raises(ValueError):
        real_eval.photograph_with("synth", large, "expected", np.random.default_rng(0), overrides={"tilt_deg": 4})


def test_camera_command_end_to_end(fake_data):
    """The command the CI job runs, on stand-ins: every level under both models, the tilt sweep, and the tags."""
    env = dict(os.environ)
    env.pop("GITHUB_RUN_ID", None)
    out = subprocess.run([sys.executable, str(HERE / "real_eval.py"), "camera", "--data", str(fake_data),
                          "--n", "4", "--n-sweep", "2", "--scale", "0.3", "--workers", "2"],
                         capture_output=True, text=True, env=env, timeout=600)
    assert out.returncode == 0, out.stderr
    md = out.stdout
    assert "computed on [assumed] degradation, not [measured]" in md
    assert "[measured" not in md.replace("not [measured]", "")
    for level in ("clean", "expected", "harsh"):
        for model in real_eval.SOURCES.values():
            assert f"| {level} | {model} | 4 |" in md
    for level in real_eval.NO_GLARE_LEVELS:
        assert f"| {level} | {real_eval.NO_GLARE} | 4 |" in md
    for tilt in real_eval.TILT_SWEEP:
        assert f"| {tilt:g}° | 2 |" in md
    assert "## Confident and wrong:" in md
