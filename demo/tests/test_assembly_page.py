"""The page draws cad's parts, not its own (T-0080, ADR-0017 decision 2.1).

    python3 cad/assembly.py                      # once: writes cad/out/blueprint (CI downloads the `blueprint` artifact)
    python3 -m pytest demo/tests -q

The first group needs only the built blueprint folder and is skipped without it. The last test opens the built page
in a browser and needs Playwright with Chromium and a local three.js (`npm ci --prefix demo`, or THREE_DIR): see
conftest.py; the `demo` workflow runs it (T-0111).
"""
import base64
import json
import shutil
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import build  # noqa: E402
from conftest import walk_through  # noqa: E402

pytestmark = pytest.mark.skipif(not (build.ASSEMBLY_DIR / "assembly.json").exists(),
                                reason="cad/out/blueprint is not built: run python3 cad/assembly.py")
TEMPLATE = (build.ROOT / "demo" / "template.html").read_text()


def without(tmp_path, part):
    """A copy of the blueprint folder whose manifest no longer lists `part`."""
    folder = tmp_path / "blueprint"
    shutil.copytree(build.ASSEMBLY_DIR, folder)
    doc = json.loads((folder / "assembly.json").read_text())
    del doc["parts"][part]
    doc["instances"] = [i for i in doc["instances"] if i["part"] != part]
    (folder / "assembly.json").write_text(json.dumps(doc))
    return folder


def test_the_manifest_loads_clean_and_every_mesh_fills_its_stated_box():
    doc, problems = build.assembly(comps=build.components()[0])
    assert problems == []
    meshed = [p for p in doc["parts"].values() if p["mesh_data"]]
    bodies = sum(len(m["bodies"]) for m in doc["loose_models"].values())          # the loose models' meshes count too (T-0151)
    assert len(meshed) + bodies == doc["totals"]["mesh_files"] and all(p["fidelity"] == "designed" or p.get("model") for p in meshed)
    assert all(p["mesh_data"] is None for p in doc["parts"].values() if p["fidelity"] == "placeholder" and not p.get("model"))


def test_every_printed_piece_has_a_name_and_the_lock_s_other_pieces_are_named():
    """T-0218. A printed piece without a label is shown by its file name or by a note to the printer; a piece of cad's lock
    the manifest does not draw is named in `not_machine_parts` (the retriever's room among them: cad checks the drawn parts
    against it, nobody prints it), and nothing the manifest draws may hide there."""
    cfg = json.loads((build.ROOT / "demo" / "blueprint.json").read_text())
    parts = json.loads((build.ASSEMBLY_DIR / "assembly.json").read_text())["parts"]
    unnamed = [n for n, p in parts.items() if p["kind"] == "printed" and n not in cfg["part_labels"] and not p["note"]]
    assert unnamed == []
    lock = json.loads((build.ROOT / "cad" / "manifest.lock.json").read_text())
    lock = lock.get("parts", lock)
    drawn = {Path(p["print_file"]).stem for p in parts.values() if p.get("print_file")}
    assert set(cfg["not_machine_parts"]) == set(lock) - drawn


def changed(tmp_path, edit):
    """A copy of the blueprint folder whose manifest `edit` has changed."""
    folder = tmp_path / "blueprint"
    shutil.copytree(build.ASSEMBLY_DIR, folder)
    doc = json.loads((folder / "assembly.json").read_text())
    edit(doc)
    (folder / "assembly.json").write_text(json.dumps(doc))
    return folder


def test_bought_parts_with_a_model_are_drawn_as_they_are_and_their_shafts_turn_with_an_axis():
    """ADR-0026: the rails, the mast and the motors come with their real outline; a shaft names the axis that turns it."""
    doc, problems = build.assembly()
    assert problems == [] and len(doc["models"]) >= 9
    for name in doc["models"]:
        part = doc["parts"][name]
        assert part["kind"] == "bought" and part["mesh_data"] and build.TAG.search(part["model"]["evidence"])
    turning = [i for i in doc["instances"] if i.get("turns")]
    assert {i["turns"]["with"] for i in turning} == {"X", "Y", "Z"}
    for i in turning:
        assert doc["parts"][i["part"]].get("model") and i["turns"]["mm_per_turn"] > 0


