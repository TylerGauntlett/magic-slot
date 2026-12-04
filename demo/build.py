#!/usr/bin/env python3
"""Build the 3D walk-through of the whole Card Catalog process (ADR-0014).

Drives the machine twin (`simulation/twin`) through a scripted session — intake with a photo per card, a search,
retrieval of a buried card (dig, deliver, restore), one injected missed pick that the controller recovers
from, and the retrieved tray popped open — and records every twin command as a frame. Nothing is drawn that the
twin did not do (ADR-0017 decision 2.4): `--check` fails on a frame that is not a twin command, a twin signal, a
person's action on the twin, or the catalog search. The frames, the wall geometry (taken from the twin's own
parameters, nothing typed here) and each lane's progress are inlined into `demo/template.html`, giving one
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
        "seconds_per_move": P.Params(faults=P.FaultRates()).seconds_per_move,
        "speeds": [P.TRACK_SPEED_MM_S, P.LIFT_SPEED_MM_S],
        "station": list(layout.station),                   # ADR-0013 in the enclosed layout (ADR-0015)
        "enclosure": {"corridor": P.ENCLOSURE_CORRIDOR_MM, "shell": P.ENCLOSURE_SHELL_MM, "base": P.ENCLOSURE_BASE_MM,
                      "tower": P.ENCLOSURE_TOWER_MM, "endcap": P.ENCLOSURE_ENDCAP_MM, "well": P.WELL_X_MM,   # ADR-0016
                      "wall_top": P.POCKET_WALL_TOP_MM, "head_drop": P.HEAD_DROP_MM, "card_gap": P.CARD_CLEARANCE_MM},
        "capacity": P.POCKET_CAPACITY,
        "trays": list(layout.trays),
        "eject": P.TRAY_EJECT_MM,
        "source": "simulation/twin/params.py (all [assumed] until bench results)",
    }


def lanes() -> list[dict]:
    tasks, _ = board.load()
    rows = []
    for lane in sorted(board.lanes()):
        rec = (ROOT / "lanes" / lane / "RECORD.md").read_text()
        status = re.search(r"^Status: (.+)$", rec, re.M)
        mine = [t for t in tasks.values() if t["lane"] == lane]
        summary = re.search(r"## Summary\n\n(.+?)\n\n", rec, re.S)
        rows.append({
            "lane": lane,
            "report": status.group(1) if status else "?",
            "reviewed": board.records().get(lane, False),
            "done": sum(t["status"] == "done" for t in mine),
            "total": sum(t["status"] != "dropped" for t in mine),
            "blocked": sum(t["status"] == "blocked" for t in mine),
            "summary": "" if not summary or summary.group(1).startswith("_") else summary.group(1).strip(),
            "lane_title": (re.search(r"^# .+", (ROOT / "lanes" / lane / "LANE.md").read_text(), re.M) or [""])[0].lstrip("# "),
        })
    return rows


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
        "lanes": lanes(),
        "names": NAMES,
        "gates": sorted(board.gates()),
    }
    out = ROOT / "demo" / "dist"
    out.mkdir(parents=True, exist_ok=True)
    (out / "trace.json").write_text(json.dumps(data, indent=1))
    html = (ROOT / "demo" / "template.html").read_text().replace("/*__DATA__*/null", json.dumps(data, separators=(",", ":")))
    (out / "index.html").write_text(html)
    print(f"demo: {stats['frames']} frames, {stats['machine_seconds']} s of machine time, "
          f"{stats['picks']} picks ({stats['retries']} retried), catalog matches machine: {stats['catalog_matches_machine']}")
    print(f"wrote {out / 'index.html'}")

    if "--check" in sys.argv:
        problems = []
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
