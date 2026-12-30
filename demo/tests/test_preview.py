"""Checks on demo/preview.py. Its choice of three.js (T-0148): a place the caller names and that does not hold the pinned
package stops the render, instead of falling through to demo/node_modules or the CDN. Its pictures (T-0526): taken from a
page that stands still, and a failed one is named. Only the last test needs a browser.

    python3 -m pytest demo/tests/test_preview.py -q
"""
import asyncio
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import preview  # noqa: E402


def package(root: Path) -> Path:
    """A stand-in three@0.128.0: the two files the page loads."""
    for rel in preview.CDN.values():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text("// three")
    return root


def test_a_bad_three_dir_raises_even_when_node_modules_has_three(tmp_path, monkeypatch):
    monkeypatch.delenv("THREE_DIR", raising=False)
    monkeypatch.setattr(preview, "HERE", tmp_path)          # demo/node_modules/three exists and is good
    package(tmp_path / "node_modules" / "three")
    with pytest.raises(SystemExit, match="--three-dir"):
        preview.find_three(tmp_path / "nowhere")
    with pytest.raises(SystemExit, match="--three-dir"):
        preview.find_three(package(tmp_path / "half") / "build")   # a folder, but not the package's root


def test_a_bad_three_dir_env_raises(tmp_path, monkeypatch):
    monkeypatch.setattr(preview, "HERE", tmp_path)
    package(tmp_path / "node_modules" / "three")
    monkeypatch.setenv("THREE_DIR", str(tmp_path / "nowhere"))
    with pytest.raises(SystemExit, match=r"\$THREE_DIR"):
        preview.find_three()


def test_good_places_in_order(tmp_path, monkeypatch):
    monkeypatch.delenv("THREE_DIR", raising=False)
    monkeypatch.setattr(preview, "HERE", tmp_path)
    assert preview.find_three() is None                         # nothing local: the CDN
    nm = package(tmp_path / "node_modules" / "three")
    assert preview.find_three() == nm.resolve()
    named = package(tmp_path / "mine")
    assert preview.find_three(named) == named.resolve()
    monkeypatch.setenv("THREE_DIR", str(named))
    assert preview.find_three() == named.resolve()


class FakePage:
    """A page that answers what `take` asks; `shot` is what the screenshot does, `drawn` what the frame counter reads."""

    def __init__(self, shot=None, drawn=(7, 7)):
        self.shot, self.drawn = shot, list(drawn)

    async def evaluate(self, script):
        return self.drawn.pop(0) if script == preview.DRAWN else None

    async def wait_for_timeout(self, ms):
        pass

    async def wait_for_function(self, script, **kw):
        pass

    def locator(self, selector):
        return self

    async def screenshot(self, path):
        if self.shot:
            raise self.shot


def take(page, tmp_path):
    """Run preview.take in a thread of its own: Playwright's sync browser fixture may own this one's event loop."""
    with ThreadPoolExecutor(1) as pool:
        return pool.submit(lambda: asyncio.run(preview.take(page, "preview-xray.png", "xray", "0", tmp_path / "x.png"))).result()


def test_a_failed_shot_names_its_picture_in_one_line(tmp_path):
    api = pytest.importorskip("playwright.async_api")
    with pytest.raises(SystemExit) as e:
        take(FakePage(api.TimeoutError("Locator.screenshot: Timeout 30000ms exceeded.\nCall log:\n  - taking")), tmp_path)
    said = str(e.value)
    assert "preview-xray.png" in said and "taking the screenshot" in said and "Timeout 30000ms" in said and "\n" not in said


def test_a_page_that_draws_during_the_shot_is_refused(tmp_path):
    """T-0526: a shot of a running page waits for some twenty frames, and times out where a frame is slow."""
    pytest.importorskip("playwright.async_api")
    with pytest.raises(SystemExit, match=r"preview-xray.png.*still drawing.*\+3"):
        take(FakePage(drawn=(7, 10)), tmp_path)
    take(FakePage(), tmp_path)                                  # a page that stands still is not


def test_the_built_page_stands_still_for_both_pictures(built, chromium, tmp_path):
    """The real page, by the real script: `take` stops it if a frame was drawn while a picture was taken."""
    if os.environ.get("DEMO_CHROME"):
        pytest.skip("preview.py starts Playwright's own browser")
    _, three = chromium
    r = subprocess.run([sys.executable, str(Path(preview.__file__)), "--dist", str(built.parent), "--out", str(tmp_path),
                        "--three-dir", str(three)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-600:]
    for name, _, _ in preview.SHOTS:
        assert f"{name} (" in r.stdout and (tmp_path / name).stat().st_size > 50_000      # an empty stage packs to a few kB
