#!/usr/bin/env python3
"""Build the guide pages from release/guide/*.md and pack them as the archive the Pi installs (T-0262).

The Markdown files are the source; the reader opens one web page per guide (lanes/docs/RECORD.md decision 4,
release/guide/STYLE.md "How the guides reach the reader"). This script makes those pages and fails, naming the line,
on anything that would leave the reader with a dead end:

* a link that leads nowhere: a missing file, a missing anchor, a step number that is not in the guide (or a step or
  chapter number beside another guide's name that is not in that one, T-0590), a link out of
  `release/` (the cold read sees only that folder) or off the site (the Pi's copy is read with no internet);
* a missing picture: a step whose **Picture** field names a file, without `, not rendered yet`, that is not in the
  picture folder; or a picture that is not a 1200 x 900 PNG of at most 250 KB (STYLE.md "Picture size", "weight");
* raw HTML or an image in the Markdown (STYLE.md: plain Markdown plus pipe tables; pictures go in the field).

    python3 demo/guide/build_guide.py build --out site [--img DIR] [--commit SHA] [--tag guide-YYYYMMDD]
    python3 demo/guide/build_guide.py pack --site site --out guide-pages.tar.gz     # prints the SHA256

The site is flat: `index.html`, `assembly.html`, `setup.html`, `user-manual.html` at the top, rendered pictures in
`img/`, and any other `release/` file a guide links to under `files/` at its path inside `release/`. The archive holds
exactly those files and their folders, with no leading `./`, no links, owner 0 and a fixed time, so the same site
always packs to the same bytes (release/firmware/install.sh step 7 accepts only plain files and folders, and needs
`index.html` at the top). Only Python-Markdown (with its bundled `tables` extension) is needed.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import html
import io
import re
import shutil
import struct
import sys
import tarfile
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lanes" / "docs"))

import check_guides  # noqa: E402  (which numbers are another guide's, and what they lead to: one reader for both)

RELEASE = ROOT / "release"
SRC = RELEASE / "guide"
TEMPLATE = Path(__file__).resolve().parent / "page.html"

# (source, page, letter): the three guides of STYLE.md "The three guides", in the order the reader meets them.
GUIDES = [("ASSEMBLY.md", "assembly.html", "A"), ("SETUP.md", "setup.html", "S"),
          ("USER_MANUAL.md", "user-manual.html", "U")]

PICTURE_W, PICTURE_H, PICTURE_MAX = 1200, 900, 250 * 1024    # STYLE.md "Picture size" and "Picture weight"

# The step heading, field and picture forms are lanes/docs/check_guides.py's (STEP, FIELD, PICTURE, STEP_REF).
STEP = re.compile(r"^### Step (\d+)\.(\d+)([a-z]?) · (.+)$")
PICTURE_FIELD = re.compile(r"^- \*\*Picture:\*\* ?(.*)$")
PICTURE = re.compile(r"^required \((.+)\) — `img/([ASU])-(\d+\.\d+[a-z]?)\.png`(, not rendered yet)?$")
NUM = r"\d+\.\d+[a-z]?"
STEP_REF = re.compile(rf"\b([Ss]teps?) ({NUM}(?:(?:,? (?:and|or|to) |, ?| ?[-–] ?){NUM})*)")
COMMENT = re.compile(r"<!--.*?-->", re.S)
RAW_HTML = re.compile(r"</?[A-Za-z][A-Za-z0-9-]*(?:\s[^<>]*)?/?>")
CODE_SPAN = re.compile(r"`[^`\n]*`")
MARK = re.compile("\ue000(\\d+)\ue001")       # stands for one number of another guide while the Markdown is rendered
CHAPTER = re.compile(r"(\d+)\. ")
HEADING = re.compile(r"<h([1-6])>(.*?)</h\1>", re.S)
TAG_OR_TEXT = re.compile(r"(<[^>]+>)")
HREF = re.compile(r'<a href="([^"]*)"')
IMG = re.compile(r"<img\b")


class BuildError(Exception):
    """Every problem found, one per line, so a single run lists them all."""


def step_anchor(num: str) -> str:
    return "step-" + num.replace(".", "-")


def slug(text: str, seen: dict) -> str:
    """GitHub's heading anchor (lower case, punctuation dropped, spaces to hyphens), so a link that works on GitHub
    works on the page."""
    s = re.sub(r"[^\w\- ]", "", html.unescape(re.sub(r"<[^>]+>", "", text)).strip().lower()).replace(" ", "-")
    n = seen.get(s, 0)
    seen[s] = n + 1
    return s if n == 0 else f"{s}-{n}"


def png_size(path: Path):
    head = path.read_bytes()[:24]
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


class Guide:
    def __init__(self, src: str, page: str, letter: str, text: str):
        self.src, self.page, self.letter = src, page, letter
        self.text = text
        self.lines = text.splitlines()
        self.title = next((l[2:].strip() for l in self.lines if l.startswith("# ")), src)
        self.status = next((l.strip() for l in self.lines if l.startswith("Status:")), "")
        self.steps = {}         # "6.2" -> source line
        self.pictures = {}      # "6.2" -> (reason, file name, marked not rendered yet, source line)
        self.anchors = set()
        self.chapters = {}      # "7" -> its heading's anchor
        self.body = ""
        self.marks = []         # (source, number) of another guide, by mark


def read_guide(src: str, page: str, letter: str, errors: list, src_dir: Path) -> Guide:
    g = Guide(src, page, letter, (src_dir / src).read_text(encoding="utf-8"))
    current = None
    in_comment = False
    for i, line in enumerate(g.lines, 1):
        where = f"{src}:{i}"
        m = STEP.match(line)
        if m:
            current = f"{m.group(1)}.{m.group(2)}{m.group(3)}"
            g.steps[current] = i
        elif line.startswith("#"):
            current = None
        # raw HTML (comments are the sources' notes and are dropped; everything else is an error)
        visible = line
        if in_comment:
            if "-->" not in visible:
                continue
            visible, in_comment = visible.split("-->", 1)[1], False
        visible = COMMENT.sub("", visible)
        if "<!--" in visible:
            visible, in_comment = visible.split("<!--", 1)[0], True
        bare = CODE_SPAN.sub("", visible)
        if RAW_HTML.search(bare):
            errors.append(f"{where}: raw HTML {RAW_HTML.search(bare).group(0)!r}: guides are plain Markdown (STYLE.md)")
        if re.search(r"!\[[^\]]*\]\(", bare):
            errors.append(f"{where}: an image in the Markdown: a picture is named in the step's **Picture** field")
        p = PICTURE_FIELD.match(line)
        if p and current:
            value = p.group(1).strip()
            pm = PICTURE.match(value)
            if pm:
                g.pictures[current] = (pm.group(1), f"{pm.group(2)}-{pm.group(3)}.png", bool(pm.group(4)), i)
            elif value != "none needed":
                errors.append(f"{where}: a **Picture** field reads 'none needed' or "
                              "'required (<reason>) — `img/A-6.1.png`[, not rendered yet]'")
    return g


def link_steps(fragment: str, g: Guide, errors: list, line_hint: str) -> str:
    """Turn every 'step 6.2' in running text into a link to that step; a number that is not a step is an error."""
    def one(m):
        def num(n):
            ref = n.group(0)
            if ref not in g.steps:
                errors.append(f"{g.src}: {line_hint}mentions step {ref}, which is not in this guide")
                return ref
            return f'<a href="#{step_anchor(ref)}">{ref}</a>'
        return m.group(1) + " " + re.sub(NUM, num, m.group(2))
    return STEP_REF.sub(one, fragment)


def mark_cross_refs(g: Guide, text: str, guides: dict, errors: list):
    """Put a mark in place of every step or chapter number TEXT gives of another guide ("step 3.5 of the setup guide"), so
    link_steps() does not take it for this guide's own. Returns the text and [(guide, number)], which the marks count."""
    out, pos, marks = [], 0, []
    for src, nums, start, end in check_guides.cross_refs(g.src, text):
        for n in nums:          # a range's middle numbers too
            if not check_guides.headings(guides[src].text, n):
                errors.append(f"{g.src}: mentions {'step' if '.' in n else 'chapter'} {n} of {src}, which is not in that guide")

        def one(m):
            marks.append((src, m.group(0)))
            return f"\ue000{len(marks) - 1}\ue001"
        out += [text[pos:start], re.sub(rf"{NUM}|\d+", one, text[start:end])]
        pos = end
    return "".join(out) + text[pos:], marks


