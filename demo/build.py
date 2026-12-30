#!/usr/bin/env python3
"""Build the 3D walk-through of the whole Card Catalog process (ADR-0014).

Drives the machine twin (`simulation/twin`) through a scripted session — intake with a photo per card, a search,
retrieval of a buried card (dig, deliver, restore), one injected missed pick that the controller recovers
from, and the retrieved tray pulled open — and records every twin command as a frame. Nothing is drawn that the
twin did not do (ADR-0017 decision 2.4): `--check` fails on a frame that is not a twin command, a twin signal, a
person's action on the twin, or the catalog search.

The parts are not drawn by hand (ADR-0017 decision 2.1, T-0080): the page draws `assembly.json` and the meshes that
`cad/build.py` writes into `cad/out/blueprint/` (CI: the `blueprint` artifact of the `cad` workflow). Every placed
instance in that manifest is drawn where the manifest puts it, a part without a mesh as a hatched box marked "not
designed yet", and the moving instances follow the axes the manifest names. See `assembly()`.

The frames, the twin's numbers for the motion and the blueprint panel (each lane's deliverable, the shared numbers it owns and
consumes, and how settled every part and number is: read from the lanes' reports, the interface documents and the
CAD lock, see `blueprint()`) are inlined into `demo/template.html`, giving one
self-contained page: `demo/dist/index.html`.

    python3 demo/build.py            # writes demo/dist/index.html and demo/dist/trace.json
    python3 demo/build.py --check    # build, then fail if the trace or the parts break an invariant (used by CI)
    python3 demo/build.py --blueprint DIR    # read assembly.json and meshes/ from DIR (default cad/out/blueprint)
    python3 demo/build.py --collide FILE     # mark the replay's tightest move from the collision sweep's JSON (T-0083)
    python3 demo/build.py --out DIR          # write the page somewhere other than demo/dist (used by the tests)

Stdlib only, plus the twin's own imports. If the blueprint folder is missing it is built with `cad/assembly.py`,
which needs `pip install -r cad/requirements.txt`.
"""
from __future__ import annotations

import base64
import csv
import json
import os
import math
import re
import struct
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "simulation" / "twin"))
sys.path.insert(0, str(ROOT / "meta"))
sys.path.insert(0, str(ROOT / "demo"))

import movetime as M  # noqa: E402
import params as P  # noqa: E402
import twin as T  # noqa: E402
import controller as C  # noqa: E402
import board  # noqa: E402
import stated_once  # noqa: E402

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
FILE_TO = [32, 32, 32, 29, 29, 19, 24, 35, 32, 15]   # ICD-01 section 2's ids, by column (T-0177): the same ten places as before
# The first sits under three cards. The third is on top of pocket 24, in the front row of the top level, and goes to the
# retrieved tray four columns along: a carried move that starts in the front row and changes column, so the replay shows
# the travel rule's draw-back to the rear row before the track moves (ADR-0016 Amendment 1, A2; T-0145).
RETRIEVE = ["llanowar-elves-m19", "cultivate-m21", "arcane-signet-cmr"]


# Every frame's `op` is one of these. COMMANDS are the firmware commands the twin implements (ICD-03 plus the
# proposed tray release); SIGNALS are readings a real controller also has; PERSON are things a hand does to the
# machine, which the twin models as ground-truth actions; CATALOG is the one step that is not motion at all.
COMMANDS = T.COMMANDS
SIGNALS = {"visible_printing": "photo"}
PERSON = {"load": "load", "push_tray": "close", "pull_tray": "pull"}
CATALOG = {"search"}
GROW = json.loads((ROOT / "demo" / "grow.json").read_text())       # how a column goes on (T-0171); join_check.py sweeps the same poses
GROW_OPS = [s["op"] for s in GROW["steps"]]                        # the person's steps while the cover loop is open
OPS = set(COMMANDS) | set(SIGNALS.values()) | set(PERSON.values()) | CATALOG | set(GROW_OPS)


TRAVEL_OPS = ("goto_pocket", "goto_station", "tray_release", "park")   # twin commands that travel at travel height


class Recorder:
    """Wraps a twin's commands, its camera signal and the person's actions, and records the machine state after each."""

    def __init__(self, twin: T.Twin):
        self.t = twin
        self.frames: list[dict] = []
        self.phase = "setup"
        self.note = ""
        self.grow: int | None = None      # how many of grow.json's steps are done; None once the column is on and counted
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
            before, start = len(self.t.events), [self.t.x_mm, self.t.y_mm, self.t.level]
            out = fn(*args, **kwargs)
            events = [e[0] for e in self.t.events[before:]]
            tray = args[0] if name in PERSON else self.t.at
            self.frame(op, tray, ", ".join(events))
            if name == "measure_wall":        # the cart's run to the end cap and back (T-0171): out along the home row to where the switch tripped
                far, level = self.t.wall_travel_mm, self.t.level
                corners = [start, [start[0], 0.0, level], [far, 0.0, level], [self.t.x_mm, 0.0, level]]
                self.frames[-1]["path"] = [[round(x, 3), round(y, 3), lv] for n, (x, y, lv) in enumerate(corners) if n == 0 or corners[n - 1] != [x, y, lv]]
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
            # where the twin says the retriever is, in its motion frame: the collision sweep replays these (T-0081)
            "pose": {"x": round(self.t.x_mm, 3), "y": round(self.t.y_mm, 3), "level": self.t.level, "depth": round(self.t.depth_mm, 3)},
        })
        self.frames[-1]["wall"] = [self.t.wall.columns, self.t.wall_columns]      # columns standing, and what the firmware has counted (0: not)
        if self.grow is not None:
            self.frames[-1]["grow"] = self.grow
        if op in TRAVEL_OPS:      # the corners the twin travelled through, same frame as "pose": the page and the sweep replay them (T-0123)
            self.frames[-1]["path"] = [[round(x, 3), round(y, 3), lv] for x, y, lv in self.t.path]


def wall_facts(twin: T.Twin) -> dict:
    """What the page says about the wall before and after (ADR-0027 section 7): counted by the firmware's rule, not typed."""
    pockets = [p for p in twin.pockets.values() if p.role == "storage"]
    return {"columns": twin.wall_columns, "travel_mm": twin.wall_travel_mm, "pockets": len(pockets),
            "cards": sum(p.capacity for p in pockets), "tag": f"[derived from assumed: {P.POCKET_CAPACITY} cards a pocket]"}


def grow_wall(rec: Recorder) -> tuple[C.Controller, dict]:
    """The first act (T-0171, ADR-0027 section 3 and section 6): the 2 x 2 starter counts itself, a person adds a column,
    the machine counts again and touches the twelve new pockets. The person's steps are grow.json's; the twin's own
    `open_cover` and `add_column` stand behind the first and the last, so nothing moves while the loop is open."""
    twin = rec.t
    rec.phase, rec.grow = "grow", 0
    rec.note = "The starter: a lift tower, two columns and the end cap. The machine homes"
    twin.home()
    rec.note = "It counts its columns: the cart runs right until its switch meets the end cap's striker, and the distance says how many there are"
    twin.measure_wall()
    before = wall_facts(twin)
    rec.note = "In the app you choose Add a column. The retriever parks in the lift tower and holds; the power stays on"
    twin.park()
    first = twin.wall.positions                        # the photo station's two positions have ids but are not pockets
    for n, step in enumerate(GROW["steps"], 1):
        rec.grow, rec.note = n, step["say"]
        seen = len(twin.events)
        if n == 1:
            twin.open_cover()
        if n == len(GROW["steps"]):
            twin.add_column()
        rec.frame(step["op"], None, ", ".join(e[0] for e in twin.events[seen:]))
    rec.note = "The loop is closed again. The machine homes, runs to the end cap in its new place and counts one column more. Nothing is configured by hand"
    ctl = C.Controller(twin)                           # homes and measures
    after = wall_facts(twin)
    new = [p for p in sorted(twin.pockets) if p > first]
    bare = 0
    for n, pid in enumerate(new, 1):
        rec.note = f"New pocket {n} of {len(new)}: the cup comes down on a bare floor, so pocket {pid} is empty and can be used"
        twin.goto_pocket(pid)
        bare += abs(twin.touch()) < P.CARD_THICKNESS_MM / 2
        twin.lift()
    rec.note = f"The wall has {after['columns']} columns now, and room for {after['cards']:,} cards instead of {before['cards']:,}. No card and no pocket number has moved"
    twin.park()
    rec.grow = None
    return ctl, {"before": before, "after": after, "new_pockets": new, "bare": bare, "seconds": round(twin.clock_s), "frames": len(rec.frames)}


