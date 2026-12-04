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

import json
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


def commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except OSError:
        return ""


def main() -> int:
    frames, stats, _ = run_session()
    data = {
        "built": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "commit": commit(),
        "geometry": geometry(),
        "frames": frames,
        "stats": stats,
        "names": NAMES,
        "gates": sorted(board.gates()),
    }
    data["blueprint"], blueprint_problems = blueprint()
    share = data["blueprint"]["share"]
    print("blueprint: " + "; ".join(f"{k} " + ", ".join(f"{v} {lv}" for lv, v in share[k].items()) for k in ("parts", "numbers"))
          + f"; {share['untagged']} numbers without an evidence tag")
    out = ROOT / "demo" / "dist"
    out.mkdir(parents=True, exist_ok=True)
    (out / "trace.json").write_text(json.dumps(data, indent=1))
    html = (ROOT / "demo" / "template.html").read_text().replace("/*__DATA__*/null", json.dumps(data, separators=(",", ":")))
    (out / "index.html").write_text(html)
    print(f"demo: {stats['frames']} frames, {stats['machine_seconds']} s of machine time, "
          f"{stats['picks']} picks ({stats['retries']} retried), catalog matches machine: {stats['catalog_matches_machine']}")
    print(f"wrote {out / 'index.html'}")

    if "--check" in sys.argv:
        problems = list(blueprint_problems)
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