def link_cross_refs(g: Guide, guides: dict) -> None:
    """Turn the marks left in the page into links to the other guides' pages, once every page's anchors are known."""
    def one(m):
        src, n = g.marks[int(m.group(1))]
        to = guides[src]
        anchor = step_anchor(n) if "." in n else to.chapters.get(n)
        # no such place: mark_cross_refs() has said so, and the build stops
        return f'<a href="{to.page}#{anchor}">{n}</a>' if anchor in to.anchors else n
    g.body = MARK.sub(one, g.body)


def render(g: Guide, guides: dict, errors: list) -> None:
    text, g.marks = mark_cross_refs(g, COMMENT.sub("", g.text), guides, errors)
    body = markdown.markdown(text, extensions=["tables"], output_format="html")
    if IMG.search(body):
        errors.append(f"{g.src}: the page has an image the Markdown put there; pictures come from the Picture field")
    # Step references, outside code, headings and links.
    parts = TAG_OR_TEXT.split(body)
    skip = 0
    for k, part in enumerate(parts):
        if part.startswith("<"):
            t = re.match(r"<(/?)(\w+)", part)
            if t and t.group(2) in ("code", "pre", "a", "h1", "h2", "h3", "h4", "h5", "h6"):
                skip += -1 if t.group(1) else 1
        elif skip == 0 and part:
            parts[k] = link_steps(part, g, errors, "")
        elif part:              # code, a heading or a link: the number as it was written
            parts[k] = MARK.sub(lambda m: g.marks[int(m.group(1))][1], part)
    body = "".join(parts)
    # Headings: ids, step sections, pictures under the step heading.
    seen, out, pos, open_step = {}, [], 0, False
    for m in HEADING.finditer(body):
        level, inner = int(m.group(1)), m.group(2)
        out.append(body[pos:m.start()])
        if open_step and level <= 3:
            out.append("</section>\n")
            open_step = False
        hid = slug(inner, seen)
        g.anchors.add(hid)
        text = html.unescape(re.sub(r"<[^>]+>", "", inner))
        sm = STEP.match("### " + text) if level == 3 else None
        if sm:
            num = f"{sm.group(1)}.{sm.group(2)}{sm.group(3)}"
            g.anchors.add(step_anchor(num))
            out.append(f'<section class="step" id="{step_anchor(num)}">\n<h3 id="{hid}">{inner}</h3>\n')
            out.append(figure(g, num))
            open_step = True
        elif level == 2:
            if CHAPTER.match(text):
                g.chapters[CHAPTER.match(text).group(1)] = hid
            out.append(f'<h2 id="{hid}">{inner}</h2>')
        elif level == 1:
            out.append(f"<h1>{inner}</h1>")
        else:
            out.append(f'<h{level} id="{hid}">{inner}</h{level}>')
        pos = m.end()
    out.append(body[pos:])
    if open_step:
        out.append("</section>\n")
    body = "".join(out)
    # Tables scroll sideways on a phone rather than pushing the page wider; a command gets a copy button.
    body = body.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")
    body = body.replace("<pre>", '<pre class="cmd">')
    g.body = body


