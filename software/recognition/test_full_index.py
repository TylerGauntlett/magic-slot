"""Unit tests for the full-index tooling that need no network (T-0185): the printing-rule field check, the shard
merge, the file-host check, the manifest check and the scoring of test photos against a stored index."""
import gzip
import json

import numpy as np
import pytest

import full_index
import recog
import synth


def rec(**over):
    r = {"id": "a", "name": "A", "set": "abc", "collector_number": "1", "frame": "2015", "promo": False,
         "promo_types": [], "variation": False, "set_type": "expansion"}
    r.update(over)
    return r


# ---------------------------------------------------------------- missing_line_fields

def test_complete_records_pass():
    assert full_index.missing_line_fields([rec(), rec(id="b", set_type=None)]) == []


@pytest.mark.parametrize("field", recog.LINE_FIELDS)
def test_a_record_without_a_line_field_is_named(field):
    r = rec(id="bad")
    del r[field]
    assert full_index.missing_line_fields([rec(), r]) == ["bad"]


@pytest.mark.parametrize("field", ["frame", "promo", "promo_types", "variation"])
def test_none_counts_as_missing_except_set_type(field):
    assert full_index.missing_line_fields([rec(id="bad", **{field: None})]) == ["bad"]


def test_promo_types_must_be_a_list():
    assert full_index.missing_line_fields([rec(id="bad", promo_types="stamped")]) == ["bad"]


# ---------------------------------------------------------------- merge

def write_plan_and_shards(tmp_path, faces, n_shards=2):
    data, shards = tmp_path / "data", tmp_path / "parts"
    data.mkdir()
    with gzip.open(data / "plan.json.gz", "wt") as f:
        json.dump(faces, f)
    rng = np.random.default_rng(0)
    for s in range(n_shards):
        d = shards / f"shard-{s}"
        d.mkdir(parents=True)
        rows = np.arange(s, len(faces), n_shards)
        np.savez_compressed(d / f"shard-{s}.npz", rows=rows,
                            hashes=rng.integers(0, 256, (len(rows), 32), dtype=np.uint8))
        (d / f"shard-{s}.json").write_text(json.dumps({"failed": 0, "failed_ids": [], "megabytes": 1, "seconds": 2,
                                                         "hash_seconds": 0.1, "pause": 0.1}))
    return data, shards


def plan_faces(n):
    return [{**rec(id=f"id{i}", name=f"N{i % 3}"), "face": 0, "normal": "https://cards.scryfall.io/n.jpg",
             "large": "https://cards.scryfall.io/l.jpg", "printings_of_name": 1} for i in range(n)]


class Args:
    def __init__(self, **kw):
        self.__dict__.update(kw)


def test_merge_joins_shards_in_plan_order(tmp_path):
    data, shards = write_plan_and_shards(tmp_path, plan_faces(7))
    full_index.cmd_merge(Args(data=str(data), shards=str(shards)))
    index = recog.Index.load(str(data / "index.npz"))
    assert [r["id"] for r in index.records] == [f"id{i}" for i in range(7)]
    assert index.hashes.shape == (7, 32)
    assert all(set(recog.LINE_FIELDS) <= set(r) for r in index.records)
    assert "normal" not in index.records[0] and "large" not in index.records[0]    # no addresses in the index
    assert json.loads((data / "build.json").read_text())["hashed"] == 7


@pytest.mark.parametrize("field", ["promo", "set_type"])
def test_merge_refuses_a_record_without_a_line_field(tmp_path, field):
    faces = plan_faces(4)
    del faces[2][field]                       # used to die with KeyError before the message (review of T-0074)
    data, shards = write_plan_and_shards(tmp_path, faces)
    with pytest.raises(SystemExit) as e:
        full_index.cmd_merge(Args(data=str(data), shards=str(shards)))
    assert "lack" in str(e.value) and "id2" in str(e.value) and "Not writing the index" in str(e.value)
    assert not (data / "index.npz").exists()


# ---------------------------------------------------------------- the file host

@pytest.mark.parametrize("url", ["https://cards.scryfall.io/large/front/a/b/x.jpg?1", "https://data.scryfall.io/x.json.gz",
                                 "https://CARDS.scryfall.io:443/x.jpg"])
def test_scryfall_file_origin_accepted(url):
    assert full_index.is_scryfall_file(url)


