"""The collision sweep must catch the moves ADR-0016 struck out, must replay every move the demo shows (T-0081), and must
move what cad draws against everything that stands (T-0135).

    python3 -m pytest simulation/blueprint -q      (needs build123d: cad/requirements.txt)

Set COLLIDE_JSON to the file `collide.py --json` wrote (CI does) and the replay test reads the full sweep's result
instead of sweeping the replay again.
"""
import json
import os
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import as_bought as A   # noqa: E402
import collide as C     # noqa: E402


@pytest.fixture(scope="module")
def what_ifs():
    """Both struck-out moves, and one honest move beside them, in one sweep (each sweep builds the shell once per worker)."""
    honest = C.goto("travel", "honest: column 4 to the well", C.R.COL_X[4], C.Y_HOME, 0, C.R.X_WELL, C.Y_HOME, 1, True, "test")
    ruled = C.goto("travel", "ruled: a card from the front row at column 4 to column 1, level 1", C.R.COL_X[4], C.R.ROW_FRONT, 1,
                   C.R.COL_X[1], C.R.ROW_FRONT, 1, True, "test")
    segs = C.adr0015_retract() + C.level_change_at_column() + honest + ruled + C.front_row_carry()
    return segs, C.check(segs, processes=2)


def test_adr0015_retract_into_the_corridor_is_caught(what_ifs):
    """ADR-0015's arm, pulled back into the corridor with a card and lifted there, hits the back panel and the bins."""
    _, res = what_ifs
    hits = [(n, t) for s, n, t, _ in res.interferences if s.variant == "adr0015"]
    assert hits, "the sweep no longer finds the ADR-0015 retract-into-corridor move"
    assert any(n == "held card" for n, _ in hits), hits          # 63.5 mm of card in a 47 mm corridor
    assert any(n == "retracted arm" and t.startswith("back") for n, t in hits), hits   # 185.5 mm of arm behind the pockets
    assert any(t.startswith("bin") for _, t in hits), hits


def test_level_change_outside_the_well_is_caught(what_ifs):
    """The fixed beam may change level only in the well: anywhere else it goes through the floor of the bin above."""
    _, res = what_ifs
    lift = {b.name for b in C.moving() if b.group == "lift"}
    hits = {(n, t) for s, n, t, _ in res.interferences if s.label.startswith("fixed beam")}
    assert any(n in lift and t == "bin11" for n, t in hits), hits
    assert any(C.body_ident(n) == "beam" and t == "bin11" for n, t in hits), hits


def test_the_same_level_change_in_the_well_is_clear(what_ifs):
    _, res = what_ifs
    assert not [s for s, *_ in res.interferences if s.source == "test"]
    assert "level change" in res.closest and res.closest["level change"][0] >= 0.0


def test_a_card_carried_along_the_front_row_is_caught(what_ifs):
    """Without the travel rule a held card carried sideways over the front row of an upper bin hits the land webs
    (ADR-0016 Amendment 1, A2; T-0123 asked for this test when the rule moved into the twin)."""
    _, res = what_ifs
    hits = {(n, t) for s, n, t, _ in res.interferences if s.label.startswith("front-row carry")}
    assert any(n == "held card" for n, _ in hits), hits


def test_the_same_carry_under_the_rule_is_clear_and_goes_by_the_rear_row(what_ifs):
    segs, res = what_ifs
    ruled = [s for s in segs if s.label.startswith("ruled")]
    assert [s.label.split(": ", 2)[-1] for s in ruled[:-1]] == ["head back to the rear row (travel rule)", "along the rear row (travel rule)",
                                                                "back from 1 mm past (one-sided arrival)"]   # T-0224: column 4 to 1 arrives moving right
    assert all(s.a.y == s.b.y == C.R.ROW_REAR for s in ruled if s.a.x != s.b.x)
    assert not [s for s, *_ in res.interferences if s.label.startswith("ruled")]


def test_the_replay_carries_no_card_forward_of_the_rule_line():
    """Each travel of the demo is the twin's own path; with a card held, the track moves only at the rear row."""
    import build
    frames, _, _ = build.run_session()
    line = C.R.ROW_REAR - 0.75
    bad = [s.label for s in C.from_trace(frames) if s.card and s.cls in ("travel", "level change")
           and (s.a.x != s.b.x or s.a.b != s.b.b) and min(s.a.y, s.b.y) < line - 1e-9]
    assert not bad, bad
    # The draw-back itself, by geometry, not by a label (T-0145): within one travel, a held card moves straight back from
    # forward of the line to the rear row, and the very next move runs the track along the rear row to another column.
    segs = C.from_trace(frames)
    frame_of = lambda s: s.label.split(":")[0]
    drawn_back = [(s, n) for s, n in zip(segs, segs[1:])
                  if s.card and n.card and s.cls == n.cls == "travel" and frame_of(s) == frame_of(n)
                  and s.a.x == s.b.x and s.a.b == s.b.b and s.a.y < line - 1e-9 and abs(s.b.y - C.R.ROW_REAR) < 1e-9
                  and n.a.y == n.b.y == s.b.y and abs(n.b.x - n.a.x) > 1.0]
    assert drawn_back, "the replay never carries a card from the front row to another column, so it never shows the draw-back"


