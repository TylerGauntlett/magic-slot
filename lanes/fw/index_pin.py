#!/usr/bin/env python3
"""Is the card data the Pi installs still the newest one published? (T-0538)

`release/firmware/versions.env` pins one recognition index (INDEX_TAG and four more lines). `vision-index.yml` publishes a
newer `index-YYYYMMDD` release about once a month, and since T-0500 a person gets it only once the pin has moved. This
script reads the repository's releases and compares the dates in the tags (ICD-06 section 5, "Which release is installed").

    python3 lanes/fw/index_pin.py           # 0 the newest, 1 behind, 2 not checked
    python3 lanes/fw/index_pin.py --warn    # a GitHub warning in place of a failure; always exits 0
    python3 lanes/fw/index_pin.py --pins    # download the newest index, check it, print its five INDEX_ lines

--pins prints nothing to copy (and exits 1) when the index's two files do not belong together, when this software does not
read its format or hash version, or when it was audited with a renumbered set that `recog.RENUMBERED_SETS` lacks: then the
software changes first. GH_TOKEN, if set, is sent to api.github.com only. Where it runs: `board`, with --warn, so on every
pull request and every push to main. How to move the pin: release/firmware/README.md, "Moving the card data's pin".
"""
from __future__ import annotations

import argparse
import hashlib
import http.client
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VERSIONS = ROOT / "release" / "firmware" / "versions.env"
RECOG = ROOT / "software" / "recognition" / "recog.py"
REPO = "TylerGauntlett/magic-slot"
API = f"https://api.github.com/repos/{REPO}/releases"
FILES = f"https://github.com/{REPO}/releases/download"
TAG = re.compile(r"index-\d{8}")
PER_PAGE = 100

NEWEST, BEHIND, UNCHECKED = "newest", "behind", "not checked"


class Unchecked(Exception):
    """The comparison could not be made; never read as `newest`."""


def pins(text: str) -> dict:
    return dict(re.findall(r"^(INDEX_\w+)=(.*)$", text, re.M))


def download(url: str) -> bytes:
    req = urllib.request.Request(url)
    token = os.environ.get("GH_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        req.add_unredirected_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read()
    except (OSError, http.client.HTTPException) as e:
        raise Unchecked(f"{url} could not be read: {e}") from e


def published(get=download) -> list:
    """The tags of every published index release, oldest first."""
    tags, page = [], 1
    while True:
        try:
            got = json.loads(get(f"{API}?per_page={PER_PAGE}&page={page}"))
            tags += [r["tag_name"] for r in got if not r["draft"] and TAG.fullmatch(r["tag_name"])]
        except (ValueError, KeyError, TypeError) as e:
            raise Unchecked(f"GitHub's list of releases does not read as one: {e!r}") from e
        if len(got) < PER_PAGE:
            return sorted(tags)
        page += 1


def check(versions: str, get=download) -> dict:
    """{"state": newest | behind | not checked, "tag": the pin, "newest", "why"}"""
    tag = pins(versions).get("INDEX_TAG", "")
    res = {"state": UNCHECKED, "tag": tag, "newest": "", "why": ""}
    try:
        if not TAG.fullmatch(tag):
            raise Unchecked(f"versions.env pins no index release (INDEX_TAG is {tag or 'empty'})")
        tags = published(get)
        if tag not in tags:
            raise Unchecked(f"the pinned {tag} is not among the published releases ({', '.join(tags) or 'no index-* at all'})")
        res["newest"] = tags[-1]
        if tags[-1] > tag:
            res["state"] = BEHIND
            res["why"] = (f"versions.env pins {tag}, and {tags[-1]} is published. Nobody gets the newer card data until the pin "
                          'moves: release/firmware/README.md, "Moving the card data\'s pin"')
        else:
            res["state"], res["why"] = NEWEST, f"{tag} is the newest index published"
    except Unchecked as e:
        res["why"] = str(e)
    return res


def renumbered_sets(source: str) -> set:
    """recog.RENUMBERED_SETS, read from the source: importing recog needs OpenCV."""
    m = re.search(r"^RENUMBERED_SETS = \(([^)]*)\)", source, re.M)
    if not m:
        raise Unchecked("recog.py has no RENUMBERED_SETS that can be read")
    return set(re.findall(r'"(\w+)"', m.group(1)))


def new_pins(tag: str, versions: str, recog: str, get=download) -> tuple:
    """(the five lines for versions.env, what stands in the way: [] when the pin may move)"""
    npz, manifest = (get(f"{FILES}/{tag}/{f}") for f in ("index.npz", "index.json"))
    sha = hashlib.sha256(npz).hexdigest()
    try:
        m = json.loads(manifest)
        fmt, version, named, audited = m["format"], m["hash_version"], m["sha256"], m["audit"].get("renumbered_sets")
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        raise Unchecked(f"{tag}'s index.json does not read as ICD-06 section 5 says: {e!r}") from e
    now, wrong = pins(versions), []
    if named != sha:
        wrong.append(f"index.json names an index.npz with SHA256 {named}; the one published has {sha}")
    for what, key, got in (("format", "INDEX_FORMAT", fmt), ("hash version", "INDEX_HASH_VERSION", version)):
        if str(got) != now.get(key):
            wrong.append(f"{what} {got}: this software reads {now.get(key)}")
    if audited is None:
        wrong.append("index.json does not say which renumbered sets it was audited with (audit.renumbered_sets)")
    elif set(audited) - renumbered_sets(recog):
        wrong.append(f"recog.RENUMBERED_SETS lacks {', '.join(sorted(set(audited) - renumbered_sets(recog)))}")
    lines = [f"INDEX_TAG={tag}", f"INDEX_SHA256={sha}", f"INDEX_JSON_SHA256={hashlib.sha256(manifest).hexdigest()}",
             f"INDEX_FORMAT={fmt}", f"INDEX_HASH_VERSION={version}"]
    return lines, wrong


def main(argv=None, get=download) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--versions", type=Path, default=VERSIONS, help="another versions.env")
    how = ap.add_mutually_exclusive_group()
    how.add_argument("--warn", action="store_true", help="print a GitHub warning and exit 0 whatever the result")
    how.add_argument("--pins", action="store_true", help="check the newest index and print its lines for versions.env")
    a = ap.parse_args(argv)
    versions = a.versions.read_text()
    res = check(versions, get)
    print(f"index pin: {res['state']}. {res['why']}")
    if a.pins and res["state"] == BEHIND:
        try:
            lines, wrong = new_pins(res["newest"], versions, RECOG.read_text(), get)
        except Unchecked as e:
            print(f"index pin: {UNCHECKED}. {e}")
            return 2
        print("\n".join([f"Do not move the pin to {res['newest']} yet:", *(f"  {w}" for w in wrong)] if wrong else lines))
        return 1 if wrong else 0
    if res["state"] == NEWEST:
        return 0
    if a.warn:
        esc = f"{res['state']}: {res['why']}".replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
        print(f"::warning file=release/firmware/versions.env,title=Pinned card data::{esc}")
        return 0
    return 1 if res["state"] == BEHIND else 2


if __name__ == "__main__":
    sys.exit(main())
