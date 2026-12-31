"""The bought parts at their real shapes (T-0554): the machine as drawn passes, and a part that does not fit turns the check red.

    python3 -m pytest simulation/blueprint/test_as_bought.py -q      (needs build123d: cad/requirements.txt)
"""
import json
import re
import sys
from dataclasses import replace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import collide as C      # noqa: E402
import as_bought as A    # noqa: E402

DOC = json.loads((C.ROOT / "demo" / "components.json").read_text())["components"]


@pytest.fixture(scope="module")
def mine():
    return A.pieces(C.placed_components()["components"])


def _changed(mine, ident, change):
    """The pieces with one component's bodies changed (a planted fault), and what the check then finds of it."""
    out = []
    for p in mine:
        if p.ident == ident:
            s = change(p)
            p = replace(p, solid=s, box=A._box(s))
        out.append(p)
    return A.judge(A.hits(C, out, {ident}), full=False)["interferences"]


def _shift(x, y, z):
    from build123d import Pos
    return lambda p: Pos(x, y, z) * p.solid


def _grown(by):
    """The part `by` mm larger each way, about its own middle."""
    from build123d import Pos, scale

    def change(p):
        mid = [(p.box[2 * k] + p.box[2 * k + 1]) / 2 for k in range(3)]
        f = [(p.box[2 * k + 1] - p.box[2 * k] + by) / (p.box[2 * k + 1] - p.box[2 * k]) for k in range(3)]
        return Pos(*mid) * scale(Pos(*[-v for v in mid]) * p.solid, by=tuple(f))
    return change


def test_the_machine_as_drawn_passes_and_says_what_it_rests_on():
    a = A.check(C)
    assert not A.bad(a), (a["interferences"], a["stale"], a["missing"])
    assert set(a["models"]) == {e["id"] for e in DOC if e.get("model")} and a["parts"] >= 24
    assert a["boxes"] == []
    assert {"board", "dc-jack", "pump", "vacuum-sensor", "track_motor"} <= set(a["assumed"])        # sizes no page gives
    assert not {"regulator", "brick", "valve", "beam"} & set(a["assumed"])                          # read, all but their colour
    text = "\n".join(A.report(a))
    assert "no interference" in text and "Still drawn as a box: none." in text and "every height, and the 1.6 mm board [assumed]" in text


@pytest.mark.parametrize("ident, change, meets", [
    ("regulator", _grown(2.0), "base0"),                       # a model 2 mm larger than its seat
    ("cup-switch", _grown(2.0), "pick_head"),
    ("dc-jack", _shift(0, -12.0, 0), "tower_base"),            # a model moved into a wall
    ("pi", _shift(0, 0, -3.0), "deck_pi"),
    ("tray-switch-11", _shift(0.581, 0, 0), "bin01"),          # where the page had it until T-0554
])
def test_a_part_that_does_not_fit_is_named(mine, ident, change, meets):
    got = _changed(mine, ident, change)
    assert any(h.other.startswith(meets) for h in got), got
    assert A.bad({"interferences": got, "stale": [], "missing": []})


def test_the_regulator_goes_in_one_way_round_only(mine):
    """T-0535 found the seat too small by a script nobody kept. Face to the back, its tab stands in a stop of base 1."""
    from build123d import Axis
    turned = lambda p: p.solid.rotate(Axis((92, 36.2, -56.25), (1, 0, 0)), 180)   # noqa: E731
    assert any(h.other == "base0" for h in _changed(mine, "regulator", turned))
    assert _changed(mine, "regulator", lambda p: p.solid) == []


def test_a_rider_is_held_clear_of_what_it_rides_past(mine):
    """A switch 60 mm too low on the lift is clear of everything at the reference pose; on its way down it meets the cart."""
    got = _changed(mine, "z-home-switch", _shift(0, 0, -60.0))
    assert got and {h.when for h in got} == {"as the lift or the head travels"} and {h.other for h in got} >= {"track_cart"}, got


def test_the_lifts_switch_goes_through_the_moves_pressed_by_its_ceiling(mine):
    """`moved_by: held`: the lever rides the ceiling of every level. At the lift's highest stop it stands no lower than the pressed
    lever the sweep takes, so the sweep leaves out the ceiling and nothing else."""
    import beam_root
    from bought import d2f
    (lever,) = [p for p in mine if p.in_moves is not None]
    assert lever.name == "z-home-switch: lever"
    at_stop = beam_root.ZH_CEILING - beam_root.HS_MID - d2f.LEVER_T - C.LIFT_TRIP       # mm the tip stands over the switch's datum there
    assert at_stop >= d2f.PRESSED_TIP, (at_stop, d2f.PRESSED_TIP)
    assert A._box(lever.in_moves)[5] < lever.box[5] - 1.0