def test_a_model_without_tagged_dimensions_or_a_shaft_without_an_axis_fails(tmp_path):
    def untag(doc):
        doc["parts"]["track_motor"]["model"]["evidence"] = "42.3 mm square, trust me"
    assert any("track_motor" in p and "model block" in p for p in build.assembly(changed(tmp_path / "a", untag))[1])

    def bloat(doc):
        doc["parts"]["track_motor"]["mesh_bytes"] = build.MODEL_MAX_BYTES + 1
    assert any("track_motor" in p and "over the" in p for p in build.assembly(changed(tmp_path / "c", bloat))[1])

    def unhook(doc):
        next(i for i in doc["instances"] if i.get("turns"))["turns"]["with"] = "W"
    assert any("turns, but not with a manifest axis" in p for p in build.assembly(changed(tmp_path / "b", unhook))[1])


def test_a_part_with_a_model_is_drawn_by_the_manifest_whoever_else_places_it():
    """T-0110 lets demo/components.json draw a part that it places from another cad source and hides the manifest's
    instance. A part with a model is never hidden for a box (ADR-0026 decision 4): the pair is listed, the model drawn."""
    doc, _ = build.assembly()
    pair = {"instance": "lift_motor", "component": "lift-motor", "drawn_by": "component", "offset_mm": [0.0, 0.0, -4.0]}
    # every bought part has a model since T-0453, and no placeholder is left since T-0472, so the part without one is a printed piece
    box = {"instance": "bin00", "component": "some-box", "drawn_by": "component", "offset_mm": [0.0, 0.0, 1.0]}
    assert "model" not in doc["parts"]["bin_shell_cam"]
    build.models_win([pair, box], doc["parts"], {i["id"]: i for i in doc["instances"]})
    assert pair["drawn_by"] == "manifest" and pair["offset_mm"] == [0.0, 0.0, -4.0]      # still listed as a conflict
    assert box["drawn_by"] == "component"


def test_the_page_inlines_the_same_triangles_on_a_fine_grid():
    """T-0524: every triangle of every mesh file is on the page, in its order, each corner within half a grid line of where the
    file has it; and a corner stands once, however many faces meet in it."""
    coarse = {}
    for path in sorted((build.ASSEMBLY_DIR / "meshes").glob("*.glb")):
        mesh = build.read_glb(path.read_bytes())
        got = build.page_mesh(mesh)
        corners, idx = build.unpack_mesh(got)
        v = struct.unpack(f"<{mesh['vertices'] * 3}f", mesh["positions"])
        want = struct.unpack(f"<{mesh['triangles'] * 3}I", mesh["indices"])
        assert got["triangles"] == mesh["triangles"] and len(idx) == len(want) and got["index_bits"] == 16, path.name
        half = 0.5 / got["per_mm"] + 1e-4                                     # the file's own 32-bit rounding on top
        assert all(abs(corners[a][k] - v[3 * b + k] * 1000) <= half for a, b in zip(idx, want) for k in range(3)), path.name
        assert len(set(corners)) == len(corners) <= mesh["vertices"], path.name
        if got["per_mm"] != build.PAGE_GRIDS[0]:
            coarse[path.stem] = got["per_mm"]
    # only a part longer than 327 mm leaves the 0.005 mm grid, and none needs more than the next
    assert set(coarse.values()) <= {build.PAGE_GRIDS[1]}


def _mesh(corners, triangles):
    return {"positions": struct.pack(f"<{3 * len(corners)}f", *(c / 1000 for p in corners for c in p)), "vertices": len(corners),
            "indices": struct.pack(f"<{3 * len(triangles)}I", *(i for t in triangles for i in t)), "triangles": len(triangles)}


