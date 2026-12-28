#!/usr/bin/env python3
"""A copy of the Pyodide release the playground runs on, for the browser tests (T-0490).

    python3 demo/play/pyodide_copy.py --version     # the release named in worker.mjs, the one place that states it
    python3 demo/play/pyodide_copy.py <folder>      # makes the copy there, or completes and checks the one that is there

Visitors load Pyodide from its CDN. So did every browser test, and a pull request was red whenever the CDN did not answer one of
some 15 page loads. The `demo` workflow keeps this copy in its cache and gives the tests its folder as PYODIDE_DIR. Only what the
page loads is copied: Pyodide itself, and the packages in `PACKAGES` with what they need, each checked against the SHA-256 in the
release's own `pyodide-lock.json`. Standard library only.
"""
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

WORKER = Path(__file__).resolve().parent / "worker.mjs"
CORE = ("pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json")
PACKAGES = ("numpy", "opencv-python")                   # what worker.mjs gives loadPackage; test_pyodide_copy.py holds the two together
WAITS = (5, 15, 45, 90)                                 # seconds between tries of one file


def address():
    """The release's address as worker.mjs states it."""
    found = re.search(r'"(https://[^"]+/pyodide/v[^"/]+/full/)"', WORKER.read_text(encoding="utf-8"))
    if not found:
        raise SystemExit(f"{WORKER}: no address of a Pyodide release")
    return found[1]


def version():
    return re.search(r"/v([^/]+)/full/$", address())[1]


def wheels(lock):
    """{file name: SHA-256} of PACKAGES and everything they need, from the release's lock file."""
    out, ask = {}, list(PACKAGES)
    while ask:
        package = lock["packages"][ask.pop()]
        if package["file_name"] not in out:
            out[package["file_name"]] = package["sha256"]
            ask += package["depends"]
    return out


def faults(folder):
    """What is wrong with the copy in `folder`: nothing, if the page can run on it and it is the release worker.mjs names."""
    folder = Path(folder)
    missing = [f"{name} is missing" for name in CORE if not (folder / name).is_file()]
    if missing:
        return missing
    out = []
    if f'"{version()}"' not in (folder / "pyodide.mjs").read_text(encoding="utf-8"):
        out.append(f"pyodide.mjs is not of release {version()}, which worker.mjs names")
    for name, sha in wheels(json.loads((folder / "pyodide-lock.json").read_text(encoding="utf-8"))).items():
        if not (folder / name).is_file():
            out.append(f"{name} is missing")
        elif hashlib.sha256((folder / name).read_bytes()).hexdigest() != sha:
            out.append(f"{name} is not the file pyodide-lock.json names")
    return out


def fetch(url, to, waits=WAITS):
    """`url` into the file `to`, whole or not at all. Each failed try is printed with its reason."""
    for wait in (*waits, None):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                data = r.read()                         # raises IncompleteRead when the connection ends early
            part = to.with_name(to.name + ".part")
            part.write_bytes(data)
            part.replace(to)
            print(f"{to.name}: {len(data) / 1e6:.1f} MB")
            return
        except Exception as err:
            print(f"{url}: {type(err).__name__}: {err}", flush=True)
            if wait is None or (isinstance(err, urllib.error.HTTPError) and err.code == 404):
                raise SystemExit(f"could not fetch {url}") from err
            time.sleep(wait)


def make(folder, base=None, waits=WAITS):
    folder, base = Path(folder), base or address()
    folder.mkdir(parents=True, exist_ok=True)
    if not faults(folder):
        print(f"the copy of Pyodide {version()} in {folder} is whole")
        return
    for name in CORE:
        fetch(base + name, folder / name, waits)
    for name in wheels(json.loads((folder / "pyodide-lock.json").read_text(encoding="utf-8"))):
        fetch(base + name, folder / name, waits)
    wrong = faults(folder)
    if wrong:
        raise SystemExit("the copy is not good: " + "; ".join(wrong))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    print(version()) if sys.argv[1] == "--version" else make(sys.argv[1])
