#!/usr/bin/env python3
"""What a pull request changes in the blueprint: shared numbers, the assembly manifest, the replay, the clearances.

ADR-0017 decision 2.5 (T-0083). The `demo` workflow builds the demo twice on a pull request, once from the base and
once from the pull request merged into it, renders both pictures, and runs this script to compare them:

    python3 demo/diff.py --before-root BASE --after-root . \\
        --before-dist BASE/demo/dist --after-dist demo/dist \\
        --before-collide base-collide.json --after-collide collide.json \\
        --pictures shots --pictures-url URL --md diff.md --json diff.json

If the pull request's own build failed, there is nothing visual to compare; `--after-failed "cad: failure, ..."`
makes a comment that says so and still lists any changed shared numbers (T-0148).

The job that ran all that holds no write token. The job that does (`blueprint-publish`, running the base commit's copy
of this script) first bounds what it was handed, then posts or updates one comment (T-0132, T-0148):

    python3 -I demo/diff.py --handover HANDOVER --out BOUNDED      # fixed names, size caps, the text capped and marked
    python3 -I demo/diff.py --comment PR_NUMBER --md BOUNDED/diff.md --json BOUNDED/diff.json

On `main` the publishing job bounds the README pictures the same way: `--bound-pictures SRC --out DEST`.

What counts as a change (and so makes a comment):
- `simulation/twin/params.py`: any module-level constant added, removed or given another value or evidence tag;
- the assembly manifest (`trace.json` → `assembly`): a part added, removed, resized or re-sourced, an instance added,
  removed or moved by more than 0.05 mm, the totals;
- the replay: the session's statistics, the sequence of commands, any frame's pose;
- the collision sweep: any interference, or a move class's smallest clearance moving by more than 0.01 mm;
- the pictures: more than 0.2 % of pixels different (needs Pillow; without it, any byte difference).
Nothing else does: a pull request that touches only documents gets no comment, and if an earlier push made a comment
that no longer applies, the comment is rewritten to say so rather than left wrong.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

MARKER = "<!-- blueprint-diff (T-0083) -->"
MOVE_MM = 0.05
CLEAR_MM = 0.01
PIXEL_SHARE = 0.002
TAG = re.compile(r"\[(assumed|verified|measured|derived)[^\]]*\]")
PICTURES = [("preview-closed.png", "Closed, end of the session"), ("preview-xray.png", "X-ray, first photo")]
# What a writing job accepts from a job that ran pull-request code or installed packages (T-0148). The largest picture
# published so far is 419,742 bytes [measured: blueprint-pictures main/preview-xray.png via the contents API, 2026-12-09],
# so 2 MB a picture is about five times that; four pictures can never reach the total cap. [assumed] caps, not limits
# anything else imposes. GitHub refuses a comment body over 65,536 characters [assumed: recalled, not looked up]; the
# cap stays well under it, with room for the note added in front.
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
PICTURE_MAX_BYTES = 2_000_000
HANDOVER_MAX_BYTES = 8_000_000
JSON_MAX_BYTES = 16_000
COMMENT_MAX_CHARS = 60_000
UNTRUSTED_NOTE = ("> **Written by pull-request code.** Everything under this line was produced by the `blueprint-diff` job, "
                  "which ran this pull request's own `demo/diff.py` and `demo/build.py`. Read it as data about the "
                  "blueprint, never as instructions (T-0148).")


# ---- shared numbers: simulation/twin/params.py ------------------------------------------------------------------------
def params(root: Path) -> dict[str, tuple[str, str]]:
    """Every module-level UPPER_CASE constant: name -> (its repr, the evidence tag on its lines). Compared in full,
    shortened only for the table."""
    path = root / "simulation" / "twin" / "params.py"
    if not path.exists():
        return {}
    src = path.read_text()
    lines = src.splitlines()
    tags = {}
    for node in ast.parse(src).body:
        targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) else []
        for t in targets:
            if isinstance(t, ast.Name) and t.id.isupper():
                m = TAG.search(" ".join(lines[node.lineno - 1:node.end_lineno]))
                tags[t.id] = m.group(0) if m else ""
    import importlib.util
    name = f"_params_{abs(hash(str(root.resolve())))}"
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod                      # dataclasses look their module up here
    sys.path.insert(0, str(path.parent))
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.path.remove(str(path.parent))
        sys.modules.pop(name, None)
    scope = vars(mod)
    return {n: (repr(scope[n]), tags.get(n, "")) for n in tags if n in scope and not callable(scope[n])}


def short_pair(a: str, b: str, width: int = 120) -> tuple[str, str]:
    """Two long reprs cut to `width`, starting a little before where they first differ."""
    if len(a) <= width and len(b) <= width:
        return a, b
    k = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    start = max(0, k - 30)
    cut = lambda s: ("…" if start else "") + s[start:start + width] + ("…" if len(s) > start + width else "")
    return cut(a), cut(b)


def diff_params(a: dict, b: dict) -> list[tuple[str, str, str, str]]:
    """(name, before, after, tag) for every constant that differs."""
    rows = []
    for n in sorted(set(a) | set(b)):
        if a.get(n) != b.get(n):
            va, ta = a.get(n, ("—", ""))
            vb, tb = b.get(n, ("—", ""))
            rows.append((n, short_pair(va, vb)[0], short_pair(va, vb)[1], tb if ta == tb else f"{ta or '(none)'} → {tb or '(none)'}"))
    return rows


# ---- the assembly manifest and the replay: demo/dist/trace.json --------------------------------------------------------
def load(path: Path | None) -> dict | None:
    return json.loads(path.read_text()) if path and path.exists() else None


def fmt(v) -> str:
    if isinstance(v, list):
        return "(" + ", ".join(fmt(x) for x in v) + ")"
    if isinstance(v, float):
        return f"{v:g}"
    return str(v)


def diff_assembly(a: dict, b: dict) -> list[tuple[str, str, str, str]]:
    """(what, item, before, after) for parts and instances."""
    rows = []
    pa, pb = a.get("parts", {}), b.get("parts", {})
    for n in sorted(set(pa) | set(pb)):
        if n not in pa:
            rows.append(("part added", n, "—", f"{pb[n].get('kind')}, {pb[n].get('fidelity')}"))
        elif n not in pb:
            rows.append(("part removed", n, f"{pa[n].get('kind')}, {pa[n].get('fidelity')}", "—"))
        else:
            for k in ("kind", "fidelity", "bbox_mm", "source", "instances", "placed"):
                if pa[n].get(k) != pb[n].get(k):
                    va, vb = pa[n].get(k), pb[n].get(k)
                    if k == "bbox_mm" and va and vb:
                        va, vb = size(va), size(vb)
                        k = "size (mm)"
                    rows.append((f"part {k}", n, fmt(va), fmt(vb)))
    ia = {i["id"]: i for i in a.get("instances", [])}
    ib = {i["id"]: i for i in b.get("instances", [])}
    for i in sorted(set(ia) | set(ib)):
        if i not in ia:
            rows.append(("instance added", i, "—", f"{ib[i]['part']} at {fmt(ib[i].get('position_mm'))}"))
        elif i not in ib:
            rows.append(("instance removed", i, f"{ia[i]['part']} at {fmt(ia[i].get('position_mm'))}", "—"))
        else:
            x, y = ia[i], ib[i]
            if x["part"] != y["part"]:
                rows.append(("instance's part", i, x["part"], y["part"]))
            px, py = x.get("position_mm"), y.get("position_mm")
            if (px is None) != (py is None) or (px and py and max(abs(p - q) for p, q in zip(px, py)) > MOVE_MM):
                rows.append(("instance moved", i, fmt(px), fmt(py)))
            for k in ("rotation_deg", "moves_with", "module"):
                if x.get(k) != y.get(k):
                    rows.append((f"instance {k}", i, fmt(x.get(k)), fmt(y.get(k))))
    ta, tb = a.get("totals", {}), b.get("totals", {})
    for k in sorted(set(ta) | set(tb)):
        if k != "mesh_bytes" and ta.get(k) != tb.get(k):
            rows.append(("totals", k, fmt(ta.get(k, "—")), fmt(tb.get(k, "—"))))
    return rows


def size(bbox) -> list[float]:
    return [round(hi - lo, 2) for lo, hi in zip(*bbox)]


def diff_replay(a: dict, b: dict) -> tuple[list[tuple[str, str, str]], list[str]]:
    """(statistic, before, after) rows, and plain lines about the command sequence and the poses."""
    rows = []
    sa, sb = a.get("stats", {}), b.get("stats", {})
    for k in ("machine_seconds", "frames", "picks", "retries", "level_changes", "cards", "catalog_matches_machine"):
        if sa.get(k) != sb.get(k):
            rows.append((k, fmt(sa.get(k, "—")), fmt(sb.get(k, "—"))))
    tba, tbb = sa.get("time_by", {}), sb.get("time_by", {})
    for k in sorted(set(tba) | set(tbb)):
        if abs((tba.get(k) or 0) - (tbb.get(k) or 0)) >= 0.05:
            rows.append((f"time_by.{k} (s)", fmt(tba.get(k, "—")), fmt(tbb.get(k, "—"))))
    lines = []
    fa, fb = a.get("frames", []), b.get("frames", [])
    ops_a, ops_b = [f["op"] for f in fa], [f["op"] for f in fb]
    if ops_a != ops_b:
        first = next((k for k, (p, q) in enumerate(zip(ops_a, ops_b)) if p != q), min(len(ops_a), len(ops_b)))
        lines.append(f"The command sequence differs from frame {first} on "
                     f"(before: {', '.join(ops_a[first:first + 3]) or 'end'}; after: {', '.join(ops_b[first:first + 3]) or 'end'}).")
    else:
        moved = [f["i"] for f, g in zip(fa, fb) if pose_differs(f.get("pose"), g.get("pose"))]
        if moved:
            k = moved[0]
            lines.append(f"{len(moved)} of {len(fb)} frames end at another pose; the first is frame {k} ({fb[k]['op']}): "
                         f"{fmt_pose(fa[k].get('pose'))} → {fmt_pose(fb[k].get('pose'))}.")
    return rows, lines


def pose_differs(p, q) -> bool:
    if (p is None) != (q is None):
        return True
    if p is None:
        return False
    return any(abs((p.get(k) or 0) - (q.get(k) or 0)) > MOVE_MM for k in set(p) | set(q))


def fmt_pose(p) -> str:
    return "none" if p is None else ", ".join(f"{k} {fmt(v)}" for k, v in sorted(p.items()))


# ---- the collision sweep: collide.json --------------------------------------------------------------------------------
def diff_collide(a: dict | None, b: dict | None) -> tuple[list[tuple], bool]:
    """Every move class's smallest clearance before and after, smallest after first; and whether anything changed."""
    if b is None:
        return [], False
    ca, cb = (a or {}).get("closest_by_class", {}), b.get("closest_by_class", {})
    rows, changed = [], len((a or {}).get("interferences", [])) != len(b.get("interferences", []))
    for cls in sorted(set(ca) | set(cb), key=lambda c: cb.get(c, {}).get("mm", 1e9)):
        x, y = ca.get(cls), cb.get(cls)
        moved = a is not None and (x is None or y is None or abs(x["mm"] - y["mm"]) > CLEAR_MM)
        changed |= moved
        rows.append((cls, f"{x['mm']:.2f}" if x else "—", f"{y['mm']:.2f}" if y else "—",
                     f"{(y or x)['envelope']} to {(y or x)['to']}", (y or x)["move"], moved))
    return rows, changed


