#!/usr/bin/env python3
"""Is the guide release the Pi installs still what release/guide/ says today? (T-0329)

`release/firmware/versions.env` pins one guide release (GUIDE_TAG, GUIDE_SHA256); a guide edited later reaches the Pi
only through a newer release and a new pin. This script takes the pinned archive, checks its SHA256, builds the pages
again from the working tree with `demo/guide/build_guide.py`, and names every file and section that differs.

    pip install -r demo/guide/requirements.txt
    python3 lanes/fw/guide_pin.py                      # downloads the pinned archive; 0 same, 1 behind, 2 not checked
    python3 lanes/fw/guide_pin.py --archive FILE       # the same with an archive already here
    python3 lanes/fw/guide_pin.py --warn               # a GitHub warning in place of a failure; always exits 0
    python3 lanes/fw/guide_pin.py --json guide-pin.json    # also write the result, for meta/order_point.py --guide-pin

The release's own tag and commit stand in the foot of every page. They are read from the archive and given to the new
build, so they never count as a difference. Pages are compared, not archives, so another zlib does not matter.

Where it runs: `guide pages` with --warn (a pull request that edits a guide is behind by nature until it has merged and
been released), and the `order point` workflow with --json, where a pin that is behind makes OP-10 `not met`.

To clear it: Actions, "guide pages", Run workflow on main with "publish" ticked; then put the GUIDE_TAG and GUIDE_SHA256
its summary prints into versions.env.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import html
import io
import json
import re
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "demo" / "guide"))

import build_guide  # noqa: E402

VERSIONS = ROOT / "release" / "firmware" / "versions.env"
RELEASES = "https://github.com/TylerGauntlett/magic-slot/releases/download"
FOOT_COMMIT = re.compile(r"built from commit ([0-9a-f]{7,40})\b")
HEAD = re.compile(r'<h[1-6][^>]*>(.*?)</h[1-6]>')
SHOWN = 8       # sections named per page before "and N more"

SAME, BEHIND, UNCHECKED = "same", "behind", "not checked"


class Unchecked(Exception):
    """The comparison could not be made; never read as `same`."""


def pins(text: str) -> dict:
    return dict(re.findall(r"^(GUIDE_\w+)=(.*)$", text, re.M))


def download(url: str) -> bytes:
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            return r.read()
    except OSError as e:
        raise Unchecked(f"{url} could not be downloaded: {e}") from e


def unpack(data: bytes) -> dict:
    """{path in the site: bytes} of every file in the archive."""
    try:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
            return {m.name: tar.extractfile(m).read() for m in tar.getmembers() if m.isfile()}
    except (tarfile.TarError, OSError, EOFError) as e:
        raise Unchecked(f"the pinned archive cannot be read: {e}") from e


def sections(lines: list) -> list:
    """For each line of a built page, the heading it stands under; the template's own lines are named as such."""
    out, now = [], "the page around the guide (demo/guide/page.html)"
    for line in lines:
        if "</main>" in line:
            now = "the page around the guide (demo/guide/page.html)"
        elif "<main>" in line:
            now = "the top of the page"
        m = HEAD.search(line)
        if m:
            now = html.unescape(re.sub(r"<[^>]+>", "", m.group(1)))
        out.append(now)
    return out


def changed_sections(old: bytes, new: bytes) -> list:
    """The headings under which two versions of a page differ, in reading order, each once."""
    a, b = (x.decode("utf-8", "replace").splitlines() for x in (old, new))
    sa, sb = sections(a), sections(b)
    found = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != "equal":
            found += sb[j1:j2] or sa[i1:i2]
    return list(dict.fromkeys(found))


def compare(old: dict, new: dict) -> list:
    """One line per file that differs between the released site and the one built now; [] when they are the same."""
    out = []
    for name in sorted(old.keys() | new.keys()):
        if name not in new:
            out.append(f"{name}: in the release, no longer built")
        elif name not in old:
            out.append(f"{name}: built now, not in the release")
        elif old[name] != new[name]:
            if not name.endswith(".html"):
                out.append(f"{name}: changed")
                continue
            where = changed_sections(old[name], new[name])
            more = f"; and {len(where) - SHOWN} more" if len(where) > SHOWN else ""
            out.append(f"{name}: " + "; ".join(where[:SHOWN]) + more)
    return out


def check(versions: str, archive: bytes | None = None, src: Path = build_guide.SRC,
          release: Path = build_guide.RELEASE) -> dict:
    """{"state": same | behind | not checked, "tag", "commit", "why", "differs": [...]}"""
    p = pins(versions)
    tag, want = p.get("GUIDE_TAG", ""), p.get("GUIDE_SHA256", "")
    res = {"state": UNCHECKED, "tag": tag, "commit": "", "why": "", "differs": []}
    try:
        if not tag:
            raise Unchecked("versions.env pins no guide release (GUIDE_TAG is empty)")
        data = download(f"{RELEASES}/{tag}/{p.get('GUIDE_ASSET', '')}") if archive is None else archive
        got = hashlib.sha256(data).hexdigest()
        if got != want:
            raise Unchecked(f"the archive of {tag} has SHA256 {got}, versions.env pins {want or 'none'}")
        old = unpack(data)
        m = FOOT_COMMIT.search(old.get("index.html", b"").decode("utf-8", "replace"))
        if not m:
            raise Unchecked(f"no commit in the foot of {tag}'s index.html")
        res["commit"] = m.group(1)
        with tempfile.TemporaryDirectory() as d:
            site = Path(d) / "site"
            try:
                names = build_guide.build(site, commit=m.group(1), tag=tag, src_dir=src, release=release)
            except build_guide.BuildError as e:
                raise Unchecked(f"the guides do not build: {e}") from e
            new = {n: (site / n).read_bytes() for n in names}
        res["differs"] = compare(old, new)
        res["state"] = BEHIND if res["differs"] else SAME
        res["why"] = (f"{tag} (built at {m.group(1)}) differs from release/guide/ in {len(res['differs'])} of "
                      f"{len(old.keys() | new.keys())} files" if res["differs"] else
                      f"{tag} (built at {m.group(1)}) is what release/guide/ builds: {len(new)} files alike")
    except Unchecked as e:
        res["why"] = str(e)
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--archive", type=Path, help="the pinned guide-pages.tar.gz, if it is already here")
    ap.add_argument("--versions", type=Path, default=VERSIONS, help="another versions.env")
    ap.add_argument("--warn", action="store_true", help="print a GitHub warning and exit 0 whatever the result")
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    res = check(a.versions.read_text(), a.archive.read_bytes() if a.archive else None)
    print(f"guide pin: {res['state']}. {res['why']}")
    for line in res["differs"]:
        print(f"  {line}")
    if a.json:
        a.json.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    if res["state"] == SAME:
        return 0
    if a.warn:
        text = f"{res['state']}: {res['why']}" + "".join("\n" + x for x in res["differs"])
        esc = text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
        print(f"::warning file=release/firmware/versions.env,title=Pinned guide release::{esc}")
        return 0
    return 1 if res["state"] == BEHIND else 2


if __name__ == "__main__":
    sys.exit(main())
