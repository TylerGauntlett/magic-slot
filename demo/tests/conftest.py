"""Shared by the browser tests (T-0111): open a built page in headless Chromium with three.js served locally.

The browser tests need Playwright with Chromium and a local three@0.128.0 (`npm ci --prefix demo`, or THREE_DIR).
Without them they are skipped, unless DEMO_BROWSER_REQUIRED=1, which the `demo` workflow sets: there a missing
browser or three.js fails the run instead of passing it quietly.
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import build  # noqa: E402
import preview  # noqa: E402

REQUIRED = os.environ.get("DEMO_BROWSER_REQUIRED") == "1"


def need(ok, why):
    """Skip (locally) or fail (in CI) when something the browser tests need is missing."""
    if not ok:
        (pytest.fail if REQUIRED else pytest.skip)(why)


def walk_through(folder: Path, out: Path) -> Path:
    """The walk-through's page drawn from the blueprint in `folder`, as `demo/build.py` writes it, without the playground (T-0495).
    `index.html` and `trace.json` are written before the playground is begun and are the same either way; the playground's filled
    machines take over a minute and no test that opens this page reads them. The workflow's build step makes and checks both."""
    subprocess.run([sys.executable, str(build.ROOT / "demo" / "build.py"), "--no-play", "--blueprint", str(folder), "--out", str(out)],
                   check=True, capture_output=True)
    return out / "index.html"


@pytest.fixture(scope="session")
def built(tmp_path_factory):
    """The walk-through from cad's blueprint, built once for every test that only reads or opens it. Never write into its folder."""
    need((build.ASSEMBLY_DIR / "assembly.json").exists(), "cad/out/blueprint is not built: run python3 cad/assembly.py")
    return walk_through(build.ASSEMBLY_DIR, tmp_path_factory.mktemp("dist"))


@pytest.fixture(scope="session")
def chromium():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        need(False, "Playwright is not installed: pip install playwright && python3 -m playwright install chromium")
    three = preview.find_three()
    need(three is not None, "no local three.js: npm ci --prefix demo (or set THREE_DIR)")
    with sync_playwright() as p:
        # DEMO_CHROME: a browser already on this computer, where Playwright's own cannot be downloaded (an agent session)
        browser = p.chromium.launch(executable_path=os.environ.get("DEMO_CHROME") or None,
                                    args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"]
                                    + (["--no-sandbox"] if os.environ.get("DEMO_CHROME") else []))
        yield browser, three
        browser.close()


class Opened:
    """A page plus everything it complained about: uncaught exceptions, console errors, failed requests."""

    def __init__(self, browser, three, html: Path, viewport=None):
        self.page = browser.new_page(viewport=viewport or {"width": 1600, "height": 900})
        for url, path in preview.local_routes(three):
            self.page.route(url, preview.serve(path))
        self.errors = []
        self.page.on("pageerror", lambda e: self.errors.append(f"uncaught: {e}"))
        self.page.on("console", lambda m: self.errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
        self.page.on("requestfailed", lambda r: self.errors.append(f"request failed: {r.url} ({r.failure})"))
        self.page.goto(html.resolve().as_uri())
        self.page.wait_for_timeout(800)

    def hold(self):
        """Stop the page's own draw loop, for a test that poses the machine itself and measures it: under the software renderer
        every question to the page otherwise waits for a picture nobody looks at (T-0495). What the loop does while it runs
        (console errors, a click, the covers' own pace) is tested on pages that are not held."""
        self.page.evaluate("requestAnimationFrame = () => 0; scene.updateMatrixWorld(true)")      # as after a drawn frame
        return self

    def close(self):
        self.page.close()


@pytest.fixture
def open_page(chromium):
    browser, three = chromium
    opened = []

    def opener(html: Path, **kw):
        o = Opened(browser, three, html, **kw)
        opened.append(o)
        return o

    yield opener
    for o in opened:
        o.close()
