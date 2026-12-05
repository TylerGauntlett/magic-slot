"""A bought part that only demo/components.json places is drawn as its model (ADR-0026 decision 4, T-0133).

    python3 cad/assembly.py                      # once: writes cad/out/blueprint with the models' meshes
    THREE_DIR=<folder of `npm i three@0.128.0`> python3 -m pytest demo/tests/test_models.py -q

`--check` fails on a component that names an unknown model, one whose box is not the model's outline, a moved_by
without a state the twin's frames carry, and a model mesh over the size budget. In a browser: all fifteen switches and
springs are the models' meshes; a lever is pressed only in the frames whose state says so; a spring's length follows
the plunger and the tray.
"""
import copy
import json
import os
import subprocess
import sys
from pathlib import Path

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


def test_fifteen_switches_and_springs_name_a_model_and_pass():
    c = comps()
    named = {e["id"]: e["model"] for e in c["components"] if e.get("model")}
    assert sorted(named.values()).count("d2f_01fl") == 7 and sorted(named.values()).count("s016_spring") == 8
    _, problems = build.loose_models(FOLDER, models(), c)
    assert problems == []


@pytest.mark.parametrize("change, says", [
    (lambda e: e.update(model="nope"), "which cad/bought does not build"),
    (lambda e: e.update(size_mm=[12.8, 5.8, 9.0]), "is not model d2f_01fl's outline"),
    (lambda e: e.update(moved_by={"by": "vacuum", "tag": "[assumed]"}), "moved_by must say by one of"),
    (lambda e: e.update(moved_by={"by": "op", "op": "wiggle", "tag": "[assumed]"}), "which is not a twin command"),
    (lambda e: e.update(moved_by={"by": "slide", "tag": "[assumed]"}), "names no tray"),
    (lambda e: e.update(moved_by={"by": "down"}), "evidence tag"),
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


def test_the_page_draws_the_models_and_moves_them_by_the_frames(tmp_path):
    playwright = pytest.importorskip("playwright.sync_api")
    three = os.environ.get("THREE_DIR")
    if not three:
        pytest.skip("set THREE_DIR to a local three@0.128.0")
    subprocess.run([sys.executable, str(build.ROOT / "demo" / "build.py"), "--blueprint", str(FOLDER), "--out", str(tmp_path)],
                   check=True, capture_output=True)
    html = (tmp_path / "index.html").read_text()
    html = html.replace("https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js", f"file://{three}/build/three.min.js")
    html = html.replace("https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js", f"file://{three}/examples/js/controls/OrbitControls.js")
    (tmp_path / "local.html").write_text(html)
    lm = models()
    with playwright.sync_playwright() as p:
        browser = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(f"file://{tmp_path / 'local.html'}")
        page.wait_for_timeout(800)
        assert errors == []
        drawn = page.evaluate("partMeshes.filter(m => m.userData.model).map(m => [m.userData.comp.id, m.geometry.attributes.position.count / 3, !!m.userData.lever])")
        assert len(drawn) == 15
        for cid, tris, lever in drawn:
            name = "d2f_01fl" if "switch" in cid else "s016_spring"
            assert tris == lm[name]["bodies"]["body"]["triangles"] and lever == (name == "d2f_01fl"), cid

        def state(i):
            return page.evaluate(f"""(() => {{ go({i}, true); applyPose(to); const out = {{}};
                for (const m of partMeshes.filter(m => m.userData.model)) {{
                  const u = m.userData, l = u.lever;
                  out[u.comp.id] = l ? 2 * Math.acos(Math.min(1, Math.abs(l.quaternion.w))) * 180 / Math.PI
                                     : new THREE.Box3().setFromObject(m).getSize(new THREE.Vector3()).toArray(); }}
                return out; }})()""")

        frames = json.loads((tmp_path / "trace.json").read_text())["frames"]
        mv = lm["d2f_01fl"]["moves"]["lever"]
        free, pressed = mv["free_deg"], mv["pressed_deg"]
        touch = next(f["i"] for f in frames if f["op"] == "touch")
        travel = next(f["i"] for f in frames if f["op"] == "goto_pocket")
        home = next(f["i"] for f in frames if f["op"] == "home")
        last = len(frames) - 1
        out = str(json.loads((tmp_path / "trace.json").read_text())["stats"]["output"])
        at_touch, at_travel, at_home, at_end = state(touch), state(travel), state(home), state(last)
        assert at_touch["cup-switch"] == pytest.approx(pressed, abs=0.01) and at_travel["cup-switch"] == pytest.approx(free, abs=0.01)
        for s in ("x-home-switch", "y-home-switch", "z-home-switch"):
            assert at_home[s] == pytest.approx(pressed, abs=0.01) and at_travel[s] == pytest.approx(free, abs=0.01), s
        # the output tray is out at the end: its switch is released, the others stay pressed; and it is home in a travel frame
        assert at_end[f"tray-switch-{out}"] == pytest.approx(free, abs=0.01)
        assert all(at_end[f"tray-switch-{t}"] == pytest.approx(pressed, abs=0.01) for t in ("28", "29", "30") if t != out)
        assert at_travel[f"tray-switch-{out}"] == pytest.approx(pressed, abs=0.01)
        # plunger springs: 1 mm shorter on a stack (vertical: three's y); tray springs: at free length when their tray is out
        assert at_travel["plunger-spring-1"][1] - at_touch["plunger-spring-1"][1] == pytest.approx(1.0, abs=0.05)
        assert at_end[f"tray-spring-{out}-1"][2] == pytest.approx(lm["s016_spring"]["envelope_mm"][2], abs=0.1)
        assert at_travel[f"tray-spring-{out}-1"][2] == pytest.approx(33.0, abs=0.1)
        assert errors == []
        browser.close()
