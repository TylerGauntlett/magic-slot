"""The machines the playground can open on that already hold a collection: `filled/<key>.zip`, made when the page is built (T-0437).

Filing takes about a second a card in the browser, so nobody fills a wall by hand there. Each entry of `STATES` is a collection that
holds all three decklists, filed here, in CI, by the service's own jobs on the twin: the camera calibrated on five cards, then the
feed tray loaded by the hundred and "Start adding", as a person would with the app (`vm.VM.person`, `POST /jobs`). No row of the
catalog and no card in a pocket is written by this file. What it keeps is what a power cut leaves (`vm.VM.saved`): the catalog
file, the camera's calibration beside it, the cards lying in the pockets, and the firmware's saved variables.

Two things differ from a session in the page, both for the build's time:

- **The pictures are drawn** (`synth.py`), one for every printing used, and read with an index made of them. The build asks nobody
  for a card's real picture, and every card is read exactly, so none of them is in Review.
- **One photograph a printing.** A second copy of a card is read from the record of the first one's photograph; the job around it
  (the carry, the station, the lights, the rows) is the same. Photographing every copy gives the same collection at nine times the time.

    python3 demo/play/filled.py OUT        # OUT is a folder `cards.py` wrote; OUT/filled/<key>.zip
"""
from __future__ import annotations

import copy
import hashlib
import json
import random
import shutil
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SEED = 20261225
STATES = (                                       # what the page offers after "a new machine", in this order
    {"key": "800", "title": "800 cards", "total": 800,
     "about": "Every card of the three decks, spare copies and 350 basic lands; about 30 cards in a pocket."},
    {"key": "2000", "title": "2,000 cards", "total": 2000,
     "about": "The same with more copies; about 74 cards in a pocket, so most cards have others on top."},
)
CALIBRATION_CARDS = 5


def names(total: int) -> list[str]:
    """`total` cards by name: the planner's experiments' collection (`decks.collection`: every deck whole, copies as it assumes
    them, basics in bulk). Its filler names no card, so further copies of the decks' own cards stand for it here."""
    if str(ROOT / "software" / "planner_sim") not in sys.path:
        sys.path.insert(0, str(ROOT / "software" / "planner_sim"))
    import decks  # noqa: PLC0415
    lists = decks.real_decks()
    known = sorted({name for deck in lists.values() for name in deck} - set(decks.BASICS))
    random.Random(SEED).shuffle(known)
    return [known[int(n.removeprefix("other-")) % len(known)] if n.startswith("other-") else n
            for n in decks.collection(lists, total, SEED)]


def printings(doc: dict, wanted: list[str]) -> list[str]:
    """The printing of each card, by id: the one its decklist's button picks. A basic land no deck has is any printing of that name;
    one with none (the stand-ins have only the decks' names) is another basic land."""
    name = {c["id"]: c["name"] for c in doc["cards"]}
    of = {}
    for deck in doc["decks"]:
        for _, card in deck["cards"]:
            of.setdefault(name[card], []).append(card)
    for c in doc["cards"]:
        if c["name"] not in of and c["name"] in wanted:
            of[c["name"]] = [c["id"]]
    lands = sorted(n for n in of if n in ("Plains", "Island", "Swamp", "Mountain", "Forest"))
    out, turn = [], {}
    for n in wanted:
        n = n if n in of else lands[len(out) % len(lands)]
        ids = sorted(set(of[n]))
        out.append(ids[turn.get(n, 0) % len(ids)])               # two decks may name two printings of one card: both, in turn
        turn[n] = turn.get(n, 0) + 1
    return out


def drawn(doc: dict, ids: set[str], bulk: str, out: Path) -> None:
    """The build's own card data under `out`, as `cards.py` lays it: a drawn picture for each printing and the index that reads them,
    with the printing's own id, name, set and number, so the catalog's rows name the page's cards."""
    import cv2  # noqa: PLC0415
    import recog  # noqa: PLC0415
    import synth  # noqa: PLC0415
    (out / "cards").mkdir(parents=True)
    (out / "index").mkdir()
    rng = random.Random(SEED)
    records, hashes = [], []
    for c in doc["cards"]:
        if c["id"] not in ids:
            continue
        code, number = c.get("set", doc.get("set", "play")), c["number"]
        picture = synth.render(name=c["name"], art_seed=rng.randrange(1 << 30), set_code=code, number=number, total=len(ids),
                               rarity=rng.choice("CURM"), frame_rgb=(150, 155, 160), collector_line=True)
        small = cv2.resize(picture, (recog.CANON_W, recog.CANON_H), interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(out / "cards" / f"{c['id']}.jpg"), small)
        hashes.append(recog.hash_card(synth.reference_image(cv2.imread(str(out / "cards" / f"{c['id']}.jpg")))))
        records.append(recog.record_from_scryfall({"object": "card", "id": c["id"], "name": c["name"], "set": code,
                                                   "collector_number": number, "lang": "en", "image_status": "highres_scan"}))
    recog.Index(records, hashes).save(out / "index" / "index.npz")
    (out / "index" / "index.json").write_text(json.dumps({
        "format": 1, "hash_version": 1, "bulk_file": bulk, "printings": len(records),
        "sha256": hashlib.sha256((out / "index" / "index.npz").read_bytes()).hexdigest()}))


