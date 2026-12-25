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
    return out, play_cards.build(out)


def finish(request):
    """A request's answer without an event loop: on one thread nothing in it waits for anything, so it runs straight through.
    (`asyncio.run` cannot be used here: the browser tests of this folder leave Playwright's loop running in this thread.)"""
    try:
        while True:
            assert request.send(None) is None, "the request waited for something: there is nothing here it could wait for"
    except StopIteration as done:
        return done.value


class Session:
    def __init__(self, folder, cards, saved=None):
        self.frames, self.paced = [], []
        self.vm = V.VM(folder, cards, emit=self.frames.append, pace=self.paced.append)
        if saved:
            self.vm.restore(saved)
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
    assert len(names) == len(doc["cards"]) == 216
    for deck in doc["decks"]:
        assert sum(n for n, _ in deck["cards"]) == 100                           # the three lists are 100 cards each
    assert {p.stem for p in (out / "cards").glob("*.jpg")} == {c["id"] for c in doc["cards"]}
    assert play_cards.SET not in ("m19", "clb", "cmr") and len(play_cards.SET) == 4      # no card can be taken for a real printing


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
    print("T-0437 filled machines:", made)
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