def run_session() -> tuple[list[dict], dict, C.Controller]:
    twin = T.Twin(params=P.Params(faults=P.FaultRates(), seed=7, touch_noise_mm=0.0), layout=P.ENCLOSED_LAYOUT, columns=P.COLUMNS_MIN)
    rec = Recorder(twin)
    ctl, grown = grow_wall(rec)
    stats = {"missed_recovered": 0, "wall": grown}
    session_trips = twin.well_trips

    rec.phase, rec.note = "intake", "You pull the feed tray out; it hangs off the front edge"
    twin.pull_tray(ctl.input)

    rec.phase, rec.note = "intake", "The feed tray is out, hanging off the front edge. You set a stack of cards on it; nothing to reach into"
    twin.load(ctl.input, [pid for pid, _ in reversed(DECK)])     # bottom first, so DECK[0] is on top
    rec.note = "You push the tray shut; its magnets pull it home, its switch closes and the machine starts filing"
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
    rec.note = (f"Present the retrieved pile: you pull the retrieved tray by its lip. A magnet pair holds it shut (about 600 g "
                f"to pull [derived, ADR-0016 Amendment 4]); it slides its {P.TRAY_EJECT_MM:.0f} mm out on its runners and the whole "
                "pile is outside the machine. Nothing pops it: no springs, no release by the head")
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
        "level_changes": twin.well_trips - session_trips,
    })
    return rec.frames, stats, ctl


CARRIED = ("phase", "note", "station", "lit", "down", "pump", "held", "stacks", "slide", "lodged", "wall")


def lean_frames(frames: list[dict]) -> list[dict]:
    """The frames as the page carries them: what a frame shares with the one before it is left out, and the page puts it
    back when it starts (T-0171; about 80 kB of the page's budget). trace.json keeps every frame whole."""
    return frames[:1] + [{k: v for k, v in f.items() if k not in CARRIED or v != g[k]} for g, f in zip(frames, frames[1:])]


def kinematics() -> dict:
    """Where the cup is in the manifest's frame, from the twin's numbers (the same expressions as cad/assembly.py).
    The page moves every instance by the cup's displacement from `park_mm` along the axes the manifest names."""
    well = -(P.WELL_TO_FIRST_COLUMN_MM - P.PITCH_X_MM / 2)                 # well centre
    lip = P.POCKET_WALL_TOP_MM + P.CARD_CLEARANCE_MM + 0.3                 # cup lip (top of a held card) when travelling, level 0
    return {
        "park_mm": [round(v, 3) for v in (well, P.REAR_ROW_Y_BIN_MM + P.REACH_HOME_TO_REAR_ROW_MM, lip)],     # the manifest's reference pose
        "travel_lip_mm": round(lip, 3),
        # demo/components.json gives its riding parts at this same pose since T-0110: one frame, one park pose
    }


def geometry() -> dict:
    """The twin's numbers the page needs for the motion and the text. Part geometry is not here: see assembly()."""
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
                      "tower": P.ENCLOSURE_TOWER_MM, "well": P.WELL_X_MM,   # ADR-0016
                      # the end cap as cad draws it (82 mm since T-0191); the twin's ENCLOSURE_ENDCAP_MM is kept beside it,
                      # named as the twin's, until sim follows cad (T-0271)
                      "endcap": drawn_wall()["endcap"], "endcap_twin": P.ENCLOSURE_ENDCAP_MM,
                      "wall_top": P.POCKET_WALL_TOP_MM, "head_drop": P.HEAD_DROP_MM, "card_gap": P.CARD_CLEARANCE_MM},
        "capacity": P.POCKET_CAPACITY,
        "drawn": drawn_wall(),                              # the wall's length, tower, cap and rail pieces as cad draws them
        "trays": list(layout.trays),
        "eject": P.TRAY_EJECT_MM,
        "source": "simulation/twin/params.py (all [assumed] until bench results)",
    }


# ---- the parts: cad's assembly manifest and meshes (T-0079, T-0080, ADR-0017 decision 2.1) ------------------------------
# Nothing about a part's shape or place is typed in this lane. The page gets the manifest as it is, each mesh as its
# raw vertex and index buffers, and three things only this lane knows (demo/blueprint.json): which pieces count as
# covers for the Shell-off view, who owns a part, and which bought parts demo/components.json also places.

ASSEMBLY_DIR = ROOT / "cad" / "out" / "blueprint"
ASSEMBLY_SCHEMA = 1
MODEL_MAX_BYTES = 60_000    # one bought part's mesh (ADR-0026 decision 6): outline and mating features, no threads or lettering
MODELS_MAX_BYTES = 1_500_000   # all bought parts' meshes together
PAGE_MAX_BYTES = 3_000_000  # the whole page, meshes inlined
MESH_TOL_MM = 0.15          # a mesh must fill its part's stated box to this (the meshes are cut at 0.1 mm chord error)


def read_glb(data: bytes) -> dict:
    """One mesh from a binary glTF 2.0 file as cad/assembly.py writes them: positions, triangle indices, base colour."""
    magic, version, total = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF" or version != 2 or total != len(data):
        raise ValueError("not a binary glTF 2.0 file")
    n, kind = struct.unpack_from("<I4s", data, 12)
    if kind != b"JSON":
        raise ValueError("first chunk is not JSON")
    doc = json.loads(data[20:20 + n])
    m, kind = struct.unpack_from("<I4s", data, 20 + n)
    if kind != b"BIN\0":
        raise ValueError("second chunk is not BIN")
    blob = data[28 + n:28 + n + m]
    prim = doc["meshes"][0]["primitives"][0]

    def view(index, component, kind_):
        acc = doc["accessors"][index]
        if acc["componentType"] != component or acc["type"] != kind_:
            raise ValueError(f"accessor {index} is not {kind_} of type {component}")
        bv = doc["bufferViews"][acc["bufferView"]]
        width = 12 if kind_ == "VEC3" else 4
        start = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
        return blob[start:start + acc["count"] * width], acc["count"]

    pos, n_pos = view(prim["attributes"]["POSITION"], 5126, "VEC3")
    idx, n_idx = view(prim["indices"], 5125, "SCALAR")
    material = doc["materials"][prim["material"]]
    return {"positions": pos, "indices": idx, "vertices": n_pos, "triangles": n_idx // 3,
            "colour": material["pbrMetallicRoughness"]["baseColorFactor"]}


PAGE_GRIDS = (200, 100, 50, 20)   # grid lines a millimetre a mesh may be packed on: 0.005 mm first, coarser only for a part too long for it
PAGE_WARN_BYTES = 5 * MODEL_MAX_BYTES   # say it on the pull request while there is still room for a few parts (T-0524)


def page_mesh(mesh: dict) -> dict:
    """A mesh as the page inlines it (T-0524): the file's triangles, in the file's order, on a grid.

    A corner is three 16-bit numbers instead of three 32-bit floats: how many grid lines it stands from `origin`, itself in
    grid lines. The grid is a round fraction of a millimetre and passes through the part's own zero, so a face cad drew at 12.35
    mm stays there and two parts that are flush stay flush. A corner that several faces share is stored once; the page draws every
    triangle flat, so nothing of the look hangs on the copies. Indices take 16 bits where the corners allow it (T-0270).
    `demo/template.html` `meshGeo()` reads this back; `unpack_mesh()` is the same in Python."""
    v = struct.unpack(f"<{len(mesh['positions']) // 4}f", mesh["positions"])
    longest = max(max(v[k::3]) - min(v[k::3]) for k in range(3)) * 1000
    per_mm = next((g for g in PAGE_GRIDS if longest * g <= 0xFFFF - 1), None)       # one line spare: both ends are rounded
    if per_mm is None:
        raise ValueError(f"{longest:.0f} mm long, more than the page's coarsest grid holds ({0xFFFF // PAGE_GRIDS[-1]} mm)")
    on_grid = [round(c * 1000 * per_mm) for c in v]
    origin = [min(on_grid[k::3]) for k in range(3)]
    corners: dict[tuple, int] = {}
    place = [corners.setdefault(c, len(corners)) for c in zip(on_grid[0::3], on_grid[1::3], on_grid[2::3])]
    indices = [place[i] for i in struct.unpack(f"<{len(mesh['indices']) // 4}I", mesh["indices"])]
    bits = 16 if len(corners) <= 0xFFFF else 32
    packed = [c - o for corner in corners for c, o in zip(corner, origin)]
    return {"positions": base64.b64encode(struct.pack(f"<{len(packed)}H", *packed)).decode(), "origin": origin, "per_mm": per_mm,
            "indices": base64.b64encode(struct.pack(f"<{len(indices)}{'H' if bits == 16 else 'I'}", *indices)).decode(),
            "index_bits": bits, "triangles": mesh["triangles"]}


