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


# ---------------------------------------------------------------- the report's rows (T-0221)
#
# The test above shows that every row is printed; these show that each row holds its own condition's numbers. The two
# photo models are replaced where real_eval calls them by a recorder that keeps the degradation it was handed, and
# the pipeline by one whose answers depend on that degradation: every condition gets its own count of confident and
# of wrong answers, so a row fed by another condition's photos, or a wrong answer that is not counted, shows.

N = 12


def _conditions():
    """{table row: (photo model, degradation it must be given)}, in a fixed order."""
    lv = real_eval._station().LEVELS
    cam, syn, off = real_eval.SOURCES["camera"], real_eval.SOURCES["synth"], real_eval.NO_GLARE
    rows = {}
    for level in ("clean", "expected", "harsh"):
        rows[f"{level} | {cam}"] = ("camera", lv[level])
        rows[f"{level} | {syn}"] = ("synth", level)
    for level in ("expected", "harsh"):
        rows[f"{level} | {off}"] = ("camera", lv[level].replace(glare=0.0))
    for tilt in (0, 2, 4, 6):
        rows[f"{tilt}°"] = ("camera", lv["expected"].replace(tilt_deg=float(tilt)))
    return rows


def _plan(k):
    """(wrong and confident, of those the wrong name, confident) for condition k: a different pair for every k."""
    return 1 + k % 3, k % 2, 2 + k % 3 + k // 3


@pytest.fixture
def scripted(tmp_path, monkeypatch):
    """A sample of N flat grey "cards" (the grey says which card), and the recorder. Returns (data dir, run, seen)."""
    for size in ("normal", "large"):
        (tmp_path / size).mkdir()
    sample = []
    for i in range(N):
        r = dict(id=f"id{i}", name=f"Name {i // 2}", set=f"s{i}", collector_number=str(i), stratum=("random", "basic land")[i % 2],
                 faces=[{"normal": "x", "large": "x"}])
        for size, wh in (("normal", (recog.CANON_W, recog.CANON_H)), ("large", (672, 936))):
            cv2.imwrite(str(tmp_path / size / f"id{i}.jpg"), np.full((wh[1], wh[0], 3), 10 + 20 * i, np.uint8))
        sample.append(r)
    (tmp_path / "sample.json").write_text(json.dumps(sample))
    (tmp_path / "stats.json").write_text("{}")
    conditions = list(_conditions().values())
    assert len({repr(c) for c in conditions}) == len(conditions) == 12
    seen = {}                                          # (condition, card) -> the photo's first random draw
    behave = {"plan": _plan}

    def shoot(model, img, deg, rng):
        c = (model, deg)
        assert c in conditions, f"photographed under conditions no row asks for: {c}"
        k, i = conditions.index(c), int(round((float(img.mean()) - 10) / 20))
        assert (k, i) not in seen, "the same card photographed twice under one condition"
        seen[k, i] = float(rng.random())
        return k, i

    monkeypatch.setattr(real_eval._station(), "photograph", lambda img, deg, rng, **kw: (shoot("camera", img, deg, rng), None))
    monkeypatch.setattr(synth, "photograph", lambda img, level, rng, **kw: shoot("synth", img, level, rng))
    monkeypatch.setattr(recog.Index, "measure", lambda self, photo, **kw: photo)

    def decide(self, ev, rule=None):
        k, i = ev
        wrong, wrong_name, conf = behave["plan"](k)
        j = (i + 2) % N if i < wrong_name else i ^ 1 if i < wrong else i       # i ^ 1 is the same name's other printing
        return recog.Result(card_id=f"id{j}", name=f"Name {j // 2}", confident=i < conf, name_confident=i < conf,
                            distance=100 * k + i, reason="scripted")

    monkeypatch.setattr(recog.Index, "decide", decide)

    def run(capsys, *flags):
        monkeypatch.setattr(sys, "argv", ["real_eval.py", "camera", "--data", str(tmp_path), "--n", str(N),
                                          "--n-sweep", str(N), "--workers", "1", *flags])
        code = None
        try:
            real_eval.main()
        except SystemExit as e:
            code = e.code
        return code, capsys.readouterr().out

    return run, seen, behave


