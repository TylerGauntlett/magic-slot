"""The blueprint's manifest (T-0079): static parts do not interfere, pockets are where the twin says, and the
meshes are the parts. The export is conftest.py's, shared with the other files (T-0598); only the test that compares two makes its own."""
import copy
import json
import pickle
import struct
import sys
from pathlib import Path

import pytest

CAD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAD))
import assembly  # noqa: E402


@pytest.fixture
def built(export, machine):
    """(folder, the manifest it holds, the solids in place): the manifest and the solids are this test's own copies."""
    return export.out, json.loads((export.out / "assembly.json").read_text()), machine[1]


def test_no_two_static_instances_interfere(built):
    _, manifest, solids = built
    assert assembly.interferences(manifest, solids) == []


def test_an_interference_is_reported(built):
    """Move the track loop into the bases' floor: the check must name the pair. (It used the track
    motor's placeholder until T-0190 put the motor on the cart.)"""
    _, manifest, solids = built
    broken = copy.deepcopy(manifest)
    loop = next(i for i in broken["instances"] if i["id"] == "base_umbilical")
    at = loop["position_mm"]
    loop["position_mm"] = [50.0, 20.0, -70.0]
    solids = dict(solids)
    from build123d import Pos
    solids["@base_umbilical"] = Pos(*[q - p for q, p in zip(loop["position_mm"], at)]) * solids["@base_umbilical"]
    pairs = [(a, b) for a, b, _ in assembly.interferences(broken, solids)]
    assert ("base0", "base_umbilical") in pairs and all("base_umbilical" in p for p in pairs)
    lid = next(i for i in broken["instances"] if i["id"] == "lid1")      # and a designed part against a designed part
    lid["position_mm"][2] -= 2.0
    solids["@lid1"] = Pos(0, 0, -2.0) * solids["@lid1"]
    assert any("lid1" in (a, b) and "base_umbilical" not in (a, b) for a, b, _ in assembly.interferences(broken, solids))


def test_pockets_agree_with_the_twin(built):
    _, manifest, _ = built
    assert assembly.pocket_errors(manifest) == []
    assert len(manifest["pockets"]) == 36


def test_a_moved_pocket_is_reported(built):
    _, manifest, _ = built
    broken = copy.deepcopy(manifest)
    broken["pockets"][0]["centre_mm"][1] = 48.5          # pocket 1 is in the rear row; this puts it in the front row
    broken["pockets"][9]["floor_z_mm"] += 1.0            # pocket 10, the feed tray (ICD-01 section 2, by column)
    errors = assembly.pocket_errors(broken)
    assert len(errors) == 2 and errors[0].startswith("pocket 1:") and errors[1].startswith("pocket 10:")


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
                 "reach_motor", "beam", "pick_head", "track_motor", "track_pinion", "track_motor_mount",
                 "mast_umbilical", "base_umbilical", "bin_plug", "tray_nose"):
        assert name in parts, f"ADR-0016 names {name}; it is not in the manifest"
    moving = {i["part"]: i["moves_with"] for i in manifest["instances"] if i["moves_with"]}
    assert moving["mast"] == ["X"] and moving["beam"] == ["X", "Z"] and moving["pick_head"] == ["X", "Z", "Y"]
    assert moving["bin_tray"] == ["TRAY"] and moving["tray_nose"] == ["TRAY"]
    # ADR-0016 Amendment 4 (T-0165, drawn by T-0182): no hook, no eject springs, no unplaced tray parts
    assert not {"tray_hook", "tray_eject_spring", "tray_seated_switch"} & set(parts)
    # The enclosure's outside is the wall's; the screen stands proud of the tower's front (ADR-0025, T-0144), so it is
    # measured on its own: the machine is that much deeper at the tower and nowhere else.
    # The trays' lips stand 4 mm proud of the bin face (T-0165, T-0182): the machine is 251 deep over them, measured below.
    # The joint frames' posts stand 3 mm proud of the back covers (ADR-0027 Amendment 1, drawn by T-0251): measured below.
    shell = [i for i in assembly.static_instances(manifest)
             if i["id"] not in SCREEN_IDS and i["module"] != "trays" and i["part"] != "bin_frame"]
    lo = [min(assembly._instance_box(manifest, i)[k] for i in shell) for k in range(3)]
    hi = [max(assembly._instance_box(manifest, i)[k + 3] for i in shell) for k in range(3)]
    assert [round(h - l, 3) for l, h in zip(lo, hi)] == manifest["wall"]["outside_mm"]
    posts = [assembly._instance_box(manifest, i) for i in assembly.static_instances(manifest) if i["part"] == "bin_frame"]
    assert len(posts) == manifest["wall"]["blocks_wide"] and all(round(b[4] - hi[1], 3) == 3.0 for b in posts)
    front = min(assembly._instance_box(manifest, i)[1] for i in assembly.static_instances(manifest))
    assert round(lo[1] - front, 3) == 21.0
    trays = [assembly._instance_box(manifest, i) for i in assembly.static_instances(manifest) if i["module"] == "trays"]
    assert round(lo[1] - min(b[1] for b in trays), 3) == 4.0                    # the lips: 251 mm deep over them
    assert all(b[k] >= lo[k] - 1e-6 and b[k + 3] <= hi[k] + 1e-6 for b in trays for k in (0, 2))


