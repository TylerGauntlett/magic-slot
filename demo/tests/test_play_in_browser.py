"""The playground in a browser (demo/play): the page, the service and the twin in a worker, and the app in its frame.

One session, by the page's own buttons and the app's: cards picked, set on the feed tray, the camera calibrated, the cards filed,
one searched for, brought out and taken. It needs what the other browser tests need (`conftest.py`), the playground built
(`python3 demo/build.py` with `demo/play/requirements.txt` installed), and Pyodide: from a copy
in the folder PYODIDE_DIR names (`python3 demo/play/pyodide_copy.py <folder>` makes one; the `demo` workflow keeps one, T-0490), or,
without that, from its CDN as a visitor's browser gets it.
"""
import functools
import http.server
import json
import os
import shutil
import sys
import threading
import time
from pathlib import Path

import pytest

from conftest import need, preview

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "play"))
import pyodide_copy  # noqa: E402

DIST = Path(__file__).resolve().parents[1] / "dist"
PYODIDE_DIR = os.environ.get("PYODIDE_DIR")
LOAD_MS = 420_000          # without a copy, Pyodide, numpy and OpenCV are about 27 MB from the CDN; a slow runner has taken minutes for less (T-0307)


# A filled machine for the whole sessions, made in seconds: 60 cards, two in most pockets (T-0437). The published ones are only started.
SMALL = [{"key": "small", "title": "60 cards", "about": "For the tests.", "ids": lambda doc: [c["id"] for c in doc["cards"][:60]]}]


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def translate_path(self, path):
        if PYODIDE_DIR and path.startswith("/pyodide/"):
            return os.path.join(PYODIDE_DIR, path.split("?")[0][len("/pyodide/"):])
        return super().translate_path(path)


def serve(folder):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(folder)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def built():
    need((DIST / "play" / "machine.zip").is_file(), "the playground is not built: pip install -r demo/play/requirements.txt && python3 demo/build.py")


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    """The playground as built, with stand-in cards whatever it was built with (T-0436): the whole sessions below need every card
    read exactly and must not hang on a third party's file host."""
    built()
    sys.path.insert(0, str(DIST.parent / "play"))
    import playground
    folder = tmp_path_factory.mktemp("site")
    shutil.copytree(DIST / "play", folder / "play")
    playground.restock(folder / "play", "stand-in", SMALL)
    server = serve(folder)
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


@pytest.fixture(scope="module")
def real_site():
    """The playground exactly as built and published."""
    built()
    server = serve(DIST)
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


@pytest.fixture
def play(chromium, site):
    browser, three = chromium
    context = browser.new_context(viewport={"width": 1600, "height": 950})
    for url, path in preview.local_routes(three):
        context.route(url, preview.serve(path))
    # The picture is not what is tested: without its draw loop the software renderer leaves the worker the processor.
    context.add_init_script("window.requestAnimationFrame = () => 0;")
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(f"uncaught: {e}"))
    page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)

    requests = []
    context.on("request", lambda r: requests.append(r.url))
    lost = []                                                    # why Pyodide did not load is in no message of the page's
    context.on("requestfailed", lambda r: lost.append(f"{r.url}: {r.failure}"))
    context.on("response", lambda r: lost.append(f"{r.url}: {r.status}") if r.status >= 400 else None)

    def opened(query="&start=new", at=None, choose=None, before=None):
        page.requests = requests
        if before:
            before(context)
        page.goto(f"{at or site}/play/?speed=max{'&pyodide=/pyodide/' if PYODIDE_DIR else ''}{query}")
        if choose:
            page.locator(f'#choice button[data-start="{choose}"]').click()
        wait(page, "window.PLAY && (PLAY.ready || PLAY.dead)", timeout=LOAD_MS)
        dead = page.evaluate("PLAY.dead")
        assert dead is None, f"{dead}\nrequests that failed: {lost[-20:]}\nthe console: {errors[-20:]}"
        if PYODIDE_DIR:                                          # the copy is of the release visitors get, and the page used it alone
            assert page.evaluate("PLAY.ready.pyodide") == pyodide_copy.version()
            assert any("/pyodide/pyodide.asm.wasm" in url for url in requests)
            assert [url for url in requests if url.startswith(pyodide_copy.address())] == []
        return page, page.frame_locator("#phone"), errors

    yield opened
    context.close()


