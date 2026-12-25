"""The monthly refresh of the index and the two gates before a release (T-0238). Stand-in faces; nothing is downloaded."""
import copy
import gzip
import json

import cv2
import numpy as np
import pytest

import full_index
import index_refresh as R
import recog
import renumber_audit

OLD, NEW = 1_600_000_000, 1_796_500_000             # picture stamps: long before and after the base's file
BASE_TIME = 1_796_400_000                           # 2026-12-04, the base's Default Cards file


def picture(seed):
    rng = np.random.default_rng(seed)
    return cv2.resize(rng.integers(0, 255, (12, 9, 3), np.uint8), (recog.CANON_W, recog.CANON_H), interpolation=cv2.INTER_CUBIC)


def url(name, stamp=OLD):
    return f"https://cards.scryfall.io/normal/front/{name}.jpg?{stamp}"


def face(i, stamp=OLD, **over):
    f = {k: "x" for k in full_index.KEEP}
    f.update(id=f"id{i:04d}", name=f"Card {i}", collector_number=str(i), promo=False, promo_types=[], variation=False,
             set_type="expansion", face=0, normal=url(i, stamp), large=url(i, stamp), printings_of_name=1)
    return {**f, **over}


def record(f):
    return {k: f[k] for k in (*full_index.KEEP, "face")}


class Session:
    """Serves picture(seed) as PNG for each address; an address in `gone` answers 404."""
    def __init__(self, faces, seeds=None, gone=()):
        self.by_url = {f["normal"]: (seeds or {}).get(f["id"], int(f["id"][2:])) for f in faces}
        self.gone, self.asked = set(gone), []

    def get(self, u, timeout=0):
        self.asked.append(u)
        r = type("Response", (), {})()
        r.status_code = 404 if u in self.gone else 200
        r.content = b"" if u in self.gone else cv2.imencode(".png", picture(self.by_url[u]))[1].tobytes()
        return r


def base_index(faces):
    return recog.Index([record(f) for f in faces], [recog.hash_card(picture(int(f["id"][2:]))) for f in faces])


def planned(faces, base):
    todo, kept, n = R.split(faces, base.records, BASE_TIME)
    return {"tag": "index-20270105", "base_release": "index-20261204", "todo": todo, "kept": kept, "counts": n}


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch):
    monkeypatch.setattr(full_index.time, "sleep", lambda s: None)


# ---------------------------------------------------------------- which faces are hashed

def test_only_new_faces_and_replaced_pictures_are_hashed():
    base = base_index([face(i) for i in range(5)])
    faces = [face(1), face(2, NEW), face(3, normal="https://cards.scryfall.io/normal/front/3.jpg"), face(4), face(4, face=1), face(9)]
    todo, kept, n = R.split(faces, base.records, BASE_TIME)
    assert todo == [1, 2, 4, 5]                       # replaced, no stamp, a new side, a new card
    assert kept == [[0, 1], [3, 4]]
    assert (n["new"], n["picture_replaced"], n["no_stamp"], n["dropped"]) == (2, 1, 1, 1)     # id 0 is gone


def test_a_picture_stamped_within_a_day_of_the_last_file_is_hashed_again():
    base = base_index([face(0)])
    assert R.split([face(0, BASE_TIME - R.STAMP_MARGIN)], base.records, BASE_TIME)[0] == []
    assert R.split([face(0, BASE_TIME - R.STAMP_MARGIN + 1)], base.records, BASE_TIME)[0] == [0]


def test_a_flood_of_new_faces_or_a_shrunken_file_stops_the_refresh():
    ok = {"to_hash": R.MAX_HASH, "dropped": 10, "base_faces": 1000}
    assert R.split_faults(ok) == []
    assert "rebuild-full" in R.split_faults({**ok, "to_hash": R.MAX_HASH + 1})[0]
    assert "gone from Default Cards" in R.split_faults({**ok, "dropped": 11})[0]


# ---------------------------------------------------------------- the build

