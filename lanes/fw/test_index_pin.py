"""Tests for index_pin.py (T-0538): silent only when the pin is the newest published index. No network."""
import hashlib
import http.client
import json
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import index_pin as ip  # noqa: E402

PIN, NEW = "index-20990101", "index-20990205"
ENV = f"GUIDE_TAG=guide-20991231\nINDEX_TAG={PIN}\nINDEX_SHA256=a\nINDEX_JSON_SHA256=b\nINDEX_FORMAT=1\nINDEX_HASH_VERSION=1\n"
NPZ = b"the index"
SHA = hashlib.sha256(NPZ).hexdigest()


def rel(tag, draft=False):
    return {"tag_name": tag, "draft": draft}


def github(releases, npz=NPZ, **manifest):
    """GitHub's answers: the list of releases by page, and the newest index's two files."""
    m = {"format": 1, "hash_version": 1, "sha256": SHA, "audit": {"renumbered_sets": ["mb1", "ulst"]}, **manifest}

    def get(url):
        if url.startswith(ip.API):
            page = int(re.search(r"[?&]page=(\d+)", url)[1])
            return json.dumps(releases[(page - 1) * ip.PER_PAGE:page * ip.PER_PAGE]).encode()
        return {f"{ip.FILES}/{NEW}/index.npz": npz, f"{ip.FILES}/{NEW}/index.json": json.dumps(m).encode()}[url]
    return get


def down(url):
    raise ip.Unchecked(f"{url} could not be read: no network")


@pytest.fixture
def warn(tmp_path, capsys):
    (tmp_path / "v.env").write_text(ENV)

    def run(get, *args):
        rc = ip.main(["--versions", str(tmp_path / "v.env"), *args], get)
        return rc, capsys.readouterr().out
    return run


def test_a_newer_index_is_warned_of_with_both_tags(warn):
    get = github([rel(NEW), rel("guide-20991231"), rel(PIN)])
    rc, out = warn(get, "--warn")
    line = next(x for x in out.splitlines() if x.startswith("::warning "))
    assert rc == 0 and PIN in line and NEW in line and "behind" in line
    assert warn(get)[0] == 1


@pytest.mark.parametrize("others", [
    [],
    [rel("index-20981205")],                                         # an older index
    [rel("guide-20991231"), rel("firmware-20991231")],               # other releases, newer
    [rel(NEW, draft=True), rel("index-20990205-test")],              # not published; not an index's tag
])
def test_the_newest_pin_gives_no_warning(warn, others):
    rc, out = warn(github([*others, rel(PIN)]), "--warn")
    assert rc == 0 and "::warning" not in out and "newest" in out


def test_a_newer_index_on_a_later_page_is_found(warn):
    many = [rel(f"guide-{20990000 + i}") for i in range(ip.PER_PAGE)]
    assert ip.check(ENV, github([rel(PIN), *many, rel(NEW)]))["newest"] == NEW


@pytest.mark.parametrize("get, says", [
    (down, "no network"),
    (lambda url: b'{"message": "API rate limit exceeded"}', "does not read as one"),
    (lambda url: b"<html>", "does not read as one"),
    (github([]), "not among the published"),
    (github([rel(NEW)]), "not among the published"),
])
def test_a_list_that_cannot_be_read_is_never_the_newest(warn, get, says):
    rc, out = warn(get, "--warn")
    assert rc == 0 and says in out and "::warning " in out and "not checked" in out
    assert warn(get)[0] == 2


def test_an_empty_pin_is_not_checked():
    assert ip.check("INDEX_TAG=\n", down)["state"] == ip.UNCHECKED


@pytest.mark.parametrize("error", [OSError("refused"), http.client.IncompleteRead(b"refused")])
def test_no_network_is_said_by_the_real_download(monkeypatch, error):
    def refuse(req, timeout):
        raise error
    monkeypatch.setattr(ip.urllib.request, "urlopen", refuse)
    r = ip.check(ENV)
    assert r["state"] == ip.UNCHECKED and "could not be read" in r["why"]


def test_the_token_goes_to_the_api_only(monkeypatch):
    seen = {}

    def answer(req, timeout):
        seen[req.full_url] = req.get_header("Authorization")
        raise OSError("stop")
    monkeypatch.setenv("GH_TOKEN", "t")
    monkeypatch.setattr(ip.urllib.request, "urlopen", answer)
    for url in (ip.API, ip.FILES):
        with pytest.raises(ip.Unchecked):
            ip.download(url)
    assert seen == {ip.API: "Bearer t", ip.FILES: None}


def test_pins_prints_the_five_lines(warn):
    rc, out = warn(github([rel(NEW), rel(PIN)]), "--pins")
    got = ip.pins(out)
    assert rc == 0 and set(got) == set(ip.pins(ENV))
    assert (got["INDEX_TAG"], got["INDEX_SHA256"], got["INDEX_FORMAT"]) == (NEW, SHA, "1")


@pytest.mark.parametrize("change, says", [
    ({"npz": b"another"}, "names an index.npz"),
    ({"format": 2}, "format 2: this software reads 1"),
    ({"hash_version": 2}, "hash version 2: this software reads 1"),
    ({"audit": {"renumbered_sets": ["ulst", "zzz9"]}}, "RENUMBERED_SETS lacks zzz9"),
    ({"audit": {"result": "not re-run"}}, "does not say which renumbered sets"),
])
def test_pins_gives_nothing_to_copy_when_the_software_must_change_first(warn, change, says):
    rc, out = warn(github([rel(NEW), rel(PIN)], **change), "--pins")
    assert rc == 1 and says in out and not ip.pins(out)


def test_the_repository_s_own_files_read():
    """The pin, recog's list, and the README's row that names the pinned release: moved together."""
    assert {"mb1", "ulst"} <= ip.renumbered_sets(ip.RECOG.read_text())
    versions = ip.VERSIONS.read_text()
    tag = ip.pins(versions)["INDEX_TAG"]
    readme = (ip.ROOT / "release/firmware/README.md").read_text()
    assert set(ip.TAG.findall(readme)) == set(ip.TAG.findall(versions)) == {tag}
    assert "Moving the card data's pin" in readme