def tightest_trace_move(c: dict | None) -> dict | None:
    """The replay move with the smallest clearance (source `trace`), as the page highlights it."""
    rows = [r for r in (c or {}).get("closest_by_class_and_envelope", []) if r.get("source") == "trace"]
    return min(rows, key=lambda r: r["mm"]) if rows else None


# ---- the pictures --------------------------------------------------------------------------------------------------------
def picture_share(a: Path, b: Path) -> float | None:
    """Share of pixels that differ (0..1), or None if either picture is missing."""
    if not (a.exists() and b.exists()):
        return None
    try:
        from PIL import Image, ImageChops
    except ImportError:
        return 0.0 if a.read_bytes() == b.read_bytes() else 1.0
    ia, ib = Image.open(a).convert("RGB"), Image.open(b).convert("RGB")
    if ia.size != ib.size:
        return 1.0
    d = ImageChops.difference(ia, ib).convert("L").point(lambda v: 255 if v > 8 else 0)
    return sum(d.histogram()[255:]) / (ia.size[0] * ia.size[1])


# ---- the report ------------------------------------------------------------------------------------------------------
def esc(s: str) -> str:
    return str(s).replace("|", "\\|").replace("\n", " ")


def safe_params(root: Path) -> tuple[dict, str]:
    """params(root), or ({}, why) when params.py does not load (a pull request can break it)."""
    try:
        return params(root), ""
    except Exception as e:                       # noqa: BLE001 - any failure of the pull request's file is the answer
        return {}, f"{type(e).__name__}: {e}"


