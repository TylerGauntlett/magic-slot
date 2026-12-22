"""The covers coming off in the blueprint (T-0152, ADR-0018, Tyler's O-1): the `Covers off` control takes each of the
eight covers off and puts it back, one at a time, on the path cad states once (bin_shell.COVER_OFF, written into the
manifest as each cover's `comes_off`). The page only plays that path; these tests check it plays it truly.

The expected places are worked out here from the manifest alone (the cover's drawn box, the hinge line and the poses),
not from the page's own code. Run by the `demo` workflow; locally:

    python3 cad/assembly.py && npm ci --prefix demo && python3 -m pytest demo/tests/test_covers_in_browser.py -q
"""
import json
import math

import pytest

from test_page_in_browser import built  # noqa: F401  (the module fixture: the page built from cad/out/blueprint)
import build

# The world box (in cad's mm: x along the wall, y toward the back, z up) of one instance, as the page draws it now.
BOX = """(id) => {
  applyPose(pose); M.updateMatrixWorld(true);
  const b = new THREE.Box3().setFromObject(instById[id]), lo = b.min, hi = b.max, s = 1 / M.scale.x;
  // the page maps cad (x, y, z) to three (x, z, -y) inside the group M; undo M's own offset and scale
  const o = M.position;
  return [[(lo.x - o.x) * s, -(hi.z - o.z) * s, (lo.y - o.y) * s], [(hi.x - o.x) * s, -(lo.z - o.z) * s, (hi.y - o.y) * s]];
}"""


def manifest():
    return json.loads((build.ASSEMBLY_DIR / "assembly.json").read_text())


def covers():
    return [i for i in manifest()["instances"] if "comes_off" in i]


def rest_box(c):
    """Where a cover sits, from the manifest alone: its instance's place plus its part's drawn box (instances carry no
    rotation, so the box is the part's box moved)."""
    lo, hi = manifest()["parts"][c["part"]]["bbox_mm"]
    return [[p + v for p, v in zip(c["position_mm"], lo)], [p + v for p, v in zip(c["position_mm"], hi)]]


def expected_box(box, pose, hinge):
    """The drawn box of a cover at one pose: turned about the hinge line (along x) so its head goes toward +y, then
    lifted and moved back. A box's turned corners bound the turned part, and for these flat plates they touch it."""
    tilt, lift, back = pose
    a = math.radians(tilt)
    pts = []
    for x in (box[0][0], box[1][0]):
        for y in (box[0][1], box[1][1]):
            for z in (box[0][2], box[1][2]):
                if tilt and hinge:
                    hy, hz = hinge
                    dy, dz = y - hy, z - hz
                    y, z = hy + dy * math.cos(a) + dz * math.sin(a), hz - dy * math.sin(a) + dz * math.cos(a)
                pts.append((x, y + back, z + lift))
    return [[min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]]


def at_rest(o):
    """The page at the first frame with the whole wall standing (the replay opens with a column being added, T-0171), not exploded, with the shell shown, so the covers stand where the manifest puts them."""
    o.page.evaluate("setShell('closed'); go(F.findIndex(f => f.grow == null), true); explodeK = explodeTo = 0; pose = to; applyPose(pose)")


def set_k(o, cid, k):
    o.page.evaluate("([id, k]) => { coverK[id] = k; applyPose(pose); }", [cid, k])


def test_every_cover_is_played_and_held_by_its_magnets(built, open_page):  # noqa: F811
    """Today eight covers and 32 magnets (cad finding T-0124); the count follows the manifest, so a cad change that
    cuts the lids into more pieces (T-0188) changes the page without touching this test."""
    o = open_page(built)
    n = len(covers())
    assert n >= 8 and o.page.evaluate("COVERS.length") == n
    cf = manifest()["cover_fixing"]
    assert (cf["covers"], cf["magnets"], cf["magnet_mm"], cf["pairs_per_cover"]) == (n, 4 * n, [6.0, 3.0], 2)
    for c in covers():
        seated = [i for i in manifest()["instances"] if i.get("seated_in") == c["id"]]
        assert sum(1 for i in seated if not i.get("closes")) == 2, c["id"]           # the two that hold it
        sensing = [i["closes"] for i in seated if i.get("closes")]                    # and the one its reed sees (T-0270)
        assert len(sensing) == 1 and any(i["id"] == sensing[0] and i["part"] == "cover_reed" for i in manifest()["instances"]), c["id"]
        said = o.page.evaluate("id => coverHeld(instById[id])", c["id"])
        assert "(2 pairs, 4 magnets), and one more that closes the reed sensor" in said, said
        assert c["comes_off"]["take_off_n"] < cf["max_take_off_n"], c["id"]
    assert o.errors == []