@pytest.mark.parametrize("url", ["https://example.com/cards.scryfall.io/x.jpg", "https://example.com/?u=.scryfall.io/",
                                 "http://cards.scryfall.io/x.jpg", "https://scryfall.io.example.com/x.jpg",
                                 "https://api.scryfall.com/cards/x", "https://cards.scryfall.io:8080/x.jpg",
                                 "https://cards.scryfall.io:bad/x.jpg", "", None])
def test_other_hosts_refused(url):
    assert not full_index.is_scryfall_file(url)


def test_fetch_image_never_calls_another_host():
    class Boom:
        def get(self, *a, **k):
            raise AssertionError("fetched")
    assert full_index.fetch_image(Boom(), "https://example.com/x.scryfall.io/a.jpg") == (None, 0)


# ---------------------------------------------------------------- verify

def test_verify_accepts_the_right_file_and_refuses_another(tmp_path):
    f = tmp_path / "index.npz"
    f.write_bytes(b"abc")
    good = tmp_path / "good.json"
    good.write_text(json.dumps({"sha256": full_index.sha256_of(f), "faces": 1}))
    assert full_index.verify_index(f, good)["faces"] == 1
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"sha256": "0" * 64}))
    with pytest.raises(SystemExit, match="Not using it"):
        full_index.verify_index(f, bad)
    empty = tmp_path / "empty.json"
    empty.write_text(json.dumps({"sha256": ""}))
    with pytest.raises(SystemExit, match="no sha256"):
        full_index.verify_index(f, empty)


# ---------------------------------------------------------------- scoring a stored index

def test_truth_rows_counts_printings_and_marks_missing_addresses():
    recs = [rec(id="a", name="X"), rec(id="a", name="X", face=1), rec(id="b", name="X"), rec(id="c", name="Y")]
    truth = full_index.truth_rows(recs, {("a", 0): "u0", ("a", 1): "u1", ("c", 0): "u2"})
    assert truth(0)["printings_of_name"] == 2 and truth(0)["large"] == "u0"
    assert truth(1)["large"] == "u1"                       # a back face has its own address
    assert truth(2) is None                                 # no address: lost, not scored
    assert truth(3)["printings_of_name"] == 1


def test_ci_marks():
    ok = {"scored": 1500, "confident_wrong_name": 0, "name_certain_wrong": 0, "confident_wrong_printing": 0}
    assert full_index.ci_mark(ok) == {"TH-R1a": True, "TH-R1b": True}
    assert full_index.ci_mark({**ok, "scored": 1499}) == {"TH-R1a": False, "TH-R1b": False}
    assert full_index.ci_mark({**ok, "confident_wrong_printing": 1}) == {"TH-R1a": True, "TH-R1b": False}
    assert full_index.ci_mark({**ok, "name_certain_wrong": 1})["TH-R1a"] is False


@pytest.fixture(scope="module")
def stand_in():
    recs, specs = synth.make_collection(12, seed=9)
    masters = {r["id"]: synth.render(**specs[r["id"]]) for r in recs}
    records = [recog.record_from_scryfall(r) for r in recs]
    index = recog.Index(records, [recog.hash_card(synth.reference_image(masters[r["id"]])) for r in recs])
    return index, masters


def test_score_photos_scores_every_drawn_face_and_counts_the_lost(stand_in, monkeypatch):
    index, masters = stand_in
    monkeypatch.setattr(full_index, "PAUSE", 0)
    monkeypatch.setattr(full_index, "fetch_image", lambda s, url: (masters[url].copy(), 1))
    large_of = {(r["id"], 0): r["id"] for r in index.records[1:]}            # row 0 has no address
    lines = []
    summary = full_index.score_photos(index, full_index.truth_rows(index.records, large_of), 12, "[t]", lines.append, session=object())
    assert summary["requested"] == 12 and summary["lost"] == 1 and summary["scored"] == 11
    assert summary["confident_wrong_printing"] == 0 and summary["confident_wrong_name"] == 0
    text = "\n".join(lines)
    assert "| all | 11 |" in text and "1 photos could not be made" in text