def test_every_motion_command_of_the_demo_is_replayed():
    import build
    frames, _, _ = build.run_session()
    segs = C.from_trace(frames)
    moving = [f for f in frames if f["op"] in ("home", "park", "goto_pocket", "goto_station", "tray_release", "touch", "lift", "measure_wall")]
    labelled = {s.label.split(":")[0] for s in segs}
    missing = [f["i"] for f in moving if f"frame {f['i']} {f['op']}{'' if f['pocket'] is None else ' ' + str(f['pocket'])}" not in labelled
               and not (f["op"] == "lift" and f["pose"]["depth"] == 0 and f["pocket"] is None)
               and len(f.get("path", "??")) > 1]          # a travel of one corner went nowhere: PARK when already parked (T-0171)
    assert not missing, f"frames with motion but no swept move: {missing}"
    assert {s.cls for s in segs} == set(C.CLASSES), {s.cls for s in segs}
    assert any(s.cls == "level change" for s in segs), "the demo changes level; the sweep must see it go through the well"


def test_exhaustive_set_visits_every_position_from_the_other_level():
    segs = C.exhaustive()
    grid = C.grid()
    arrive = {(round(s.b.x, 3), round(s.b.y, 3)) for s in segs if s.cls == "travel" and s.label.count(" to ") == 1 and ":" not in s.label}
    for p in grid:
        assert (round(p["x"], 3), round(p["y"], 3)) in arrive, p["name"]
    plunges = [s for s in segs if s.cls == "plunge"]
    assert len(plunges) == sum(p["role"] != "station" for p in grid) * 2 * 2      # down and up, with a card and without
    assert all(s.rest is not None for s in plunges)


def test_the_firmwares_tray_press_lies_inside_the_plunge_to_that_trays_floor():
    """No tray has a release to press (ADR-0016 Amendment 4), so the sweep has no press of its own (T-0222). The firmware
    still takes TRAY_RELEASE (ICD-03 section 1), so what it would do must stay inside a move that is swept."""
    cfg = (C.ROOT / "simulation/klipper/config/machine.cfg").read_text()
    dx, dy, depth = (float(re.search(rf"^variable_{k}:\s*(\S+)", cfg, re.M).group(1)) for k in ("tray_dx", "tray_dy", "tray_press"))
    trays = [p for p in C.grid() if p["tray"]]
    assert trays and depth > 0
    segs = [s for s in C.exhaustive() if s.cls == "plunge" and not s.card]
    for p in trays:
        b = C.R.b_travel(p["level"])
        press = C.swept(C.Seg("press", "", C.Pose(p["x"] + dx, p["y"] + dy, b), C.Pose(p["x"] + dx, p["y"] + dy, b - depth), False))
        floor = C.swept(next(s for s in segs if s.label == f"floor of {p['name']}: down"))
        assert set(press) == set(floor) and not [n for n in press if not C._inside(press[n], floor[n])], p["name"]


def test_a_replay_that_presses_a_tray_is_refused_not_dropped():
    frame = {"i": 1, "op": "tray_release", "pocket": 10, "held": None, "stacks": {}, "pose": {"x": 0.0, "y": 0.0, "level": 1, "depth": 0.0}}
    with pytest.raises(ValueError, match="tray_release"):
        C.from_trace([frame])


