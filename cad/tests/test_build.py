"""Pipeline checks: the parts build, match the lock and build the same twice; an oversize part is rejected.

A build of all parts takes minutes, so the tests share them (T-0316). The first is `cad/build.py` as a person runs it: in
CI the job has just done that as a step of its own, and `CAD_BUILD_OUT` names the folder it wrote. Without that variable
the tests build it themselves. The second build is always made here, against a lock that is wrong in one part: it shows
that such a lock fails, and what it wrote is compared with the first.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

CAD = Path(__file__).resolve().parents[1]
MOVED = "sample_tray"     # the part whose entry in the second build's lock is wrong

DRIFTING = '''"""A part that is not the same twice: its length comes from outside the source."""
import os

from build123d import Align, Box


def build():
    return Box(float(os.environ["DRIFT_MM"]), 20, 10, align=(Align.CENTER, Align.CENTER, Align.MIN))
'''


def run(*args, **env):
    return subprocess.run([sys.executable, str(CAD / "build.py"), *map(str, args)], capture_output=True, text=True,
                          env={**os.environ, **env})


def manifest(out):
    return json.loads((out / "manifest.json").read_text())


def output_errors(out, parts):
    """What is missing from a build's folder, or is not what its own manifest says."""
    built = manifest(out)
    errors = [f"{n}: in the manifest or in the folder of parts, not in both" for n in sorted(set(built) ^ set(parts))]
    for name in sorted(set(built) & set(parts)):
        for ext in ("stl", "step", "3mf"):
            f = out / f"{name}.{ext}"
            if not f.is_file() or f.stat().st_size <= 1000:
                errors.append(f"{f.name}: missing or empty")
            elif ext == "stl" and hashlib.sha256(f.read_bytes()).hexdigest() != built[name]["stl_sha256"]:
                errors.append(f"{f.name}: not the file its manifest describes")
    return errors


def differing(a, b):
    """The parts that two builds did not make the same: size, volume and every byte of the print file."""
    a, b = manifest(a), manifest(b)
    return sorted(n for n in set(a) | set(b) if a.get(n) != b.get(n))


@pytest.fixture(scope="module")
def parts():
    return [p.stem for p in (CAD / "parts").glob("*.py") if not p.name.startswith("_")]


@pytest.fixture(scope="module")
def first(tmp_path_factory):
    """The folder of a build that passed. A variable that names no build is an error, never a reason to build quietly."""
    given = os.environ.get("CAD_BUILD_OUT")
    if given:
        assert (Path(given) / "manifest.json").is_file(), f"CAD_BUILD_OUT={given} holds no build"
        return Path(given)
    out = tmp_path_factory.mktemp("first")
    r = run("--out", out)
    assert r.returncode == 0, r.stdout + r.stderr
    return out


@pytest.fixture(scope="module")
def second(first, tmp_path_factory):
    """All parts again, in a new process, against the first build's manifest with one part's entry changed."""
    tmp = tmp_path_factory.mktemp("second")
    lock = manifest(first)
    lock[MOVED] = {"size_mm": [1, 1, 1], "volume_mm3": 1, "stl_sha256": "x"}
    (tmp / "lock.json").write_text(json.dumps(lock))
    return SimpleNamespace(out=tmp / "out", result=run("--out", tmp / "out", "--lock", tmp / "lock.json"))


def test_parts_build_and_match_lock(first, parts):
    assert output_errors(first, parts) == []
    assert manifest(first) == json.loads((CAD / "manifest.lock.json").read_text())


def test_rebuild_is_identical(first, second, parts):
    assert output_errors(second.out, parts) == []
    assert differing(first, second.out) == []


def test_changed_geometry_fails_without_lock_update(second):
    r = second.result
    assert r.returncode == 1, r.stdout + r.stderr
    fails = [line for line in r.stdout.splitlines() if line.startswith("FAIL")]
    assert fails == [f"FAIL geometry differs from lock.json for: {MOVED}"], r.stdout


def test_a_part_that_drifts_between_builds_is_found(tmp_path):
    (tmp_path / "parts").mkdir()
    (tmp_path / "parts" / "drifting.py").write_text(DRIFTING)
    outs = {}
    for name, length in (("a", "30"), ("again", "30"), ("b", "30.001")):
        outs[name] = tmp_path / name
        r = run("--parts", tmp_path / "parts", "--out", outs[name], "--no-lock", DRIFT_MM=length)
        assert r.returncode == 0, r.stdout + r.stderr
    assert differing(outs["a"], outs["again"]) == []
    assert differing(outs["a"], outs["b"]) == ["drifting"]


def test_a_folder_that_is_not_the_build_it_says_is_found(first, parts, tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    for f in first.iterdir():
        if f.is_file():
            shutil.copy(f, out)
    assert output_errors(out, parts) == []
    with open(out / f"{MOVED}.stl", "ab") as f:
        f.write(b"x")
    (out / f"{MOVED}.3mf").unlink()
    assert output_errors(out, parts) == [f"{MOVED}.stl: not the file its manifest describes", f"{MOVED}.3mf: missing or empty"]
    assert output_errors(out, [*parts, "new_part"])[0].startswith("new_part: ")


def test_oversize_part_fails(tmp_path):
    r = run("--parts", CAD / "tests" / "fixtures", "--out", tmp_path, "--no-lock")
    assert r.returncode == 1, r.stdout + r.stderr
    assert "exceeds 250 mm limit: X=251.0 mm" in r.stdout
    assert manifest(tmp_path)["oversize_rail"]["size_mm"] == [251.0, 20.0, 10.0]