IMG_DIR: Path | None = None
USED_PICTURES: dict = {}


def figure(g: Guide, num: str) -> str:
    if num not in g.pictures:
        return ""
    reason, name, not_yet, line = g.pictures[num]
    path = IMG_DIR / name if IMG_DIR else None
    if path is not None and path.is_file():
        USED_PICTURES[name] = (path, f"{g.src}:{line}")
        return (f'<figure><img src="img/{html.escape(name)}" alt="{html.escape(reason)}" width="{PICTURE_W // 2}" '
                f'height="{PICTURE_H // 2}"></figure>\n')
    if not_yet:
        return f'<p class="no-picture">Picture not drawn yet: {html.escape(reason)}.</p>\n'
    USED_PICTURES[name] = (None, f"{g.src}:{line}")
    return ""


def check_pictures(errors: list) -> None:
    for name, (path, where) in sorted(USED_PICTURES.items()):
        if path is None:
            errors.append(f"{where}: missing picture img/{name} (add ', not rendered yet' until it is rendered)")
            continue
        size = png_size(path)
        if size is None:
            errors.append(f"{where}: img/{name} is not a PNG")
        elif size != (PICTURE_W, PICTURE_H):
            errors.append(f"{where}: img/{name} is {size[0]} x {size[1]} px, not {PICTURE_W} x {PICTURE_H} (STYLE.md)")
        if path.stat().st_size > PICTURE_MAX:
            errors.append(f"{where}: img/{name} is {path.stat().st_size:,} bytes, over {PICTURE_MAX:,} (STYLE.md)")


