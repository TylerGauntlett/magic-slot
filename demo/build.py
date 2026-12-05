#!/usr/bin/env python3
"""Build the 3D walk-through of the whole Card Catalog process (ADR-0014).

Drives the machine twin (`simulation/twin`) through a scripted session — intake with a photo per card, a search,
retrieval of a buried card (dig, deliver, restore), one injected missed pick that the controller recovers
from, and the retrieved tray popped open — and records every twin command as a frame. Nothing is drawn that the
twin did not do (ADR-0017 decision 2.4): `--check` fails on a frame that is not a twin command, a twin signal, a
person's action on the twin, or the catalog search. The frames, the wall geometry (taken from the twin's own
parameters, nothing typed here) and the blueprint panel (each lane's deliverable, the shared numbers it owns and
consumes, and how settled every part and number is: read from the lanes' reports, the interface documents and the
CAD lock, see `blueprint()`) are inlined into `demo/template.html`, giving one
self-contained page: `demo/dist/index.html`.

    python3 demo/build.py            # writes demo/dist/index.html and demo/dist/trace.json
    python3 demo/build.py --check    # build, then fail if the trace breaks an invariant (used by CI)

Stdlib only, plus the twin's own imports.
"""
from __future__ import annotations

import csv
import json
import math
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "simulation" / "twin"))
sys.path.insert(0, str(ROOT / "meta"))

import movetime as M  # noqa: E402
import params as P  # noqa: E402
import twin as T  # noqa: E402
import controller as C  # noqa: E402
import board  # noqa: E402

# Stand-in printings for the session. Names only label the cards in the page; the twin never misreads them.
DECK = [
    ("llanowar-elves-m19", "Llanowar Elves (M19)"),
    ("counterspell-mh2", "Counterspell (MH2)"),
    ("sol-ring-cmm", "Sol Ring (CMM)"),
    ("lightning-bolt-2xm", "Lightning Bolt (2XM)"),
    ("swords-to-plowshares-sta", "Swords to Plowshares (STA)"),
    ("cultivate-m21", "Cultivate (M21)"),
    ("arcane-signet-cmr", "Arcane Signet (CMR)"),
    ("rampant-growth-c21", "Rampant Growth (C21)"),
    ("brainstorm-sta", "Brainstorm (STA)"),
    ("path-to-exile-2xm", "Path to Exile (2XM)"),
]
NAMES = dict(DECK)

# Where each intake card is filed: some pockets get several so retrieval has to dig.
FILE_TO = [26, 26, 26, 17, 17, 22, 33, 35, 26, 6]
RETRIEVE = ["llanowar-elves-m19", "cultivate-m21"]       # the first sits under three cards


# Every frame's `op` is one of these. COMMANDS are the firmware commands the twin implements (ICD-03 plus the
# proposed tray release); SIGNALS are readings a real controller also has; PERSON are things a hand does to the
# machine, which the twin models as ground-truth actions; CATALOG is the one step that is not motion at all.
COMMANDS = T.COMMANDS
SIGNALS = {"visible_printing": "photo"}
PERSON = {"load": "load", "push_tray": "close", "pull_tray": "pull"}
CATALOG = {"search"}
OPS = set(COMMANDS) | set(SIGNALS.values()) | set(PERSON.values()) | CATALOG


class Recorder:
    """Wraps a twin's commands, its camera signal and the person's actions, and records the machine state after each."""

    def __init__(self, twin: T.Twin):
        self.t = twin
        self.frames: list[dict] = []
        self.phase = "setup"
        self.note = ""
        for name in COMMANDS:
            self._wrap(name, name)
        for name, op in PERSON.items():
            self._wrap(name, op)
        look = twin.visible_printing

        def visible_printing():
            seen = look()
            if seen:                                   # the camera read a card: by the twin's rules, at the station with the lights on
                self.frame("photo", None, f"Camera reads {NAMES.get(seen, seen)}")
            return seen

        twin.visible_printing = visible_printing

    def _wrap(self, name, op):
        fn = getattr(self.t, name)

        def wrapped(*args, **kwargs):
            before = len(self.t.events)
            out = fn(*args, **kwargs)
            events = [e[0] for e in self.t.events[before:]]
            tray = args[0] if name in PERSON else self.t.at
            self.frame(op, tray, ", ".join(events))
            return out

        setattr(self.t, name, wrapped)

    def frame(self, op, pocket, events=""):
        self.frames.append({
            "i": len(self.frames),
            "clock": round(self.t.clock_s, 1),
            "phase": self.phase,
            "note": self.note,
            "op": op,
            "pocket": pocket,
            "station": self.t.at_station,
            "lit": self.t.lit,
            "down": self.t.down,
            "pump": self.t.pump,
            "held": [c.printing for c in self.t.held],
            "events": events,
            "stacks": {str(p.pocket_id): [c.printing for c in p.stack] for p in self.t.pockets.values() if p.stack},
            "slide": {str(k): v for k, v in self.t.trays.items() if v},      # tray id -> mm out of the front face, from the twin
            "lodged": {str(p.pocket_id): len(p.lodged) for p in self.t.pockets.values() if p.lodged},
        })