def test_export_is_reproducible(export, tmp_path):
    """Builds the machine again, whoever made the shared one: every test that reads `export` or `machine` rests on this comparison."""
    out = export.out
    _, problems = assembly.export(tmp_path, keep_as=tmp_path / "solids")
    assert problems == []
    (manifest, solids), (shared, shared_solids) = pickle.loads((tmp_path / "solids").read_bytes()), pickle.loads(export.solids)
    assert manifest == shared and list(solids) == list(shared_solids)
    assert [k for k in solids if solids[k] != shared_solids[k]] == []              # the kernel's bytes of each solid
    assert (tmp_path / "assembly.json").read_bytes() == (out / "assembly.json").read_bytes()
    assert sorted(m.name for m in (tmp_path / "meshes").iterdir()) == sorted(m.name for m in (out / "meshes").iterdir())
    for mesh in sorted((out / "meshes").iterdir()):
        assert (tmp_path / "meshes" / mesh.name).read_bytes() == mesh.read_bytes()


def test_what_one_test_does_to_the_machine_no_other_sees(export, request):
    """T-0598: every test reads the kept build for itself. Spoil one copy in each way a test could, and read again."""
    from build123d import Location
    manifest, solids = assembly.kept(export.solids)
    where = solids["@lid1"].bounding_box().min.Z
    manifest["instances"].clear()
    solids["@lid1"].wrapped.Move(Location((0, 0, 50)).wrapped)
    del solids["@base0"]
    assert abs(solids["@lid1"].bounding_box().min.Z - where - 50.0) < 1e-6
    again, solids = request.getfixturevalue("machine")
    assert len(again["instances"]) > 150 and "@base0" in solids and solids["@lid1"].bounding_box().min.Z == where


def test_a_change_in_the_shared_folder_is_noticed(tmp_path):
    """The folder is the one thing tests share on disk. conftest.py takes its fingerprint before the first test and after the last."""
    from conftest import fingerprint
    (tmp_path / "meshes").mkdir()
    (tmp_path / "assembly.json").write_text("{}")
    (tmp_path / "meshes" / "a.glb").write_bytes(b"a")
    before = fingerprint(tmp_path)
    assert fingerprint(tmp_path) == before
    (tmp_path / "meshes" / "a.glb").write_bytes(b"b")
    changed = fingerprint(tmp_path)
    (tmp_path / "meshes" / "a.glb").unlink()
    assert len({str(before), str(changed), str(fingerprint(tmp_path))}) == 3


