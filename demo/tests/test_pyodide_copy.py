"""The copy of Pyodide the browser tests run on (demo/play/pyodide_copy.py, T-0490): made from a small stand-in release, no network."""
import functools
import hashlib
import http.server
import json
import os
import re
import sys
import threading
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "play"))
import pyodide_copy  # noqa: E402


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture
def release(tmp_path):
    """A stand-in release on a local server: (its folder, its address)."""
    folder = tmp_path / "release"
    folder.mkdir()
    for name in pyodide_copy.CORE:
        (folder / name).write_bytes(b"x")
    (folder / "pyodide.mjs").write_text(f'var v="{pyodide_copy.version()}";')
    packages = {}
    for name, needs in (("numpy", []), ("opencv-python", ["numpy", "extra"]), ("extra", []), ("not-loaded", [])):
        data = name.encode()
        (folder / f"{name}.whl").write_bytes(data)
        packages[name] = {"file_name": f"{name}.whl", "sha256": hashlib.sha256(data).hexdigest(), "depends": needs}
    (folder / "pyodide-lock.json").write_text(json.dumps({"packages": packages}))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(folder)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield folder, f"http://127.0.0.1:{server.server_address[1]}/"
    server.shutdown()


def test_a_copy_holds_what_the_page_loads_and_no_more(release, tmp_path):
    copy = tmp_path / "copy"
    pyodide_copy.make(copy, release[1], waits=())
    assert pyodide_copy.faults(copy) == []
    assert {p.name for p in copy.iterdir()} == {*pyodide_copy.CORE, "numpy.whl", "opencv-python.whl", "extra.whl"}
    pyodide_copy.make(copy, "http://127.0.0.1:9/", waits=())       # a whole copy asks nobody


def test_a_copy_of_another_release_or_a_broken_one_is_named(release, tmp_path):
    copy = tmp_path / "copy"
    pyodide_copy.make(copy, release[1], waits=())
    (copy / "numpy.whl").write_bytes(b"cut off")
    assert pyodide_copy.faults(copy) == ["numpy.whl is not the file pyodide-lock.json names"]
    pyodide_copy.make(copy, release[1], waits=())                  # and is made good
    (copy / "pyodide.mjs").write_text('var v="0.0.1";')
    assert "worker.mjs names" in pyodide_copy.faults(copy)[0]
    (release[0] / "pyodide.mjs").write_text('var v="0.0.1";')      # the address gives another release than it says
    with pytest.raises(SystemExit, match="worker.mjs names"):
        pyodide_copy.make(copy, release[1], waits=())


def test_a_file_that_does_not_come_ends_it(release, tmp_path):
    (release[0] / "extra.whl").unlink()
    with pytest.raises(SystemExit, match="could not fetch .*extra.whl"):
        pyodide_copy.make(tmp_path / "copy", release[1], waits=())


def test_the_packages_are_the_ones_the_page_loads():
    asked = re.search(r"loadPackage\((\[[^\]]*\])", pyodide_copy.WORKER.read_text(encoding="utf-8"))
    assert tuple(json.loads(asked[1])) == pyodide_copy.PACKAGES


def test_the_copy_in_use_is_the_release_the_page_names():
    if not os.environ.get("PYODIDE_DIR"):
        pytest.skip("no PYODIDE_DIR: the browser tests load Pyodide from its CDN")
    assert pyodide_copy.faults(os.environ["PYODIDE_DIR"]) == []