def resolve_links(guides: list, src_dir: Path, release: Path, errors: list) -> dict:
    """Check every link and point it at the built site. Returns {site path: source file} for linked release files."""
    by_src = {g.src: g for g in guides}
    files = {}
    for g in guides:
        def fix(m):
            href = html.unescape(m.group(1))
            bad = lambda why: errors.append(f"{g.src}: link {href!r} {why}") or m.group(0)  # noqa: E731
            if re.match(r"^[a-z][a-z0-9+.-]*:", href, re.I) or href.startswith("//"):
                return bad("leaves the site: a guide links only to files inside release/ (STYLE.md \"Links\")")
            path, _, frag = href.partition("#")
            if not path:
                target = g
            else:
                full = (src_dir / path).resolve()
                if release.resolve() not in full.parents:
                    return bad("leads out of release/, which is all the cold reader has")
                if full.parent == src_dir.resolve() and full.name in by_src:
                    target = by_src[full.name]
                elif not full.is_file():
                    return bad("leads to a file that does not exist")
                else:
                    if frag:
                        return bad("names an anchor in a file that is not a guide")
                    rel = full.relative_to(release.resolve()).as_posix()
                    files["files/" + rel] = full
                    return f'<a href="{html.escape("files/" + rel)}"'
            if frag and frag not in target.anchors:
                return bad(f"names #{frag}, which is not a heading or step of {target.src}")
            new = (target.page if target is not g else "") + (f"#{frag}" if frag else "")
            return f'<a href="{html.escape(new or target.page)}"'
        g.body = HREF.sub(fix, g.body)
    return files


def page(template: str, title: str, body: str, nav: str, foot: str) -> str:
    return (template.replace("{{title}}", html.escape(title)).replace("{{nav}}", nav)
            .replace("{{body}}", body).replace("{{foot}}", foot))