def test_the_retriever_is_its_drawn_envelopes(built):
    """T-0112: every envelope retriever_envelope.py draws is an instance, where it draws it, riding its axes."""
    _, manifest, _ = built
    import retriever_envelope as R
    from simulation.twin import params as P
    inst = {i["id"]: i for i in manifest["instances"]}
    rides = {"cart": ["X"], "lift": ["X", "Z"], "head": ["X", "Z", "Y"]}
    drawn = R.retriever(R.X_WELL, R.b_travel(0), R.ROW_REAR + P.REACH_HOME_TO_REAR_ROW_MM, card=False)
    assert len(drawn) == len(assembly.RETRIEVER) + len(R.FOLLOWER) == 68   # 24 + the track drive (T-0190); the drop bracket
    # became the bridge's seven pieces and the reach motor mount two (T-0248); the wall-end web's two, switch and lever (T-0305); the root
    # block's hook and lip (T-0338); the bridge's tongue became its pads, stem and haunch, and three boxes hold the heads on the cart plate (T-0319)
                                                                # the lift nut's arm is part of the root block: one box became four (T-0365);
                                                                # the mast loop's bend in seven steps, its foot, the loop arm's six and the mounts' post and tongue (T-0406); the reach's home switch (T-0417); the two mounts' cable tabs (T-0443)
    for piece in assembly.BRIDGE:                                # the bridge and the mount are drawn parts, in the manifest
        assert inst[piece]['part'] == piece and manifest['parts'][piece]['fidelity'] == 'designed'
    for env, group, bx in drawn:
        if env in R.FOLLOWER:                                    # drawn as itself (T-0147): see the test below
            continue
        if env == "head":                                        # drawn as itself (T-0060): see test_the_head_is_drawn_inside_its_envelope
            continue
        name = assembly.RETRIEVER[env][0]
        if name is None:                                         # the reach, drawn as its pieces (T-0168): see the test below
            continue
        part, i = manifest["parts"][name], inst[name]
        assert part.get("envelope", part.get("replaces_envelope")) == env and part["fidelity"] == "designed" and part["mesh"]
        assert i["moves_with"] == rides[group] and i["module"] == "retriever"
        lo, hi = part["bbox_mm"]
        box = [i["position_mm"][k] + lo[k] for k in range(3)] + [i["position_mm"][k] + hi[k] for k in range(3)]
        want = [bx[0], bx[2], bx[4], bx[1], bx[3], bx[5]]
        # a bought model may stand a little out of its box (a motor's pilot ring, 2 mm): the box itself must be the envelope's
        # a bought part drawn as its real outline inside its room (T-0151: the coupler, 18 mm in a 20 mm room) is centred in it
        if part.get("model") and name in __import__("bought").TURNING:
            assert all(want[k] - 1e-3 <= box[k] and box[k + 3] <= want[k + 3] + 1e-3 and abs(box[k] + box[k + 3] - want[k] - want[k + 3]) < 2e-3
                       for k in range(3)), (name, box, want)
            continue
        if "replaces_envelope" in part:                          # the gantry wheels (T-0453): test_bought_rows.py says how far they leave their box
            continue
        assert all(abs(a - b) < 1e-3 for a, b in zip(box[:2] + box[3:5], want[:2] + want[3:5])), (name, box, want)
    # no placed placeholder is left on the retriever: the eleven boxes of T-0079 are gone
    assert not [i["id"] for i in manifest["instances"] if i["module"] == "retriever" and i["position_mm"] is not None
                and manifest["parts"][i["part"]]["fidelity"] == "placeholder"]
    # OP-3 (T-0472): nothing in the manifest is a placeholder, and nothing is listed without a place
    assert not [n for n, p in manifest["parts"].items() if p["fidelity"] == "placeholder"]
    assert not [i["id"] for i in manifest["instances"] if i["position_mm"] is None and i["id"] != "prop"]


def test_the_reach_is_drawn_as_its_pieces(built):
    """T-0168: ADR-0016 Amendment 3's guide and drive are instances, riding the lift (the carriage the head), and the
    envelopes they replace are not drawn as boxes."""
    _, manifest, _ = built
    inst = {i["id"]: i for i in manifest["instances"]}
    for piece, (name, kind, _, _) in assembly.REACH.items():
        i = inst[piece]
        assert i["part"] == name and manifest["parts"][name]["kind"] == kind and manifest["parts"][name]["fidelity"] == "designed"
        assert i["moves_with"] == (["X", "Z", "Y"] if piece == "reach_carriage" else ["X", "Z"])
    assert manifest["parts"]["beam_root"]["print_file"] == "beam_root.stl"
    assert manifest["parts"]["reach_motor"]["model"]["file"] == "cad/bought/nema11.py"
    assert not [p for p in manifest["parts"].values() if p.get("envelope") in ("beam band", "beam root clamp", "reach drive",
                                                                              "beam root block", "beam root block, hook",
                                                                              "beam root block, lip", "reach pulley")]


