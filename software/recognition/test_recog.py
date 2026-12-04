import json

import numpy as np
import pytest

import recog
import synth


@pytest.fixture(scope="module")
def pool():
    recs, specs = synth.make_collection(60, seed=5)
    masters = {r["id"]: synth.render(**specs[r["id"]]) for r in recs}
    index = recog.Index([recog.record_from_scryfall(r) for r in recs],
                        [recog.hash_card(synth.reference_image(masters[r["id"]])) for r in recs])
    return recs, specs, masters, index


def test_hash_is_256_bits_and_stable():
    img = synth.render("A B", 1, "abc", "001", 10, "C", (70, 110, 170))
    ref = synth.reference_image(img)
    h = recog.hash_card(ref)
    assert h.shape == (32,)
    assert recog.hamming(h, h[None, :])[0] == 0
    other = recog.hash_card(synth.reference_image(synth.render("C D", 2, "abc", "002", 10, "C", (70, 110, 170))))
    assert recog.hamming(h, other[None, :])[0] > 60


def test_locate_finds_a_rotated_card(pool):
    recs, specs, masters, _ = pool
    photo = synth.photograph(masters[recs[0]["id"]], "expected", np.random.default_rng(1))
    quads = recog.locate(photo)
    assert len(quads) == 2
    q = quads[0]
    w, h = np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[3] - q[0])
    assert h / w == pytest.approx(680 / 488, rel=0.03)
    assert w == pytest.approx(synth.MW, rel=0.06)


def test_blank_photo_gives_no_card(pool):
    res = pool[3].identify(np.full((800, 600, 3), 110, np.uint8))
    assert res.card_id is None and not res.confident


def test_clean_photos_identify_exactly(pool):
    recs, specs, masters, index = pool
    rng = np.random.default_rng(2)
    for r in recs[:12]:
        res = index.identify(synth.photograph(masters[r["id"]], "clean", rng))
        assert res.name == r["name"]
        if res.confident:
            assert res.card_id == r["id"]


def test_upside_down_card_is_read(pool):
    recs, specs, masters, index = pool
    r = recs[3]
    res = index.identify(synth.photograph(masters[r["id"]], "clean", np.random.default_rng(3), upside_down=True))
    assert res.card_id == r["id"]


def test_reprints_without_ocr_go_to_review(pool):
    recs, specs, masters, index = pool
    twins = [r for r in recs if len(index.by_name[r["name"]]) > 1
             and len({specs[recs[j]["id"]]["frame_rgb"] for j in index.by_name[r["name"]]}) == 1]
    assert twins, "the pool should contain reprints that share art and frame"
    res = index.identify(synth.photograph(masters[twins[0]["id"]], "clean", np.random.default_rng(4)), use_ocr=False)
    assert res.name == twins[0]["name"] and not res.confident


def test_unknown_card_is_not_confident(pool):
    stranger = synth.render("Not Indexed", 987654, "zzz", "999", 999, "R", (60, 60, 70))
    res = pool[3].identify(synth.photograph(stranger, "clean", np.random.default_rng(5)))
    assert not res.confident


def test_collector_score():
    assert recog.collector_score("362/363 R\nY1Z EN T A", "y1z", "362") == 2
    assert recog.collector_score("139/299 U\nSBO EN", "sb0", "139") == 2          # O read for 0
    assert recog.collector_score("154/184 M\n9GLEN M A", "9gl", "154") == 2      # set code run into the next word
    assert recog.collector_score("54/184 M\nABC EN", "abc", "054") == 2          # leading zeros ignored
    assert recog.collector_score("362/363 R\nXXX EN", "y1z", "362") == 1
    assert recog.collector_score("361/363 R\nY1Z EN", "y1z", "362") == 0         # set code alone is not enough
    assert recog.collector_score("", "y1z", "362") == 0


def test_index_round_trip(tmp_path, pool):
    index = pool[3]
    p = tmp_path / "index.npz"
    index.save(p)
    again = recog.Index.load(p)
    assert again.records == index.records and np.array_equal(again.hashes, index.hashes)


def test_read_bulk_streams_an_array(tmp_path):
    cards = [{"id": str(i), "name": "N%d" % i, "set": "abc", "collector_number": str(i), "text": "x, [y] {z}"} for i in range(500)]
    p = tmp_path / "bulk.json"
    p.write_text("[\n" + ",\n".join(json.dumps(c) for c in cards) + "\n]")
    assert list(recog.read_bulk(p)) == cards
    p.write_text(json.dumps(cards))                       # same data on one line
    assert list(recog.read_bulk(p)) == cards
    p.write_text("[]")
    assert list(recog.read_bulk(p)) == []


def test_cli_end_to_end(tmp_path, capsys):
    import cli
    cli.main(["demo-data", str(tmp_path), "--n", "30", "--photos", "4"])
    (tmp_path / "images" / next(iter(sorted(p.name for p in (tmp_path / "images").iterdir())))).unlink()   # one missing image
    cli.main(["build-index", "--bulk", str(tmp_path / "bulk.json"), "--images", str(tmp_path / "images"),
              "--out", str(tmp_path / "index.npz")])
    assert "indexed 29 printings, skipped 1" in capsys.readouterr().out
    photos = sorted(str(p) for p in (tmp_path / "photos").iterdir())
    cli.main(["identify", "--index", str(tmp_path / "index.npz")] + photos)
    lines = [json.loads(l) for l in capsys.readouterr().out.strip().splitlines()]
    assert len(lines) == len(photos)
    indexed = set(recog.Index.load(tmp_path / "index.npz").by_name)
    for l in lines:
        stem = l["photo"].rsplit("/", 1)[1][:-4]
        if l["confident"]:
            assert l["id"] == stem
