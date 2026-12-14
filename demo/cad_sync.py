#!/usr/bin/env python3
"""Copy where cad places things into the blueprint, so a position is stated once (T-0110, ADR-0017 decision 2.1).

`demo/build.py` is stdlib only and runs without the CAD kernel; the positions it needs are cad's. This script reads
them from cad's own sources and writes `demo/cad_positions.json`, a generated file that nobody edits:

  * every instance of `cad/assembly.py`'s manifest (T-0079) as a box in the wall frame, with its fidelity;
  * every envelope of `cad/parts/retriever_envelope.py` (T-0068) at the manifest's reference pose (parked in the
    well on level 0, head at the home end of the beam, lift at travel height);
  * the wall's outside size and origin, and conflicts inside cad's own statements (a placeholder in the path of the
    retriever's envelopes along the track).

    python3 demo/cad_sync.py            # rewrite demo/cad_positions.json (needs build123d: cad/requirements.txt)
    python3 demo/cad_sync.py --check    # fail if the file is not what cad says now (the demo workflow runs this)

When cad moves a part, run the first command in the same pull request; the second fails until someone does.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "demo" / "cad_positions.json"
for p in (ROOT, ROOT / "cad", ROOT / "cad" / "parts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

DEPTH_MM = 0.5     # boxes sharing more than this along every axis are a conflict (the depth build.py uses)
GUIDED = {("top follower", "top_guide_rail")} | {("top follower", f"top_guide_rail_{k}") for k in range(2, 5)}   # runs in the
                      # rail's slot by design (T-0068); the rail is in pieces since T-0252


def _pieces() -> dict:
    """Instances whose overall box is a poor stand-in for their shape, as the boxes cad builds them from (wall frame).
    The display cable is an L-shaped run of seven straight pieces: its overall box reaches into the beam's band where no
    piece of it does (review of T-0144), so the conflict check compares piece by piece (T-0145)."""
    import screen_frame as SF
    def boxes(solids):
        return [_box(tuple(b.bounding_box().min), tuple(b.bounding_box().max)) for b in solids]
    return {"display_cable": boxes(SF.cable_boxes())}


def _r(v):
    return round(float(v) + 0.0, 3)


def _box(lo, hi):
    return [_r(v) for v in lo] + [_r(v) for v in hi]


def _overlap(a, b):
    return min(min(a[i + 3], b[i + 3]) - max(a[i], b[i]) for i in range(3))


def collect() -> dict:
    import assembly
    import retriever_envelope as R
    manifest, _ = assembly.build()

    instances = {}
    for inst in manifest["instances"]:
        part = manifest["parts"][inst["part"]]
        box = None
        if inst["position_mm"] is not None:
            lo, hi = part["bbox_mm"]
            box = _box([p + l for p, l in zip(inst["position_mm"], lo)], [p + h for p, h in zip(inst["position_mm"], hi)])
        instances[inst["id"]] = {"part": inst["part"], "kind": part["kind"], "fidelity": part["fidelity"],
                                 "moves_with": inst["moves_with"], "box": box, "note": part["note"]}

    y_home = R.ROW_REAR + R.P.REACH_HOME_TO_REAR_ROW_MM
    pose = {"x": _r(R.X_WELL), "b": _r(R.b_travel(0)), "cup_y": _r(y_home), "lip": _r(R.b_travel(0) - R.HEAD_DROP)}
    rides = {"cart": "track", "lift": "lift", "head": "reach"}
    envelopes = {name: {"rides": rides[group], "box": _box((bx[0], bx[2], bx[4]), (bx[1], bx[3], bx[5]))}
                 for name, group, bx in R.retriever(R.X_WELL, R.b_travel(0), y_home, card=False)}

    # cad against itself: a fixed placeholder in the way of an envelope swept along the track (and up the lift)
    conflicts = []
    pieces = _pieces()
    for iid, boxes in pieces.items():                 # the pieces must be the drawn part, not a second statement of it
        union = [min(b[i] for b in boxes) for i in range(3)] + [max(b[i] for b in boxes) for i in range(3, 6)]
        if union != instances[iid]["box"]:
            raise ValueError(f"{iid}: its pieces span {union}, the manifest draws {instances[iid]['box']}")
        instances[iid]["pieces"] = boxes             # build.py's overlap check goes by these too
    dx = R.X_LAST - R.X_WELL
    dz = R.B_MAX - R.b_travel(0), R.B_MIN - R.b_travel(0)
    for name, env in envelopes.items():
        b = env["box"]
        swept = [b[0], b[1], b[2] + (min(dz) if env["rides"] != "track" else 0), b[3] + dx, b[4], b[5] + (max(dz) if env["rides"] != "track" else 0)]
        for iid, inst in instances.items():
            if inst["moves_with"] or inst["box"] is None or inst["kind"] == "printed" or (name, iid) in GUIDED:
                continue
            depth = max(_overlap(swept, p) for p in pieces.get(iid, [inst["box"]]))
            if depth > DEPTH_MM:
                conflicts.append({"envelope": name, "instance": iid, "overlap_mm": _r(depth), "fidelity": inst["fidelity"],
                                  "what": f"cad's {inst['fidelity']} {iid} lies in the path of the retriever's {name} "
                                          f"({'along the track' if env['rides'] == 'track' else 'along the track and the lift'}) by {_r(depth)} mm"})
    return {
        "about": "GENERATED by demo/cad_sync.py from cad/assembly.py and cad/parts/retriever_envelope.py. Do not edit: "
                 "run `python3 demo/cad_sync.py` after a change in cad/; the demo workflow fails while this file is stale.",
        "frame": manifest["frame"],
        "wall": manifest["wall"],
        "reference_pose": {"manifest": manifest["reference_pose"], "envelope": pose},
        "instances": instances,
        "envelopes": envelopes,
        "conflicts": conflicts,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="fail if demo/cad_positions.json is stale")
    args = ap.parse_args(argv)
    text = json.dumps(collect(), indent=1, sort_keys=True) + "\n"
    if args.check:
        if not OUT.exists() or OUT.read_text() != text:
            print("demo/cad_positions.json is not what cad/ says now: run `python3 demo/cad_sync.py` and commit it")
            return 1
        print("demo/cad_positions.json matches cad/")
        return 0
    OUT.write_text(text)
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