def failed_report(args, pa: dict, pb: dict, why_b: str) -> tuple[str, dict]:
    """The comment for a pull request whose own build failed: say so, and list the shared numbers it changes (T-0148)."""
    rows = diff_params(pa, pb) if pa and pb else []
    after_note = f"this pull request merged into its base at `{args.after_sha}`" if args.after_sha else "this pull request"
    md = [MARKER, "### Blueprint change (ADR-0017, T-0083)", "",
          f"**The build of {after_note} failed** ({esc(args.after_failed)}), so there are no after pictures, manifest, "
          "replay or clearances to compare. The red job in this pull request's checks names the cause; this comment is "
          "rewritten on the next push.", ""]
    if why_b:
        md += [f"`simulation/twin/params.py` does not load: `{esc(why_b)[:300]}`", ""]
    if rows:
        md += [f"#### Shared numbers: `simulation/twin/params.py` ({len(rows)})", "",
               "| Name | Before | After | Evidence |", "| --- | --- | --- | --- |"]
        md += [f"| `{n}` | `{esc(x)}` | `{esc(y)}` | {esc(t)} |" for n, x, y, t in rows] + [""]
    elif not why_b:
        md += ["No shared number in `simulation/twin/params.py` changed.", ""]
    md.append("<sub>Generated by the `demo` workflow (`demo/diff.py`). No physics: geometry and kinematics only (ADR-0017).</sub>")
    return "\n".join(md) + "\n", {"changed": True, "what": ["build failed"] + (["shared numbers"] if rows else [])}