def test_a_diagonal_move_is_refined_before_it_is_reported(monkeypatch):
    """A track-and-reach move whose joined box touches something is cut down to 1 mm before it counts."""
    seg = C.Seg("travel", "diagonal", C.Pose(0.0, 0.0, 0.0), C.Pose(100.0, 100.0, 0.0), False)
    calls = []

    def fake_probe(job):
        name, bx = job[0], job[1]
        calls.append(bx)
        # a corner (x beyond 75, y below 25) that the head, 40 mm square, never enters on the straight path from
        # (0, 0) to (100, 100): it is past x 75 only after half way and below y 25 only before
        hit = name == "head" and bx[1] > 75.0 and bx[2] < 25.0
        return ([("corner", 1.0)] if hit else []), 5.0, "corner"

    class FakePool:
        def __init__(self, *a, **k):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def map(self, fn, jobs, chunksize=1):
            return [fake_probe(j) for j in jobs]

    class FakeCtx:
        Pool = FakePool

    def head_only(p, card, rest, variant):          # the T-0081 head: 40 mm square, 40 mm tall, centred on the cup
        return {"head": (p.x - 20.0, p.x + 20.0, p.y - 20.0, p.y + 20.0, p.b - 40.0, p.b)}

    monkeypatch.setattr(C.mp, "get_context", lambda kind: FakeCtx)
    monkeypatch.setattr(C, "bodies", head_only)
    monkeypatch.setattr(C, "obstacles", lambda: [])
    res = C.check([seg])
    assert not res.interferences, "the diagonal path never enters the corner; only its joined box did"
    assert len(calls) >= 3 and any(c[1] - c[0] < 140.0 for c in calls), "the move was not refined"   # the whole move, then its halves


# --- T-0135: the sweep moves what cad draws, against everything that stands ----------------------------------------
def _manifest_moving():
    m, _ = C.cad()
    return m, [i for i in m["instances"] if i["position_mm"] is not None and tuple(i["moves_with"] or ()) in C.GROUP_OF_AXES]


def test_the_sweep_moves_every_part_the_manifest_moves():
    """Every manifest instance that rides an axis, bought models and their shafts included, lies inside the boxes the
    sweep moves with it: nothing that moves is left out, and nothing is swept on another axis than its own."""
    import assembly
    m, mv = _manifest_moving()
    assert len(mv) >= 35, len(mv)                          # 39 on this branch: drawn reach, head, follower, envelopes, shafts
    ids = {i["id"] for i in mv}
    assert {"reach_motor_shaft", "lift_motor_shaft", "reach_motor", "lift_motor", "beam_root", "pick_head_plunger",
            "peel_post_left", "mast_cap", "follower_bearing_lower"} <= ids
    for i in mv:
        bb = assembly._instance_box(m, i)
        box = (bb[0], bb[3], bb[1], bb[4], bb[2], bb[5])
        group = C.GROUP_OF_AXES[tuple(i["moves_with"])]
        held = [b for b in C.moving() if b.group == group and C.body_ident(b.name) != "held card"]
        # its box is covered by the union of the boxes that move with it: check on a grid of points inside it
        pts = [(box[0] + (box[1] - box[0]) * a, box[2] + (box[3] - box[2]) * b, box[4] + (box[5] - box[4]) * c)
               for a in (0.01, 0.5, 0.99) for b in (0.01, 0.5, 0.99) for c in (0.01, 0.5, 0.99)]
        solid = C._placed_solid(i, *C.cad())
        for p in pts:
            if not solid.is_inside(p):
                continue                                    # a point of the box the part does not fill
            assert any(all(h.box[2 * k] - 1e-3 <= p[k] <= h.box[2 * k + 1] + 1e-3 for k in range(3)) for h in held), (i["id"], p)


def test_the_manifest_envelopes_are_retriever_envelope_in_x_y_and_z():
    """T-0112 registered each envelope as an instance; T-0135's amendment asked for Z as well as X and Y. A part drawn
    as its envelope box matches it exactly; a bought model may stand out of it by its pilot ring only (2 mm, upward or
    downward), and still covers the envelope's height."""
    import assembly
    m, _ = C.cad()
    inst = {i["id"]: i for i in m["instances"]}
    drawn = {n: bx for n, _, bx in C.R.retriever(C.REF.x, C.REF.b, C.REF.y, card=False)}
    checked = 0
    for name, part in m["parts"].items():
        env = part.get("envelope")
        if not env or name not in inst:
            continue
        bb, want = assembly._instance_box(m, inst[name]), drawn[env]
        box = (bb[0], bb[3], bb[1], bb[4], bb[2], bb[5])
        if "model" in part and name in __import__("bought").TURNING:     # the real part centred in its room (T-0151: the coupler)
            assert all(want[k] - 1e-3 <= box[k] and box[k + 1] <= want[k + 1] + 1e-3 and abs(box[k] + box[k + 1] - want[k] - want[k + 1]) < 2e-3
                       for k in (0, 2, 4)), (name, box, want)
            checked += 1
            continue
        assert all(abs(box[k] - want[k]) < 1e-3 for k in range(4)), (name, box, want)
        if "model" in part:
            assert box[4] <= want[4] + 1e-3 and box[5] >= want[5] - 1e-3, (name, box, want)
            assert (want[4] - box[4]) + (box[5] - want[5]) <= 2.0 + 1e-3, (name, box, want)
        else:
            assert abs(box[4] - want[4]) < 1e-3 and abs(box[5] - want[5]) < 1e-3, (name, box, want)
        checked += 1
    # the gantry wheels are drawn as wheels and no longer as their boxes (T-0453, cad/tests/test_bought_rows.py): eight parts are left here
    assert checked >= 8, checked
    assert {n for n, p in m["parts"].items() if "wheels" in p.get("replaces_envelope", "")} == \
        {"track_wheels_front", "track_wheels_rear", "lift_wheels_left", "lift_wheels_right"}


