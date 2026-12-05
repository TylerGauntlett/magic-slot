"""Shared by every test in this folder.

Each test runs twice: once with `params.DEFAULT_LAYOUT` as it is in the file and once with it set to the other
layout (T-0091). So no test here can lean on what `Twin()` builds when told nothing, and switching the default
(T-0092, lane `app`) cannot break this folder. A test that needs a particular machine names its layout.
When `P.OPEN_WALL_LAYOUT` is deleted, delete the fixture with it.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))

import pytest  # noqa: E402

import params as P  # noqa: E402

LAYOUTS = {layout.name: layout for layout in (P.OPEN_WALL_LAYOUT, P.ENCLOSED_LAYOUT)}


@pytest.fixture(autouse=True, params=sorted(LAYOUTS), ids=lambda name: f"default={name}")
def default_layout(request, monkeypatch):
    monkeypatch.setattr(P, "DEFAULT_LAYOUT", LAYOUTS[request.param])
    return LAYOUTS[request.param]
