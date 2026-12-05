"""Bought parts as they really are (ADR-0026): one model per catalogue part, built from its datasheet.

`cad/parts/` holds what is printed; this folder holds what is bought. A model here is the part's real outline at
its real size, each dimension tagged with where it was read, and one body per thing that moves on its own (a
motor's shaft is separate from its frame). Models are not printed, so `cad/build.py` does not build them and the
250 mm limit does not apply; `cad/assembly.py` calls `dress()`, which gives the manifest's bought parts their
models, and the blueprint draws the result like any other mesh.

Two questions are kept apart (ADR-0026 decision 3):
  what the part looks like   answered here, from the maker; a part with a `model` block has its real shape
  where it sits and on what  answered by the manifest's `fidelity`, as before: `designed` when cad has drawn and
                             checked its seat, `placeholder` while the place is only ADR-0016's box
A model never moves a part: `dress()` keeps the box the manifest states and fails if the model does not fit it.
"""
import re
from pathlib import Path

from build123d import Pos, Rot

from . import nema17, vslot2020

ROOT = Path(__file__).resolve().parents[2]
FIRMWARE = ROOT / "simulation" / "klipper" / "config" / "machine.cfg"
TOL = 0.01          # mm: a model must fill the box the manifest states for its part to this

# Which of the manifest's bought parts is which catalogue part. Lengths and places are the manifest's, never typed here.
RAILS = {"track_rail": ("x", "S-036"), "top_guide_rail": ("x", "S-037"), "mast": ("z", "S-023")}
# Motor: (register row, which way the shaft points in the wall frame, the stepper in machine.cfg that turns it, why that way).
# The manifest's boxes stand every motor upright and say nothing about its shaft: the directions are lane demo's
# judgement (finding T-0127). T-0112 seated the lift and reach motors at retriever_envelope.py's envelopes and kept
# both directions; the track motor waits for T-0089.
MOTORS = {
    "lift_motor": ("S-026", +1, "Z", "stepper_z", "the leadscrew stands on it (ADR-0016)"),
    "reach_motor": ("S-026", -1, "Y", "stepper_y", "a pulley on an upward shaft would sit under the top guide rail on the "
                                                    "top level (finding T-0068 item 1); down until T-0055 chooses the reach drive"),
    "track_motor": ("S-026", +1, "X", "stepper_x", "no lane has placed it; shaft up, toward the track belt's height"),
}


def rotation_distance():
    """mm an axis travels per turn of its motor, from the firmware configuration [verified: machine.cfg]."""
    out, section = {}, None
    for line in FIRMWARE.read_text().splitlines():
        if line.startswith("["):
            section = line.strip("[]\n ")
        m = re.match(r"rotation_distance:\s*([0-9.]+)", line)
        if m and section:
            out[section] = float(m.group(1))
    return out


def _r(v):
    return round(float(v) + 0.0, 3)


def _bbox(solid):
    b = solid.bounding_box()
    return [[_r(b.min.X), _r(b.min.Y), _r(b.min.Z)], [_r(b.max.X), _r(b.max.Y), _r(b.max.Z)]]


def _size(part):
    lo, hi = part["bbox_mm"]
    return [hi[k] - lo[k] for k in range(3)]


def _model(name, module, bom_id, evidence, envelope, colour, moving=None):
    block = {"name": name, "file": f"cad/bought/{module}.py", "bom_id": bom_id, "evidence": evidence,
             "envelope_mm": [_r(v) for v in envelope], "colour": list(colour)}
    if moving:
        block["moving"] = moving
    return block