def test_every_static_part_and_placeholder_is_an_obstacle():
    import assembly
    m, _ = C.cad()
    ids = {o[0] for o in C.obstacles()}
    static = {i["id"] for i in assembly.static_instances(m)}
    assert static <= ids, sorted(static - ids)
    assert {"base_umbilical", "top_guide_rail", "track_rail", "screen_frame", "touch_display"} <= ids
    assert not {"track_motor", "track_motor_shaft", "track_pinion", "track_motor_mount"} & ids   # they ride the cart (T-0190)
    assert {"tray-switch-10", "tray-switch-11", "tray-switch-12"} <= ids     # placed from their plugs, but not in them (T-0222)
    fixed = {e["id"] for e in C.placed_components()["components"] if not e.get("rides") and not e.get("cad")}
    assert fixed and fixed <= ids, sorted(fixed - ids)
    assert {"pi", "board", "pump", "valve", "camera"} <= ids


# --- T-0222: nothing that moves, and no component, drops out of the sweep unseen ------------------------------------
# The bought parts that ride the retriever, written down: a component that stops riding (its `rides` lost, its line deleted)
# must fail here, because every other list is computed from the same file.
RIDERS = {
    "track": {"track-motor", "track-pinion", "cart-plate", "cart-wheel-1", "cart-wheel-2", "cart-wheel-3", "cart-wheel-4", "mast-column",
              "follower-pin", "follower-bearing-1", "follower-bearing-2", "lift-motor", "lift-coupler", "lift-screw"},
    "lift": {"z-home-switch", "lift-plate", "lift-wheel-1", "lift-wheel-2", "lift-wheel-3", "lift-wheel-4", "lift-nut", "reach-motor",
             "reach-pulley", "reach-idler", "beam", "reach-rail", "y-home-switch"},
    "reach": {"cup", "cup-fitting", "cup-switch", "plunger-spring-1"},
}


def _not_moved_whole():
    """Riding components that no swept box answers for by name on their own axis, or whose own box is not all inside those."""
    near = C.GROW + 1e-3        # a piece outside an envelope is cut that far from it, so the two boxes leave a gap of GROW between them (T-0475)
    bad = []
    for e in C.placed_components()["components"]:
        if not e.get("rides"):
            continue
        group = C.GROUP_OF_RIDES[e["rides"]]
        mine = [b.box for b in C.moving() if b.group == group and any(x.ident == e["id"] for x in (b, *b.holds) if x.source == "components")]
        x0, x1, y0, y1, z0, z1 = C._comp_box(e)
        pts = [(x0 + (x1 - x0) * i, y0 + (y1 - y0) * j, z0 + (z1 - z0) * k) for i in (0.01, 0.5, 0.99) for j in (0.01, 0.5, 0.99) for k in (0.01, 0.5, 0.99)]
        if not all(any(all(b[2 * k] - near <= q[k] <= b[2 * k + 1] + near for k in range(3)) for b in mine) for q in pts):
            bad.append(e["id"])
    return bad


def test_every_bought_part_that_rides_the_retriever_is_moved():
    riding = {}
    for e in C.placed_components()["components"]:
        if e.get("rides"):
            riding.setdefault(e["rides"], set()).add(e["id"])
    assert riding == RIDERS, "a part began or stopped riding the retriever: correct RIDERS if that is the design"
    assert _not_moved_whole() == []


@pytest.mark.parametrize("ident", ["cup", "cup-fitting", "cup-switch", "cart-wheel-3", "lift-nut", "mast-column", "lift_motor_shaft"])
def test_a_moving_part_left_out_is_named(ident, monkeypatch):
    """The check bites, whether the part has a box of its own or is inside another's: T-0135's review left the cup out, then
    every moving component, and no test failed."""
    from dataclasses import replace
    without = [replace(b, holds=tuple(h for h in b.holds if h.ident != ident)) for b in C.moving() if b.ident != ident]
    assert ident in C.moved_idents("manifest") | C.moved_idents("components")
    monkeypatch.setattr(C, "_MOVING", without)
    assert ident in C.unaccounted()
    assert C.failed(C.Result())
    assert ident == "lift_motor_shaft" or ident in _not_moved_whole()      # (an instance of cad's, not a component)


