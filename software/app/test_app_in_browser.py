"""The app (`software/app/web`) in a browser, against the service on the simulated machine with drawn cards (T-0441).

What `serve.py --hardware twin --stand-in-cards` starts, over HTTP and `/events`: cards filed, one confirmed on Review, one corrected from
its printing's copies, both exports saved. It needs Playwright with Chromium; without them it is skipped, unless APP_BROWSER_REQUIRED=1,
which the workflow `service` sets in its job `app`.
"""
import csv
import os
import re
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


# ---- a column goes on, and comes off (T-0479) -------------------------------------------------------------------------------------

ICD = (Path(__file__).resolve().parents[2] / "docs/interfaces/ICD-04-service-api.md").read_text(encoding="utf-8")


def in_the_document(words):
    """The words the app shows, which ICD-04 2a or 2b must have: `{}` stands for what the document leaves open."""
    assert words in ICD, words
    return words


class App:
    """The app in a page, on a running service: what a person sees and taps."""

    def __init__(self, chromium, r, shots=""):
        self.r, self.shots, self.errors = r, shots and os.environ.get("APP_SHOTS"), []
        self.page = chromium.new_page(viewport=PHONE)
        self.page.set_default_timeout(30_000)
        self.page.on("pageerror", lambda e: self.errors.append(f"uncaught: {e}"))
        self.go("home")

    def go(self, screen):
        self.page.goto(f"http://127.0.0.1:{self.r.port}/#{screen}")

    def tap(self, name):
        self.page.get_by_role("button", name=name, exact=True).click()

    def see(self, text):
        try:
            self.page.locator("#main").get_by_text(text).first.wait_for()
        except Exception as why:                                  # what was there instead says more than what was not
            raise AssertionError(f"{text!r} is not on the screen: {self.page.locator('#main').inner_text()!r}, {self.r.status()}") from why

    def titles(self, *want):
        for t in want:
            self.page.locator(".card h2", has_text=t).first.wait_for()

    def gone(self, title):
        self.page.locator(".card h2", has_text=title).wait_for(state="detached")

    def shot(self, name):
        if self.shots:
            self.page.wait_for_timeout(300)
            self.page.screenshot(path=f"{self.shots}/{name}.png")

    def close(self):
        assert not self.errors
        self.page.close()


@pytest.fixture
def idle(tmp_path):
    """The service on the simulated machine, calibrated, with no card filed."""
    from test_jobs import ready
    from test_serve import Running
    started = []

    def running(folder=tmp_path, **kw):
        started.append(Running(folder, **kw))
        return started[-1]
    try:
        yield ready(running)
    finally:
        for r in started:
            r.close()


def test_a_column_goes_on_and_comes_off_by_the_app_s_buttons(chromium, idle):
    import wall
    from test_attention import Paused
    from test_jobs import ask
    r, app = idle, App(chromium, idle, "columns")
    n = r.status()["wall"]["columns"]
    assert n == 3
    jobs = lambda: [j["kind"] for j in ask(r, "GET", "/jobs?limit=100")["jobs"]]

    # on: More, Columns, the button, once more, and only then does the machine move
    app.page.get_by_text("More", exact=True).click()
    app.page.locator('a[href="#columns"]').click()
    before = len(jobs())
    app.tap("Add a column")
    app.titles("Add a column?")
    app.shot("add-ask")
    app.tap("Not now")
    app.gone("Add a column?")
    assert len(jobs()) == before
    app.tap("Add a column")
    app.tap("Start: park the retriever")
    app.titles("Add the column now")
    app.see("Push the new base onto the pins of the last one")
    app.see("The wall is closed.")
    app.shot("add-parked")
    r.hw.motion.open_cover()
    app.see("The wall is open.")
    r.until(lambda s: "opened_at" in s["covers"])                 # the service's own watch has seen it too
    with Paused(r):
        r.hw.motion.add_column()
    app.see(f"Column {n + 1} is ready.")
    app.see("adding a column · finished")
    app.shot("added")
    s = r.status()
    assert s["wall"]["columns"] == n + 1 and s["counts"]["attention"] == 0 and jobs()[0] == "add_column"

    # off: two cards in it, which go elsewhere first; the starter's columns are not offered
    pocket = wall.column_pockets(n)[0]
    r.do(lambda m: [m.intake(pocket), m.intake(pocket)])
    stored = r.status()["counts"]["stored"]
    app.see("ready · 2 cards")
    app.tap("Empty a column")
    app.titles("Which column?")
    offered = app.page.locator(".card", has_text="Which column?").get_by_role("button").all_inner_texts()
    assert offered == [*(f"Column {c + 1} · 0 cards" for c in range(2, n)), f"Column {n + 1} · 2 cards", "Not now"]
    app.shot("empty-which")
    app.tap(f"Column {n + 1} · 2 cards")
    app.titles(f"Empty column {n + 1}?")
    assert len(jobs()) == before + 1
    app.tap(f"Start: empty column {n + 1}")
    app.titles(in_the_document("Column {n} can come off").format(n=n + 1))
    app.see(in_the_document("Column {n} is empty, and the retriever is parked out of the way. Leave the power on. Take off the end cap, then column {n}, "
                            "and push the end cap back on. The machine starts to move by itself once the end cap is on.").format(n=n + 1))
    assert "**Leave it on**" in ICD
    app.shot("take-off")
    app.tap("Leave it on")                                        # it stays, empty, and in use again
    app.see("emptying a column · stopped")
    assert r.until(lambda s: s["job"] is None)["wall"]["columns"] == n + 1

    app.tap("Empty a column")
    app.tap(f"Column {n + 1} · 0 cards")
    app.tap(f"Start: empty column {n + 1}")
    app.titles(f"Column {n + 1} can come off")
    r.hw.motion.open_cover()
    app.see("The wall is open.")
    r.until(lambda s: "opened_at" in s["covers"])                 # the service's own watch has seen it too
    with Paused(r):
        r.hw.motion.remove_column(n)
    app.titles(in_the_document("A column is off"))
    app.see(in_the_document("The wall has one column fewer. No cards were in it. Is it coming back?"))
    app.see(f"The column is off. The wall has {n} columns now.")
    app.go("attention")
    app.shot("off-empty")
    app.tap("It is not coming back")                              # no card is in question: asked once
    app.see("Nothing needs you")
    s = r.status()
    assert s["wall"]["columns"] == n and s["counts"]["missing"] == 0 and s["counts"]["stored"] == stored
    app.close()