def run_session() -> tuple[list[dict], dict, C.Controller]:
    twin = T.Twin(params=P.Params(faults=P.FaultRates(), seed=7, touch_noise_mm=0.0), layout=P.ENCLOSED_LAYOUT)
    feed = next(k for k, v in twin.layout.roles.items() if v == "input")
    twin.pull_tray(feed)                               # before the replay starts: the feed tray is open, hanging off the front edge
    rec = Recorder(twin)
    ctl = C.Controller(twin)
    stats = {"missed_recovered": 0}

    rec.phase, rec.note = "intake", "The feed tray is out, hanging off the front edge. You set a stack of cards on it; nothing to reach into"
    twin.load(ctl.input, [pid for pid, _ in reversed(DECK)])     # bottom first, so DECK[0] is on top
    rec.note = "You push the tray shut; it latches, its switch closes and the machine starts filing"
    twin.push_tray(ctl.input)
    ids = {}
    for n, (printing, dst) in enumerate(zip([pid for pid, _ in DECK], FILE_TO)):
        rec.note = f"Intake {n + 1}/10: pick from the feed tray, photograph over the station, file in pocket {dst}"
        if n == 4:
            rec.phase, rec.note = "fault", "Injected fault: the cup comes up empty. Vacuum says so; the controller retries"
            twin.force_next("missed")
            retries_before = ctl.retries
        ids[printing] = ctl.intake(dst)
        if n == 4:
            stats["missed_recovered"] = ctl.retries - retries_before
            rec.phase = "intake"

    rec.phase, rec.note = "search", "Search the catalog: where is each card of the wanted list?"
    where = {}
    for printing in RETRIEVE:
        row = ctl.db.execute(
            "SELECT p.pocket_id, p.position, (SELECT COUNT(*) FROM placement q WHERE q.pocket_id = p.pocket_id AND q.position > p.position) "
            "FROM placement p WHERE p.card_id = ?", (ids[printing],)).fetchone()
        where[printing] = {"pocket": row[0], "above": row[2]}
    rec.frame("search", None, "; ".join(f"{NAMES[k]}: pocket {v['pocket']}, {v['above']} above" for k, v in where.items()))

    for printing in RETRIEVE:
        w = where[printing]
        rec.phase = "retrieve"
        rec.note = (f"Retrieve {NAMES[printing]} from pocket {w['pocket']}: dig {w['above']} onto scratch, deliver to the retrieved tray, restore"
                    if w["above"] else f"Retrieve {NAMES[printing]}: on top of pocket {w['pocket']}, deliver to the retrieved tray")
        ctl.retrieve(ids[printing])
    rec.note = ("Present the retrieved pile: the head presses the tray's latch release and the eject springs pop the tray "
                f"{P.TRAY_POP_MM:.0f} mm out of the front face (ADR-0016). A twin command now, but mechanically unproven until "
                "the bench measures the release force and the pop. In the MVP you press the tray face yourself")
    ctl.present()
    rec.note = f"You pull the tray out the rest of its {P.TRAY_EJECT_MM:.0f} mm on its runners: the whole pile is outside the machine"
    twin.pull_tray(ctl.output)
    rec.phase, rec.note = "done", "Session over: catalog and machine agree; the retrieved pile is waiting on its tray, outside the machine"
    twin.park()

    cat = __import__("catalog")
    stats.update({
        "frames": len(rec.frames),
        "machine_seconds": round(twin.clock_s),
        "time_by": {kind: round(s, 1) for kind, s in sorted(twin.time_by.items(), key=lambda kv: -kv[1])},
        "picks": ctl.picks,
        "retries": ctl.retries,
        "cards": twin.count(),
        "catalog_matches_machine": not cat.diff(twin, ctl.db) and cat.lost_diff(twin, ctl.db) is None,
        "where": where,
        "output": ctl.output,
        "level_changes": twin.well_trips,
    })
    return rec.frames, stats, ctl


def geometry() -> dict:
    pockets = []
    layout = P.ENCLOSED_LAYOUT
    for p in T.default_pockets(layout=layout, with_station=True):     # the two station positions are drawn, though they are not pockets
        x, y, z = p.bin_xyz
        pockets.append({"id": p.pocket_id, "label": p.label, "role": p.role, "x": x, "y": y, "z": z,
                        "col": p.col, "row": p.row, "level": p.level})
    return {
        "pockets": pockets,
        "pitch": [P.PITCH_X_MM, P.PITCH_Y_MM, P.PITCH_Z_MM],
        "mouth": P.POCKET_MOUTH_MM,
        "card": [63.5, 88.9, P.CARD_THICKNESS_MM],       # design card, ADR-0012 [assumed until B-004]
        "travel": [P.TRAVEL_X_MM, P.TRAVEL_Y_MM, P.TRAVEL_Z_MM],
        "blocks": [P.BLOCKS_WIDE, P.BLOCKS_HIGH, P.POCKET_COLS_PER_BLOCK, P.POCKET_ROWS_PER_BLOCK],
        # Machine time (T-0082): every command is timed by simulation/twin/movetime.py from its distance and these limits,
        # read from simulation/klipper/config/machine.cfg; all [assumed] until B-002 stage 2 (movetime.LIMIT_TAGS)
        "timing": {"accel": M.LIMITS.max_accel, "lift_accel": M.LIMITS.max_z_accel, "touch": M.LIMITS.touch_speed,
                   "photo": M.photo_s(), "grip": M.grip_s(), "release": M.release_s()},
        "speeds": [M.LIMITS.max_velocity, M.LIMITS.max_z_velocity],
        "station": list(layout.station),                   # ADR-0013 in the enclosed layout (ADR-0015)
        "enclosure": {"corridor": P.ENCLOSURE_CORRIDOR_MM, "shell": P.ENCLOSURE_SHELL_MM, "base": P.ENCLOSURE_BASE_MM,
                      "tower": P.ENCLOSURE_TOWER_MM, "endcap": P.ENCLOSURE_ENDCAP_MM, "well": P.WELL_X_MM,   # ADR-0016
                      "wall_top": P.POCKET_WALL_TOP_MM, "head_drop": P.HEAD_DROP_MM, "card_gap": P.CARD_CLEARANCE_MM},
        "capacity": P.POCKET_CAPACITY,
        "trays": list(layout.trays),
        "eject": P.TRAY_EJECT_MM,
        "source": "simulation/twin/params.py (all [assumed] until bench results)",
    }


