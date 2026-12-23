#!/usr/bin/env python3
"""Write the SHA256 of each pinned Python package's file into pip-build-tools.txt and pip-constraints-*.txt (T-0213).

    python3 release/firmware/pin-hashes.py            # after changing a version: rewrites the three files
    python3 release/firmware/pin-hashes.py --check    # exit 1 if a file differs from what PyPI says today

install.sh runs pip with --require-hashes, so a package whose file is not listed is refused. One file is listed for each
package: the one pip takes on the Pi (64-bit Arm Linux, CPython 3.13) - a compiled wheel for it, else a pure Python
wheel, else the source archive. The hashes are PyPI's own (https://pypi.org/pypi/<name>/<version>/json, "digests").
--machine and --out are for trying install.sh's pip lines on another computer.
"""
import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = ["pip-build-tools.txt", "pip-constraints-klipper.txt", "pip-constraints-moonraker.txt"]
PIN = re.compile(r"([A-Za-z0-9_.-]+)==([^\s\\]+)")


def rank(filename, machine):
    """0 the wheel compiled for it, 1 a pure wheel, 2 source, None no use there."""
    if not filename.endswith(".whl"):
        return 2 if filename.endswith((".tar.gz", ".zip")) else None
    python, abi, platform = filename[:-4].split("-")[-3:]
    if platform == "any":
        return 1 if "py3" in python.split(".") else None
    if "manylinux" not in platform or machine not in platform:
        return None
    cp = re.fullmatch(r"cp3(\d+)", python)
    fits = python == "cp313" and abi == "cp313" or abi == "abi3" and cp and int(cp[1]) <= 13 or python == "py3"
    return 0 if fits else None


def lines(name, version, machine):
    with urllib.request.urlopen(f"https://pypi.org/pypi/{name}/{version}/json", timeout=60) as r:
        files = json.load(r)["urls"]
    ranked = [(rank(f["filename"], machine), f) for f in files if not f["yanked"]]
    best = min((k for k, _ in ranked if k is not None), default=None)
    if best is None:
        sys.exit(f"{name} {version}: PyPI has no file for this Pi")
    chosen = sorted(f["digests"]["sha256"] for k, f in ranked if k == best)
    note = ["# source only: compiled on the Pi"] if best == 2 else []
    return note + [" \\\n".join([f"{name}=={version}"] + [f"    --hash=sha256:{h}" for h in chosen])]


def build(path, machine):
    text = path.read_text()
    head = text[:text.index("\n\n") + 1]             # the comment at the top, up to the first blank line
    body = [line for name, version in PIN.findall(text[len(head):]) for line in lines(name, version, machine)]
    return head + "\n" + "\n".join(body) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--check", action="store_true")
    p.add_argument("--machine", default="aarch64")
    p.add_argument("--out", type=Path, default=HERE)
    a = p.parse_args()
    stale = []
    for name in FILES:
        new = build(HERE / name, a.machine)
        if a.check:
            stale += [name] if new != (HERE / name).read_text() else []
        else:
            (a.out / name).write_text(new)
    if stale:
        sys.exit(f"differs from PyPI: {', '.join(stale)}")


if __name__ == "__main__":
    main()