def test_a_column_taken_off_unasked_is_asked_about_in_the_document_s_words(chromium, idle):
    from test_attention import on_between_jobs, widened
    r = idle
    widened(r, 4)                                                 # two cards in column 4, one in column 3
    app = App(chromium, r, "columns")
    app.go("columns")
    app.see("4 of 4")
    assert app.page.get_by_role("button", name="Add a column", exact=True).is_disabled()       # and it says why
    app.see("Four columns is the most.")
    on_between_jobs(r, lambda: r.hw.motion.remove_column(2))
    app.go("attention")
    app.titles(in_the_document("Which column did you take off?"))
    app.see(in_the_document("The machine counts one column fewer but cannot tell which one went. Columns count from the lift tower."))
    ask = app.page.locator(".card", has_text="Which column did you take off?")
    assert ask.get_by_role("button").all_inner_texts() == ["Column 3", "Column 4", "I will put it back"]      # not "gone" yet
    app.shot("off-which")
    r.until(lambda s: s["state"] == "idle")
    app.tap("Column 3")
    app.titles("A column is off")
    app.see("The wall has one column fewer, and 1 card is in the column that is off. Put it back at the right-hand end to use it.")
    in_the_document("The wall has one column fewer, and {cards} cards are in the column that is off. Put it back at the right-hand end to use them.")
    r.until(lambda s: s["job"] is None and s["last_job"]["kind"] == "check_columns" and s["pockets"]["suspect"] == 0)
    card = app.page.locator(".card", has_text="A column is off")
    assert card.get_by_role("button").all_inner_texts() == ["I will put it back", "It is not coming back"]
    app.shot("off-cards")

    # put back: it is out of the way, on every other screen too, and still there to be answered
    app.tap("I will put it back")
    app.see("You said you will put it back.")
    app.go("home")
    app.see("Cards stored")
    assert app.page.locator("#banner").is_hidden()
    app.go("attention")
    app.tap("It is not coming back")
    app.see("1 card will be listed as missing.")
    in_the_document("{cards} cards will be listed as missing.")
    assert r.status()["counts"]["missing"] == 0
    app.shot("off-sure")
    app.tap("Go back")
    app.tap("It is not coming back")
    app.tap("Yes, list it as missing")
    app.see("Nothing needs you")
    assert r.status()["counts"]["missing"] == 1
    app.close()


def test_a_lost_calibration_is_on_home_and_refuses_in_its_words(chromium, idle):
    from test_attention import widened
    r = idle
    widened(r, 3)
    app = App(chromium, r, "columns")
    r.do(lambda m: (setattr(m, "cal_tries", 2), m._lose_calibration("track_stalled")))
    stuck = in_the_document("The cart got stuck on its way, so the machine no longer knows exactly where its pockets are.")
    look = in_the_document("Look along the track for what stopped it: a card, a cable, a loose part. Then press Calibrate the wall.")
    app.see(stuck)
    app.see(look)
    app.shot("lost")
    app.go("columns")
    app.tap("Empty a column")
    app.tap("Column 3 · 2 cards")
    app.tap("Start: empty column 3")
    app.titles("Calibrate the wall first")
    app.see(stuck)
    app.shot("refused")
    app.tap("Calibrate the wall")
    r.until(lambda s: s["job"] is None and "calibration_lost" not in s["wall"], 60)
    app.page.get_by_text("Last: calibrating · finished").wait_for()

    # by itself, and from the other cause: the page is shown each as the service would send it
    def told(route):
        got = route.fetch()
        body = got.json()
        body["wall"]["calibration_lost"] = {"since": "2026-12-27T06:00:00+00:00", "cause": "track_not_found", "waits_for_person": False}
        route.fulfill(response=got, json=body)
    app.page.route("**/api/v1/events", lambda route: route.abort())
    app.page.route("**/api/v1/status", told)
    app.page.reload()
    app.see(in_the_document("The cart could not find its home switch, so the machine no longer knows exactly where its pockets are."))
    app.see(in_the_document("It is measuring them again. This takes up to 30 minutes, and your cards stay where they are."))
    app.close()