def build(out: Path, img: Path | None = None, commit: str = "", tag: str = "", src_dir: Path = SRC,
          release: Path = RELEASE) -> list:
    """Build the site into OUT (emptied first). Returns the list of files written; raises BuildError."""
    global IMG_DIR
    IMG_DIR = img
    USED_PICTURES.clear()
    errors: list = []
    guides = [read_guide(s, p, l, errors, src_dir) for s, p, l in GUIDES]
    by_src = {g.src: g for g in guides}
    for g in guides:
        render(g, by_src, errors)
    files = resolve_links(guides, src_dir, release, errors)
    for g in guides:            # after resolve_links(), which reads links as the Markdown writes them
        link_cross_refs(g, by_src)
    check_pictures(errors)
    if errors:
        raise BuildError("\n".join(errors))
    template = TEMPLATE.read_text(encoding="utf-8")
    nav = '<a href="index.html">Guides</a>' + "".join(
        f' · <a href="{g.page}">{html.escape(g.title)}</a>' for g in guides)
    bits = [b for b in (tag and f"Release {html.escape(tag)}", commit and f"built from commit {html.escape(commit[:12])}") if b]
    foot = ("; ".join(bits) + ". " if bits else "") + "Made from the Markdown in release/guide/; a mistake is fixed there."
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    written = []
    for g in guides:
        contents = "".join(f'<li><a href="#{hid}">{h}</a></li>'
                           for hid, h in re.findall(r'<h2 id="([^"]*)">(.*?)</h2>', g.body))
        body = g.body.replace("</h1>", f'</h1>\n<nav class="toc"><ol>{contents}</ol></nav>', 1) if contents else g.body
        (out / g.page).write_text(page(template, g.title, body, nav, foot), encoding="utf-8")
        written.append(g.page)
    items = "".join(f'<li><a href="{g.page}"><strong>{html.escape(g.title)}</strong></a>'
                    f'<p>{html.escape(g.status)}</p></li>' for g in guides)
    index = ("<h1>Card Catalog guides</h1>\n<p>Three guides, in the order you need them: build the machine, set it "
             "up, use it. Each page prints from the browser.</p>\n" f'<ol class="guides">{items}</ol>')
    (out / "index.html").write_text(page(template, "Card Catalog guides", index, nav, foot), encoding="utf-8")
    written.append("index.html")
    for name, (path, _) in sorted(USED_PICTURES.items()):
        (out / "img").mkdir(exist_ok=True)
        shutil.copyfile(path, out / "img" / name)
        written.append(f"img/{name}")
    for rel, full in sorted(files.items()):
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(full, out / rel)
        written.append(rel)
    return sorted(written)


def pack(site: Path, out: Path, mtime: int = 0) -> str:
    """Pack SITE into a reproducible .tar.gz and return its SHA256."""
    entries = sorted(p for p in site.rglob("*"))
    for p in entries:
        if p.is_symlink() or not (p.is_file() or p.is_dir()):
            raise BuildError(f"{p}: only plain files and folders go into the archive")
    if not (site / "index.html").is_file():
        raise BuildError("the site has no index.html at its top")
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for p in entries:
            info = tarfile.TarInfo(p.relative_to(site).as_posix())
            info.mtime, info.uid, info.gid, info.uname, info.gname = mtime, 0, 0, "", ""
            if p.is_dir():
                info.type, info.mode = tarfile.DIRTYPE, 0o755
                tar.addfile(info)
            else:
                data = p.read_bytes()
                info.size, info.mode = len(data), 0o644
                tar.addfile(info, io.BytesIO(data))
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0, compresslevel=9) as z:
        z.write(raw.getvalue())
    out.write_bytes(buf.getvalue())
    return hashlib.sha256(buf.getvalue()).hexdigest()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--out", type=Path, required=True)
    b.add_argument("--img", type=Path, help="folder of rendered pictures (A-6.1.png ...); none rendered yet")
    b.add_argument("--commit", default="")
    b.add_argument("--tag", default="")
    b.add_argument("--src", type=Path, default=SRC, help=argparse.SUPPRESS)
    b.add_argument("--release", type=Path, default=RELEASE, help=argparse.SUPPRESS)
    k = sub.add_parser("pack")
    k.add_argument("--site", type=Path, required=True)
    k.add_argument("--out", type=Path, required=True)
    k.add_argument("--mtime", type=int, default=0)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "build":
            written = build(a.out, a.img, a.commit, a.tag, a.src, a.release)
            print(f"built {len(written)} files into {a.out}: " + ", ".join(written))
        else:
            print(pack(a.site, a.out, a.mtime))
    except BuildError as e:
        print(f"guide pages: FAIL\n{e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