# ---- the blueprint panel (T-0084, ADR-0017 decision 3) -------------------------------------------------------------
# Each lane's deliverable, the shared numbers it owns and consumes, and how settled every part and number is.
# Values are read at build time from the files that own them; demo/blueprint.json only says where to look.

REPO_URL = "https://github.com/TylerGauntlett/magic-slot/blob/main/"
LEVELS = ("concept", "designed", "proven")


def level_of(tag: str) -> tuple[str, bool]:
    """(fidelity level, has an evidence tag) for one evidence tag as written in the source."""
    t = tag.lower()
    tagged = any(w in t for w in ("assumed", "measured", "verified", "derived", "tyler"))    # Tyler's own statement is its own source
    if re.search(r"measured: b-\d+", t):
        return "proven", True
    if "assumed" in t or not tagged:
        return "concept", tagged
    if "measured" in t or "verified" in t:
        return "designed", True
    return "concept", True                      # derived, with nothing measured or verified behind it


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _plain(text: str) -> str:
    return re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text).replace("**", "").replace("`", "").strip()


def numbers_from_markdown(text: str) -> list[dict]:
    """Every row of every table that has a `Tag` column: the first cell names the number, the tag cell is its evidence."""
    out, header, section = [], None, ""
    for line in text.splitlines():
        if line.startswith("#"):
            section, header = line.lstrip("# ").strip(), None
        elif not line.startswith("|"):
            header = None
        elif header is None:
            cells = _cells(line)
            header = cells if "Tag" in cells else []
        elif header and not set(line) <= set("|-: "):
            cells = _cells(line)
            if len(cells) == len(header):
                tag = cells[header.index("Tag")]
                if tag.lower().startswith("same") and out and out[-1]["section"] == section:
                    tag = out[-1]["tag"]                       # "same": the row above's tag
                value = " · ".join(_plain(c) for h, c in zip(header[1:], cells[1:]) if h != "Tag" and c not in ("", "—"))
                out.append({"name": _plain(cells[0]), "value": value, "tag": _plain(tag), "section": section})
    return out


def numbers_from_thresholds(text: str) -> list[dict]:
    """lanes/qa/thresholds.md: its tagged input table, plus every `TH-` row. The page states that every threshold is
    [assumed] until a bench result exists; that sentence must still be there for the tag to be given."""
    out = numbers_from_markdown(text)
    blanket = "every\nthreshold here is `[assumed]`" in text or "every threshold here is `[assumed]`" in text
    for line in text.splitlines():
        cells = _cells(line) if line.startswith("| TH-") else []
        if len(cells) >= 3:
            out.append({"name": f"{cells[0]}: {_plain(cells[1])}", "value": _plain(cells[2]),
                        "tag": "[assumed] until a bench result (stated at the top of the page)" if blanket else "", "section": "thresholds"})
    return out


def numbers_from_python(text: str, after: str) -> list[dict]:
    out = []
    for line in text[text.index(after):].splitlines():
        m = re.match(r"\s*(\w+)\s*(?::\s*[\w.]+)?\s*=\s*([^#]+?)\s*#\s*(\[[^\]]+\].*)$", line)
        if m:
            out.append({"name": m.group(1), "value": m.group(2), "tag": m.group(3).strip(), "section": after})
    return out


def numbers_from_manifest(text: str) -> list[dict]:
    return [{"name": f"{part} size", "value": " × ".join(f"{v:g}" for v in rec["size_mm"]) + " mm",
             "tag": "[measured: on the built CAD solid; cad/manifest.lock.json, checked by the cad CI job]", "section": "parts"}
            for part, rec in sorted(json.loads(text).items())]


def numbers_from_bom(text: str) -> list[dict]:
    import csv
    rows = list(csv.DictReader(text.splitlines()))
    dates = sorted({r["date_verified"] for r in rows if r.get("date_verified")})
    tag = f"[verified: each row's vendor page (url column), {dates[-1] if dates else 'no date'}]" if rows and all(r.get("url") and r.get("date_verified") for r in rows) else ""
    out = [{"name": "Rows priced", "value": str(len(rows)), "tag": tag, "section": "bom"}]
    for order in sorted({r["order"] for r in rows if r.get("order")}):
        mine = [r for r in rows if r["order"] == order]
        out.append({"name": f"{order}: sum of all its lines", "value": f"${sum(float(r['line_total_usd'] or 0) for r in mine):.2f} over {len(mine)} rows", "tag": tag, "section": "bom"})
    return out