REFUSED = {                                       # ICD-04 section 1, "What the app shows"
    "tray_open": ({"tray": "reject"}, "Shut the reject tray"), "cover_open": (None, "Put the cover back"),
    "needs_attention": (None, "The machine needs you first"), "machine_fault": ({"cause": "stopped"}, "The machine has stopped"),
    "wall_full": (None, "The machine is full"), "wall_changing": (None, "Finish adding the column first"),
    "wall_uncalibrated": (None, "Calibrate the wall first"), "busy": ({"job": None}, "The machine is finishing a card.")}


def test_every_refusal_of_a_wall_job_stays_on_the_screen_with_its_reason(chromium, idle):
    """The buttons are grey while /status tells of a reason; these are the starts that race it, one for each code."""
    from test_jobs import ask
    app = App(chromium, idle)
    before = len(ask(idle, "GET", "/jobs?limit=100")["jobs"])
    app.go("columns")
    for code, (detail, title) in REFUSED.items():
        body = {"error": code, "message": "The machine is finishing a card.", **({"detail": detail} if detail else {})}
        app.page.route("**/api/v1/jobs", lambda route, request, body=body: route.fulfill(status=409, json=body) if request.method == "POST" else route.continue_())
        app.page.locator(".card", has_text="Change the wall").get_by_role("button", name="Add a column").click()    # a full machine offers it above too
        app.tap("Start: park the retriever")
        app.titles(title)
        app.page.unroute("**/api/v1/jobs")
    row = next(line for line in ICD.splitlines() if line.lstrip().startswith("| `add_column` | —"))
    assert "as calibrate `full`" in row and len(ask(idle, "GET", "/jobs?limit=100")["jobs"]) == before
    app.close()


# ---- faults, the camera's calibration, one bin and Stop now (T-0463) ----------------------------------------------------------------

def shown(app, change):
    """The page sees `/status` as `change(status)` leaves it: what the simulated machine does not come to by itself."""
    def told(route):
        got = route.fetch()
        body = got.json()
        change(body)
        route.fulfill(response=got, json=body)
    app.page.route("**/api/v1/events", lambda route: route.abort())
    app.page.route("**/api/v1/status", told)
    app.page.reload()


@pytest.fixture
def fresh(tmp_path):
    """The service on the simulated machine, its camera never calibrated, eight cards on the feed tray."""
    from test_jobs import ready
    from test_serve import Running
    started = []

    def running(folder=tmp_path, **kw):
        started.append(Running(folder, **kw))
        return started[-1]
    try:
        yield ready(running, calibrated=False)
    finally:
        for r in started:
            r.close()


def test_the_camera_s_calibration_says_why_and_how_it_ended(chromium, fresh):
    from test_jobs import ask
    r, app = fresh, App(chromium, fresh, "calibrate")
    feed = r.hw.motion.pockets[r.thread.machine.input].stack
    more = feed[:]
    app.titles("First: calibrate the camera")
    app.see("The camera has not been calibrated yet.")
    del feed[3:]                                                  # three cards: too few
    app.go("add")
    app.see("The camera has not been calibrated yet.")
    app.tap("Calibrate the camera")
    app.titles("The camera was not calibrated")
    message = ask(r, "GET", "/jobs?limit=1")["jobs"][0]["message"]
    assert "ran out after 3 of 5" in message
    app.see(message)
    app.shot("camera-failed")
    app.go("home")
    app.titles("The camera was not calibrated")
    assert app.page.get_by_role("link", name="Try again").get_attribute("href") == "#add"
    app.page.evaluate("localStorage.clear()")                     # another screen, which did not start it, says so too (T-0491)
    app.page.reload()
    app.titles("The camera was not calibrated")
    r.do(lambda m: (m.tray_opened(m.input), feed.extend(more), m.tray_closed(m.input), m.tray_opened(m.output),
                    r.hw.motion.pockets[m.output].stack.clear(), m.tray_closed(m.output)))
    app.go("setup")
    app.see("The camera has not been calibrated yet.")
    app.tap("Calibrate the camera")
    app.titles("The camera is calibrated")                        # on Home, where Setup's button goes
    app.see("Take the five cards off the retrieved tray.")
    assert app.page.locator(".card h2", has_text="Ready:").count() == 0                            # the same cards, said once
    app.shot("camera-done")
    app.go("add")
    app.titles("The camera is calibrated", "Add cards")
    app.page.evaluate("localStorage.clear()")                     # another screen, which did not start it, says so too
    app.page.reload()
    app.titles("The camera is calibrated")

    for camera, words in (
            ({"why": "unreadable"}, "The camera's calibration file is missing or damaged."),
            ({"why": "settings", "changed": ["exposure_us", "lens_position"]}, "The camera's settings have changed since it was calibrated: exposure, focus."),
            ({"why": "settings", "changed": ["level_offset_mm"]}, "The height of the photo station was measured again since the camera was calibrated."),
            ({"why": "settings", "changed": ["gain", "level_offset_mm", "station_dx_mm"]},
             "The camera's settings have changed since it was calibrated: brightness. The place of the photo station was measured again since the camera was calibrated.")):
        for screen in ("home", "add"):
            app.go(screen)
            shown(app, lambda s, camera=camera: s.update(camera={"calibrated": False, "taken_at": "2026-12-01T00:00:00+00:00", **camera}))
            app.titles("Calibrate the camera again")
            assert app.page.locator(".card", has_text="Calibrate the camera again").locator("p").first.inner_text() == words
            app.page.unroute("**/api/v1/status")
    app.close()