def test_every_moving_component_left_out_is_named(monkeypatch):
    from dataclasses import replace
    only = [replace(b, holds=tuple(h for h in b.holds if h.source == "manifest")) for b in C.moving() if b.source == "manifest"]
    monkeypatch.setattr(C, "_MOVING", only)
    assert set.union(*RIDERS.values()) <= set(C.unaccounted())


def test_every_component_and_every_instance_is_swept_or_named_with_its_reason():
    """Read from the files, not from what the sweep read: a component whose position is null or which has a `cad` reference is
    moved, or stands on its own, or is one of cad's instances that stands; anything else needs its reason in NOT_SWEPT."""
    raw = json.loads((C.ROOT / "demo/components.json").read_text())["components"]
    how = C.how_swept()
    assert {("components", e["id"]) for e in raw} | {("manifest", i["id"]) for i in C.cad()[0]["instances"]} == set(how)
    assert C.unaccounted() == []
    assert {k for (_, k), v in how.items() if v.startswith("not swept")} == set(C.NOT_SWEPT) and all(len(w) > 20 for w in C.NOT_SWEPT.values())
    ids = {o[0] for o in C.obstacles()}
    for e in raw:
        if e["position_mm"] is None or e.get("cad"):
            kind, _, other = how["components", e["id"]].partition(" as ")
            assert (kind == "moves" and e["id"] in set.union(*RIDERS.values())) or (kind == "stands" and (other or e["id"]) in ids), (e["id"], how["components", e["id"]])


def test_a_standing_component_or_a_reason_that_is_lost_is_named(monkeypatch):
    monkeypatch.setattr(C, "_OBST", [o for o in C.obstacles() if o[0] not in ("tray-switch-11", "camera", "pump")])
    assert set(C.unaccounted()) == {"tray-switch-11", "camera", "pump"}
    monkeypatch.setattr(C, "NOT_SWEPT", {"cup": "a reason that is not true"})
    left = C.unaccounted()
    assert "prop" in left and any(k.startswith("cup (") for k in left)


def test_a_box_inside_another_is_named_when_it_hits(monkeypatch):
    """T-0110's umbilical met the lift motor and the drop bracket by 14 mm each and the report named one of them. A wall put in
    the way of a box that is swept for others must name each of them that meets it, and none that does not; the way in is
    straight and diagonal, so the refinement is asked too."""
    part = next(b for b in C.moving() if b.ident == "track_cart" and b.holds)
    outer = part.box
    inner = [h for h in part.holds if h.ident == "cart-plate"]
    assert inner, [h.name for h in part.holds]
    # a second part, small, at the left end of the plate: the wall comes from the right and never reaches it
    small = C.replace(inner[0], name="left stud", ident="left-stud", box=(outer[0], outer[0] + 2.0, *outer[2:]))
    monkeypatch.setattr(C, "_MOVING", [C.replace(part, holds=(inner[0], small))])
    wall = C.B.box(outer[1] + 5.0, outer[1] + 8.0, outer[2] - 50, outer[3] + 50, outer[4] - 50, outer[5] + 50)
    from build123d import Shape
    wall = Shape.cast(wall.wrapped)
    monkeypatch.setattr(C, "_OBST", [("wall", "wall", wall, C.B._bb(wall))])
    a = C.REF
    straight = C.Seg("travel", "into a wall", a, C.Pose(a.x + 6.0, a.y, a.b), False)
    slanted = C.Seg("travel", "into a wall, slanted", a, C.Pose(a.x + 6.0, a.y - 6.0, a.b), False)
    res = C.check([straight, slanted], processes=1)
    assert {(s.label, n, t) for s, n, t, _ in res.interferences} == {(s.label, part.name, "wall") for s in (straight, slanted)}
    for s, n, t, _ in res.interferences:
        assert res.names(s, n, t) == [part.name, "cart-plate"], s.label
    assert any("and cart-plate hits wall" in line for line in C.report(res, full=False))


def _judged_as_written(OP, doc):
    """OP-6's judge says of a sweep's file what the file holds: not met for an accepted exception, an interference, or a bought part that
    does not fit, owned by a task or not (T-0567, T-0611). `by hand` is the best a file without the gate runs can get."""
    a = doc["as_bought"]
    problems = OP.as_bought_problems(a)
    owned = [h for h in a["allowed"] if h["owner"].startswith("T-")]
    assert bool(problems) == bool(owned or A.bad(a)), problems       # the judge's reading, held to what as_bought.py means by its own fields
    assert OP.op6(None, doc)[0] == (OP.NOT if doc["accepted"] or doc["interferences"] or problems else OP.HAND)