def wait(page, what, timeout=30_000):
    """`wait_for_function`, asked every 200 ms: its usual clock is the page's requestAnimationFrame, which `play` has stopped."""
    try:
        page.wait_for_function(what, timeout=timeout, polling=200)
    except Exception as err:
        seen = page.evaluate("JSON.stringify([PLAY.status && [PLAY.status.state, PLAY.status.job, PLAY.status.trays, PLAY.status.counts], PLAY.bench, PLAY.dead])")
        raise AssertionError(f"never true: {what}\nthe page had: {seen[:1500]}") from err


def at_rest(page, timeout=180_000):
    wait(page, "PLAY.status && !PLAY.status.job && ['idle', 'tray_open'].includes(PLAY.status.state)", timeout=timeout)


def tray(page, n, what):
    page.locator(".tray").nth(n).get_by_role("button", name=what).click()
    wait(page, f"PLAY.bench.trays[['feed', 'retrieved', 'reject'][{n}]].out === {'true' if what == 'Pull out' else 'false'}")


def feed_hand(page, count, then):
    tray(page, 0, "Pull out")
    page.get_by_role("button", name=f"Set your {count} on it").click()
    wait(page, f"PLAY.bench.trays.feed.cards.length === {then}")
    tray(page, 0, "Push in")
    wait(page, "PLAY.status && PLAY.status.trays[0].seated && PLAY.status.state === 'idle'")


def run_session(page, app):
    names = [page.locator("#binder .cardrow span").nth(i).text_content() for i in range(7)]
    for i in range(7):
        page.locator("#binder .cardrow").nth(i).click()
    feed_hand(page, 7, 7)
    app.locator('#tabs a[data-tab="add"]').click()
    app.get_by_role("button", name="Calibrate the camera").click()
    wait(page, "PLAY.status && PLAY.status.camera.calibrated", timeout=180_000)
    at_rest(page)
    assert page.evaluate("PLAY.bench.trays.retrieved.cards.length") == 5          # the five the camera saw come back
    tray(page, 1, "Pull out")
    page.get_by_role("button", name="Take the cards off").click()
    tray(page, 1, "Push in")
    page.get_by_role("button", name="Pick them up").click()
    wait(page, "PLAY.status.trays[1].state === 'empty' && PLAY.status.state === 'idle'", timeout=120_000)      # the machine looked at the tray
    feed_hand(page, 5, 7)                                  # onto the two the calibration left there
    app.get_by_role("button", name="Start adding").click()
    wait(page, "PLAY.status.counts.stored === 7", timeout=180_000)
    at_rest(page)
    app.locator('#tabs a[data-tab="search"]').click()
    app.locator("#q").fill(names[2])
    app.get_by_role("button", name="Add to pull list").first.click()
    app.locator('#tabs a[data-tab="retrieve"]').click()
    app.get_by_role("button", name="Start: bring out 1 card").click()
    wait(page, "PLAY.status.trays[1].state === 'ready_to_empty' && !PLAY.status.job", timeout=180_000)
    assert page.evaluate("PLAY.bench.trays.retrieved.cards.map(c => PLAY_CARDS.cards.find(x => x.id === c).name)") == [names[2]]
    tray(page, 1, "Pull out")
    page.get_by_role("button", name="Take the cards off").click()
    tray(page, 1, "Push in")
    wait(page, "PLAY.status.counts.checked_out === 1", timeout=120_000)
    assert page.evaluate("[PLAY.status.counts.stored, PLAY.bench.in_machine]") == [6, 6]      # the catalog and the machine agree


def test_a_whole_session_by_the_pages_own_buttons(play):
    page, app, errors = play()
    assert page.evaluate("PLAY.ready.jspi") is True          # Chromium can pause Python in mid-move: requests are answered there
    run_session(page, app)
    # Starlette's road for an address nobody serves loads more of its libraries than a job does: all of them must be in machine.zip
    assert page.evaluate("cardCatalogBridge('/api/v1/nothing').then(async r => [r.status, (await r.json()).error])") == [404, "not_found"]
    page.evaluate("loop(performance.now() + 1e6)")           # one picture of the end: the walk-through's code draws a live frame
    assert errors == []


