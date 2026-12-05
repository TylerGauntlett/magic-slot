"""Checks on demo/diff.py, the pull request's blueprint comparison (T-0083): it sees a changed shared number, a moved
or added instance, a changed pose and a changed clearance, and it reports nothing for an unchanged blueprint.

    python3 -m pytest demo/tests -q
"""
import copy
import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import diff  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
ASM = {
    "parts": {"bin": {"kind": "printed", "fidelity": "designed", "bbox_mm": [[0, 0, 0], [72, 97, 40.8]], "source": "cad/parts/bin.py"}},
    "instances": [{"id": "bin0", "part": "bin", "position_mm": [0.0, 0.0, 0.0], "rotation_deg": [0, 0, 0], "moves_with": None}],
    "totals": {"parts": 1, "instances": 1},
}
TRACE = {"assembly": ASM, "stats": {"machine_seconds": 518, "frames": 2, "time_by": {"touch": 1.0}},
         "frames": [{"i": 0, "op": "home", "pose": {"x": 0.0, "y": 0.0, "level": 1, "depth": 0.0}},
                    {"i": 1, "op": "touch", "pose": {"x": 73.0, "y": 107.0, "level": 1, "depth": 30.0}}]}
COLLIDE = {"interferences": [], "closest_by_class": {"plunge": {"mm": 0.2, "envelope": "held card", "to": "bin20", "move": "frame 1 touch 17: down", "source": "trace"}},
           "closest_by_class_and_envelope": [{"class": "plunge", "envelope": "held card", "mm": 0.2, "to": "bin20", "move": "frame 1 touch 17: down", "source": "trace"}]}


def tree(tmp: Path, name: str, trace: dict, collide: dict, params_edit=None) -> SimpleNamespace:
    root = tmp / name
    (root / "simulation" / "twin").mkdir(parents=True)
    src = (ROOT / "simulation" / "twin" / "params.py").read_text()
    (root / "simulation" / "twin" / "params.py").write_text(params_edit(src) if params_edit else src)
    (root / "demo" / "dist").mkdir(parents=True)
    (root / "demo" / "dist" / "trace.json").write_text(json.dumps(trace))
    (root / "collide.json").write_text(json.dumps(collide))
    return SimpleNamespace(root=root, dist=root / "demo" / "dist", collide=root / "collide.json")


def run(tmp, before, after):
    args = SimpleNamespace(before_root=before.root, after_root=after.root, before_dist=before.dist, after_dist=after.dist,
                           before_collide=before.collide, after_collide=after.collide, before_sha="aaaaaaa",
                           after_sha="bbbbbbb", pictures=None, pictures_url=None)
    return diff.report(args)


def test_unchanged_blueprint_reports_nothing(tmp_path):
    md, res = run(tmp_path, tree(tmp_path, "a", TRACE, COLLIDE), tree(tmp_path, "b", TRACE, COLLIDE))
    assert res == {"changed": False, "what": []}
    assert "No blueprint change" in md and diff.MARKER in md


def test_changed_number_with_its_tag(tmp_path):
    edit = lambda s: s.replace("CARD_CLEARANCE_MM = 2.0 ", "CARD_CLEARANCE_MM = 1.5 ", 1)
    md, res = run(tmp_path, tree(tmp_path, "a", TRACE, COLLIDE), tree(tmp_path, "b", TRACE, COLLIDE, edit))
    assert res["changed"] and "shared numbers" in res["what"]
    assert "| `CARD_CLEARANCE_MM` | `2.0` | `1.5` | [assumed] |" in md


def test_moved_and_added_instances_and_a_resized_part(tmp_path):
    t = copy.deepcopy(TRACE)
    t["assembly"]["instances"][0]["position_mm"] = [0.0, 0.0, 0.5]
    t["assembly"]["instances"].append({"id": "bin1", "part": "bin", "position_mm": [72.0, 0, 0]})
    t["assembly"]["parts"]["bin"]["bbox_mm"] = [[0, 0, 0], [72, 97, 42.0]]
    md, res = run(tmp_path, tree(tmp_path, "a", TRACE, COLLIDE), tree(tmp_path, "b", t, COLLIDE))
    assert "assembly manifest" in res["what"]
    assert "| instance moved | `bin0` |" in md and "| instance added | `bin1` |" in md and "| part size (mm) | `bin` |" in md


def test_a_move_below_the_threshold_is_not_a_change(tmp_path):
    t = copy.deepcopy(TRACE)
    t["assembly"]["instances"][0]["position_mm"] = [0.0, 0.0, 0.01]
    _, res = run(tmp_path, tree(tmp_path, "a", TRACE, COLLIDE), tree(tmp_path, "b", t, COLLIDE))
    assert not res["changed"]


def test_changed_pose_and_clearance(tmp_path):
    t, c = copy.deepcopy(TRACE), copy.deepcopy(COLLIDE)
    t["frames"][1]["pose"]["depth"] = 31.0
    c["closest_by_class"]["plunge"]["mm"] = 0.05
    md, res = run(tmp_path, tree(tmp_path, "a", TRACE, COLLIDE), tree(tmp_path, "b", t, c))
    assert {"replay", "clearances"} <= set(res["what"])
    assert "frame 1 (touch)" in md and "| plunge | 0.20 | **0.05** |" in md


def test_tightest_move_is_from_the_replay():
    c = copy.deepcopy(COLLIDE)
    c["closest_by_class_and_envelope"].append({"class": "home", "envelope": "held card", "mm": 0.1, "to": "bin00", "move": "HOME", "source": "exhaustive"})
    assert diff.tightest_trace_move(c)["move"].startswith("frame 1")


def test_page_marks_the_tightest_move(tmp_path):
    sys.path.insert(0, str(ROOT / "demo"))
    import build
    (tmp_path / "c.json").write_text(json.dumps(COLLIDE))
    got = build.clearance(tmp_path / "c.json")
    assert got["tightest"]["frame"] == 1 and got["interferences"] == 0
    assert build.clearance(tmp_path / "missing.json") is None
    assert "TIGHT.frame" in (ROOT / "demo" / "template.html").read_text()