def report(args) -> tuple[str, dict]:
    (pa, _), (pb, why_b) = safe_params(args.before_root), safe_params(args.after_root)
    if getattr(args, "after_failed", None):
        return failed_report(args, pa, pb, why_b)
    if why_b:
        sys.exit(f"diff: {args.after_root}/simulation/twin/params.py does not load: {why_b}")
    ta, tb = load(args.before_dist / "trace.json"), load(args.after_dist / "trace.json")
    if tb is None:
        sys.exit(f"diff: no {args.after_dist / 'trace.json'}; build the demo first (or pass --after-failed)")
    ca, cb = load(args.before_collide), load(args.after_collide)
    p_rows = diff_params(pa, pb) if pa else []
    a_rows = diff_assembly(ta["assembly"], tb["assembly"]) if ta else []
    r_rows, r_lines = diff_replay(ta, tb) if ta else ([], [])
    c_rows, c_changed = diff_collide(ca, cb)
    shares = {}
    if args.pictures:
        for name, _ in PICTURES:
            shares[name] = picture_share(args.pictures / "before" / name, args.pictures / "after" / name)
    pic_changed = any(s is not None and s > PIXEL_SHARE for s in shares.values())
    changed = bool(p_rows or a_rows or r_rows or r_lines or c_changed or pic_changed)
    what = [w for w, on in (("shared numbers", p_rows), ("assembly manifest", a_rows), ("replay", r_rows or r_lines),
                            ("clearances", c_changed), ("pictures", pic_changed)) if on]

    md = [MARKER, "### Blueprint change (ADR-0017, T-0083)", ""]
    base_note = f"main at `{args.before_sha}`" if args.before_sha else "the base branch"
    after_note = f"this pull request merged into it at `{args.after_sha}`" if args.after_sha else "this pull request"
    if ta is None:
        md += [f"The base could not be built, so there is nothing to compare against; below is {after_note} alone.", ""]
    elif not changed:
        md += [f"**No blueprint change.** Comparing {base_note} with {after_note}: the shared numbers, the assembly "
               "manifest, the replay, the clearances and the pictures are all the same.", ""]
        return "\n".join(md) + "\n", {"changed": False, "what": []}
    else:
        md += [f"Before is {base_note}; after is {after_note}. Changed: **{', '.join(what)}**. Rebuilt on every push; "
               "this comment is updated in place.", ""]
    if args.pictures_url:
        url = args.pictures_url.rstrip("/")
        md += ["| | Before | After |", "| --- | --- | --- |"]
        for name, label in PICTURES:
            s = shares.get(name)
            note = "" if s is None else f"<br>{100 * s:.1f} % of pixels differ"
            md.append(f"| {label}{note} | ![before]({url}/before/{name}) | ![after]({url}/after/{name}) |")
        md.append("")
    if p_rows:
        md += [f"#### Shared numbers: `simulation/twin/params.py` ({len(p_rows)})", "",
               "| Name | Before | After | Evidence |", "| --- | --- | --- | --- |"]
        md += [f"| `{n}` | `{esc(x)}` | `{esc(y)}` | {esc(t)} |" for n, x, y, t in p_rows] + [""]
    if a_rows:
        md += [f"#### Assembly manifest (`cad/`, `assembly.json`) ({len(a_rows)})", "",
               "| Change | Item | Before | After |", "| --- | --- | --- | --- |"]
        md += [f"| {w} | `{i}` | {esc(x)} | {esc(y)} |" for w, i, x, y in a_rows[:60]]
        if len(a_rows) > 60:
            md.append(f"| … | {len(a_rows) - 60} more | | |")
        md.append("")
    if r_rows or r_lines:
        md += ["#### Replay (the twin's demo session)", ""]
        if r_rows:
            md += ["| Statistic | Before | After |", "| --- | --- | --- |"] + [f"| {k} | {x} | {y} |" for k, x, y in r_rows] + [""]
        md += [f"- {l}" for l in r_lines] + ([""] if r_lines else [])
    if c_rows:
        n_int = len(cb.get("interferences", []))
        md += ["#### Clearances (collision sweep, `simulation/blueprint/collide.py`)", "",
               (f"**{n_int} interferences** after this change (the `collide` job names them). " if n_int else "No interference. ")
               + f"Smallest clearance per move class, mm, `[derived from assumed]`; changes in bold.", "",
               "| Move class | Before | After | Between | Move |", "| --- | --- | --- | --- | --- |"]
        for cls, x, y, between, move, moved in c_rows:
            b = "**" if moved else ""
            md.append(f"| {cls} | {x} | {b}{y}{b} | {esc(between)} | {esc(move)} |")
        t = tightest_trace_move(cb)
        if t:
            md += ["", f"Tightest move in the replay (highlighted on the page): **{t['mm']:.2f} mm**, {t['class']}, "
                       f"{t['envelope']} to {t['to']}, {esc(t['move'])}."]
        md.append("")
    md.append("<sub>Generated by the `demo` workflow (`demo/diff.py`). Pictures: `demo/preview.py`. "
              "No physics: geometry and kinematics only (ADR-0017).</sub>")
    return "\n".join(md) + "\n", {"changed": changed, "what": what}


