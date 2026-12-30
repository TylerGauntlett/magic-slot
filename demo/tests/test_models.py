"""A bought part that only demo/components.json places is drawn as its model (ADR-0026 decision 4, T-0133).

    python3 cad/assembly.py                      # once: writes cad/out/blueprint with the models' meshes
    npm ci --prefix demo && python3 -m pytest demo/tests/test_models.py -q     # the browser test: see conftest.py

`--check` fails on a component that names an unknown model, one whose box is not the model's outline, a moved_by
without a state the twin's frames carry, and a model mesh over the size budget. In a browser: all fifteen switches and
springs are the models' meshes; a lever is pressed only in the frames whose state says so; a spring's length follows
the plunger and the tray.
"""
import copy
import json
import sys
from pathlib import Path
from unittest import mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import build  # noqa: E402

pytestmark = pytest.mark.skipif(not (build.ASSEMBLY_DIR / "assembly.json").exists(),
                                reason="cad/out/blueprint is not built: run python3 cad/assembly.py")
FOLDER = build.ASSEMBLY_DIR


def models():
    return json.loads((FOLDER / "assembly.json").read_text())["models"]


def comps():
    return json.loads(build.COMPONENTS.read_text())


BOARDS = {"pi": "pi4b", "sd-card": "microsd", "board": "skr_mini_e3", "regulator": "ddr15g5", "dc-jack": "dc_jack_335_373", "brick": "gst90a24",
          "pi-supply": "pi_supply_15w"}


def test_the_boards_and_the_power_parts_are_models():
    assert {e["id"]: e.get("model") for e in comps()["components"] if e["id"] in BOARDS} == BOARDS


def test_a_model_of_several_bodies_is_held_to_one_parts_bytes():
    """Each body may be small and the part still too large: the 60 kB are the part's (ADR-0026 decision 6, T-0535)."""
    m = models()
    for b in m["pi4b"]["bodies"].values():
        b["mesh_bytes"] = build.MODEL_MAX_BYTES // 2
    _, problems = build.loose_models(FOLDER, m, comps())
    assert any("pi4b: its 4 meshes are 120000 bytes together" in p for p in problems), problems


def test_the_page_draws_every_body_of_a_board_in_its_colour(built, open_page):
    lm = models()
    page = open_page(built).hold().page
    got = page.evaluate("""ids => Object.fromEntries(ids.map(id => { const m = byPart[id];
        return [id, [m, ...m.children].filter(o => o.isMesh).map(o => [o.geometry.index ? o.geometry.index.count / 3 : o.geometry.attributes.position.count / 3,
                     o.material.color.toArray().map(v => +v.toFixed(3))])]; }))""", list(BOARDS))
    for cid, name in BOARDS.items():
        want = [b["triangles"] for b in lm[name]["bodies"].values()]
        assert sorted(t for t, _ in got[cid]) == sorted(want), cid
        assert len({tuple(c) for _, c in got[cid]}) == len(want), f"{cid}: two bodies in one colour"


AIR = {"cup": "fsga11", "cup-fitting": "kq2h04_m5a", "tee": "kq2t04", "vacuum-sensor": "sen16476", "pump": "kvp04", "valve": "ev3",
       "valve-fitting-in": "kq2h03_32a", "valve-fitting-out": "kq2h03_32a"}


def test_the_air_parts_are_models_within_one_parts_bytes():
    lm = models()
    assert {e["id"]: e.get("model") for e in comps()["components"] if e["id"] in AIR} == AIR
    for name in AIR.values():
        assert sum(b["mesh_bytes"] for b in lm[name]["bodies"].values()) <= build.MODEL_MAX_BYTES, name


def test_the_pump_and_the_valve_stay_inside_their_boxes():
    """Their places in the base are checked by those boxes (base_layout.py, the sweep), so the drawn shape may not leave them (T-0536)."""
    lm = models()
    for name in ("kvp04", "ev3"):
        half = [v / 2 for v in lm[name]["envelope_mm"]]
        for body, b in lm[name]["bodies"].items():
            lo, hi = b["bbox_mm"]
            assert all(-h - 0.01 <= a and c <= h + 0.01 for h, a, c in zip(half, lo, hi)), (name, body)


