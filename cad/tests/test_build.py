"""Pipeline checks: the sample builds and is reproducible; an oversize part is rejected."""
import json
import subprocess
import sys
from pathlib import Path

CAD = Path(__file__).resolve().parents[1]


def run(*args):
    return subprocess.run([sys.executable, str(CAD / "build.py"), *map(str, args)], capture_output=True, text=True)


def test_parts_build_and_match_lock(tmp_path):
    r = run("--out", tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    for ext in ("stl", "step", "3mf"):
        assert (tmp_path / f"sample_tray.{ext}").stat().st_size > 1000


def test_rebuild_is_identical(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    assert run("--out", a, "--no-lock").returncode == 0
    assert run("--out", b, "--no-lock").returncode == 0
    assert (a / "manifest.json").read_text() == (b / "manifest.json").read_text()
    assert (a / "sample_tray.stl").read_bytes() == (b / "sample_tray.stl").read_bytes()


def test_oversize_part_fails(tmp_path):
    r = run("--parts", CAD / "tests" / "fixtures", "--out", tmp_path, "--no-lock")
    assert r.returncode == 1, r.stdout + r.stderr
    assert "exceeds 250 mm limit: X=251.0 mm" in r.stdout
    assert json.loads((tmp_path / "manifest.json").read_text())["oversize_rail"]["size_mm"] == [251.0, 20.0, 10.0]


def test_changed_geometry_fails_without_lock_update(tmp_path):
    lock = tmp_path / "lock.json"
    lock.write_text(json.dumps({"sample_tray": {"size_mm": [1, 1, 1], "volume_mm3": 1, "stl_sha256": "x"}}))
    r = run("--out", tmp_path / "o", "--lock", lock)
    assert r.returncode == 1 and "geometry differs" in r.stdout