def test_one_bin_is_calibrated_from_setup(chromium, idle):
    from test_jobs import ask
    r, app = idle, App(chromium, idle, "calibrate")
    app.go("setup")
    app.tap("Calibrate one bin")
    app.titles("Which bin?")
    names = app.page.locator(".card", has_text="Which bin?").get_by_role("button").all_inner_texts()
    assert names == [f"Column {c} · {level} level" for c in range(1, r.status()["wall"]["columns"] + 1) for level in ("top", "bottom")] + ["Not now"]
    app.shot("one-bin")
    app.tap("Column 2 · bottom level")
    app.page.get_by_text("Last: calibrating · finished").wait_for()
    got = ask(r, "GET", "/jobs?limit=1")["jobs"][0]
    assert (got["kind"], got["what"], got["column"], got["level"], got["state"], got["done"]) == ("calibrate", "bin", 1, 0, "finished", 6)
    app.go("jobs")
    app.see("Calibrating column 2, bottom level")
    r.hw.motion.trays[r.thread.machine.output] = 20.0             # a tray out greys them all, with the reason
    app.go("setup")
    app.page.get_by_role("button", name="Shut the retrieved tray").first.wait_for()
    assert app.page.get_by_role("button", name="Calibrate one bin").is_disabled()
    app.close()


def test_the_machine_s_home_always_offers_stop_now_and_every_fault_says_what_to_do(chromium, idle):
    from test_icd04_openapi import app_words
    r, app = idle, App(chromium, idle, "faults")
    look = app_words("LOOK")
    stop = app.page.get_by_role("button", name="Stop now")
    app.see("Cards stored")
    assert stop.count() == 0                                      # the phone has it under More
    app.page.set_viewport_size({"width": 360, "height": 640})
    app.page.goto(f"http://127.0.0.1:{r.port}/?screen=machine#home")
    app.see("Cards stored")
    assert r.status()["job"] is None and stop.count() == 1
    assert stop.bounding_box()["y"] + stop.bounding_box()["height"] <= app.page.locator("#tabs").bounding_box()["y"]       # in sight without scrolling
    app.shot("machine-home")
    stop.click()                                                  # a brush does nothing
    assert r.status()["state"] == "idle"
    stop.click(delay=1300)
    r.until(lambda s: s["state"] == "fault" and s["fault_cause"] == "stopped")
    app.go("attention")
    app.titles("The machine is stopped")                          # by a person, not by itself
    app.see(look["stopped"])
    app.shot("stopped")
    app.tap("I've looked: try again")
    app.see("Nothing needs you")
    r.until(lambda s: s["state"] == "idle")

    # each other cause, as the list would send it
    said = {"cause": "stopped"}
    app.page.route("**/api/v1/events", lambda route: route.abort())
    app.page.route("**/api/v1/status", lambda route: (lambda got: route.fulfill(response=got, json={**got.json(), "state": "fault"}))(route.fetch()))
    app.page.route("**/api/v1/attention", lambda route: route.fulfill(json={"items": [
        {"id": "f-" + said["cause"], "kind": "fault", "opened_at": "2026-12-27T06:00:00+00:00", "choices": ["fault_cleared"], "detail": {"card_held": True, **said}}]}))
    app.page.reload()
    opened = "has to be opened with a hex key: the user manual, chapters 19 to 21, says how."
    pages = {"home_failed": "the user manual, chapter 8, says what to do when the retriever stands half out of the lift tower.", "link_lost": opened,
             "shutdown": opened, "sensor_failed": "the user manual, chapter 8, says which plugs at the Pi can be reached."}       # T-0583
    assert {cause for cause, words in look.items() if "manual" in words} == set(pages)
    for cause, words in look.items():
        said.clear()
        said.update(cause=cause, **({"message": "\n Unable to connect\nOnce more"} if cause == "shutdown" else {}))
        app.see(words)
        assert pages.get(cause, "") in words
        app.see("A card is still held on the cup")
        app.shot(cause)
        if cause == "shutdown":
            app.see("Unable to connect")
            assert "Once more" not in app.page.locator("#main").inner_text()                       # its first line only (ICD-04 2a)
    said.clear()
    said.update(cause="sensor_failed", sensor="camera")
    app.see("A sensor could not be read: the camera.")
    app.close()