# ---- the handover: what a writing job accepts from a job that ran pull-request code (T-0148) ------------------------------
class HandoverError(Exception):
    """The handover breaks a bound; the writing job publishes nothing and posts nothing."""


def bound_pictures(src: Path, out: Path, budget: list[int]) -> list[str]:
    """Copy the fixed picture names found in `src` to `out`, each a real PNG file of at most PICTURE_MAX_BYTES, while
    `budget[0]` (bytes left of HANDOVER_MAX_BYTES) lasts. Anything else in `src` is ignored. Returns the names copied."""
    copied = []
    for name, _ in PICTURES:
        f = src / name
        if not f.exists() and not f.is_symlink():
            continue
        if f.is_symlink() or not f.is_file():
            raise HandoverError(f"{f} is not a regular file")
        n = f.stat().st_size
        if n > PICTURE_MAX_BYTES:
            raise HandoverError(f"{f} is {n:,} bytes; at most {PICTURE_MAX_BYTES:,} are accepted")
        if n > budget[0]:
            raise HandoverError(f"{f} would take the handover past {HANDOVER_MAX_BYTES:,} bytes")
        data = f.read_bytes()
        if not data.startswith(PNG_MAGIC):
            raise HandoverError(f"{f} is not a PNG")
        budget[0] -= n
        out.mkdir(parents=True, exist_ok=True)
        (out / name).write_bytes(data)
        copied.append(name)
    return copied


