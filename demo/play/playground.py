"""Builds the playground into `demo/dist/play/`: the walk-through's page with no replay in it, the machine as `machine.zip`, the
app's files, and the cards. `demo/build.py` calls `build()` after it has written the walk-through; `README.md` here says what the
playground is. (Not `build.py`: two modules of that name cannot both be imported, and the tests need both.)

Needs what the service and the camera need (numpy, OpenCV, Pillow, Starlette). Without them `demo/build.py` says so and builds the
walk-through alone, unless `PLAY_REQUIRED=1` (CI), which fails instead.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
APP = ROOT / "software" / "app" / "web"
NEEDS = ("numpy", "cv2", "PIL", "starlette")
MODES = '<span class="modes"><a class="on" href="./">Walk-through</a><a href="play/"'
MODES_PLAY = '<span class="modes"><a href="../">Walk-through</a><a class="on" href="./"'
GUIDES, GUIDES_PLAY = '<a href="guide/"', '<a href="../guide/"'     # the guides stand beside the playground, not in it (T-0303)
MACHINE_MAX_BYTES = 1_500_000          # machine.zip: the service, the twin and Starlette are about 0.6 MB; three times that is a mistake
FILLED_MAX_BYTES = 2_000_000           # one filled machine: about 0.5 MB, two thirds of it the camera's calibration
CARDS_MAX_BYTES = 20_000_000           # every stand-in's drawn picture together (served one by one, as they are picked)
PLAY_PAGE_MAX_BYTES = 3_500_000        # the playground's page: the walk-through's 3.0 MB budget less its replay, plus the list of printings (0.33 MB for 2,970)
PICTURE_SUFFIXES = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif")


def missing() -> list[str]:
    import importlib.util
    return [name for name in NEEDS if importlib.util.find_spec(name) is None]


def first_frame(cards: Path) -> dict:
    """The machine as it stands when it is switched on, in a replay frame's shape: the picture's first state."""
    sys.path.insert(0, str(HERE))
    import vm  # noqa: PLC0415
    folder = tempfile.mkdtemp(prefix="card-catalog-play-")
    try:
        machine = vm.VM(folder, cards)
        machine.silent = True
        machine.boot()
        frame = machine.frame("park", None, send=False)
        frame["i"] = 0
        return frame
    finally:
        shutil.rmtree(folder, ignore_errors=True)


MACHINES = ("window.PLAY_MACHINES = ", ";</script>")


def offer(play: Path, doc: dict, states=None) -> list[dict]:
    """Fill the machines the page at `play` offers (`filled.py`) with the cards of `doc` (its `cards.json`), and name them in the page.
    `states` other than `filled.STATES` are a test's."""
    sys.path.insert(0, str(HERE))
    import filled  # noqa: PLC0415
    made = filled.build(play, doc, filled.STATES if states is None else states)
    html = (play / "index.html").read_text()
    start = html.index(MACHINES[0]) + len(MACHINES[0])
    end = html.index(MACHINES[1], start)
    shown = [{k: m[k] for k in ("key", "title", "about")} for m in made]
    (play / "index.html").write_text(html[:start] + json.dumps(shown, separators=(",", ":")) + html[end:])
    return made


