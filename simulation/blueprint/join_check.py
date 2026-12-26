#!/usr/bin/env python3
"""Can a column really go on the way the blueprint shows it? (T-0171, ADR-0027 section 3)

`demo/grow.json` states the person's steps and the poses each piece goes through; the page plays them. This moves cad's
solids through the same poses, against every standing piece that is there at that moment, and reports any that share
volume. Pieces that are meant to bend on the way (a latch, a snap, the rail's leaf) are named in the file's `gives`, each
with its reason and the most it may share; anything else is an interference and fails.

A piece is held to the poses at every `FINE` mm over the last `NEAR` mm of travel and every `COARSE` mm before that.
Geometry only: whether the latch clicks and the rails line up is B-006's to measure. The retriever is parked in the
tower the whole time and is left out: nothing here comes left of the starter's last joint frame.

A tool (`tools` in the file: the printed prop, T-0334) is there only from its first move to the end of its last one. It counts
for every other piece in between, it has to stand on something where it comes to rest, and it has to be gone at the end.

A first build puts the top rail on another way (T-0326): both rail pieces, three joint frames and all they carry go
straight down as one set, with the end cap already standing and no lid or back cover on yet. `FIRST_BUILD` below holds
that way and names the assembly guide's chapter and steps by their titles, because the guide's numbers change whenever a chapter is
added; `guide_step()` looks the number up. The retriever stands in the tower there and counts. Loose wires, the taped
lid sensors and what cad does not draw (the Pi, the pump) are not in it.

    python3 simulation/blueprint/join_check.py          (about 3 minutes; needs cad/requirements.txt)
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT, ROOT / "cad"):
    if str(p) not in sys.path:
        sys.path.append(str(p))

FINE, COARSE, NEAR = 1.0, 10.0, 12.0     # mm
FINE_DEG = 0.25                          # degrees
TOOL_COARSE = 5.0                        # mm between a tool's poses far from its rest: under the prop's 6 mm web, so nothing slips through it
SINK = 0.05                              # mm a tool at rest is pushed down to see what it stands on
EPS = 1e-2                               # mm3: a face lying on a face is not an overlap
GROW = ROOT / "demo" / "grow.json"
GUIDE = ROOT / "release" / "guide" / "ASSEMBLY.md"

# The first build's top rail, as the guide has it. Same shapes as demo/grow.json (poses from the drawn place, `gives`), and:
# `guide` is the title of the guide's step in `chapter`; an id takes along what is `seated_in` it (magnets, sensors); `offset` holds
# some of a move's pieces that far from the rest all the way; `not_yet` is what goes on in a later step. Every other
# instance cad draws stands, so a new part counts until it is named here.
RAIL = ["top_guide_rail", "top_guide_rail_2", "reed_holder0", "reed_holder1", "reed_holder2",
        *(f"keeper_{side}{column}{k}" for side in ("top", "back") for column in range(3) for k in range(2))]
FRAMES = ["frame0", "frame1", "frame2", "strut0", "strut1", "strut2"]
RIGHT = 1.5      # mm the rail may lie too far right in the frames when it lands [assumed: a hand's slip on the ruler, as in finding T-0296]
FIRST_BUILD = {
    "chapter": "Rail onto the wall, lids and back covers",
    "not_yet": ["lid0", "lid1", "lid2", "tower_lid", "cap_lid", "back0", "back1", "back2",
                "reed_lid0", "reed_lid1", "reed_lid2", "reed_tower_lid", "reed_cap_lid"],     # sensors: glued in after the rail
    "steps": [
        {"op": "rail_on", "guide": "Lower the rail and its three frames onto the wall",
         "moves": [{"ids": RAIL + FRAMES, "poses": [[0, 0, 260], [0, 0, 0]]}]},
        {"op": "rail_on_too_far_right", "guide": "Lower the rail and its three frames onto the wall",
         "moves": [{"ids": RAIL + FRAMES, "poses": [[0, 0, 260], [0, 0, 0]], "offset": {"ids": RAIL, "mm": [RIGHT, 0, 0]}}]},
        {"op": "rail_to_the_stop", "guide": "Push the rail toward the lift tower until it stops",
         "moves": [{"ids": RAIL, "poses": [[RIGHT, 0, 0], [0, 0, 0]]}]},
    ],
    "gives": [
        {"moving": "top_guide_rail", "standing": "tower1", "mm3": 5.5,
         "why": "the snap in the lift tower's socket bends and takes the rail's end"},
    ],
}


def plan() -> dict:
    return json.loads(GROW.read_text())


def pose4(p) -> tuple:
    return tuple(p) + (0.0,) * (4 - len(p))


def guide_step(title: str, chapter: str = "") -> str:
    """The number the assembly guide gives the step with this title today, in the chapter with that title."""
    chapter = chapter or FIRST_BUILD["chapter"]
    body = re.findall(rf"^## \d+\. {re.escape(chapter)}\s*$(.*?)(?=^## |\Z)", GUIDE.read_text(), re.M | re.S)
    found = [n for text in body for n in re.findall(rf"^### Step (\d+\.\d+) · {re.escape(title)}\s*$", text, re.M)]
    if len(found) != 1:
        raise ValueError(f"{GUIDE.name} has {len(found)} steps called {title!r} in {chapter!r}: FIRST_BUILD must follow the guide")
    return found[0]


def samples(poses, coarse: float = COARSE) -> list[tuple]:
    """Poses along a path, close together near its end (where the piece meets the wall) and at its start (where it leaves)."""
    poses = [pose4(p) for p in poses]
    legs = list(zip(poses, poses[1:]))
    total = sum(math.dist(a[:3], b[:3]) for a, b in legs)
    out, gone = [poses[0]], 0.0
    for a, b in legs:
        span, s = math.dist(a[:3], b[:3]), 0.0
        turns = max(1, math.ceil(abs(b[3] - a[3]) / FINE_DEG))
        ks = {k / turns for k in range(1, turns + 1)} if span == 0 or a[3] != b[3] else set()
        while span and s < span:
            left = total - gone - s
            s = min(span, s + (FINE if left <= NEAR or gone + s < NEAR else min(coarse, max(FINE, left - NEAR))))
            ks.add(s / span)
        out += [tuple(u + (v - u) * k for u, v in zip(a, b)) for k in sorted(ks)]
        gone += span
    return out


def placed(solid, pose, pivot):
    """A solid at a pose: tilted about the line (x, z) = pivot along y, then moved."""
    from build123d import Axis, Pos
    dx, dy, dz, tilt = pose
    if tilt:
        solid = solid.rotate(Axis((pivot[0], 0, pivot[1]), (0, 1, 0)), -tilt)
    return Pos(dx, dy, dz) * solid


def _box(s):
    b = s.bounding_box()
    return (b.min.X, b.min.Y, b.min.Z, b.max.X, b.max.Y, b.max.Z)


def _near(a, b):
    return all(a[k] < b[k + 3] and b[k] < a[k + 3] for k in range(3))


def _carry(here: dict, drawn: dict, mv: dict, op: str, met: dict, check: bool = True, coarse: float = COARSE) -> None:
    """Take a move's pieces along its poses and leave them at the last. Unless `check` is off, `met` keeps the most each
    piece shares with each standing one: {(moving id, standing id): (mm3, op, pose)}."""
    import assembly
    B, pivot, off = assembly._shell(), mv.get("pivot", [0, 0]), mv.get("offset", {"ids": []})

    def at(i, pose):
        return placed(drawn[i], tuple(p + o for p, o in zip(pose, pose4(off["mm"]))) if i in off["ids"] else pose, pivot)

    rest = {i: s for i, s in here.items() if i not in mv["ids"]}
    boxes = {i: _box(s) for i, s in rest.items()}
    for pose in samples(mv["poses"], coarse) if check else ():
        for i in mv["ids"]:
            s = at(i, pose)
            bb = _box(s)
            for j, bj in boxes.items():
                if _near(bb, bj):
                    v = B._common(s, rest[j])
                    if v > EPS and round(v, 2) > met.get((i, j), (0,))[0]:
                        met[(i, j)] = (round(v, 2), op, tuple(round(q, 2) for q in pose))
    here |= {i: at(i, pose4(mv["poses"][-1])) for i in mv["ids"]}


def _moved(here: dict, drawn: dict, ids) -> list[str]:
    """The ones of `ids` that do not stand where cad draws them."""
    return sorted(i for i in ids if max(abs(a - b) for a, b in zip(_box(here[i]), _box(drawn[i]))) > 1e-3)


def _stands_on(here: dict, i: str) -> list[str]:
    """What piece `i` rests on: the ones it would enter if it sank by SINK."""
    import assembly
    B = assembly._shell()
    sunk = B.Pos(0, 0, -SINK) * here[i]
    return [j for j, s in here.items() if j != i and _near(_box(sunk), _box(s)) and B._common(sunk, s) > EPS]


def sweep(doc: dict | None = None, built=None, only: tuple = ()) -> dict:
    """{(moving id, standing id): (most shared mm3, step, pose)} over every step (or `only` the named ones; the others are
    still carried out, unchecked), `gives` not taken off."""
    import assembly
    doc = doc or plan()
    manifest, solids = built or assembly.build()
    units = {u["id"]: u["instances"] for u in manifest["wall"]["units"]}
    late = {i for uid, ids in units.items() if uid != "starter" for i in ids}
    drawn = {}
    for inst in assembly.static_instances(manifest):
        s = solids.get("@" + inst["id"])
        if s is not None:
            drawn[inst["id"]] = s
    parts = {i["id"]: i["part"] for i in manifest["instances"]}
    tools = {t["id"] for t in doc["tools"]}
    drawn |= {t["id"]: assembly._shell().Pos(*t["stands_mm"]) * solids[parts[t["id"]]] for t in doc["tools"]}
    left = {i: sum(i in mv.get("ids", []) for step in doc["steps"] for mv in step["moves"]) for i in tools}      # moves to come
    first = {}
    for step in doc["steps"]:
        for mv in step["moves"]:
            for i in mv.get("ids", []):
                first.setdefault(i, (mv["poses"][0], mv.get("pivot", [0, 0])))
    here = {i: s for i, s in drawn.items() if i not in late | tools}               # the starter
    here |= {i: placed(drawn[i], pose4(first[i][0]), first[i][1]) for i in units["cap"]}      # and its cap, on its end
    met: dict = {}
    for step in doc["steps"]:
        for mv in step["moves"]:
            if "cover" in mv:                                                       # cad's own verify() checks these poses
                here |= {i["id"]: drawn[i["id"]] for i in manifest["instances"] if mv["cover"] in (i["id"], i.get("seated_in"))}
                continue
            lent = tools & set(mv["ids"])
            _carry(here, drawn, mv, step["op"], met, check=not only or step["op"] in only, coarse=TOOL_COARSE if lent else COARSE)
            for i in lent:
                left[i] -= 1
                if not left[i]:
                    del here[i]                                                     # out, and put away
                elif not _stands_on(here, i):
                    raise ValueError(f"the tool {i} hangs in the air at {mv['poses'][-1]} during {step['op']}")
    missing = late - set(here)
    if missing:
        raise ValueError(f"grow.json never puts these on: {sorted(missing)}")
    moved = _moved(here, drawn, [i for i in (late | set(first)) - tools if i in drawn])
    if moved:
        raise ValueError(f"grow.json does not end at the drawn wall: {moved}")
    return met


def sweep_first_build(doc: dict | None = None, built=None, only: tuple = ()) -> dict:
    """What `sweep()` gives, for the first build's top rail (`FIRST_BUILD`): the set comes down onto everything else cad
    draws, where it stands, less what is `not_yet` on. Every `FINE` mm of the whole way, because the posts pass both levels."""
    import assembly
    import collide
    doc = doc or FIRST_BUILD
    manifest, solids = built or assembly.build()
    host = {i["id"]: i.get("seated_in") for i in manifest["instances"]}

    def with_seated(ids):
        unknown = set(ids) - set(host)
        if unknown:
            raise ValueError(f"cad draws no {sorted(unknown)}: FIRST_BUILD must follow its names")
        return list(ids) + [i for i, h in host.items() if h in ids and i not in ids]

    not_yet = set(with_seated(doc["not_yet"]))
    drawn = {i["id"]: collide._placed_solid(i, manifest, solids) for i in manifest["instances"]
             if i["position_mm"] is not None and i["id"] not in not_yet}
    steps = [(step["op"], {**mv, "ids": with_seated(mv["ids"]),
                           **({"offset": {**mv["offset"], "ids": with_seated(mv["offset"]["ids"])}} if "offset" in mv else {})})
             for step in doc["steps"] for mv in step["moves"]]
    lowered = {i for _, mv in steps for i in mv["ids"]}
    here, met = {i: s for i, s in drawn.items() if i not in lowered}, {}
    for op, mv in steps:
        _carry(here, drawn, mv, op, met, check=not only or op in only, coarse=FINE)
    moved = _moved(here, drawn, lowered)
    if moved:
        raise ValueError(f"FIRST_BUILD does not end at the drawn wall: {moved}")
    return met


def problems(met: dict, doc: dict) -> list[str]:
    allowed = {(g["moving"], g["standing"]): g for g in doc["gives"]}
    out = [f"{i} shares {v} mm3 with {j} during {op} at {pose}" for (i, j), (v, op, pose) in sorted(met.items())
           if v > allowed.get((i, j), {"mm3": 0})["mm3"]]
    out += [f"`gives` names {k[0]} against {k[1]}, which no longer meet: take it out" for k in allowed if k not in met]
    return out


def main() -> int:
    import assembly
    built, bad = assembly.build(), []
    steps = {s["op"]: f"guide step {guide_step(s['guide'])}, {s['op']}" for s in FIRST_BUILD["steps"]}
    for title, doc, run in (("Adding a column", plan(), sweep), ("First build's top rail", FIRST_BUILD, sweep_first_build)):
        met = run(doc, built)
        print(f"{title}:")
        for (i, j), (v, op, pose) in sorted(met.items()):
            print(f"  {steps.get(op, op)}: {i} against {j}: {v} mm3 at most, at {pose}")
        bad += problems(met, doc)
    print("\n".join(["join check FAILED:"] + ["- " + b for b in bad]) if bad else "join check passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