def test_a_stuck_and_a_dropped_card_name_the_cover_to_open(chromium, idle):
    """T-0497: the service's own `cover` for each place (`attention.py`), as the list sends it, worded: lid or back cover, columns from 1."""
    import attention
    app, items = App(chromium, idle, "covers"), []
    app.page.route("**/api/v1/events", lambda route: route.abort())
    app.page.route("**/api/v1/attention", lambda route: route.fulfill(json={"items": items}))
    app.page.route("**/api/v1/status", lambda route: (lambda got: route.fulfill(
        response=got, json={**got.json(), "counts": {**got.json()["counts"], "attention": 1}}))(route.fetch()))

    def told(kind, where, shot, **detail):
        """What the prompt says, with the line that names the place."""
        items[:] = [attention._item(kind, "2026-12-28T06:00:00+00:00", "2026-12-28T06:00:00+00:00", detail, where=where)]
        app.go("attention")
        app.page.reload()
        app.titles({"jam": "A card is stuck", "loose_card": "A card was dropped"}[kind])
        app.shot(shot)
        return " ".join(app.page.locator("#main .card", has_text="A card").first.locator("p").all_inner_texts())
    lid, back = in_the_document("the lid over column {}"), in_the_document("the back cover behind column {}")
    top, bottom, tray = (attention.address(p) for p in (19, 13, 11))
    assert (top["level"], bottom["level"]) == (1, 0) and top["column"] > 0 and bottom["column"] > 0

    said = told("jam", top, "jam-top")
    assert lid.format(top["column"] + 1) in said and "back cover" not in said, said
    said = told("jam", bottom, "jam-bottom")
    assert back.format(bottom["column"] + 1) in said and not re.search(r"\blid\b", said), said
    said = told("jam", tray, "jam-tray")                          # a tray's pile is on the top level: under the lid
    assert lid.format(1) in said and "back cover" not in said, said
    said = told("jam", None, "jam-no-cover")                      # no cover named: none is guessed
    assert not re.search(r"\blid\b|back cover|column", said) and "Put back every cover you took off" in said, said

    near = {"column": 1, "near": True}
    said = told("loose_card", near, "loose")
    assert back.format(2) in said and not re.search(r"\blid\b", said), said
    said = told("loose_card", near, "loose-tray", tray="retrieved")
    assert back.format(2) in said and said.index("pull that tray out") < said.index("back cover"), said       # the tray comes first
    said = told("loose_card", None, "loose-no-cover")
    assert not re.search(r"\blid\b|column", said), said
    app.close()


def test_a_doubt_says_when_cards_in_hand_may_be_fed_in(chromium, idle):
    """T-0431: a doubted tray, a pocket of the wall and a loose card, as the list sends them, in ICD-04 2b's words."""
    app, items = App(chromium, idle, "doubts"), []

    def item(kind, where, choices, **detail):
        return {"id": kind + str(where.get("pocket_id", "")), "kind": kind, "opened_at": "2026-12-28T06:00:00+00:00", "choices": choices, "where": where, "detail": detail}
    app.page.route("**/api/v1/events", lambda route: route.abort())
    app.page.route("**/api/v1/attention", lambda route: route.fulfill(json={"items": items}))

    def counted(route):
        got = route.fetch()
        body = got.json()
        body["counts"]["attention"] = len(items)
        route.fulfill(response=got, json=body)
    app.page.route("**/api/v1/status", counted)
    tray = item("suspect_pocket", {"pocket_id": 11, "column": 0, "k": 1, "level": 1, "row": 1}, ["pocket_is_right"], cause="fault", cards=1, tray="retrieved", check_first=1)
    pocket = item("suspect_pocket", {"pocket_id": 19, "column": 1, "k": 0, "level": 1, "row": 0}, ["pocket_is_right", "reverify"], cause="fault", cards=3, reverify_seconds=93)
    loose = item("loose_card", {"column": 0, "near": True}, ["looked"], tray="retrieved", check_first=1)
    twice, main = in_the_document("Fed in before that, one could be counted twice."), app.page.locator("#main")

    def show(*now):
        items[:] = now
        app.go("attention")
        app.page.reload()
    show(tray, pocket)
    app.titles("Check the retrieved tray", "Pocket not trusted")
    app.see("The machine lists 1 card on this tray. " + in_the_document("If that is not what lies there, take every card off and push the tray in. Then say it is right."))
    app.see(in_the_document("Keep the cards you take off until the pocket that is not trusted is checked.") + " " + twice)
    app.see(in_the_document("If you hold cards that came out of the machine, keep them until this pocket is checked.") + " " + twice)
    assert main.get_by_role("button", name=in_the_document("The tray is right"), exact=True).count() == 1
    assert main.get_by_role("button", name="The pocket is right", exact=True).count() == 1
    app.shot("tray")
    tray["detail"]["check_first"] = 2
    show(tray)
    app.see("Keep the cards you take off until the 2 pockets that are not trusted are checked.")
    show(loose)
    app.see(in_the_document("Another card may lie with it. Keep what you find until the pocket that is not trusted is checked, then put it on the feed tray."))
    app.shot("loose")

    del tray["detail"]["check_first"], loose["detail"]["check_first"]         # nothing else in doubt: nothing to wait for
    show(tray, loose)
    app.see(in_the_document("If you find it, put it on the feed tray with your next stack."))
    assert "until" not in main.inner_text()
    app.close()


# ---- the machine's picture of a card, a card written off, the time until the screen goes dark (T-0498) -------------------------------

LOADED = "[...document.querySelectorAll('button.photo img')].filter(i => i.complete && i.naturalWidth > 100).length"