def blueprint() -> tuple[dict, list[str]]:
    """The panel's data and the problems `--check` fails on."""
    cfg = json.loads((ROOT / "demo" / "blueprint.json").read_text())
    all_lanes, problems = sorted(board.lanes()), []
    tasks, _ = board.load()

    # sources of shared numbers: every ICD (owner and consumers from the interfaces index), then the listed files
    sources = []
    index = (ROOT / "docs" / "interfaces" / "README.md").read_text()
    for path in sorted((ROOT / "docs" / "interfaces").glob("ICD-*.md")):
        text, icd = path.read_text(), path.name[:6]
        row = next((_cells(l) for l in index.splitlines() if l.startswith(f"| [{icd}]")), None)
        if row is None:
            problems.append(f"{path.name} is not in docs/interfaces/README.md, so its shared numbers have no owner")
            continue
        owner, consumers = re.findall(r"`(\w+)`", row[2]), re.findall(r"`(\w+)`", row[3])
        stated = re.search(r"Owner(?: lane)?: `(\w+)`", text)
        if stated and owner and stated.group(1) != owner[0]:
            problems.append(f"{path.name} says its owner is {stated.group(1)}; the interfaces index says {owner[0]}")
        sources.append({"id": icd, "title": _plain(row[1]), "path": f"docs/interfaces/{path.name}", "owner": owner[0] if owner else None,
                        "consumers": consumers, "numbers": numbers_from_markdown(text)})
    readers = {"thresholds": numbers_from_thresholds, "cad-manifest": numbers_from_manifest, "bom": numbers_from_bom}
    for src in cfg["number_sources"]:
        path = ROOT / src["path"]
        if not path.exists():
            problems.append(f"blueprint.json names {src['path']}, which does not exist")
            continue
        text = path.read_text()
        numbers = numbers_from_python(text, src["after"]) if src["kind"] == "python" else readers[src["kind"]](text)
        sources.append({"id": path.name, "title": src["title"], "path": src["path"], "owner": src.get("owner"), "consumers": src.get("consumers", []), "numbers": numbers})
    for src in sources:
        if src["owner"] not in all_lanes:
            problems.append(f"shared numbers in {src['path']} have no owner lane (got {src['owner']!r})")
        for lane in src["consumers"]:
            if lane not in all_lanes:
                problems.append(f"{src['path']} lists consumer {lane!r}, which is not a lane")
        for n in src["numbers"]:
            n["level"], n["tagged"] = level_of(n["tag"])
        src["url"] = REPO_URL + src["path"]

    # parts: designed when the named CAD part is in the geometry lock, proven when its bench request says it passed
    lock = json.loads((ROOT / "cad" / "manifest.lock.json").read_text())
    bench = {}
    for path in (ROOT / "human" / "bench").glob("B-*.md"):
        status = re.search(r"Status: ([^\n·]+)", path.read_text())
        bench[path.name[:5]] = status.group(1).strip() if status else "?"
    parts = []
    for part in cfg["parts"]:
        p = dict(part)
        if p["owner"] not in all_lanes:
            problems.append(f"part {p['id']} has no owner lane (got {p['owner']!r})")
        if p["cad"] and p["cad"] not in lock:
            problems.append(f"part {p['id']} names CAD part {p['cad']!r}, which is not in cad/manifest.lock.json")
        if not (ROOT / p["source"]).exists():
            problems.append(f"part {p['id']} names source {p['source']}, which does not exist")
        if p.get("bench") and p["bench"] not in bench:
            problems.append(f"part {p['id']} names bench request {p['bench']}, which does not exist")
        p["bench_status"] = bench.get(p.get("bench"), "")
        p["level"] = "proven" if "pass" in p["bench_status"].lower() else "designed" if p["cad"] in lock else "concept"
        p["size"] = " × ".join(f"{v:g}" for v in lock[p["cad"]]["size_mm"]) + " mm" if p["cad"] in lock else ""
        p["url"], p["drawn"] = REPO_URL + p["source"], p.get("drawn", True)
        parts.append(p)
    named = {p["cad"] for p in parts if p["cad"]} | set(cfg["not_machine_parts"])
    undrawn = sorted(set(lock) - named)          # drawn in cad/ since this table was written: shown on the page, not a failure

    task_url = {path.name[:6]: REPO_URL + f"tasks/{path.name}" for path in (ROOT / "tasks").glob("T-*.md")}
    lanes_out = []
    for lane in all_lanes:
        rec = (ROOT / "lanes" / lane / "RECORD.md").read_text()
        summary = re.search(r"## Summary\n\n(.+?)\n\n", rec, re.S)
        text, origin = (summary.group(1) if summary else ""), f"lanes/{lane}/RECORD.md"
        if not text or text.startswith("_"):     # report not written yet: the lane's charter says what it is for
            scope = re.search(r"## Scope\n\n(.+?)\n\n", (ROOT / "lanes" / lane / "LANE.md").read_text(), re.S)
            text, origin = (scope.group(1) if scope else ""), f"lanes/{lane}/LANE.md"
        text = " ".join(text.split())
        deliverable = re.split(r"(?<=[a-z0-9)])\. (?=[A-Z*])", text)[0].rstrip(".")
        if not deliverable:
            problems.append(f"lane {lane} has no deliverable: neither its report summary nor its charter scope could be read")
        status = re.search(r"^Status: (.+)$", rec, re.M)
        mine = [t for t in tasks.values() if t["lane"] == lane and t["status"] != "dropped"]
        lanes_out.append({
            "lane": lane, "deliverable": deliverable, "deliverable_from": origin,
            "report": status.group(1) if status else "?", "report_url": REPO_URL + f"lanes/{lane}/RECORD.md",
            "reviewed": board.records().get(lane, False),
            "done": sum(t["status"] == "done" for t in mine), "total": len(mine),
            "open": [{"id": t["id"], "title": t["title"], "status": t["status"], "url": task_url.get(t["id"], REPO_URL + "tasks/")} for t in sorted(mine, key=lambda t: t["id"]) if t["status"] != "done"],
            "owns": [s["id"] for s in sources if s["owner"] == lane],
            "consumes": [s["id"] for s in sources if lane in s["consumers"] or (lane == cfg["reconciles_all"] and s["owner"] != lane)],
            "parts": [p["id"] for p in parts if p["owner"] == lane],
        })
    for lane in set(all_lanes) - {l["lane"] for l in lanes_out}:
        problems.append(f"lane {lane} has no entry")

    count = lambda items: {lv: sum(i["level"] == lv for i in items) for lv in LEVELS}
    numbers = [n for s in sources for n in s["numbers"]]
    data = {"levels": cfg["levels"], "lanes": lanes_out, "sources": sources, "parts": parts, "undrawn_cad_parts": undrawn,
            "share": {"parts": count(parts), "numbers": count(numbers), "untagged": sum(not n["tagged"] for n in numbers)},
            }
    return data, problems