def test_the_same_where_python_cannot_be_paused(play):
    """A browser without JSPI: the time a turn took is waited for after it. Slower to hear of a press, the same machine."""
    page, app, errors = play("&start=new&jspi=0")
    assert page.evaluate("PLAY.ready.jspi") is False
    run_session(page, app)
    assert errors == []


def test_a_filled_machine_is_chosen_and_works(play):
    """T-0437: the page asks which machine to switch on. A filled one starts with its catalog, its calibration and its cards where they
    lie, brings a card out by the app's own buttons, and reads a pocket again: cards this visitor never held, whose pictures the
    camera's call fetches itself."""
    page, app, errors = play("", choose="small")
    assert page.evaluate("PLAY.start") == "small" and page.locator("#choice").count() == 0
    at_rest(page)
    assert page.evaluate("[PLAY.status.counts.stored, PLAY.bench.in_machine, PLAY.status.camera.calibrated]") == [60, 60, True]
    name = page.locator("#binder .cardrow span").first.text_content()
    app.locator('#tabs a[data-tab="search"]').click()
    app.locator("#q").fill(name)
    app.get_by_role("button", name="Add to pull list").first.click()
    app.locator('#tabs a[data-tab="retrieve"]').click()
    app.get_by_role("button", name="Start: bring out 1 card").click()
    wait(page, "PLAY.status.trays[1].state === 'ready_to_empty' && !PLAY.status.job", timeout=180_000)
    assert page.evaluate("PLAY.bench.trays.retrieved.cards.map(c => PLAY_CARDS.cards.find(x => x.id === c).name)") == [name]
    tray(page, 1, "Pull out")
    page.get_by_role("button", name="Take the cards off").click()
    tray(page, 1, "Push in")
    wait(page, "PLAY.status.counts.checked_out === 1", timeout=120_000)
    at_rest(page)
    post = """([path, body]) => cardCatalogBridge('/api/v1' + path, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)})
              .then(r => r.status)"""
    assert page.evaluate(post, ["/pockets/5/suspect", {}]) == 200
    item = page.evaluate("cardCatalogBridge('/api/v1/attention').then(r => r.json()).then(a => a.items.find(i => i.kind === 'suspect_pocket').id)")
    assert page.evaluate(post, [f"/attention/{item}", {"choice": "reverify"}]) in (201, 202)
    wait(page, "PLAY.status.pockets.suspect === 0 && !PLAY.status.job && PLAY.status.state === 'idle'", timeout=300_000)
    assert page.evaluate("[PLAY.status.counts.stored, PLAY.bench.in_machine, PLAY.status.counts.attention]") == [59, 59, 0]
    assert errors == []


KEPT = """() => new Promise((done, no) => { const r = indexedDB.open('card-catalog-playground'); r.onerror = () => no(r.error);
    r.onsuccess = () => { const g = r.result.transaction('machine').objectStore('machine').get('standing');
                          g.onsuccess = () => { r.result.close(); done(g.result ? JSON.parse(g.result) : null); }; g.onerror = () => no(g.error); }; })"""


def kept(page, what, timeout=60_000):
    """Wait until what the browser's storage holds makes `what` true of `k`; returns it."""
    end = time.monotonic() + timeout / 1000
    while time.monotonic() < end:
        k = page.evaluate(KEPT)
        if k and what(k):
            return k
        page.wait_for_timeout(50)
    raise AssertionError(f"never kept so: {json.dumps(k)[:1500]}")


def again(page):
    """The page closed and opened again, at the address it has by now."""
    page.reload()
    wait(page, "window.PLAY && (PLAY.ready || PLAY.dead)", timeout=LOAD_MS)
    assert page.evaluate("PLAY.dead") is None