def test_build_equals_a_full_build_and_fetches_no_more_than_it_must(monkeypatch):
    monkeypatch.setattr(R, "CHECK_FACES", 5)
    base = base_index([face(i) for i in range(40)])
    faces = [face(i, name="Renamed" if i == 7 else f"Card {i}") for i in range(1, 40)] + [face(50), face(51)]
    s = Session(faces)
    index, b = R.build(faces, base, planned(faces, base), s, 0)
    want = base_index(faces)
    assert index.records == want.records and (index.hashes == want.hashes).all()
    assert index.records[6]["name"] == "Renamed"           # a kept face takes its fields from the new file
    assert len(s.asked) == 2 + 5 and b["hashed_now"] == 2 and b["checked"] == 5 and b["check_changed"] == []
    assert R.build_faults(b) == []


def test_a_kept_picture_that_changed_without_a_new_stamp_is_seen():
    faces = [face(i) for i in range(30)]
    base = base_index(faces)
    index, b = R.build(faces, base, planned(faces, base), Session(faces, seeds={"id0003": 777}), 0)
    assert [x[0] for x in b["check_changed"]] == ["id0003"]
    assert (index.hashes[3] == recog.hash_card(picture(777))).all()       # and its new hash is used
    assert "rebuild-full" in R.build_faults(b)[0]


def test_a_face_that_cannot_be_fetched_is_left_out_so_next_month_hashes_it():
    base = base_index([face(0), face(1)])
    faces = [face(0), face(1, NEW), face(2)]
    index, b = R.build(faces, base, planned(faces, base), Session(faces, gone=[faces[1]["normal"]]), 0)
    assert [r["id"] for r in index.records] == ["id0000", "id0002"] and b["failed"] == 1
    assert "could not be fetched" in R.build_faults(b)[0]                 # 1 of 2 is far over the share
    assert R.split([face(1, NEW)], index.records, NEW + 10 * R.STAMP_MARGIN)[0] == [0]


# ---------------------------------------------------------------- the plan, from a file

def card(i, stamp=OLD):
    return {"id": f"id{i:04d}", "name": f"Card {i}", "lang": "en", "games": ["paper"], "set": "tst", "set_name": "Test",
            "collector_number": str(i), "frame": "2015", "released_at": "2020-01-01", "set_type": "expansion",
            "image_uris": {"normal": url(i, stamp), "large": url(i, stamp)}, "oracle_id": f"o{i}", "illustration_id": f"a{i}"}


@pytest.fixture
def published(tmp_path):
    faces = [face(i, set="tst", frame="2015") for i in range(4)]
    base_index(faces).save(str(tmp_path / "index.npz"))
    man = {"sha256": full_index.sha256_of(tmp_path / "index.npz"), "hash_version": 1,
           "bulk_file": "default-cards-20261204100628.jsonl.gz", "bulk_updated_at": "2026-12-04T10:06:28.000+00:00"}
    (tmp_path / "index.json").write_text(json.dumps(man))
    return tmp_path


def run_plan(d, monkeypatch, cards, name, version=1):
    import real_eval
    bulk = d / "bulk.jsonl.gz"
    with gzip.open(bulk, "wt") as f:
        f.writelines(json.dumps(c) + "\n" for c in cards)
    monkeypatch.setattr(real_eval, "download_bulk", lambda tmp: (
        {"updated_at": "2027-01-05T10:06:28.000+00:00"}, "https://data.scryfall.io/" + name, bulk, 1.0))
    monkeypatch.setenv("GITHUB_OUTPUT", str(d / "out.txt"))
    R.main(["plan", "--base-index", str(d / "index.npz"), "--base-manifest", str(d / "index.json"),
            "--hash-version", str(version), "--out", str(d / "plan")])
    return dict(x.split("=") for x in (d / "out.txt").read_text().split())


def test_plan_hands_on_the_faces_the_base_and_the_audits_candidates(published, monkeypatch):
    out = run_plan(published, monkeypatch, [card(i) for i in range(5)], "default-cards-20270105100628.jsonl.gz")
    assert out == {"newer": "true", "tag": "index-20270105", "base": "index-20261204"}
    plan = json.loads((published / "plan" / "refresh.json").read_text())
    assert plan["todo"] == [4] and len(plan["kept"]) == 4
    info = json.loads((published / "plan" / "audit" / "fields.json").read_text())["info"]
    assert renumber_audit.audit_key(info["bulk_file"]) == "renumber-audit-default-cards-20270105100628"
    assert not (published / "bulk.jsonl.gz").exists()


