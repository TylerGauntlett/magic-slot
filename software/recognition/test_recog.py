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


@pytest.mark.parametrize("short", [320, 360, 480, 720, 745, 1080, 1268, 1280, 1296, 2592])
def test_the_outline_is_centred_on_the_card_at_every_picture_size(short):
    """An even closing kernel, which half of picture sizes got, put the outline 2 px right and down (T-0315)."""
    w, h = short, int(short * 1.4)
    x, y = w // 8, h // 8
    photo = np.full((h, w, 3), 110, np.uint8)
    photo[y:h - y, x:w - x] = 20
    for quad in recog.locate(photo):
        assert np.abs(quad.mean(axis=0) - [(w - 1) / 2, (h - 1) / 2]).max() <= 0.5


def test_the_closing_kernel_is_odd_at_every_picture_size(monkeypatch):
    sides = []
    kernel = recog.cv2.getStructuringElement
    monkeypatch.setattr(recog.cv2, "getStructuringElement", lambda shape, size: (sides.append(size), kernel(shape, size))[1])
    for short in range(300, 3100, 20):                   # every kernel side from the smallest to a full-size photo's
        recog.locate(np.zeros((short, short + 8, 3), np.uint8))
    assert len(sides) == 140 and all(a == b and a % 2 for a, b in sides)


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


# ---------------------------------------------------------------- T-0073: the printing decision

def _rec(set_code, number, **kw):
    return dict({"id": set_code + number, "name": "N", "set": set_code, "collector_number": number, "frame": "2015"}, **kw)


def test_printed_line_rule():
    ordinary = recog.printed_line(_rec("xln", "243"))
    assert (ordinary.number, ordinary.sets, ordinary.plain) == ("243", ("xln",), True)
    prerelease = recog.printed_line(_rec("pxln", "243s", promo=True, promo_types=["prerelease", "datestamped"], set_type="promo"))
    assert (prerelease.number, prerelease.sets, prerelease.plain) == ("243", ("pxln", "xln"), False)
    the_list = recog.printed_line(_rec("plst", "MM3-75", set_type="masters"))
    assert the_list.number == "75" and "mm3" in the_list.sets and not the_list.plain
    assert recog.printed_line(_rec("mb1", "1234")).number is None            # renumbered: printed line unknown
    assert recog.printed_line(_rec("ulst", "42")).number is None             # prints 072/096 UND (vision-real run)
    assert recog.printed_line(_rec("lea", "232", frame="1993")).sets == ()   # old frame: no set code printed
    assert recog.printed_line(_rec("m21", "007")).number == "7"


def test_lines_differ_only_when_provable():
    L = recog.printed_line
    xln = L(_rec("xln", "243"))
    assert not recog.lines_differ(xln, L(_rec("pxln", "243s", promo=True)))          # prerelease twin
    assert not recog.lines_differ(L(_rec("mm3", "75")), L(_rec("plst", "MM3-75")))   # The List twin
    assert not recog.lines_differ(xln, L(_rec("mb1", "99")))                         # unknown line rivals everything
    assert recog.lines_differ(xln, L(_rec("xln", "244")))
    assert recog.lines_differ(xln, L(_rec("m19", "243")))                            # two ordinary sets, same number
    assert not recog.lines_differ(xln, L(_rec("prm", "243", promo=True)))            # a promo is not taken at its word
    assert not recog.lines_differ(L(_rec("sb0", "5")), L(_rec("sbo", "5")))          # codes OCR cannot tell apart


def test_line_score_uses_the_printed_line():
    text = "243/279 R\nXLN EN JOHN AVON"
    assert recog.line_score(text, recog.printed_line(_rec("pxln", "243s", promo=True))) == 2
    assert recog.line_score(text, recog.printed_line(_rec("xln", "243"))) == 2
    assert recog.line_score(text, recog.printed_line(_rec("mb1", "243"))) == 0
    assert recog.line_score("243 XLN", recog.printed_line(_rec("lea", "243", frame="1993"))) == 1


@pytest.fixture(scope="module")
def twins():
    """A card with an ordinary printing, a prerelease twin that prints the same line (it differs by a small
    stamp), an unrelated-set reprint, and a card with one printing."""
    spec = dict(name="Vental Oruk", art_seed=77, set_code="xln", number="243", total=279, rarity="R", frame_rgb=(70, 110, 170))
    ordinary = synth.render(**spec)
    stamped = ordinary.copy()
    import cv2
    cv2.putText(stamped, "29 SEP 17", (560, 1040), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (40, 200, 230), 2, cv2.LINE_AA)
    reprint = synth.render(**dict(spec, set_code="m19", number="101", total=280))
    single = synth.render("Solnyx Drael", 78, "dom", "012", 269, "U", (170, 70, 60))
    recs = [_rec("xln", "243", id="ordinary", name="Vental Oruk"),
            _rec("pxln", "243s", id="stamped", name="Vental Oruk", promo=True, promo_types=["prerelease", "datestamped"], set_type="promo"),
            _rec("m19", "101", id="reprint", name="Vental Oruk"),
            _rec("dom", "12", id="single", name="Solnyx Drael")]
    masters = dict(ordinary=ordinary, stamped=stamped, reprint=reprint, single=single)
    index = recog.Index([recog.record_from_scryfall(r) for r in recs],
                        [recog.hash_card(synth.reference_image(masters[r["id"]])) for r in recs])
    return masters, index


def test_twins_are_never_confident_and_come_back_as_candidates(twins):
    masters, index = twins
    for truth in ("ordinary", "stamped"):
        for seed in range(3):
            ev = index.measure(synth.photograph(masters[truth], "clean", np.random.default_rng(seed)))
            res = index.decide(ev)
            assert res.name == "Vental Oruk" and res.name_confident
            assert not res.confident, "two printings print 243 XLN: neither may be reported as certain"
            assert set(res.candidates) == {"ordinary", "stamped"}
            assert res.outcome == "name_only"
            assert res.card_id == res.candidates[0]
    # the old rule read "243 XLN", matched only Scryfall's `xln 243`, and called the stamped card ordinary
    ev = index.measure(synth.photograph(masters["stamped"], "clean", np.random.default_rng(0)))
    old = index.decide(ev, rule="legacy")
    assert old.confident and old.card_id == "ordinary"


def test_distinct_line_and_single_printing_stay_confident(twins):
    masters, index = twins
    res = index.identify(synth.photograph(masters["reprint"], "clean", np.random.default_rng(1)))
    assert res.confident and res.card_id == "reprint" and res.candidates == ["reprint"]
    res = index.identify(synth.photograph(masters["single"], "clean", np.random.default_rng(2)))
    assert res.confident and res.card_id == "single" and res.reason == "only printing"


def test_number_without_set_code_is_not_enough(twins):
    masters, index = twins
    ev = index.measure(synth.photograph(masters["reprint"], "clean", np.random.default_rng(1)))
    ev.ocr_text = "101/280 R"
    res = index.decide(ev)
    assert not res.confident and res.name_confident and res.candidates[0] == "reprint" and len(res.candidates) == 3
    assert index.decide(ev, rule="number").confident
    ev.ocr_text = ""
    res = index.decide(ev)
    assert not res.confident and len(res.candidates) == 3