def test_the_machine_is_kept_over_a_reload_and_start_over_gives_a_new_one(play):
    """T-0439. At rest: the same counts in the app, the same piles in the picture, the tray left out still out. Closed with a card in the
    air: the service comes back as after a power cut, and no card is gone. A second tab leaves the first one's machine alone."""
    page, app, errors = play("&start=small")
    page.on("dialog", lambda d: d.accept())
    wait(page, "PLAY.keeping && PLAY.keeping.on")
    assert "start=" not in page.url                              # or the reload would fill a machine anew
    at_rest(page)
    tray(page, 0, "Pull out")
    for i in range(2):
        page.locator("#binder .cardrow").nth(i).click()
    page.get_by_role("button", name="Set your 2 on it").click()
    wait(page, "PLAY.bench.trays.feed.cards.length === 2")
    kept(page, lambda k: len(k["piles"].get(str(page.evaluate("PLAY.bench.trays.feed.pocket_id")), [])) == 2)
    look = "JSON.stringify([PLAY.status.counts, PLAY.bench.trays, F[F.length - 1].stacks, PLAY.status.camera.calibrated])"
    before = page.evaluate(look)
    again(page)
    assert page.evaluate("PLAY.start") == "mine" and page.locator("#choice").count() == 0
    at_rest(page)
    wait(page, f"{look} === {json.dumps(before)}")
    assert app.locator("body").inner_text().count("60")          # the app says so too

    other = page.context.new_page()
    other.goto(page.url)
    wait(other, "window.PLAY && PLAY.keeping", timeout=LOAD_MS)
    assert not other.evaluate("PLAY.keeping.on") and "another tab" in other.locator("#kept").inner_text()
    other.close()

    page.get_by_role("button", name="Take the cards off").click()
    wait(page, "PLAY.bench.trays.feed.cards.length === 0")
    tray(page, 0, "Push in")
    page.locator("#liveSpeed").select_option("1")                # slow enough to be closed in the middle of the carry
    deep = page.evaluate("Object.values(F[F.length - 1].stacks).find(s => s.length === 1 || s.length === 2).slice(-1)[0]")
    assert page.evaluate("""id => cardCatalogBridge('/api/v1/jobs', {method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({kind: 'retrieve', wanted: [{scryfall_id: id, count: 1}]})}).then(r => r.status)""", deep) == 201
    kept(page, lambda k: len(k["held"]) == 1)
    again(page)
    assert page.evaluate("PLAY.start") == "mine"
    wait(page, "PLAY.status && PLAY.status.state !== 'starting'")
    after = kept(page, lambda k: not k["held"])
    assert sum(len(c) for part in ("piles", "lodged") for c in after[part].values()) + len(after["lost"]) == 60
    assert page.evaluate("cardCatalogBridge('/api/v1/attention').then(r => r.json()).then(a => a.items.length)") > 0      # it asks for the card
    assert after["lost"] or after["lodged"]

    page.locator("#kept").get_by_role("button", name="Start over").click()
    page.wait_for_url("**start=new**")
    wait(page, "window.PLAY && PLAY.keeping && PLAY.keeping.on && PLAY.status", timeout=LOAD_MS)
    assert page.evaluate("[PLAY.start, PLAY.status.counts.stored, PLAY.bench.in_machine, PLAY.status.camera.calibrated]") == ["new", 0, 0, False]
    assert "start=" not in page.url and kept(page, lambda k: True)["piles"] == {}
    assert errors == []