def test_the_sweep_says_what_op6_asks(monkeypatch):
    """ADR-0023 OP-6 through the script that judges it, on what this sweep writes (T-0215's four fields)."""
    sys.path.insert(0, str(C.ROOT / "meta"))
    import order_point as OP
    c = C.counts()
    assert c["bought_obstacles"] == len(C.bought_obstacles()) > 20 and c["obstacles"] > c["bought_obstacles"]
    assert {"pi", "pump", "tray-switch-10", "track_rail", "camera"} <= set(C.bought_obstacles())
    assert not {"tower_base", "bin00"} & set(C.bought_obstacles())
    assert c["moving_boxes"] == len(C.moving()) and c["accepted_exceptions"] == len(C.ACCEPTED)
    clean = C.Result()
    monkeypatch.setattr(C, "ACCEPTED", {})
    monkeypatch.setattr(A, "KNOWN", {})
    assert C.undrawn() == [] and "not met" not in C.op6(clean) and "\n" not in C.op6(clean)
    monkeypatch.setattr(C, "ACCEPTED", {("track_cart", "pi"): ("T-0001", "a test")})
    line = C.op6(clean)
    assert "OP-6: not met" in line and "1 accepted exception (owned by T-0001)" in line and "\n" not in line
    assert any(line == x for x in C.report(clean, full=False))
    path = os.environ.get("COLLIDE_JSON")
    if path and Path(path).exists():                  # the full sweep's own file (CI)
        doc = json.loads(Path(path).read_text())
        assert not [k for k in OP.COLLIDE_FIELDS if k not in doc]
        assert doc["drawn_retriever"] is True and doc["bought_obstacles"] == c["bought_obstacles"] and doc["unaccounted"] == []
        _judged_as_written(OP, doc)


def test_an_owned_misfit_of_a_bought_part_leaves_the_sweep_green_and_op6_not_met(monkeypatch):
    """T-0611: a row of KNOWN is there to let a misfit through until its task clears it. Planted, and written by as_bought.py itself: this
    job stays green with it, and the order point does not pass. The same misfit without its row is red."""
    sys.path.insert(0, str(C.ROOT / "meta"))
    import order_point as OP
    path = os.environ.get("COLLIDE_JSON")
    doc = (json.loads(Path(path).read_text()) if path and Path(path).exists() else      # the full sweep's own file (CI)
           {"drawn_retriever": True, "bought_obstacles": len(C.bought_obstacles())})
    doc |= {"interferences": [], "accepted": []}
    monkeypatch.setattr(C, "ACCEPTED", {})
    monkeypatch.setattr(A, "THREADS", {})              # the planted hit is the only one, so no thread is met
    monkeypatch.setattr(A, "hits", lambda *_: [])
    monkeypatch.setattr(A, "KNOWN", {})
    fits = {**doc, "as_bought": A.check(C)}
    _judged_as_written(OP, fits)
    assert OP.op6(None, fits)[0] == OP.HAND
    monkeypatch.setattr(A, "hits", lambda *_: [A.Hit("regulator: body", "base0", 9.1, "standing")])
    assert A.bad(A.check(C))
    monkeypatch.setattr(A, "KNOWN", {("regulator", "body", "base0"): (10.0, "T-0001", "a test: larger than its seat")})
    owned = {**doc, "as_bought": A.check(C)}
    assert not A.bad(owned["as_bought"]) and not C.failed(C.Result(), full=False)
    _judged_as_written(OP, owned)
    state, why = OP.op6(None, owned)
    assert state == OP.NOT and "1 known misfit let through" in why and "regulator: body × base0 (owner T-0001)" in why, why
    line = C.op6(C.Result())                           # and the sweep's own sentence agrees with the judge
    assert "OP-6: not met" in line and "1 known misfit of a bought part (owned by T-0001)" in line, line


def test_every_accepted_exception_names_an_open_owner_task():
    tasks = Path(__file__).resolve().parents[2] / "tasks"
    for (body, obstacle), (owner, what) in C.ACCEPTED.items():
        assert re.fullmatch(r"T-\d{4}", owner), owner
        files = list(tasks.glob(f"{owner}-*.md"))
        assert files, f"{owner} has no task file"
        assert "status: done" not in files[0].read_text(), f"{owner} is done: its conflict with {body} and {obstacle} should be gone"
        assert what


def test_the_lift_homes_to_its_own_trip_not_the_cup_switch():
    """T-0129: the lift stops 1.0 mm (machine.cfg trip) plus at most 0.20 mm past it over travel height."""
    assert abs(C.LIFT_TRIP - 1.2) < 0.01, C.LIFT_TRIP
    assert C.ceiling_b(0, C.R.COL_X[3]) == C.R.b_travel(0) + C.LIFT_TRIP


