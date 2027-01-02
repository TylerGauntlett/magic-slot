"""One build of the whole machine for every test that only reads it (T-0598).

`export` is the folder and the kept solids of one `assembly.export()`; `machine` is (manifest, solids) as `assembly.build()`
returns them, read anew from that one build for each test, so no test sees what another did to its copy. In CI the job's build
step made it: `CAD_BUILD_OUT` names its folder and `CAD_BUILD_SOLIDS` the file `cad/build.py --keep-solids` wrote. Without them
the first test that asks builds it, once in each pytest process. That it is what the sources give today is
`test_assembly.py::test_export_is_reproducible`'s to say: it builds again and compares every byte.
"""
import hashlib
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

CAD = Path(__file__).resolve().parents[1]
for p in (CAD.parent, CAD, CAD / "parts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))


def fingerprint(out):
    """What every file of a blueprint folder holds."""
    return {str(f.relative_to(out)): hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(out.rglob("*")) if f.is_file()}


@pytest.fixture(scope="session")
def export(tmp_path_factory):
    """The one build. A variable that names no build is an error, never a reason to build quietly."""
    import assembly
    folder, solids = os.environ.get("CAD_BUILD_OUT"), os.environ.get("CAD_BUILD_SOLIDS")
    if solids:
        assert folder, "CAD_BUILD_SOLIDS is set without CAD_BUILD_OUT: both come from one build"
        out, solids = Path(folder) / "blueprint", Path(solids)
        assert (out / "assembly.json").is_file(), f"CAD_BUILD_OUT={folder} holds no blueprint"
        assert solids.is_file(), f"CAD_BUILD_SOLIDS={solids} is not a file"
    else:
        tmp = tmp_path_factory.mktemp("machine")
        out, solids = tmp / "blueprint", tmp / "solids"
        _, problems = assembly.export(out, keep_as=solids)
        assert problems == []
    before = fingerprint(out)
    yield SimpleNamespace(out=out, solids=solids.read_bytes())
    assert fingerprint(out) == before, f"a test changed the shared build in {out}"


@pytest.fixture
def machine(export):
    """(manifest, solids), this test's own: about 0.2 s."""
    import assembly
    return assembly.kept(export.solids)
