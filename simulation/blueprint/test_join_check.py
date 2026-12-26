"""The way a column goes on (demo/grow.json) shares no volume with what stands there, and the check bites (T-0171). So
does the way the top rail goes on in a first build (FIRST_BUILD, T-0326)."""
import copy

import pytest

import collide as C
import join_check as J


@pytest.fixture(scope="module")
def built():
    return C.cad()                       # cad's manifest and solids, built once per process


def test_the_poses_the_page_plays_are_clear(built):
    doc = J.plan()
    assert J.problems(J.sweep(doc, built), doc) == []


def test_an_upper_bin_cannot_go_in_under_the_last_joint_frame(built):
    """ADR-0027 section 3 step 4 as written puts the new bins in with the frame before them in place. As drawn that frame's strut
    covers 10 mm of the new bin's top and hooks into it, so the page lifts it first; left standing, the check says why."""
    doc = copy.deepcopy(J.plan())
    bins = next(s for s in doc["steps"] if s["op"] == "bins_on")
    bins["moves"] = [m for m in bins["moves"] if m["ids"] != ["strut1"]]
    bad = [b for b in J.problems(J.sweep(doc, built, only=("bins_on",)), doc) if b.startswith("bin21")]
    assert bad and "strut1" in bad[0], bad


def _bins(doc):
    return next(s for s in doc["steps"] if s["op"] == "bins_on")["moves"]


def _prop(doc):
    """The prop's two moves: in, and out."""
    into, out = (m for m in _bins(doc) if m["ids"] == ["prop"])
    return into, out


def test_the_prop_stands_where_cad_built_it_in_the_new_column(built):
    """grow.json states where the prop stands; cad's own build_prop() says where under a bin it belongs (T-0334)."""
    import assembly
    B, (tool,) = assembly._shell(), J.plan()["tools"]
    own = J._box((B.Pos(2.5 * B.W, 0, 0) * B.build_prop()))
    assert tool["id"] == "prop" and tool["stands_mm"] == pytest.approx(own[:3], abs=0.002)


@pytest.mark.parametrize("plant, hit", [
    (lambda d: _prop(d)[0]["poses"].__setitem__(0, [60, 0, 0]), "bin20"),           # slid in along the wall: through the pockets' upper walls
    (lambda d: _prop(d)[1]["poses"].__setitem__(1, [0, 0, 0.4]), "bin21"),          # lifted out higher than its 0.2 mm gap
    (lambda d: _prop(d)[1]["poses"].__setitem__(2, [0, -260, 0.1]), "bin21"),       # out through the front wall
])
def test_a_prop_that_goes_another_way_hits_a_bin(built, plant, hit):
    doc = copy.deepcopy(J.plan())
    plant(doc)
    bad = J.problems(J.sweep(doc, built, only=("bins_on",)), doc)
    assert any("prop" in b and hit in b for b in bad), bad


def test_the_prop_has_to_go_in_before_the_bin_it_holds(built):
    doc = copy.deepcopy(J.plan())
    moves, into = _bins(doc), _prop(doc)[0]
    moves.remove(into)
    moves.insert(next(n for n, m in enumerate(moves) if "bin21" in m["ids"]) + 1, into)
    bad = J.problems(J.sweep(doc, built, only=("bins_on",)), doc)
    assert any(b.startswith("prop shares") and "bin21" in b for b in bad), bad


def test_a_prop_that_stands_on_nothing_is_refused(built):
    doc = copy.deepcopy(J.plan())
    doc["tools"][0]["stands_mm"][2] += 0.1
    with pytest.raises(ValueError, match="hangs in the air"):
        J.sweep(doc, built, only=("cap_off",))


def test_the_first_builds_top_rail_goes_straight_down_past_the_standing_cap(built):
    met = J.sweep_first_build(built=built)
    assert J.problems(met, J.FIRST_BUILD) == []
    assert set(met) == {("top_guide_rail", "tower1")}, met             # the one snap, and it is met: the sweep did reach the wall


def test_the_first_builds_check_names_the_guides_steps():
    lower, again, push = (J.guide_step(s["guide"]) for s in J.FIRST_BUILD["steps"])
    assert lower == again != push
    with pytest.raises(ValueError):
        J.guide_step("Lower the rail")


def test_frames_a_quarter_millimetre_off_do_not_go_down(built):
    """Finding T-0296: seated, the frames have room for 0.15 mm along the wall and not for 0.25."""
    move = {"ids": J.RAIL + J.FRAMES, "poses": [[0, 0, 12], [0, 0, 0]], "offset": {"ids": J.FRAMES, "mm": [0.25, 0, 0]}}
    home = {"ids": J.FRAMES, "poses": [[0.25, 0, 0], [0, 0, 0]]}
    doc = {**J.FIRST_BUILD, "steps": [{"op": "rail_on", "moves": [move]}, {"op": "home", "moves": [home]}]}
    bad = J.problems(J.sweep_first_build(doc, built, only=("rail_on",)), doc)
    assert any(b.startswith("frame2") and "cap" in b for b in bad), bad
    assert any(b.startswith("strut") and "bin" in b for b in bad), bad


def test_the_third_columns_piece_does_not_go_down_alone(built):
    """Why the guide joins all of it on the table first: the frame before it already stands over the place of its rail's end."""
    third = ["top_guide_rail_2", "frame2", "strut2", "reed_holder2", *(i for i in J.RAIL if i.startswith(("keeper_top2", "keeper_back2")))]
    first = [i for i in J.RAIL + J.FRAMES if i not in third]
    doc = {**J.FIRST_BUILD, "steps": [{"op": op, "moves": [{"ids": ids, "poses": [[0, 0, 260], [0, 0, 0]]}]}
                                      for op, ids in (("first", first), ("third", third))]}
    bad = J.problems(J.sweep_first_build(doc, built, only=("third",)), doc)
    assert any(b.startswith("top_guide_rail_2") and "frame1" in b for b in bad), bad


def test_a_path_is_sampled_closely_where_it_meets_the_wall():
    got = J.samples([[260, 0, 0], [0, 0, 0]])
    near = [p[0] for p in got if p[0] <= J.NEAR]
    assert got[0][0] == 260 and got[-1] == (0, 0, 0, 0)
    assert max(a - b for a, b in zip(near, near[1:])) <= J.FINE + 1e-9
    tilts = [p[3] for p in J.samples([[0, 0, 0, 2], [0, 0, 0, 0]])]
    assert tilts[-1] == 0 and max(a - b for a, b in zip(tilts, tilts[1:])) <= J.FINE_DEG + 1e-9