def test_every_part_file_is_in_the_manifest(built, tmp_path):
    """T-0112: a part file with no row in the manifest fails, unless NOT_IN_THE_WALL says why it is not in the wall."""
    _, manifest, _ = built
    assert assembly.missing_parts(manifest) == []
    for p in (CAD / "parts").glob("*.py"):
        (tmp_path / p.name).write_text("")
    (tmp_path / "bin_widget.py").write_text("")
    (tmp_path / "_helper.py").write_text("")                        # a helper is not a part
    (tmp_path / "sample_tray.py").unlink()
    errors = assembly.missing_parts(manifest, tmp_path)
    assert len(errors) == 2 and "bin_widget.py" in errors[0] and "sample_tray" in errors[1]


def test_what_rides_the_top_rail_is_drawn_inside_its_envelopes(built):
    """T-0147 (ADR-0016 Amendment 2): the mast cap is printed and in the print set, the pin and two bearings are bought
    models, all three ride the track from the well, inside the envelopes the sweep checks."""
    _, manifest, _ = built
    import retriever_envelope as R
    inst = {i["id"]: i for i in manifest["instances"]}
    parts = manifest["parts"]
    assert parts["mast_cap"]["kind"] == "printed" and parts["mast_cap"]["print_file"] == "mast_cap.stl"
    assert parts["follower_pin"]["model"]["file"] == "cad/bought/dowel.py"
    assert parts["follower_bearing"]["model"]["file"] == "cad/bought/mr52zz.py"
    env = [R._shift(bx, R.X_WELL) for bx in R.FOLLOWER.values()] + [R._shift(R.CART["mast"], R.X_WELL)]
    for iid in ("mast_cap", "follower_pin", "follower_bearing_lower", "follower_bearing_upper"):
        i = inst[iid]
        assert i["moves_with"] == ["X"] and i["module"] == "retriever"
        lo, hi = parts[i["part"]]["bbox_mm"]
        box = [i["position_mm"][k] + lo[k] for k in range(3)] + [i["position_mm"][k] + hi[k] for k in range(3)]
        x0, x1 = min(e[0] for e in env), max(e[1] for e in env)
        y0, y1 = min(e[2] for e in env), max(e[3] for e in env)
        z0, z1 = min(e[4] for e in env), max(e[5] for e in env)
        assert x0 - 1e-3 <= box[0] and box[3] <= x1 + 1e-3 and y0 - 1e-3 <= box[1] and box[4] <= y1 + 1e-3, iid
        assert z0 - 1e-3 <= box[2] and box[5] <= z1 + 1e-3, iid
    mast = parts["mast"]["bbox_mm"]
    assert abs((mast[1][2] - mast[0][2]) - 236.0) < 1e-3                    # cut for the cap (Amendment 2, B4)
    for rail, part, length, x0 in (("track_rail", "track_rail", 543.0, -111.0), ("track_rail_2", "track_rail_addon", 216.0, 432.0),
                                   ("top_guide_rail", "top_guide_rail", 543.0, -111.0), ("top_guide_rail_2", "top_guide_rail_addon", 216.0, 432.0)):
        # ADR-0027: both rails in pieces (T-0187 the track, T-0252 the top)
        lo, hi = parts[part]["bbox_mm"]
        assert abs((hi[0] - lo[0]) - length) < 1e-3 and abs(inst[rail]["position_mm"][0] - x0) < 1e-3


def test_the_head_is_drawn_inside_its_envelope(built):
    """T-0060: the head's pieces replace its envelope, ride X, Z and Y, and stay inside the box the sweep checks: across and
    along the beam everywhere, and in height from the cup's lip to b, except the mount plate's spring seat and belt
    clamp, which stand in the band above b (the beam's envelope), and its guide for the air tube, which stands outside on the
    right and at the rear: `_head_tube.check_wall()` holds that to the wall (T-0558)."""
    _, manifest, _ = built
    import retriever_envelope as R
    from simulation.twin import params as P
    inst = {i["id"]: i for i in manifest["instances"]}
    env = [bx for name, _, bx in R.retriever(R.X_WELL, R.b_travel(0), R.ROW_REAR + P.REACH_HOME_TO_REAR_ROW_MM, card=False)
           if name == "head"][0]
    assert manifest["parts"]["pick_head"]["replaces_envelope"] == "head"
    import pick_head as PH
    cup, room = ((env[0] + env[1]) / 2, (env[2] + env[3]) / 2), PH.guide_room()
    for piece in assembly.HEAD:
        i = inst[piece]
        part = manifest["parts"][i["part"]]
        assert i["moves_with"] == ["X", "Z", "Y"] and i["module"] == "retriever" and part["fidelity"] == "designed"
        lo, hi = part["bbox_mm"]
        box = [i["position_mm"][k] + lo[k] for k in range(3)] + [i["position_mm"][k] + hi[k] for k in range(3)]
        right, rear = (max(env[1], cup[0] + room[1]), max(env[3], cup[1] + room[3])) if piece == "pick_head_mount" else (env[1], env[3])
        assert env[0] - 1e-3 <= box[0] and box[3] <= right + 1e-3 and env[2] - 1e-3 <= box[1] and box[4] <= rear + 1e-3, (piece, box, env)
        top = env[5] + (P.BEAM_BAND_MM if piece == "pick_head_mount" else 0.0)
        assert env[4] - 1e-3 <= box[2] and box[5] <= top + 1e-3, (piece, box, env)


