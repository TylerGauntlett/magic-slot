"""The playground's machine (demo/play/vm.py) without a browser: the service on the twin, on one thread, as the page runs it.

Skipped without the service's and the camera's libraries (`pip install -r demo/play/requirements.txt`), unless PLAY_REQUIRED=1 (CI).
"""
import json
import os
import sys
import zipfile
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
    def __init__(self, folder, cards):
        self.frames, self.paced = [], []
        self.vm = V.VM(folder, cards, emit=self.frames.append, pace=self.paced.append)
        self.vm.boot()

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
    ours.discard("software/recognition/synth.py")                    # the build's: it drew the cards in this process (`built`)
    assert ours and ours <= names, sorted(ours - names)
    assert set(bundle.DATA) <= names and any(n.startswith("site/starlette/") for n in names)
    # and every library those files loaded, in any test of this file (Stop now and an answer load more of anyio than a start does)
    import sysconfig
    lib = Path(sysconfig.get_paths()["purelib"]).resolve()
    theirs = {Path(m.__file__).resolve().relative_to(lib).parts[0].removesuffix(".py") for m in list(sys.modules.values())
              if getattr(m, "__file__", None) and Path(m.__file__).resolve().is_relative_to(lib)}
    needed = {t for t in theirs if t in ("starlette", "anyio", "sniffio", "idna", "typing_extensions", "h11", "click", "multipart", "python_multipart")}
    packed = {n.split("/")[1].removesuffix(".py") for n in names if n.startswith("site/")}
    assert needed - {"multipart", "python_multipart"} <= packed, sorted(needed - packed)      # Starlette looks for multipart and goes on without it
    assert not any(n.endswith("/serve.py") or "/test_" in n for n in names if not n.startswith("site/"))