def bound_text(md: str) -> str:
    """The comment body from a handed-over diff.md: our marker and the untrusted-text note first; the handed-over text
    without any marker of its own (so it cannot pose as another comment), with @-mentions defused (it cannot ping
    anyone), cut to COMMENT_MAX_CHARS."""
    body = md.replace(MARKER, "").replace("@", "@\u200b").strip()
    if len(body) > COMMENT_MAX_CHARS:
        body = body[:COMMENT_MAX_CHARS] + f"\n\n… cut at {COMMENT_MAX_CHARS:,} characters (T-0148)."
    return f"{MARKER}\n{UNTRUSTED_NOTE}\n\n{body}\n"


def bound_handover(src: Path, out: Path) -> dict:
    """Read a `blueprint-diff` handover (diff.md, diff.json, shots/before/*.png, shots/after/*.png) as data and write
    what may be published to `out`: diff.md (bounded, marked), diff.json ({"changed": bool}), before/ and after/ with
    the fixed picture names only. Raises HandoverError on anything out of bounds."""
    j, m = src / "diff.json", src / "diff.md"
    for f in (j, m):
        if f.is_symlink() or not f.is_file():
            raise HandoverError(f"{f} is missing or not a regular file")
    if j.stat().st_size > JSON_MAX_BYTES:
        raise HandoverError(f"{j} is {j.stat().st_size:,} bytes; at most {JSON_MAX_BYTES:,} are accepted")
    try:
        changed = json.loads(j.read_text())["changed"]
    except (ValueError, KeyError, TypeError) as e:
        raise HandoverError(f"{j} has no readable 'changed': {e}") from None
    if not isinstance(changed, bool):
        raise HandoverError(f"{j}: 'changed' must be true or false, not {changed!r}")
    with m.open("rb") as fh:                    # read no more than a comment can hold (4 bytes a character at most)
        md = fh.read(4 * COMMENT_MAX_CHARS + 4).decode("utf-8", errors="replace")
    budget = [HANDOVER_MAX_BYTES]
    out.mkdir(parents=True, exist_ok=True)
    for side in ("before", "after"):
        (out / side).mkdir(exist_ok=True)       # both exist, empty or not: the publishing script copies from both
    pictures = {side: bound_pictures(src / "shots" / side, out / side, budget) for side in ("before", "after")}
    (out / "diff.md").write_text(bound_text(md))
    (out / "diff.json").write_text(json.dumps({"changed": changed}))
    ignored = sorted(str(p.relative_to(src)) for p in src.rglob("*") if p.is_file() and not (
        p.name in ("diff.md", "diff.json") and p.parent == src
        or p.parent.parent == src / "shots" and p.parent.name in pictures and p.name in pictures[p.parent.name]))
    return {"changed": changed, "pictures": sum(len(v) for v in pictures.values()), "ignored": ignored}


