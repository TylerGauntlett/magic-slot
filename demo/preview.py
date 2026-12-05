#!/usr/bin/env python3
"""Render the blueprint's two pictures from a built demo: preview-closed.png and preview-xray.png.

CI does this; nobody needs to run it by hand (T-0083). On every push to `main` the `demo` workflow renders the
pictures and publishes them to the `blueprint-pictures` branch, which is where `README.md` shows them from, so the
README always matches the built demo. On a pull request the same workflow renders the base and the pull request
side by side and posts them with the diff of the shared numbers (`demo/diff.py`).

To look at them yourself:

    python3 demo/build.py && python3 demo/preview.py [--dist demo/dist] [--out demo/dist] [--three-dir node_modules/three]

Needs Playwright with Chromium. With --three-dir the page loads three.js from a local `npm i three@0.128.0`
instead of the CDN (for machines without internet). The pictures go to --out (default: next to the built page, in
`demo/dist/`, which is not committed).
"""
from __future__ import annotations

import argparse
import asyncio
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CDN = {
    "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js": "build/three.min.js",
    "https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js": "examples/js/controls/OrbitControls.js",
}
SHOTS = [  # file, shell mode, frame expression
    ("preview-closed.png", "closed", "F.length - 1"),
    ("preview-xray.png", "xray", "F.findIndex(f => f.op == 'photo')"),
]


async def render(dist: Path, out: Path, three_dir: Path | None = None) -> list[Path]:
    from playwright.async_api import async_playwright

    html = (dist / "index.html").read_text()
    if three_dir:
        for url, rel in CDN.items():
            html = html.replace(url, f"file://{three_dir.resolve()}/{rel}")
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f:
        f.write(html)
    written = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        page = await browser.new_page(viewport={"width": 1800, "height": 900})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.goto(f"file://{f.name}")
        await page.wait_for_timeout(1500)
        if errors:
            raise SystemExit(f"preview: the page failed to start ({errors[0]}); offline? try --three-dir")
        for name, mode, frame in SHOTS:
            await page.evaluate(f"setShell('{mode}'); go({frame}, true)")
            await page.wait_for_timeout(1200)
            await page.locator("#stage").screenshot(path=str(out / name))
            written.append(out / name)
            print("wrote", out / name)
        await browser.close()
    return written


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dist", type=Path, default=HERE / "dist", help="the built demo (index.html)")
    ap.add_argument("--out", type=Path, help="where to write the pictures (default: --dist)")
    ap.add_argument("--three-dir", type=Path, help="a local three@0.128.0 package instead of the CDN")
    args = ap.parse_args(argv)
    asyncio.run(render(args.dist, args.out or args.dist, args.three_dir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
