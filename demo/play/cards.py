"""The playground's cards: the printings to pick from, the index that reads them, and where their pictures come from.

Two sources, one shape (`cards.json`, `index/index.npz`, `index/index.json`):

**Real printings** (T-0436, ADR-0030 Amendment 1). Every printing of the 216 names in `software/planner_sim/decks/`, taken from the
recognition index this repository publishes as a release (`INDEX_RELEASE`): `software/recognition/full_index.py` built it in CI
from Scryfall's Default Cards bulk file, one hash for each printing's "normal" picture (ICD-06 section 5). The rows of those names
are copied out, records and hashes, so the service here loads what a Pi loads, cut down to these names. This build asks Scryfall
nothing. **No picture is written**: `cards.json` carries the address pattern of Scryfall's file host (`PICTURES`), and the visitor's
browser loads each card's picture from there when the card is picked (`worker.mjs`, `play.js`).

**Stand-ins**, when the release cannot be fetched (a session with no network to github.com) or `PLAY_CARDS=stand-in` (the tests):
the same 216 names, pictures drawn by `software/recognition/synth.py`, set codes `play` and `play2` that are no real sets. `REPRINTS`
of the names have a second printing with the same art, so the stand-ins have what real cards have: printings the camera cannot tell
apart without reading the collector line. The build says which source it used (`doc["source"]`, `doc["why"]`).

    python3 demo/play/cards.py OUT     # OUT/cards.json, OUT/index/index.npz and index.json; OUT/cards/<id>.jpg for stand-ins only

`build(out)` is what `demo/play/playground.py` calls. Stand-ins are drawn from `SEED`; the real set is fixed by `INDEX_SHA256`.
`PLAY_INDEX=<file>` names a copy of the release's `index.npz` already on disk.
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import shutil
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DECKS = ROOT / "software" / "planner_sim" / "decks"
SET = "play"                                     # not a real set: no row can be mistaken for a real printing
SET_2 = "play2"                                  # the stand-ins' second printing of a few names: same art, another collector line
REPRINTS = 8                                     # names with that second printing; they follow the 216 in `cards.json`
SEED = 20261224
MASTER_PX = (488, 680)                           # recog's canonical card (`CANON_W`, `CANON_H`): what the index hashes
JPEG_QUALITY = 88                                # [measured: test_cards.py reads every card back exact at this size and quality]
BULK = "stand-in-cards-20000101000000.json"      # as `hardware.STAND_IN_BULK`: a date no release of the real index can have
FRAMES = [(190, 185, 160), (70, 110, 170), (60, 60, 70), (170, 70, 60), (70, 140, 90), (200, 175, 90), (150, 155, 160)]

# The published index (ICD-06 section 5; `.github/workflows/vision-index.yml` built and published it). Pinned by content, so the
# binder is the same in every build until someone moves these three lines to a newer release.
INDEX_RELEASE = "index-20261204"
INDEX_URL = f"https://github.com/TylerGauntlett/magic-slot/releases/download/{INDEX_RELEASE}/index.npz"
INDEX_SHA256 = "a6be2089e8dcf40aa3960c789fd15a0e7f0244957cc7d492ac747c60dd45fe39"     # the release's index.json, read 2026-12-24
INDEX_BULK = "default-cards-20261204100628.jsonl.gz"                                  # its `bulk_file`: Scryfall's file it was built from
# Scryfall's file host, as every card object's `image_uris` gives it less the "?<time>" [measured: run 51688893299, 2026-12-24:
# the card API's `image_uris.normal` and `.small` for one card, and both addresses answered 200 without the query]. "normal" is
# 488 x 680, the picture the index hashed; "small" is 146 x 204, the binder's thumbnail. {a}{b} are the id's first two characters.
PICTURES = {"normal": "https://cards.scryfall.io/normal/front/{a}/{b}/{id}.jpg",
            "small": "https://cards.scryfall.io/small/front/{a}/{b}/{id}.jpg"}
PICTURES_DRAWN = {"normal": "cards/{id}.jpg", "small": "cards/{id}.jpg"}                # beside the page, written by this build
# A name printed more often than this (the four basic lands, about 770 printings each) keeps only its printings in the sets the
# decks themselves come from: the binder is for picking cards, and 3,000 lands would be half of it.
MAX_PRINTINGS_OF_A_NAME = 200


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


def names() -> list[str]:
    return sorted({name for deck in decks().values() for _, name in deck["cards"]})


def collection() -> tuple[list[dict], dict]:
    """Stand-ins: (records in Scryfall's bulk shape, {id: what `synth.render` draws}). One printing per name, by name; then a
    second printing of `REPRINTS` of the names, the same art under `SET_2`."""
    all_names = names()
    rng = random.Random(SEED)
    records, specs = [], {}
    for n, name in enumerate(all_names, 1):
        cid = "%08x-0000-4000-8000-%012x" % (rng.randrange(1 << 32), rng.randrange(1 << 48))
        number = "%03d" % n
        records.append({"object": "card", "id": cid, "name": name, "set": SET, "collector_number": number, "lang": "en",
                        "image_status": "highres_scan"})
        specs[cid] = dict(name=name, art_seed=rng.randrange(1 << 30), set_code=SET, number=number, total=len(all_names),
                          rarity=rng.choice("CURM"), frame_rgb=rng.choice(FRAMES), collector_line=True)
    step = len(all_names) // REPRINTS
    for n, first in enumerate(records[step // 2::step][:REPRINTS], 1):         # drawn after the 216, so their ids stay what they were
        cid = "%08x-0000-4000-8000-%012x" % (rng.randrange(1 << 32), rng.randrange(1 << 48))
        number = "%03d" % n
        records.append(dict(first, id=cid, set=SET_2, collector_number=number))
        specs[cid] = dict(specs[first["id"]], set_code=SET_2, number=number, total=REPRINTS)
    return records, specs


def _paths() -> None:
    for part in ("software/recognition", "software/service"):
        if str(ROOT / part) not in sys.path:
            sys.path.insert(0, str(ROOT / part))


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def release_index() -> Path:
    """The published index on disk, checked against `INDEX_SHA256`: `PLAY_INDEX`, a copy an earlier build left in the temporary
    folder, or a fresh download (11 MB). Raises `OSError` with the reason when there is none to be had."""
    given = os.environ.get("PLAY_INDEX")
    kept = Path(tempfile.gettempdir()) / f"card-catalog-{INDEX_RELEASE}-{INDEX_SHA256[:12]}.npz"
    for path in ([Path(given)] if given else []) + [kept]:
        if path.is_file() and _sha256(path) == INDEX_SHA256:
            return path
    if given:
        raise OSError(f"PLAY_INDEX={given} is not the index of {INDEX_RELEASE} (sha256 differs, or no such file)")
    part = kept.with_suffix(f".{os.getpid()}.part")
    try:
        with urllib.request.urlopen(urllib.request.Request(INDEX_URL, headers={"User-Agent": "magic-slot-demo-build"}), timeout=60) as r, \
                open(part, "wb") as f:
            shutil.copyfileobj(r, f)
        if _sha256(part) != INDEX_SHA256:
            raise OSError(f"{INDEX_URL} is not the file {INDEX_RELEASE} was published as (sha256 differs)")
        part.replace(kept)
    except Exception as err:                                                   # no network, a proxy's refusal, a moved release
        part.unlink(missing_ok=True)
        raise OSError(f"{INDEX_URL}: {type(err).__name__}: {err}") from err
    return kept


def real(index_path: Path) -> tuple[list[dict], "object", list[dict]]:
    """(index records, their hashes, the binder's cards) for every printing of the decks' names in the published index. A deck's
    name is a card's whole name or its front face's ("A" for "A // B"). The binder lists a printing once, by its front."""
    _paths()
    import recog  # noqa: PLC0415
    index = recog.Index.load(index_path)
    rows_of: dict[str, list[int]] = {}
    for i, r in enumerate(index.records):
        rows_of.setdefault(r["name"], []).append(i)
        if " // " in r["name"]:
            rows_of.setdefault(r["name"].split(" // ")[0], []).append(i)
    home = {}                                                                  # deck -> the set most of its names are printed in
    for key, deck in decks().items():
        seen: dict[str, int] = {}
        for _, name in deck["cards"]:
            for code in {index.records[i]["set"] for i in rows_of.get(name, [])}:
                seen[code] = seen.get(code, 0) + 1
        home[key] = max(sorted(seen), key=seen.get) if seen else ""
    rows, cards, missing = [], [], []
    for name in names():
        mine = rows_of.get(name, [])
        if not mine:
            missing.append(name)
            continue
        if len({index.records[i]["id"] for i in mine}) > MAX_PRINTINGS_OF_A_NAME:
            mine = [i for i in mine if index.records[i]["set"] in home.values()] or mine[:MAX_PRINTINGS_OF_A_NAME]
        mine.sort(key=lambda i: (index.records[i]["set"], _number_key(index.records[i]["collector_number"]), i))
        rows += mine
        for i in mine:
            r = index.records[i]
            if not r.get("face"):
                cards.append({"id": r["id"], "name": name, "set": r["set"], "number": r["collector_number"]})
    if missing:
        raise ValueError(f"{INDEX_RELEASE} has no printing of {missing}")
    return [index.records[i] for i in rows], index.hashes[rows], cards, home


def _number_key(number: str) -> tuple:
    digits = "".join(ch for ch in str(number) if ch.isdigit())
    return (int(digits) if digits else 0, str(number))


def _write_index(out: Path, records, hashes, bulk_file: str) -> None:
    import recog  # noqa: PLC0415
    (out / "index").mkdir(parents=True, exist_ok=True)
    recog.Index(records, hashes).save(out / "index" / "index.npz")
    (out / "index" / "index.json").write_text(json.dumps({
        "format": 1, "hash_version": 1, "bulk_file": bulk_file, "printings": len({r["id"] for r in records}),
        "sha256": hashlib.sha256((out / "index" / "index.npz").read_bytes()).hexdigest()}))


def _deck_lists(cards: list[dict], home: dict) -> list[dict]:
    """Each decklist as [count, printing]: the name's printing in the deck's own set where it has one, else its first."""
    by_name: dict[str, list[dict]] = {}
    for c in cards:
        by_name.setdefault(c["name"], []).append(c)
    out = []
    for key, d in decks().items():
        pick = lambda name: next((c for c in by_name[name] if c["set"] == home.get(key)), by_name[name][0])["id"]  # noqa: E731
        out.append({"key": key, "title": d["title"], "about": d["about"], "set": home.get(key, ""),
                    "cards": [[count, pick(name)] for count, name in d["cards"]]})
    return out


def build_stand_ins(out: Path, why: str = "") -> dict:
    _paths()
    import cv2  # noqa: PLC0415
    import recog  # noqa: PLC0415
    import synth  # noqa: PLC0415
    (out / "cards").mkdir(parents=True, exist_ok=True)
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
    _write_index(out, [recog.record_from_scryfall(r) for r in records], hashes, BULK)
    cards = [{"id": r["id"], "name": r["name"], "set": r["set"], "number": r["collector_number"]} for r in records]
    return {"source": "stand-in", "why": why, "set": SET, "pictures": PICTURES_DRAWN, "cards": cards,
            "decks": _deck_lists(cards, {key: SET for key in decks()})}


def build_real(out: Path) -> dict:
    records, hashes, cards, home = real(release_index())
    shutil.rmtree(out / "cards", ignore_errors=True)                           # no picture of a real card is ever beside the page
    _write_index(out, records, hashes, INDEX_BULK)
    return {"source": "scryfall", "why": "", "release": INDEX_RELEASE, "bulk_file": INDEX_BULK, "pictures": PICTURES,
            "cards": cards, "decks": _deck_lists(cards, home)}


def build(out: Path, source: str | None = None) -> dict:
    """Write the index and `cards.json` under `out` (and the drawn pictures, for stand-ins); returns `cards.json`'s content.
    `source`: "scryfall" (fail if the published index cannot be had), "stand-in", or None: `PLAY_CARDS`, else real cards where the
    index can be fetched and stand-ins, with the reason in `why`, where it cannot."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    source = source or os.environ.get("PLAY_CARDS") or "auto"
    if source not in ("auto", "scryfall", "stand-in"):
        raise ValueError(f"PLAY_CARDS={source}: scryfall, stand-in or auto")
    if source == "stand-in":
        doc = build_stand_ins(out, "asked for (PLAY_CARDS=stand-in)")
    else:
        try:
            doc = build_real(out)
        except OSError as err:
            if source == "scryfall":
                raise
            doc = build_stand_ins(out, f"the published index could not be fetched: {err}")
    (out / "cards.json").write_text(json.dumps(doc, separators=(",", ":")))
    return doc


if __name__ == "__main__":
    doc = build(Path(sys.argv[1]))
    print(f"{len(doc['cards'])} cards from {doc['source']}{' (' + doc['why'] + ')' if doc['why'] else ''}, {len(doc['decks'])} decks")