def test_the_page_has_the_heads_and_the_trays_small_parts_where_cad_has_them(mine):
    """The page placed the cup switch, the plunger's spring and the tray switches by judgement and drew them inside the prints (T-0554)."""
    import bin_shell
    import pick_head as H
    from bought import d2f
    comp = {e["id"]: e for e in C.placed_components()["components"]}
    cup = comp["cup"]["position_mm"]
    lip = C._comp_box(comp["cup"])[4]
    at = {"cup-switch": (*H.SW_C,), "plunger-spring-1": (*H.SPRING_XY, (H.TUBE_Z0 + H.TUBE_FLOOR + H.SPRING_SEAT_TOP) / 2)}
    for ident, (x, y, z) in at.items():
        assert comp[ident]["position_mm"] == pytest.approx([cup[0] + x, cup[1] + y, lip + z], abs=0.02), ident
    assert comp["plunger-spring-1"]["size_mm"][2] == pytest.approx(H.SPRING_FITTED, abs=0.05)
    for k in range(3):
        body = next(p for p in mine if p.name == f"tray-switch-{10 + k}: body")
        case, _ = bin_shell.seated_switch(C.R.COL_X[k])
        assert body.box[:4] == pytest.approx(A._box(case)[:4], abs=0.02), body.name


def test_the_plungers_rise_is_looked_at(mine):
    """A fitting that is clear of the cage at rest and meets it as the plunger rises is found: its release button (7.7 round) planted 4 mm larger, so
    wider than the 11 mm slot in the cage. The slot's narrow edges are up at the cage's rim, where only the risen button comes."""
    grown = _grown(4.0)
    got = _changed(mine, "cup-fitting", lambda p: grown(p) if p.body == "button" else p.solid)
    assert any(h.when.startswith("the plunger risen 4") and h.other.startswith("pick_head") for h in got), got
    assert not [h for h in got if h.when == "standing" and h.other.startswith("pick_head")], got


def test_an_entry_allows_no_more_than_it_says_and_does_not_outlive_its_reason():
    h = A.Hit("cup: nipple", "pick_head_plunger", 23.0, "standing")
    assert A.judge([h], full=False)["interferences"] == []
    assert A.judge([replace(h, mm3=30.0)], full=False)["interferences"]        # a fatter thread is not the same thread
    assert A.judge([replace(h, other="pick_head")], full=False)["interferences"]
    assert ("cup", "nipple", "pick_head_plunger") in A.judge([])["stale"]
    assert ("cup", "nipple", "pick_head_plunger") not in A.judge([h])["stale"]


def test_every_known_misfit_names_an_open_task_and_every_entry_a_reason():
    for key, (limit, owner, why) in A.KNOWN.items():
        files = list((C.ROOT / "tasks").glob(f"{owner}-*.md"))
        assert re.fullmatch(r"T-\d{4}", owner) and files, (key, owner)
        assert "\nstatus: done" not in files[0].read_text(), f"{owner} is done: {key} should be gone"
    for limit, owner, why in (*A.KNOWN.values(), *A.THREADS.values()):
        assert limit > 0 and owner and len(why) > 20
    parts = set(C.cad()[0]["parts"])
    assert set(A.INSIDE) <= parts, set(A.INSIDE) - parts


def test_a_model_nobody_places_is_named(monkeypatch):
    comps = {"components": [dict(e, model=None) if e["id"] == "pump" else e for e in C.placed_components()["components"]]}
    monkeypatch.setitem(C._CAD, "components", comps)
    assert A.missing(C) == ["cad/bought/kvp04.py: neither cad's manifest nor demo/components.json draws it", "model kvp04: no component of demo/components.json names it"]
    assert "pump" in A.rests_on(C)["boxes"]


def test_the_sweep_takes_the_real_shapes_through_the_moves():
    """Every body is in the sweep under its own name: standing beside its part's box, or riding with it."""
    stand = {o[0] for o in C.obstacles() if o[1].startswith(A.PREFIX)}
    ride = {C.body_ident(b.name) for m in C.moving() for b in (m, *m.holds)}
    for p in A.pieces(C.placed_components()["components"]):
        assert p.name in (ride if p.rides else stand), p.name
    assert {"regulator", "pi", "pump"} <= {o[0] for o in C.obstacles()}         # the boxes are still there
    # and a move that meets a part's real shape, and not its box, is red: the tray switch's lever stands out of its case
    lever = next(p for p in A.pieces([]) if p.name == "tray-switch-10: lever")
    case = C._comp_box(next(e for e in C.placed_components()["components"] if e["id"] == "tray-switch-10"))
    x, y, z = (lever.box[0] + lever.box[1]) / 2, lever.box[2] + 0.2, (lever.box[4] + lever.box[5]) / 2
    probe = (x - 0.1, x + 0.1, y - 0.1, y + 0.1, z - 0.1, z + 0.1)
    assert not all(case[2 * k] < probe[2 * k + 1] and probe[2 * k] < case[2 * k + 1] for k in range(3))
    long = (x - 6.0, x + 6.0, y - 0.1, y + 0.1, z - 0.1, z + 0.1)
    hit = {t for t, _ in C.probe(("a planted bar", long, None, (), ()))[0]}
    assert "tray-switch-10: lever" in hit and "tray-switch-10" not in hit, hit
