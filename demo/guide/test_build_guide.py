"""Tests for the guide page build (T-0262): the real guides build; a planted broken link or missing picture fails it;
the archive is what release/firmware/install.sh step 7 accepts, and packs to the same bytes every time."""
import shutil
import struct
import subprocess
import sys
import tarfile
import zlib
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_guide as bg  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RELEASE = ROOT / "release"


@pytest.fixture
def release(tmp_path):
    """A copy of release/guide/ inside a stand-in release/ folder, with one other release file to link to."""
    rel = tmp_path / "release"
    shutil.copytree(RELEASE / "guide", rel / "guide")
    (rel / "bom").mkdir()
    (rel / "bom" / "bom.csv").write_text("id,name\nS-001,thing\n")
    (tmp_path / "outside.md").write_text("not in release\n")
    return rel


def run(rel, tmp_path, img=None):
    return bg.build(tmp_path / "site", img=img, src_dir=rel / "guide", release=rel)


def plant(rel, guide, after, text):
    p = rel / "guide" / guide
    s = p.read_text()
    assert after in s
    p.write_text(s.replace(after, after + text, 1))


def png(path, w=1200, h=900):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    raw = b"".join(b"\x00" + b"\xff" * (w * 3) for _ in range(h))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def test_the_real_guides_build(tmp_path):
    written = bg.build(tmp_path / "site")
    assert {"index.html", "assembly.html", "setup.html", "user-manual.html"} <= set(written)
    page = (tmp_path / "site" / "assembly.html").read_text()
    assert '<section class="step" id="step-1-1">' in page
    assert "Picture not drawn yet" in page                         # every picture is "not rendered yet" today
    assert "<!--" not in page                                      # the sources' comments are not shipped
    index = (tmp_path / "site" / "index.html").read_text()
    for name in ("assembly.html", "setup.html", "user-manual.html"):
        assert f'href="{name}"' in index


def test_step_references_become_links(release, tmp_path):
    plant(release, "ASSEMBLY.md", "This guide takes you", " (see step 1.2) ")
    run(release, tmp_path)
    assert '(see step <a href="#step-1-2">1.2</a>)' in (tmp_path / "site" / "assembly.html").read_text()


@pytest.mark.parametrize("link, why", [
    ("[parts](../bom/nothing.csv)", "does not exist"),
    ("[setup](SETUP.md#no-such-heading)", "not a heading or step"),
    ("[here](#nowhere)", "not a heading or step"),
    ("[out](../../outside.md)", "out of release/"),
    ("[shop](https://example.com/)", "leaves the site"),
])
def test_a_broken_link_fails_the_build(release, tmp_path, link, why):
    plant(release, "ASSEMBLY.md", "This guide takes you", f" {link} ")
    with pytest.raises(bg.BuildError, match=why):
        run(release, tmp_path)


def test_a_step_that_is_not_there_fails_the_build(release, tmp_path):
    plant(release, "SETUP.md", "This guide takes you", " as in step 99.1 ")
    with pytest.raises(bg.BuildError, match="step 99.1, which is not in this guide"):
        run(release, tmp_path)


def test_good_links_are_pointed_at_the_site(release, tmp_path):
    plant(release, "ASSEMBLY.md", "This guide takes you", " [parts](../bom/bom.csv) [setup](SETUP.md#before-you-start) ")
    written = run(release, tmp_path)
    page = (tmp_path / "site" / "assembly.html").read_text()
    assert 'href="files/bom/bom.csv"' in page and 'href="setup.html#before-you-start"' in page
    assert "files/bom/bom.csv" in written and (tmp_path / "site" / "files" / "bom" / "bom.csv").is_file()


def test_a_missing_picture_fails_the_build(release, tmp_path):
    p = release / "guide" / "ASSEMBLY.md"
    p.write_text(p.read_text().replace("`img/A-1.1.png`, not rendered yet", "`img/A-1.1.png`", 1))
    with pytest.raises(bg.BuildError, match="missing picture img/A-1.1.png"):
        run(release, tmp_path)


def test_a_rendered_picture_goes_under_its_step(release, tmp_path):
    img = tmp_path / "img"
    img.mkdir()
    png(img / "A-1.1.png")
    written = run(release, tmp_path, img=img)
    assert "img/A-1.1.png" in written
    page = (tmp_path / "site" / "assembly.html").read_text()
    head = page.index('id="step-1-1"')
    assert page.index('<img src="img/A-1.1.png"', head) < page.index("<ul>", head)


def test_a_picture_of_the_wrong_size_fails(release, tmp_path):
    img = tmp_path / "img"
    img.mkdir()
    png(img / "A-1.1.png", 600, 450)
    with pytest.raises(bg.BuildError, match="600 x 450 px"):
        run(release, tmp_path, img=img)


@pytest.mark.parametrize("text, why", [
    ("<b>bold</b>", "raw HTML"),
    ("![a](img/A-1.1.png)", "an image in the Markdown"),
])
def test_html_and_images_in_the_markdown_fail(release, tmp_path, text, why):
    plant(release, "USER_MANUAL.md", "\n\n", text + "\n\n")
    with pytest.raises(bg.BuildError, match=why):
        run(release, tmp_path)


def test_the_archive_is_flat_plain_and_reproducible(tmp_path):
    site = tmp_path / "site"
    bg.build(site, commit="0123456789abcdef", tag="guide-20261213")
    a, b = tmp_path / "a.tar.gz", tmp_path / "b.tar.gz"
    assert bg.pack(site, a) == bg.pack(site, b)
    assert a.read_bytes() == b.read_bytes()
    with tarfile.open(a) as t:
        names = t.getnames()
        assert all(m.isfile() or m.isdir() for m in t.getmembers())
        assert all(m.uid == 0 and m.mtime == 0 for m in t.getmembers())
    assert "index.html" in names
    assert not any(n.startswith(("/", "./")) or ".." in n.split("/") for n in names)


def test_install_sh_accepts_the_archive(tmp_path):
    """The two refusal checks of release/firmware/install.sh step 7, run as that script runs them."""
    site = tmp_path / "site"
    bg.build(site)
    arc = tmp_path / "guide-pages.tar.gz"
    bg.pack(site, arc)
    script = f"""set -euo pipefail
    tar -tzvf {arc} > {tmp_path}/types
    tar -tzf {arc} > {tmp_path}/names
    if awk '{{print substr($1,1,1)}}' {tmp_path}/types | grep -v '^[-d]$' > /dev/null; then echo other; exit 1; fi
    if grep -E '(^/|(^|/)\\.\\.(/|$))' {tmp_path}/names > /dev/null; then echo outside; exit 1; fi
    mkdir {tmp_path}/x && tar -xzf {arc} -C {tmp_path}/x --no-same-owner --no-same-permissions
    test -f {tmp_path}/x/index.html"""
    r = subprocess.run(["bash", "-c", script], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_the_command_line_fails_with_the_reasons(release, tmp_path, capsys):
    plant(release, "ASSEMBLY.md", "This guide takes you", " [x](nope.md) ")
    code = bg.main(["build", "--out", str(tmp_path / "s"), "--src", str(release / "guide"), "--release", str(release)])
    assert code == 1 and "nope.md" in capsys.readouterr().err
