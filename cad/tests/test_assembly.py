"""The blueprint's manifest (T-0079): static parts do not interfere, pockets are where the twin says, and the
meshes are the parts. One export is shared by every test here; it takes about half a minute."""
import copy
import json
import struct
import sys
from pathlib import Path

import pytest

CAD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAD))
import assembly  # noqa: E402


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("blueprint")
    manifest, problems = assembly.export(out)
    assert problems == []
    _, solids = assembly.build()
    return out, manifest, solids


def test_no_two_static_instances_interfere(built):
    _, manifest, solids = built
    assert assembly.interferences(manifest, solids) == []


def test_an_interference_is_reported(built):
    """Move the track motor's box into the first base's floor: the check must name both."""
    _, manifest, solids = built
    broken = copy.deepcopy(manifest)
    motor = next(i for i in broken["instances"] if i["id"] == "track_motor")
    motor["position_mm"] = [50.0, 20.0, -70.0]
    assert [(a, b) for a, b, _ in assembly.interferences(broken, solids)] == [("base0", "track_motor")]
    lid = next(i for i in broken["instances"] if i["id"] == "lid1")      # and a designed part against a designed part
    lid["position_mm"][2] -= 2.0
    solids = dict(solids)
    from build123d import Pos
    solids["@lid1"] = Pos(0, 0, -2.0) * solids["@lid1"]
    assert any("lid1" in (a, b) and "track_motor" not in (a, b) for a, b, _ in assembly.interferences(broken, solids))


def test_pockets_agree_with_the_twin(built):
    _, manifest, _ = built
    assert assembly.pocket_errors(manifest) == []
    assert len(manifest["pockets"]) == 36


def test_a_moved_pocket_is_reported(built):
    _, manifest, _ = built
    broken = copy.deepcopy(manifest)
    broken["pockets"][0]["centre_mm"][1] = 48.5          # pocket 1 is in the rear row; this puts it in the front row
    broken["pockets"][27]["floor_z_mm"] += 1.0           # pocket 28, the feed tray
    errors = assembly.pocket_errors(broken)
    assert len(errors) == 2 and errors[0].startswith("pocket 1:") and errors[1].startswith("pocket 28:")


def _glb(path):
    data = path.read_bytes()
    magic, version, total = struct.unpack_from("<4sII", data, 0)
    assert (magic, version, total) == (b"glTF", 2, len(data))
    n, kind = struct.unpack_from("<I4s", data, 12)
    assert kind == b"JSON"
    doc = json.loads(data[20:20 + n])
    m, kind = struct.unpack_from("<I4s", data, 20 + n)
    assert kind == b"BIN\0" and m == doc["buffers"][0]["byteLength"] == len(data) - 28 - n
    return doc


def test_every_designed_part_has_a_mesh_that_is_the_part(built):
    out, manifest, _ = built
    total = 0
    for name, part in manifest["parts"].items():
        if part["fidelity"] == "placeholder" and "model" not in part:   # a bought part with a model has its real shape (ADR-0026)
            assert part["mesh"] is None
            continue
        path = out / part["mesh"]
        doc = _glb(path)
        total += path.stat().st_size
        lo, hi = doc["accessors"][0]["min"], doc["accessors"][0]["max"]
        back = [[lo[0] * 1000, -hi[2] * 1000, lo[1] * 1000], [hi[0] * 1000, -lo[2] * 1000, hi[1] * 1000]]   # (x, z, -y)/1000 undone
        for got, want in zip(back[0] + back[1], part["bbox_mm"][0] + part["bbox_mm"][1]):
            assert abs(got - want) < 0.15, f"{name}: mesh bounds {back} against the solid's {part['bbox_mm']}"
        assert doc["accessors"][1]["count"] == 3 * part["triangles"]
    total += sum((out / b["mesh"]).stat().st_size for m in manifest.get("models", {}).values() for b in m["bodies"].values())   # T-0133
    assert total == manifest["totals"]["mesh_bytes"] < assembly.MAX_TOTAL_BYTES


def test_the_manifest_covers_the_wall_and_names_axes(built):
    _, manifest, _ = built
    parts, axes = manifest["parts"], manifest["axes"]
    ids = [i["id"] for i in manifest["instances"]]
    assert len(ids) == len(set(ids))
    for inst in manifest["instances"]:
        assert inst["part"] in parts
        assert inst["moves_with"] is None or all(a in axes for a in inst["moves_with"])
    for name in ("track_rail", "top_guide_rail", "track_cart", "mast", "lift_motor", "lift_screw", "lift_carriage",
                 "reach_motor", "beam", "pick_head", "release_finger", "track_motor", "track_idler", "track_belt",
                 "mast_umbilical", "base_umbilical", "tray_hook", "tray_eject_spring", "tray_seated_switch"):
        assert name in parts, f"ADR-0016 names {name}; it is not in the manifest"
    moving = {i["part"]: i["moves_with"] for i in manifest["instances"] if i["moves_with"]}
    assert moving["mast"] == ["X"] and moving["beam"] == ["X", "Z"] and moving["pick_head"] == ["X", "Z", "Y"]
    assert moving["bin_tray"] == ["TRAY"]
    lo = [min(assembly._instance_box(manifest, i)[k] for i in assembly.static_instances(manifest)) for k in range(3)]
    hi = [max(assembly._instance_box(manifest, i)[k + 3] for i in assembly.static_instances(manifest)) for k in range(3)]
    assert [round(h - l, 3) for l, h in zip(lo, hi)] == manifest["wall"]["outside_mm"]


def test_export_is_reproducible(built, tmp_path):
    out, _, _ = built
    assembly.export(tmp_path)
    assert (tmp_path / "assembly.json").read_bytes() == (out / "assembly.json").read_bytes()
    for mesh in sorted((out / "meshes").iterdir()):
        assert (tmp_path / "meshes" / mesh.name).read_bytes() == mesh.read_bytes()
