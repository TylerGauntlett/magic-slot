#!/usr/bin/env python3
"""Open the published playground as a visitor does, Pyodide from its CDN and all, and wait until its machine runs (T-0490).

    python3 demo/play/visit.py [address] [--tries 3]

The browser tests run on a copy of Pyodide (`pyodide_copy.py`), so this is what notices that the CDN no longer has the release, or
that the published page is broken. The `demo cdn` workflow runs it every day. A try that fails prints every request that failed and
why; only when every try fails does it exit 1. Needs Playwright with Chromium.
"""
import argparse
import os
import sys
import time

SITE = "https://tylergauntlett.github.io/magic-slot/play/"
CDN = "https://cdn.jsdelivr.net/pyodide/"               # any release: the published page may be a merge behind worker.mjs
LOAD_S = 420                                            # as LOAD_MS in demo/tests/test_play_in_browser.py
BETWEEN_S = 120


def visit(browser, site):
    """None when the machine ran and Pyodide came from the CDN; else what went wrong."""
    context = browser.new_context(viewport={"width": 1600, "height": 950})
    asked, lost = [], []
    context.on("request", lambda r: asked.append(r.url))
    context.on("requestfailed", lambda r: lost.append(f"{r.url}: {r.failure}"))
    context.on("response", lambda r: lost.append(f"{r.url}: {r.status}") if r.status >= 400 else None)
    context.add_init_script("window.requestAnimationFrame = () => 0;")       # no picture: the software renderer would take the processor
    began = time.monotonic()
    try:
        page = context.new_page()
        page.goto(f"{site}?start=new&speed=max")
        page.wait_for_function("window.PLAY && (PLAY.ready || PLAY.dead)", timeout=LOAD_S * 1000, polling=200)
        dead, ready = page.evaluate("[PLAY.dead, PLAY.ready]")
        if dead:
            raise RuntimeError(dead)
        status = page.evaluate("cardCatalogBridge('/api/v1/status').then(r => r.status)")
        if status != 200:
            raise RuntimeError(f"the machine's service answered /status with {status}")
        if not any(url.startswith(CDN) for url in asked):
            raise RuntimeError(f"nothing was asked of {CDN}: the published page no longer loads Pyodide from there")
        print(f"{site}: Pyodide {ready['pyodide']} from its CDN, the machine ran after {time.monotonic() - began:.0f} s")
        return None
    except Exception as err:
        return f"{type(err).__name__}: {err}\nrequests that failed: {lost[-20:] or 'none'}"
    finally:
        context.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("site", nargs="?", default=SITE)
    ap.add_argument("--tries", type=int, default=3)
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("DEMO_CHROME") or None,
                                    args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        for n in range(1, a.tries + 1):
            wrong = visit(browser, a.site)
            if wrong is None:
                return 0
            print(f"try {n} of {a.tries}: {wrong}", flush=True)
            if n < a.tries:
                time.sleep(BETWEEN_S)
    print(f"::error title=The published playground does not start::{a.tries} tries failed; the log says which requests")
    return 1


if __name__ == "__main__":
    sys.exit(main())