def test_the_valves_fittings_stand_in_its_ports_and_the_tubes_end_in_their_mouths():
    """Each fitting's shoulder lies on the flat its port is in, on the port's axis, and a 4 mm tube ends at its button's face (T-0555)."""
    # only the sizes at the top of the files are read, so build123d, which the demo job does not install, is stood in for
    with mock.patch.dict(sys.modules, {"build123d": mock.MagicMock()}), mock.patch.object(sys, "path", [str(build.ROOT / "cad"), *sys.path]):
        for name in [m for m in sys.modules if m.split(".")[0] == "bought"]:
            del sys.modules[name]
        from bought import ev3, kq2h03_32a, kq2
    c = comps()
    at, runs = {e["id"]: e for e in c["components"]}, {e["id"]: e for e in c["paths"]}
    x, y, z = at["valve"]["position_mm"]
    z += ev3.PORT_Z - ev3.HEIGHT / 2
    for side, s, tube, end in (("in", -1, "t-pump-valve", -1), ("out", 1, "t-valve-tee", 0)):
        f, face = at[f"valve-fitting-{side}"], x + s * ev3.BASE[1] / 2
        assert f["bom_id"] == "S-090" and f["rotation_deg"] == [0, 90 * s, 0], side
        assert f["position_mm"] == pytest.approx([face + s * kq2h03_32a.ABOVE / 2, y, z], abs=0.05), side
        assert runs[tube]["points_mm"][end] == pytest.approx([face + s * kq2h03_32a.ABOVE, y, z], abs=0.05), side
        assert runs[tube]["diameter_mm"] == kq2.TUBE_D and runs[tube]["bom_id"] == "S-011", side
    assert kq2h03_32a.KEEP[0] < ev3.PORT_Z < kq2h03_32a.KEEP[1]      # a corner of the nut reaches below the deck's top: the pocket there (cad NUT_POCKET, T-0562) is needed


def test_the_air_parts_are_drawn_whole_and_the_cup_moves_with_the_head(built, open_page):
    lm = models()
    page = open_page(built).hold().page
    got = page.evaluate("""ids => Object.fromEntries(ids.map(id => [id, [byPart[id], ...byPart[id].children].filter(o => o.isMesh)
        .map(o => o.geometry.index ? o.geometry.index.count / 3 : o.geometry.attributes.position.count / 3)]))""", list(AIR))
    for cid, name in AIR.items():
        assert sorted(got[cid]) == sorted(b["triangles"] for b in lm[name]["bodies"].values()), cid
    moved = page.evaluate("""() => { const at = d => { applyPose(d); return ["cup", "cup-fitting", "pump"].map(i => byPart[i].position.toArray()); };
        const a = at({ ...to }), b = at({ ...to, x: to.x + 50, z: to.z + 20 }); applyPose(to);
        return a.map((p, i) => p.map((v, k) => +(b[i][k] - v).toFixed(3))); }""")
    assert moved[0] == moved[1] == [50, 20, 0] and moved[2] == [0, 0, 0]


def test_seven_switches_and_the_plungers_spring_name_a_model_and_pass():
    c = comps()
    named = {e["id"]: e["model"] for e in c["components"] if e.get("model")}
    assert sorted(named.values()).count("d2f_01fl") == 7 and sorted(named.values()).count("s016_spring") == 1      # the plunger's (cad's head has one, T-0554); the tray springs went with the pop (T-0134)
    _, problems = build.loose_models(FOLDER, models(), c)
    assert problems == []


