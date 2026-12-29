"""The playground's machine (demo/play/vm.py) without a browser: the service on the twin, on one thread, as the page runs it.

Skipped without the service's and the camera's libraries (`pip install -r demo/play/requirements.txt`), unless PLAY_REQUIRED=1 (CI).
"""
import json
import os
import sys
import zipfile
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PLAY = ROOT / "demo" / "play"
sys.path.insert(0, str(PLAY))

import playground as play_build  # noqa: E402

if play_build.missing():
    if os.environ.get("PLAY_REQUIRED") == "1":
        raise RuntimeError(f"the playground's tests need {play_build.missing()}")
    pytest.skip(f"the playground needs {play_build.missing()}", allow_module_level=True)

import bundle  # noqa: E402
import filled as play_filled  # noqa: E402
import cards as play_cards  # noqa: E402
import vm as V  # noqa: E402

sys.path.insert(0, str(ROOT / "demo"))
import build as demo_build  # noqa: E402


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("play")
    return out, play_cards.build(out, "stand-in")       # drawn cards: these tests need no network and no picture of a real card


def finish(request):
    """A request's answer without an event loop: on one thread nothing in it waits for anything, so it runs straight through.
    (`asyncio.run` cannot be used here: the browser tests of this folder leave Playwright's loop running in this thread.)"""
    try:
        while True:
            assert request.send(None) is None, "the request waited for something: there is nothing here it could wait for"
    except StopIteration as done:
        return done.value


class Session:
    def __init__(self, folder, cards, picture=None, saved=None, standing=None, columns=None):
        self.frames, self.paced = [], []
        self.vm = V.VM(folder, cards, emit=self.frames.append, pace=self.paced.append, picture=picture, columns=columns)
        if saved:
            self.vm.restore(saved, standing)
        self.vm.boot()

    def agrees(self):
        """The service's count of every pocket is the number of cards the twin has lying in it (its sum in `/status` too)."""
        lying = {p.pocket_id: len(p.stack) for p in self.vm.twin.pockets.values()}
        assert {r["pocket_id"]: r["count"] for r in self.ask("GET", "/pockets")[1]["items"]} == lying
        status, wall = self.ask("GET", "/status")[1], self.vm.twin.pockets.values()
        assert {c["column"]: c["cards"] for c in status["wall"]["column_states"]} == {
            n: sum(len(p.stack) for p in wall if p.column == n and p.role == "storage") for n in range(self.vm.twin.wall.columns)}
        assert status["counts"]["stored"] == self.vm.bench()["in_machine"]
        return status

    def ask(self, method, path, body=None):
        status, _, answer = finish(self.vm.http(method, "/api/v1" + path, json.dumps(body).encode() if body is not None else b"",
                                                "application/json" if body is not None else None))
        return status, json.loads(answer) if answer else None

    def settle(self, quiet=6):
        """Turn the loop until nothing has moved for `quiet` turns in a row: a job's cycles, then what the watch does after them."""
        still = 0
        for _ in range(5000):
            before = self.vm.twin.clock_s
            more = self.vm.turn()
            still = 0 if more or self.vm.twin.clock_s != before or self.ask("GET", "/status")[1]["state"] == "running" else still + 1
            if still >= quiet:
                return self.ask("GET", "/status")[1]
        raise AssertionError("the machine never came to rest")

    def settle_waiting(self):
        """Turn the loop until the machine's clock has stopped, with a job still open: it waits for somebody."""
        still = 0
        while still < 6:
            before = self.vm.twin.clock_s
            self.vm.turn()
            still = still + 1 if self.vm.twin.clock_s == before else 0
        return self.ask("GET", "/status")[1]

    def feed(self, cards):
        for act, how in (("pull", {}), ("put", {"cards": cards}), ("push", {})):
            self.vm.person(act, tray="feed", **how)
            self.vm.turn()                                             # hands are slower than the service's watch (0.5 s on the Pi)

    def empty(self, tray):
        for act in ("pull", "take", "push"):
            self.vm.person(act, tray=tray)
            self.vm.turn()

    def job(self, body):
        status, answer = self.ask("POST", "/jobs", body)
        assert status == 201, answer
        return self.settle()


@pytest.fixture
def session(built, tmp_path):
    return Session(tmp_path / "data", built[0])


def test_cards_are_the_decklists_and_every_one_is_drawn(built):
    out, doc = built
    names = {c["name"] for c in doc["cards"]}
    assert len(names) == 216 and len(doc["cards"]) == 216 + play_cards.REPRINTS
    assert [c["set"] for c in doc["cards"]] == [play_cards.SET] * 216 + [play_cards.SET_2] * play_cards.REPRINTS
    for deck in doc["decks"]:
        assert sum(n for n, _ in deck["cards"]) == 100                           # the three lists are 100 cards each
    assert {p.stem for p in (out / "cards").glob("*.jpg")} == {c["id"] for c in doc["cards"]}
    assert doc["source"] == "stand-in" and doc["why"]
    for code in (play_cards.SET, play_cards.SET_2):                              # no card can be taken for a real printing
        assert code not in ("m19", "clb", "cmr", "scd") and code.startswith("play")


def calibrated(s, ids):
    """Feed `ids` (five or more), calibrate the camera on them, and hand them back: they are on the feed tray again."""
    s.feed(ids)
    assert s.job({"kind": "calibrate", "what": "camera"})["camera"]["calibrated"]
    s.empty("retrieved")
    s.settle()
    table = list(s.vm.bench()["table"])
    s.vm.person("clear_table")
    s.feed(table)


def test_a_reprint_the_camera_cannot_tell_apart_is_filed_by_name_and_listed_in_review(session, built):
    """T-0436. Two printings of one name with the same art: the hash names the card, nothing read here says which printing
    (the twin's camera reads no collector line), so the card is filed `name_only` with both as candidates and Review lists it.
    A card with one printing, in the same job, is read exactly."""
    s, cards = session, built[1]["cards"]
    twice = cards[216]                                                            # the first second printing, set PLAY2
    first = next(c for c in cards[:216] if c["name"] == twice["name"])
    assert first["id"] != twice["id"] and (first["set"], twice["set"]) == (play_cards.SET, play_cards.SET_2)
    calibrated(s, [c["id"] for c in cards[:5]])
    s.feed([twice["id"]])
    st = s.job({"kind": "intake"})
    assert (st["counts"]["stored"], st["counts"]["review"]) == (6, 1)
    status, review = s.ask("GET", "/review")
    assert status == 200, review
    listed = json.dumps(review)
    assert twice["name"] in listed and first["id"] in listed and twice["id"] in listed, review
    assert sum(listed.count(c["id"]) for c in cards[:5]) == 0                      # the five with one printing each are not in it
    rows = s.ask("GET", "/cards?q=" + twice["name"].split()[0])[1]["rows"]
    assert any(r["name"] == twice["name"] for r in rows)                           # filed and found under its name all the same