def test_a_packed_mesh_keeps_flush_faces_flush_and_refuses_what_it_cannot_hold():
    """Two parts drawn against one plane meet there on the page too, wherever each begins; and a mesh the grid is too short for or
    with more corners than 16 bits count is not cut off in silence."""
    a = build.unpack_mesh(build.page_mesh(_mesh([(-3.21, 0, 0), (12.35, 0, 0), (12.35, 7, 1)], [(0, 1, 2)])))[0]
    b = build.unpack_mesh(build.page_mesh(_mesh([(12.35, 0, 0), (500.07, 0, 0), (12.35, 7, 1)], [(0, 1, 2)])))[0]
    assert a[1][0] == b[0][0] == 12.35 and a[0][0] == -3.21 and b[1][0] == 500.07
    with pytest.raises(ValueError, match="coarsest grid"):
        build.page_mesh(_mesh([(0, 0, 0), (4000, 0, 0), (0, 1, 0)], [(0, 1, 2)]))
    many = [(i % 300, i // 300, 0) for i in range(0x10000)]
    got = build.page_mesh(_mesh(many, [(0, 1, 0xFFFF)]))
    assert got["index_bits"] == 32 and build.unpack_mesh(got)[1] == [0, 1, 0xFFFF]


def test_the_build_says_what_the_page_is_spent_on_and_warns_before_it_is_full(monkeypatch):
    data = {"assembly": {"parts": {"big": {"mesh_data": {"positions": "x" * 900}}, "box": {"mesh_data": None}},
                         "loose_models": {"cup": {"bodies": {"body": {"mesh_data": {"positions": "x" * 90}}}}}}, "frames": [1, 2]}
    html = "<html>\u00b7" + json.dumps(data, separators=(",", ":")) + "</html>"
    s = build.page_sizes(html, data)
    assert s["total"] == len(html.encode()) == len(html) + 1 and s["left"] == build.PAGE_MAX_BYTES - s["total"]
    assert set(s["meshes"]) == {"big", "cup/body"} and s["total"] == s["page"] + sum(s["meshes"].values()) + sum(s["text"].values())
    lines = build.say_sizes(s)
    assert len(lines) == 1 and f"{s['left']:,} left" in lines[0] and "big 9" in lines[0]
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    assert build.say_sizes(dict(s, left=build.PAGE_WARN_BYTES - 1))[1].startswith("::warning")


def test_a_mesh_read_in_the_wrong_frame_is_caught(tmp_path):
    """The frame conversion is checked against the manifest's own boxes: swap two axes in one mesh and the build fails."""
    folder = tmp_path / "blueprint"
    shutil.copytree(build.ASSEMBLY_DIR, folder)
    path = folder / "meshes" / "bin_tray.glb"
    data = bytearray(path.read_bytes())
    mesh = build.read_glb(bytes(data))
    start = bytes(data).index(mesh["positions"])
    for k in range(mesh["vertices"]):
        x, y, z = struct.unpack_from("<3f", data, start + 12 * k)
        struct.pack_into("<3f", data, start + 12 * k, y, x, z)
    path.write_bytes(bytes(data))
    assert any("bin_tray" in p and "mesh spans" in p for p in build.assembly(folder)[1])


def test_a_part_taken_out_of_the_manifest_is_not_in_the_page_data(tmp_path):
    doc, problems = build.assembly(without(tmp_path, "mast"))
    assert "mast" not in doc["parts"] and not [i for i in doc["instances"] if i["part"] == "mast"]
    assert problems == []                       # cad may drop or rename a part without turning this lane's check red
    assert "mast" not in {t["instance"] for t in doc["same_part"]}      # components.json then draws its own mast again


def test_the_template_holds_no_part_geometry():
    assert build.template_problems(TEMPLATE) == []
    assert build.template_problems("x = new THREE.BoxGeometry(40, 5, 30);") != []
    assert build.template_problems('const lid = A.parts["bin_lid"];') != []
    for name in json.loads((build.ASSEMBLY_DIR / "assembly.json").read_text())["parts"]:
        assert f'"{name}"' not in TEMPLATE and f"'{name}'" not in TEMPLATE, f"the template names the part {name}"


def test_a_rotated_or_unknown_instance_fails_rather_than_being_drawn_wrong(tmp_path):
    folder = without(tmp_path, "bin_clip")
    doc = json.loads((folder / "assembly.json").read_text())
    doc["instances"][0]["rotation_deg"] = [0, 0, 90]
    doc["instances"][1]["part"] = "nothing"
    (folder / "assembly.json").write_text(json.dumps(doc))
    found = build.assembly(folder)[1]
    assert any("rotated" in p for p in found) and any("does not list" in p for p in found)


def test_the_panel_lists_the_manifests_parts_and_nothing_typed():
    doc, _ = build.assembly()
    panel, problems = build.blueprint(doc)
    assert problems == []
    assert {p["id"] for p in panel["parts"]} == set(doc["parts"])
    levels = {p["id"]: p["level"] for p in panel["parts"]}
    assert levels["bin_shell"] == levels["mast"] == "designed" and levels["track_motor"] == "designed"   # T-0112 seated the mast, T-0190 the track motor
    assert not [p["id"] for p in panel["parts"] if p["kind"] == "bought" and p["bench"]]     # no bench request tests a bought part (T-0090)
    assert panel["undrawn_cad_parts"] == []


def test_the_page_draws_every_placed_instance_and_drops_a_deleted_part(built, tmp_path, open_page):
    """In a browser: one mesh per placed instance, hatched boxes for the parts not designed, the three views, and
    the picture loses a part when the manifest does. An instance whose bought part is drawn from a retriever envelope
    instead (T-0110, `same_part`, drawn_by "component") is not drawn by the manifest."""

    def drawn(folder):
        doc = build.assembly(folder, comps=build.components()[0])[0]
        hidden = {t["instance"] for t in doc.get("same_part", []) if t["drawn_by"] == "component"}
        return doc, [i for i in doc["instances"] if i["position_mm"] is not None and i["id"] not in hidden]

    doc, placed = drawn(build.ASSEMBLY_DIR)
    o = open_page(built).hold()
    page, errors = o.page, o.errors
    assert errors == []
    assert page.evaluate("insts.map(m => m.userData.inst.id).sort()") == sorted(i["id"] for i in placed)
    hatched = page.evaluate("insts.filter(m => m.material === phMat).map(m => m.userData.inst.id).sort()")
    raw = json.loads((build.ASSEMBLY_DIR / "assembly.json").read_text())["parts"]
    assert hatched == sorted(i["id"] for i in placed if raw[i["part"]]["mesh"] is None)
    # the views: closed shows every piece solid, X-ray makes the fixed printed pieces see-through, Shell off hides the covers
    assert page.evaluate("setShell('closed'); insts.every(m => m.visible) && insts.filter(m => m.material.opacity < 0.2).length") == 0
    assert page.evaluate("setShell('xray'); insts.filter(m => m.userData.shell && m.material.opacity > 0.2).length") == 0
    hidden = page.evaluate("setShell('open'); insts.filter(m => !m.visible).map(m => m.userData.inst.part)")
    assert hidden and set(hidden) == set(doc_covers())
    # the retriever follows the twin: over the photo station, the manifest's head is centred on the station pocket and hangs
    # from b. The head is drawn as five pieces (T-0060), not one envelope; the cup under them is a bought part drawn from
    # components.json, so the lip is tied through the pieces: the cage, which replaces the envelope, is centred on the cup's
    # axis; the mount plate's face (its 3 mm plate's top, cad/parts/pick_head.py CAGE_TOP) is b = lip + HEAD_DROP; the fitted
    # 2.5 mm peel posts' tips are 2.5 mm above the lip. The pieces but the mount plate are centred together to 0.2 mm
    # (the plunger's fitting boss); the plate has the air tube's guide on its right rear corner (T-0558), so its left and front edges are read, 19.5 mm out.
    at = page.evaluate("""(() => { go(F.findIndex(f => f.op == 'photo'), true); applyPose(to);
        const all3 = insts.filter(m => m.userData.rides.length == 3), ms = all3.filter(m => m.userData.inst.part != 'reach_carriage');
        const u = new THREE.Box3(), rel = b => {
            const c = b.getCenter(new THREE.Vector3()); return [c.x - M.position.x, -(c.z - M.position.z), b.min.y]; };
        ms.filter(m => m.userData.inst.part != 'pick_head_mount').forEach(m => u.expandByObject(m));
        const box = part => new THREE.Box3().setFromObject(ms.find(m => m.userData.inst.part == part));
        const plate = box('pick_head_mount');
        return {edges: [plate.min.x - M.position.x, -(plate.max.z - M.position.z)], union: rel(u), cage: rel(box('pick_head')), mount: rel(box('pick_head_mount')), post: rel(box('peel_post_2_5_left')),
                car: rel(new THREE.Box3().setFromObject(all3.find(m => m.userData.inst.part == 'reach_carriage'))),
                parts: ms.map(m => m.userData.inst.part).sort(), want: [stTop.centre_mm[0], stTop.centre_mm[1], travelZ(stTop.level)]}; })()""")
    cx, cy, lip = at["want"]
    assert at["parts"] == sorted(["pick_head", "pick_head_plunger", "pick_head_mount", "peel_post_2_5_left", "peel_post_2_5_right"])
    # the manifest's head and the twin's travel lip are one number since T-0197 (retriever_envelope.TRAVEL_LIP, 43.1)
    assert at["cage"][:2] == pytest.approx([cx, cy], abs=0.01)
    # the reach carriage (T-0168) rides with the head: centred on the cup along the beam, its rail 4.5 mm toward the tower, face at b
    assert at["car"] == pytest.approx([cx - 4.5, cy, lip + build.P.HEAD_DROP_MM], abs=0.01)
    assert at["union"][:2] == pytest.approx([cx, cy], abs=0.2)
    assert at["edges"] == pytest.approx([cx - 19.5, cy - 19.5], abs=0.01)
    assert at["mount"][2] + 3.0 == pytest.approx(lip + build.P.HEAD_DROP_MM, abs=0.01)
    assert at["post"][2] == pytest.approx(lip + 2.5, abs=0.01) and at["union"][2] == pytest.approx(lip + 2.5, abs=0.01)
    # a motor's shaft has turned by the twin's travel on its axis over the firmware's travel per turn, about its own axis
    # (ADR-0026), in the direction it states. Checked in a frame where all three axes are away from park, so a shaft that
    # never turned cannot pass on X, Y or Z (T-0134)
    k = page.evaluate("""(() => { for (let i = 0; i < F.length; i++) { go(i, true); applyPose(to);
        const d = [to.x - PARK.x, to.y - PARK.y, to.z - PARK.z];
        if (['X', 'Y', 'Z'].every(a => Math.abs(AXIS[a][0] * d[0] + AXIS[a][1] * d[1] + AXIS[a][2] * d[2]) > 1)) return i; }
        return -1; })()""")
    assert k >= 0, "no frame of the session moves all three axes away from park"
    shafts = [i for i in placed if i.get("turns")]
    assert {i["turns"]["with"] for i in shafts} == {"X", "Y", "Z"}
    def motor(inst):                     # a shaft's own motor; a coupler or screw, the motor of the shaft it is coupled to (T-0151)
        return inst["turns"].get("coupled_to", inst["id"])[:-6]

    for inst in shafts:
        sense = inst["turns"]["sense"]
        assert sense["positive_travel"] in ("clockwise", "counter-clockwise") and sense["seen_from"] and "[assumed]" in sense["tag"]
        up = page.evaluate(f"""(() => {{ const m = instById['{inst['id']}'], b = new THREE.Box3().setFromObject(m),
            body = new THREE.Box3().setFromObject(instById['{motor(inst)}']); return b.max.y > body.max.y; }})()""")
        assert sense["positive_travel"] == ("counter-clockwise" if up else "clockwise"), inst["id"]   # about +z, seen from the tip
    for inst in shafts:
        got = page.evaluate(f"""(() => {{ const m = instById['{inst['id']}'], t = m.userData.inst.turns, dir = AXIS[t.with];
            const d = [to.x - PARK.x, to.y - PARK.y, to.z - PARK.z], s = d[0] * dir[0] + d[1] * dir[1] + d[2] * dir[2];
            const want = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), 2 * Math.PI * s / t.mm_per_turn);
            const c = new THREE.Box3().setFromObject(m).getCenter(new THREE.Vector3()), body = new THREE.Box3().setFromObject(instById['{motor(inst)}']).getCenter(new THREE.Vector3());
            return [Math.abs(m.quaternion.dot(want)), c.x - body.x, c.z - body.z, s]; }})()""")
        assert got[0] == pytest.approx(1.0, abs=1e-6) and abs(got[1]) < 0.3 and abs(got[2]) < 0.3, inst["id"]   # still on its motor's axis
        assert abs(got[3]) > 1.0, inst["id"]                                  # its axis has moved in this frame: X, Y and Z alike
    # and a click says which way, in words that hold for the way the axis is drawn, with the statement's own tag (T-0218)
    way = {"X": "right", "Y": "toward the front", "Z": "up"}
    for inst in shafts:
        t = inst["turns"]
        card = page.evaluate(f"(() => {{ show(instById['{inst['id']}']); const c = document.getElementById('part').textContent; show(null); return c; }})()")
        assert f"{t['sense']['positive_travel']} seen from {t['sense']['seen_from']}, while the " in card and f" moves {way[t['with']]}" in card, (inst["id"], card)
        assert t["sense"]["tag"] in card, inst["id"]
    # the tray the twin ejected is out by the twin's distance, along the manifest's tray axis
    out = page.evaluate("""(() => { go(F.length - 1, true); applyPose(to); const t = trays[DATA.stats.output]; return t.mesh.position.z - t.mesh.userData.home.z; })()""")
    assert out == pytest.approx(build.P.TRAY_EJECT_MM)
    less = without(tmp_path, "bin_lid")
    o2 = open_page(walk_through(less, tmp_path / "less"))
    assert o2.errors == []
    assert o2.page.evaluate("insts.length") == len(drawn(less)[1]) == len(placed) - sum(i["part"] == "bin_lid" for i in placed)
    assert o2.page.evaluate("insts.some(m => m.userData.inst.part == 'bin_lid')") is False


def doc_covers():
    return json.loads((build.ROOT / "demo" / "blueprint.json").read_text())["shell_off_hides"]


def test_a_screen_shows_on_its_glass(tmp_path):
    """A bought part whose model has a face (the touch display, T-0145) gets a picture of the app on that face: the page
    finds it from the manifest, not by name, and build.py holds the face to the model's box and an evidence tag."""
    doc, problems = build.assembly(comps=build.components()[0])
    assert not problems, problems
    faces = {n: p["model"]["face"] for n, p in doc["parts"].items() if (p.get("model") or {}).get("face")}
    assert list(faces) == ["touch_display"]
    f = faces["touch_display"]
    assert f["normal"] == [0, -1, 0] and f["centre_mm"][1] == 0 and f["pixels"] == [720, 1280]
    assert "m.userData.part.model && m.userData.part.model.face" in TEMPLATE
    broken = json.loads((build.ASSEMBLY_DIR / "assembly.json").read_text())
    broken["parts"]["touch_display"]["model"]["face"]["centre_mm"][1] = 5.0       # off the glass, inside the panel
    folder = tmp_path / "blueprint"
    shutil.copytree(build.ASSEMBLY_DIR, folder)
    (folder / "assembly.json").write_text(json.dumps(broken))
    _, problems = build.assembly(folder, build.components()[0])
    assert any("face" in p for p in problems), problems
