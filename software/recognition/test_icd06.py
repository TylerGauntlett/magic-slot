"""ICD-06 section 2 held to the code (T-0181): the record's field names, and the failure rule.

Reads `docs/interfaces/ICD-06-vision.md` itself, so the document and `recog.RECORD_FIELDS` cannot drift apart.
Drives one identification through the synthetic station camera (`simulation/camera`), a failing capture included.
"""
import asyncio
import json
import pathlib
import re
import subprocess
import sys

import cv2
import numpy as np
import pytest

import recog
import synth

ROOT = pathlib.Path(__file__).resolve().parents[2]
ICD = ROOT / "docs" / "interfaces" / "ICD-06-vision.md"
sys.path.insert(0, str(ROOT / "simulation" / "camera"))
import camera as C  # noqa: E402


def _section(text, start, stop="\n### "):
    i = text.index(start)
    j = text.find(stop, i + len(start))
    return text[i:] if j < 0 else text[i:j]


def _record_table():
    """Rows of the record table in section 2: (field names, attribute on Result, type)."""
    sec = _section(ICD.read_text(), "### 2. Identification call")
    rows = []
    for line in sec.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4 or not cells[0].startswith("`"):
            continue
        rows.append((re.findall(r"`([a-z_]+)`", cells[0]), re.findall(r"`([a-z_.()]+)`", cells[1]), cells[2]))
    return rows


@pytest.fixture(scope="module")
def pool():
    recs, specs = synth.make_collection(30, seed=11)
    masters = {r["id"]: synth.render(**specs[r["id"]]) for r in recs}
    index = recog.Index([recog.record_from_scryfall(r) for r in recs],
                        [recog.hash_card(synth.reference_image(masters[r["id"]])) for r in recs])
    return recs, masters, index


# ---------------------------------------------------------------- field names

def test_the_documents_record_fields_are_the_codes_in_order():
    fields = [f for names, _, _ in _record_table() for f in names]
    assert fields, "no record table found in ICD-06 section 2"
    assert tuple(fields) == recog.RECORD_FIELDS
    assert tuple(recog.Result().record()) == recog.RECORD_FIELDS


def test_every_attribute_the_document_names_exists_on_result():
    for names, attrs, _ in _record_table():
        assert attrs, f"no `Result` attribute given for {names}"
        for a in attrs:
            base = a.split(".")[0].rstrip("()")
            assert hasattr(recog.Result, base) or base in recog.Result.__dataclass_fields__, (names, a)


def test_a_real_identification_has_the_documents_shape(pool):
    recs, masters, index = pool
    rng = np.random.default_rng(4)
    r = recs[3]
    rec = index.identify(synth.photograph(masters[r["id"]], "expected", rng)).record()
    assert tuple(rec) == recog.RECORD_FIELDS
    json.dumps(rec)                                   # plain JSON values only
    assert rec["outcome"] in ("exact", "name_only", "none")
    assert rec["confident"] == (rec["outcome"] == "exact")
    assert rec["name_confident"] == (rec["outcome"] != "none")
    assert rec["id"] == r["id"] and rec["set"] == r["set"] and rec["collector_number"] == r["collector_number"]
    assert rec["candidates"][0] == rec["id"]          # best guess first, and included
    assert isinstance(rec["hash_distance"], int) and rec["seconds"] >= 0


def test_the_document_states_the_failure_rule_once():
    sec = _section(ICD.read_text(), "### 2. Identification call")
    assert "CaptureError" in sec and "sensor_failed" in sec and "RECOGNITION_FAILED" not in sec
    assert "never as an exception" not in ICD.read_text()          # the old rule, replaced by T-0181
    assert sec.count("#### When it fails") == 1


# ---------------------------------------------------------------- the failure rule

@pytest.mark.parametrize("bad", [None, "photo.jpg", np.zeros((480, 640, 3), np.float32),
                                 np.zeros((480, 640), np.uint8), np.zeros((480, 640, 4), np.uint8),
                                 np.zeros((20, 640, 3), np.uint8), np.zeros((0, 0, 3), np.uint8)])
def test_what_is_not_a_picture_raises_capture_error(pool, bad):
    with pytest.raises(recog.CaptureError):
        pool[2].identify(bad)


def test_a_dark_or_empty_picture_is_an_answer_not_an_error(pool):
    for img in (np.zeros((480, 640, 3), np.uint8), np.full((480, 640, 3), 110, np.uint8)):
        r = pool[2].identify(img)
        assert r.outcome == "none" and r.reason


def test_a_pipeline_that_raises_on_a_good_picture_returns_none_with_its_reason(pool, monkeypatch):
    index = pool[2]
    monkeypatch.setattr(index, "measure", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("tesseract broke")))
    r = index.identify(np.full((480, 640, 3), 110, np.uint8))
    assert r.outcome == "none" and r.reason.startswith(recog.RECOGNITION_FAILED) and "tesseract broke" in r.reason
    assert tuple(r.record()) == recog.RECORD_FIELDS


# ---------------------------------------------------------------- through the station camera (ADR-0008 Vision)

def test_vision_through_the_synthetic_camera_returns_the_record(pool):
    recs, masters, index = pool
    cid = recs[5]["id"]
    cam = C.SyntheticCamera(lambda: (masters[cid], {"id": cid}), "expected", seed=2, scale=0.5)
    rec = recog.Vision(cam, index).identify()
    assert tuple(rec) == recog.RECORD_FIELDS
    assert rec["outcome"] != "none" and rec["name"] == recs[5]["name"]


class _Raising:
    def __init__(self, err):
        self.err = err

    def capture(self):
        raise self.err


def test_a_camera_that_raises_is_a_capture_error_never_an_answer(pool):
    with pytest.raises(recog.CaptureError) as e:
        recog.Vision(_Raising(OSError("no camera on the CSI port")), pool[2]).identify()
    assert isinstance(e.value.__cause__, OSError)


def test_a_camera_that_returns_no_picture_is_a_capture_error(pool):
    cam = type("Empty", (), {"capture": lambda self: C.Frame(None)})()
    with pytest.raises(recog.CaptureError):
        recog.Vision(cam, pool[2]).identify()


def test_a_cancellation_passes_through_untouched(pool):
    with pytest.raises(asyncio.CancelledError):
        recog.Vision(_Raising(asyncio.CancelledError()), pool[2]).identify()


def test_an_empty_station_through_the_camera_is_none_not_an_error(pool):
    cam = C.SyntheticCamera(lambda: (None, {}), "expected", seed=3, scale=0.25)
    assert recog.Vision(cam, pool[2]).identify()["outcome"] == "none"


# ---------------------------------------------------------------- the command line

def test_the_cli_prints_the_record_and_fails_on_an_unreadable_photo(pool, tmp_path):
    recs, masters, index = pool
    index.save(tmp_path / "index.npz")
    good = tmp_path / "good.jpg"
    cv2.imwrite(str(good), synth.photograph(masters[recs[1]["id"]], "expected", np.random.default_rng(1)))
    bad = tmp_path / "bad.jpg"
    bad.write_bytes(b"not a jpeg")
    out = subprocess.run([sys.executable, str(pathlib.Path(recog.__file__).with_name("cli.py")), "identify",
                          "--index", str(tmp_path / "index.npz"), str(good), str(bad)],
                         capture_output=True, text=True, timeout=120)
    lines = [json.loads(x) for x in out.stdout.splitlines()]
    assert out.returncode == 1
    assert tuple(lines[0]) == ("photo",) + recog.RECORD_FIELDS
    assert set(lines[1]) == {"photo", "error"} and lines[1]["error"].startswith("CaptureError")