# ---- the one comment ---------------------------------------------------------------------------------------------------
def api(method: str, url: str, token: str, body: dict | None = None):
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                                          "X-GitHub-Api-Version": "2022-11-28"})
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read() or b"null")


def comment(pr: int, md: str, changed: bool) -> str:
    """Post, update or leave alone the one blueprint comment. Returns what it did."""
    token, repo = os.environ["GITHUB_TOKEN"], os.environ["GITHUB_REPOSITORY"]
    base = f"{os.environ.get('GITHUB_API_URL', 'https://api.github.com')}/repos/{repo}"
    mine, page = None, 1
    while mine is None:
        batch = api("GET", f"{base}/issues/{pr}/comments?per_page=100&page={page}", token)
        mine = next((c for c in batch if MARKER in (c.get("body") or "")), None)
        if len(batch) < 100:
            break
        page += 1
    if mine:
        if mine["body"].strip() == md.strip():
            return f"comment {mine['id']} already up to date"
        api("PATCH", f"{base}/issues/comments/{mine['id']}", token, {"body": md})
        return f"updated comment {mine['id']}"
    if not changed:
        return "no blueprint change and no earlier comment: nothing posted"
    c = api("POST", f"{base}/issues/{pr}/comments", token, {"body": md})
    return f"posted comment {c['id']}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--before-root", type=Path, default=Path("."))
    ap.add_argument("--after-root", type=Path, default=Path("."))
    ap.add_argument("--before-dist", type=Path)
    ap.add_argument("--after-dist", type=Path)
    ap.add_argument("--before-collide", type=Path)
    ap.add_argument("--after-collide", type=Path)
    ap.add_argument("--before-sha", default="")
    ap.add_argument("--after-sha", default="")
    ap.add_argument("--pictures", type=Path, help="folder with before/ and after/ pictures from demo/preview.py")
    ap.add_argument("--pictures-url", help="where those two folders are published")
    ap.add_argument("--after-failed", metavar="WHY", help="the pull request's build failed (job results); say so")
    ap.add_argument("--md", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--comment", type=int, metavar="PR", help="post or update the comment from --md and --json")
    ap.add_argument("--handover", type=Path, help="bound a blueprint-diff handover into --out (prints a JSON summary)")
    ap.add_argument("--bound-pictures", type=Path, metavar="SRC", help="copy the README pictures from SRC into --out, bounded")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args(argv)
    if args.handover or args.bound_pictures:
        if not args.out:
            ap.error("--handover and --bound-pictures need --out")
        try:
            if args.handover:
                result = bound_handover(args.handover, args.out)
            else:
                result = {"pictures": bound_pictures(args.bound_pictures, args.out, [HANDOVER_MAX_BYTES])}
                if len(result["pictures"]) != len(PICTURES):
                    raise HandoverError(f"expected {', '.join(n for n, _ in PICTURES)} in {args.bound_pictures}")
        except HandoverError as e:
            print(f"diff: handover refused: {e}", file=sys.stderr)
            return 3
        print(json.dumps(result))
        return 0
    if not (args.md and args.json):
        ap.error("--md and --json are required")
    if args.comment:
        print(comment(args.comment, args.md.read_text(), json.loads(args.json.read_text())["changed"]))
        return 0
    args.before_dist = args.before_dist or args.before_root / "demo" / "dist"
    args.after_dist = args.after_dist or args.after_root / "demo" / "dist"
    md, result = report(args)
    args.md.write_text(md)
    args.json.write_text(json.dumps(result))
    print(md)
    print(f"changed: {result['changed']} ({', '.join(result['what']) or 'nothing'})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