def test_a_pasted_decklist_is_read_against_the_binder(session, built):
    """T-0438. The service's own reader, with the binder's printings as more names: a set and number picks one, any other line leaves
    the printing to the page. What gives no card is listed with its line, and the other lines still count."""
    cards = built[1]["cards"]
    twice, plain = cards[216], cards[0]
    r = session.vm.decklist("\ufeff// my deck\nCommander\n1 " + twice["name"] + "\n\nDeck\n"
                            f"2x {twice['name'].upper()} ({twice['set'].upper()}) {twice['number']} *F*\n"
                            f"3 {twice['name']} (XYZ) 7\n"                       # no such printing here: the name still counts
                            "4 No Such Card (CLB) 1\n"
                            f"0 {plain['name']}\n{plain['name']}\nMaybeboard\n9 {plain['name']}\n")
    assert r["cards"] == [[4, twice["name"], None], [2, twice["name"], twice["id"]], [1, plain["name"], None]]
    assert [(u["line"], u["text"], u["why"]) for u in r["unread"]] == [
        (8, "4 No Such Card (CLB) 1", V.NOT_HERE), (9, f"0 {plain['name']}", "The number of copies must be from 1 to 9999.")]
    many = session.vm.decklist("\n".join(["Nobody's Card"] * 250 + [plain["name"]]))      # more than the reader names in one answer
    assert (len(many["unread"]), many["unread"][-1]["line"], many["cards"]) == (250, 250, [[1, plain["name"], None]])
    for path in sorted(play_cards.DECKS.glob("*.txt")):
        whole = session.vm.decklist(path.read_text(encoding="utf-8"))
        assert (sum(n for n, _, _ in whole["cards"]), whole["unread"]) == (100, []), path.name
    for text in (f"5000 {plain['name']}", "x" * (V.LIST_MAX_CHARS + 1)):
        with pytest.raises(V.Refused):
            session.vm.decklist(text)


def test_a_double_faced_card_goes_by_its_whole_name_and_its_fronts(session, built, monkeypatch):
    """T-0438. The binder keeps a deck's spelling; the card data's is `Front // Back`, and an export may carry either."""
    c, other = built[1]["cards"][0], built[1]["cards"][1]
    real = session.vm.machine.station.printing
    monkeypatch.setattr(session.vm.machine.station, "printing",
                        lambda i: ("Night Front // Day Back", c["set"], c["number"]) if i == c["id"] else real(i))
    at = f"({c['set']}) {c['number']}"
    r = session.vm.decklist(f"1 Night Front // Day Back\n1 Night Front/Day Back {at}\n1 Night Front\n1 Night Front {at}\n1 {c['name']}\n1 {other['name']}")
    assert not r["unread"] and sum(n for n, name, _ in r["cards"] if name == c["name"]) == 5
    assert sum(n for n, _, i in r["cards"] if i == c["id"]) == 2


def real_cards(tmp_path_factory):
    out = tmp_path_factory.mktemp("real")
    try:
        return out, play_cards.build(out, "scryfall")
    except OSError as err:
        if os.environ.get("PLAY_REAL_REQUIRED") == "1":
            raise
        pytest.skip(f"no network to the published index: {err}")


