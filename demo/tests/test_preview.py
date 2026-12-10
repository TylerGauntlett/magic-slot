"""Checks on demo/preview.py's choice of three.js (T-0148): a place the caller names and that does not hold the pinned
package stops the render, instead of falling through to demo/node_modules or the CDN. No browser needed.

    python3 -m pytest demo/tests/test_preview.py -q
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import preview  # noqa: E402


def package(root: Path) -> Path:
    """A stand-in three@0.128.0: the two files the page loads."""
    for rel in preview.CDN.values():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text("// three")
    return root


def test_a_bad_three_dir_raises_even_when_node_modules_has_three(tmp_path, monkeypatch):
    monkeypatch.delenv("THREE_DIR", raising=False)
    monkeypatch.setattr(preview, "HERE", tmp_path)          # demo/node_modules/three exists and is good
    package(tmp_path / "node_modules" / "three")
    with pytest.raises(SystemExit, match="--three-dir"):
        preview.find_three(tmp_path / "nowhere")
    with pytest.raises(SystemExit, match="--three-dir"):
        preview.find_three(package(tmp_path / "half") / "build")   # a folder, but not the package's root


def test_a_bad_three_dir_env_raises(tmp_path, monkeypatch):
    monkeypatch.setattr(preview, "HERE", tmp_path)
    package(tmp_path / "node_modules" / "three")
    monkeypatch.setenv("THREE_DIR", str(tmp_path / "nowhere"))
    with pytest.raises(SystemExit, match=r"\$THREE_DIR"):
        preview.find_three()


def test_good_places_in_order(tmp_path, monkeypatch):
    monkeypatch.delenv("THREE_DIR", raising=False)
    monkeypatch.setattr(preview, "HERE", tmp_path)
    assert preview.find_three() is None                         # nothing local: the CDN
    nm = package(tmp_path / "node_modules" / "three")
    assert preview.find_three() == nm.resolve()
    named = package(tmp_path / "mine")
    assert preview.find_three(named) == named.resolve()
    monkeypatch.setenv("THREE_DIR", str(named))
    assert preview.find_three() == named.resolve()
