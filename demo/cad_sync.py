#!/usr/bin/env python3
"""Copy where cad places things into the blueprint, so a position is stated once (T-0110, ADR-0017 decision 2.1).

`demo/build.py` is stdlib only and runs without the CAD kernel; the positions it needs are cad's. This script reads
them from cad's own sources and writes `demo/cad_positions.json`, a generated file that nobody edits:

  * every instance of `cad/assembly.py`'s manifest (T-0079) as a box in the wall frame, with its fidelity;
  * every envelope of `cad/parts/retriever_envelope.py` (T-0068) at the manifest's reference pose (parked in the
    well on level 0, head at the home end of the beam, lift at travel height);
  * the wall's outside size and origin, and the conflicts inside cad's own statements: the collision sweep's accepted
    exceptions (`simulation/blueprint/collide.py` `ACCEPTED`, each with the task that owns clearing it). The sweep moves
    the retriever through every move the firmware makes and fails on any other interference and on a listed one that
    stops happening, so this list is exactly what cad's parts really run into (T-0271). It used to be a coarse sweep of
    its own (each envelope's box hulled over the whole track and the whole lift), which listed the photo station's
    camera, lens and light strips although no move reaches them (T-0217).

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

COLLIDE = ROOT / "simulation" / "blueprint" / "collide.py"


def _pieces() -> dict:
    """Instances whose overall box is a poor stand-in for their shape, as the boxes cad builds them from (wall frame).
    The display cable is an L-shaped run of seven straight pieces: its overall box reaches into the beam's band where no
    piece of it does (review of T-0144), so the conflict check compares piece by piece (T-0145). The camera's cable is the
    same kind of run (T-0274)."""
    import bin_shell as B
    import _camera_cable as CC
    import screen_frame as SF
    def boxes(solids):
        return [_box(tuple(b.bounding_box().min), tuple(b.bounding_box().max)) for b in solids]
    return {"display_cable": boxes(SF.cable_boxes()), "camera_cable": boxes(CC.pieces(*B.bay_1(), B.CAM_SLOT)[0])}


def accepted(path: Path = COLLIDE) -> list:
    """collide.py's ACCEPTED as it is written, read without importing the sweep (which loads the twin and the page).
    Each entry: the moving body, the standing part it meets, the owner task and what the conflict is."""
    import ast
    for node in ast.parse(path.read_text()).body:
        target = node.target if isinstance(node, ast.AnnAssign) else (node.targets[0] if isinstance(node, ast.Assign) else None)
        if isinstance(target, ast.Name) and target.id == "ACCEPTED":
            table = ast.literal_eval(node.value)
            return [{"moving": body, "standing": part, "task": task, "what": what, "source": "simulation/blueprint/collide.py ACCEPTED"}
                    for (body, part), (task, what) in sorted(table.items())]
    raise ValueError(f"{path}: no ACCEPTED table")


def _r(v):
    return round(float(v) + 0.0, 3)


def _box(lo, hi):
    return [_r(v) for v in lo] + [_r(v) for v in hi]


def _held_levers(mast: list, b: float) -> dict:
    """Switches whose lever cad draws neither at rest nor pressed: the lift's home switch rides the ceiling (T-0228).
    The case's box in the wall frame and the lever's angle, measured on the solid cad draws, not typed (T-0218)."""
    import math
    import beam_root as BR
    case, lever = BR.z_home_switch()
    lugs = BR.d2f.LUG[2]
    bb, dx = case.bounding_box(), (mast[0] + mast[3]) / 2
    flat = max(lever.faces(), key=lambda f: f.area).normal_at()
    top = bb.min.Z + lugs + BR.d2f.HEIGHT                # without the lugs below and the plunger above: the case, as the page's box is
    return {"z-home-switch": {"case": _box((bb.min.X + dx, bb.min.Y, bb.min.Z + lugs + b), (bb.max.X + dx, bb.max.Y, top + b)),
                              "lever_deg": round(math.degrees(math.acos(min(1.0, abs(flat.Z)))), 2),
                              "source": "cad/parts/beam_root.py z_home_switch()"}}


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

    pieces = _pieces()
    for iid, boxes in pieces.items():                 # the pieces must be the drawn part, not a second statement of it
        union = [min(b[i] for b in boxes) for i in range(3)] + [max(b[i] for b in boxes) for i in range(3, 6)]
        if union != instances[iid]["box"]:
            raise ValueError(f"{iid}: its pieces span {union}, the manifest draws {instances[iid]['box']}")
        instances[iid]["pieces"] = boxes             # build.py's overlap check goes by these too
    return {
        "about": "GENERATED by demo/cad_sync.py from cad/assembly.py and cad/parts/retriever_envelope.py. Do not edit: "
                 "run `python3 demo/cad_sync.py` after a change in cad/; the demo workflow fails while this file is stale.",
        "frame": manifest["frame"],
        "wall": manifest["wall"],
        "reference_pose": {"manifest": manifest["reference_pose"], "envelope": pose},
        "instances": instances,
        "envelopes": envelopes,
        "held_levers": _held_levers(envelopes["mast"]["box"], pose["b"]),
        "conflicts": accepted(),     # what the collision sweep finds, not a second, coarser sweep (T-0271)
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