# ---------------------------------------------------------------------------------------------------------------------
# The full build (T-0103, ADR-0022): every bought and electrical part, from demo/components.json.

COMPONENTS = ROOT / "demo" / "components.json"
CAD_POSITIONS = ROOT / "demo" / "cad_positions.json"     # generated by demo/cad_sync.py from cad/ (T-0110)
BOM = ROOT / "release" / "bom" / "bom.csv"
TAG = re.compile(r"\[(verified: [^\]]+|measured: B-\d+|assumed)\]")
RIDES = (None, "track", "lift", "reach")
FIDELITY = ("concept", "designed", "proven")
PART_KEYS = {"id", "bom_id", "name", "lane", "category", "shape", "size_mm", "size_tag", "position_mm", "rotation_deg",
             "rides", "connects_to", "fidelity", "source", "replaced_by", "note", "outside"}
FROM_CAD = {"position_mm", "rides", "fidelity"}       # worked out from cad for a part with a "cad" reference (T-0110)
RIDE_OF = {(): None, ("X",): "track", ("X", "Z"): "lift", ("X", "Z", "Y"): "reach"}
TOL_MM = 0.01
PATH_KEYS = {"id", "bom_id", "name", "lane", "category", "kind", "diameter_mm", "size_tag", "points_mm", "closed", "rides",
             "tail", "connects_to", "carries", "fidelity", "source", "replaced_by", "note"}


