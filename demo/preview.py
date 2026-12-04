#!/usr/bin/env python3
"""Render the two README pictures from the built demo: demo/preview-closed.png and demo/preview-xray.png.

    python3 demo/build.py && python3 demo/preview.py [--three-dir node_modules/three]

Needs Playwright with Chromium. With --three-dir the page loads three.js from a local `npm i three@0.128.0`
instead of the CDN (for machines without internet). Re-run whenever the machine's form changes.
"""
import asyncio
import sys
import tempfile
from pathlib import Path

from playwright.async_api import async_playwright

HERE = Path(__file__).resolve().parent
SHOTS = [  # file, shell mode, frame expression
    ("preview-closed.png", "closed", "F.length - 1"),
    ("preview-xray.png", "xray", "F.findIndex(f => f.op == 'photo')"),
]


async def main():
    html = (HERE / "dist" / "index.html").read_text()
    if "--three-dir" in sys.argv:
        three = Path(sys.argv[sys.argv.index("--three-dir") + 1]).resolve()
        html = html.replace("https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js", f"file://{three}/build/three.min.js")
        html = html.replace("https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js", f"file://{three}/examples/js/controls/OrbitControls.js")
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f:
        f.write(html)
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        page = await browser.new_page(viewport={"width": 1800, "height": 900})
        await page.goto(f"file://{f.name}")
        await page.wait_for_timeout(1500)
        for name, mode, frame in SHOTS:
            await page.evaluate(f"setShell('{mode}'); go({frame}, true)")
            await page.wait_for_timeout(1200)
            await page.locator("#stage").screenshot(path=str(HERE / name))
            print("wrote", HERE / name)
        await browser.close()


asyncio.run(main())
