#!/usr/bin/env python3
"""Can a column really go on the way the blueprint shows it? (T-0171, ADR-0027 section 3)

`demo/grow.json` states the person's steps and the poses each piece goes through; the page plays them. This moves cad's
solids through the same poses, against every standing piece that is there at that moment, and reports any that share
volume. Pieces that are meant to bend on the way (a latch, a snap, the rail's leaf) are named in the file's `gives`, each
with its reason and the most it may share; anything else is an interference and fails.

A piece is held to the poses at every `FINE` mm over the last `NEAR` mm of travel and every `COARSE` mm before that.
Geometry only: whether the latch clicks and the rails line up is B-006's to measure. The retriever is parked in the
tower the whole time and is left out: nothing here comes left of the starter's last joint frame.

    python3 simulation/blueprint/join_check.py          (about 2 minutes; needs cad/requirements.txt)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT, ROOT / "cad"):
    if str(p) not in sys.path:
        sys.path.append(str(p))

FINE, COARSE, NEAR = 1.0, 10.0, 12.0     # mm
FINE_DEG = 0.25                          # degrees
EPS = 1e-2                               # mm3: a face lying on a face is not an overlap
GROW = ROOT / "demo" / "grow.json"


def plan() -> dict:
    return json.loads(GROW.read_text())


def pose4(p) -> tuple:
    return tuple(p) + (0.0,) * (4 - len(p))


def samples(poses) -> list[tuple]:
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
            s = min(span, s + (FINE if left <= NEAR or gone + s < NEAR else min(COARSE, max(FINE, left - NEAR))))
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


def sweep(doc: dict | None = None, built=None, only: tuple = ()) -> dict:
    """{(moving id, standing id): (most shared mm3, step, pose)} over every step (or `only` the named ones; the others are
    still carried out, unchecked), `gives` not taken off."""
    import assembly
    doc = doc or plan()
    manifest, solids = built or assembly.build()
    B = assembly._shell()
    units = {u["id"]: u["instances"] for u in manifest["wall"]["units"]}
    late = {i for uid, ids in units.items() if uid != "starter" for i in ids}
    drawn = {}
    for inst in assembly.static_instances(manifest):
        s = solids.get("@" + inst["id"])
        if s is not None:
            drawn[inst["id"]] = s
    first = {}
    for step in doc["steps"]:
        for mv in step["moves"]:
            for i in mv.get("ids", []):
                first.setdefault(i, (mv["poses"][0], mv.get("pivot", [0, 0])))
    here = {i: s for i, s in drawn.items() if i not in late}                       # the starter
    here |= {i: placed(drawn[i], pose4(first[i][0]), first[i][1]) for i in units["cap"]}      # and its cap, on its end
    met: dict = {}
    for step in doc["steps"]:
        for mv in step["moves"]:
            if "cover" in mv:                                                       # cad's own verify() checks these poses
                here |= {i["id"]: drawn[i["id"]] for i in manifest["instances"] if mv["cover"] in (i["id"], i.get("seated_in"))}
                continue
            pivot, rest = mv.get("pivot", [0, 0]), {i: s for i, s in here.items() if i not in mv["ids"]}
            boxes = {i: _box(s) for i, s in rest.items()}
            for pose in samples(mv["poses"]) if not only or step["op"] in only else ():
                for i in mv["ids"]:
                    s = placed(drawn[i], pose, pivot)
                    bb = _box(s)
                    for j, bj in boxes.items():
                        if _near(bb, bj):
                            v = B._common(s, rest[j])
                            if v > max(EPS, met.get((i, j), (0,))[0]):
                                met[(i, j)] = (round(v, 2), step["op"], tuple(round(q, 2) for q in pose))
            here |= {i: placed(drawn[i], pose4(mv["poses"][-1]), pivot) for i in mv["ids"]}
    missing = late - set(here)
    if missing:
        raise ValueError(f"grow.json never puts these on: {sorted(missing)}")
    moved = [i for i in late | set(first) if i in drawn and max(abs(a - b) for a, b in zip(_box(here[i]), _box(drawn[i]))) > 1e-3]
    if moved:
        raise ValueError(f"grow.json does not end at the drawn wall: {sorted(moved)}")
    return met


def problems(met: dict, doc: dict) -> list[str]:
    allowed = {(g["moving"], g["standing"]): g for g in doc["gives"]}
    out = [f"{i} shares {v} mm3 with {j} during {op} at {pose}" for (i, j), (v, op, pose) in sorted(met.items())
           if v > allowed.get((i, j), {"mm3": 0})["mm3"]]
    out += [f"`gives` names {k[0]} against {k[1]}, which no longer meet: take it out" for k in allowed if k not in met]
    return out


def main() -> int:
    doc = plan()
    met = sweep(doc)
    for (i, j), (v, op, pose) in sorted(met.items()):
        print(f"{op}: {i} against {j}: {v} mm3 at most, at {pose}")
    bad = problems(met, doc)
    print("\n".join(["join check FAILED:"] + ["- " + b for b in bad]) if bad else "join check passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