def unpack_mesh(d: dict) -> tuple[list, list]:
    """What the page draws from `page_mesh()`: its corners in mm in the mesh file's axes, and its triangle indices."""
    raw, idx = base64.b64decode(d["positions"]), base64.b64decode(d["indices"])
    v = struct.unpack(f"<{len(raw) // 2}H", raw)
    corners = [tuple((v[i + k] + d["origin"][k]) / d["per_mm"] for k in range(3)) for i in range(0, len(v), 3)]
    return corners, list(struct.unpack(f"<{len(idx) * 8 // d['index_bits']}{'H' if d['index_bits'] == 16 else 'I'}", idx))


def packed_bbox_mm(d: dict) -> list:
    """Bounding box of a mesh as the page draws it, in the manifest's frame (as `mesh_bbox_mm`)."""
    corners, _ = unpack_mesh(d)
    xs, ys, zs = zip(*corners)
    return [[min(xs), -max(zs), min(ys)], [max(xs), -min(zs), max(ys)]]


def page_sizes(html: str, data: dict) -> dict:
    """What the page's bytes are spent on (T-0524): each mesh, and the largest blocks of text beside them."""
    def size(x) -> int:
        return len(json.dumps(x, separators=(",", ":")).encode())
    asm = data["assembly"]
    meshes = {n: size(p["mesh_data"]) for n, p in asm["parts"].items() if p.get("mesh_data")}
    meshes |= {f"{n}/{b}": size(body["mesh_data"]) for n, m in asm.get("loose_models", {}).items() for b, body in m["bodies"].items()}
    text = {k: size(v) for k, v in data.items() if k != "assembly"}
    text["assembly"] = size(asm) - sum(meshes.values())
    total = len(html.encode())
    return {"total": total, "left": PAGE_MAX_BYTES - total, "meshes": meshes, "text": text,
            "page": total - sum(meshes.values()) - sum(text.values())}


def say_sizes(s: dict) -> list:
    """The build's lines on the page's size. On GitHub a page that is filling up is also a warning on the pull request."""
    def top(sizes, n):
        return ", ".join(f"{k} {v:,}" for k, v in sorted(sizes.items(), key=lambda kv: -kv[1])[:n])
    meshes = s["meshes"]
    out = [f"page: {s['total']:,} of {PAGE_MAX_BYTES:,} bytes, {s['left']:,} left (ADR-0026 decision 6); {len(meshes)} meshes "
           f"{sum(meshes.values()):,} (largest {top(meshes, 5)}); data {sum(s['text'].values()):,} ({top(s['text'], 4)}); the page's own code {s['page']:,}"]
    if s["left"] < PAGE_WARN_BYTES:
        out.append(f"{'::warning title=The walk-through is nearly full::' if os.environ.get('GITHUB_ACTIONS') else 'WARNING: '}"
                   f"{s['left']:,} bytes left of the page's {PAGE_MAX_BYTES:,} (ADR-0026 decision 6): make room before the next parts")
    return out


def mesh_bbox_mm(positions: bytes) -> list:
    """Bounding box of a mesh in the manifest's frame: wall (x, y, z) mm = glTF (x, -z, y) * 1000."""
    v = struct.unpack(f"<{len(positions) // 4}f", positions)
    xs, ys, zs = v[0::3], v[1::3], v[2::3]
    return [[min(xs) * 1000, -max(zs) * 1000, min(ys) * 1000], [max(xs) * 1000, -min(zs) * 1000, max(ys) * 1000]]


def ensure_assembly(folder: Path) -> None:
    """Build the manifest and meshes if they are not there (a session or a laptop; CI downloads the artifact)."""
    if (folder / "assembly.json").exists():
        return
    try:
        import build123d  # noqa: F401
    except ImportError:
        sys.exit(f"demo: no {folder / 'assembly.json'}. The page draws cad's parts, so it needs them built first:\n"
                 "  pip install -r cad/requirements.txt && python3 cad/assembly.py\n"
                 "or download the `blueprint` artifact of the cad workflow and pass --blueprint DIR.")
    sys.path.insert(0, str(ROOT / "cad"))
    import assembly as cad_assembly
    print(f"demo: building {folder} with cad/assembly.py (about half a minute)")
    cad_assembly.export(folder)


def models_win(twice: list, parts: dict, by_id: dict) -> None:
    """A part with a model is drawn by the manifest, whatever else names it: a second statement of its place is a
    conflict to list, never a reason to fall back to a box (ADR-0026 decision 4). T-0110 marks who draws a pair
    (`drawn_by`); before it merges no pair carries that key and this changes nothing."""
    for t in twice:
        if t.get("drawn_by") == "component" and parts[by_id[t["instance"]]["part"]].get("model"):
            t["drawn_by"] = "manifest"


MOVED_BY = {"down": "the cup is on a stack (the frame's `down`)", "slide": "a tray's slide out of its bin (the frame's `slide`)",
            "op": "the frame's command (`op`)", "held": "nothing: one stated angle in every frame (`deg`), a lever that rides something (T-0218)"}


def loose_models(folder: Path, models: dict, comps: dict | None) -> tuple[dict, list]:
    """Models of bought parts that only demo/components.json places (ADR-0026 decision 4, T-0133): read their meshes,
    hold each to the size budget and its stated box, and hold every component that names one to the model's outline.
    Returns (models with mesh data, problems)."""
    problems, out = [], {}
    for name, m in models.items():
        if not TAG.search(m.get("evidence", "")) or not (ROOT / m.get("file", "?")).is_file():
            problems.append(f"model {name}: no source file in cad/bought or no evidence tag")
        m = dict(m, bodies={})
        for body, b in (models[name].get("bodies") or {}).items():
            b = dict(b)
            if b["mesh_bytes"] > MODEL_MAX_BYTES:
                problems.append(f"model {name}: its {body} mesh is {b['mesh_bytes']} bytes, over the {MODEL_MAX_BYTES} a bought part may take (ADR-0026 decision 6)")
            path = folder / b["mesh"]
            try:
                mesh = read_glb(path.read_bytes())
            except (OSError, ValueError, KeyError, IndexError, struct.error) as exc:
                problems.append(f"model {name}: {b['mesh']} cannot be read ({exc})")
                continue
            got = mesh_bbox_mm(mesh["positions"])
            if max(abs(g - w) for gs, ws in zip(got, b["bbox_mm"]) for g, w in zip(gs, ws)) > MESH_TOL_MM:
                problems.append(f"model {name}: its {body} mesh spans {[[round(v, 2) for v in c] for c in got]}, the manifest says {b['bbox_mm']}")
            b["mesh_data"] = page_mesh(mesh)
            if max(abs(g - w) for gs, ws in zip(packed_bbox_mm(b["mesh_data"]), b["bbox_mm"]) for g, w in zip(gs, ws)) > MESH_TOL_MM:
                problems.append(f"model {name}: its {body} mesh does not fill its box once packed for the page")
            b["colour"] = mesh["colour"]
            m["bodies"][body] = b
        if "body" not in m["bodies"]:
            problems.append(f"model {name}: no body mesh")
        whole = sum(b["mesh_bytes"] for b in m["bodies"].values())
        if len(m["bodies"]) > 1 and whole > MODEL_MAX_BYTES:              # several bodies are still one bought part (T-0535)
            problems.append(f"model {name}: its {len(m['bodies'])} meshes are {whole} bytes together, over the {MODEL_MAX_BYTES} a bought part may take (ADR-0026 decision 6)")
        out[name] = m
    for e in (comps or {}).get("components", []):
        name = e.get("model")
        if name is None:
            if e.get("moved_by"):
                problems.append(f"{e['id']}: moved_by needs a model with a moving body")
            continue
        m = out.get(name)
        if m is None:
            problems.append(f"{e['id']}: names model {name!r}, which cad/bought does not build (LOOSE in cad/bought/__init__.py)")
            continue
        env, size, spring = m["envelope_mm"], e["size_mm"], "body" in m.get("moves", {})
        if None in size:
            problems.append(f"{e['id']}: a part drawn from a model states its size")
            continue
        # the component's box is the model's outline; a spring's length is where it sits between solid and free
        fixed = 2 if spring else 3
        if any(abs(a - b) > MESH_TOL_MM for a, b in zip(size[:fixed], env[:fixed])):
            problems.append(f"{e['id']}: its box {size} is not model {name}'s outline {env}")
        if spring and not m["moves"]["body"]["solid_mm"] <= size[2] <= m["moves"]["body"]["free_mm"]:
            problems.append(f"{e['id']}: drawn {size[2]} mm long, outside model {name}'s solid and free lengths")
        mb = e.get("moved_by")
        if mb is not None:
            if mb.get("by") not in MOVED_BY or not TAG.search(mb.get("tag", "")):
                problems.append(f"{e['id']}: moved_by must say by one of {sorted(MOVED_BY)} and carry an evidence tag")
            if mb.get("by") == "slide" and not mb.get("tray"):
                problems.append(f"{e['id']}: moved by a tray's slide, but names no tray")
            if mb.get("by") == "op" and mb.get("op") not in COMMANDS:
                problems.append(f"{e['id']}: moved by command {mb.get('op')!r}, which is not a twin command")
            if mb.get("by") == "held":
                lever = m.get("moves", {}).get("lever")
                deg = mb.get("deg")
                if not lever or not isinstance(deg, (int, float)) or not min(lever["pressed_deg"], lever["free_deg"]) <= deg <= max(lever["pressed_deg"], lever["free_deg"]):
                    problems.append(f"{e['id']}: a held lever states its angle `deg`, between pressed and free")
            if spring and mb.get("by") == "down" and not 0 < mb.get("mm", 0) < size[2] - m["moves"]["body"]["solid_mm"]:
                problems.append(f"{e['id']}: a spring moved by the cup needs the plunger's travel in mm, within its room to solid")
    return out, problems