def test_the_replay_is_clear():
    """Every move the page replays clears everything that stands, but for the accepted exceptions."""
    path = os.environ.get("COLLIDE_JSON")
    if path and Path(path).exists():
        res = json.loads(Path(path).read_text())
        assert not [r for r in res["interferences"] if r["source"] == "trace"], res["interferences"][:5]
        assert res["trace_moves"] > 100
        return
    import build
    frames, _, _ = build.run_session()
    res = C.check(C.from_trace(frames), processes=2)
    assert not res.interferences, [(s.label, n, t) for s, n, t, _ in res.interferences[:5]]


# --- T-0304: the retriever crosses every rail joint, at every width the wall can have --------------------------------
# What runs on or in each rail, by the manifest's ids: each must be carried from wholly on one side of a joint to wholly
# on the other. The wheels are asked for one by one as well as by their two envelopes.
RAILS = {
    "track rail": (("track_rail", "track_rail_addon"),
                   {"track_wheels_front", "track_wheels_rear", "cart-wheel-1", "cart-wheel-2", "cart-wheel-3", "cart-wheel-4"}),
    "top guide rail": (("top_guide_rail", "top_guide_rail_addon"), {"follower_bearing_lower", "follower_bearing_upper", "mast_cap"}),
}
JOINT_TOUCH = 1e-3     # mm: two drawn rail pieces closer than this meet in a joint (drawn touching)


def _obstacles_at(columns):
    """What stands at another width, from cad's three-column drawing: the starter as it is, the add-on column repeated or
    left out, the cap moved to the last column's face. cad states these units and checks that the pieces fit each other
    this way (`wall.units`, `assembly.unit_errors()`, T-0192); `assembly.build(columns=n)` does not exist."""
    from build123d import Pos, Shape
    m, _ = C.cad()
    unit = {i: u["id"] for u in m["wall"]["units"] for i in u["instances"]}
    assert set(unit.values()) == {"starter", "addon-1", "cap"}, "cad draws another wall than a starter, one add-on and the cap"
    drawn, step = m["wall"]["blocks_wide"], m["wall"]["grows"]["cap_moves_mm_per_column"]

    def moved(o, by, tag=""):
        if not by:
            return o
        s = Shape.cast((Pos(by * step, 0, 0) * o[2]).wrapped)
        return o[0] + tag, o[1], s, C.B._bb(s)

    out = []
    for o in C.obstacles():
        where = unit.get(o[0], "starter")       # demo/components.json's own fixed parts all stand in the starter
        if where == "addon-1":
            out += [moved(o, k, f"+{k}") for k in range(columns - C.P.COLUMNS_MIN)]
        else:
            out.append(moved(o, columns - drawn) if where == "cap" else o)
    return out


def test_the_cart_plate_homes_on_the_switchs_stem_and_still_meets_the_stop_post():
    """T-0379: only the cart plate may touch the X home stem, which bends; the rest of the tower base, the post with it, stands."""
    stems = [o for o in C.obstacles() if o[1] == C.X_HOME_STEM]
    assert len(stems) == 1 and C.B._vol(stems[0][2]) == pytest.approx(C.B._vol(C.B._xhome.stem()), rel=1e-4)
    assert [k for k, v in C.RUNS_ON.items() if C.X_HOME_STEM in v] == ["track_cart", "cart-plate"]
    b, x = C.R.b_travel(0), C.R.X_WELL
    home = C.check([C.Seg("home", "to the well", C.Pose(0.0, C.Y_HOME, b), C.Pose(x, C.Y_HOME, b), False)], processes=1)
    assert home.interferences == []
    past = C.check([C.Seg("home", "3 mm past it", C.Pose(x, C.Y_HOME, b), C.Pose(x - 3.0, C.Y_HOME, b), False)], processes=1)
    assert any(t == "tower_base" and C.body_ident(n) in ("track_cart", "cart-plate") for _, n, t, _ in past.interferences), past.interferences


def _exhaustive_at(columns, monkeypatch):
    """`exhaustive()` over the grid of a wall this wide (the twin's `Wall`), and MEASURE_WALL out to its striker."""
    import functools
    import twin as T
    wall = C.P.Wall(columns)
    with monkeypatch.context() as mp:
        mp.setattr(T, "default_pockets", functools.partial(T.default_pockets, wall=wall))
        assert len(C.grid()) == wall.positions
        segs = C.exhaustive()
    b = C.R.b_travel(C.R.NZ - 1)                # it starts parked: the top level
    well, end = C.Pose(C.R.X_WELL, C.Y_HOME, b), C.Pose(C.x_bin(wall.striker_travel_mm), C.Y_HOME, b)
    return segs + [C.Seg("travel", "MEASURE_WALL: to the end cap", well, end, False), C.Seg("travel", "MEASURE_WALL: back to the well", end, well, False)]