def bom_rows(path: Path = BOM) -> dict:
    with path.open(newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


def twin_frame() -> dict:
    """The twin values the positions in components.json were worked out from. If one moves, the file is stale."""
    return {"pitch_x": P.PITCH_X_MM, "pitch_y": P.PITCH_Y_MM, "pitch_z": P.PITCH_Z_MM, "corridor": P.ENCLOSURE_CORRIDOR_MM,
            "base": P.ENCLOSURE_BASE_MM, "tower": P.ENCLOSURE_TOWER_MM, "endcap": P.ENCLOSURE_ENDCAP_MM, "well_x": P.WELL_X_MM,
            "blocks_wide": P.BLOCKS_WIDE, "blocks_high": P.BLOCKS_HIGH, "head_drop": P.HEAD_DROP_MM,
            "pocket_wall_top": P.POCKET_WALL_TOP_MM, "card_clearance": P.CARD_CLEARANCE_MM}


def cad_positions() -> dict:
    return json.loads(CAD_POSITIONS.read_text())


def enclosure_box() -> tuple:
    """Outside of the machine in cad's wall frame, as cad draws it: (min, max) per axis."""
    wall = cad_positions()["wall"]
    return tuple((lo, lo + size) for lo, size in zip(wall["origin_to_outside_min_mm"], wall["outside_mm"]))


def frame_problems() -> list:
    """One frame and one depth (T-0110): the page's hand-drawn enclosure is worked out from the twin's numbers, and must
    come out the size cad draws, or the page and cad disagree about where everything is."""
    wall, problems = cad_positions()["wall"], []
    width = P.BLOCKS_WIDE * P.POCKET_COLS_PER_BLOCK * P.PITCH_X_MM + P.ENCLOSURE_TOWER_MM + P.ENCLOSURE_ENDCAP_MM
    depth = P.POCKET_ROWS_PER_BLOCK * P.PITCH_Y_MM + P.ENCLOSURE_CORRIDOR_MM + P.ENCLOSURE_SHELL_MM   # front wall + pockets + corridor
    height = P.ENCLOSURE_BASE_MM + P.BLOCKS_HIGH * P.PITCH_Z_MM + P.ENCLOSURE_SHELL_MM
    for axis, mine, theirs in zip("XYZ", (width, depth, height), wall["outside_mm"]):
        if abs(mine - theirs) > TOL_MM:
            problems.append(f"the page draws the machine {mine:g} mm along {axis}, cad draws it {theirs:g} mm")
    if abs(wall["origin_to_outside_min_mm"][1] + P.ENCLOSURE_SHELL_MM) > TOL_MM:
        problems.append("cad's front face is no longer one shell thickness in front of the pocket block: the page's Y origin moved")
    return problems


def cad_box(ref: str, cad: dict):
    """(box [x0, y0, z0, x1, y1, z1], axis it rides, fidelity) of what cad calls `ref`, or None if cad does not place it."""
    kind, _, name = ref.partition(":")
    if kind == "envelope" and name in cad["envelopes"]:
        env = cad["envelopes"][name]
        return env["box"], env["rides"], "designed"          # drawn in cad/, checked by verify() and the collision sweep
    if kind == "instance" and cad["instances"].get(name, {}).get("box"):
        inst = cad["instances"][name]
        return inst["box"], RIDE_OF.get(tuple(inst["moves_with"] or ())), "designed" if inst["fidelity"] == "designed" else "concept"
    return None


def place_from_cad(doc: dict, cad: dict) -> tuple[list, list]:
    """Fill in position, size, axis and fidelity of every part cad places. Returns (problems, misfits): a problem fails
    the build (the file states something cad does not, or names a box cad has not got); a misfit is a part that does
    not lie inside the box cad gives it, reported on the page like any other conflict."""
    problems, misfits = [], []
    for e in doc["components"] + doc["paths"]:
        ref = (e.get("cad") or {}).get("ref")
        if not ref:
            continue
        if not TAG.search(e["cad"].get("tag", "")):
            problems.append(f"{e['id']}: its placement in cad's box has no evidence tag")
        found = cad_box(ref, cad)
        if found is None:
            problems.append(f"{e['id']}: cad does not place {ref} (demo/cad_positions.json)")
            continue
        box, rides, fidelity = found
        lo, hi = box[:3], box[3:]
        if "points_mm" in e:                             # a run cad gives a box for: every point inside it
            out = [pt for pt in e["points_mm"] if any(pt[k] < lo[k] - TOL_MM or pt[k] > hi[k] + TOL_MM for k in range(3))]
            if out:
                problems.append(f"{e['id']}: points {out} lie outside cad's {ref}")
            stated = {"rides": e.get("rides"), "fidelity": e.get("fidelity")}
            for key, value in (("rides", rides), ("fidelity", fidelity)):
                if stated[key] not in (None, value) and not (key == "rides" and value is None):
                    problems.append(f"{e['id']}: states {key} {stated[key]!r}, cad says {value!r}")
            e["rides"], e["fidelity"] = rides, fidelity
            continue
        if any(e["rotation_deg"]) and None in e["size_mm"]:
            problems.append(f"{e['id']}: a rotated part cannot take its size from cad")
            continue
        size = [hi[k] - lo[k] if v is None else v for k, v in enumerate(e["size_mm"])]
        at, off = e["cad"].get("at", [0.5, 0.5, 0.5]), e["cad"].get("offset_mm", [0.0, 0.0, 0.0])
        pos = [round(lo[k] + at[k] * (hi[k] - lo[k]) + off[k], 3) for k in range(3)]
        for key, value in (("position_mm", pos), ("rides", rides), ("fidelity", fidelity)):
            mine = e.get(key)
            if mine is None:
                continue
            same = all(abs(a - b) <= TOL_MM for a, b in zip(mine, value)) if key == "position_mm" else mine == value
            if not same:
                problems.append(f"{e['id']}: states {key} {mine}, cad says {value} ({ref}); cad's wins: delete the line or change cad")
        e["size_mm"], e["position_mm"], e["rides"], e["fidelity"] = [round(v, 3) for v in size], pos, rides, fidelity
        if e["cad"].get("inside", True):
            half = extents(e)
            out = [f"{'XYZ'[k]} by {max(lo[k] - (pos[k] - half[k]), pos[k] + half[k] - hi[k]):.2f} mm" for k in range(3)
                   if pos[k] - half[k] < lo[k] - TOL_MM or pos[k] + half[k] > hi[k] + TOL_MM]
            if out:
                misfits.append({"id": e["id"], "ref": ref, "what": f"does not fit inside cad's {ref.split(':', 1)[1]} ({', '.join(out)})"})
    for e in doc["components"] + doc["paths"]:
        if not e.get("cad") and e.get("fidelity") == "designed":
            problems.append(f"{e['id']}: 'designed' means its place is drawn in cad/; give it a cad reference or call it concept")
    return problems, misfits


def extents(part: dict) -> list:
    """Half-extents of a part's axis-aligned box in the machine frame, after its (single-axis, 90-degree) rotation."""
    sx, sy, sz = part["size_mm"]
    rx, ry, rz = part["rotation_deg"]
    if abs(rx) % 180 == 90:
        sy, sz = sz, sy
    if abs(ry) % 180 == 90:
        sx, sz = sz, sx
    if abs(rz) % 180 == 90:
        sx, sy = sy, sx
    return [sx / 2, sy / 2, sz / 2]


def check_components(doc: dict, bom: dict) -> list:
    """Problems that fail the build: a malformed entry, a number without an evidence tag, a BOM row nobody accounts for."""
    problems = []
    cats, lane_names = set(doc["categories"]), set(board.lanes())
    ids = [e["id"] for e in doc["components"] + doc["paths"]]
    problems += [f"duplicate id {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    box = enclosure_box()
    for e in doc["components"] + doc["paths"]:
        is_path = "points_mm" in e
        missing = (PATH_KEYS if is_path else PART_KEYS) - set(e)
        if missing:
            problems.append(f"{e.get('id')}: missing {sorted(missing)}")
            continue
        if e["category"] not in cats:
            problems.append(f"{e['id']}: unknown category {e['category']}")
        if e["lane"] not in lane_names:
            problems.append(f"{e['id']}: unknown lane {e['lane']}")
        if e["fidelity"] not in FIDELITY:
            problems.append(f"{e['id']}: fidelity {e['fidelity']}")
        if e["rides"] not in RIDES:
            problems.append(f"{e['id']}: rides {e['rides']}")
        if not TAG.search(e["size_tag"]):
            problems.append(f"{e['id']}: envelope has no evidence tag")
        if not (ROOT / e["source"].split(" ")[0]).exists():
            problems.append(f"{e['id']}: source file {e['source']} does not exist")
        for other in e["connects_to"]:
            if other not in ids:
                problems.append(f"{e['id']}: connects to unknown {other}")
        if is_path:
            if len(e["points_mm"]) < 2 or any(len(p) != 3 for p in e["points_mm"]):
                problems.append(f"{e['id']}: a path needs two or more X, Y, Z points")
            if e["tail"] and (e["tail"]["rides"] not in RIDES[1:] or not 0 < e["tail"]["from"] < len(e["points_mm"])):
                problems.append(f"{e['id']}: bad tail")
            continue
        if e["shape"] not in ("box", "cyl") or len(e["size_mm"]) != 3 or len(e["position_mm"]) != 3:
            problems.append(f"{e['id']}: shape or size")
        if sum(1 for r in e["rotation_deg"] if r) > 1 or any(r % 90 for r in e["rotation_deg"]):
            problems.append(f"{e['id']}: rotate about one axis, in steps of 90 degrees")
        if e["rides"] is None and not e["outside"]:
            half = extents(e)
            for axis, (lo, hi) in enumerate(box):
                if e["position_mm"][axis] - half[axis] < lo - 0.01 or e["position_mm"][axis] + half[axis] > hi + 0.01:
                    problems.append(f"{e['id']}: outside the enclosure along {'XYZ'[axis]}")
    drawn = {e["bom_id"] for e in doc["components"] + doc["paths"] if e.get("bom_id")}
    excluded = {x["bom_id"] for x in doc["excluded"]}
    for x in doc["excluded"]:
        if not x.get("reason"):
            problems.append(f"excluded {x['bom_id']}: no reason")
        if x["bom_id"] not in bom:
            problems.append(f"excluded {x['bom_id']}: not a row of bom.csv")
    problems += [f"{i}: both drawn and excluded" for i in sorted(drawn & excluded)]
    for row_id, row in bom.items():                    # every BOM row is physical: tools and spares are excluded by name
        if row_id not in drawn and row_id not in excluded:
            problems.append(f"BOM row {row_id} ({row['part'][:50]}) is neither in demo/components.json nor in its excluded list")
    stale = {k: (v, twin_frame().get(k)) for k, v in doc["frame"]["assumes"].items() if twin_frame().get(k) != v}
    if stale:
        problems.append(f"components.json was placed against twin values that have changed (file, twin): {stale}")
    return problems


def interferences(doc: dict) -> list:
    """Pairs of part envelopes that overlap at some pose of the three axes. Reported on the page and in the finding,
    never hidden (T-0103). Boxes only, at the ends of each axis; T-0081 replaces this with a check along every move."""
    travel_z = (P.BLOCKS_HIGH - 1) * P.PITCH_Z_MM
    low = -(P.POCKET_MOUTH_MM + P.CARD_CLEARANCE_MM + 0.3)             # cup lip from travel height down to an empty floor
    poses = [(dx, dz, dy) for dx in (0.0, P.TRAVEL_X_MM) for dz in (low, 0.0, travel_z + low, travel_z) for dy in (0.0, -P.PITCH_Y_MM)]
    parts = doc["components"]
    linked = {frozenset((e["id"], o)) for e in parts for o in e["connects_to"]}
    worst = {}
    for dx, dz, dy in poses:
        placed = []
        for e in parts:
            x, y, z = e["position_mm"]
            if e["rides"]:
                x += dx
            if e["rides"] in ("lift", "reach"):
                z += dz
            if e["rides"] == "reach":
                y += dy
            placed.append((e, (x, y, z), extents(e)))
        for i, (a, pa, ha) in enumerate(placed):
            for b, pb, hb in placed[i + 1:]:
                if a["rides"] == b["rides"] and a["rides"] is None and (dx, dz, dy) != poses[0]:
                    continue                                           # two fixed parts: once is enough
                if frozenset((a["id"], b["id"])) in linked:
                    continue
                depth = min(ha[k] + hb[k] - abs(pa[k] - pb[k]) for k in range(3))
                if depth > 0.5 and depth > worst.get((a["id"], b["id"]), (0,))[0]:
                    worst[(a["id"], b["id"])] = (round(depth, 1), {"track_mm": dx, "lift_mm": round(dz, 1), "reach_mm": dy})
    return [{"a": a, "b": b, "overlap_mm": d, "pose": pose} for (a, b), (d, pose) in sorted(worst.items())]


def components() -> tuple[dict, list]:
    doc = json.loads(COMPONENTS.read_text())
    bom = bom_rows()
    cad = cad_positions()
    problems, misfits = place_from_cad(doc, cad)
    problems += check_components(doc, bom) + frame_problems()
    for e in doc["components"] + doc["paths"]:
        e["bom"] = "none" if not e.get("bom_id") else "listed" if e["bom_id"] in bom else "allocated"
    for e in doc["paths"]:
        pts = e["points_mm"] + (e["points_mm"][:1] if e["closed"] else [])
        e["length_mm"] = round(sum(math.dist(a, b) for a, b in zip(pts, pts[1:])))
    doc["interferences"] = interferences(doc) if not problems else []
    doc["misfits"] = misfits
    doc["cad_conflicts"] = cad["conflicts"]            # cad's placeholders in the way of cad's own envelopes (cad_sync.py)
    doc["enclosure"] = enclosure_box()
    doc["pose"] = cad["reference_pose"]["envelope"]     # where the riding parts are given: the page draws them relative to it
    return doc, problems


def commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except OSError:
        return ""


def main() -> int:
    frames, stats, _ = run_session()
    parts, part_problems = components()
    data = {
        "built": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "commit": commit(),
        "geometry": geometry(),
        "frames": frames,
        "stats": stats,
        "components": parts,
        "names": NAMES,
        "gates": sorted(board.gates()),
    }
    data["blueprint"], blueprint_problems = blueprint()
    share = data["blueprint"]["share"]
    # Every part drawn, printed and bought (T-0110): the printed parts the page draws, and every bought part
    drawn = [p for p in data["blueprint"]["parts"] if p["drawn"]] + parts["components"]
    share["parts"] = {lv: sum(p["level"] == lv if "level" in p else p["fidelity"] == lv for p in drawn) for lv in LEVELS}
    print("blueprint: " + "; ".join(f"{k} " + ", ".join(f"{v} {lv}" for lv, v in share[k].items()) for k in ("parts", "numbers"))
          + f"; {share['untagged']} numbers without an evidence tag")
    out = ROOT / "demo" / "dist"
    out.mkdir(parents=True, exist_ok=True)
    (out / "trace.json").write_text(json.dumps(data, indent=1))
    html = (ROOT / "demo" / "template.html").read_text().replace("/*__DATA__*/null", json.dumps(data, separators=(",", ":")))
    (out / "index.html").write_text(html)
    print(f"demo: {stats['frames']} frames, {stats['machine_seconds']} s of machine time, "
          f"{stats['picks']} picks ({stats['retries']} retried), catalog matches machine: {stats['catalog_matches_machine']}")
    print(f"full build: {len(parts['components'])} parts and {len(parts['paths'])} runs drawn, {len(parts['excluded'])} BOM rows excluded, "
          f"{len(parts['interferences'])} envelope overlaps, {len(parts['misfits'])} misfits, {len(parts['cad_conflicts'])} conflicts in cad "
          f"and {len(parts['known_conflicts'])} noted conflicts reported; "
          f"{sum(1 for e in parts['components'] if e.get('cad'))} positions taken from cad")
    print(f"wrote {out / 'index.html'}")

    if "--check" in sys.argv:
        problems = list(part_problems) + list(blueprint_problems)
        if len(data["blueprint"]["lanes"]) != len(board.lanes()):
            problems.append("the blueprint does not list every lane")
        if not stats["catalog_matches_machine"]:
            problems.append("catalog and twin disagree at the end of the session")
        if stats["cards"] != len(DECK):
            problems.append(f"card count {stats['cards']} != {len(DECK)}")
        if stats["missed_recovered"] < 1:
            problems.append("the injected missed pick was not retried")
        delivered = frames[-1]["stacks"].get(str(stats["output"]), [])
        if sorted(delivered) != sorted(RETRIEVE):
            problems.append(f"output pocket holds {delivered}, expected {RETRIEVE}")
        used = {int(k) for f in frames for k in f["stacks"]}
        if used & set(P.ENCLOSED_LAYOUT.station):
            problems.append("a card was filed in a photo-station position")
        if frames[-1]["slide"].get(str(stats["output"])) != P.TRAY_EJECT_MM:
            problems.append("the retrieved tray is not ejected at the end")
        drawn_only = sorted({f["op"] for f in frames} - OPS)
        if drawn_only:
            problems.append(f"frames that are not twin commands, signals or a person's action: {drawn_only}")
        photos = [f for f in frames if f["op"] == "photo"]
        if len(photos) != len(DECK):
            problems.append(f"{len(photos)} photo frames for {len(DECK)} cards")
        if not all(f["station"] and f["lit"] and frames[f["i"] - 2]["op"] == "goto_station" for f in photos):
            problems.append("a photo was taken away from the station, in the dark, or without stopping over the station first")
        pops = [f for f in frames if f["op"] == "tray_release"]
        if len(pops) != 1 or pops[0]["slide"] != {str(stats["output"]): P.TRAY_POP_MM}:
            problems.append("the retrieved tray was not popped by exactly one tray_release command")
        if any(f["slide"] for f in frames if f["op"] in ("touch", "grip", "lift", "release")):
            problems.append("the head worked in a pocket while a tray was open")
        if stats["level_changes"] < 1:
            problems.append("no level change through the well in the session")
        if problems:
            print("demo check FAILED:\n- " + "\n- ".join(problems))
            return 1
        print("demo check passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
