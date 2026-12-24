"""The playground's machine as one file: `machine.zip`, which the page unpacks into the browser's Python.

In it, under the paths they have in this repository (the code finds its files from its own place: `hardware.ROOT`, `catalog.py`,
`params.py`): the service, the twin, the simulated camera, the recognition, the documents and the firmware configuration they read,
and `demo/play/vm.py`. Tests, scripts that only a person runs and `serve.py` (uvicorn, a socket, a second thread) are left out.
Under `site/`: `software/service/requirements.txt`'s Starlette and what it needs, as installed here; numpy and OpenCV are not in
it: they are compiled, and come with Pyodide.
"""
from __future__ import annotations

import importlib.metadata
import io
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CODE = ("software/service", "simulation/twin", "simulation/camera", "software/recognition")
LEFT_OUT = {"serve.py", "soak_report.py", "pi_camera.py", "pi_inputs.py", "moonraker.py", "conftest.py", "cli.py", "evaluate.py", "full_index.py",
            "real_eval.py", "renumber_audit.py", "synth.py", "accuracy.py", "soak.py", "sweeps.py", "check_klipper_clock.py"}
DATA = ("docs/interfaces/ICD-01-wall.json", "docs/interfaces/ICD-05-catalog-schema.md", "simulation/klipper/config/machine.cfg")
# Starlette and whatever the Starlette installed here needs, as installed here: pure Python, each under a licence that lets it be
# passed on with its text. Which libraries that is depends on the versions pip resolved (anyio has needed sniffio and has not), so
# the list is read from their own metadata, not written down. `test_play_vm.py` fails if the service's session loads a library that
# is neither among them nor Pyodide's own (`COMPILED`).
SITE_ROOT = "starlette"
COMPILED = ("numpy", "cv2")                            # loaded by the page from Pyodide's distribution (worker.mjs)
STAMP = (2026, 1, 1, 0, 0, 0)                          # one date for every entry: the same sources give the same file


def files() -> list[Path]:
    out = [ROOT / "demo" / "play" / "vm.py"]
    for folder in CODE:
        out += [p for p in sorted((ROOT / folder).glob("*.py")) if not p.name.startswith("test_") and p.name not in LEFT_OUT]
    return out + [ROOT / d for d in DATA]


def libraries() -> list[str]:
    """`SITE_ROOT` and every library it requires that is installed, by name. A requirement behind an extra is not one; one that
    this Python does not need is not installed, and Pyodide's Python is one version on from CI's at most."""
    found, todo = [], [SITE_ROOT]
    while todo:
        name = todo.pop()
        try:
            dist = importlib.metadata.distribution(name)
        except importlib.metadata.PackageNotFoundError:
            continue
        key = re.sub(r"[-_.]+", "_", dist.metadata["Name"]).lower()
        if key in found:
            continue
        found.append(key)
        for line in dist.requires or []:
            if "extra ==" not in line:
                todo.append(re.match(r"[A-Za-z0-9_.\-]+", line).group())
    return sorted(found)


def site() -> list[tuple[str, bytes]]:
    out = []
    for name in libraries():
        dist = importlib.metadata.distribution(name)
        for f in sorted(dist.files or [], key=str):
            if "__pycache__" in f.parts or f.suffix in (".pyc", ".pyo", ".so") or ".." in f.parts:
                continue
            path = Path(dist.locate_file(f))
            if path.is_file():
                out.append((f"site/{f.as_posix()}", path.read_bytes()))
    return out


def versions() -> dict:
    return {name: importlib.metadata.version(name) for name in libraries()}


def build() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for path in files():
            z.writestr(zipfile.ZipInfo(path.relative_to(ROOT).as_posix(), STAMP), path.read_bytes(), zipfile.ZIP_DEFLATED)
        for name, data in site():
            z.writestr(zipfile.ZipInfo(name, STAMP), data, zipfile.ZIP_DEFLATED)
    return buf.getvalue()


if __name__ == "__main__":
    import sys
    data = build()
    Path(sys.argv[1]).write_bytes(data)
    print(f"{len(data) / 1e6:.2f} MB, {len(files())} of the repository's files, libraries {versions()}")
