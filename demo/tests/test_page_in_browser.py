"""The built blueprint page, loaded in a browser (T-0111): it starts with no console error, and one click on a part
identifies it in the right-hand panel. Run by the `demo` workflow; locally:

    python3 cad/assembly.py && npm ci --prefix demo && python3 -m pytest demo/tests/test_page_in_browser.py -q
"""
import subprocess
import sys

import pytest

import build
from conftest import need


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    need((build.ASSEMBLY_DIR / "assembly.json").exists(), "cad/out/blueprint is not built: run python3 cad/assembly.py")
    out = tmp_path_factory.mktemp("dist")
    subprocess.run([sys.executable, str(build.ROOT / "demo" / "build.py"), "--blueprint", str(build.ASSEMBLY_DIR), "--out", str(out)],
                   check=True, capture_output=True)
    return out / "index.html"


def test_the_page_starts_with_no_console_error(built, open_page):
    o = open_page(built)
    assert o.errors == []
    assert o.page.evaluate("typeof THREE !== 'undefined' && insts.length > 0 && partMeshes.length > 0")
    for mode in ("closed", "xray", "open"):             # each view, at the last frame of the replay
        o.page.evaluate(f"setShell('{mode}'); go(F.length - 1, true)")
        o.page.wait_for_timeout(100)
    assert o.errors == []


def test_a_broken_page_is_caught(built, open_page, tmp_path):
    """The check bites: a page whose script throws fails it."""
    bad = tmp_path / "bad.html"
    bad.write_text(built.read_text().replace("requestAnimationFrame(loop);", "requestAnimationFrame(loop); undefinedThing();"))
    assert any("undefinedThing" in e for e in open_page(bad).errors)


# A part to click: one whose centre on screen is not hidden behind anything else, so the click lands on it.
CLEAR_SHOT = """(pool) => {
  setShell('xray'); go(0, true); applyPose(to); renderer.render(scene, camera);
  const r = renderer.domElement.getBoundingClientRect(), list = pool === 'bought' ? partMeshes : insts.filter(m => !m.userData.shell);
  for (const m of list) {
    if (!m.visible) continue;
    const c = new THREE.Box3().setFromObject(m).getCenter(new THREE.Vector3()).project(camera);
    if (Math.abs(c.x) > 0.9 || Math.abs(c.y) > 0.9 || c.z > 1) continue;
    const x = r.left + (c.x + 1) / 2 * r.width, y = r.top + (1 - c.y) / 2 * r.height;
    if (pick(x, y) === m) {
      const u = m.userData;
      return { x, y, id: u.comp ? u.comp.id : u.inst.id, name: u.comp ? u.comp.name : u.inst.part, bom: u.comp ? u.comp.bom_id : null };
    }
  }
  return null;
}"""


@pytest.mark.parametrize("pool", ["bought", "printed"])
def test_one_click_identifies_a_part(built, open_page, pool):
    o = open_page(built)
    target = o.page.evaluate(CLEAR_SHOT, pool)
    assert target, f"no {pool} part is clear to click in the X-ray view"
    before = o.page.inner_text("#part")
    o.page.mouse.click(target["x"], target["y"])        # a real click: pointerdown and pointerup at the same place
    o.page.wait_for_timeout(100)
    shown = o.page.inner_text("#part")
    assert shown != before and target["id"] in shown, f"clicked {target['id']}, the panel says: {shown[:200]}"
    if pool == "bought":
        assert target["name"] in shown and "Owning lane" in shown and (target["bom"] or "—") in shown
    else:
        assert target["name"] in shown and "Source" in shown
    assert o.errors == []


def test_the_panel_shows_where_the_machine_time_goes(built, open_page):
    """T-0082 put the twin's time per command kind in the page data; the Session panel shows it, largest first."""
    o = open_page(built)
    time_by = o.page.evaluate("DATA.stats.time_by")
    shown = o.page.inner_text("#timeBy").splitlines()
    assert time_by and [line.split()[0] for line in shown] == list(time_by)
    assert sum(time_by.values()) == pytest.approx(o.page.evaluate("DATA.stats.machine_seconds"), abs=1)
    assert o.errors == []


def test_the_tower_screen_follows_the_replay(built, open_page):
    """The touch display's glass shows the app's Home, redrawn from the frame the replay is on (T-0145)."""
    o = open_page(built)
    shot = "(i) => { go(i, true); return screens[0].c.toDataURL(); }"
    assert o.page.evaluate("screens.length") == 1
    first, last = o.page.evaluate(shot, 1), o.page.evaluate(shot, o.page.evaluate("F.length - 1"))
    assert first != last
    assert o.page.evaluate("screenState(F[F.length - 1]).st[0]") == "Done"
    assert o.errors == []


def test_the_cable_chains_roll_with_the_machine(built, open_page):
    """T-0406: at every pose each chain's fixed end stays where cad ties it and its moving end goes with what it is tied to."""
    o = open_page(built)
    rows = o.page.evaluate("""() => {
      setShell('open'); const out = [];
      for (const d of [[0, 0, 0], [649, 0, 100], [300, 0, -41]]) {
        applyPose({ x: PARK.x + d[0], y: PARK.y, z: PARK.z + d[2] });
        for (const m of insts.filter(m => m.userData.rig)) {
          const L = m.userData.part.loop, links = loopLinks(L, { x: d[0], y: 0, z: d[2] }), g = m.geometry; g.computeBoundingBox();
          const b = g.boundingBox.clone().translate(m.position), last = links[links.length - 1].o;
          const f = RIDE_SHIFT(L.fixed_rides, { x: d[0], z: d[2] }), mv = RIDE_SHIFT(L.moving_rides, { x: d[0], z: d[2] });
          out.push({ id: m.userData.inst.id, links: links.length,
            fixed: links[0].o.map((v, i) => v - (L.fixed_mm[i] + f[i] - L.along[i] * L.pitch_mm / 2)),
            moving: last.map((v, i) => v - (L.moving_mm[i] + mv[i] - L.along[i] * L.pitch_mm / 2)),
            holds: b.containsPoint(v3(links[0].o)) && b.containsPoint(v3(last)) });
        }
      }
      return out;
    }""")
    assert {(r["id"], r["links"]) for r in rows} == {("base_umbilical", 30), ("mast_umbilical", 13)} and len(rows) == 6
    for r in rows:
        assert max(abs(v) for v in r["fixed"] + r["moving"]) < 1e-6 and r["holds"], r
    assert o.errors == []