def build(out: Path, data: dict, template: str) -> tuple[dict, list[str]]:
    """Writes `out`; returns (what was built, problems `--check` fails on)."""
    sys.path.insert(0, str(HERE))
    import bundle  # noqa: PLC0415
    import cards  # noqa: PLC0415
    import vm  # noqa: PLC0415
    out.mkdir(parents=True, exist_ok=True)
    doc = cards.build(out)
    machine = bundle.build()
    (out / "machine.zip").write_bytes(machine)
    for name in ("worker.mjs", "play.js", "play.css"):
        shutil.copyfile(HERE / name, out / name)
    shutil.rmtree(out / "app", ignore_errors=True)
    shutil.copytree(APP, out / "app")
    problems = []
    if MODES not in template or GUIDES not in template or "/*__DATA__*/null" not in template or "</body>" not in template:
        problems.append("demo/template.html has lost the marks the playground is built on (the mode links, the data, </body>)")
    page = dict(data, frames=[first_frame(out)], live=True)
    extra = ('<link rel="stylesheet" href="play.css">\n<script>window.PLAY_CARDS = ' + json.dumps(doc, separators=(",", ":"))
             + ';</script>\n<script>window.PLAY_RATES = ' + json.dumps(vm.rate_sets(), separators=(",", ":"))
             + ';</script>\n<script>' + MACHINES[0] + "[]" + MACHINES[1] + '\n<script src="play.js"></script>\n</body>')
    html = (template.replace("/*__DATA__*/null", json.dumps(page, separators=(",", ":"))).replace(MODES, MODES_PLAY)
            .replace(GUIDES, GUIDES_PLAY)
            .replace("</body>", extra))
    (out / "index.html").write_text(html)
    filled = offer(out, doc)
    problems += [f"{m['title']}: the filled machine is {m['bytes']} bytes, over {FILLED_MAX_BYTES}" for m in filled if m["bytes"] > FILLED_MAX_BYTES]
    drawn = sorted((out / "cards").glob("*")) if (out / "cards").is_dir() else []
    pictures = sum(p.stat().st_size for p in drawn)
    if len(machine) > MACHINE_MAX_BYTES:
        problems.append(f"machine.zip is {len(machine)} bytes, over {MACHINE_MAX_BYTES}")
    if doc["source"] == "scryfall":
        # T-0436: no picture of a real card is stored beside the page, in any format; the browser loads each from Scryfall
        stored = [p.relative_to(out).as_posix() for p in out.rglob("*") if p.suffix.lower() in PICTURE_SUFFIXES and "app" not in p.relative_to(out).parts]
        if stored:
            problems.append(f"pictures are stored beside a page of real cards: {stored[:5]}")
        if not all(v.startswith("https://cards.scryfall.io/") for v in doc["pictures"].values()):
            problems.append(f"real cards' pictures must come from Scryfall's file host, not {doc['pictures']}")
    else:
        if pictures > CARDS_MAX_BYTES:
            problems.append(f"the cards' pictures are {pictures} bytes, over {CARDS_MAX_BYTES}")
        if {p.stem for p in drawn} != {c["id"] for c in doc["cards"]}:
            problems.append("a stand-in card has no picture, or a picture no card")
    if len(html) > PLAY_PAGE_MAX_BYTES:
        problems.append(f"the playground's page is {len(html)} bytes, over {PLAY_PAGE_MAX_BYTES}")
    if os.environ.get("PLAY_REAL_REQUIRED") == "1" and doc["source"] != "scryfall":
        problems.append(f"PLAY_REAL_REQUIRED=1 and the cards are stand-ins: {doc['why']}")
    return {"filled": filled, "cards": len(doc["cards"]), "source": doc["source"], "why": doc["why"], "names": len({c["name"] for c in doc["cards"]}), "decks": len(doc["decks"]), "machine_bytes": len(machine), "picture_bytes": pictures,
            "files": len(bundle.files()), "libraries": bundle.versions(), "page_bytes": len(html)}, problems


def restock(play: Path, source: str, states=()) -> dict:
    """Give a playground already built at `play` its other cards ("stand-in" or "scryfall"): the index, `cards.json`, the drawn
    pictures or none, and the list the page carries. The browser tests run their whole sessions on stand-ins this way, so they
    ask Scryfall for nothing and do not fail when it cannot be reached. The filled machines hold the cards they were filled with, so
    they are made again: `states`, as in `offer`."""
    sys.path.insert(0, str(HERE))
    import cards  # noqa: PLC0415
    doc = cards.build(play, source)
    html = (play / "index.html").read_text()
    start = html.index("window.PLAY_CARDS = ") + len("window.PLAY_CARDS = ")
    end = html.index(";</script>", start)
    (play / "index.html").write_text(html[:start] + json.dumps(doc, separators=(",", ":")) + html[end:])
    offer(play, doc, states)
    return doc