class Filler:
    """Somebody at the machine with the app, filing cards. Every answer the service gives is checked: a build that did not go as it
    should fails here rather than publish half a collection."""

    def __init__(self, folder: Path, cards: Path):
        import vm  # noqa: PLC0415
        self.vm = vm.VM(folder, cards)
        self.vm.silent = True
        self.vm.boot()
        self._read, self.vm.machine.station.identify = self.vm.machine.station.identify, self._identify
        self.records: dict = {}

    def _identify(self) -> dict:
        lower = self.vm.twin.visible_printing()
        if lower is None:
            return self._read()
        if lower not in self.records:
            self.records[lower] = self._read()
        return copy.deepcopy(self.records[lower])

    def ask(self, method: str, path: str, body=None):
        request = self.vm.http(method, "/api/v1" + path, b"" if body is None else json.dumps(body).encode(),
                               None if body is None else "application/json")
        try:                                                     # on one thread nothing in a request waits: it runs straight through
            while True:
                request.send(None)
        except StopIteration as done:
            status, _, answer = done.value
        if status >= 300:
            raise RuntimeError(f"{method} {path} {body}: {status} {answer.decode()}")
        return json.loads(answer) if answer else None

    def settle(self) -> dict:
        quiet = 0
        while quiet < 6:                                         # the watch does things of its own after a job and after a tray
            clock = self.vm.twin.clock_s
            quiet = 0 if self.vm.turn() or self.vm.twin.clock_s != clock else quiet + 1
        status = self.ask("GET", "/status")
        if status["state"] != "idle" or status["counts"]["attention"]:
            raise RuntimeError(f"the machine came to rest as {status}")
        return status

    def hands(self, tray: str, *acts) -> None:
        for act, how in (("pull", {}), *acts, ("push", {})):
            self.vm.person(act, tray=tray, **how)
            self.vm.turn()

    def fill(self, ids: list[str]) -> dict:
        self.hands("feed", ("put", {"cards": ids[:CALIBRATION_CARDS]}))
        self.ask("POST", "/jobs", {"kind": "calibrate", "what": "camera"})
        self.settle()
        self.hands("retrieved", ("take", {}))
        self.settle()
        todo = self.vm.table + ids[CALIBRATION_CARDS:]
        self.vm.person("clear_table")
        tray = self.vm.bench()["trays"]["feed"]["capacity"]
        while todo:
            self.hands("feed", ("put", {"cards": todo[:tray]}))
            self.ask("POST", "/jobs", {"kind": "intake"})
            status, todo = self.settle(), todo[tray:]
        if status["counts"]["stored"] != len(ids) or sorted(c for p in self.vm.twin.printings().values() for c in p) != sorted(ids):
            raise RuntimeError(f"{len(ids)} cards went in and the catalog has {status['counts']}")
        return status


def build(out: Path, doc: dict, states=STATES) -> list[dict]:
    """Writes `out/filled/<key>.zip` for each state; returns what the page needs to offer them, and what it cost."""
    for part in (HERE, ROOT / "software" / "recognition"):
        if str(part) not in sys.path:
            sys.path.insert(0, str(part))
    shutil.rmtree(out / "filled", ignore_errors=True)
    (out / "filled").mkdir(parents=True)
    bulk = json.loads((out / "index" / "index.json").read_text())["bulk_file"]
    made = []
    records: dict = {}                                           # photographs carry over: the same drawn cards, one camera
    with tempfile.TemporaryDirectory(prefix="card-catalog-filled-") as tmp:
        todo = [(s, s["ids"](doc) if "ids" in s else printings(doc, names(s["total"]))) for s in states]     # `ids`: a test's few cards
        drawn(doc, {i for _, ids in todo for i in ids}, bulk, Path(tmp) / "cards")
        for s, ids in todo:
            began = time.monotonic()
            filler = Filler(Path(tmp) / s["key"], Path(tmp) / "cards")
            filler.records = records
            filler.fill(ids)
            data = filler.vm.saved()
            (out / "filled" / f"{s['key']}.zip").write_bytes(data)
            made.append({"key": s["key"], "title": s["title"], "about": s["about"], "cards": len(ids), "bytes": len(data),
                         "seconds": round(time.monotonic() - began, 1), "machine_hours": round(filler.vm.twin.clock_s / 3600, 1)})
    return made


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    for made in build(folder, json.loads((folder / "cards.json").read_text())):
        print(f"{made['title']}: {made['bytes'] / 1e6:.2f} MB, built in {made['seconds']} s, {made['machine_hours']} hours of the machine's time")
