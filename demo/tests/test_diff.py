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
    table = Path("docs") / "interfaces" / "ICD-01-wall.json"           # params.py reads the pocket table from its own tree (T-0386)
    (root / table).parent.mkdir(parents=True)
    (root / table).write_text((ROOT / table).read_text())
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


# ---- T-0148: a failed after build still gets a comment; the handover is bounded ------------------------------------------
def test_a_failed_after_build_still_gets_a_comment(tmp_path):
    edit = lambda s: s.replace("CARD_CLEARANCE_MM = 2.0 ", "CARD_CLEARANCE_MM = 1.5 ", 1)
    a, b = tree(tmp_path, "a", TRACE, COLLIDE), tree(tmp_path, "b", TRACE, COLLIDE, edit)
    (b.dist / "trace.json").unlink()                                   # the after build made nothing
    args = SimpleNamespace(before_root=a.root, after_root=b.root, before_dist=a.dist, after_dist=b.dist,
                           before_collide=None, after_collide=None, before_sha="aaaaaaa", after_sha="bbbbbbb",
                           pictures=None, pictures_url=None, after_failed="cad: failure, build: skipped")
    md, res = diff.report(args)
    assert res == {"changed": True, "what": ["build failed", "shared numbers"]}
    assert "failed** (cad: failure, build: skipped)" in md and "| `CARD_CLEARANCE_MM` | `2.0` | `1.5` |" in md
    (b.root / "simulation" / "twin" / "params.py").write_text("raise ValueError('broken on purpose')\n")
    md, res = diff.report(args)
    assert res["what"] == ["build failed"] and "does not load: `ValueError: broken on purpose`" in md


PNG = diff.PNG_MAGIC + b"\0" * 100


def handover(tmp: Path, md: str = "### hi", changed=True, extra: dict | None = None) -> Path:
    h = tmp / "handover"
    (h / "shots" / "before").mkdir(parents=True)
    (h / "shots" / "after").mkdir(parents=True)
    (h / "diff.md").write_text(md)
    (h / "diff.json").write_text(json.dumps({"changed": changed, "what": ["x"]}))
    for side in ("before", "after"):
        for name, _ in diff.PICTURES:
            (h / "shots" / side / name).write_bytes(PNG)
    for rel, data in (extra or {}).items():
        (h / rel).parent.mkdir(parents=True, exist_ok=True)
        (h / rel).write_bytes(data)
    return h


def test_handover_keeps_the_fixed_names_only(tmp_path):
    h = handover(tmp_path, extra={"shots/after/evil.png": PNG, "shots/other/preview-xray.png": PNG, "run.sh": b"echo"})
    got = diff.bound_handover(h, tmp_path / "out")
    assert got["changed"] is True and got["pictures"] == 4
    assert got["ignored"] == ["run.sh", "shots/after/evil.png", "shots/other/preview-xray.png"]
    assert sorted(p.name for p in (tmp_path / "out" / "after").iterdir()) == sorted(n for n, _ in diff.PICTURES)
    assert json.loads((tmp_path / "out" / "diff.json").read_text()) == {"changed": True}


def test_handover_text_is_marked_capped_and_cannot_ping(tmp_path):
    md = diff.MARKER + "\n@tylergauntlett look " + "x" * (diff.COMMENT_MAX_CHARS + 500)
    diff.bound_handover(handover(tmp_path, md), tmp_path / "out")
    body = (tmp_path / "out" / "diff.md").read_text()
    assert body.startswith(diff.MARKER + "\n" + diff.UNTRUSTED_NOTE) and body.count(diff.MARKER) == 1
    assert "@tylergauntlett" not in body and "@​tylergauntlett" in body
    assert len(body) < diff.COMMENT_MAX_CHARS + 1000 and "cut at 60,000 characters" in body


def test_handover_refuses_out_of_bounds(tmp_path):
    import pytest
    cases = {
        "big picture": {"shots/after/preview-xray.png": diff.PNG_MAGIC + b"\0" * diff.PICTURE_MAX_BYTES},
        "not a png": {"shots/before/preview-closed.png": b"<html>"},
    }
    for i, (why, extra) in enumerate(cases.items()):
        with pytest.raises(diff.HandoverError):
            diff.bound_handover(handover(tmp_path / str(i), extra=extra), tmp_path / str(i) / "out")
    with pytest.raises(diff.HandoverError, match="true or false"):
        diff.bound_handover(handover(tmp_path / "s", changed="yes"), tmp_path / "s" / "out")
    h = handover(tmp_path / "l")
    (h / "shots" / "after" / "preview-closed.png").unlink()
    (h / "shots" / "after" / "preview-closed.png").symlink_to("/etc/passwd")
    with pytest.raises(diff.HandoverError, match="regular file"):
        diff.bound_handover(h, tmp_path / "l" / "out")
    budget = [150]                                                     # the total cap, on a small scale
    (tmp_path / "t").mkdir()
    for name, _ in diff.PICTURES:
        (tmp_path / "t" / name).write_bytes(PNG)
    with pytest.raises(diff.HandoverError, match="past"):
        diff.bound_pictures(tmp_path / "t", tmp_path / "t" / "out", budget)


def test_handover_cli_exit_codes(tmp_path):
    assert diff.main(["--handover", str(handover(tmp_path)), "--out", str(tmp_path / "out")]) == 0
    bad = handover(tmp_path / "b", extra={"shots/before/preview-closed.png": b"nope"})
    assert diff.main(["--handover", str(bad), "--out", str(tmp_path / "b" / "out")]) == 3
    assert diff.main(["--bound-pictures", str(tmp_path / "handover" / "shots" / "after"), "--out", str(tmp_path / "m")]) == 0
    assert diff.main(["--bound-pictures", str(tmp_path / "nothing"), "--out", str(tmp_path / "m2")]) == 3