@pytest.mark.parametrize("which", ["last", "tilted"])
def test_each_cover_goes_where_cads_path_puts_it(built, open_page, which):  # noqa: F811
    """At its last pose (lids lifted clear, back covers carried away) and, for back covers, at full tilt with the foot
    still down: the page's box for every cover matches the box worked out from the manifest within 1.5 mm."""
    o = open_page(built)
    at_rest(o)
    A = manifest()
    for c in covers():
        off, box0 = c["comes_off"], rest_box(c)
        at0 = o.page.evaluate(BOX, c["id"])         # the page puts it where the manifest does before it moves
        for g, w in zip(sum(at0, []), sum(box0, [])):
            assert g == pytest.approx(w, abs=0.05), f"{c['id']} at rest: page {at0}, manifest {box0}"
        if which == "last":
            i = len(off["poses"])
        else:
            if not off["hinge_yz_mm"]:
                continue
            top = max(p[0] for p in off["poses"])
            i = 1 + next(n for n, p in enumerate(off["poses"]) if p[0] == top and p[1] == 0 and p[2] == 0)
        k = o.page.evaluate("([id, i]) => instById[id].userData.inst.comes_off.page.cum[i]", [c["id"], i])
        set_k(o, c["id"], k)
        got = o.page.evaluate(BOX, c["id"])
        want = expected_box(box0, off["poses"][i - 1], off["hinge_yz_mm"])
        for g, w in zip(sum(got, []), sum(want, [])):
            assert g == pytest.approx(w, abs=1.5), f"{c['id']} at pose {i} ({which}): page {got}, cad's path {want}"
        if which == "last":                             # off and clear: above the wall, or behind it
            if off["hinge_yz_mm"]:
                assert got[0][1] > box0[1][1], f"{c['id']} is not clear behind the wall at its last pose"
            else:
                assert got[0][2] > box0[1][2], f"{c['id']} is not clear above where it sat"
            for m in (i for i in A["instances"] if i.get("seated_in") == c["id"]):   # its magnets go with it
                mb = o.page.evaluate(BOX, m["id"])
                set_k(o, c["id"], 0)
                m0 = o.page.evaluate(BOX, m["id"])
                set_k(o, c["id"], k)
                moved = [b - a for a, b in zip(m0[0], mb[0])]
                assert moved[1] > 1 or moved[2] > 1, f"magnet {m['id']} stayed behind when {c['id']} came off"
        set_k(o, c["id"], 0)
        back = o.page.evaluate(BOX, c["id"])
        for g, w in zip(sum(back, []), sum(box0, [])):
            assert g == pytest.approx(w, abs=0.01), f"{c['id']} did not go back to where it sits"
    assert o.errors == []


def test_the_control_takes_each_off_and_puts_it_back(built, open_page):  # noqa: F811
    """`Covers off` walks every cover in turn: each is off (and only it) while its turn holds, back on after; the
    key names what holds them, with tags; the button stops it and nothing is left off."""
    o = open_page(built)
    at_rest(o)
    o.page.click("#coversBtn")
    assert o.page.is_visible("#coverkey")
    key, cf = o.page.inner_text("#coverkey"), manifest()["cover_fixing"]
    assert f"{cf['magnets']} magnets" in key and "6 × 3 mm" in key and "[verified:" in key and "[assumed]" in key and " N " in key
    # Step the control by hand, with made-up times, so the test does not wait the real 30 s. The page's own loop has
    # been stepping it at the real pace since the click (seconds, under software rendering), so start the run again
    # from the first cover inside this one synchronous call, where that loop cannot run between steps.
    seen = o.page.evaluate("""() => {
      coversShow(false); coversShow(true);
      const seen = [], s = speed();
      let now = coverRun.t0;
      while (coverRun) {
        const id = COVERS[coverRun.i].userData.inst.id;
        now += (COVER_MS.off + COVER_MS.hold / 2) / s; coversStep(now);
        const off = Object.entries(coverK).filter(([, k]) => k > 0).map(([i]) => i);
        const text = document.getElementById('coverkey').innerText;
        now += (COVER_MS.hold / 2 + COVER_MS.on + 1) / s; coversStep(now);
        seen.push({ id, off, k_after: coverK[id], text });
      }
      return seen;
    }""")
    ids = [c["id"] for c in covers()]
    assert sorted(s["id"] for s in seen) == sorted(ids)
    for s in seen:
        assert s["off"] == [s["id"]], f"while {s['id']} is off, these are off: {s['off']}"
        assert s["k_after"] == 0 and s["id"] in s["text"] and "N to take off" in s["text"]
    assert not o.page.is_visible("#coverkey") and o.page.inner_text("#coversBtn") == "Covers off"
    o.page.click("#coversBtn")                          # start again, then stop it half way: everything goes back on
    o.page.wait_for_timeout(600)
    o.page.click("#coversBtn")
    assert all(k == 0 for k in o.page.evaluate("Object.values(coverK)"))
    assert o.errors == []


def test_a_cover_names_its_way_off_when_clicked(built, open_page):  # noqa: F811
    o = open_page(built)
    at_rest(o)
    o.page.evaluate("show(instById['back0'])")
    shown = o.page.inner_text("#part")
    assert "Comes off" in shown and "7.5°" in shown and "N to take off" in shown
    assert o.errors == []