@pytest.mark.parametrize("change, says", [
    (lambda e: e.update(model="nope"), "which cad/bought does not build"),
    (lambda e: e.update(size_mm=[12.8, 5.8, 9.0]), "is not model d2f_01fl's outline"),
    (lambda e: e.update(moved_by={"by": "vacuum", "tag": "[assumed]"}), "moved_by must say by one of"),
    (lambda e: e.update(moved_by={"by": "op", "op": "wiggle", "tag": "[assumed]"}), "which is not a twin command"),
    (lambda e: e.update(moved_by={"by": "slide", "tag": "[assumed]"}), "names no tray"),
    (lambda e: e.update(moved_by={"by": "down"}), "evidence tag"),
    (lambda e: e.update(moved_by={"by": "held", "tag": "[assumed]"}), "a held lever states its angle"),
    (lambda e: e.update(moved_by={"by": "held", "deg": 30, "tag": "[assumed]"}), "a held lever states its angle"),
])
def test_a_wrong_switch_entry_fails(change, says):
    c = comps()
    change(next(e for e in c["components"] if e["id"] == "cup-switch"))
    _, problems = build.loose_models(FOLDER, models(), c)
    assert any(says in p for p in problems), problems


def test_a_spring_longer_than_free_or_without_its_travel_fails():
    c = comps()
    spring = next(e for e in c["components"] if e["id"] == "plunger-spring-1")
    spring["size_mm"][2] = 40.0
    _, problems = build.loose_models(FOLDER, models(), c)
    assert any("outside model s016_spring's solid and free" in p for p in problems)
    c = comps()
    next(e for e in c["components"] if e["id"] == "plunger-spring-1")["moved_by"].pop("mm")
    _, problems = build.loose_models(FOLDER, models(), c)
    assert any("plunger's travel" in p for p in problems)


def test_a_model_over_the_budget_fails():
    m = copy.deepcopy(models())
    m["s016_spring"]["bodies"]["body"]["mesh_bytes"] = build.MODEL_MAX_BYTES + 1
    _, problems = build.loose_models(FOLDER, m, comps())
    assert any("over the" in p and "s016_spring" in p for p in problems)


def test_the_page_draws_the_models_and_moves_them_by_the_frames(built, open_page):
    lm = models()
    o = open_page(built).hold()
    page, errors = o.page, o.errors
    assert errors == []
    drawn = page.evaluate("partMeshes.filter(m => m.userData.model).map(m => [m.userData.comp.id, m.userData.comp.model, m.geometry.attributes.position.count / 3, !!m.userData.lever])")
    by = {}
    for cid, name, tris, lever in drawn:
        by.setdefault(name, []).append(cid)
        assert tris == lm[name]["bodies"]["body"]["triangles"] and lever == (name == "d2f_01fl"), cid
    # seven switches, the plunger's spring and the T8 nut (T-0151); the pinion is cad's own instance since T-0190
    # the boards and the power parts (T-0535) and the air parts (T-0536), one each, but for the valve's two fittings (T-0555)
    assert {k: len(v) for k, v in by.items()} == {"d2f_01fl": 7, "s016_spring": 1, "t8_nut": 1, **{k: 1 for k in (*BOARDS.values(), *AIR.values())}, "kq2h03_32a": 2}

    def state(i):
        return page.evaluate(f"""(() => {{ go({i}, true); applyPose(to); const out = {{}};
            for (const m of partMeshes.filter(m => m.userData.model)) {{
              const u = m.userData, l = u.lever;
              out[u.comp.id] = l ? 2 * Math.acos(Math.min(1, Math.abs(l.quaternion.w))) * 180 / Math.PI
                                 : new THREE.Box3().setFromObject(m).getSize(new THREE.Vector3()).toArray(); }}
            return out; }})()""")

    frames = json.loads((built.parent / "trace.json").read_text())["frames"]
    mv = lm["d2f_01fl"]["moves"]["lever"]
    free, pressed = mv["free_deg"], mv["pressed_deg"]
    touch = next(f["i"] for f in frames if f["op"] == "touch")
    travel = next(f["i"] for f in frames if f["op"] == "goto_pocket")
    home = next(f["i"] for f in frames if f["op"] == "home")
    last = len(frames) - 1
    out = str(json.loads((built.parent / "trace.json").read_text())["stats"]["output"])
    at_touch, at_travel, at_home, at_end = state(touch), state(travel), state(home), state(last)
    assert at_touch["cup-switch"] == pytest.approx(pressed, abs=0.01) and at_travel["cup-switch"] == pytest.approx(free, abs=0.01)
    # the lift's home switch rides the ceiling: one angle, partly pressed, in every frame (T-0218)
    held = next(e["moved_by"]["deg"] for e in comps()["components"] if e["id"] == "z-home-switch")
    assert pressed < held < free and all(s["z-home-switch"] == pytest.approx(held, abs=0.01) for s in (at_touch, at_travel, at_home, at_end))
    for s in ("x-home-switch", "y-home-switch"):
        assert at_home[s] == pytest.approx(pressed, abs=0.01) and at_travel[s] == pytest.approx(free, abs=0.01), s
    # the output tray is out at the end: its switch is released, the others stay pressed; and it is home in a travel frame
    assert at_end[f"tray-switch-{out}"] == pytest.approx(free, abs=0.01)
    assert all(at_end[f"tray-switch-{t}"] == pytest.approx(pressed, abs=0.01) for t in ("10", "11", "12") if t != out)
    assert at_travel[f"tray-switch-{out}"] == pytest.approx(pressed, abs=0.01)
    # plunger springs: 1 mm shorter on a stack (vertical: three's y)
    assert at_travel["plunger-spring-1"][1] - at_touch["plunger-spring-1"][1] == pytest.approx(1.0, abs=0.05)
    assert errors == []


