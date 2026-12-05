"""The collision sweep must catch the moves ADR-0016 struck out, and must replay every move the demo shows (T-0081).

    python3 -m pytest simulation/blueprint -q      (needs build123d: cad/requirements.txt)
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import collide as C   # noqa: E402


@pytest.fixture(scope="module")
def what_ifs():
    """Both struck-out moves, and one honest move beside them, in one sweep (each sweep builds the shell once per worker)."""
    honest = C.goto("travel", "honest: column 4 to the well", C.R.COL_X[4], C.Y_HOME, 0, C.R.X_WELL, C.Y_HOME, 1, True, "test")
    segs = C.adr0015_retract() + C.level_change_at_column() + honest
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
    hits = {(n, t) for s, n, t, _ in res.interferences if s.label.startswith("fixed beam")}
    assert ("beam band", "bin11") in hits, hits


def test_the_same_level_change_in_the_well_is_clear(what_ifs):
    _, res = what_ifs
    assert not [s for s, *_ in res.interferences if s.source == "test"]
    assert "level change" in res.closest and res.closest["level change"][0] >= 0.0


def test_every_motion_command_of_the_demo_is_replayed():
    import build
    frames, _, _ = build.run_session()
    segs = C.from_trace(frames)
    moving = [f for f in frames if f["op"] in ("home", "park", "goto_pocket", "goto_station", "tray_release", "touch", "lift")]
    labelled = {s.label.split(":")[0] for s in segs}
    missing = [f["i"] for f in moving if f"frame {f['i']} {f['op']}{'' if f['pocket'] is None else ' ' + str(f['pocket'])}" not in labelled
               and not (f["op"] == "lift" and f["pose"]["depth"] == 0 and f["pocket"] is None)]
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
    assert sum(1 for s in segs if s.cls == "tray release") == 2 * sum(p["tray"] for p in grid)


def test_a_diagonal_move_is_refined_before_it_is_reported(monkeypatch):
    """A track-and-reach move whose joined box touches something is cut down to 1 mm before it counts."""
    seg = C.Seg("travel", "diagonal", C.Pose(0.0, 0.0, 0.0), C.Pose(100.0, 100.0, 0.0), False)
    calls = []

    def fake_probe(job):
        name, bx, _ = job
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

    monkeypatch.setattr(C.mp, "get_context", lambda kind: FakeCtx)
    res = C.check([seg])
    assert not res.interferences, "the diagonal path never enters the corner; only its joined box did"
    assert len(calls) > 20, "the move was not refined"