def test_the_screen_hangs_on_the_lower_tower_segment_only(built):
    """T-0144 (ADR-0025): the frame is printed and in the print set, the display is a bought model, the cable reaches the
    Pi; the frame bears on the lower tower segment, stands clear of the upper one and stays inside the tower's front."""
    _, manifest, _ = built
    import screen_frame as SF
    inst = {i["id"]: i for i in manifest["instances"]}
    parts = manifest["parts"]
    assert parts["screen_frame"]["kind"] == "printed" and parts["screen_frame"]["print_file"] == "screen_frame.stl"
    assert parts["touch_display"]["model"]["file"] == "cad/bought/touch_display2.py"
    assert parts["display_cable"]["fidelity"] == "designed"

    def box(iid):
        i = inst[iid]
        lo, hi = parts[i["part"]]["bbox_mm"]
        return [i["position_mm"][k] + lo[k] for k in range(3)] + [i["position_mm"][k] + hi[k] for k in range(3)]

    f = box("screen_frame")
    assert -120.0 < f[0] and f[3] < 0.0 and abs(f[4] + 3.0) < 1e-6 and f[2] > 0.0 and f[5] < 200.0
    assert all(inst[k]["module"] == "tower" and inst[k]["moves_with"] is None for k in SCREEN_IDS)
    d = box("touch_display")
    assert abs((d[3] - d[0]) - 91.5) < 1e-3 and abs((d[5] - d[2]) - 143.5) < 1e-3 and abs(d[1] - f[1]) < 1e-6   # glass flush
    assert SF.cable_length() <= SF.CABLE_LIMIT and 50.0 <= SF.SOCKET[2] <= 120.0
    figures = SF.verify()
    assert figures["press_deflection_mm"] < 0.1 and figures["cable_slack_mm"] > 0


SCREEN_IDS = ("screen_frame", "touch_display", "display_cable")


def test_the_track_drive_rides_the_cart_and_meshes(built):
    """ADR-0027 Amendment 1 (T-0190): the track motor, its pinion and mount ride the cart, the motor's shaft points down
    and the pinion turns with it, on the axis ICD-01 section 6 states, over the rack."""
    _, manifest, _ = built
    by_id = {i["id"]: i for i in manifest["instances"]}
    for name in ("track_motor", "track_motor_shaft", "track_pinion", "track_motor_mount"):
        assert by_id[name]["module"] == "retriever" and by_id[name]["moves_with"] == ["X"], name
    assert manifest["parts"]["track_motor"]["model"]["file"] == "cad/bought/nema17_39.py"
    assert manifest["parts"]["track_pinion"]["model"]["bom_id"] == "S-044"
    assert manifest["parts"]["track_motor_mount"]["print_file"] == "track_motor_mount.stl"
    shaft, pinion = by_id["track_motor_shaft"]["turns"], by_id["track_pinion"]["turns"]
    assert pinion["coupled_to"] == "track_motor_shaft" and pinion["mm_per_turn"] == shaft["mm_per_turn"]
    assert pinion["through_mm"][:2] == shaft["through_mm"][:2]
    import track_motor_mount as TM
    assert abs(pinion["through_mm"][1] - TM.S.TM_Y) < 1e-3                     # y 203.62
    assert "down" in manifest["parts"]["track_motor_shaft"]["note"]
    assert "track_motor" not in [i["id"] for i in manifest["instances"] if i["module"] == "tower"]