def test_other_sizes_are_counted_beside_the_draw_and_do_not_change_it(stand_in, monkeypatch):
    index, masters = stand_in
    monkeypatch.setattr(full_index, "PAUSE", 0)
    monkeypatch.setattr(full_index, "fetch_image", lambda s, url: (masters[url].copy(), 1))
    seen = []
    identify = index.identify
    monkeypatch.setattr(index, "identify", lambda photo: (seen.append(min(photo.shape[:2])), identify(photo))[1])
    truth = full_index.truth_rows(index.records, {(r["id"], 0): r["id"] for r in index.records})
    plain = full_index.score_photos(index, truth, 4, "[t]", lambda *_: None, session=object())
    seen.clear()
    lines = []
    both = full_index.score_photos(index, truth, 4, "[t]", lines.append, session=object(), sizes=(1280, 720))
    assert seen == [1268, 1280, 720] * 4
    assert plain["sizes"] == {} and list(both["sizes"]) == ["1268", "1280", "720"]
    assert {k: v for k, v in both.items() if k != "sizes"} == {k: v for k, v in plain.items() if k != "sizes"}
    text = "\n".join(lines)
    assert "| 1280 px | 4 |" in text and "| 720 px | 4 |" in text and "| all | 4 |" in text


def test_a_larger_draw_contains_the_smaller_one(stand_in, monkeypatch):
    """The same seed photographs the same faces first, so 1,500 contains T-0074's 1,200."""
    index, masters = stand_in
    seen = []
    monkeypatch.setattr(full_index, "PAUSE", 0)
    monkeypatch.setattr(full_index, "fetch_image", lambda s, url: (seen.append(url), (None, 0))[1])
    truth = full_index.truth_rows(index.records, {(r["id"], 0): r["id"] for r in index.records})
    full_index.score_photos(index, truth, 5, "[t]", lambda *_: None, session=object())
    small = list(seen)
    seen.clear()
    full_index.score_photos(index, truth, 9, "[t]", lambda *_: None, session=object())
    assert seen[:5] == small


# ---------------------------------------------------------------- memory figures (real_eval.maxrss_mb)

def test_peak_memory_is_the_childs_own_not_the_parents():
    """ru_maxrss carries a parent's peak across fork and exec (T-0074); maxrss_mb must not."""
    import pathlib
    import subprocess
    import sys
    big = np.ones(300 * 2 ** 20 // 8)                       # 300 MB, touched, in this (parent) process
    child = float(subprocess.run([sys.executable, "-c", "import real_eval; print(real_eval.maxrss_mb())"],
                                 cwd=pathlib.Path(__file__).parent, capture_output=True, text=True, check=True).stdout)
    assert big.sum() > 0
    assert child < 250, f"child reported {child:.0f} MB: the parent's 300 MB leaked into its figure"


# ---------------------------------------------------------------- station-time fails when it should (T-0282)

def test_station_failures_names_each_reason():
    assert full_index.station_failures(0.41, 0, 40, 40) == []
    assert full_index.station_failures(1.0, 0, 36, 40) == []                      # at the limits: still green
    slow, = full_index.station_failures(1.01, 0, 40, 40)
    wrong, = full_index.station_failures(0.41, 1, 40, 40)
    lost, = full_index.station_failures(0.41, 0, 35, 40)
    off, = full_index.station_failures(0.41, 0, 40, 40, place_off_mm=94.5)       # T-0282: a card laid across
    assert "94.50 mm off" in off and "over the limit" in slow and "confident and wrong" in wrong and "named right" in lost


def test_station_time_prints_its_figures_and_exits_1_over_the_limit(tmp_path, capsys):
    recs, specs = synth.make_collection(3, seed=99)
    recog.Index([recog.record_from_scryfall(r) for r in recs],
                [recog.hash_card(synth.reference_image(synth.render(**specs[r["id"]]))) for r in recs]
                ).save(tmp_path / "index.npz")
    args = ["station-time", "--index", str(tmp_path / "index.npz"), "--photos", "2", "--no-ocr"]
    full_index.main(args + ["--limit", "60"])
    out = capsys.readouterr().out
    assert "Verdict: passed" in out and "Without OCR" in out and "| 2 of 2 |" in out
    with pytest.raises(SystemExit) as e:
        full_index.main(args + ["--limit", "0"])
    assert e.value.code == 1
    out = capsys.readouterr().out
    assert "Verdict: **failed**" in out and "named right" in out.lower() and "| Way of finding the card |" in out
