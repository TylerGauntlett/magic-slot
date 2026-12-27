"""The app (`software/app/web`) in a browser, against the service on the simulated machine with drawn cards (T-0441).

What `serve.py --hardware twin --stand-in-cards` starts, over HTTP and `/events`: cards filed, one confirmed on Review, one corrected from
its printing's copies, both exports saved. It needs Playwright with Chromium; without them it is skipped, unless APP_BROWSER_REQUIRED=1,
which the workflow `service` sets in its job `app`.
"""
import csv
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "service"))

REQUIRED = os.environ.get("APP_BROWSER_REQUIRED") == "1"
PHONE = {"width": 390, "height": 800}


@pytest.fixture(scope="module")
def chromium():
    try:
        from playwright.sync_api import Error, sync_playwright
    except ImportError:
        (pytest.fail if REQUIRED else pytest.skip)("Playwright is not installed")
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch()
        except Error as why:
            (pytest.fail if REQUIRED else pytest.skip)(f"no browser: {why}")
        yield browser
        browser.close()


@pytest.fixture
def filed(tmp_path):
    """The service with three cards filed, each with its printing still to pick."""
    from test_jobs import ended, ready, start
    from test_serve import Running
    started = []

    def running(folder=tmp_path, **kw):
        started.append(Running(folder, **kw))
        return started[-1]
    try:
        r = ready(running)
        assert ended(r, start(r, kind="intake"))["done"] == 3
        yield r
    finally:
        for r in started:
            r.close()


def test_a_long_search_comes_in_pages_and_every_pile_of_decks_opens(chromium, filed):
    """T-0383: "Show more" until all 120 are there, a new search starting again; a deck's cards, and those out with no deck."""
    from test_catalog_read import AT, write
    from test_serve import storage
    r = filed

    def fill(rows, m):
        a, *_ = storage(m.db)
        for n in range(120):
            rows.printing(f"p{n}", f"Ash {n // 40}", "tst", str(n))
            rows.card(f"p{n}", a)
        deck = m.db.execute("INSERT INTO deck (name) VALUES ('Atraxa')").lastrowid
        for printing, deck_id in (("p3", deck), ("p4", None)):
            card, = m.db.execute("SELECT card_id FROM card_identity WHERE scryfall_id = ?", (printing,)).fetchone()
            rows.move(card, "checkout", m.output, None, "taken", deck_id)
        return deck
    deck = write(r, fill)
    page = chromium.new_page(viewport=PHONE)
    page.set_default_timeout(15_000)
    errors = []
    page.on("pageerror", lambda e: errors.append(f"uncaught: {e}"))
    page.goto(f"http://127.0.0.1:{r.port}/#search")
    rows, more = page.locator('a[href^="#copies/p"]'), page.get_by_role("button", name="Show more")
    page.locator("#q").fill("ash")
    for shown in (50, 100):
        page.get_by_text(f"{shown} of 120 printings are shown").wait_for()
        assert rows.count() == shown
        more.click()
    page.locator('a[href="#copies/p119"]').wait_for()
    hrefs = [x.get_attribute("href") for x in rows.all()]
    assert hrefs == [f"#copies/p{n}" for n in range(120)] and more.count() == 0
    assert page.locator(".card h2").all_inner_texts() == ["Ash 0", "Ash 1", "Ash 2"]        # one name, one card, across the pages' edges
    page.locator("#q").fill("ash 1")
    page.wait_for_function("document.querySelectorAll('a[href^=\"#copies/p\"]').length === 40")
    assert more.count() == 0

    page.goto(f"http://127.0.0.1:{r.port}/#decks")
    page.get_by_text("Its cards").nth(1).click()
    page.wait_for_url("**/#decks/none")
    page.get_by_text("TST · 4").wait_for()
    assert "No deck" in page.locator(".card h2").inner_text() and page.locator(".card .row").count() == 1
    page.get_by_role("button", name="‹ Decks").click()
    page.get_by_text("Its cards").first.click()
    page.wait_for_url(f"**/#decks/{deck}")
    page.get_by_text("TST · 3").wait_for()
    if folder := os.environ.get("APP_SHOTS"):
        page.screenshot(path=f"{folder}/deck.png")
        page.goto(f"http://127.0.0.1:{r.port}/#review")
        page.get_by_text("3 cards to review").wait_for()
        page.screenshot(path=f"{folder}/review-why.png")
    page.goto(f"http://127.0.0.1:{r.port}/#decks/999")
    page.get_by_text("None of its cards is out any more.").wait_for()
    assert not errors
    page.close()