def test_review_shows_the_machine_s_picture_beside_the_printings_or_says_there_is_none(chromium, filed):
    from test_jobs import ask
    r, app = filed, App(chromium, filed, "photos")
    items = ask(r, "GET", "/review")["items"]
    assert len(items) == 3 and all(i["photo_url"] for i in items)
    app.go("review")
    app.page.wait_for_function(f"{LOADED} === 3")
    assert app.page.locator("button.photo img").evaluate_all("all => all.map(i => new URL(i.src).pathname + new URL(i.src).search)") == [i["photo_url"] for i in items]
    row = app.page.locator(".card").first
    picture, choice = row.locator("button.photo").bounding_box(), row.locator(".choices button").first.bounding_box()
    assert picture["x"] + picture["width"] <= choice["x"] and choice["y"] < picture["y"] + picture["height"]       # side by side
    app.shot("review")
    row.locator("button.photo").click()
    large = app.page.locator("#large img")
    assert large.bounding_box()["width"] > 2 * picture["width"]
    app.shot("large")
    app.page.locator("#large").click()
    assert app.page.locator("#large").count() == 0
    row.get_by_role("button", name="Another card").click()         # the picture goes along to where the card is named
    app.see("Which is it really?")
    app.page.wait_for_function(f"{LOADED} === 1")
    app.shot("correct")

    # one never had a picture, one is lost from the disk: both say so, and the third stays
    (r.thread.machine.station.photos.folder / (items[1]["photo_url"].split("=")[1] + ".jpg")).unlink()
    r.do(lambda m: (m.db.execute("DELETE FROM service_photo WHERE card_id = ?", (items[0]["card_id"],)), m.db.commit()))
    page = chromium.new_context(viewport=PHONE).new_page()         # with nothing kept from before
    page.goto(f"http://127.0.0.1:{r.port}/#review")
    page.wait_for_function("document.querySelectorAll('.photo.none').length === 2")
    page.wait_for_function(f"{LOADED} === 1")
    assert page.locator(".card").nth(0).get_by_text("The machine has no picture of this card").is_visible()
    assert page.locator(".card").nth(1).get_by_text("The machine has no picture of this card").is_visible()
    page.context.close()

    # in the playground the page around the app answers its requests, and no server is behind the pictures' addresses
    page = chromium.new_context(viewport=PHONE).new_page()
    page.route("**/around", lambda route: route.fulfill(content_type="text/html", body="<script>window.cardCatalogBridge = (url, init) => fetch(url + (url.includes('?') ? '&' : '?') + 'asked', init)</script>"
                                                        "<iframe src='/#review' style='width:380px;height:780px'></iframe>"))
    page.route(lambda url: "/photos/" in url and "asked" not in url, lambda route: route.abort())
    page.goto(f"http://127.0.0.1:{r.port}/around")
    page.frames[1].wait_for_function("document.querySelectorAll('.photo.none').length === 2")
    page.frames[1].wait_for_function(f"{LOADED} === 1")
    assert page.frames[1].evaluate("document.querySelector('button.photo img').src").startswith("blob:")
    page.context.close()
    app.close()


def test_a_card_a_check_could_not_read_says_so_under_its_own_name_and_can_be_named_another(chromium, filed):
    """T-0532: a card whose printing was known, read as `none` in a check of its pocket, is on the reject tray under its own row."""
    from test_jobs import ask, ended
    from test_reverify_job import check, doubted
    r, app = filed, App(chromium, filed, "unread")
    first = ask(r, "GET", "/review")["items"][0]
    ask(r, "POST", f"/cards/{first['card_id']}/identity", {"scryfall_id": first["guess"]})
    pocket = r.do(lambda m: m._place(first["card_id"])[0])

    def deaf(m):
        real = m.station.identify
        m.station.identify = lambda: {**real(), "outcome": "none", "id": None, "name": None, "candidates": [], "reason": "no card found"}
    r.do(deaf)
    ended(r, check(r, doubted(r, pocket)))
    app.go("review")
    row = app.page.locator(".card").filter(has_text="The machine could not read this card when it checked its pocket")
    row.first.wait_for()                                           # the page asks for the list after it is drawn (T-0547: a slow runner)
    assert row.count() == 1
    app.shot("unread")
    row.get_by_role("button", name="Another card").click()
    app.see("Which is it really?")
    app.close()


