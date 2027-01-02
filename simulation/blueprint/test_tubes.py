"""The air tubes and the wires that stand still (T-0564, T-0610): the machine as drawn passes, and a run through a wall or a tube bent too tight turns
the check red.

    python3 -m pytest simulation/blueprint/test_tubes.py -q      (needs build123d: cad/requirements.txt)
"""
import copy
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import collide as C      # noqa: E402
import tubes as T        # noqa: E402


@pytest.fixture()
def paths():
    return copy.deepcopy(C.placed_components()["paths"])


def _run(paths, ident):
    return next(p for p in paths if p["id"] == ident)


def test_the_machine_as_drawn_passes_and_names_the_tubes_it_does_not_check():
    a = T.check(C)
    assert not T.bad(a), T.report(a)
    assert set(a["checked"]) == {"t-pump-sleeve", "t-pump-valve", "t-valve-tee", "t-tee-sensor", "t-tee-loop"}
    assert set(a["not_checked"]) == set(T.ELSEWHERE)
    text = "\n".join(T.report(a))
    assert "0 crossings" in text and all(f"not checked here: {i}" in text for i in T.ELSEWHERE)


def test_a_tube_through_a_printed_rib_is_named(paths):
    """The valve's outlet tube 7 mm beside the opening T-0562 made for it runs through the board deck's rib, as it did before."""
    run = _run(paths, "t-valve-tee")
    run["points_mm"] = [[x, y - 7.0, z] for x, y, z in run["points_mm"]]
    a = T.check(C, paths)
    assert T.bad(a) and {"t-valve-tee"} == {h["tube"] for h in a["crossings"]}
    assert "deck_board" in {h["meets"] for h in a["crossings"]} and "t-valve-tee runs through deck_board" in "\n".join(T.report(a))


def test_every_fixed_wire_is_checked_and_the_report_says_that_no_bend_is(paths):
    a = T.check(C)
    assert len(a["wires"]) == 17 and {"w-mains", "w-brick-lead", "w-24v", "w-pi-power", "w-x-home", "strip-lead-1", "strip-lead-2", "w-motor-coil"} <= set(a["wires"])
    every = {p["id"] for p in paths if p["kind"] in ("wire", "cord")}
    assert set(a["wires"]) | set(a["wires_not_checked"]) == every and all(_run(paths, i)["rides"] for i in a["wires_not_checked"])
    text = "\n".join(T.report(a))
    assert "17 checked, 0 crossings; no bend is checked" in text and "No cable's least bend radius has been read" in text


@pytest.mark.parametrize("ident, line, meets", [      # as the page drew them until T-0610
    ("w-brick-lead", [[464.5, 337.2, -54], [430, 325, -64], [100, 300, -66], [-120, 240, -66], [-165, 110, -66]], "tower_base"),
    ("w-24v", [[-79, 30, -45], [-45, 22, -60], [-25, 3, -64]], "tower_base"),
    ("w-pi-power", [[21, 366, -47.5], [-60, 330, -64], [-150, 200, -64]], "tower_base"),
    ("w-x-home", [[-25, 3, -64], [-115.5, 1.5, -68], [-115.5, 185.5, -68]], "tower_base"),
    ("strip-lead-1", [[45, 113, -10], [45, 116.5, 2], [45, 104, 5]], "bin00"),
    ("w-tray-10", [[48, 122.5, -35], [12, 122.5, -35]], "pi: pins"),                       # its own part, but along the whole header
])
def test_a_wire_through_a_part_is_named(paths, ident, line, meets):
    _run(paths, ident)["points_mm"] = line
    a = T.check(C, paths)
    assert T.bad(a) and (ident, meets) in {(h["tube"], h["meets"]) for h in a["crossings"]} and {h["tube"] for h in a["crossings"]} == {ident}
    text = "\n".join(T.report(a))
    assert f"{ident} runs through {meets}" in text and "5 checked, 0 crossings" in text


def test_a_coil_is_closed(paths):
    """The side of the motor cables' coil that leads back to its first point is there too."""
    coil = _run(paths, "w-motor-coil")
    assert T.line(coil)[0] == T.line(coil)[-1] and len(T.line(coil)) == len(coil["points_mm"]) + 1


def test_a_tubes_own_mouth_is_no_licence_to_run_through_the_part(paths):
    """`connects_to` lets an end stand at its mouth, not the tube go through the fitting."""
    run = _run(paths, "t-valve-tee")
    run["points_mm"] = [run["points_mm"][0], [375.0, 111, -42]]
    assert "tee: body" in {h["meets"] for h in T.check(C, paths)["crossings"]}


def test_a_bend_under_the_makers_radius_is_red(paths):
    """The dead leg to the sensor as it was drawn until T-0564: corners, each one point."""
    _run(paths, "t-tee-sensor")["points_mm"] = [[372.5, 111, -26.7], [372.5, 111, -20], [364, 104, -11], [342, 92, -11], [290, 90, -11], [276, 88, -20], [216, 88, -20],
                                                [200, 92, -20], [176, 104, -20], [164.5, 107.5, -24], [162.5, 107.5, -36.5]]
    (got,) = [b for b in T.bends(T.fixed(paths)) if not b["ok"]]
    assert got["tube"] == "t-tee-sensor" and got["least_mm"] < 5 and got["allowed_mm"] == 10.0 and got["tag"].startswith("[verified: https://")