def test_a_column_goes_on_the_plug_is_pulled_and_the_rates_are_named(play):
    """T-0440, by the page's own buttons and the app's. The starter grows by the app's "Add a column" and six presses; the picture draws the
    steps and then the whole wall; the plug is pulled while the machine checks the new column, and after a reload the wall is still three
    columns wide. The rates offered are named with their evidence, and the one chosen is kept."""
    page, app, errors = play("", choose="starter")
    wait(page, "PLAY.keeping && PLAY.keeping.on")
    at_rest(page)
    drawn = "(() => { loop(performance.now() + 1e6); return insts.filter(m => ARRIVES.has(m.userData.inst.id) && m.visible).length; })()"
    assert page.evaluate("[PLAY.start, PLAY.bench.columns, F[F.length - 1].grow]") == ["starter", 2, 0] and page.evaluate(drawn) == 0
    app.locator('#tabs a[data-tab="more"]').click()
    app.locator('a[href="#columns"]').click()
    app.get_by_role("button", name="Add a column").click()
    app.get_by_role("button", name="Start: park the retriever").click()
    wait(page, "PLAY.status.job && PLAY.status.job.kind === 'add_column' && PLAY.status.state === 'waiting_for_person'")
    for n in range(6):
        assert page.locator("#columnStep").inner_text() == page.evaluate(f"GROW[{n}].title")
        if n == 5:
            page.locator("#liveSpeed").select_option("16")       # slow enough to be cut in the middle of checking the column
        page.locator("#columnStep").click()
        wait(page, f"PLAY.bench.column_step === {(n + 1) % 6}")
        if n == 2:
            wait(page, "F[F.length - 1].grow === 3")
            assert page.evaluate(f"{drawn} > 0 && {drawn} < ARRIVES.size")      # part of the column stands there, not all of it
            page.wait_for_timeout(1200)                          # hands are slower than the service's watch
    wait(page, "PLAY.bench.columns === 3 && F[F.length - 1].grow == null", timeout=60_000)
    assert page.evaluate(f"{drawn} === ARRIVES.size") and page.locator("#columnStep").count() == 0

    page.get_by_text("More you can do").click()
    wait(page, "PLAY.status && PLAY.status.job && F[F.length - 1].op === 'cal_touch'", timeout=60_000)
    page.get_by_role("button", name="Pull the plug, and put it back").click()
    wait(page, "PLAY.status === null || PLAY.status.state === 'starting'")
    page.locator("#liveSpeed").select_option("max")
    ready = "PLAY.status && !PLAY.status.job && PLAY.status.state === 'idle' && PLAY.status.wall.column_states.map(c => c.state).join() === 'ready,ready,ready'"
    wait(page, ready, timeout=120_000)

    rates = page.locator("#rates")
    assert "%" not in rates.inner_text()                         # nothing goes wrong by itself until somebody says so
    rates.locator("select").select_option("bench")
    wait(page, "PLAY.bench.rates === 'bench'")
    said = rates.inner_text()                                    # the box is still open after it was redrawn
    assert "5 % of picks come up empty" in said and "0.05 % of placings" in said and said.count("[assumed") == 3 and "thresholds.md" in said
    kept(page, lambda k: k["columns"] == 3 and k["rates"] == "bench")
    again(page)
    wait(page, ready, timeout=120_000)
    assert page.evaluate("[PLAY.start, PLAY.bench.columns, PLAY.bench.rates, PLAY.bench.may_grow]") == ["mine", 3, "bench", False]
    assert page.evaluate(f"{drawn} === ARRIVES.size") and errors == []


def test_a_column_comes_off_and_a_calibration_has_the_apps_name(play):
    """T-0501, by the page's own buttons and the app's, on a filled machine three columns wide. The app's "Empty a column" moves the cards;
    only then does the page offer the end cap, and six presses take the column away in the picture too. The app is told it is not coming
    back; after a reload the wall is two columns wide with every card in it, and the page says that those two stay. The tower's screen
    calls each calibration what the app's Home calls it."""
    page, app, errors = play("", choose="small")
    wait(page, "PLAY.keeping && PLAY.keeping.on")
    at_rest(page)
    drawn = "(() => { loop(performance.now() + 1e6); return insts.filter(m => ARRIVES.has(m.userData.inst.id) && m.visible).length; })()"
    assert page.evaluate("PLAY.bench.columns") == 3 and page.evaluate(f"{drawn} === ARRIVES.size") and page.locator("#columnStep").count() == 0
    post = """body => cardCatalogBridge('/api/v1/jobs', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)}).then(r => r.status)"""
    page.locator("#liveSpeed").select_option("16")               # slow enough to be read while it runs
    assert page.evaluate(post, {"kind": "calibrate", "what": "full"}) == 201
    wait(page, "PLAY.status && PLAY.status.job && screenState(F[F.length - 1]).job === 'Calibrating the wall'")
    app.get_by_text("Calibrating the wall").first.wait_for()
    page.locator("#liveSpeed").select_option("max")
    wait(page, "!PLAY.status.job && PLAY.status.state === 'idle'", timeout=180_000)

    app.locator('#tabs a[data-tab="more"]').click()
    app.locator('a[href="#columns"]').click()
    app.get_by_role("button", name="Empty a column").click()
    app.get_by_role("button", name="Column 3 ·").click()
    app.get_by_role("button", name="Start: empty column 3").click()
    wait(page, "PLAY.status.job && PLAY.status.job.kind === 'empty_column' && PLAY.status.state === 'waiting_for_person'", timeout=180_000)
    app.get_by_text("Column 3 can come off").first.wait_for()
    titles = ["End cap off", "Lid and back cover off", "Top rail and frame off", "Two bins out", "Base pulled off", "End cap back on"]
    page.locator("#columnStep").wait_for()
    for n, title in enumerate(titles):
        assert page.locator("#columnStep").inner_text() == title
        page.locator("#columnStep").click()
        wait(page, f"PLAY.bench.column_step === {(n + 1) % 6}")
        if n == 2:
            wait(page, "F[F.length - 1].grow === 4 && F[F.length - 1].back")
            before = page.evaluate("(() => { go(1, true); loop(t0); return instById.frame2.visible; })()")
            assert before and not page.evaluate(f"(() => {{ {drawn}; return instById.frame2.visible; }})()")      # it is there, and then away
            assert page.evaluate("instById.bin21.visible && instById.base2.visible")
            page.wait_for_timeout(1200)                          # hands are slower than the service's watch
    wait(page, "PLAY.bench.columns === 2 && F[F.length - 1].grow === 0", timeout=60_000)
    assert page.evaluate(drawn) == 0
    app.get_by_role("button", name="It is not coming back").first.click(timeout=60_000)
    rest = "PLAY.status && !PLAY.status.job && PLAY.status.state === 'idle' && PLAY.status.wall.columns === 2 && PLAY.status.counts.attention === 0"
    wait(page, rest, timeout=120_000)
    assert page.evaluate("[PLAY.status.counts.stored, PLAY.bench.in_machine]") == [60, 60]
    kept(page, lambda k: k["columns"] == 2 and k["column_step"] == 0)
    again(page)
    wait(page, rest, timeout=120_000)
    assert page.evaluate("[PLAY.start, PLAY.bench.columns, PLAY.bench.may_grow, PLAY.status.counts.stored, PLAY.bench.in_machine]") == ["mine", 2, True, 60, 60]
    said = page.locator("#column").inner_text()
    assert page.evaluate(drawn) == 0 and "do not come off" in said and page.locator("#columnStep").inner_text() == "End cap off" and errors == []