def grow_problems(doc: dict, grow: dict) -> list:
    """Does grow.json put on exactly what cad's manifest says arrives, and end at the wall cad drew? (T-0171) The way
    itself, piece against piece, is simulation/blueprint/join_check.py's."""
    problems, units = [], {u["id"]: u for u in doc["wall"]["units"]}
    tools = {t["id"] for t in grow["tools"]}         # lent to a step and taken away again (T-0334): never a piece of the wall
    late = {i for uid, u in units.items() if uid.startswith("addon-") for i in u["instances"]}
    seated = {i["id"]: i.get("seated_in") for i in doc["instances"]}
    last, first = {}, {}
    for step in grow["steps"]:
        for mv in step["moves"]:
            if "cover" in mv:
                ids, poses = [i for i, s in seated.items() if mv["cover"] in (i, s)], [[0, 0, 0]]
                if not any(i["id"] == mv["cover"] and i.get("comes_off") for i in doc["instances"]):
                    problems.append(f"grow.json: {mv['cover']!r} is not a cover with a way off in the manifest")
            else:
                ids, poses = mv["ids"], mv["poses"]
            for i in ids:
                if i not in seated:
                    problems.append(f"grow.json moves {i!r}, which the manifest does not list")
                if i in last and last[i] != poses[0]:
                    problems.append(f"grow.json: {i} jumps between two moves ({last[i]} to {poses[0]})")
                first.setdefault(i, poses[0])
                last[i] = poses[-1]
    if late - set(last):
        problems.append(f"grow.json never puts these pieces of the column on: {sorted(late - set(last))}")
    problems += [f"grow.json leaves {i} at {p}, not where cad draws it" for i, p in last.items() if any(p) and i not in tools]
    for i in sorted(tools):
        inst = next((k for k in doc["instances"] if k["id"] == i), None)
        used = [s["op"] for s in grow["steps"] if any(i in mv.get("ids", []) for mv in s["moves"])]
        if inst is None or inst["position_mm"] is not None or any(i in u["instances"] for u in units.values()):
            problems.append(f"grow.json calls {i!r} a tool; a tool is in the manifest, without a place and in no unit of the wall")
        elif doc["parts"][inst["part"]]["mesh"] is None:
            problems.append(f"grow.json: the tool {i} has no mesh of cad's to draw")
        if len(used) != 1:
            problems.append(f"grow.json: the tool {i} comes and goes within one step, not in {used}")
        elif min(math.dist(p[:3], (0, 0, 0)) for p in (first[i], last[i])) < 40:      # the 40 mm grow.json's `about` claims
            problems.append(f"grow.json: the tool {i} does not come from outside and go out again")
    problems += [f"grow.json moves {i}, which has no place in the manifest and is not one of its tools" for i in sorted(set(last) - tools)
                 if any(k["id"] == i and k["position_mm"] is None for k in doc["instances"])]
    start = [-doc["wall"]["grows"]["cap_moves_mm_per_column"], 0, 0]
    problems += [f"grow.json: {i} of the end cap does not start on the starter's end ({start})" for i in units["cap"]["instances"] if first.get(i) != start]
    return problems