def test_plan_does_nothing_when_the_release_is_as_new_as_the_file(published, monkeypatch):
    out = run_plan(published, monkeypatch, [card(0)], "default-cards-20261204220000.jsonl.gz")
    assert out["newer"] == "false" and not (published / "plan" / "refresh.json").exists()


def test_plan_refuses_hashes_of_another_version(published, monkeypatch):
    with pytest.raises(SystemExit, match="rebuild-full"):
        run_plan(published, monkeypatch, [card(0)], "default-cards-20270105100628.jsonl.gz", version=2)


# ---------------------------------------------------------------- the gates

SCORE = {"scored": 1500, "confident_wrong_printing": 0, "confident_wrong_name": 0, "name_certain_wrong": 0, "review": 786}
AUDIT = {"bulk_file": "default-cards-20270105100628.jsonl.gz", "cards": 100, "fetched": 100, "missing": [],
         "listed": list(recog.RENUMBERED_SETS)}
BULK = AUDIT["bulk_file"]


@pytest.mark.parametrize("over", [{"scored": 1499}, {"confident_wrong_printing": 1}, {"confident_wrong_name": 1},
                                  {"name_certain_wrong": 1}, {"index_sha256": "other"}])
def test_photo_gate(over):
    good = {**SCORE, "index_sha256": "abc"}
    assert R.photo_gate(good, "abc") == []
    assert len(R.photo_gate({**good, **over}, "abc")) == 1


@pytest.mark.parametrize("over", [{"missing": ["new"]}, {"fetched": 94}, {"cards": 0, "fetched": 0}, {"listed": ["ulst"]},
                                  {"bulk_file": "default-cards-20261205220652.jsonl.gz"}])
def test_audit_gate(over):
    assert R.audit_gate(AUDIT, BULK) == []
    assert len(R.audit_gate({**AUDIT, **over}, BULK)) == 1


@pytest.fixture
def ready(tmp_path):
    base_index([face(i) for i in range(4)]).save(str(tmp_path / "index.npz"))
    files = {"plan-stats": {"bulk_file": BULK, "bulk_updated_at": "2027-01-05T10:06:28.000+00:00", "eligible_faces": 4},
             "build": {"hashed": 4, "failed": 0, "base_release": "index-20261204", "built_by_run": "run", "built_on": "2027-01-05"},
             "score": {**SCORE, "index_sha256": full_index.sha256_of(tmp_path / "index.npz")}, "verdicts": copy.deepcopy(AUDIT)}
    for k, v in files.items():
        (tmp_path / f"{k}.json").write_text(json.dumps(v))
    return tmp_path, files


def test_past_both_gates_the_manifest_and_notes_are_written(ready):
    d, _ = ready
    R.main(["gate", "--dir", str(d), "--hash-version", "1"])
    m = full_index.verify_index(d / "index.npz", d / "index.json")
    assert m["audit"]["result"].startswith("passed") and m["audit"]["renumbered_sets"] == sorted(recog.RENUMBERED_SETS)
    assert (m["base_release"], m["faces"], m["hash_version"]) == ("index-20261204", 4, 1)
    text = (d / "notes.md").read_text()
    assert "exactly the release pinned in `release/firmware/versions.env`" in text and "newest release it can" not in text


@pytest.mark.parametrize("name,over", [("score", {"confident_wrong_name": 1}), ("verdicts", {"missing": ["new"]})])
def test_one_failed_gate_writes_nothing_to_release(ready, name, over):
    d, files = ready
    (d / f"{name}.json").write_text(json.dumps({**files[name], **over}))
    with pytest.raises(SystemExit, match="not publishing"):
        R.main(["gate", "--dir", str(d), "--hash-version", "1"])
    assert not (d / "index.json").exists()


def test_a_smoke_sample_is_never_published(ready):
    d, files = ready
    (d / "plan-stats.json").write_text(json.dumps({**files["plan-stats"], "limit": 3000}))
    with pytest.raises(SystemExit, match="smoke"):
        R.main(["gate", "--dir", str(d), "--hash-version", "1"])