@pytest.mark.parametrize("broken, says", [
    ("Object.defineProperty(self, 'indexedDB', {value: undefined});", "no storage"),
    ("const put = IDBObjectStore.prototype.put; IDBObjectStore.prototype.put = function (v, k) { const r = put.call(this, v, k); if (k === 'folder') this.transaction.abort(); return r; };",
     "refused the space")], ids=["refused", "full"])
def test_without_storage_the_page_works_and_says_so(play, broken, says):
    """T-0439: storage that is refused, and storage that is full."""
    def worker(route):
        route.fulfill(content_type="text/javascript", body=broken + (DIST / "play" / "worker.mjs").read_text())
    page, app, errors = play("&start=small", before=lambda context: context.route("**/worker.mjs*", worker))
    wait(page, "PLAY.keeping")
    assert not page.evaluate("PLAY.keeping.on") and says in page.locator("#kept").inner_text()
    assert "start=small" in page.url                             # a reload fills the same machine again
    at_rest(page)
    tray(page, 0, "Pull out")
    tray(page, 0, "Push in")
    assert page.evaluate("[PLAY.dead, PLAY.status.counts.stored]") == [None, 60] and errors == []


def paste(page, text):
    if not page.locator("#deckText").is_visible():
        page.locator("#paste summary").click()
    page.locator("#deckText").fill(text)
    page.get_by_role("button", name="Take these cards").click()


