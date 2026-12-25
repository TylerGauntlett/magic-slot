"""ICD-06 section 2 held to the code (T-0181): the record's field names, and the failure rule. Section 1a's
station calibration record held to `recog.StationCalibration` the same way (T-0237). Section 5 held to the firmware
install, its pins and the job that publishes the index (T-0294): text against text, nothing is installed here; what the
install does is `release/firmware/test-install.sh`'s to test.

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


# ---------------------------------------------------------------- section 1a: the station calibration record (T-0237)

def _calibration_table():
    """Rows of section 1a's "The station calibration record" table: (field, type, what it holds)."""
    sec = _section(ICD.read_text(), "#### The station calibration record", "\n### ")
    rows = []
    for line in sec.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 3 and re.fullmatch(r"`[a-z_]+`", cells[0]):
            rows.append((cells[0].strip("`"), cells[1], cells[2]))
    return rows


def test_section_1a_names_the_calibration_records_fields_in_the_codes_order():
    rows = _calibration_table()
    assert rows, "no station calibration record table in ICD-06 section 1a"
    assert tuple(r[0] for r in rows) == recog.CALIBRATION_FIELDS
    assert set(recog.StationCalibration.__dataclass_fields__) == set(recog.CALIBRATION_FIELDS)


def test_section_1a_names_the_settings_keys_and_the_figures_the_code_uses():
    rows = dict((r[0], r[2]) for r in _calibration_table())
    assert tuple(re.findall(r"`([a-z_]+)`", rows["settings"].split("(`recog.")[0])) == recog.CALIBRATION_SETTINGS
    assert rows["format"].startswith(f"{recog.CALIBRATION_FORMAT}.")
    across, along = recog.STATION_MARGIN_MM
    assert f"**{across:.2f} mm a side across and {along:.2f} mm along**" in rows["window"]
    assert f"**{recog.STATION_TOLERANCE_MM} mm**" in rows["tolerance_px"]
    assert f"**{recog.STATION_GRID}**" in rows["grid"]
    assert f"{recog.CARD_MM[0]} × {recog.CARD_MM[1]} mm" in rows["place"]
    sec = _section(ICD.read_text(), "### 1a. The background")
    assert f"**{across:.2f} mm a side across and {along:.2f} mm along**" in sec     # the background row says the same


def test_a_calibration_saved_to_a_file_holds_exactly_the_documents_fields(tmp_path):
    recs, specs = synth.make_collection(3, seed=5)
    rng = np.random.default_rng(2)
    shots = [synth.station_photo(synth.render(**specs[r["id"]]), rng) for r in recs]
    cal = recog.calibrate(shots[0][1], [s[0] for s in shots], synth.PX_PER_MM, settings={"exposure_us": 20000})
    cal.save(tmp_path / "station.npz")
    assert set(np.load(tmp_path / "station.npz")) == set(recog.CALIBRATION_FIELDS)
    assert set(cal.settings) <= set(recog.CALIBRATION_SETTINGS)


def test_section_1a_asks_for_as_many_cards_as_the_code_does():
    words = {3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 9: "nine"}
    assert f"**{words[recog.CALIBRATION_CARDS]} or more** of a card held at the station\n(`recog.CALIBRATION_CARDS`)" \
        in ICD.read_text()


# ---------------------------------------------------------------- section 5: the index on the Pi, and the install (T-0294)

FIRMWARE = ROOT / "release" / "firmware"
INSTALL = FIRMWARE / "install.sh"
INDEX_WORKFLOW = ROOT / ".github" / "workflows" / "vision-index.yml"
INDEX_RELEASE = ROOT / "software" / "recognition" / "index_refresh.py"          # the gates and the manifest (T-0238)


def _sec5():
    return _section(ICD.read_text(), "### 5. The recognition index", "\n## ")


def _rows(text):
    """Every table row in `text` as its stripped cells."""
    return [[c.strip() for c in line.strip().strip("|").split("|")] for line in text.splitlines()
            if line.startswith("|") and not line.startswith("| ---")]


def _row(first_cell):
    found = [r for r in _rows(_sec5()) if r[0] == first_cell]
    assert len(found) == 1, f"section 5 has {len(found)} rows called {first_cell!r}"
    return found[0][1]


