"""The playground's cards: stand-in printings to pick from, their pictures, and the index that reads them.

The names are real: the three decklists `software/planner_sim/decks/` holds, each `[verified]` in its own file. Nothing else about a
card is: the picture is drawn by `software/recognition/synth.py` (a card's layout around random shapes), and the set code `play` and
the number are this file's, so no row can be mistaken for a real printing. The Pi's index comes from Scryfall's bulk file (ICD-06
section 5); no agent session can reach it, and its pictures are not ours to publish.

    python3 demo/play/cards.py OUT     # OUT/cards.json, OUT/cards/<id>.jpg, OUT/index/index.npz and index.json

`build(out)` is what `demo/play/build.py` calls. Everything is drawn from `SEED`, so two builds give the same files.
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DECKS = ROOT / "software" / "planner_sim" / "decks"
SET = "play"                                     # not a set code: Scryfall's are three to five characters of a real set
SEED = 20261224
MASTER_PX = (488, 680)                           # recog's canonical card (`CANON_W`, `CANON_H`): what the index hashes
JPEG_QUALITY = 88                                # [measured: test_cards.py reads every card back exact at this size and quality]
BULK = "stand-in-cards-20000101000000.json"      # as `hardware.STAND_IN_BULK`: a date no release of the real index can have
FRAMES = [(190, 185, 160), (70, 110, 170), (60, 60, 70), (170, 70, 60), (70, 140, 90), (200, 175, 90), (150, 155, 160)]


def decks() -> dict[str, dict]:
    """{file stem: {"title", "cards": [(count, name)]}} of every decklist, in the files' order."""
    out = {}
    for path in sorted(DECKS.glob("*.txt")):
        lines = path.read_text(encoding="utf-8").splitlines()
        title = next(l[1:].strip() for l in lines if l.startswith("#"))
        cards = []
        for line in lines:
            if line.strip() and not line.startswith("#"):
                count, name = line.split(" ", 1)
                cards.append((int(count), name.strip()))
        out[path.stem] = {"title": title.split(" (")[0], "about": title, "cards": cards}
    return out


def collection() -> tuple[list[dict], dict]:
    """(records in Scryfall's bulk shape, {id: what `synth.render` draws}), one printing per name, by name."""
    names = sorted({name for deck in decks().values() for _, name in deck["cards"]})
    rng = random.Random(SEED)
    records, specs = [], {}
    for n, name in enumerate(names, 1):
        cid = "%08x-0000-4000-8000-%012x" % (rng.randrange(1 << 32), rng.randrange(1 << 48))
        number = "%03d" % n
        records.append({"object": "card", "id": cid, "name": name, "set": SET, "collector_number": number, "lang": "en",
                        "image_status": "highres_scan"})
        specs[cid] = dict(name=name, art_seed=rng.randrange(1 << 30), set_code=SET, number=number, total=len(names),
                          rarity=rng.choice("CURM"), frame_rgb=rng.choice(FRAMES), collector_line=True)
    return records, specs


def _paths() -> None:
    for part in ("software/recognition", "software/service"):
        if str(ROOT / part) not in sys.path:
            sys.path.insert(0, str(ROOT / part))


def build(out: Path) -> dict:
    """Write the pictures, the index and `cards.json` under `out`; returns `cards.json`'s content."""
    _paths()
    import cv2  # noqa: PLC0415
    import recog  # noqa: PLC0415
    import synth  # noqa: PLC0415
    out = Path(out)
    (out / "cards").mkdir(parents=True, exist_ok=True)
    (out / "index").mkdir(parents=True, exist_ok=True)
    records, specs = collection()
    hashes = []
    for r in records:
        # the name is drawn to fit: synth's title bar takes about 17 characters at its size
        master = synth.render(**specs[r["id"]])
        small = cv2.resize(master, MASTER_PX, interpolation=cv2.INTER_AREA)
        ok, jpg = cv2.imencode(".jpg", small, [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
        assert ok
        (out / "cards" / f"{r['id']}.jpg").write_bytes(jpg.tobytes())
        # hashed from the file as written: the camera photographs that picture, not the drawing it was made from
        hashes.append(recog.hash_card(synth.reference_image(cv2.imdecode(jpg, cv2.IMREAD_COLOR))))
    recog.Index([recog.record_from_scryfall(r) for r in records], hashes).save(out / "index" / "index.npz")
    (out / "index" / "index.json").write_text(json.dumps({
        "format": 1, "hash_version": 1, "bulk_file": BULK, "printings": len(records),
        "sha256": hashlib.sha256((out / "index" / "index.npz").read_bytes()).hexdigest()}))
    by_name = {r["name"]: r["id"] for r in records}
    doc = {
        "set": SET,
        "cards": [{"id": r["id"], "name": r["name"], "number": r["collector_number"]} for r in records],
        "decks": [{"key": key, "title": d["title"], "about": d["about"],
                   "cards": [[count, by_name[name]] for count, name in d["cards"]]} for key, d in decks().items()],
    }
    (out / "cards.json").write_text(json.dumps(doc, separators=(",", ":")))
    return doc


if __name__ == "__main__":
    doc = build(Path(sys.argv[1]))
    print(f"{len(doc['cards'])} stand-in cards, {len(doc['decks'])} decks")