def test_a_pasted_decklist_is_fed_and_a_card_is_confirmed_on_review(play):
    """T-0438. A whole deck pasted puts its 100 cards in the hand; a line that names no card here is listed and stays in the box; a
    line with a set and number is that printing. Such a one, of a name printed twice with the same art (`PLAY2`), is then filed by
    name, and the app's Review confirms it (the steps of `software/app/test_app_in_browser.py`, T-0441, in the playground)."""
    page, app, errors = play()
    deck = (DIST.parents[1] / "software" / "planner_sim" / "decks" / "draconic_dissent.txt").read_text(encoding="utf-8")
    paste(page, deck)
    wait(page, "PLAY.hand.length > 0")
    assert page.evaluate("PLAY.hand.length") == 100 and page.locator("#deckRead .unread").count() == 0
    assert page.locator("#deckText").input_value() == ""
    # the printings are the binder's own: what the deck's button gives
    assert page.evaluate("JSON.stringify(PLAY.hand.slice().sort()) === JSON.stringify(PLAY_CARDS.decks.find(d => d.key === 'draconic_dissent')"
                         ".cards.flatMap(([n, id]) => Array(n).fill(id)).sort())")
    page.get_by_role("button", name="Put them back").click()

    twice = page.evaluate("PLAY_CARDS.cards.find(c => c.set === 'play2')")
    others = page.evaluate("PLAY_CARDS.cards.filter(c => c.set === 'play' && !PLAY_CARDS.cards.some(d => d.set === 'play2' && d.name === c.name)).slice(0, 5)")
    line = f"1 {twice['name']} ({twice['set'].upper()}) {twice['number']}"
    paste(page, "\n".join(["1 Nobody's Lost Card", line] + [f"1 {c['name']}" for c in others]))
    wait(page, "PLAY.hand.length > 0")
    assert page.evaluate("PLAY.hand.slice()") == [twice["id"]] + [c["id"] for c in others]
    told = page.locator("#deckRead .unread li").all_text_contents()
    assert len(told) == 1 and told[0].startswith("Line 1: 1 Nobody's Lost Card")
    assert page.locator("#deckText").input_value() == "1 Nobody's Lost Card"

    # calibrate on the five on top of the hand, then file all six
    feed_hand(page, 6, 6)
    app.locator('#tabs a[data-tab="add"]').click()
    app.get_by_role("button", name="Calibrate the camera").click()
    wait(page, "PLAY.status && PLAY.status.camera.calibrated", timeout=180_000)
    at_rest(page)
    tray(page, 1, "Pull out")
    page.get_by_role("button", name="Take the cards off").click()
    tray(page, 1, "Push in")
    page.get_by_role("button", name="Pick them up").click()
    wait(page, "PLAY.status.trays[1].state === 'empty' && PLAY.status.state === 'idle'", timeout=120_000)
    feed_hand(page, 5, 6)
    app.get_by_role("button", name="Start adding").click()
    wait(page, "PLAY.status.counts.stored === 6", timeout=180_000)
    at_rest(page)
    assert page.evaluate("PLAY.status.counts.review") == 1

    app.locator('#tabs a[data-tab="home"]').click()
    app.get_by_text("Waiting for review").click()
    app.get_by_text("1 card to review").wait_for()
    assert app.get_by_role("button", name="Nothing ticked yet").is_disabled()
    row = app.locator(".card").first
    assert twice["name"] in row.text_content()
    row.get_by_role("button", name=f"{twice['set'].upper()} · {twice['number']}").click()
    app.get_by_role("button", name="Confirm 1 card").click()
    wait(page, "PLAY.status.counts.review === 0")
    found = page.evaluate("q => cardCatalogBridge('/api/v1/cards?q=' + encodeURIComponent(q)).then(r => r.json())", twice["name"])
    assert twice["number"] in str(found) and page.evaluate("PLAY.status.counts.stored") == 6
    assert errors == []


def test_a_hand_larger_than_the_tray_goes_down_in_parts(play):
    """T-0438. A list with a sideboard is more than a tray takes: what fits is set down, and the rest stays in the hand."""
    page, app, errors = play()
    name = page.locator("#binder .cardrow span").first.text_content()
    paste(page, f"103 {name}")
    wait(page, "PLAY.hand.length === 103")
    tray(page, 0, "Pull out")
    room = page.evaluate("PLAY.bench.trays.feed.capacity")
    assert room < 103
    page.get_by_role("button", name=f"Set {room} of your 103 on it").click()
    wait(page, f"PLAY.bench.trays.feed.cards.length === {room} && PLAY.hand.length === {103 - room}")
    page.get_by_role("button", name=f"Set your {103 - room} on it").click()
    page.get_by_text(f"A tray takes {room} cards.").wait_for()          # full: the machine's own answer, and the hand keeps them
    assert page.evaluate("PLAY.hand.length") == 103 - room
    assert errors == []


