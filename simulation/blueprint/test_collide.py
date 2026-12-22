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
import collide as C   # noqa: E402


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
    # The demo no longer has the head press a tray's release (ADR-0016 Amendment 4: a person pulls the tray by its lip, T-0182);
    # the exhaustive set still sweeps the twin's tray_release until sim removes it.
    assert {s.cls for s in segs} == set(C.CLASSES) - {"tray release"}, {s.cls for s in segs}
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
    assert sum(1 for s in segs if s.cls == "tray release") == 2 * sum(p["tray"] for p in grid)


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
    assert checked >= 12, checked


def test_every_static_part_and_placeholder_is_an_obstacle():
    import assembly
    m, _ = C.cad()
    ids = {o[0] for o in C.obstacles()}
    static = {i["id"] for i in assembly.static_instances(m)}
    assert static <= ids, sorted(static - ids)
    assert {"base_umbilical", "top_guide_rail", "track_rail", "screen_frame", "touch_display"} <= ids
    assert not {"track_motor", "track_motor_shaft", "track_pinion", "track_motor_mount"} & ids   # they ride the cart (T-0190)
    fixed = {e["id"] for e in C.placed_components()["components"] if not e.get("rides") and not e.get("cad")}
    assert fixed and fixed <= ids, sorted(fixed - ids)
    assert {"pi", "board", "pump", "valve", "camera"} <= ids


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