def _cells(md, row):
    line, = [x for x in md.splitlines() if x.startswith(f"| {row} |")]
    return [c.strip() for c in line.strip("|").split("|")][row.count("|") + 1:]


def _share(n, of=N):
    return f"{100 * n / of:.1f} %"


def test_every_row_reports_the_photos_of_its_own_condition(scripted, capsys):
    run, seen, _ = scripted
    code, md = run(capsys)
    assert code is None                                # report only, without --check
    assert len(seen) == 12 * N                         # every card once under every condition
    total = 0
    for k, row in enumerate(_conditions()):
        wrong, wrong_name, conf = _plan(k)
        total += wrong
        cells = _cells(md, row)
        assert cells[:5] == [str(N), _share(N - wrong_name), _share(N - wrong), _share(conf), str(wrong)], row
        if "°" not in row:
            assert cells[5] == str(wrong_name), row
        # every wrong answer is listed, with the printing it was and the one it was taken for
        for i in range(wrong):
            j = (i + 2) % N if i < wrong_name else i ^ 1
            assert (f"| Name {i // 2} (s{i} {i}) | Name {j // 2} (s{j} {j}) | {100 * k + i} | scripted |") in md, (row, i)
    assert f"## Confident and wrong: {total}\n" in md
    # by kind of card: the station camera's own rows only
    for level in ("clean", "expected", "harsh"):
        k = list(_conditions()).index(f"{level} | {real_eval.SOURCES['camera']}")
        wrong, _, conf = _plan(k)
        for s, group in enumerate(("random", "basic land")):
            cells = _cells(md, f"{level} | stratum: {group}")
            assert cells[0] == str(N // 2)
            assert cells[3:] == [_share(len(range(s, conf, 2)), N // 2), str(len(range(s, wrong, 2)))], (level, group)


def test_glare_off_uses_the_same_pose_as_glare_on(scripted, capsys):
    run, seen, _ = scripted
    run(capsys)
    rows = list(_conditions())
    for level in ("expected", "harsh"):
        on, off = rows.index(f"{level} | {real_eval.SOURCES['camera']}"), rows.index(f"{level} | {real_eval.NO_GLARE}")
        assert [seen[on, i] for i in range(N)] == [seen[off, i] for i in range(N)]
    assert len({seen[0, i] for i in range(N)}) == N


def test_check_passes_when_nothing_certain_is_wrong(scripted, capsys):
    run, _, behave = scripted
    behave["plan"] = lambda k: (0, 0, 5)
    code, md = run(capsys, "--check")
    assert code is None
    assert "## Confident and wrong: 0\n\nNone." in md


@pytest.mark.parametrize("bad", range(12))
def test_check_fails_on_one_wrong_answer_under_any_condition(scripted, capsys, bad):
    run, _, behave = scripted
    behave["plan"] = lambda k: (int(k == bad), 0, 5)
    code, md = run(capsys, "--check")
    assert isinstance(code, str) and code.startswith("::error::") and "1 of 12 photos confident and wrong" in code
    assert code.count("::error::") == 1
    assert "## Confident and wrong: 1\n" in md         # the report is printed before the check fails


def _tallies(**kw):
    t = {}
    for key in ([(s, lv) for lv in real_eval.LEVEL_NAMES for s in real_eval.SOURCES]
                + [(real_eval.NO_GLARE, lv) for lv in real_eval.NO_GLARE_LEVELS] + [("tilt", x) for x in real_eval.TILT_SWEEP]):
        t[key] = real_eval.Tally()
        t[key].__dict__.update({"n": 5, "conf": 2, **kw})
    return t


def test_check_fails_when_nothing_was_scored_or_nothing_was_certain():
    assert real_eval.camera_faults(_tallies()) == []
    assert len(real_eval.camera_faults({})) == 12 and len(real_eval.camera_faults({}, sweep=False)) == 8
    assert "no photo was scored" in real_eval.camera_faults(_tallies(n=0))[0]
    assert "reported confident" in real_eval.camera_faults(_tallies(conf=0))[0]


def test_check_fails_on_a_wrong_name_reported_certain_with_the_printing_open():
    assert "wrong card name reported as certain" in real_eval.camera_faults(_tallies(named_wrong=1))[0]
