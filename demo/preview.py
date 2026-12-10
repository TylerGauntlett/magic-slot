#!/usr/bin/env python3
"""Render the blueprint's two pictures from a built demo: preview-closed.png and preview-xray.png.

CI does this; nobody needs to run it by hand (T-0083). On every push to `main` the `demo` workflow renders the
pictures and publishes them to the `blueprint-pictures` branch, which is where `README.md` shows them from, so the
README always matches the built demo. On a pull request the same workflow renders the base and the pull request
side by side and posts them with the diff of the shared numbers (`demo/diff.py`).

To look at them yourself:

    python3 demo/build.py && python3 demo/preview.py [--dist demo/dist] [--out demo/dist] [--three-dir node_modules/three]

Needs Playwright with Chromium. three.js comes from the first of: --three-dir, $THREE_DIR, `demo/node_modules/three`
(`npm ci --prefix demo` installs the pinned three@0.128.0 there), and otherwise the CDN the published page uses. A
local copy is served in place of the CDN by intercepting the two requests, so the page's HTML is not edited. Without a
local copy and without a route to the CDN it stops and says so, rather than with a JavaScript error (T-0111). The
pictures go to --out (default: next to the built page, in `demo/dist/`, which is not committed).
"""
from __future__ import annotations

import argparse
import asyncio
import os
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


def find_three(three_dir: Path | None = None) -> Path | None:
    """The local three@0.128.0 to serve instead of the CDN, or None to use the CDN."""
    # A place the caller named (--three-dir or $THREE_DIR) must hold the package: a wrong one stops here rather than
    # quietly falling through to demo/node_modules or the CDN (T-0148; `Path(p) is p` is false, which let it through).
    for cand, named in ((three_dir, "--three-dir"), (os.environ.get("THREE_DIR"), "$THREE_DIR"),
                        (HERE / "node_modules" / "three", None)):
        if not cand:
            continue
        cand = Path(cand)
        if all((cand / rel).is_file() for rel in CDN.values()):
            return cand.resolve()
        if named:
            raise SystemExit(f"preview: {named} {cand} is not a three@0.128.0 package (no {' or '.join(CDN.values())}); "
                             "run `npm ci --prefix demo` or point --three-dir at node_modules/three")
    return None


def local_routes(three: Path | None) -> list[tuple[str, Path]]:
    """(CDN url, local file) pairs to register with page.route(url, serve(file))."""
    return [(url, three / rel) for url, rel in CDN.items()] if three else []


def serve(path: Path):
    """A route handler that answers with a local file (Playwright passes only the route to a one-argument handler)."""
    return lambda route: route.fulfill(path=str(path), content_type="application/javascript")


NO_THREE = ("three.js did not load from {where}: {why}. This machine probably has no route to the CDN. Install the "
            "pinned copy with `npm ci --prefix demo` (or `npm i three@0.128.0` anywhere and pass --three-dir / set THREE_DIR)")


def three_missing(failed: list, three: Path | None, has_three: bool) -> str | None:
    """Why the page has no three.js, in words, or None if it has it."""
    if has_three:
        return None
    where = str(three) if three else ", ".join(CDN)
    why = "; ".join(failed) if failed else "THREE is undefined after loading"
    return NO_THREE.format(where=where, why=why)


async def render(dist: Path, out: Path, three_dir: Path | None = None) -> list[Path]:
    from playwright.async_api import async_playwright

    three = find_three(three_dir)
    out.mkdir(parents=True, exist_ok=True)
    written = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        page = await browser.new_page(viewport={"width": 1800, "height": 900})
        for url, path in local_routes(three):
            await page.route(url, serve(path))
        errors, failed = [], []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("requestfailed", lambda r: failed.append(f"{r.url} ({r.failure})") if r.url in CDN else None)
        await page.goto((dist / "index.html").resolve().as_uri())
        await page.wait_for_timeout(1500)
        missing = three_missing(failed, three, await page.evaluate("typeof THREE !== 'undefined'"))
        if missing:
            raise SystemExit("preview: " + missing)
        if errors:
            raise SystemExit(f"preview: the page failed to start: {errors[0]}")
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
    ap.add_argument("--three-dir", type=Path, help="a local three@0.128.0 package (default: $THREE_DIR, then demo/node_modules/three, then the CDN)")
    args = ap.parse_args(argv)
    asyncio.run(render(args.dist, args.out or args.dist, args.three_dir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
