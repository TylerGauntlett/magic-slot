"""A column going on in the blueprint (T-0171, ADR-0027, Tyler's O-5): the starter, the person's steps, the rails and the
rack meeting, the end cap further out, the cart's run to it, and the count and the room before and after. Where a piece
should stand comes from cad's manifest, not from the page. Run by the `demo` workflow; locally:

    python3 cad/assembly.py && npm ci --prefix demo && python3 -m pytest demo/tests/test_grow_in_browser.py -q
"""
import copy
import json

import pytest

import build
from test_covers_in_browser import BOX, manifest, rest_box
from test_page_in_browser import built  # noqa: F401  (the module fixture)

SHOW = "([i, k]) => { go(i, true); playing = false; growK = k; pose = to; applyPose(pose); }"


TOOLS = [t["id"] for t in build.GROW["tools"]]
TOOL_BOX = BOX.replace("instById[id]", "tools.find(m => m.userData.inst.id === id)")
SEEN = "tools.filter(m => m.visible).map(m => m.userData.inst.id)"


def at(o, i, k):
    """The page held at frame `i`, its step `k` of the way: the page's own loop is stopped, so nothing moves in between."""
    o.page.evaluate("requestAnimationFrame = () => 0")
    o.page.evaluate(SHOW, [i, k])


def frames(o):
    return o.page.evaluate("F.map(f => ({ i: f.i, op: f.op, grow: f.grow ?? null, wall: f.wall, phase: f.phase }))")


def near(got, want, tol=0.05):
    return all(abs(g - w) <= tol for g, w in zip(sum(got, []), sum(want, [])))


def unit(uid):
    return next(u for u in manifest()["wall"]["units"] if u["id"] == uid)


def by_id():
    return {i["id"]: i for i in manifest()["instances"]}


def test_it_opens_on_the_starter_alone(built, open_page):  # noqa: F811
    o = open_page(built)
    at(o, 0, 1)
    assert not o.page.evaluate("ids => ids.some(i => instById[i].visible)", unit("addon-1")["instances"])
    moved = manifest()["wall"]["grows"]["cap_moves_mm_per_column"]
    want = [[c[0] - moved, c[1], c[2]] for c in rest_box(by_id()["cap_base"])]
    assert near(o.page.evaluate(BOX, "cap_base"), want)
    assert o.page.evaluate("extras.filter(e => e.visible && e.userData.bin && ['bin20', 'bin21'].includes(e.userData.bin)).length") == 0
    assert o.errors == []


def test_each_step_ends_with_its_pieces_where_cad_draws_them(built, open_page):  # noqa: F811
    o = open_page(built)
    inst, fs = by_id(), frames(o)
    steps = [s for s in build.GROW["steps"] if s["op"] != "cap_off"]
    for step in steps:
        i = next(f["i"] for f in fs if f["op"] == step["op"])
        ids = [x for m in step["moves"] for x in m.get("ids", [m.get("cover")]) if x not in TOOLS]
        at(o, i, 0.02)
        assert any(not near(o.page.evaluate(BOX, x), rest_box(inst[x]), 1) or not o.page.evaluate("i => instById[i].visible", x) for x in ids), \
            f"{step['op']}: nothing is on its way at the start of the step"
        at(o, i, 1)
        for x in ids:
            assert o.page.evaluate("i => instById[i].visible", x), f"{x} is not there after {step['op']}"
            assert near(o.page.evaluate(BOX, x), rest_box(inst[x])), f"{x} is not where cad draws it after {step['op']}"
    for a, b in (("track_rail", "track_rail_2"), ("top_guide_rail", "top_guide_rail_2")):       # the rails meet
        assert o.page.evaluate(BOX, a)[1][0] == pytest.approx(o.page.evaluate(BOX, b)[0][0], abs=0.05)
    assert o.errors == []