def test_the_published_filled_machines_start(play, real_site):
    """The largest of them on the page exactly as built: `?start=` answers the question, and the service and the twin agree on it.
    Where Python cannot be paused, too."""
    page, app, errors = play("&start=2000&jspi=0", real_site)
    assert page.evaluate("PLAY_MACHINES.map(m => m.key)") == ["800", "2000"] and page.evaluate("PLAY.start") == "2000"
    at_rest(page)
    assert page.evaluate("[PLAY.status.counts.stored, PLAY.bench.in_machine, PLAY.status.camera.calibrated]") == [2000, 2000, True]
    page.evaluate("loop(performance.now() + 1e6)")           # its piles are drawn by the walk-through's code
    assert [e for e in errors if e.startswith("uncaught")] == []      # a thumbnail Scryfall did not send is not this page's error


def test_the_walk_through_links_here_and_back(open_page, site):
    o = open_page(DIST / "index.html")
    assert o.page.locator(".modes a.on").text_content() == "Walk-through" and o.page.locator('.modes a[href="play/"]').count() == 1
    html = (DIST / "play" / "index.html").read_text()
    assert '<a href="../">Walk-through</a><a class="on" href="./"' in html and "play.js" in html
    assert o.errors == []


def test_real_cards_their_pictures_come_from_scryfall_and_the_camera_reads_them(play, real_site):
    """T-0436, on the page as published, where it was built with real printings and this browser can reach Scryfall (CI; no agent
    session). Six cards picked: their pictures are fetched from Scryfall's file host by the worker, cross-origin, and the camera
    is calibrated on them and files them, so their pixels were read. Nothing is asked of the page's own host for a picture."""
    page, app, errors = play("&start=new", real_site)
    if page.evaluate("PLAY_CARDS.source") != "scryfall":
        need(os.environ.get("PLAY_REAL_REQUIRED") != "1", "PLAY_REAL_REQUIRED=1 and the page was built with stand-in cards")
        pytest.skip("the page was built with stand-in cards: " + page.evaluate("PLAY_CARDS.why"))
    first = page.evaluate("(c => PLAY_CARDS.pictures.normal.replace('{id}', c.id).replace('{a}', c.id[0]).replace('{b}', c.id[1]))(PLAY_CARDS.cards[0])")
    assert first.startswith("https://cards.scryfall.io/normal/front/")
    if not page.evaluate("url => fetch(url).then(r => r.ok, () => false)", first):
        need(os.environ.get("PLAY_SCRYFALL_REQUIRED") != "1", "PLAY_SCRYFALL_REQUIRED=1 and Scryfall's file host did not answer")
        pytest.skip("Scryfall's file host cannot be reached from this browser")
    assert "CLB" in page.locator("#binder .cardrow i").first.text_content() or "SCD" in page.locator("#binder .cardrow i").first.text_content()
    assert "unofficial Fan Content permitted under the Fan Content Policy" in page.locator("p.note.legal").text_content()
    for i in range(6):
        page.locator("#binder .cardrow").nth(i).click()
    picked = page.evaluate("PLAY.hand.slice()")
    feed_hand(page, 6, 6)
    app.locator('#tabs a[data-tab="add"]').click()
    app.get_by_role("button", name="Calibrate the camera").click()
    wait(page, "PLAY.status && PLAY.status.camera.calibrated", timeout=180_000)
    at_rest(page)
    assert page.evaluate("PLAY.bench.trays.retrieved.cards.length") == 5
    tray(page, 1, "Pull out")
    page.get_by_role("button", name="Take the cards off").click()
    tray(page, 1, "Push in")
    page.get_by_role("button", name="Pick them up").click()
    wait(page, "PLAY.status.trays[1].state === 'empty' && PLAY.status.state === 'idle'", timeout=120_000)
    feed_hand(page, 5, 6)
    app.get_by_role("button", name="Start adding").click()
    wait(page, "PLAY.status.counts.stored >= 5", timeout=180_000)      # real pictures under a simulated camera: one of six may be refused
    at_rest(page)
    counts = page.evaluate("PLAY.status.counts")
    print(f"T-0436 real cards in the browser: {counts}")
    fetched = [u for u in page.requests if u.startswith("https://cards.scryfall.io/normal/")]
    assert not [u for u in page.requests if "/play/cards/" in u]       # no picture of a real card is served beside the page
    assert not fetched or {u.split("/")[-1].split(".")[0] for u in fetched} >= set(picked)      # where the browser reports a worker's requests at all
    assert [e for e in errors if e.startswith("uncaught")] == []