def test_a_card_that_is_out_or_missing_is_written_off_after_one_question(chromium, idle):
    from test_catalog_read import mixed, write
    r, app = idle, App(chromium, idle, "writeoff")
    c, *_ = write(r, mixed)
    left = lambda card: r.do(lambda m: m.db.execute("SELECT kind FROM move_log WHERE card_id = ? ORDER BY seq DESC LIMIT 1", (card,)).fetchone()[0]) == "remove"
    count = lambda name: r.do(lambda m: m.db.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0])
    out, lost = count("checkout"), count("missing")
    app.page.route("**/api/v1/attention", lambda route: route.fulfill(json={"items": []}))
    app.page.reload()
    app.go("decks")
    app.titles("Missing")
    buttons = app.page.get_by_role("button", name="Write off", exact=True)
    assert buttons.count() == lost > 1
    buttons.first.click()
    app.see("Write off ")
    assert app.page.locator("#banner").is_hidden()
    app.page.unroute("**/api/v1/attention")
    r.do(lambda m: m.tray_opened(m.input))
    app.page.locator("#banner").wait_for()                         # the bar at the top pushes the page down under the question
    app.page.wait_for_timeout(300)
    sure = app.page.get_by_role("button", name="Yes, write it off").bounding_box()
    assert sure["y"] + sure["height"] <= app.page.locator("#tabs").bounding_box()["y"]       # the whole question is in sight
    app.shot("missing")
    app.tap("Keep it")
    assert count("missing") == lost and buttons.count() == lost     # nothing is done by the first tap, nor by the way back
    for n in range(lost, 0, -1):
        app.page.wait_for_function("n => document.querySelectorAll('.card.warn .row').length === n", arg=n)
        buttons.first.click()
        app.tap("Yes, write it off")
    app.gone("Missing")
    assert count("missing") == 0 and left(c["lost"]) and left(c["lost_unread"]) and count("checkout") == out

    # out in a deck: its last card written off empties the deck, and it is no longer listed
    deck, = r.do(lambda m: m.db.execute("SELECT DISTINCT deck_id FROM checkout WHERE card_id = ?", (c["in_deck"],)).fetchone())
    app.go(f"decks/{deck}")
    app.see("Write off: for a card you lost")
    app.shot("deck")
    for n in range(buttons.count(), 0, -1):
        app.page.wait_for_function("n => document.querySelectorAll('.card .row').length === n", arg=n)
        buttons.first.click()
        app.tap("Yes, write it off")
    app.see("None of its cards is out any more.")
    assert left(c["in_deck"]) and left(c["in_deck_unread"]) and not left(c["in_no_deck"])

    # among a printing's copies only the one that is out has the button; and one that came back meanwhile is not written off
    printing, = r.do(lambda m: m.db.execute("SELECT scryfall_id FROM card_identity WHERE card_id = ?", (c["in_no_deck"],)).fetchone())
    app.go(f"copies/{printing}")
    app.see("of this printing")
    app.page.get_by_text("out in a deck").wait_for()
    assert buttons.count() == 1
    buttons.click()
    back, = r.do(lambda m: m.db.execute("SELECT pocket_id FROM placement LIMIT 1").fetchone())
    write(r, lambda rows, m: rows.move(c["in_no_deck"], "intake", None, back, "returned"))
    app.tap("Yes, write it off")
    app.page.locator("#toast", has_text="This card is in the machine").wait_for()
    app.page.get_by_text("out in a deck").wait_for(state="detached")
    assert not left(c["in_no_deck"]) and buttons.count() == 0
    app.close()


def test_more_says_how_old_the_card_data_is_and_where_newer_data_comes_from(chromium, idle):
    """T-0500: the app has no button that fetches card data, so the screen that shows its date says how it is renewed."""
    app, data = App(chromium, idle, "carddata"), {"loaded": True, "date": "2026-12-04", "printings": 101510}
    app.page.route("**/api/v1/events", lambda route: route.abort())
    app.page.route("**/api/v1/status", lambda route: (lambda got: route.fulfill(response=got, json={**got.json(), "card_data": data}))(route.fetch()))
    app.page.reload()
    app.go("more")
    app.see("101,510 printings · 2026-12-04")
    app.see("Newer card data comes with a newer release of the machine's software. The user manual, chapter 10, says how to put it on.")
    app.shot("loaded")
    data = {"loaded": False, "date": None, "printings": None, "why": "none"}
    app.page.reload()
    app.see("Without card data the machine cannot name a card. The setup guide, chapter 6, says how to put it on.")
    assert app.page.get_by_text("Newer card data comes").count() == 0
    app.close()


def test_the_machine_s_screen_goes_dark_after_the_time_set_on_a_phone(chromium, idle):
    from test_jobs import ask
    r, app = idle, App(chromium, idle, "dark")
    tower = App(chromium, idle)
    tower.page.set_viewport_size({"width": 360, "height": 640})
    tower.page.clock.install()
    light = []
    tower.page.expose_function("machineBacklight", lambda state: light.append(state))   # what release/software/screen.py gives the page on the tower (T-0521)
    tower.page.goto(f"http://127.0.0.1:{r.port}/?screen=machine#home")
    tower.see("Cards stored")
    dark, wait = tower.page.locator("#dark"), lambda s: (tower.page.clock.fast_forward(s * 1000), tower.page.wait_for_timeout(700))
    tower.page.evaluate("window.stays = true")                     # gone after a reload
    wait(290)
    assert dark.is_hidden()                                        # 5 min at first

    app.go("more")
    app.see("dark after 5 min")
    app.page.get_by_text("The machine's screen").click()
    app.titles("Goes dark after")
    choices = app.page.locator(".choices button")
    assert [x.strip("✓ ") for x in choices.all_inner_texts()] == ["30 s", "1 min", "2 min", "5 min", "10 min", "30 min", "1 hour"]
    for name, seconds in (("1 hour", 3600), ("30 s", 30)):         # the ends of what the service takes
        app.tap(name)
        app.page.get_by_role("button", name=f"✓ {name}").wait_for()
        assert ask(r, "GET", "/settings") == {"screen_dim_after_s": seconds}
    app.shot("setting")
    dark.wait_for(state="visible")                                 # nobody touched it for longer than that: at once, without a reload

    tab = tower.page.locator('#tabs a[data-tab="add"]').bounding_box()
    there = tab["x"] + tab["width"] / 2, tab["y"] + tab["height"] / 2
    tower.page.mouse.click(*there)                                 # the touch that wakes it presses nothing
    dark.wait_for(state="hidden")
    assert tower.page.evaluate("location.hash") == "#home"
    wait(20)
    tower.page.mouse.click(*there)                                 # this one does, and starts the time again
    tower.titles("Add cards")
    wait(20)
    assert dark.is_hidden()
    wait(20)
    assert dark.is_visible()
    pocket, = r.do(lambda m: m.db.execute("SELECT pocket_id FROM pocket WHERE role = 'storage' LIMIT 1").fetchone())
    ask(r, "POST", f"/pockets/{pocket}/suspect")                   # it asks for a person
    dark.wait_for(state="hidden")
    wait(40)
    assert dark.is_visible()
    r.do(lambda m: m.tray_opened(m.output))                        # somebody is at the machine
    dark.wait_for(state="hidden")
    tower.page.wait_for_timeout(200)
    assert light == ["on", "off"] * 3 + ["on"]                     # the backlight goes with the page, told once each time
    assert tower.page.evaluate("window.stays") is True and app.page.locator("#dark").count() == 0       # a phone never goes dark
    tower.close()
    app.close()


