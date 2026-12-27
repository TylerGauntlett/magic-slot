"""Tests for guide_pin.py (T-0329): a pin is `same` only when the release holds the pages release/guide/ builds. No network."""
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import guide_pin as gp  # noqa: E402

TAG, COMMIT = "guide-20990101", "0123456789abcdef0123456789abcdef01234567"


@pytest.fixture
def world(tmp_path):
    """A copy of the guides, and a release packed from them as `guide pages` packs one."""
    rel = tmp_path / "release"
    shutil.copytree(gp.build_guide.SRC, rel / "guide")
    gp.build_guide.build(tmp_path / "site", commit=COMMIT, tag=TAG, src_dir=rel / "guide", release=rel)
    sha = gp.build_guide.pack(tmp_path / "site", tmp_path / "a.tar.gz")
    return rel, (tmp_path / "a.tar.gz").read_bytes(), env(TAG, sha)


def env(tag, sha):
    return f"INDEX_TAG=index-1\nGUIDE_TAG={tag}\nGUIDE_ASSET=guide-pages.tar.gz\nGUIDE_SHA256={sha}\n"


def check(world, versions=None, archive=None):
    rel, data, v = world
    return gp.check(versions or v, archive or data, src=rel / "guide", release=rel)


def test_a_release_of_the_same_guides_is_the_same(world):
    r = check(world)
    assert (r["state"], r["differs"], r["commit"]) == (gp.SAME, [], COMMIT[:12]), r


def test_an_edited_step_is_named_with_its_page(world):
    p = world[0] / "guide" / "SETUP.md"
    lines = p.read_text().splitlines()
    i = next(i for i, x in enumerate(lines) if x.startswith("### Step "))
    j = next(j for j in range(i + 1, len(lines)) if lines[j].startswith("- **"))
    lines[j] += " Wait one more minute."
    p.write_text("\n".join(lines) + "\n")
    r = check(world)
    assert r["state"] == gp.BEHIND
    assert r["differs"] == ["setup.html: " + lines[i][4:].replace("`", "")], r


def test_a_removed_line_and_a_new_linked_file_are_named(world):
    p = world[0] / "guide" / "USER_MANUAL.md"
    (world[0] / "note.txt").write_text("x\n")
    p.write_text(p.read_text() + "\n## A new chapter\n\nSee [the note](../note.txt).\n")
    r = check(world)
    assert "files/note.txt: built now, not in the release" in r["differs"], r
    assert any(x.startswith("user-manual.html: ") and "A new chapter" in x for x in r["differs"]), r
    assert gp.compare({"a.html": b"<h2>One</h2>\n<p>x</p>\n<p>y</p>"}, {"a.html": b"<h2>One</h2>\n<p>x</p>"}) == ["a.html: One"]
    assert gp.compare({"img/x.png": b"1"}, {}) == ["img/x.png: in the release, no longer built"]


def test_a_changed_template_is_named_as_the_template():
    old, new = (f"<style>{c}</style>\n<main>\n<h2>One</h2>\n</main>\n".encode() for c in "ab")
    assert gp.changed_sections(old, new) == ["the page around the guide (demo/guide/page.html)"]


def test_what_cannot_be_compared_is_never_the_same(world, monkeypatch):
    data = world[1]
    assert "SHA256" in check(world, versions=env(TAG, "0" * 64))["why"]
    assert "pins no guide release" in check(world, versions=env("", ""))["why"]
    junk = b"not an archive"
    assert "cannot be read" in check(world, versions=env(TAG, hashlib.sha256(junk).hexdigest()), archive=junk)["why"]
    (world[0] / "guide" / "SETUP.md").write_text("# Setup\n\n[gone](nowhere.md)\n")
    assert "do not build" in check(world)["why"]

    def down(url, timeout):
        raise OSError("no network")
    monkeypatch.setattr(gp.urllib.request, "urlopen", down)
    r = gp.check(env(TAG, hashlib.sha256(data).hexdigest()))
    assert r["state"] == gp.UNCHECKED and "no network" in r["why"]


def test_exit_codes_and_the_warning(world, tmp_path, capsys):
    (tmp_path / "v.env").write_text(env(TAG, "0" * 64))
    args = ["--versions", str(tmp_path / "v.env"), "--archive", str(tmp_path / "a.tar.gz")]
    assert gp.main(args) == 2
    assert gp.main(args + ["--warn", "--json", str(tmp_path / "o.json")]) == 0
    assert "::warning " in capsys.readouterr().out
    assert json.loads((tmp_path / "o.json").read_text())["state"] == gp.UNCHECKED
    (tmp_path / "v.env").write_text(world[2])
    assert gp.main(args) == 0         # the copy is the repository's own guides, so the real build matches it


def test_the_builder_is_sent_to_the_pinned_firmware_release():
    """The board's firmware.bin (T-0356): the guide's step and the README's name the release versions.env pins, and no other."""
    release = gp.ROOT / "release"
    tag = re.search(r"^FIRMWARE_TAG=(\S+)$", (release / "firmware/versions.env").read_text(), re.M).group(1)
    guide = (release / "guide/ASSEMBLY.md").read_text()
    step = guide.split("### Step 9.2 ", 1)[1].split("### Step ", 1)[0]
    page = f"https://github.com/TylerGauntlett/magic-slot/releases/tag/{tag}"
    assert f"`{page}`" in step and "`firmware.bin`" in step
    readme = (release / "firmware/README.md").read_text()
    assert f"<{page}>" in readme
    assert set(re.findall(r"firmware-\d{8}", guide + readme)) == {tag}