def test_a_review_a_correction_and_the_exports_through_the_app(chromium, filed, tmp_path):
    from test_jobs import ask
    r, index = filed, filed.thread.machine.station.index
    about = {x["id"]: x for x in index.records}
    printed = lambda i: f"{about[i]['set'].upper()} · {about[i]['collector_number']}"
    page = chromium.new_page(viewport=PHONE)
    page.set_default_timeout(15_000)
    errors = []
    page.on("pageerror", lambda e: errors.append(f"uncaught: {e}"))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" and "favicon" not in m.location.get("url", "") else None)
    page.goto(f"http://127.0.0.1:{r.port}/")

    # Review: tap a printing that is not the best guess, confirm it alone
    page.get_by_text("Waiting for review").click()
    page.get_by_text("3 cards to review").wait_for()
    first = ask(r, "GET", "/review")["items"][0]
    pick = first["candidates"][1]
    assert page.get_by_role("button", name="Nothing ticked yet").is_disabled()          # no guess is ticked by itself
    row = page.locator(".card").first
    row.get_by_role("button", name=printed(pick)).click()
    page.get_by_role("button", name="Confirm 1 card").click()
    page.get_by_text("2 cards to review").wait_for()
    said = "SELECT scryfall_id, source FROM ident_log WHERE card_id = ? ORDER BY seq DESC LIMIT 1"
    identity = lambda card: r.do(lambda m: m.db.execute(said, (card,)).fetchone())
    assert identity(first["card_id"]) == (pick, "user")
    page.get_by_role("button", name="Tick the best guess of the others").click()
    page.get_by_role("button", name="Confirm 2 cards").wait_for()                       # and nothing is sent by the ticking
    assert r.status()["counts"]["review"] == 2

    # a card is corrected to another name, from the copies of its printing
    other = next(x for x in index.records if x["name"] != about[pick]["name"])
    page.goto(f"http://127.0.0.1:{r.port}/#search")
    page.locator("#q").fill(about[pick]["name"].lower())
    page.locator(f'a[href="#copies/{pick}"]').click()
    page.get_by_text("corrected by you").wait_for()
    copy = [c["card_id"] for c in ask(r, "GET", f"/printings/{pick}/copies")["copies"]].index(first["card_id"])
    page.get_by_role("button", name="Correct it").nth(copy).click()
    page.get_by_text("Which is it really?").wait_for()
    assert page.locator("#fixq").input_value() == about[pick]["name"]
    page.locator("#fixq").fill(f"{other['name']} {other['set']} {other['collector_number']}")
    page.locator(".row.go", has_text=printed(other["id"])).click()
    page.get_by_role("button", name="Yes, it is this printing").click()
    page.wait_for_url(f"**/#copies/{other['id']}")
    page.get_by_text("corrected by you").first.wait_for()
    assert identity(first["card_id"]) == (other["id"], "user")

    # both files
    page.get_by_text("More", exact=True).click()
    page.get_by_text("Export", exact=True).click()
    for button, name in (("Moxfield CSV", "card-catalog.csv"), ("Plain list", "card-catalog.txt")):
        with page.expect_download() as got:
            page.get_by_role("button", name=button).first.click()
        assert got.value.suggested_filename == name
        got.value.save_as(tmp_path / name)
    with open(tmp_path / "card-catalog.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert sum(int(x["Count"]) for x in rows) == 3 and other["id"] in {x["Scryfall ID"] for x in rows}
    assert f"1 {other['name']} ({other['set'].upper()}) {other['collector_number']}" in (tmp_path / "card-catalog.txt").read_text(encoding="utf-8").splitlines()
    if folder := os.environ.get("APP_SHOTS"):
        for tab in ("export", "review", f"copies/{other['id']}"):
            page.goto(f"http://127.0.0.1:{r.port}/#{tab}")
            page.wait_for_timeout(500)
            page.screenshot(path=f"{folder}/{tab[:6]}.png")
        page.get_by_role("button", name="Correct it").first.click()
        page.wait_for_timeout(700)
        page.screenshot(path=f"{folder}/correct.png")
    assert not errors
    page.close()
