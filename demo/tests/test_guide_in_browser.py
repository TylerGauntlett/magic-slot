"""The guides on the site (T-0303): they stand where the demo's switch points, and a command's Copy button never covers the command."""
import os
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
DIST = ROOT / "demo" / "dist"
REQUIRED = os.environ.get("GUIDE_REQUIRED") == "1"
sys.path.insert(0, str(ROOT / "demo" / "guide"))


def test_the_switch_leads_to_the_guides():
    """In the built site, both pages' "Guides" link is a page that is there. Only where the site was built whole (CI)."""
    if not (DIST / "guide" / "index.html").is_file():
        (pytest.fail if REQUIRED else pytest.skip)("no guide in demo/dist: python3 demo/guide/build_guide.py build --out demo/dist/guide")
    pages = [p for p in (DIST / "index.html", DIST / "play" / "index.html") if p.is_file()]
    if REQUIRED:
        assert len(pages) == 2
    for page in pages:
        link = re.search(r'<a href="([^"]*)"[^>]*>Guides</a>', page.read_text())
        assert link, f"{page} has no link to the guides"
        assert (page.parent / link.group(1) / "index.html").resolve() == DIST / "guide" / "index.html"


@pytest.fixture(scope="module")
def guide(tmp_path_factory):
    if not REQUIRED:
        pytest.importorskip("markdown")
    import build_guide
    out = tmp_path_factory.mktemp("guide") / "site"
    build_guide.build(out)
    return out


@pytest.mark.parametrize("width", [390, 760, 1280])
@pytest.mark.parametrize("name", ["setup.html", "user-manual.html", "assembly.html"])
def test_the_copy_button_is_clear_of_the_command(guide, open_page, name, width):
    o = open_page(guide / name, viewport={"width": width, "height": 844})
    boxes = o.page.evaluate("""[...document.querySelectorAll("pre.cmd")].map(pre => {
        const bar = pre.previousElementSibling, b = bar && bar.querySelector("button");
        if (!b) return null;
        const r = b.getBoundingClientRect(), p = pre.getBoundingClientRect();
        return { gap: p.top - r.bottom, left: r.left, right: r.right, inside: pre.querySelectorAll("button").length };
    })""")
    if name == "setup.html":
        assert boxes, "the setup guide has commands to type"
    for b in boxes:
        assert b and b["inside"] == 0 and b["gap"] >= 0 and b["left"] >= 0 and b["right"] <= width, b
    assert o.page.evaluate("document.documentElement.scrollWidth") <= width      # nothing pushes the page wider than the screen
    assert o.errors == []