def test_the_machine_s_screen_goes_home_when_nobody_touches_it_and_a_phone_does_not(chromium, idle):
    """T-0530: two minutes, or the moment it goes dark; a page that tells somebody at the machine what to do stays."""
    from test_jobs import ask
    r, pages = idle, []
    for query in ("?screen=machine", ""):
        app = App(chromium, r)
        app.page.set_viewport_size({"width": 360, "height": 640})
        app.page.clock.install()
        app.page.goto(f"http://127.0.0.1:{r.port}/{query}#home")
        app.see("Cards stored")
        pages.append(app)
    tower, phone = pages
    dark, at = tower.page.locator("#dark"), lambda app=tower: app.page.evaluate("location.hash")
    tab = lambda name, app=tower: app.page.locator(f'#tabs a[data-tab="{name}"]').click()

    def wait(seconds, app=tower):
        app.page.wait_for_timeout(700)                             # the page looks twice a second: what just changed is seen before the time jumps
        app.page.clock.fast_forward(seconds * 1000)
        app.page.wait_for_timeout(700)

    for app in pages:                                              # somebody searches and walks away
        tab("search", app)
        app.page.locator("#q").fill("sol")
        app.see("No card of that name")
        wait(110, app)
        assert at(app) == "#search"
    tower.page.locator("#q").press("End")                          # a key counts as a touch
    wait(110)
    assert at() == "#search"
    for app in pages:
        wait(15, app)
    tower.see("Cards stored")
    assert at() == "#home" and dark.is_hidden()
    tab("search")
    assert tower.page.locator("#q").input_value() == ""            # nor is the last person's search one tap away
    wait(125)
    assert at() == "#home"
    wait(600, phone)
    assert at(phone) == "#search" and phone.page.locator("#q").input_value() == "sol"

    # dark sooner than that: Home lies behind the black sheet
    ask(r, "PUT", "/settings", {"screen_dim_after_s": 30})
    tab("more")
    tower.see("dark after 30 s")
    wait(35)
    assert dark.is_visible() and at() == "#home"
    dark.click()
    dark.wait_for(state="hidden")
    tower.see("Cards stored")
    ask(r, "PUT", "/settings", {"screen_dim_after_s": 3600})

    # what stays: the steps at a tray that is out, and what the machine asks; a doubted pocket can wait for weeks and does not
    tab("add")
    r.hw.motion.pull_tray(10)
    tower.see("Feed: out")
    wait(600)
    assert at() == "#add"
    r.hw.motion.push_tray(10)
    tower.see("Feed: shut")
    wait(125)
    assert at() == "#home"
    pocket, = r.do(lambda m: m.db.execute("SELECT pocket_id FROM pocket WHERE role = 'storage' LIMIT 1").fetchone())
    ask(r, "POST", f"/pockets/{pocket}/suspect")
    tower.page.locator("#banner").click()
    tower.titles("Pocket not trusted")
    wait(125)
    assert at() == "#home"
    ask(r, "POST", "/stop", want=202)
    r.until(lambda s: s["state"] == "fault")
    tower.page.locator("#banner", has_text="The machine is stopped").click()
    tower.titles("The machine is stopped")
    wait(600)
    assert at() == "#attention"
    for app in pages:
        app.close()


def test_a_page_opened_while_the_app_starts_is_not_emptied_again(chromium, idle):
    """T-0530: the first `/status` came after a tap had opened a page with a list; the list was taken away and asked for a second time."""
    app = App(chromium, idle)
    app.page.add_init_script("""window.asked = 0; const real = window.fetch.bind(window);
        window.fetch = async (url, how) => { if (url.endsWith("/decks")) asked++; const r = await real(url, how); if (url.endsWith("/status")) await new Promise(ok => setTimeout(ok, 500)); return r; };""")
    app.page.reload()
    app.go("decks")
    app.see("No cards are out")
    app.page.wait_for_timeout(1000)
    assert app.page.evaluate("asked") == 1
    app.see("No cards are out")
    app.close()