def test_the_prop_comes_and_goes_within_its_step_and_is_no_part_of_the_wall(built, open_page):  # noqa: F811
    """T-0334: drawn from cad's own mesh, where grow.json says it stands, from its first move to its last and never else."""
    o = open_page(built)
    fs, doc = frames(o), manifest()
    tool = next(i for i in doc["instances"] if i["id"] == "prop")
    n = next(f["i"] for f in fs if f["op"] == "bins_on")
    into, out = (m for m in next(s for s in build.GROW["steps"] if s["op"] == "bins_on")["moves"] if m["ids"] == ["prop"])
    stands, (lo, hi) = build.GROW["tools"][0]["stands_mm"], doc["parts"][tool["part"]]["bbox_mm"]
    rest = [[p + v for p, v in zip(stands, lo)], [p + v for p, v in zip(stands, hi)]]
    # what the page draws is as big as cad's piece, and its mesh is cad's
    assert o.page.evaluate("tools[0].geometry === partGeo(tools[0].userData.inst.part).geo && !!tools[0].userData.part.mesh_data")
    for k, seen in ((0, []), (into["t"][0] - 0.01, []), (into["t"][0] + 0.02, ["prop"]), (into["t"][1], ["prop"]), (out["t"][0], ["prop"]),
                    (out["t"][1] - 0.01, ["prop"]), (out["t"][1], []), (1, [])):
        at(o, n, k)
        assert o.page.evaluate(SEEN) == seen, k
    at(o, n, (into["t"][1] + out["t"][0]) / 2)
    assert near(o.page.evaluate(TOOL_BOX, "prop"), rest)
    at(o, n, out["t"][1] - 0.02)
    assert o.page.evaluate(TOOL_BOX, "prop")[0][1] > rest_box(by_id()["base2"])[1][1], "it is not out at the back"
    # changing the look while it is away does not bring it back, and it can be clicked while it is there
    at(o, n, (into["t"][1] + out["t"][0]) / 2)
    assert "a tool" in o.page.evaluate("(show(tools[0]), document.getElementById('part').textContent)")
    for f in (f for f in fs if f["op"] != "bins_on" and (f["grow"] is not None or f["i"] % 25 == 0 or f["i"] == len(fs) - 1)):
        at(o, f["i"], 0.5)
        assert o.page.evaluate("(setShell('open'), setShell('xray'), " + SEEN + ")") == [], f["op"]
    # no count, list of missing parts or unit of the wall has it
    assert tool["position_mm"] is None and not any("prop" in u["instances"] for u in doc["wall"]["units"])
    assert not o.page.evaluate("insts.some(m => m.userData.inst.id === 'prop') || 'prop' in instById || 'bin_prop' in unplaced")
    assert o.errors == []


def test_the_cart_runs_to_the_cap_and_the_page_states_count_and_room(built, open_page):  # noqa: F811
    o = open_page(built)
    runs = [f["i"] for f in frames(o) if f["op"] == "measure_wall"]
    assert len(runs) == 2
    said, w = [], o.page.evaluate("DATA.stats.wall")
    for i in runs:
        at(o, i, 0.5)
        said.append(o.page.inner_text("#wallkey"))
        # half way through the frame the cart is at the far corner of the twin's path, which is where the switch tripped
        far = o.page.evaluate("i => corners(F[i])[0].x - PARK.x", i)
        assert far == pytest.approx(w["before" if i == runs[0] else "after"]["travel_mm"], abs=0.01)
        assert o.page.evaluate("growAt('cap_base', F[idx])?.pose[0] ?? 0") == (-216 if i == runs[0] else 0)
    assert "2 columns" in said[0] and "1,700 cards" in said[0] and "17 pockets" in said[0]
    assert "3 columns" in said[1] and "2,900 cards" in said[1] and "was 1,700" in said[1] and "[derived from assumed" in said[1]
    assert o.page.inner_text("#roomFor").startswith("1,700 → 2,900 cards")
    assert o.errors == []


def test_nothing_of_the_act_is_left_when_the_session_starts(built, open_page):  # noqa: F811
    """Jumping out in the middle of a step leaves every piece where cad draws it; Covers off works from inside the act."""
    o = open_page(built)
    fs = frames(o)
    at(o, next(f["i"] for f in fs if f["op"] == "covers_on"), 0.3)
    first = next(f["i"] for f in fs if f["grow"] is None)
    assert fs[first]["phase"] == "intake"
    at(o, first, 0)
    for u in ("addon-1", "cap"):
        for x in unit(u)["instances"]:
            assert o.page.evaluate("i => instById[i].visible", x) and near(o.page.evaluate(BOX, x), rest_box(by_id()[x])), x
    assert not o.page.is_visible("#wallkey")
    at(o, 5, 0.5)
    o.page.evaluate("coversShow(true)")
    assert o.page.evaluate("F[idx].grow == null && coverRun !== null")
    assert o.errors == []


def test_the_page_puts_back_what_the_lean_frames_leave_out(built, open_page):  # noqa: F811
    o = open_page(built)
    assert o.page.evaluate("F") == json.loads((built.parent / "trace.json").read_text())["frames"]


@pytest.mark.parametrize("plant, says", [
    (lambda g: g["steps"][1]["moves"][0]["ids"].remove("track_rail_2"), "never puts"),
    (lambda g: g["steps"][1]["moves"][0]["poses"].append([5, 0, 0]), "not where cad draws it"),
    (lambda g: g["steps"][0]["moves"][0]["poses"].pop(0), "does not start on the starter's end"),
    (lambda g: g["steps"][5]["moves"][0]["poses"].pop(0), "jumps between two moves"),
    (lambda g: g.update(tools=[]), "not one of its tools"),
    (lambda g: g["tools"].append({"id": "bin20", "stands_mm": [0, 0, 0]}), "a tool is in the manifest, without a place"),
    (lambda g: g["steps"][3]["moves"].append({"ids": ["prop"], "t": [0, 1], "poses": [[0, 260, 0.1], [0, 300, 0]]}), "comes and goes within one step"),
    (lambda g: g["steps"][2]["moves"][5]["poses"].pop(), "does not come from outside"),
])
def test_the_check_on_the_poses_bites(plant, says):
    doc, grow = manifest(), copy.deepcopy(build.GROW)
    assert build.grow_problems(doc, grow) == []
    plant(grow)
    assert any(says in p for p in build.grow_problems(doc, grow)), build.grow_problems(doc, grow)