def _install_code():
    """install.sh without its comment lines."""
    return "\n".join(x for x in INSTALL.read_text().splitlines() if not x.lstrip().startswith("#"))


def _install_folders():
    """The install's folder variables under ~/card-catalog, expanded: {"IDX": "~/card-catalog/index", ...}."""
    out = {}
    for name, value in re.findall(r'(?m)^([A-Z]+)="(\$(?:HOME|CC)[^"]*)"$', _install_code()):
        value = value.replace("$HOME", "~").replace("$CC", out.get("CC", "$CC"))
        if value.startswith("~/card-catalog"):
            out[name] = value
    return out


def _pins():
    return dict(re.findall(r"(?m)^([A-Z0-9_]+)=(.*)$", (FIRMWARE / "versions.env").read_text()))


def test_section_5_names_the_folders_the_install_uses():
    folders = _install_folders()
    root = folders.pop("CC")
    table = {r[1].strip("`"): r[0].strip("`").rstrip("/")
             for r in _rows(_section(_sec5(), "#### Folders on the Pi", "\n#### ")) if r[0].startswith("`")}
    assert f"**`{root}/`**" in _sec5()
    assert table.pop("IDX/previous") == folders["IDX"] + "/previous" and '"$IDX/previous"' in _install_code()
    assert table == folders                                   # both ways: none missing from either
    for f in ("index.npz", "index.json"):
        assert f'"$1/{f}"' in _install_code() and f"`{f}`" in _sec5()
    # nowhere else does section 5 give a path under ~/card-catalog that the install does not have
    named = {p.rstrip("/") for p in re.findall(r"`(~/card-catalog/[^`]*)`", _sec5())}
    assert named <= {root, *folders.values(), folders["IDX"] + "/previous"}


def test_section_5_lists_every_name_the_install_keeps_for_itself():
    text = _section(_sec5(), "**Names the install keeps for itself**", "\n#### ").split("Whatever another program")[0]
    documented = set(re.findall(r"`(\.[a-z-]+(?:\.[a-z]+)?)`", text))
    assert documented == set(re.findall(r"\$CC/(\.[a-z-]+(?:\.[a-z]+)?)", _install_code()))


def test_section_5_names_every_pin_and_the_formats_the_install_accepts():
    pins, row, guide = _pins(), _row("The pin"), _row("The guide pages")
    assert set(re.findall(r"`(INDEX_[A-Z0-9_]+)`", row)) == {k for k in pins if k.startswith("INDEX_")}
    assert set(re.findall(r"`(GUIDE_[A-Z0-9_]+)`", guide)) == {k for k in pins if k.startswith("GUIDE_")}
    required = re.search(r"for v in ([A-Z0-9_ ]+); do", _install_code())[1].split()
    assert {k for k in required if k.startswith("INDEX_")} == {k for k in pins if k.startswith("INDEX_")}
    assert f"**format {pins['INDEX_FORMAT']}, hash version {pins['INDEX_HASH_VERSION']}**" in row
    assert re.fullmatch(r"index-\d{8}", pins["INDEX_TAG"])
    assert f"`{pins['GUIDE_ASSET']}`" in guide
    assert "`CARD_CATALOG_INDEX=pinned`" in _row("A re-run over an index that is not the pin")
    assert '"${CARD_CATALOG_INDEX:-}" != pinned' in _install_code()


def test_section_5_gives_every_way_the_install_ends():
    table = {int(r[0]): r[1] for r in _rows(_section(_sec5(), "#### How the install ends", "\n#### ")) if r[0].isdigit()}
    code = _install_code()
    assert set(table) == {0} | {int(n) for n in re.findall(r"\bexit (\d+)", code)}
    header = re.search(r"# Exit status: (.*?)\n#\n", INSTALL.read_text(), re.S)[1]
    assert set(table) == {int(n) for n in re.findall(r"(?:^|; )(?:#\s*)?(\d) ", header.replace("\n# ", " "))}
    # each code still ends the branch the table describes
    assert re.search(r"die\(\) \{[^\n]*FAIL:[^\n]*exit 1; \}", code) and "`FAIL:`" in table[1]
    two = code[:code.index("exit 2")].rsplit("if [ -n \"$unreached\" ]", 1)
    assert len(two) == 2 and "$KDIR/.git" in two[1] and "$MDIR/.git" in two[1] and "Nothing was changed" in two[1]
    assert set(re.findall(r"reach ([a-z.]+);", code)) == set(re.findall(r"`([a-z]+\.(?:com|org))`", table[2]))
    three = code[:code.index("exit 3")].rsplit("if [ \"${#missed[@]}\" -gt 0 ]", 1)
    assert len(three) == 2 and "NOT DONE:" in three[1] and "`NOT DONE:`" in table[3]
    assert set(re.findall(r'missed\+=\("([a-z ]+):', code)) == {"index", "guide pages"}