def test_real_printings_come_from_the_published_index_and_no_picture_is_stored(tmp_path_factory):
    """T-0436. The binder's cards are rows of the release index (set and collector number as Scryfall has them), the service's
    index holds exactly those printings with the release's own hashes, and nothing but the two index files and `cards.json` is
    written: no picture."""
    out, doc = real_cards(tmp_path_factory)
    sys.path.insert(0, str(ROOT / "software" / "recognition"))
    import numpy as np
    import recog
    assert sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()) == ["cards.json", "index/index.json", "index/index.npz"]
    assert doc["source"] == "scryfall" and doc["bulk_file"].startswith("default-cards-")
    assert all(v.startswith("https://cards.scryfall.io/") for v in doc["pictures"].values())
    names = {c["name"] for c in doc["cards"]}
    assert len(names) == 216 and len(doc["cards"]) > 2000                         # reprints: about fourteen printings a name
    ids = {c["id"] for c in doc["cards"]}
    assert len(ids) == len(doc["cards"])
    for deck in doc["decks"]:
        assert sum(n for n, _ in deck["cards"]) == 100 and {i for _, i in deck["cards"]} <= ids
        by_id = {c["id"]: c for c in doc["cards"]}
        assert sum(by_id[i]["set"] == deck["set"] for _, i in deck["cards"]) == len(deck["cards"])      # each deck in its own printing
    small = recog.Index.load(out / "index" / "index.npz")
    whole = recog.Index.load(play_cards.release_index())
    assert {r["id"] for r in small.records} == ids
    for i in (0, len(small.records) // 2, len(small.records) - 1):                # the hashes are the release's, not made again
        r = small.records[i]
        j = next(k for k in whole.by_name[r["name"]] if whole.records[k]["id"] == r["id"] and whole.records[k].get("face") == r.get("face"))
        assert whole.records[j] == r and np.array_equal(whole.hashes[j], small.hashes[i])
    about = json.loads((out / "index" / "index.json").read_text())
    assert about["bulk_file"] == doc["bulk_file"] and about["printings"] == len(ids)
    assert max(sum(1 for c in doc["cards"] if c["name"] == n) for n in ("Forest", "Island", "Mountain", "Plains")) < 60     # lands: the decks' sets only


def test_real_cards_are_read_from_scryfalls_pictures(tmp_path_factory, tmp_path):
    """T-0436, where Scryfall can be reached (CI; no agent session): ten real cards photographed by the twin's camera from the
    pictures a visitor's browser would load, and filed. Twelve small files are fetched, a tenth of a second apart, none kept.
    Each card must be named right; whether its printing is certain depends on its reprints, and the warning says how many were."""
    import time
    import urllib.parse
    import urllib.request
    import warnings
    out, doc = real_cards(tmp_path_factory)
    fetched = {}

    def picture(card):
        if card not in fetched:
            url = doc["pictures"]["normal"].replace("{id}", card).replace("{a}", card[0]).replace("{b}", card[1])
            time.sleep(0.1)
            ask = urllib.request.Request(url, headers={"User-Agent": "magic-slot-demo-test/0.1 (https://github.com/TylerGauntlett/magic-slot; task T-0436)"})
            with urllib.request.urlopen(ask, timeout=30) as r:
                fetched[card] = r.read()
        return fetched[card]

    deck = [i for _, i in doc["decks"][0]["cards"]]
    try:
        picture(deck[0])
    except OSError as err:
        if os.environ.get("PLAY_SCRYFALL_REQUIRED") == "1":
            raise
        pytest.skip(f"Scryfall's file host cannot be reached from here: {err}")
    s = Session(tmp_path / "data", out, picture=picture)
    by_id = {c["id"]: c for c in doc["cards"]}
    calibrated(s, deck[:5])
    s.feed(deck[5:10])
    st = s.job({"kind": "intake"})
    stored = {}
    for i in deck[:10]:
        rows = s.ask("GET", "/cards?q=" + urllib.parse.quote(by_id[i]["name"].split(",")[0].split()[0]))[1]["rows"]
        stored[by_id[i]["name"]] = any(r["name"] == by_id[i]["name"] for r in rows)
    warnings.warn(UserWarning(f"T-0436 real cards: stored {st['counts']['stored']} of 10, in Review {st['counts']['review']}, "
                              f"named right {sum(stored.values())} of 10, not found {[n for n, ok in stored.items() if not ok]}"))
    assert sum(stored.values()) >= 9 and st["counts"]["stored"] >= 9, (st["counts"], stored)


def test_the_whole_way_round(session, built):
    """Calibrate the camera, file cards, find one, bring it out, take it: through the service's own HTTP answers."""
    s, ids = session, [c["id"] for c in built[1]["cards"][:9]]
    status, refused = s.ask("POST", "/jobs", {"kind": "intake"})
    assert (status, refused["error"]) == (409, "camera_uncalibrated")
    s.feed(ids)
    st = s.job({"kind": "calibrate", "what": "camera"})
    assert st["camera"]["calibrated"] and len(s.vm.bench()["trays"]["retrieved"]["cards"]) == 5      # the five come back, unfiled
    s.empty("retrieved")
    s.settle()
    table = list(s.vm.bench()["table"])
    assert len(table) == 5
    s.vm.person("clear_table")
    s.feed(table)
    st = s.job({"kind": "intake"})
    assert st["counts"]["stored"] == 9 == s.vm.bench()["in_machine"] and st["counts"]["review"] == 0      # each read exactly, from pixels
    name = built[1]["cards"][3]["name"]
    rows = s.ask("GET", "/cards?q=" + name.split()[0])[1]["rows"]
    wanted = next(r for r in rows if r["name"] == name)
    st = s.job({"kind": "retrieve", "wanted": [{"scryfall_id": wanted["scryfall_id"], "count": 1}], "deck_name": "Test"})
    assert s.vm.bench()["trays"]["retrieved"]["cards"] == [wanted["scryfall_id"]]
    assert next(t for t in st["trays"] if t["tray"] == "retrieved")["state"] == "ready_to_empty"
    s.empty("retrieved")
    st = s.settle()
    assert (st["counts"]["stored"], st["counts"]["checked_out"]) == (8, 1)
    assert s.ask("GET", "/decks")[1]["decks"][0]["name"] == "Test"


def test_frames_are_the_walk_throughs(session, built):
    """A live frame has every key the replay's frames have, so the walk-through's code can draw it; and one more, its time."""
    s = session
    rec = demo_build.Recorder(demo_build.T.Twin(params=demo_build.P.Params(faults=demo_build.P.FaultRates()), layout=demo_build.P.ENCLOSED_LAYOUT))
    rec.frame("park", None)
    replay = set(rec.frames[0]) - {"grow", "path"}                     # a travel alone has its corners
    s.feed([c["id"] for c in built[1]["cards"][:5]])
    s.job({"kind": "calibrate", "what": "camera"})
    assert s.frames and all(replay <= set(f) for f in s.frames)
    moved = [f for f in s.frames if f["op"] in demo_build.T.COMMANDS]
    assert {f["op"] for f in s.frames} - set(demo_build.T.COMMANDS) <= {"photo", *V.PERSON_OPS.values()}      # nothing drawn that the twin or a person did not do
    assert sum(f["seconds"] for f in moved) == pytest.approx(s.vm.twin.clock_s, abs=0.01 * len(moved))        # every second of the twin's clock is some frame's
    assert sum(s.paced) == pytest.approx(s.vm.twin.clock_s, abs=1e-6)                                         # and was given to `pace`
    assert [f["i"] for f in s.frames] == list(range(len(s.frames)))
    first = play_build.first_frame(built[0])
    assert replay <= set(first) and first["stacks"] == {} and first["wall"][1] == 3


def test_a_request_in_mid_move_is_told_busy(built, tmp_path):
    """Where the browser can suspend Python, a request arrives while a command's time passes: the machine's own work is not run
    under it, and it is told what the Pi tells it after its two seconds."""
    seen = []
    s = Session(tmp_path / "data", built[0])
    s.feed([c["id"] for c in built[1]["cards"][:6]])

    def pace(seconds):
        if not seen and s.vm.jobs.job_id:
            seen.append(s.ask("POST", "/jobs", {"kind": "calibrate", "what": "camera"}))      # a second start, in the middle of the first
            seen.append(s.ask("GET", "/status")[1]["state"])
    s.vm.pace = pace
    s.job({"kind": "calibrate", "what": "camera"})
    assert seen[0][0] == 409 and seen[0][1]["error"] == "busy" and seen[1] == "running"
    assert s.ask("GET", "/jobs?limit=10")[1]["jobs"][0]["state"] == "finished" and len(s.ask("GET", "/jobs?limit=10")[1]["jobs"]) == 1


def test_hands_can_only_do_what_hands_can(session, built):
    s, ids = session, [c["id"] for c in built[1]["cards"][:3]]
    with pytest.raises(V.Refused):
        s.vm.person("put", tray="feed", cards=ids)                    # the tray is shut
    with pytest.raises(V.Refused):
        s.vm.person("clear_jam", pocket=2)                            # the lid is on
    s.vm.person("pull", tray="feed")
    with pytest.raises(V.Refused):
        s.vm.person("put", tray="feed", cards=ids * 40)               # more than a tray takes
    s.vm.turn()
    assert s.ask("GET", "/status")[1]["state"] == "tray_open"         # the service learnt it from its switch, not from us
    assert s.ask("POST", "/jobs", {"kind": "calibrate", "what": "camera"})[1]["error"] == "tray_open"


def test_stop_now_and_a_jam_end_where_the_app_can_answer(session, built):
    s, ids = session, [c["id"] for c in built[1]["cards"][:12]]
    s.feed(ids[:5])
    s.job({"kind": "calibrate", "what": "camera"})
    s.empty("retrieved")
    s.settle()
    s.feed(ids[5:])
    s.vm.person("next", fault="jam")
    st = s.job({"kind": "intake"})
    assert st["state"] == "waiting_for_person" and s.vm.bench()["jams"]
    item = s.ask("GET", "/attention")[1]["items"][0]
    assert item["kind"] == "jam" and item["choices"] == ["pushed_in", "taken_out"]
    s.vm.person("open_cover")
    s.vm.turn()
    s.vm.person("clear_jam", pocket=int(next(iter(s.vm.bench()["jams"]))))
    s.vm.person("close_cover")
    s.vm.turn()
    assert s.ask("POST", f"/attention/{item['id']}", {"choice": "pushed_in"})[0] == 202
    st = s.settle()
    assert st["state"] == "idle" and st["counts"]["stored"] == s.vm.bench()["in_machine"] == 7 and not s.vm.bench()["jams"]
    assert s.ask("POST", "/stop")[0] == 202
    st = s.settle()
    assert (st["state"], st["fault_cause"]) == ("fault", "stopped")
    fault = next(i for i in s.ask("GET", "/attention")[1]["items"] if i["kind"] == "fault")
    assert s.ask("GET", "/no/such/address") == (404, {"error": "not_found", "message": "There is no such address."})      # Starlette's own error path, on this thread
    assert s.ask("POST", "/attention/no%20such%20item", {"choice": "fault_cleared"})[0] == 404
    from urllib.parse import quote
    assert s.ask("POST", f"/attention/{quote(fault['id'], safe='')}", {"choice": "fault_cleared"})[0] == 202               # as a browser writes the id
    assert s.settle()["state"] == "idle"


def test_a_card_dropped_by_stop_now_can_be_found(session, built):
    """Stop now with a card on the cup drops it (the pump goes off): the service asks a person to look, and hands can take it out."""
    s, ids = session, [c["id"] for c in built[1]["cards"][:9]]
    s.feed(ids[:5])
    s.job({"kind": "calibrate", "what": "camera"})
    s.empty("retrieved")
    s.vm.person("clear_table")
    s.settle()
    s.feed(ids[5:])
    stopped = []

    def pace(seconds):
        if not stopped and s.vm.twin.held and s.vm.twin.at_station:          # in mid-carry, over the camera
            stopped.append(s.ask("POST", "/stop")[0])
    s.vm.pace = pace
    s.ask("POST", "/jobs", {"kind": "intake"})
    st = s.settle()
    assert stopped == [202] and (st["state"], st["fault_cause"]) == ("fault", "stopped") and len(s.vm.bench()["loose"]) == 1
    fault = next(i for i in s.ask("GET", "/attention")[1]["items"] if i["kind"] == "fault")
    s.ask("POST", f"/attention/{fault['id']}", {"choice": "fault_cleared"})
    st = s.settle()
    loose = next(i for i in s.ask("GET", "/attention")[1]["items"] if i["kind"] == "loose_card")
    with pytest.raises(V.Refused):
        s.vm.person("take_loose")                                      # through a closed lid
    s.vm.person("open_cover")
    s.vm.turn()
    s.vm.person("take_loose")
    s.vm.person("close_cover")
    s.vm.turn()
    assert s.ask("POST", f"/attention/{loose['id']}", {"choice": "looked"})[0] == 202
    st = s.settle()
    assert st["state"] == "idle" and len(s.vm.bench()["table"]) == 1 and not s.vm.bench()["loose"]


@pytest.fixture(scope="module")
def machines(built):
    """The filled machines the page offers, made as `demo/build.py` makes them, and what making them returned."""
    out, doc = built
    made = play_filled.build(out, doc)
    return {m["key"]: (m, (out / "filled" / f"{m['key']}.zip").read_bytes()) for m in made}


def deck_of(doc, n):
    return Counter({card: count for count, card in doc["decks"][n]["cards"]})


@pytest.mark.parametrize("key", [s["key"] for s in play_filled.STATES])
def test_a_filled_machine_starts_as_after_a_restart_and_gives_a_whole_deck(built, machines, tmp_path, key):
    made, data = machines[key]
    s = Session(tmp_path / "data", built[0], saved=data)
    status = s.settle()
    assert status["state"] == "idle" and status["camera"]["calibrated"] and status["counts"] == {
        "stored": made["cards"], "checked_out": 0, "missing": 0, "review": 0, "attention": 0}
    s.agrees()
    assert {f["op"] for f in s.frames} == {"home", "measure_wall"}       # no card moved, none was touched: it only homed and counted
    lying = Counter(c for cards in s.vm.twin.printings().values() for c in cards)
    assert all(not deck_of(built[1], n) - lying for n in range(3))       # each of the three decks is in it, whole
    want, table = deck_of(built[1], 0), len(s.frames)
    st = s.job({"kind": "retrieve", "wanted": [{"scryfall_id": c, "count": n} for c, n in want.items()], "deck_name": "First"})
    assert Counter(s.vm.bench()["trays"]["retrieved"]["cards"]) == want and sum(want.values()) == 100
    assert sum(f["op"] == "lift" for f in s.frames[table:]) > 200        # and most of its cards lay under others: it dug
    s.agrees()
    s.empty("retrieved")
    st = s.settle()
    assert (st["counts"]["stored"], st["counts"]["checked_out"], st["counts"]["attention"]) == (made["cards"] - 100, 100, 0)
    s.agrees()


def test_a_filled_machines_pocket_is_read_again_from_the_pages_own_cards(built, machines, tmp_path):
    """The build filed drawn pictures of its own; the page's camera photographs the page's. Checking a pocket reads every card in it
    from those, asked for at the moment the camera needs them, and finds what the catalog has."""
    s = Session(tmp_path / "data", built[0], saved=machines["800"][1])
    asked, read = [], s.vm._picture
    s.vm._picture = lambda card: (asked.append(card), read(card))[1]
    s.settle()
    before = s.vm.twin.printings()
    assert s.ask("POST", "/pockets/5/suspect", {})[0] == 200
    item = next(i for i in s.ask("GET", "/attention")[1]["items"] if i["kind"] == "suspect_pocket")
    assert s.ask("POST", f"/attention/{item['id']}", {"choice": "reverify"})[0] in (201, 202)
    st = s.settle()
    assert set(asked) == set(before[5]) and s.vm.twin.printings()[5] == before[5]
    assert st["pockets"]["suspect"] == 0 and st["counts"]["attention"] == 0
    s.agrees()


def test_only_a_machine_at_rest_is_saved_and_only_a_new_one_restored(built, session, tmp_path):
    s, ids = session, [c["id"] for c in built[1]["cards"][:5]]
    s.vm.person("pull", tray="feed")
    with pytest.raises(RuntimeError):
        s.vm.saved()                                                   # a tray is out
    s.vm.person("put", tray="feed", cards=ids)
    s.vm.person("push", tray="feed")
    s.settle()
    data = s.vm.saved()
    with pytest.raises(RuntimeError):
        s.vm.restore(data)                                             # a machine is already here
    again = Session(tmp_path / "again", built[0], saved=data)
    assert again.vm.bench()["trays"]["feed"]["cards"] == ids           # what lay on a tray lies there still
    again.job({"kind": "calibrate", "what": "camera"})


def filing(s, ids):
    """The camera calibrated, five cards stored, and the other two on the feed tray, about to be filed."""
    s.feed(ids[:5])
    s.job({"kind": "calibrate", "what": "camera"})
    s.empty("retrieved")
    s.vm.person("clear_table")
    s.settle()
    s.feed(ids[:5])
    s.job({"kind": "intake"})
    s.feed(ids[5:])


def put_right(s):
    """Answer whatever the machine asks of a person after a cut, as the app's reader would: the card is looked for with a lid off,
    and what is found goes on the table. Returns the kinds of question met."""
    met = []
    for _ in range(8):
        st = s.settle()
        items = [i for i in s.ask("GET", "/attention")[1]["items"] if i["kind"] in ("fault", "loose_card", "jam", "suspect_pocket")]
        if not items:
            return st, met
        item = items[0]
        met.append(item["kind"])
        b = s.vm.bench()
        if b["loose"] or b["jams"]:
            s.vm.person("open_cover")
            s.vm.turn()
            if b["loose"]:
                s.vm.person("take_loose")
            for pocket in b["jams"]:
                s.vm.person("clear_jam", pocket=pocket, to="top")
            s.vm.person("close_cover")
            s.vm.turn()
        choice = {"fault": "fault_cleared", "loose_card": "looked", "jam": "pushed_in", "suspect_pocket": "reverify"}[item["kind"]]
        status, answer = s.ask("POST", f"/attention/{item['id']}", {"choice": choice})
        assert status in (200, 201, 202), (item, answer)
    raise AssertionError(f"still asking: {met}, {items}")


def test_a_tab_closed_at_any_moment_comes_back_as_after_a_power_cut(built, tmp_path):
    """T-0439: what `kept` gives is taken at every command of a filing job, and a new machine is started on each: a card in the air falls
    where the head was, the service finds it by its journal or asks for it, and once answered the catalog and the pockets agree."""
    s, ids = Session(tmp_path / "first", built[0]), [c["id"] for c in built[1]["cards"][:7]]
    filing(s, ids)
    folder, cuts = s.vm.kept()[1], []
    assert s.vm.kept() is None                                         # nothing has changed since

    def pace(seconds):
        nonlocal folder
        now = s.vm.kept()
        if now:
            folder = now[1] or folder                                  # the catalog comes only when something was committed
            cuts.append((now[0], folder, len(s.vm.twin.held)))
    s.vm.pace = pace
    s.job({"kind": "intake"})
    held = [c for c in cuts if c[2]]
    assert len(held) >= 6 and len(cuts) > len(held)
    asked = Counter()
    for n, (standing, data, on_cup) in enumerate(cuts):
        again = Session(tmp_path / f"cut{n}", built[0], saved=data, standing=standing)
        st, met = put_right(again)
        asked.update(met)
        b = again.vm.bench()
        lying = {p.pocket_id: len(p.stack) for p in again.vm.twin.pockets.values() if p.role != "input"}      # the feed tray's are not counted
        assert {r["pocket_id"]: r["count"] for r in again.ask("GET", "/pockets")[1]["items"] if r["pocket_id"] in lying} == lying, (n, met)
        everywhere = b["table"] + [c for cards in again.vm.twin.printings().values() for c in cards]
        assert sorted(everywhere) == sorted(ids), (n, met)             # no card made or lost
        assert st["state"] in ("idle", "waiting_for_person"), (n, st)
    assert asked["loose_card"] and asked["jam"]                        # both of a dropped card's ends were met


def test_what_stands_about_is_kept_too(built, tmp_path):
    """A tray left out with cards on it, a lid off, cards on the table: as they were."""
    s, ids = Session(tmp_path / "first", built[0]), [c["id"] for c in built[1]["cards"][:4]]
    s.vm.person("pull", tray="feed")
    s.vm.person("put", tray="feed", cards=ids)
    s.vm.person("take", tray="feed", count=1)
    s.vm.person("open_cover")
    s.vm.turn()
    standing, data = s.vm.kept()
    again = Session(tmp_path / "again", built[0], saved=data, standing=standing)
    b = again.vm.bench()
    assert b["trays"]["feed"]["out"] and b["trays"]["feed"]["cards"] == ids[:3] and b["table"] == ids[3:] and b["cover_open"]
    again.vm.turn()                                                    # hands are slower than the service's watch: it has seen the lid off
    assert again.ask("GET", "/status")[1]["state"] == "starting"       # and holds still until it is back
    again.vm.person("close_cover")
    again.vm.turn()
    again.vm.person("push", tray="feed")
    assert again.settle()["state"] == "idle"


def everywhere(s):
    """Every card there is, wherever it lies."""
    t = s.vm.twin
    return sorted(s.vm.bench()["table"] + [c.printing for p in t.pockets.values() for c in p.stack + p.lodged] + [c.printing for c in t.held + t.lost])


def test_the_plug_pulled_at_any_moment_of_a_job(built, tmp_path):
    """T-0440: cards filed across a power cut, one cut at each command of a filing job in turn, on the same twin and folder. What the
    machine asks is answered, the job is started again, and at the end every card is filed and the catalog says what the twin has."""
    ids, cut, asked, held = [c["id"] for c in built[1]["cards"][:7]], 0, Counter(), 0
    first = Session(tmp_path / "first", built[0])
    filing(first, ids)
    first.settle()
    ready = first.vm.saved()
    while True:
        s = Session(tmp_path / f"cut{cut}", built[0], saved=ready)
        s.settle()
        old, seen = s.vm.machine, []

        def pace(seconds):
            seen.append(1)
            if len(seen) == cut + 1:
                seen.append(len(s.vm.twin.held))
                s.vm.person("power_cut")
                assert finish(s.vm.http("GET", "/api/v1/status"))[0] == 503      # nobody answers until the service is back
        s.vm.pace = pace
        s.ask("POST", "/jobs", {"kind": "intake"})
        st, met = put_right(s)
        if len(seen) <= cut:
            break                                                        # the job has no more commands to cut at
        held += seen[cut + 1] if len(seen) > cut + 1 else 0
        asked.update(met)
        assert s.vm.machine is not old and s.vm.error is None
        assert everywhere(s) == sorted(ids), (cut, met)                  # no card made or lost
        table = list(s.vm.bench()["table"])                              # one that was looked for and found goes back on the feed tray
        s.vm.person("clear_table")
        if table:
            s.feed(table)
        if s.vm.bench()["trays"]["feed"]["cards"]:
            s.job({"kind": "intake"})
            st, met = put_right(s)
        assert st["state"] == "idle" and s.agrees()["counts"]["stored"] == 7, (cut, met, st)
        cut += 1
    assert cut > 20 and held >= 6 and asked["loose_card"] and asked["jam"], (cut, held, asked)


def test_the_plug_pulled_at_rest_and_again_while_it_starts(session, built):
    s, ids = session, [c["id"] for c in built[1]["cards"][:3]]
    s.vm.person("pull", tray="feed")
    s.vm.person("put", tray="feed", cards=ids)
    s.vm.person("power_cut")
    s.vm.person("power_cut")                                             # before it was even back
    again = []

    def pace(seconds):
        if not again:
            again.append(s.frames[-1]["op"])
            s.vm.person("power_cut")
    s.vm.pace = pace
    assert s.vm.turn() and again == ["home"]                             # cut in the first move of its start
    assert finish(s.vm.http("GET", "/api/v1/status"))[0] == 503
    with pytest.raises(V.Refused):
        s.vm.decklist("1 Forest")
    s.vm.turn()
    s.vm.person("push", tray="feed")
    assert s.settle()["state"] == "idle" and s.vm.bench()["trays"]["feed"]["cards"] == ids
    assert [f["op"] for f in s.frames].count("power_cut") == 3


def test_the_steps_and_the_width_are_the_pictures():
    """What the page draws of a wall: the steps of `demo/grow.json`, and no more columns than cad's manifest."""
    assert V.COLUMN_STEPS == tuple(step["op"] for step in json.loads((ROOT / "demo" / "grow.json").read_text())["steps"])
    assert V.DRAWN_COLUMNS == json.loads((ROOT / "demo" / "cad_positions.json").read_text())["wall"]["blocks_wide"]


def test_a_column_is_added_through_the_apps_job_and_kept(built, tmp_path):
    """T-0440: the starter, the app's "Add a column", a person's six steps, and the service's own count, calibration and check. Cards
    are then filed into the new column. Closed half way through the steps, and after them, the machine comes back as it stood."""
    ids = [c["id"] for c in built[1]["cards"][:40]]
    s = Session(tmp_path / "first", built[0], columns=2)
    assert s.vm.bench()["columns"] == 2 and all(f["grow"] == 0 for f in s.frames)
    filing(s, ids[:7])
    s.job({"kind": "intake"})
    where = dict(s.vm.twin.printings())
    with pytest.raises(V.Refused):
        s.vm.person("column", step="base_on")                            # the end cap is on
    assert s.ask("POST", "/jobs", {"kind": "add_column"})[0] == 201
    st = s.settle_waiting()
    assert [i["kind"] for i in s.ask("GET", "/attention")[1]["items"]] == ["add_column"] and st["job"]["kind"] == "add_column"
    at = len(s.frames)
    for n, step in enumerate(V.COLUMN_STEPS):
        if n == 3:
            with pytest.raises(V.Refused):
                s.vm.person("close_cover")                               # the end cap is not a lid
            standing, data = s.vm.kept()
            half = Session(tmp_path / "half", built[0], saved=data, standing=standing)
            b = half.vm.bench()
            assert (b["columns"], b["column_step"], b["cover_open"]) == (2, 3, True)
            for later in V.COLUMN_STEPS[3:]:
                half.vm.person("column", step=later)
                half.vm.turn()
            put_right(half)
            assert [c["state"] for c in half.agrees()["wall"]["column_states"]] == ["ready"] * 3
        assert s.vm.person("column", step=step)["cover_open"] is (n < 5)
        s.vm.turn()                                                      # hands are slower than the service's watch
    st = s.settle()
    steps = [f for f in s.frames[at:] if f["op"] in V.COLUMN_STEPS]
    assert [(f["op"], f["grow"]) for f in steps] == [(op, n + 1) for n, op in enumerate(V.COLUMN_STEPS)]
    assert steps[-1]["wall"] == [3, 0] and "grow" not in s.frames[-1]
    assert st["state"] == "idle" and [c["state"] for c in st["wall"]["column_states"]] == ["ready"] * 3
    job = s.ask("GET", "/jobs?limit=1")[1]["jobs"][0]
    assert (job["kind"], job["state"]) == ("add_column", "finished")
    assert s.vm.twin.printings() == where and s.agrees()["counts"]["stored"] == 7      # no card moved
    s.feed(ids[7:])
    s.job({"kind": "intake"})
    assert s.agrees()["counts"]["stored"] == 40
    assert any(p.stack for p in s.vm.twin.pockets.values() if p.column == 2)
    assert not s.vm.bench()["may_grow"]
    with pytest.raises(V.Refused):
        s.vm.person("column", step="cap_off")                            # a fourth is not drawn
    standing, data = s.vm.kept()
    again = Session(tmp_path / "again", built[0], saved=data, standing=standing)
    assert again.settle()["state"] == "idle" and again.vm.bench()["columns"] == 3
    assert again.agrees()["counts"]["stored"] == 40 and again.vm.twin.printings() == s.vm.twin.printings()


OFF_STEPS = V.COLUMN_STEPS[::-1]


def every_card(s):
    return sorted(card for pile in s.vm.twin.printings().values() for card in pile)


def test_a_column_comes_off_through_the_apps_job_and_goes_on_again(built, tmp_path):
    """T-0501: the app's "Empty a column", a person's six steps backward, and the service's own count: the wall is two columns wide, every
    card is still in it, and the machine files and brings out. Closed half way through and after it, the machine comes back as it stood.
    Then the column goes on again in the same session."""
    ids = [c["id"] for c in built[1]["cards"][:40]]
    s = Session(tmp_path / "first", built[0])
    filing(s, ids)
    s.job({"kind": "intake"})
    there = [p for p in s.vm.twin.pockets.values() if p.column == 2]
    had, all_ = sum(len(p.stack) for p in there), every_card(s)
    assert had and s.vm.bench()["columns"] == 3
    with pytest.raises(V.Refused, match=f"Column 3 still holds {had} cards.*Empty a column"):
        s.vm.person("column_off", step="cap_on")
    assert s.vm.bench()["column_step"] == 0 and not s.vm.bench()["cover_open"]
    assert s.ask("POST", "/jobs", {"kind": "empty_column", "column": 2})[0] == 201
    st = s.settle_waiting()
    assert (st["job"]["kind"], st["state"]) == ("empty_column", "waiting_for_person")
    assert [i["kind"] for i in s.ask("GET", "/attention")[1]["items"]] == ["take_column_off"] and not any(p.stack for p in there)
    with pytest.raises(V.Refused):
        s.vm.person("column_off", step="base_on")                        # the end cap is on
    at = len(s.frames)
    for n, step in enumerate(OFF_STEPS):
        if n == 3:
            with pytest.raises(V.Refused):
                s.vm.person("close_cover")                               # the end cap is not a lid
            assert s.vm.frame("pull", None, send=False)["grow"] == 3     # whatever else is seen meanwhile: the wall as it stands
            standing, data = s.vm.kept()
            half = Session(tmp_path / "half", built[0], saved=data, standing=standing)
            b = half.vm.bench()
            assert (b["columns"], b["column_step"], b["cover_open"]) == (3, 3, True)
            for later in OFF_STEPS[3:]:
                half.vm.person("column_off", step=later)
                half.vm.turn()
            put_right(half)
            assert half.vm.bench()["columns"] == half.vm.twin.wall_columns == 2 and every_card(half) == all_
        assert s.vm.person("column_off", step=step)["cover_open"] is (n < 5)
        s.vm.turn()                                                      # hands are slower than the service's watch
    st = s.settle()
    steps = [f for f in s.frames[at:] if f["op"] in V.COLUMN_STEPS]
    assert [(f["op"], f["grow"], f["back"]) for f in steps] == [(op, 6 - n, True) for n, op in enumerate(OFF_STEPS)]
    assert steps[-1]["wall"] == [2, 0] and s.frames[-1]["grow"] == 0 and "back" not in s.frames[-1]
    job = s.ask("GET", "/jobs?limit=1")[1]["jobs"][0]
    assert (job["kind"], job["state"], job["message"]) == ("empty_column", "finished", "The column is off. The wall has 2 columns now.")
    items = s.ask("GET", "/attention")[1]["items"]
    assert [i["kind"] for i in items] == ["column_missing"]              # is it coming back? The manual's step 15.5
    assert s.ask("POST", f"/attention/{items[0]['id']}", {"choice": "gone"})[0] in (200, 202)
    st = s.settle()
    assert st["state"] == "idle" and st["wall"]["columns"] == 2 and st["counts"]["stored"] == 40 and st["counts"]["attention"] == 0
    assert s.agrees() and every_card(s) == all_
    with pytest.raises(V.Refused, match="columns 1 and 2 are the machine"):
        s.vm.person("column_off", step="cap_on")

    standing, data = s.vm.kept()
    again = Session(tmp_path / "again", built[0], saved=data, standing=standing)
    assert again.settle()["state"] == "idle" and again.vm.bench()["columns"] == again.vm.twin.wall_columns == 2
    assert again.agrees()["counts"]["stored"] == 40 and again.vm.twin.printings() == s.vm.twin.printings()

    for it in (s, again):                                                # on again, in the session it came off in and after the reload
        assert it.vm.bench()["may_grow"]
        assert it.ask("POST", "/jobs", {"kind": "add_column"})[0] == 201
        it.settle_waiting()
        for step in V.COLUMN_STEPS:
            it.vm.person("column", step=step)
            it.vm.turn()
        st = it.settle()
        assert [c["state"] for c in st["wall"]["column_states"]] == ["ready"] * 3 and it.agrees()["counts"]["stored"] == 40
        it.feed([c["id"] for c in built[1]["cards"][40:70]])
        it.job({"kind": "intake"})
        assert it.agrees()["counts"]["stored"] == 70 and any(p.stack for p in it.vm.twin.pockets.values() if p.column == 2)


def test_the_starter_stays_and_a_column_is_not_taken_from_under_the_retriever(built, tmp_path):
    s = Session(tmp_path / "starter", built[0], columns=2)
    with pytest.raises(V.Refused, match="columns 1 and 2 are the machine"):
        s.vm.person("column_off", step="cap_on")
    assert not s.vm.bench()["cover_open"]
    s = Session(tmp_path / "data", built[0])
    refused = []

    def pace(seconds):
        if s.vm.twin.x_mm and not refused:
            with pytest.raises(V.Refused, match="Empty a column"):
                s.vm.person("column_off", step="cap_on")
            refused.append(1)
    s.vm.pace = pace
    s.feed([c["id"] for c in built[1]["cards"][:5]])
    s.job({"kind": "calibrate", "what": "camera"})
    assert refused
    s.ask("POST", "/jobs", {"kind": "empty_column", "column": 2})
    s.settle_waiting()
    s.vm.person("column_off", step="cap_on")
    s.vm.turn()
    b = s.vm.person("close_cover")                                       # changed their mind: the cap goes back where it was
    assert (b["columns"], b["column_step"], b["cover_open"]) == (3, 0, False) and "grow" not in s.frames[-1]
    st = s.settle()
    assert st["state"] == "idle" and st["wall"]["columns"] == 3 and s.vm.twin.wall_columns == 3


def test_a_job_is_called_what_the_app_calls_it():
    """T-0501: the tower's screen in the picture names a job, and what a calibration measures, in the app's own lines."""
    import re
    app, page = ((ROOT / p).read_text(encoding="utf-8") for p in ("software/app/web/app.js", "demo/play/play.js"))
    for theirs, ours in (("KIND", "KIND"), ("bin", "bin"), ("doing", "jobName")):
        said = [re.search(rf"  const {name} = (.*?);", text, re.S)[1] for name, text in ((theirs, app), (ours, page))]
        assert said[0] == said[1], theirs
    assert all(w in app for w in ("Calibrating the camera", "Calibrating the wall"))


def test_every_step_has_its_words_backward():
    page = (PLAY / "play.js").read_text(encoding="utf-8")
    table = page[page.index("const BACK = {"):page.index("const didWhat")]
    assert [line.split(":")[0].strip() for line in table.splitlines()[1:7]] == list(OFF_STEPS)


def test_the_end_cap_is_taken_off_only_with_the_retriever_in_and_can_go_back(built, tmp_path):
    s = Session(tmp_path / "data", built[0], columns=2)
    refused = []

    def pace(seconds):
        if s.vm.twin.x_mm and not refused:
            with pytest.raises(V.Refused, match="Add a column"):
                s.vm.person("column", step="cap_off")
            refused.append(1)
    s.vm.pace = pace
    s.feed([c["id"] for c in built[1]["cards"][:5]])
    s.job({"kind": "calibrate", "what": "camera"})
    assert refused
    s.ask("POST", "/jobs", {"kind": "add_column"})
    s.settle_waiting()
    s.vm.person("column", step="cap_off")
    s.vm.turn()
    b = s.vm.person("close_cover")
    assert (b["columns"], b["column_step"], b["cover_open"]) == (2, 0, False)
    assert s.settle()["state"] == "idle" and s.vm.twin.wall_columns == 2


def test_the_fault_rates_are_the_repositorys_and_none_until_chosen(built, tmp_path):
    """T-0440: each rate offered is one this repository states, with its evidence; the choice goes with the machine."""
    import ast
    import params as P
    sets = {r["key"]: r for r in V.rate_sets()}
    rates = {key: {fault: rate for fault, rate, _, _ in r["rates"]} for key, r in sets.items()}
    said = next(n.value for n in ast.parse((ROOT / "simulation" / "e2e" / "harness.py").read_text()).body
                if isinstance(n, ast.Assign) and n.targets[0].id == "THRESHOLD_RATES")
    assert rates["none"] == {} and P.FaultRates(**rates["twin"]) == P.ASSUMED_RATES
    assert rates["bench"] == {k.arg: ast.literal_eval(k.value) for k in said.keywords}
    assert all("assumed" in tag for r in sets.values() for *_, tag in r["rates"])
    ids = [c["id"] for c in built[1]["cards"][:60]]
    s = Session(tmp_path / "data", built[0])
    assert s.vm.bench()["rates"] == "none" and s.vm.twin.params.faults == P.FaultRates()
    filing(s, ids[:7])
    s.job({"kind": "intake"})
    with pytest.raises(V.Refused):
        s.vm.person("rates", key="worse")
    assert s.vm.person("rates", key="bench")["rates"] == "bench" and s.vm.twin.params.faults.missed == 0.05
    before = len(s.vm.twin.events)
    s.feed(ids[7:])
    s.job({"kind": "intake"})
    put_right(s)
    happened = Counter(e[0] for e in s.vm.twin.events[before:])
    assert happened["missed"] + happened["double"] > 0, happened
    s.agrees()
    s.vm.person("power_cut")
    put_right(s)
    assert s.vm.twin.params.faults.missed == 0.05                        # the same machine
    standing, data = s.vm.kept()
    again = Session(tmp_path / "again", built[0], saved=data, standing=standing)
    assert again.vm.bench()["rates"] == "bench" and again.vm.twin.params.faults.double == 0.02
    assert again.vm.person("rates", key="none")["rates"] == "none" and again.vm.twin.params.faults == P.FaultRates()


def test_the_bundle_holds_what_the_machine_loads(session, built):
    """machine.zip is what the browser's Python gets: every file of this repository the session above loaded or read is in it."""
    s = session
    s.feed([c["id"] for c in built[1]["cards"][:5]])
    s.job({"kind": "calibrate", "what": "camera"})
    with zipfile.ZipFile(__import__("io").BytesIO(bundle.build())) as z:
        names = set(z.namelist())
    loaded = {Path(m.__file__).resolve().relative_to(ROOT).as_posix() for m in list(sys.modules.values())
              if getattr(m, "__file__", None) and Path(m.__file__).resolve().is_relative_to(ROOT)}
    ours = {n for n in loaded if n.split("/")[0] in ("software", "simulation") or n == "demo/play/vm.py"}
    ours -= {"software/recognition/synth.py", "software/planner_sim/decks.py"}      # the build's: they drew and chose the cards in this process
    assert ours and ours <= names, sorted(ours - names)
    assert set(bundle.DATA) <= names and any(n.startswith("site/starlette/") for n in names)
    # and Starlette with every library its own metadata says it needs (the page's test asks for an address nobody serves, which
    # loads the ones a job does not)
    packed = {n.split("/")[1].removesuffix(".py") for n in names if n.startswith("site/")}
    assert set(bundle.libraries()) <= packed, sorted(set(bundle.libraries()) - packed)
    assert "starlette" in bundle.libraries() and "anyio" in bundle.libraries()
    assert not any(n.endswith("/serve.py") or "/test_" in n for n in names if not n.startswith("site/"))