def dress(parts, instances, solids):
    """Give every bought part of the manifest that has a model here its real shape, in place.
    `solids` gains the part's solid (own frame) and, for a part whose
    seat is designed, "@id" in place, so the static interference check runs on the real outline."""
    by_part = {}
    for inst in instances:
        by_part.setdefault(inst["part"], []).append(inst)

    for name, (along, bom_id) in RAILS.items():
        part = parts.get(name)
        if part is None:
            continue
        size = _size(part)
        length = size[0] if along == "x" else size[2]
        cross = size[1:] if along == "x" else size[:2]
        if any(abs(v - vslot2020.SIZE) > TOL for v in cross):
            raise ValueError(f"{name}: the manifest's box is {size}, not a {vslot2020.SIZE:g} mm section along {along}")
        local = Pos(*part["bbox_mm"][0]) * vslot2020.build(length, along)
        solids[name] = local
        if part["fidelity"] == "designed":
            for inst in by_part[name]:
                solids["@" + inst["id"]] = Pos(*inst["position_mm"]) * local
        part.update(mesh=f"meshes/{name}.glb", source="cad/bought/vslot2020.py", bbox_mm=_bbox(local),
                    model=_model("2020 V-slot extrusion", "vslot2020", bom_id, vslot2020.EVIDENCE, (length, 20, 20), vslot2020.COLOUR))
        part["note"] = part["note"].split("; ")[0] + f"; {length:g} mm, the real four-slot section"

    turn = rotation_distance()
    for name, (bom_id, up, axis, stepper, why) in MOTORS.items():
        part = parts.get(name)
        if part is None:
            continue
        if any(abs(a - b) > TOL for a, b in zip(_size(part), nema17.ENVELOPE)):
            raise ValueError(f"{name}: the manifest's box is {_size(part)}, the motor's body is {nema17.ENVELOPE} upright")
        lo = part["bbox_mm"][0]
        # the body fills the manifest's box exactly; the mounting face is its top (shaft up) or its bottom (shaft down)
        face = Pos(lo[0] + nema17.FLANGE / 2, lo[1] + nema17.FLANGE / 2, lo[2] + (nema17.BODY if up > 0 else 0.0))
        flip = Rot(0, 0, 0) if up > 0 else Rot(180, 0, 0)
        body, shaft = face * flip * nema17.body(), face * flip * nema17.shaft()
        solids[name], solids[name + "_shaft"] = body, shaft
        direction = "up" if up > 0 else "down"
        part.update(mesh=f"meshes/{name}.glb", source="cad/bought/nema17.py", bbox_mm=_bbox(body),
                    model=_model("NEMA 17 stepper 17HS19-2004S1", "nema17", bom_id, nema17.EVIDENCE, nema17.ENVELOPE, nema17.COLOUR,
                                 moving=[name + "_shaft"]))
        part["note"] = part["note"] + f"; shaft {direction} [assumed]: {why}"
        parts[name + "_shaft"] = {
            "kind": "bought", "fidelity": part["fidelity"], "mesh": f"meshes/{name}_shaft.glb", "print_file": None,
            "source": "cad/bought/nema17.py", "bbox_mm": _bbox(shaft),
            "note": f"the shaft of {name}: {nema17.SHAFT_D:g} mm, {nema17.SHAFT_L:g} mm out of the mounting face, pointing {direction}; "
                    f"one turn moves the {axis} axis {turn[stepper]:g} mm (rotation_distance of [{stepper}])",
            "model": _model("NEMA 17 stepper 17HS19-2004S1, shaft", "nema17", bom_id, nema17.EVIDENCE,
                            (nema17.SHAFT_D, nema17.SHAFT_D, nema17.SHAFT_L - nema17.PILOT_H), nema17.SHAFT_COLOUR)}
        for inst in list(by_part[name]):
            p = inst["position_mm"]
            instances.insert(instances.index(inst) + 1, {
                "id": inst["id"] + "_shaft", "part": name + "_shaft", "module": inst["module"], "position_mm": p,
                "rotation_deg": [0, 0, 0], "moves_with": inst["moves_with"],
                "turns": {"with": axis, "mm_per_turn": turn[stepper], "about": [0, 0, 1],
                          "through_mm": None if p is None else [_r(p[0] + lo[0] + nema17.FLANGE / 2), _r(p[1] + lo[1] + nema17.FLANGE / 2), 0.0],
                          "source": f"simulation/klipper/config/machine.cfg [{stepper}] rotation_distance"}})