def _published_manifest_source():
    text = INDEX_RELEASE.read_text()
    return text[text.index("manifest = {"):text.index("return manifest")]


def test_section_5_lists_the_manifest_fields_the_publish_job_writes():
    src = _published_manifest_source()
    nested = re.findall(r'"(?:audit|photos)": \{.*?\}', src, re.S)
    top = src
    for n in nested:
        top = top.replace(n, n.split(":")[0] + ":")
    fields = set(re.findall(r'"([a-z0-9_]+)":', top))
    inner = {"key", "result", "renumbered_sets"} | set(re.findall(r'"([a-z_]+)"', re.search(r"for k in \(([^)]*)\)", src)[1]))
    documented = _row("Manifest `index.json`").split("A reader may rely")[0].replace("`index.npz`", "").replace("`AUDIT_KEY`", "")
    assert set(re.findall(r"`([a-z0-9_]+)`", documented)) == fields | inner


def test_section_5_names_the_manifest_fields_the_install_reads():
    code = _install_code()
    read = set(re.findall(r'\bj\.get\("([a-z_0-9]+)"', code)) | set(re.findall(r'\bd\["([a-z_0-9]+)"\]', code))
    documented = _row("Manifest fields the Pi reads today").split("all by the install")[0]
    assert set(re.findall(r"`([a-z_0-9]+)`", documented)) == read
    assert "bulk_updated_at" in read


def test_the_installed_release_follows_from_bulk_file_as_section_5_says():
    name, tag = re.search(r"`(default-cards-[^`]+)` is `(index-\d+)`", _row("Which release is installed")).groups()
    import index_refresh
    assert index_refresh.release_tag(name) == tag


def test_section_5_gives_the_refreshs_own_figures():
    import index_refresh as R
    row = _row("Updated in CI")
    for text in (f"more than {R.MAX_HASH:,} faces", f"more than {R.MAX_DROPPED:.0%} of the last index", f"{R.CHECK_FACES} kept faces",
                 f"more than {R.CHECK_CHANGED:.0%} of them", f"{R.MIN_PHOTOS:,} test photos", f"under {R.MIN_READ:.0%} of the audit's cards"):
        assert text in row, text
    cron = re.search(r'cron: "(\d+) (\d+) (\d+) \* \*"', INDEX_WORKFLOW.read_text()).groups()
    assert f"on the {cron[2]}th at {int(cron[1]):02d}:{int(cron[0]):02d} UTC" in row


def test_section_5_cites_steps_and_functions_that_exist_and_no_line_numbers():
    sec, install = _sec5(), INSTALL.read_text()
    assert not re.search(r"\blines? \d", sec)
    for fn in set(re.findall(r"`([a-z_]+)\(\)`", sec)):
        assert re.search(rf"(?m)^{fn}\(\) \{{", install), fn
    assert re.search(r"(?m)^# 0\. Network", install)
    assert re.search(r"(?m)^# 6\. The recognition index", install)
    assert re.search(r"(?m)^# 7\. The guide pages", install)
    assert '"Photo gate and audit gate' in INDEX_WORKFLOW.read_text()


def test_every_duty_of_the_service_in_section_5_says_whether_it_is_built():
    rows = [r for r in _rows(_section(_sec5(), "#### What the service must do", "\n#### ")) if r[0] != "Duty"]
    assert len(rows) >= 5
    for duty, _, state in rows:
        assert re.match(r"(Not built: `[a-z]+`, (proposed|T-\d{4})|Built: )", state), duty