def _joints(obstacles):
    """{rail: [x of each joint]} of the rail pieces that stand there."""
    out = {}
    for rail, (parts, _) in RAILS.items():
        spans = sorted((o[3][0], o[3][3]) for o in obstacles if o[1] in parts)
        assert spans, f"no {rail} is drawn"
        assert all(abs(b[0] - a[1]) < JOINT_TOUCH for a, b in zip(spans, spans[1:])), f"the {rail}'s pieces do not touch: {spans}"
        out[rail] = [round(a[1], 3) for a, _ in zip(spans, spans[1:])]
    return out


def _runners(ids):
    found = [b for b in C.moving() if b.ident in ids]
    assert {b.ident for b in found} == set(ids), f"no longer swept on their own: {sorted(set(ids) - {b.ident for b in found})}"
    return found


def _not_crossed(segs, joints):
    """[(rail, joint x, body)] no single move carries across: the body's swept box must hold the whole body on both sides."""
    along = {}                                  # swept() looks at the x of a pose for these bodies, so one move per pair of x will do
    for s in segs:
        along.setdefault((s.a.x, s.b.x), s)
    boxes = [C.swept(s) for (xa, xb), s in along.items() if xa != xb]
    return [(rail, x, b.name) for rail, xs in joints.items() for x in xs for b in _runners(RAILS[rail][1])
            if not any(bx[b.name][0] <= x - (b.box[1] - b.box[0]) and bx[b.name][1] >= x + (b.box[1] - b.box[0]) for bx in boxes)]


def _pulled_short(segs, x_max):
    """The same moves by a retriever that cannot get past `x_max`."""
    from dataclasses import replace
    cut = lambda p: replace(p, x=min(p.x, x_max))   # noqa: E731
    return [replace(s, a=cut(s.a), b=cut(s.b)) for s in segs]


def _demo_trace():
    import build
    return C.from_trace(build.run_session()[0])


@pytest.mark.parametrize("moves", ["exhaustive", "trace"])
def test_the_wheels_and_the_follower_cross_every_rail_joint_of_the_drawn_wall(moves):
    """ADR-0027 cuts both rails at the column faces; the last pockets lie past the last joint (T-0192's criterion 2)."""
    joints = _joints(C.obstacles())
    columns = C.cad()[0]["wall"]["blocks_wide"]
    assert joints == {rail: [c * C.B.W for c in range(C.P.COLUMNS_MIN, columns)] for rail in RAILS} and all(joints.values()), joints
    segs = C.exhaustive() if moves == "exhaustive" else _demo_trace()
    assert _not_crossed(segs, joints) == []
    # and the check bites: stop each runner half a millimetre before it has left the joint behind, and it alone or it among
    # others is named; half a millimetre further, it is not
    for rail, xs in joints.items():
        for b in _runners(RAILS[rail][1]):
            clear = xs[-1] - (b.box[0] - C.REF.x)              # mast x at which its left side leaves the last joint
            assert clear < max(s.b.x for s in segs)
            assert (rail, xs[-1], b.name) in _not_crossed(_pulled_short(segs, clear - 0.5), joints), b.name
            assert (rail, xs[-1], b.name) not in _not_crossed(_pulled_short(segs, clear + 0.5), joints), b.name


@pytest.mark.parametrize("columns", [2, 4])
def test_the_sweep_is_clear_at_the_other_widths(columns, monkeypatch):
    """`collide.py` sweeps the drawn three columns. The starter alone and the widest wall are swept here to and from every
    position of their last column, which is where they differ: what stands beside it, the joints before it and the length
    of the move. The other positions meet parts the three-column sweep has already met from the same side."""
    here = _obstacles_at(columns)
    joints = _joints(here)
    assert joints == {rail: [c * C.B.W for c in range(C.P.COLUMNS_MIN, columns)] for rail in RAILS}, joints   # none in the starter
    segs = [s for s in _exhaustive_at(columns, monkeypatch) if max(s.a.x, s.b.x) > (columns - 1) * C.B.W]
    assert {round(s.b.x, 3) for s in segs if s.cls == "plunge"} == {round((columns - 1) * C.B.W + (k + 0.5) * C.P.PITCH_X_MM, 3) for k in range(3)}
    assert _not_crossed(segs, joints) == []
    monkeypatch.setattr(C, "_OBST", here)
    res = C.check(segs, processes=2)
    assert not res.interferences, [(s.label, n, t, v) for s, n, t, v in res.interferences[:5]]
