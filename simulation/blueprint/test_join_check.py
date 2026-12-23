"""The way a column goes on (demo/grow.json) shares no volume with what stands there, and the check bites (T-0171)."""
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


def test_a_path_is_sampled_closely_where_it_meets_the_wall():
    got = J.samples([[260, 0, 0], [0, 0, 0]])
    near = [p[0] for p in got if p[0] <= J.NEAR]
    assert got[0][0] == 260 and got[-1] == (0, 0, 0, 0)
    assert max(a - b for a, b in zip(near, near[1:])) <= J.FINE + 1e-9
    tilts = [p[3] for p in J.samples([[0, 0, 0, 2], [0, 0, 0, 0]])]
    assert tilts[-1] == 0 and max(a - b for a, b in zip(tilts, tilts[1:])) <= J.FINE_DEG + 1e-9
