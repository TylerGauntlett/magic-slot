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

A bought part that no lane has placed yet is not in the manifest: `demo/components.json` places it at a concept place
and names its model (ADR-0026 decision 4, T-0133). Those models are listed in LOOSE; `loose()` gives cad/assembly.py
their bodies, which it writes beside the manifest's meshes and lists under the manifest's `models` key.
"""
import importlib
import re
from pathlib import Path

from build123d import Pos, Rot

from . import (coupler_5x8, d2f, dc_jack_335_373, ddr15g5, ev3, fsga11, gst90a24, khk_ss1_20a, kq2h03_32a, kq2h04_m5a, kq2t04, kvp04, microsd, nema11, nema17,
               nema17_39, pi4b, pi_supply_15w, s016, sen16476, skr_mini_e3, t8_nut, t8_screw, vslot2020)

ROOT = Path(__file__).resolve().parents[2]
FIRMWARE = ROOT / "simulation" / "klipper" / "config" / "machine.cfg"
TOL = 0.01          # mm: a model must fill the box the manifest states for its part to this

# Which of the manifest's bought parts is which catalogue part. Lengths and places are the manifest's, never typed here.
# All four are cut from register row S-023's 1.5 m bars (ADR-0027, C-127); S-036 and S-037 were released unused (C-142).
RAILS = {"track_rail": ("x", "S-023"), "track_rail_addon": ("x", "S-023"), "top_guide_rail": ("x", "S-023"), "top_guide_rail_addon": ("x", "S-023"), "mast": ("z", "S-023")}
# Motor: (register row, which way the shaft points in the wall frame, the stepper in machine.cfg that turns it, why that way).
# The manifest's boxes stand every motor upright and say nothing about its shaft: the directions are lane demo's
# judgement (finding T-0127). T-0112 seated the lift and reach motors at retriever_envelope.py's envelopes and kept
# both directions; T-0190 seated the track motor on the cart, shaft down (ADR-0027 Amendment 1).
MOTORS = {
    "lift_motor": ("S-026", +1, "Z", "stepper_z", "the leadscrew stands on it (ADR-0016)"),
    "reach_motor": ("S-048", +1, "Y", "stepper_y", "the pulley stands in the beam's band (ADR-0016 Amendment 3, C3)"),
    "track_motor": ("S-047", -1, "X", "stepper_x", "the pinion on its shaft meshes with the rack on the trough floor below "
                                                 "(ADR-0027 Amendment 1, ICD-01 section 6; cad/parts/track_motor_mount.py)"),
}
# Parts that turn with a motor's shaft (T-0151): (model, register row, title, axis, stepper). Each stands on the lift
# motor's axis in the manifest's box: the model fills its length and sits centred in the box across it.
TURNING = {
    "coupler": (coupler_5x8, "S-025", "Flexible coupler 5 mm to 8 mm, Adafruit 1176", "Z", "stepper_z"),
    "lift_screw": (t8_screw, "S-020", "T8 lead screw, 8 mm lead, 4-start", "Z", "stepper_z"),
}
# Which model each motor is: the reach motor is the NEMA 11 of ADR-0016 Amendment 3 (T-0168); the track motor the 39 mm
# NEMA 17 of ADR-0027 Amendment 1 (T-0190); the lift motor the 48 mm NEMA 17.
MOTOR_MODEL = {"reach_motor": (nema11, "NEMA 11 stepper 11HS20-0674S"), "track_motor": (nema17_39, "NEMA 17 stepper 17HS15-1504S1")}


def motor_model(name):
    return MOTOR_MODEL.get(name, (nema17, "NEMA 17 stepper 17HS19-2004S1"))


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
    face = getattr(importlib.import_module(f"{__name__}.{module}"), "FACE", None)
    if isinstance(face, dict):  # a part that shows something (the screen, T-0145): where, in the frame of its envelope
                                # (a gear's FACE is its face width, a number: not this; T-0190)
        block["face"] = face
    return block


def drawn_model(name, source, bom_id, evidence, envelope, colour):
    """The `model` block of a bought part whose shape is drawn where its seat is, not in this folder (T-0453): stock the builder cuts to
    our length (a flat, a strip of shim, a belt), a cable along its route, a plain disc, the gantry plate with our holes. `source`
    is the file under cad/parts/ that draws it; `evidence` says which of its sizes were read and where."""
    if not (ROOT / source).is_file():
        raise ValueError(f"{name}: {source} is not a file")
    return {"name": name, "file": source, "bom_id": bom_id, "evidence": evidence, "envelope_mm": [_r(v) for v in envelope], "colour": list(colour)}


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
        m, title = motor_model(name)
        if any(abs(a - b) > TOL for a, b in zip(_size(part), m.ENVELOPE)):
            raise ValueError(f"{name}: the manifest's box is {_size(part)}, the motor's body is {m.ENVELOPE} upright")
        lo = part["bbox_mm"][0]
        # the body fills the manifest's box exactly; the mounting face is its top (shaft up) or its bottom (shaft down)
        face = Pos(lo[0] + m.FLANGE / 2, lo[1] + m.FLANGE / 2, lo[2] + (m.BODY if up > 0 else 0.0))
        flip = Rot(0, 0, 0) if up > 0 else Rot(180, 0, 0)
        cut = part.pop("shaft_cut_mm", None)             # (length, where the flat starts), from the face: a shaft the builder cuts (C8)
        shaft_l = cut[0] if cut else m.SHAFT_L
        body, shaft = face * flip * m.body(), face * flip * (m.shaft(*cut) if cut else m.shaft())
        solids[name], solids[name + "_shaft"] = body, shaft
        direction = "up" if up > 0 else "down"
        part.update(mesh=f"meshes/{name}.glb", source=f"cad/bought/{m.__name__.rsplit('.', 1)[1]}.py", bbox_mm=_bbox(body),
                    model=_model(title, m.__name__.rsplit(".", 1)[1], bom_id, m.EVIDENCE, m.ENVELOPE, m.COLOUR,
                                 moving=[name + "_shaft"]))
        part["note"] = part["note"] + f"; shaft {direction} [assumed]: {why}"
        parts[name + "_shaft"] = {
            "kind": "bought", "fidelity": part["fidelity"], "mesh": f"meshes/{name}_shaft.glb", "print_file": None,
            "source": f"cad/bought/{m.__name__.rsplit('.', 1)[1]}.py", "bbox_mm": _bbox(shaft),
            "note": f"the shaft of {name}: {m.SHAFT_D:g} mm, {shaft_l:g} mm out of the mounting face{f' (cut by hand from {m.SHAFT_L:g})' if cut else ''}, pointing {direction}; "
                    f"one turn moves the {axis} axis {turn[stepper]:g} mm (rotation_distance of [{stepper}])",
            "model": _model(title + ", shaft", m.__name__.rsplit(".", 1)[1], bom_id, m.EVIDENCE,
                            (m.SHAFT_D, m.SHAFT_D, shaft_l - m.PILOT_H), m.SHAFT_COLOUR)}
        for inst in list(by_part[name]):
            p = inst["position_mm"]
            instances.insert(instances.index(inst) + 1, {
                "id": inst["id"] + "_shaft", "part": name + "_shaft", "module": inst["module"], "position_mm": p,
                "rotation_deg": [0, 0, 0], "moves_with": inst["moves_with"],
                "turns": {"with": axis, "mm_per_turn": turn[stepper], "about": [0, 0, 1],
                          # which way it turns (T-0134): positive travel turns it about +z, so counter-clockwise seen from a shaft
                          # pointing up and clockwise seen from one pointing down. Which way the real motor turns for positive
                          # travel is the firmware's dir_pin and the coil wiring, not modelled [assumed]
                          "sense": {"positive_travel": "counter-clockwise" if up > 0 else "clockwise", "seen_from": "the shaft's tip",
                                    "tag": "[assumed] the page's convention; dir_pin and the coil wiring decide the real one"},
                          "through_mm": None if p is None else [_r(p[0] + lo[0] + m.FLANGE / 2), _r(p[1] + lo[1] + m.FLANGE / 2), 0.0],
                          "source": f"simulation/klipper/config/machine.cfg [{stepper}] rotation_distance"}})

    for name, (m, bom_id, title, axis, stepper) in TURNING.items():
        part = parts.get(name)
        if part is None:
            continue
        size, env = _size(part), m.ENVELOPE
        if abs(size[2] - env[2]) > TOL or env[0] > size[0] + TOL or env[1] > size[1] + TOL:
            raise ValueError(f"{name}: the manifest's box is {size}; the {title} ({env}) must fill its length and fit across it")
        lo = part["bbox_mm"][0]
        local = Pos(lo[0] + size[0] / 2, lo[1] + size[1] / 2, lo[2]) * m.build()
        solids[name] = local
        if part["fidelity"] == "designed":
            for inst in by_part[name]:
                solids["@" + inst["id"]] = Pos(*inst["position_mm"]) * local
        part.update(mesh=f"meshes/{name}.glb", source=f"cad/bought/{m.__name__.rsplit('.', 1)[1]}.py", bbox_mm=_bbox(local),
                    model=_model(title, m.__name__.rsplit(".", 1)[1], bom_id, m.EVIDENCE, env, m.COLOUR))
        part["note"] = part["note"].split("; drawn as its envelope")[0] + f"; drawn as the real part, centred in the room the envelope gives it ({size[0]:g} mm across)"
        for inst in by_part[name]:
            p = inst["position_mm"]
            inst["turns"] = {"with": axis, "mm_per_turn": turn[stepper], "about": [0, 0, 1], "coupled_to": "lift_motor_shaft",
                             "sense": {"positive_travel": "counter-clockwise", "seen_from": "above",
                                       "tag": "[assumed] the page's convention, the same as the lift motor's shaft it is coupled to"},
                             "through_mm": None if p is None else [_r(p[0] + lo[0] + size[0] / 2), _r(p[1] + lo[1] + size[1] / 2), 0.0],
                             "source": f"simulation/klipper/config/machine.cfg [{stepper}] rotation_distance"}


# Models of bought parts that only demo/components.json places (ADR-0026 decision 4, T-0133). Name -> (module, register
# row, what the page may do with each moving body). Each body is in the model's own frame: the case or coil centred on
# the origin; a lever with its hinge on the origin. The page reads `moves` and the twin's frame, nothing else.
LOOSE = {
    "d2f_01fl": (d2f, "S-015", "Omron D2F-01FL micro switch, hinge lever"),
    "s016_spring": (s016, "S-016", "Lee Spring CI 010D 13 S316 compression spring"),
    "t8_nut": (t8_nut, "S-021", "T8 x 8 plain flange nut, brass, Pololu 2688 (ADR-0016 C8)"),
    "khk_ss1_20a": (khk_ss1_20a, "S-044", "KHK SS1-20A spur gear, module 1, 20 teeth"),
    # the boards and the power parts (T-0535): several bodies each, one a colour; none of them moves
    "pi4b": (pi4b, "S-001", "Raspberry Pi 4 Model B"),
    "microsd": (microsd, "S-028", "microSD card"),
    "skr_mini_e3": (skr_mini_e3, "S-017", "BIGTREETECH SKR Mini E3 V3.0"),
    "ddr15g5": (ddr15g5, "S-057", "Mean Well DDR-15G-5, DIN-rail case"),
    "dc_jack_335_373": (dc_jack_335_373, "S-033", "DC jack to screw terminals, Parts Express 335-373"),
    "gst90a24": (gst90a24, "S-018", "Mean Well GST90A24-P1M desktop adapter"),
    "pi_supply_15w": (pi_supply_15w, "S-029", "Raspberry Pi 15 W USB-C supply, US plug"),
    # the air parts (T-0536): several bodies each, one a colour; the pump's and the valve's sizes wait for B-002, each in its one file
    "fsga11": (fsga11, "S-005", "Schmalz FSGA 11 SI-55 M5-AG bellows suction cup"),
    "kq2h04_m5a": (kq2h04_m5a, "S-012", "SMC KQ2H04-M5A push-in fitting, M5 to 4 mm tube"),
    "kq2h03_32a": (kq2h03_32a, "S-090", "SMC KQ2H03-32A push-in fitting, #10-32 to 4 mm (5/32 in) tube"),   # T-0555
    "kq2t04": (kq2t04, "S-014", "SMC KQ2T04-00A push-in tee, 4 mm tube"),
    "sen16476": (sen16476, "S-049", "SparkFun Qwiic MicroPressure SEN-16476"),
    "kvp04": (kvp04, "S-007", "Kamoer KVP04-1.1-24 vacuum pump"),
    "ev3": (ev3, "S-089", "Clippard EV-3-24 three-way valve"),
}


def loose():
    """{name: (model block, {body name: (shape, colour)}, moves)} for every model in LOOSE. Any module may be listed: it
    gives `bodies()` ({body name: (shape, colour)}, one of them named "body") and, if something on it moves, `moves()`
    ({body name: how}): a lever turns about its hinge between two angles; a spring is scaled along its axis between its
    solid and free lengths. A body that `moves()` does not name is drawn fixed to the others, in its own colour (T-0535).
    A module without `bodies()` is one solid from `build()` (T-0151)."""
    out = {}
    for name, (module, bom_id, title) in LOOSE.items():
        if hasattr(module, "bodies"):
            bodies = module.bodies()
        else:
            bodies = {"body": (module.build(), module.COLOUR)}
        if "body" not in bodies:
            raise ValueError(f"{name}: a loose model needs a body named 'body'")
        moves = module.moves() if hasattr(module, "moves") else {}
        out[name] = (_model(title, module.__name__.rsplit(".", 1)[1], bom_id, module.EVIDENCE, module.ENVELOPE, module.COLOUR), bodies, moves)
    return out