def test_the_least_bend_of_a_drawn_line():
    arc = lambda r, step: [(0, -30, 0)] + [(r - r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), 0) for a in range(0, 91, step)] + [(30 + r, r, 0)]   # noqa: E731
    for r in (8.0, 10.6, 30.0):
        for step in (5, 10, 15):
            assert 0.98 * r <= T.least_bend(arc(r, step)) <= 1.02 * r, (r, step)
    assert T.least_bend([(0, 0, 0), (50, 0, 0), (90, 0, 0)]) == math.inf
    assert T.least_bend([(0, 0, 0), (200, 0, 0), (200, 200, 0)]) < 2          # a square corner fails however long its sides are
    assert T.least_bend([(0, 0, 0), (50, 0, 0), (0, 0, 0)]) < 0.01            # and so does a run that turns back on itself


def test_the_radius_is_read_from_the_one_line_that_states_it():
    import _head_tube
    mm, tag = T.radius("S-011")
    assert mm == _head_tube.BEND and tag.startswith("[verified: ")
    assert T.radius("S-013") is None


def test_a_bent_tube_nobody_read_a_radius_for_is_red(paths):
    run = _run(paths, "t-pump-sleeve")
    run["points_mm"] = [*run["points_mm"], [280.0, 110.0, -38.5]]
    assert [b["tube"] for b in T.bends(T.fixed(paths)) if not b["ok"]] == ["t-pump-sleeve"]


def test_a_new_tube_is_checked_or_named_and_an_entry_goes_with_its_reason(paths, monkeypatch):
    monkeypatch.setattr(T, "crossings", lambda *_: [])                        # only the lists are asked here
    extra = {**copy.deepcopy(_run(paths, "t-valve-tee")), "id": "t-new", "rides": "lift"}
    a = T.check(C, paths + [extra])
    assert a["unnamed"] == ["t-new"] and a["stale"] == ["t-pump-sleeve / pump: body"] and T.bad(a)
    assert "w-loop-mast" in T.check(C, [p for p in paths if p["id"] != "w-loop-mast"])["stale"]


def test_every_fixed_tube_stands_in_the_sweep_at_its_own_diameter(paths, monkeypatch):
    """And is not set against itself where `as_bought.py` and `check()` ask what cad draws (T-0609)."""
    import as_bought as A
    stand = {o[0]: o for o in C.obstacles() if o[1] == T.PART}
    assert set(stand) == {t["id"] for t in T.fixed(paths)} == set(C.tube_obstacles()) and C.counts()["tube_obstacles"] == 5
    for t in T.fixed(paths):
        length = sum(math.dist(a, b) for a, b in zip(t["points_mm"], t["points_mm"][1:]))
        assert stand[t["id"]][2].volume == pytest.approx(math.pi / 4 * t["diameter_mm"] ** 2 * length, rel=0.03), t["id"]
    assert not set(stand) & set(C.bought_obstacles()) and not set(stand) & {c[0] for c in A._cads(C)}
    assert not set(stand) & set(T.ELSEWHERE)
    monkeypatch.setattr(C, "_OBST", [o for o in C.obstacles() if o[0] != "t-tee-loop"])
    assert C.unaccounted() == ["t-tee-loop"] and C.failed(C.Result())          # a tube the sweep has lost is named, and red


def test_a_moving_part_that_meets_a_tube_is_red(paths, monkeypatch):
    """The tube to the sensor laid 90 mm further back, through the trough the cart drives in: the same drive is clear of it where it is drawn."""
    a = C.Pose(C.R.X_WELL, C.Y_HOME, C.R.b_travel(0))
    drive = [C.Seg("travel", "along the trough", a, C.replace(a, x=300.0), False)]
    assert not C.check(drive, processes=1).interferences
    run = _run(paths, "t-tee-sensor")
    run["points_mm"] = [[x, y + 90.0, z] for x, y, z in run["points_mm"]]
    C.cad()
    monkeypatch.setitem(C._CAD, "components", {**C.placed_components(), "paths": paths})
    monkeypatch.setattr(C, "_OBST", [])                                        # built again, from the planted page
    res = C.check(drive, processes=1)
    assert C.failed(res, full=False) and {tag for _, _, tag, _ in res.interferences} == {"t-tee-sensor"}
    assert any("hits t-tee-sensor by" in line for line in C.report(res, full=False))


def test_the_solid_is_the_tube_and_ends_where_the_run_does():
    from as_bought import _box
    s = T.solid([(0, 0, 0), (20, 0, 0), (20.5, 0, 0.02)], 4.0)               # a joint 0.5 mm before the end: a ball there would stand out 1.5 mm
    assert _box(s)[1] == pytest.approx(20.5, abs=0.1) and s.volume == pytest.approx(math.pi * 4 * 20.5, rel=0.01)


def test_a_run_that_makes_no_sound_solid_is_an_error_and_not_a_pass(monkeypatch):
    import build123d
    monkeypatch.setattr(build123d.Shape, "is_valid", property(lambda _: False))
    with pytest.raises(ValueError, match="sound solid"):
        T.solid([(0, 0, 0), (20, 0, 0)], 4.0)