def assembly(folder: Path = ASSEMBLY_DIR, comps: dict | None = None) -> tuple[dict, list]:
    """The manifest as the page draws it, and the problems `--check` fails on."""
    cfg = json.loads((ROOT / "demo" / "blueprint.json").read_text())
    doc = json.loads((folder / "assembly.json").read_text())
    problems = []
    if doc.get("schema") != ASSEMBLY_SCHEMA or doc.get("units") != "mm":
        return doc, [f"assembly.json is schema {doc.get('schema')} in {doc.get('units')}; this page reads schema {ASSEMBLY_SCHEMA} in mm"]
    parts, placed_by_part = doc["parts"], {}
    ids = [i["id"] for i in doc["instances"]]
    problems += [f"assembly.json: duplicate instance id {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    for inst in doc["instances"]:
        if inst["part"] not in parts:
            problems.append(f"instance {inst['id']} names part {inst['part']!r}, which the manifest does not list")
            continue
        if inst["position_mm"] is not None:
            placed_by_part[inst["part"]] = placed_by_part.get(inst["part"], 0) + 1
        if any(inst["rotation_deg"]):
            problems.append(f"instance {inst['id']} is rotated; the page draws translations only (all were zero at T-0079)")
        for axis in inst["moves_with"] or []:
            if axis not in doc["axes"]:
                problems.append(f"instance {inst['id']} moves with {axis!r}, which is not one of the manifest's axes")
        turns = inst.get("turns")                    # ADR-0026: a shaft, turned by the twin's travel on one axis
        if turns and (turns.get("with") not in doc["axes"] or not turns.get("mm_per_turn") or not any(turns.get("about") or [])
                      or (inst["position_mm"] is not None and not turns.get("through_mm"))):
            problems.append(f"instance {inst['id']} turns, but not with a manifest axis, a travel per turn, a direction and a point on its axis")
    for name, part in parts.items():
        part["instances"] = sum(i["part"] == name for i in doc["instances"])
        part["placed"] = placed_by_part.get(name, 0)
        part["mesh_data"] = None
        if part["fidelity"] not in ("designed", "placeholder"):
            problems.append(f"part {name}: fidelity {part['fidelity']!r} is neither designed nor placeholder")
        model = part.get("model")                    # ADR-0026: a bought part drawn as it really is, from cad/bought
        if model and (part["kind"] != "bought" or part["mesh"] is None or not TAG.search(model.get("evidence", ""))
                      or not (ROOT / model.get("file", "?")).is_file()):
            problems.append(f"part {name} has a model block but is not a bought part with a mesh, a source file and tagged dimensions")
        face = (model or {}).get("face")              # a part that shows something (the screen, T-0145): on one face of its box
        if face:
            env, c, n = model["envelope_mm"], face.get("centre_mm", []), face.get("normal", [])
            on = [k for k in range(3) if n and n[k]]
            if (len(c) != 3 or len(face.get("size_mm", [])) != 2 or len(on) != 1 or not TAG.search(face.get("evidence", ""))
                    or abs(c[on[0]] - (0 if n[on[0]] < 0 else env[on[0]])) > TOL_MM
                    or any(not 0 <= c[k] <= env[k] for k in range(3))):
                problems.append(f"part {name}: its model's face is not a tagged area on one face of the model's box")
        if model and part.get("mesh_bytes", 0) > MODEL_MAX_BYTES:
            problems.append(f"part {name}: its model's mesh is {part['mesh_bytes']} bytes, over the {MODEL_MAX_BYTES} a bought part may take (ADR-0026 decision 6)")
        if part["mesh"] is None:
            if part["fidelity"] == "designed":
                problems.append(f"part {name} is marked designed but has no mesh")
            continue
        path = folder / part["mesh"]
        if not path.exists():
            problems.append(f"part {name}: mesh {part['mesh']} is not in {folder}")
            continue
        try:
            mesh = read_glb(path.read_bytes())
        except (ValueError, KeyError, IndexError, struct.error) as exc:
            problems.append(f"part {name}: {part['mesh']} cannot be read ({exc})")
            continue
        got, want = mesh_bbox_mm(mesh["positions"]), part["bbox_mm"]
        off = max(abs(g - w) for gs, ws in zip(got, want) for g, w in zip(gs, ws))
        if off > MESH_TOL_MM:
            problems.append(f"part {name}: its mesh spans {[[round(v, 2) for v in c] for c in got]}, the manifest says {want}")
        part["mesh_data"] = page_mesh(mesh)
        if max(abs(g - w) for gs, ws in zip(packed_bbox_mm(part["mesh_data"]), want) for g, w in zip(gs, ws)) > MESH_TOL_MM:
            problems.append(f"part {name}: its mesh does not fill its box once packed for the page")
        part["colour"] = mesh["colour"]
    # the pockets the replay files cards in must be the twin's, or the cards would be drawn in the wrong place
    twin_pockets = {p.pocket_id: p for p in T.default_pockets(layout=P.ENCLOSED_LAYOUT, with_station=True)}
    mine = {p["id"]: p for p in doc["pockets"]}
    if set(mine) != set(twin_pockets):
        problems.append(f"manifest and twin disagree on which pockets exist: {sorted(set(mine) ^ set(twin_pockets))}")
    for pid in sorted(set(mine) & set(twin_pockets)):
        t, m = twin_pockets[pid], mine[pid]
        if (t.role, t.level, bool(t.tray)) != (m["role"], m["level"], m["tray"] is not None):
            problems.append(f"pocket {pid}: twin says {(t.role, t.level, bool(t.tray))}, manifest {(m['role'], m['level'], m['tray'] is not None)}")
        if m["tray"] is not None and m["tray"] not in ids:
            problems.append(f"pocket {pid} sits on tray {m['tray']!r}, which is not an instance")
    # what only this lane knows
    doc["covers"] = [n for n in cfg["shell_off_hides"] if n in parts]
    for name in cfg["shell_off_hides"]:
        if name not in parts:
            problems.append(f"blueprint.json shell_off_hides names {name!r}, which is not a part in the manifest")
    # bought parts that cad's manifest and demo/components.json both name (T-0110). A part whose `cad` reference is the
    # manifest instance is drawn by the manifest, with the component's BOM id on its click card. A part placed from a
    # retriever envelope is drawn by the component, and the manifest's older placeholder for it is hidden; if the two
    # cad sources put it in different places, that is listed as a conflict until cad registers the retriever (T-0112).
    comp_by_id = {e["id"]: e for e in (comps or {}).get("components", []) + (comps or {}).get("paths", [])}
    twice = []
    by_id = {i["id"]: i for i in doc["instances"]}
    for inst_id, comp_ids in cfg["same_part"].items():
        for cid in comp_ids:
            if comps is not None and cid not in comp_by_id:
                problems.append(f"blueprint.json same_part names {cid!r}, which is not a part in demo/components.json")
        inst = by_id.get(inst_id)
        if inst is None or inst["position_mm"] is None:
            continue                                    # the manifest does not place it (any more): components.json draws it
        lo, hi = parts[inst["part"]]["bbox_mm"]
        centre = [inst["position_mm"][k] + (lo[k] + hi[k]) / 2 for k in range(3)]
        room = [[inst["position_mm"][k] + v[k] for k in range(3)] for v in (lo, hi)]
        for cid in comp_ids:
            e = comp_by_id.get(cid)
            ref = ((e or {}).get("cad") or {}).get("ref", "")
            if e is not None and "points_mm" in e and ref == f"instance:{inst_id}":
                # a run (a cable chain) inside the room cad gives it (T-0134): the manifest draws the room, the run is drawn
                # inside it, each point placed in that room (T-0475)
                twice.append({"instance": inst_id, "component": cid, "drawn_by": "inside", "ref": ref, "offset_mm": [0.0, 0.0, 0.0],
                              "points": e["cad"].get("points", [0, len(e["points_mm"]) - 1]),
                              "manifest_size_mm": [round(h - l, 1) for l, h in zip(lo, hi)], "component_size_mm": None})
                continue
            if e is None or e.get("position_mm") is None:
                continue
            drawn_by = "manifest" if ref == f"instance:{inst_id}" else "component"
            offset = [round(t - c, 1) for t, c in zip(e["position_mm"], centre)] if drawn_by == "component" else [0.0, 0.0, 0.0]
            # one of several pieces cad gives one room (two wheels in one envelope): centred in it, it is placed there, not
            # stated a second time; how far its outline leaves the room is the misfit check's business (a V-wheel dips into
            # its rail's groove by design)
            inside_box = drawn_by == "component" and all(room[0][k] - TOL_MM <= e["position_mm"][k] <= room[1][k] + TOL_MM
                                                         for k in range(3))
            twice.append({"instance": inst_id, "component": cid, "drawn_by": drawn_by, "ref": ref, "offset_mm": offset,
                          "inside_box": inside_box,
                          "manifest_size_mm": [round(h - l, 1) for l, h in zip(lo, hi)], "component_size_mm": e["size_mm"]})
    doc["same_part"] = twice
    doc["folder"] = str(folder.relative_to(ROOT)) if folder.is_relative_to(ROOT) else str(folder)
    loose, loose_problems = loose_models(folder, doc.get("models") or {}, comps)
    problems += loose_problems
    doc["loose_models"] = loose
    doc["models"] = sorted(n for n, p in parts.items() if p.get("model"))
    doc["model_bytes"] = sum(parts[n].get("mesh_bytes", 0) for n in doc["models"]) + sum(
        b["mesh_bytes"] for m in loose.values() for b in m["bodies"].values())
    if doc["model_bytes"] > MODELS_MAX_BYTES:
        problems.append(f"the bought parts' meshes total {doc['model_bytes']} bytes, over the {MODELS_MAX_BYTES} budget (ADR-0026 decision 6)")
    models_win(twice, parts, by_id)
    return doc, problems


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


def blueprint(asm: dict | None = None, index: str | None = None) -> tuple[dict, list[str]]:
    """The panel's data and the problems `--check` fails on. `asm` is cad's assembly manifest: the part table. `index` is
    the text of the interfaces index, read from docs/interfaces/README.md unless a test plants another."""
    cfg = json.loads((ROOT / "demo" / "blueprint.json").read_text())
    all_lanes, problems = sorted(board.lanes()), []
    tasks, _ = board.load()

    # sources of shared numbers: every ICD (owner and consumers from the interfaces index), then the listed files
    sources = []
    index = (ROOT / "docs" / "interfaces" / "README.md").read_text() if index is None else index
    for path in sorted((ROOT / "docs" / "interfaces").glob("ICD-*.md")):
        text, icd = path.read_text(), path.name[:6]
        rows = [_cells(l) for l in index.splitlines() if l.startswith(f"| [{icd}]")]
        row = rows[0] if rows else None
        if row is None:
            problems.append(f"{path.name} is not in docs/interfaces/README.md, so its shared numbers have no owner")
            continue
        owner, consumers = re.findall(r"`(\w+)`", row[2]), re.findall(r"`(\w+)`", row[3])
        # one source, one owner (T-0504): the first name used to be taken without a word
        if len(rows) > 1:
            problems.append(f"docs/interfaces/README.md has {len(rows)} rows for {path.name}: its shared numbers need one row and one owner")
        if owner and not re.fullmatch(r"`\w+`", row[2].strip()):
            problems.append(f"docs/interfaces/README.md must name exactly one owner for {path.name} (got {row[2].strip()!r})")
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

    # parts: every part in cad's assembly manifest (T-0080). Designed when the manifest says so (drawn in cad/ and
    # passing its checks), proven when the bench request named for its kind says it passed, otherwise concept.
    lock = json.loads((ROOT / "cad" / "manifest.lock.json").read_text())
    bench = {}
    for path in (ROOT / "human" / "bench").glob("B-*.md"):
        status = re.search(r"Status: ([^\n·]+)", path.read_text())
        bench[path.name[:5]] = status.group(1).strip() if status else "?"
    owners, parts = cfg["part_owner"], []
    for name in set(owners["overrides"]) | set(cfg["part_labels"]):
        if asm is not None and name not in asm["parts"]:
            problems.append(f"blueprint.json names part {name!r}, which is not in the assembly manifest")
    for b in cfg["part_bench"].values():
        if b not in bench:
            problems.append(f"blueprint.json names bench request {b}, which does not exist")
    for name, part in sorted((asm or {"parts": {}})["parts"].items()):
        source = part["source"].split(" ")[0]
        p = {"id": name, "label": cfg["part_labels"].get(name) or (part["note"].split(";")[0] if part["note"] else name.replace("_", " ")),
             "kind": part["kind"], "owner": owners["overrides"].get(name, owners[part["fidelity"]]), "source": source,
             "cad": Path(part["print_file"]).stem if part.get("print_file") else None,
             "bench": cfg["part_bench"].get(f"{part['kind']} {part['fidelity']}"),
             "instances": part["instances"], "drawn": part["placed"] > 0}
        if p["owner"] not in all_lanes:
            problems.append(f"part {name} has no owner lane (got {p['owner']!r})")
        if not (ROOT / source).exists():
            problems.append(f"part {name} names source {source}, which does not exist")
        if p["cad"] and p["cad"] not in lock:
            problems.append(f"part {name} names print file {p['cad']!r}, which is not in cad/manifest.lock.json")
        p["bench_status"] = bench.get(p["bench"], "")
        p["level"] = "proven" if "pass" in p["bench_status"].lower() else "designed" if part["fidelity"] == "designed" else "concept"
        lo, hi = part["bbox_mm"]
        p["size"] = " × ".join(f"{h - l:g}" for l, h in zip(lo, hi)) + " mm"
        p["url"] = REPO_URL + source
        parts.append(p)
    named = {p["cad"] for p in parts if p["cad"]} | set(cfg["not_machine_parts"])
    undrawn = sorted(set(lock) - named) if asm is not None else []   # in cad/parts but not in the manifest: shown on the page, not a failure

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
BLUEPRINT = ROOT / "demo" / "blueprint.json"
BOM = ROOT / "release" / "bom" / "bom.csv"
TAG = re.compile(r"\[(verified: [^\]]+|measured: B-\d+|assumed)\]")
RIDES = (None, "track", "lift", "reach")
FIDELITY = ("concept", "designed", "proven")
PART_KEYS = {"id", "bom_id", "name", "lane", "category", "shape", "size_mm", "size_tag", "position_mm", "rotation_deg",
             "rides", "connects_to", "fidelity", "source", "replaced_by", "note", "outside"}
FROM_CAD = {"position_mm", "rides", "fidelity"}       # worked out from cad for a part with a "cad" reference (T-0110)
RIDE_OF = {(): None, ("X",): "track", ("X", "Z"): "lift", ("X", "Z", "Y"): "reach"}
TOL_MM = 0.01
CAD_POSITIONS = ROOT / "demo" / "cad_positions.json"     # generated by demo/cad_sync.py from cad/ (T-0110)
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


def drawn_wall(cad: dict | None = None) -> dict:
    """The wall's length, tower, end cap and rail pieces as cad draws them (T-0271), for the page's text. The twin still
    has its own end cap (`ENCLOSURE_ENDCAP_MM`); nothing on the page that describes the machine takes it from there."""
    cad = cad or cad_positions()
    inst = cad["instances"]
    span = lambda iid: round(inst[iid]["box"][3] - inst[iid]["box"][0], 3)     # noqa: E731
    def pieces(part):
        return sorted([v["box"][0], v["box"][3]] for v in inst.values() if v["part"] in (part, part + "_addon"))
    return {"length": cad["wall"]["outside_mm"][0], "columns": cad["wall"]["blocks_wide"], "tower": span("tower0"),
            "endcap": span("cap0"), "track_rail": pieces("track_rail"), "top_rail": pieces("top_guide_rail"),
            "source": "demo/cad_positions.json (cad/assembly.py)"}


def enclosure_box() -> tuple:
    """Outside of the machine in cad's wall frame, as cad draws it (T-0110): (min, max) per axis."""
    wall = cad_positions()["wall"]
    return tuple((lo, lo + size) for lo, size in zip(wall["origin_to_outside_min_mm"], wall["outside_mm"]))


def stale_against(asm: dict, cad: dict) -> list:
    """demo/cad_positions.json and the manifest the page draws are both cad's; if they disagree, the snapshot is stale."""
    problems = []
    if asm.get("wall") != cad["wall"]:
        problems.append("demo/cad_positions.json has another wall than assembly.json: run python3 demo/cad_sync.py")
    for inst in asm.get("instances", []):
        mine = cad["instances"].get(inst["id"])
        if inst["position_mm"] is None or mine is None or mine["box"] is None:
            continue
        lo = asm["parts"][inst["part"]]["bbox_mm"][0]
        if any(abs(p + l - b) > TOL_MM for p, l, b in zip(inst["position_mm"], lo, mine["box"][:3])):
            problems.append(f"demo/cad_positions.json puts {inst['id']} elsewhere than assembly.json: run python3 demo/cad_sync.py")
    return problems


def cad_box(ref: str, cad: dict):
    """(box [x0, y0, z0, x1, y1, z1], axis it rides, fidelity) of what cad calls `ref`, or None if cad does not place it."""
    kind, _, name = ref.partition(":")
    if kind == "envelope" and name in cad["envelopes"]:
        env = cad["envelopes"][name]
        # drawn in cad/, checked by verify() and the collision sweep. One place has one word (T-0134, judgment call): where
        # cad's manifest registers the same room under an instance, its fidelity is the manifest's, so an envelope cad calls
        # placeholder never makes a part `designed`; sizes inside a designed room may still be [assumed] (the size tag says so)
        # The same room: the instance's box is the envelope's, or (a bought part drawn as its real outline inside the room,
        # T-0151: the coupler) lies inside it on the same centre
        def same_room(box):
            if all(abs(a - b) <= TOL_MM for a, b in zip(box, env["box"])):
                return True
            inside = all(box[k] >= env["box"][k] - TOL_MM and box[k + 3] <= env["box"][k + 3] + TOL_MM for k in range(3))
            return inside and all(abs((box[k] + box[k + 3]) - (env["box"][k] + env["box"][k + 3])) <= 2 * TOL_MM for k in range(3))
        same = [i for i in cad["instances"].values() if i.get("box") and same_room(i["box"])]
        level = "concept" if any(i["fidelity"] != "designed" for i in same) else "designed"
        return env["box"], env["rides"], level
    if kind == "instance" and (cad["instances"].get(name) or {}).get("box"):
        inst = cad["instances"][name]
        return inst["box"], RIDE_OF.get(tuple(inst["moves_with"] or ())), "designed" if inst["fidelity"] == "designed" else "concept"
    return None


def in_box(how: dict, lo: list, hi: list, half=(0.0, 0.0, 0.0)) -> list:
    """Where a part (its centre; `half` its half extents) or a point of a run lies in cad's box, by its own words (T-0475): `at`, a
    fraction of the box, or `flush` on an axis, its low (-1) or high (1) side on the box's; then `offset_mm`."""
    at, flush, off = how.get("at", [0.5] * 3), how.get("flush", [0] * 3), how.get("offset_mm", [0.0] * 3)
    base = [{-1: lo[k] + half[k], 0: lo[k] + at[k] * (hi[k] - lo[k]), 1: hi[k] - half[k]}[flush[k]] for k in range(3)]
    return [round(base[k] + off[k], 3) for k in range(3)]


def place_from_cad(doc: dict, cad: dict) -> tuple[list, list]:
    """Fill in position, size, axis and fidelity of every part cad places (T-0110). Returns (problems, misfits): a problem
    fails the build (the file states something cad does not, or names a box cad has not got); a misfit is a part that
    does not lie inside the box cad gives it, reported on the page like any other conflict. No position of such a part is typed
    in the inventory, not even cad's own value (T-0475)."""
    problems, misfits = stated_once.typed_twice(doc, json.loads(BLUEPRINT.read_text())["same_part"]), []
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
        if "points_mm" in e:                             # a run cad gives a box for: every point inside it, or the
            n = len(e["points_mm"])                      # stated stretch `points` [first, last]; the rest is the run's
            first, last = e["cad"].get("points", [0, n - 1])     # feed and lead, stated here and nowhere else (T-0134)
            if not 0 <= first < last < n:
                problems.append(f"{e['id']}: cad points {[first, last]} is not a stretch of its {n} points")
                continue
            # each point says where in the room it lies; one typed in the wall frame was refused above and is only held to the room
            e["points_mm"] = [in_box(p, lo, hi) if isinstance(p, dict) and first <= i <= last else p for i, p in enumerate(e["points_mm"])]
            loose = [i for i, p in enumerate(e["points_mm"]) if isinstance(p, dict)]
            if loose:
                problems.append(f"{e['id']}: points {loose} say where in a room of cad's they lie, but are not in the stretch {[first, last]}")
                continue
            out = [pt for pt in e["points_mm"][first:last + 1] if any(pt[k] < lo[k] - TOL_MM or pt[k] > hi[k] + TOL_MM for k in range(3))]
            if out:
                problems.append(f"{e['id']}: points {out} lie outside cad's {ref}")
            if e.get("fidelity") not in (None, fidelity):
                problems.append(f"{e['id']}: states fidelity {e['fidelity']!r}, cad says {fidelity!r}")
            e["fidelity"] = fidelity
            continue
        if any(e["rotation_deg"]) and None in e["size_mm"]:
            problems.append(f"{e['id']}: a rotated part cannot take its size from cad")
            continue
        size = [hi[k] - lo[k] if v is None else v for k, v in enumerate(e["size_mm"])]
        pos = in_box(e["cad"], lo, hi, extents(dict(e, size_mm=size)))
        for key, value in (("rides", rides), ("fidelity", fidelity)):         # a position is refused above, whatever it says
            mine = e.get(key)
            if mine is None:
                continue
            if mine != value:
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


VERIFIED_ANY = re.compile(r"\[verified\b[^\]]*\]")
VERIFIED_FORM = re.compile(r"\[verified: https?://[^\s,\]]+, (\d{4}-\d{2}-\d{2})\]")
LEADING_TAG = re.compile(r"\[(verified: https?://[^\s,\]]+, \d{4}-\d{2}-\d{2}|measured: B-\d+|assumed)\]")


def strings(node, where=""):
    """Every string in a JSON tree, with where it is."""
    if isinstance(node, str):
        yield where, node
    elif isinstance(node, dict):
        for k, v in node.items():
            yield from strings(v, f"{where}.{k}" if where else k)
    elif isinstance(node, list):
        for k, v in enumerate(node):
            yield from strings(v, f"{where}[{k}]")


def tag_problems(doc: dict, today: str | None = None) -> list:
    """Evidence tags mean what CLAUDE.md says (T-0111). Every `[verified …]` anywhere in the inventory cites a web page and
    the date it was read, `[verified: <url>, <YYYY-MM-DD>]`, never a repo file, an ADR or 'by name'; a figure resting on
    anything else is `[assumed]`. Every envelope's size_tag opens with its tag, so the page and the counts can read it.
    Whether the URL is for that exact part is the author's honesty and the reviewer's check: a size borrowed from a
    similar part is `[assumed]` with the part named in prose."""
    import datetime
    today = today or datetime.date.today().isoformat()
    problems = []
    for where, text in strings(doc):
        for m in VERIFIED_ANY.finditer(text):
            form = VERIFIED_FORM.fullmatch(m.group(0))
            if not form:
                problems.append(f"{where}: {m.group(0)[:70]!r} is not [verified: <url>, <YYYY-MM-DD>]; cite the page or call it [assumed]")
            elif form.group(1) > today:
                problems.append(f"{where}: verified on {form.group(1)}, a date still to come")
    for e in doc["components"] + doc["paths"]:
        if not LEADING_TAG.match(e.get("size_tag", "")):
            problems.append(f"{e['id']}: size_tag must open with its evidence tag ([verified: <url>, <date>], [measured: B-xxx] or [assumed])")
    return problems


def tag_counts(doc: dict) -> dict:
    """How many envelopes rest on a looked-up page, a bench measurement, or an assumption (by each size_tag's opening tag)."""
    out = {"verified": 0, "measured": 0, "assumed": 0}
    for e in doc["components"] + doc["paths"]:
        m = LEADING_TAG.match(e.get("size_tag", ""))
        if m:
            out[m.group(1).split(":")[0]] += 1
    return out


def check_components(doc: dict, bom: dict) -> list:
    """Problems that fail the build: a malformed entry, a number without an evidence tag, a BOM row nobody accounts for."""
    problems = tag_problems(doc)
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
        # a part cad's manifest places as an instance is held by cad's own checks; the screen and its frame stand proud of
        # the wall's outside box by design (ADR-0025, T-0144), which is the bins' outside and not the machine's (T-0145)
        on_face = (e.get("cad") or {}).get("ref", "").startswith("instance:") and e["position_mm"][1] - extents(e)[1] < box[1][0]
        if e["rides"] is None and not e["outside"] and not on_face:
            half = extents(e)
            for axis, (lo, hi) in enumerate(box):
                if e["position_mm"][axis] - half[axis] < lo - 0.01 or e["position_mm"][axis] + half[axis] > hi + 0.01:
                    problems.append(f"{e['id']}: outside the enclosure along {'XYZ'[axis]}")
    for c in doc["known_conflicts"]:                    # a conflict about a part that is gone is a false statement (T-0218)
        if not c.get("parts") or not c.get("what"):
            problems.append(f"known conflict {c}: names no part or does not say what")
        problems += [f"known conflict names {p!r}, which is no component" for p in c.get("parts", []) if p not in ids]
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


def interferences(doc: dict, pieces: dict | None = None) -> list:
    """Pairs of part envelopes that overlap at some pose of the three axes. Reported on the page and in the finding,
    never hidden (T-0103). Boxes only, at the ends of each axis; T-0081 replaces this with a check along every move."""
    travel_z = (P.BLOCKS_HIGH - 1) * P.PITCH_Z_MM
    low = -(P.POCKET_MOUTH_MM + P.CARD_CLEARANCE_MM + 0.3)             # cup lip from travel height down to an empty floor
    poses = [(dx, dz, dy) for dx in (0.0, P.TRAVEL_X_MM) for dz in (low, 0.0, travel_z + low, travel_z) for dy in (0.0, -P.PITCH_Y_MM)]
    parts = doc["components"]
    pieces = pieces or {}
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
            # a fixed part cad builds from straight pieces (the display cable, T-0145) is checked piece by piece
            boxes = [([(b[k] + b[k + 3]) / 2 for k in range(3)], [(b[k + 3] - b[k]) / 2 for k in range(3)])
                     for b in pieces.get(e["id"], [])] if not e["rides"] else []
            placed.append((e, boxes or [((x, y, z), extents(e))]))
        for i, (a, ba) in enumerate(placed):
            for b, bb in placed[i + 1:]:
                if a["rides"] == b["rides"] and a["rides"] is None and (dx, dz, dy) != poses[0]:
                    continue                                           # two fixed parts: once is enough
                if frozenset((a["id"], b["id"])) in linked:
                    continue
                depth = max(min(ha[k] + hb[k] - abs(pa[k] - pb[k]) for k in range(3)) for pa, ha in ba for pb, hb in bb)
                if depth > 0.5 and depth > worst.get((a["id"], b["id"]), (0,))[0]:
                    worst[(a["id"], b["id"])] = (round(depth, 1), {"track_mm": dx, "lift_mm": round(dz, 1), "reach_mm": dy})
    return [{"a": a, "b": b, "overlap_mm": d, "pose": pose} for (a, b), (d, pose) in sorted(worst.items())]


def components() -> tuple[dict, list]:
    doc = json.loads(COMPONENTS.read_text())
    bom = bom_rows()
    cad = cad_positions()
    problems, misfits = place_from_cad(doc, cad)
    problems += check_components(doc, bom)
    for e in doc["components"] + doc["paths"]:
        e["bom"] = "none" if not e.get("bom_id") else "listed" if e["bom_id"] in bom else "allocated"
    for e in doc["paths"]:
        pts = e["points_mm"] + (e["points_mm"][:1] if e["closed"] else [])
        e["length_mm"] = round(sum(math.dist(a, b) for a, b in zip(pts, pts[1:])))
    pieces = {e["id"]: cad["instances"][e["cad"]["ref"][9:]]["pieces"] for e in doc["components"]
              if (e.get("cad") or {}).get("ref", "").startswith("instance:") and cad["instances"].get(e["cad"]["ref"][9:], {}).get("pieces")}
    doc["interferences"] = interferences(doc, pieces) if not problems else []
    doc["misfits"] = misfits
    doc["cad_conflicts"] = cad["conflicts"]            # the collision sweep's accepted exceptions, copied by cad_sync.py (T-0271)
    doc["enclosure"] = enclosure_box()
    return doc, problems


def template_problems(text: str) -> list:
    """The page must not carry part geometry of its own (T-0080): every solid it builds takes its size from the data.
    Fails on a box, cylinder, extrusion or shape built from typed numbers, and on a look-up of a part by its name."""
    problems = []
    for m in re.finditer(r"new THREE\.(Box|Cylinder|Cone|Extrude|Shape|Sphere)Geometry\(([^;]*?)\)[,;) ]", text):
        typed = [n for n in re.findall(r"(?<![\w.])\d+(?:\.\d+)?", m.group(2)) if float(n) > 2 and n not in ("20", "32")]   # halves and facet counts
        if typed:
            problems.append(f"template.html builds a {m.group(1)} from typed numbers {typed}: sizes come from assembly.json or components.json")
    for name in re.findall(r"""A\.parts(?:\.|\[["'])(\w+)""", text):
        problems.append(f"template.html looks up the part {name!r} by name: it must draw whatever the manifest lists")
    return problems


def clearance(path: Path) -> dict | None:
    """The collision sweep's result (simulation/blueprint/collide.py --json), for the page: the smallest clearance per
    move class and the replay's tightest move with its frame, which the page marks (T-0083). None if there is no file."""
    if not path.exists():
        print(f"demo: no {path}; the page will not mark the tightest move")
        return None
    c = json.loads(path.read_text())
    trace = [r for r in c.get("closest_by_class_and_envelope", []) if r.get("source") == "trace"]
    tight = min(trace, key=lambda r: r["mm"]) if trace else None
    if tight:
        m = re.match(r"frame (\d+)", tight["move"])
        tight = dict(tight, frame=int(m.group(1))) if m else None
    return {"by_class": c.get("closest_by_class", {}), "interferences": len(c.get("interferences", [])), "tightest": tight}


def commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except OSError:
        return ""


def main() -> int:
    folder = Path(sys.argv[sys.argv.index("--blueprint") + 1]).resolve() if "--blueprint" in sys.argv else ASSEMBLY_DIR
    ensure_assembly(folder)
    frames, stats, _ = run_session()
    parts, part_problems = components()
    asm, asm_problems = assembly(folder, parts)
    data = {
        "built": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "commit": commit(),
        "geometry": geometry(),
        "kinematics": kinematics(),
        "assembly": asm,
        "frames": frames,
        "stats": stats,
        "components": parts,
        "names": NAMES,
        "grow": GROW["steps"],
        "grow_tools": GROW["tools"],
        "gates": sorted(board.gates()),
    }
    if "--collide" in sys.argv:
        data["clearance"] = clearance(Path(sys.argv[sys.argv.index("--collide") + 1]))
    data["blueprint"], blueprint_problems = blueprint(asm)
    share = data["blueprint"]["share"]
    # every part on the page (T-0110): the manifest's parts, and every bought part the manifest does not draw for it
    by_manifest = {t["component"] for t in asm.get("same_part", []) if t["drawn_by"] == "manifest"}
    for e in parts["components"]:
        if e["id"] not in by_manifest:
            share["parts"][e["fidelity"]] = share["parts"].get(e["fidelity"], 0) + 1
    hidden = {t["instance"] for t in asm.get("same_part", []) if t["drawn_by"] == "component"}
    for name in {i["part"] for i in asm["instances"] if i["id"] in hidden}:
        if all(i["id"] in hidden for i in asm["instances"] if i["part"] == name):      # none of its instances is drawn
            level = next(p["level"] for p in data["blueprint"]["parts"] if p["id"] == name)
            share["parts"][level] -= 1
    print("blueprint: " + "; ".join(f"{k} " + ", ".join(f"{v} {lv}" for lv, v in share[k].items()) for k in ("parts", "numbers"))
          + f"; {share['untagged']} numbers without an evidence tag")
    out = Path(sys.argv[sys.argv.index("--out") + 1]).resolve() if "--out" in sys.argv else ROOT / "demo" / "dist"
    out.mkdir(parents=True, exist_ok=True)
    lean = dict(data, assembly={k: v for k, v in asm.items() if k != "parts"} | {
        "parts": {n: {k: v for k, v in part.items() if k != "mesh_data"} for n, part in asm["parts"].items()},
        "loose_models": {n: dict(m, bodies={b: {k: v for k, v in body.items() if k != "mesh_data"} for b, body in m["bodies"].items()})
                         for n, m in asm.get("loose_models", {}).items()}})
    (out / "trace.json").write_text(json.dumps(lean, indent=1))        # everything on the page but the mesh buffers
    html = (ROOT / "demo" / "template.html").read_text().replace("/*__DATA__*/null", json.dumps(dict(data, frames=lean_frames(frames)), separators=(",", ":")))
    (out / "index.html").write_text(html)
    print(f"demo: {stats['frames']} frames, {stats['machine_seconds']} s of machine time, "
          f"{stats['picks']} picks ({stats['retries']} retried), catalog matches machine: {stats['catalog_matches_machine']}")
    print(f"full build: {len(parts['components'])} parts and {len(parts['paths'])} runs drawn, {len(parts['excluded'])} BOM rows excluded, "
          f"{len(parts['interferences'])} envelope overlaps, {len(parts['misfits'])} misfits, {len(parts['cad_conflicts'])} conflicts in cad "
          f"and {len(parts['known_conflicts'])} noted conflicts reported; {sum(1 for e in parts['components'] if e.get('cad'))} positions taken from cad; "
          f"envelopes {', '.join(f'{v} {k}' for k, v in tag_counts(parts).items())} (T-0111)")
    t = asm.get("totals", {})
    print(f"parts: {t.get('instances')} instances of {t.get('parts')} parts from {asm.get('folder')} ({t.get('instances_designed')} designed, "
          f"{t.get('instances_placeholder')} not designed yet, {t.get('instances_not_placed')} of those not placed), {t.get('mesh_files')} meshes; "
          f"{sum(t['drawn_by'] != 'inside' for t in asm.get('same_part', []))} bought parts named by both, drawn once; "
          f"{sum(t['drawn_by'] == 'inside' for t in asm.get('same_part', []))} runs drawn inside cad's room for them; "
          f"{sum(1 for t in asm.get('same_part', []) if t['drawn_by'] != 'inside' and not t.get('inside_box') and any(abs(v) > 0.05 for v in t['offset_mm']))} "
          f"drawn away from cad's place")
    sizes = page_sizes(html, dict(data, frames=lean_frames(frames)))
    print(f"wrote {out / 'index.html'} ({sizes['total'] / 1e6:.2f} MB)")
    print("\n".join(say_sizes(sizes)))

    # The playground (demo/play): the same picture, driven by the service on the twin in the visitor's browser.
    play_problems = []
    if "--no-play" not in sys.argv:
        sys.path.insert(0, str(ROOT / "demo" / "play"))
        import playground as play  # noqa: PLC0415
        lacking = play.missing()
        if lacking:
            why = f"playground not built: it needs {', '.join(lacking)} (pip install -r demo/play/requirements.txt)"
            print(why)
            if os.environ.get("PLAY_REQUIRED"):
                play_problems.append(why)
        else:
            built, play_problems = play.build(out / "play", dict(data, frames=lean_frames(frames)), (ROOT / "demo" / "template.html").read_text())
            what = (f"{built['cards']} real printings of {built['names']} cards (Scryfall's data; no picture stored)" if built["source"] == "scryfall" else
                    f"{built['cards']} STAND-IN cards, not real printings ({built['why']}; {built['picture_bytes'] / 1e6:.1f} MB of drawn pictures)")
            print(f"playground: {what} and {built['decks']} decks, "
                  f"machine.zip {built['machine_bytes'] / 1e6:.2f} MB ({built['files']} of the repository's files; "
                  f"{', '.join(f'{k} {v}' for k, v in built['libraries'].items())}), page {built['page_bytes'] / 1e6:.2f} MB; wrote {out / 'play' / 'index.html'}")
            print("filled machines: " + "; ".join(f"{m['title']}, {m['bytes'] / 1e6:.2f} MB, filed in {m['seconds']} s ({m['machine_hours']} h of the "
                                                  f"machine's time)" for m in built["filled"]))

    if "--check" in sys.argv:
        problems = list(part_problems) + list(asm_problems) + list(blueprint_problems) + stale_against(asm, cad_positions())
        problems += play_problems
        problems += template_problems((ROOT / "demo" / "template.html").read_text())
        if sizes["left"] < 0:
            problems.append(f"the page is {sizes['total']} bytes, over the {PAGE_MAX_BYTES} budget (ADR-0026 decision 6)")
        if len(data["blueprint"]["lanes"]) != len(board.lanes()):
            problems.append("the blueprint does not list every lane")
        if not stats["catalog_matches_machine"]:
            problems.append("catalog and twin disagree at the end of the session")
        if stats["cards"] != len(DECK):
            problems.append(f"card count {stats['cards']} != {len(DECK)}")
        problems += grow_problems(asm, GROW)
        w = stats["wall"]
        if [w["before"]["columns"], w["after"]["columns"]] != [P.COLUMNS_MIN, asm["wall"]["blocks_wide"]]:
            problems.append(f"the replay counts {w['before']['columns']} columns, then {w['after']['columns']}; the drawn wall is a starter of "
                            f"{P.COLUMNS_MIN} grown to {asm['wall']['blocks_wide']}")
        if w["bare"] != len(w["new_pockets"]) or w["bare"] != P.POSITIONS_PER_COLUMN:
            problems.append(f"{w['bare']} of {len(w['new_pockets'])} new pockets were found bare")
        if any(f["op"] in COMMANDS for f in frames if 0 < f.get("grow", 0) < len(GROW_OPS)):
            problems.append("the machine moved while a person had the end cap off")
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
        pulls = [f for f in frames if f["op"] == "pull" and f["slide"].get(str(stats["output"])) == P.TRAY_EJECT_MM]
        if len(pulls) != 1 or any(f["op"] == "tray_release" for f in frames):
            problems.append("the retrieved tray was not pulled out by a person exactly once, or the head released a tray (ADR-0016 Amendment 4: no pop)")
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
