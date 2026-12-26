"""ICD-06 section 5, "What the service must do", against `card_data.py` (T-0324): the installed index and guide pages read
from a stand-in `~/card-catalog` in a temporary folder. What the machine does without card data is in `test_pickplace.py`.

The cut-off swap is judged against the install's own code: `finish_swap()` is cut out of `release/firmware/install.sh` and
run by bash on a copy of the same leftovers, and both must leave the same files.
"""
import ast
import contextlib
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pytest

import card_data
from card_data import CardData, Guide, GuideError

ROOT = Path(__file__).resolve().parents[2]
INSTALL = ROOT / "release/firmware/install.sh"
sys.path.insert(0, str(ROOT / "software/recognition"))
import recog  # noqa: E402

BULK = "default-cards-20261204100628.jsonl.gz"       # the first release's (ICD-06 section 5)


def put_pair(folder, bulk_file=BULK, cards=3, **manifest):
    """A real, small index and its manifest, as the publish job writes them."""
    folder.mkdir(parents=True, exist_ok=True)
    records = [{"id": f"{bulk_file}-{i}", "name": f"Card {i}", "set": "tst", "collector_number": str(i)} for i in range(cards)]
    hashes = np.random.default_rng(cards).integers(0, 256, (cards, recog.HASH_BITS // 8), dtype=np.uint8)
    recog.Index(records, hashes).save(folder / "index.npz")
    about = {"format": 1, "hash_version": 1, "bulk_file": bulk_file, "printings": cards,
             "sha256": hashlib.sha256((folder / "index.npz").read_bytes()).hexdigest(), **manifest}
    (folder / "index.json").write_text(json.dumps(about))


def tree(root):
    return {str(p.relative_to(root)): p.read_bytes() if p.is_file() else None for p in root.rglob("*")}


# ---- the index -------------------------------------------------------------------------------------------------------

def test_the_installed_pair_is_loaded_and_says_which_release_it_is(tmp_path):
    put_pair(tmp_path / "index")
    data = CardData(tmp_path)
    index = data.load()
    assert index is data.index and [r["name"] for r in index.records] == ["Card 0", "Card 1", "Card 2"]
    assert index.hashes.shape == (3, 32)
    assert data.tag == "index-20261204" and data.status() == {"loaded": True, "date": "2026-12-04", "printings": 3}


def test_the_tag_is_read_again_at_each_load_not_remembered(tmp_path):
    data = CardData(tmp_path)
    put_pair(tmp_path / "index")
    data.load()
    put_pair(tmp_path / "index", "default-cards-20270102090000.jsonl.gz", cards=4)      # the install was run again
    data.load()
    assert data.tag == "index-20270102" and data.status()["printings"] == 4
    shutil.rmtree(tmp_path / "index")
    assert data.load() is None and data.tag == "" and data.status() == {"loaded": False, "why": "none"}


def test_a_manifest_with_no_date_loads_and_claims_none(tmp_path):
    put_pair(tmp_path / "index", bulk_file="something-else.gz")
    data = CardData(tmp_path)
    assert data.load() is not None and data.tag == "" and data.status() == {"loaded": True, "printings": 3}


@pytest.mark.parametrize("why, damage", [
    ("none", lambda d: shutil.rmtree(d)),
    ("none", lambda d: [f.unlink() for f in d.iterdir()]),                  # the folder the install makes before it has a pair
    ("unreadable", lambda d: (d / "index.json").unlink()),
    ("unreadable", lambda d: (d / "index.npz").unlink()),
    ("unreadable", lambda d: (d / "index.json").write_text("{")),
    ("unreadable", lambda d: (d / "index.json").write_bytes(b"\xff\xfe\x00")),
    ("unreadable", lambda d: (d / "index.json").write_text("[1]")),
    ("unreadable", lambda d: (d / "index.json").write_text("{}")),
    ("mismatched", lambda d: (d / "index.npz").write_bytes((d / "index.npz").read_bytes()[:-1])),
    ("mismatched", lambda d: put_pair(d, sha256="0" * 64)),
    ("format", lambda d: put_pair(d, format=2)),
    ("format", lambda d: put_pair(d, hash_version=2)),
    ("format", lambda d: put_pair(d, hash_version=None)),
])
def test_an_index_that_fails_a_check_is_no_card_data_and_never_an_error(tmp_path, why, damage):
    put_pair(tmp_path / "index")
    damage(tmp_path / "index")
    data = CardData(tmp_path)
    assert data.load() is None and data.index is None
    assert data.status() == {"loaded": False, "why": why} and data.tag == ""


def test_a_file_that_matches_its_manifest_and_is_no_index_is_unreadable(tmp_path):
    (tmp_path / "index").mkdir()
    (tmp_path / "index/index.npz").write_bytes(b"not a zip")
    (tmp_path / "index/index.json").write_text(json.dumps(
        {"format": 1, "hash_version": 1, "bulk_file": BULK, "sha256": hashlib.sha256(b"not a zip").hexdigest()}))
    data = CardData(tmp_path)
    assert data.load() is None and data.status()["why"] == "unreadable" and data.tag == ""


def test_the_reasons_are_the_documented_ones_and_the_service_reads_what_the_install_pins():
    source = Path(card_data.__file__).read_text()
    used = set(re.findall(r'self\.why = "([a-z]+)"', source))
    assert used == set(card_data.WHY)
    pins = dict(re.findall(r"(?m)^([A-Z0-9_]+)=(.*)$", (ROOT / "release/firmware/versions.env").read_text()))
    assert (int(pins["INDEX_FORMAT"]), int(pins["INDEX_HASH_VERSION"])) in card_data.READS


def test_the_publish_jobs_tag_rule_is_the_services():
    source = (ROOT / "software/recognition/index_refresh.py").read_text()          # vision-index.yml's gate job runs it
    rule = re.search(r're\.search\(r"([^"]+)", bulk_file', source)[1]
    assert f're.search(r"{rule}"' in Path(card_data.__file__).read_text()
    assert card_data.release_tag(BULK) == "index-20261204" and card_data.release_tag(None) == ""


def test_nothing_here_can_fetch_anything():
    """ICD-06 section 5, "Fetch nothing at its own install": the module imports nothing that reaches a network."""
    names = set()
    for node in ast.walk(ast.parse(Path(card_data.__file__).read_text())):
        names |= {a.name for a in node.names} if isinstance(node, ast.Import) else set()
        names |= {node.module} if isinstance(node, ast.ImportFrom) else set()
    assert names == {"__future__", "contextlib", "fcntl", "hashlib", "json", "logging", "mimetypes", "re", "shutil", "time", "pathlib",
                     "station"}


# ---- a swap that was cut off -----------------------------------------------------------------------------------------

def bash_settle(root, name):
    """The install's own `finish_swap()`, on `root`."""
    text = INSTALL.read_text()
    body = re.search(r"(?ms)^finish_swap\(\) \{\n.*?^\}\n", text)[0]
    script = 'set -euo pipefail\nsay() { echo "$*"; }\n' + body + 'finish_swap "$1" "$2/$1" "$2/.$1.new" "$2/.$1.old" "$2/.$1.ready"\n'
    subprocess.run(["bash", "-c", script, "bash", name, str(root)], check=True, capture_output=True, text=True)


def leftovers(root, name, current, new, old, ready):
    """`root` as a cut-off run left it: each of the three folders holds a pair of its own cards, or is not there."""
    for there, folder, cards in ((current, name, 3), (new, f".{name}.new", 4), (old, f".{name}.old", 5)):
        if there:
            put_pair(root / folder, cards=cards)
            put_pair(root / folder / "previous", cards=cards + 10)
    if ready:
        (root / f".{name}.ready").write_text("; the index it replaced is in previous/")


@pytest.mark.parametrize("name", ["index", "guide"])
@pytest.mark.parametrize("state", [(c, n, o, r) for c in (0, 1) for n in (0, 1) for o in (0, 1) for r in (0, 1)])
def test_every_leftover_is_settled_as_the_install_settles_it(tmp_path, name, state):
    """All 16 combinations of the three folders and the marker, the four kill points of `swap_in()` among them."""
    ours, theirs = tmp_path / "ours", tmp_path / "theirs"
    leftovers(ours, name, *state) if any(state[:3]) else (ours.mkdir(), leftovers(ours, name, *state))
    shutil.copytree(ours, theirs)
    card_data.settle(ours, name)
    bash_settle(theirs, name)
    assert tree(ours) == tree(theirs)
    assert {p.name for p in ours.iterdir()} <= {name}
    assert card_data.settle(ours, name) is None and tree(ours) == tree(theirs)          # settled: nothing more to do


@pytest.mark.parametrize("point, state, cards", [
    ("index-built", (1, 1, 0, 0), 3),                    # not marked complete: the old pair stays
    ("index-ready", (1, 1, 0, 1), 4),
    ("index-old-moved", (0, 1, 1, 1), 4),
    ("index-new-in", (1, 0, 1, 1), 3),                   # `index/` is already the new one
])
def test_at_each_kill_point_the_service_starts_with_an_index(tmp_path, point, state, cards):
    assert f"stop_at {point}" in INSTALL.read_text() or 'stop_at "$what-' + point.removeprefix("index-") in INSTALL.read_text()
    leftovers(tmp_path, "index", *state)
    data = CardData(tmp_path)
    assert len(data.load().records) == cards and data.tag == "index-20261204"
    assert {p.name for p in tmp_path.iterdir()} == {"index", card_data.LOCK}


@pytest.mark.parametrize("cut", range(1, 6))
def test_a_cut_while_the_service_settles_is_settled_by_the_next_start(tmp_path, monkeypatch, cut):
    """The power goes again before the `cut`th change to the folder: the next start still ends with the new pair."""
    leftovers(tmp_path, "index", 1, 1, 1, 1)
    left = [cut]

    class Off(Exception):
        pass

    def counted(call):
        def change(*args, **kwargs):
            left[0] -= 1
            if left[0] == 0:
                raise Off
            return call(*args, **kwargs)
        return change
    with monkeypatch.context() as patch:
        patch.setattr(Path, "rename", counted(Path.rename))
        patch.setattr(Path, "unlink", counted(Path.unlink))
        patch.setattr(card_data.shutil, "rmtree", counted(shutil.rmtree))
        with pytest.raises(Off):
            card_data.settle(tmp_path, "index")
    assert len(CardData(tmp_path).load().records) == 4 and {p.name for p in tmp_path.iterdir()} == {"index", card_data.LOCK}


def test_a_swap_that_cannot_be_settled_does_not_stop_the_service(tmp_path, monkeypatch):
    leftovers(tmp_path, "index", 1, 1, 0, 1)
    monkeypatch.setattr(Path, "rename", lambda *a: (_ for _ in ()).throw(PermissionError("read-only")))
    assert len(CardData(tmp_path).load().records) == 3                                   # what is there is used


# ---- one lock for the install and the service (T-0343) ----------------------------------------------------------------

CURL = """#!/bin/bash
# Stands in for the download: half of index.npz, then nothing until the file `go` is there.
while [ "$1" != -o ]; do shift; done
from="$STAND/new/${3##*/}"
case "$from" in *.npz) ;; *) exec cp "$from" "$2";; esac
{ head -c 200 "$from"; touch "$STAND/half"; until [ -e "$STAND/go" ]; do sleep 0.02; done; tail -c +201 "$from"; } > "$2"
"""


class Install:
    """Steps 6 and 7 of the real install.sh, word for word, on a stand-in home and release; its download stops half way."""

    def __init__(self, home, lock_wait=None):
        self.stand, self.root = home / "stand", home / "card-catalog"
        put_pair(self.root / "index", cards=3)
        put_pair(self.stand / "new", "default-cards-20270102090000.jsonl.gz", cards=4)
        (self.stand / "curl").write_text(CURL)
        (self.stand / "curl").chmod(0o755)
        text = INSTALL.read_text()
        steps = text[text.index("\n# 6. The recognition index"):text.index('\nsay "done. Check:')]
        if lock_wait is not None:
            steps, n = re.subn(r"(?m)^LOCK_WAIT=\d+", f"LOCK_WAIT={lock_wait}", steps)
            assert n == 1
        names = "\n".join(re.findall(r"(?m)^(?:CC|IDX|GUIDE|INCOMING|RELEASES)=.*$|^(?:say|die)\(\) .*$", text))
        sha = {f: hashlib.sha256((self.stand / "new" / f).read_bytes()).hexdigest() for f in ("index.npz", "index.json")}
        self.script = (f"set -Eeuo pipefail\n{names}\nTMP=$(mktemp -d)\nmissed=()\ngithub=1\nINDEX_TAG=index-20270102 INDEX_FORMAT=1 "
                       f"INDEX_HASH_VERSION=1 INDEX_SHA256={sha['index.npz']} INDEX_JSON_SHA256={sha['index.json']}\n{steps}\n")
        self.env = {"HOME": str(home), "STAND": str(self.stand), "PATH": f"{self.stand}:{os.environ['PATH']}"}
        self.runs = []

    def start(self):
        self.runs.append(subprocess.Popen(["bash", "-c", self.script], env=self.env, text=True, start_new_session=True,
                                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT))
        return self.runs[-1]

    def half_way(self):
        """Started, and stopped with `.index.new` half filled."""
        run = self.start()
        until(lambda: (self.stand / "half").exists())
        assert (self.root / ".index.new/index.npz").stat().st_size < (self.stand / "new/index.npz").stat().st_size
        return run

    def go(self):
        (self.stand / "go").touch()


def until(what, limit=20):
    end = time.monotonic() + limit
    while not what():
        assert time.monotonic() < end, "waited too long"
        time.sleep(0.02)


@pytest.fixture
def install(tmp_path):
    made = []
    yield lambda **kw: made.append(Install(tmp_path, **kw)) or made[-1]
    for run in (r for i in made for r in i.runs):
        with contextlib.suppress(ProcessLookupError):
            os.killpg(run.pid, signal.SIGKILL)                   # the stand-in download too, where the test left it waiting
        run.communicate()


def test_a_service_start_does_not_disturb_an_install_that_is_filling_the_new_folder(install):
    it = install()
    run = it.half_way()
    data = CardData(it.root)
    began = time.monotonic()
    assert data.load() is not None and data.printings == 3       # the pair in `index/`, while the install goes on
    Guide(it.root)
    assert time.monotonic() - began < 2 * card_data.LOCK_WAIT_S + 2                      # both waits, and reading the pair
    it.go()
    out = run.communicate(timeout=30)[0]
    assert run.returncode == 0, out
    assert data.load() is not None and data.printings == 4


@pytest.fixture
def short_wait(monkeypatch):
    monkeypatch.setattr(card_data, "LOCK_WAIT_S", 0.3)


def test_with_the_lock_held_and_no_index_the_service_starts_without_card_data(install, short_wait):
    it = install()
    shutil.rmtree(it.root / "index")
    it.half_way()
    data = CardData(it.root)
    assert data.load() is None and data.status() == {"loaded": False, "why": "none"}


def test_a_held_lock_leaves_every_dotted_name_alone_and_a_free_one_settles_them(tmp_path, short_wait):
    leftovers(tmp_path, "index", 0, 1, 1, 1)                     # between the two renames: `index/` is not there
    with card_data.locked(tmp_path) as held:
        before = tree(tmp_path)
        assert held and CardData(tmp_path).load() is None and tree(tmp_path) == before
    assert len(CardData(tmp_path).load().records) == 4


def test_an_install_killed_while_it_holds_the_lock_holds_up_nobody(install):
    """Only the script is killed: its download is still there, and must not have kept the lock."""
    it = install(lock_wait=1)
    run = it.half_way()
    os.kill(run.pid, signal.SIGKILL)
    run.wait()
    began = time.monotonic()
    data = CardData(it.root)
    assert data.load() is not None and data.printings == 3 and time.monotonic() - began < card_data.LOCK_WAIT_S / 2
    assert not (it.root / ".index.new").exists()                 # settled, so it had the lock
    it.go()
    run = it.start()
    assert run.wait(timeout=30) == 0 and data.load() is not None and data.printings == 4


def test_a_service_killed_while_it_holds_the_lock_holds_up_nobody(tmp_path, short_wait):
    put_pair(tmp_path / "index")
    code = "import card_data, pathlib, sys, time\nwith card_data.locked(pathlib.Path(sys.argv[1])) as h:\n print(h, flush=True); time.sleep(60)"
    holder = subprocess.Popen([sys.executable, "-c", code, str(tmp_path)], cwd=Path(card_data.__file__).parent, stdout=subprocess.PIPE, text=True)
    try:
        assert holder.stdout.readline() == "True\n"
        with card_data.locked(tmp_path) as held:
            assert not held
    finally:
        holder.kill()
        holder.communicate()
    with card_data.locked(tmp_path) as held:
        assert held


def test_the_install_waits_for_the_service_to_finish_reading(install):
    it = install()
    it.go()
    with card_data.locked(it.root) as held:
        assert held
        run = it.start()
        assert "waiting up to" in run.stdout.readline()
        assert not (it.root / ".index.new").exists() and not (it.stand / "half").exists()
    out = run.communicate(timeout=30)[0]
    assert run.returncode == 0 and "index: installed index-20270102" in out, out


def test_a_second_install_stops_with_a_line_and_touches_nothing(install):
    it = install(lock_wait=1)
    first = it.half_way()
    before = tree(it.root)
    second = it.start()
    out = second.communicate(timeout=30)[0]
    assert second.returncode == 1 and "install: FAIL: another program is still using the card data" in out
    assert tree(it.root) == before
    it.go()
    assert first.wait(timeout=30) == 0 and len(CardData(it.root).load().records) == 4


def test_a_folder_that_cannot_be_locked_does_not_stop_the_service(tmp_path):
    put_pair(tmp_path / "index")
    (tmp_path / card_data.LOCK).mkdir()                          # as good as a folder that cannot be written
    assert len(CardData(tmp_path).load().records) == 3


def test_both_programs_name_the_same_lock_as_the_contract():
    assert f'CARD_LOCK="$CC/{card_data.LOCK}"' in INSTALL.read_text()
    contract = (ROOT / "docs/interfaces/ICD-06-vision.md").read_text()
    assert f"`{card_data.LOCK}`" in contract and f"at most {card_data.LOCK_WAIT_S:.0f} s" in contract
    assert re.search(rf"(?m)^LOCK_WAIT={re.search(r'waits up to (\d+) s', contract)[1]} ", INSTALL.read_text())


# ---- the guide pages -------------------------------------------------------------------------------------------------

@pytest.fixture
def guide(tmp_path):
    pages = tmp_path / "guide"
    (pages / "pictures").mkdir(parents=True)
    (pages / "index.html").write_text("<title>Card Catalog guides</title>")
    (pages / "user-manual.html").write_text("manual")
    (pages / "pictures/a b.png").write_bytes(b"png")
    (pages / ".release").write_text("guide-20261213 abc")
    (tmp_path / "catalog.db").write_text("private")
    (tmp_path / "guide-other").mkdir()
    (tmp_path / "guide-other/x.html").write_text("private")
    (pages / "link.html").symlink_to(tmp_path / "catalog.db")
    return Guide(tmp_path)


def test_the_help_link_opens_the_first_page_and_every_page_and_picture(guide):
    assert guide.page() == guide.page("index.html")
    file, kind = guide.page("index.html")
    assert "Card Catalog guides" in file.read_text() and kind == "text/html"
    assert guide.page("user-manual.html")[0].read_text() == "manual"
    assert guide.page("pictures/a b.png")[1] == "image/png"


@pytest.mark.parametrize("path", ["nothing.html", "pictures", "../catalog.db", "pictures/../../catalog.db", "/etc/passwd",
                                  "../guide-other/x.html", ".release", "link.html", "a\0b", "x" * 5000, "..", "."])
def test_only_the_guides_own_pages_are_served(guide, path):
    with pytest.raises(GuideError) as err:
        guide.page(path)
    assert err.value.code == "not_found"


def test_without_pages_the_answer_says_they_are_not_installed_until_they_are(tmp_path):
    guide = Guide(tmp_path)
    for path in ("", "index.html", "user-manual.html"):
        with pytest.raises(GuideError, match="not installed") as err:
            guide.page(path)
        assert err.value.code == "guide_not_installed"
    (tmp_path / "guide").mkdir()
    (tmp_path / "guide/index.html").write_text("here")
    assert guide.page()[0].read_text() == "here"                                         # no restart needed


def test_a_guide_swap_that_was_cut_off_is_settled_at_start(tmp_path):
    (tmp_path / ".guide.old").mkdir()
    (tmp_path / ".guide.old/index.html").write_text("the earlier pages")
    assert Guide(tmp_path).page()[0].read_text() == "the earlier pages"