def test_a_click_on_a_lever_names_its_switch(built, open_page):
    """A lever is a child of its switch's mesh: a ray that crosses the lever and misses the case names the switch (T-0151)."""
    o = open_page(built).hold()
    got = o.page.evaluate("""(() => {
      const travel = F.findIndex(f => f.op === "goto_pocket"); go(travel, true); applyPose(to);
      const out = {};
      for (const id of ["cup-switch", "z-home-switch", "tray-switch-10"]) {
        const m = byPart[id], l = m.userData.lever; M.updateMatrixWorld(true);
        const all = insts.concat(partMeshes, pathMeshes, contextMeshes), was = all.map(x => x.visible);
        all.forEach(x => { x.visible = x === m; });
        const lb = new THREE.Box3().setFromObject(l), r = new THREE.Raycaster(), n = 6;
        let found = null;
        for (const d of [[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]]) {
          const dir = new THREE.Vector3(...d), k = d.findIndex(v => v);
          for (let i = 1; i < n && !found; i++) for (let j = 1; j < n && !found; j++) {
            const p = lb.getCenter(new THREE.Vector3()), a = [0, 1, 2].filter(q => q !== k), lo = lb.min.toArray(), hi = lb.max.toArray(), c = p.toArray();
            c[a[0]] = lo[a[0]] + (hi[a[0]] - lo[a[0]]) * i / n; c[a[1]] = lo[a[1]] + (hi[a[1]] - lo[a[1]]) * j / n;
            c[k] -= d[k] * 1000; r.set(new THREE.Vector3(...c), dir);
            if (r.intersectObject(l, false).length && !r.intersectObject(m, false).length) found = r.ray.clone();
          }
          if (found) break;
        }
        const ray = new THREE.Raycaster(); if (found) ray.ray.copy(found);
        out[id] = { found: !!found, picked: found ? (pickRay(ray) || {}).userData?.comp?.id || null : null,
                    old: found ? ray.intersectObjects(all.filter(x => x.visible), false).length : null };
        show(found ? pickRay(ray) : null);
        out[id].card = document.getElementById("part").textContent;
        all.forEach((x, i) => { x.visible = was[i]; });
      }
      return out; })()""")
    assert o.errors == []
    for cid, r in got.items():
        assert r["found"], f"{cid}: no ray crosses its lever clear of the case"
        assert r["old"] == 0, f"{cid}: the test ray hits the case; it would not prove the lever is picked"
        assert r["picked"] == cid and cid in r["card"], (cid, r)
