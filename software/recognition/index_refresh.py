#!/usr/bin/env python3
"""Refresh the published recognition index, and decide whether an index may be published (T-0238, ICD-06 section 5).
For GitHub Actions: `.github/workflows/vision-index.yml` runs it once a month.

  index_refresh.py plan   --base-index NPZ --base-manifest JSON --hash-version N --out DIR
                          one copy of Default Cards against the last release: which faces to hash, which to keep; the
                          audit's candidates from the same copy. Stops (green) when the release is as new as the file
  index_refresh.py build  --data DIR      hash only the faces to hash, re-check a sample of the kept ones, write index.npz
  index_refresh.py gate   --dir DIR --hash-version N    the photo gate and the audit gate; past both, index.json + notes.md

**Which faces are hashed.** An index holds no image addresses, so "has this picture changed?" is answered by the
number at the end of Scryfall's address (`.../<id>.jpg?1562404626`), which is read as the time the picture was last
replaced, in Unix seconds [assumed: Scryfall documents no meaning for it]. A face is kept when the last index has its
id and face and that number is older than the last index's Default Cards file (less STAMP_MARGIN); everything else is
hashed. The assumption is tested on every run: CHECK_FACES kept faces, drawn at random, are fetched and hashed again,
and the run goes red if more than CHECK_CHANGED of them differ. The same sample catches a change to the hash code or
its libraries that nobody gave a new hash version.

Scryfall's rules are those quoted in `full_index.py`: one request to api.scryfall.com, images only from *.scryfall.io,
a pause after every file, stop on HTTP 429, no image kept.
"""
import argparse
import datetime
import gzip
import json
import os
import pathlib
import re
import shutil
import sys
import time

import numpy as np

import recog

STAMP_MARGIN = 86400            # s: a picture stamped up to a day before the last file is hashed again [assumed]
MAX_HASH = 10_000               # more faces to hash than this is not a month's news: stop and let a person look [assumed]
MAX_DROPPED = 0.01              # share of the last index's faces that may be gone from Default Cards [assumed]
MAX_FAILED = 0.02               # share of the faces to hash that may fail to download [assumed]
CHECK_FACES = 200               # kept faces hashed again each run
CHECK_BITS = 8                  # a re-hash this close is the same picture (a photo's own noise is larger)
CHECK_CHANGED = 0.01            # share of CHECK_FACES that may differ
MIN_PHOTOS = 1500               # TH-R1a and TH-R1b's CI marks (lanes/qa/thresholds.md section 6)
MIN_READ = 0.95                 # share of the audit's cards that must have been fetched, or it has shown nothing


def release_tag(bulk_file):
    """`index-YYYYMMDD` from the date in the Default Cards file's name (default-cards-YYYYMMDDhhmmss.jsonl.gz)."""
    m = re.search(r"-(\d{8})\d{6}\.", bulk_file or "")
    if not m:
        raise SystemExit(f"no date in the Default Cards file name {bulk_file!r}")
    return "index-" + m.group(1)


def output(**kv):
    """Step outputs for the workflow, printed as well."""
    text = "".join(f"{k}={v}\n" for k, v in kv.items())
    print(text, end="")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(text)


# ---------------------------------------------------------------- plan

def stamp(url):
    """The number at the end of an image address, or None."""
    m = re.search(r"\?(\d{9,11})$", url or "")
    return int(m.group(1)) if m else None


def split(faces, base_records, base_time):
    """(todo, kept, counts). todo: rows of `faces` to hash. kept: [row, base row] pairs whose hash is carried over."""
    row_of = {(r["id"], r.get("face", 0)): i for i, r in enumerate(base_records)}
    todo, kept, n = [], [], {"new": 0, "picture_replaced": 0, "no_stamp": 0}
    for i, f in enumerate(faces):
        j, s = row_of.get((f["id"], f["face"])), stamp(f["normal"])
        if j is None:
            n["new"] += 1
        elif s is None:
            n["no_stamp"] += 1
        elif s > base_time - STAMP_MARGIN:
            n["picture_replaced"] += 1
        else:
            kept.append([i, j])
            continue
        todo.append(i)
    here = {(f["id"], f["face"]) for f in faces}
    n.update(to_hash=len(todo), kept=len(kept), dropped=sum(k not in here for k in row_of), base_faces=len(base_records))
    return todo, kept, n


def split_faults(n):
    out = []
    if n["to_hash"] > MAX_HASH:
        out.append(f"{n['to_hash']:,} faces to hash, over {MAX_HASH:,}: not a month's news. If it is right, use action = rebuild-full")
    if n["dropped"] > MAX_DROPPED * n["base_faces"]:
        out.append(f"{n['dropped']:,} of the last index's {n['base_faces']:,} faces are gone from Default Cards, over {MAX_DROPPED:.0%}")
    return out


def cmd_plan(a):
    import full_index
    import real_eval
    import renumber_audit
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    man = full_index.verify_index(a.base_index, a.base_manifest)
    if man.get("hash_version") != a.hash_version:
        sys.exit(f"the last release has hash version {man.get('hash_version')}, this code {a.hash_version}: "
                 "its hashes cannot be carried over. Use action = rebuild-full")
    entry, uri, bulk, t_dl = real_eval.download_bulk(a.tmp)         # the one api.scryfall.com request
    bulk_file, base_tag = uri.rsplit("/", 1)[-1], release_tag(man["bulk_file"])
    tag = release_tag(bulk_file)
    if tag <= base_tag:
        bulk.unlink()
        print(f"::notice::Default Cards ({bulk_file}) is no newer than the release {base_tag}: nothing to refresh")
        return output(newer="false", tag=tag, base=base_tag)
    total, cards, audit = 0, [], []
    for card in recog.read_bulk(str(bulk)):
        total += 1
        c = real_eval.slim(card)
        if c:
            cards.append(c)
            audit.append(renumber_audit.card_fields(card))
    bulk.unlink()
    faces, stats = full_index.plan_faces(cards)
    base = recog.Index.load(a.base_index)
    base_time = datetime.datetime.fromisoformat(man["bulk_updated_at"]).timestamp()
    todo, kept, n = split(faces, base.records, base_time)
    stamps = [s for s in (stamp(f["normal"]) for f in faces) if s]
    n["newest_stamp"] = time.strftime("%Y-%m-%d", time.gmtime(max(stamps))) if stamps else None
    n["oldest_stamp"] = time.strftime("%Y-%m-%d", time.gmtime(min(stamps))) if stamps else None
    stats = {"bulk_file": bulk_file, "bulk_updated_at": entry.get("updated_at"), "objects": total, **stats,
             "planned_faces": len(faces), "limit": 0, "bulk_download_seconds": round(t_dl, 1)}
    print(json.dumps({**stats, **n}, indent=1))
    faults = split_faults(n)
    if faults:
        sys.exit("not refreshing: " + "; ".join(faults))
    with gzip.open(out / "plan.json.gz", "wt") as f:
        json.dump(faces, f)
    (out / "plan-stats.json").write_text(json.dumps(stats, indent=1))
    (out / "refresh.json").write_text(json.dumps({"base_release": base_tag, "tag": tag, "counts": n, "todo": todo, "kept": kept}))
    shutil.copyfile(a.base_index, out / "base.npz")
    renumber_audit.write_fields(audit, bulk_file, entry.get("updated_at"), out / "audit")
    output(newer="true", tag=tag, base=base_tag)


# ---------------------------------------------------------------- build

def build(faces, base, plan, session, pause):
    """Hash `plan["todo"]`, re-check a sample of `plan["kept"]`. Returns (Index, info)."""
    import full_index
    t0, hashes, failed = time.perf_counter(), {}, []

    def hash_of(i):
        img, _ = full_index.fetch_image(session, faces[i]["normal"])
        time.sleep(pause)
        return None if img is None else recog.hash_card(full_index.canon(img))

    for k, i in enumerate(plan["todo"]):
        h = hash_of(i)
        if h is None:                       # left out: next month it is a new face again
            failed.append(faces[i]["id"])
        else:
            hashes[i] = h
        if k % 500 == 0:
            print(f"{k:,} of {len(plan['todo']):,} hashed, {len(failed)} failed", file=sys.stderr, flush=True)
    hashed = len(hashes)
    for i, j in plan["kept"]:
        hashes[i] = base.hashes[j]
    rng = np.random.default_rng(int(plan["tag"].split("-")[1]))
    checked, changed = 0, []
    for k in rng.permutation(len(plan["kept"]))[:CHECK_FACES]:
        i, j = plan["kept"][k]
        h = hash_of(i)
        if h is None:
            continue
        checked += 1
        d = int(recog.hamming(np.asarray(h, np.uint8), base.hashes[j:j + 1])[0])
        if d > CHECK_BITS:
            changed.append([faces[i]["id"], d])
            hashes[i] = h
    rows = sorted(hashes)
    records = [{**{k: faces[i][k] for k in full_index.KEEP}, "face": faces[i]["face"]} for i in rows]
    index = recog.Index(records, np.array([hashes[i] for i in rows], np.uint8))
    return index, {"hashed": len(rows), "hashed_now": hashed, "failed": len(failed), "failed_ids": failed[:50],
                   "to_hash": len(plan["todo"]), "checked": checked, "check_wanted": min(CHECK_FACES, len(plan["kept"])),
                   "check_changed": changed, "seconds": round(time.perf_counter() - t0), "base_release": plan["base_release"]}


def build_faults(b):
    out = []
    if b["failed"] > MAX_FAILED * b["to_hash"]:
        out.append(f"{b['failed']} of {b['to_hash']} pictures could not be fetched, over {MAX_FAILED:.0%}")
    if b["checked"] < 0.9 * b["check_wanted"]:
        out.append(f"only {b['checked']} of {b['check_wanted']} kept faces could be checked")
    if len(b["check_changed"]) > CHECK_CHANGED * b["checked"]:
        out.append(f"{len(b['check_changed'])} of {b['checked']} kept faces hash differently now {b['check_changed'][:5]}: "
                   "the pictures or the hash code changed without a sign. Use action = rebuild-full")
    return out


def cmd_build(a):
    import requests

    import full_index
    data = pathlib.Path(a.data)
    faces, plan = full_index.load_plan(data), json.loads((data / "refresh.json").read_text())
    s = requests.Session()
    s.headers.update({"User-Agent": full_index.UA, "Accept": "image/jpeg,*/*"})
    index, b = build(faces, recog.Index.load(str(data / "base.npz")), plan, s, full_index.PAUSE)
    bad = full_index.missing_line_fields(index.records)
    faults = build_faults(b) + ([f"{len(bad)} records lack {recog.LINE_FIELDS}"] if bad else [])
    index.save(str(data / "index.npz"))
    b.update(built_by_run=full_index.run_url(), built_on=time.strftime("%Y-%m-%d", time.gmtime()))
    (data / "build.json").write_text(json.dumps(b, indent=1))
    n, tag = plan["counts"], f"[verified: {b['built_by_run'] or 'local run'}, {b['built_on']}]"
    print(f"## Refresh {plan['base_release']} → {plan['tag']}\n\n| | | Tag |\n| --- | --- | --- |")
    print(f"| Kept from {plan['base_release']} | {n['kept']:,} of {n['base_faces']:,} faces; {n['dropped']:,} no longer in Default Cards | {tag} |")
    print(f"| Hashed now | {b['hashed_now']:,}: {n['new']:,} new faces, {n['picture_replaced']:,} with a replaced picture, "
          f"{n['no_stamp']:,} without a stamp, less {b['failed']} not fetched; {b['seconds']} s with the check | {tag} |")
    print(f"| Kept faces hashed again | {b['checked']}; {len(b['check_changed'])} differ by more than {CHECK_BITS} of {recog.HASH_BITS} bits | {tag} |")
    print(f"| Picture stamps | {n['oldest_stamp']} to {n['newest_stamp']} | {tag} |")
    print(f"| The new index | {b['hashed']:,} faces, {(data / 'index.npz').stat().st_size:,} bytes | {tag} |\n")
    if faults:
        sys.exit("refresh refused: " + "; ".join(faults))


# ---------------------------------------------------------------- the gates, the manifest, the notes

def photo_gate(score, sha):
    """TH-R1a and TH-R1b: no test photo confident and wrong, on this very file."""
    out = []
    if score.get("index_sha256") != sha:
        out.append("the photos were scored against another index.npz")
    if score["scored"] < MIN_PHOTOS:
        out.append(f"{score['scored']} photos scored, under {MIN_PHOTOS}")
    for k in ("confident_wrong_printing", "confident_wrong_name", "name_certain_wrong"):
        if score[k]:
            out.append(f"{k} = {score[k]}")
    return out


def audit_gate(audit, bulk_file):
    """The renumbered-set audit, read from a Default Cards file no older than the index's, found no set missing."""
    out = []
    if release_tag(audit["bulk_file"]) < release_tag(bulk_file):
        out.append(f"the audit read {audit['bulk_file']}, older than the index's {bulk_file}")
    if not audit["cards"] or audit["fetched"] < MIN_READ * audit["cards"]:
        out.append(f"the audit fetched {audit['fetched']} of {audit['cards']} cards, under {MIN_READ:.0%}")
    if audit["missing"]:
        out.append(f"sets missing from recog.RENUMBERED_SETS: {', '.join(audit['missing'])}")
    if sorted(audit["listed"]) != sorted(recog.RENUMBERED_SETS):
        out.append("the audit was run against another RENUMBERED_SETS")
    return out


def make_manifest(stats, build, score, audit, index_path, hash_version, run):
    """ICD-06 section 5's `index.json`. test_icd06.py holds the document to the fields written here."""
    import full_index
    import renumber_audit
    if stats.get("limit"):
        raise SystemExit(f"plan-stats.json says limit={stats['limit']}: a smoke sample is never published")
    z = np.load(index_path, allow_pickle=False)
    records = json.loads(str(z["records"]))
    if not z["hashes"].shape[0] == len(records) == build["hashed"]:
        raise SystemExit(f"{z['hashes'].shape[0]} hashes, {len(records)} records, build.json says {build['hashed']}")
    manifest = {
        "format": 1,                                   # recog.Index.save today: one JSON string of records
        "hash_version": hash_version,                  # INDEX_KEY's -vN, bumped on a change to recog.hash_card
        "bulk_file": stats["bulk_file"], "bulk_updated_at": stats.get("bulk_updated_at"),
        "faces": len(records), "printings": len({r["id"] for r in records}), "names": len({r["name"] for r in records}),
        "eligible_faces": stats.get("eligible_faces"), "failed_faces": build.get("failed"),
        "sha256": full_index.sha256_of(index_path), "bytes": os.path.getsize(index_path),
        "audit": {"key": renumber_audit.audit_key(audit["bulk_file"]),
                  "result": f"passed: {audit['fetched']} cards read, no set missing from renumbered_sets",
                  "renumbered_sets": sorted(audit["listed"])},   # a reader whose own list lacks one could be sure and wrong
        "photos": {k: score[k] for k in ("scored", "confident_wrong_printing", "confident_wrong_name", "review")},
        "built_by_run": build.get("built_by_run") or run, "built_on": build.get("built_on"),
        "published_by_run": run,
        "base_release": build.get("base_release"),     # null for a full build; a refresh names the release it built on
    }
    return manifest


def notes(m):
    base = f"- Refreshed from `{m['base_release']}`: only new faces and replaced pictures were hashed\n" if m["base_release"] else ""
    return (f"Recognition index built from Scryfall's `{m['bulk_file']}` (Default Cards, updated {m['bulk_updated_at']}).\n\n"
            f"- **{m['printings']:,} printings** ({m['faces']:,} faces, {m['names']:,} names) of English paper cards; "
            f"{m['failed_faces']} of {m['eligible_faces']} eligible faces could not be fetched\n{base}"
            f"- `index.npz` sha256 `{m['sha256']}` ({m['bytes']:,} bytes); format {m['format']}, hash version {m['hash_version']}\n"
            f"- {m['photos']['scored']:,} test photos, none confident and wrong; renumbered-set audit `{m['audit']['key']}` passed\n"
            f"- Built by {m['built_by_run']}; published by {m['published_by_run']}\n"
            f"- No images and no rules text: 256-bit hashes, Scryfall ids and the fields that tell printings apart (ICD-06 section 5)\n\n"
            "The install takes exactly the release pinned in `release/firmware/versions.env`, not the newest one. "
            "Previous releases are kept.\n")


def cmd_gate(a):
    import full_index
    d = pathlib.Path(a.dir)
    stats, b, score, audit = (json.loads((d / f"{n}.json").read_text()) for n in ("plan-stats", "build", "score", "verdicts"))
    photo = photo_gate(score, full_index.sha256_of(d / "index.npz"))
    audited = audit_gate(audit, stats["bulk_file"])
    print(f"## Gates\n\n- Photo gate: {'; '.join(photo) or 'passed'}\n- Audit gate: {'; '.join(audited) or 'passed'}\n")
    if photo or audited:
        sys.exit("a gate is not passed: not publishing; the last release stays as it is")
    m = make_manifest(stats, b, score, audit, d / "index.npz", a.hash_version, full_index.run_url())
    (d / "index.json").write_text(json.dumps(m, indent=1))
    (d / "notes.md").write_text(notes(m))
    print(notes(m) + "\n```json\n" + json.dumps(m, indent=1) + "\n```")
    output(tag=release_tag(stats["bulk_file"]), sha=m["sha256"])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan"); p.add_argument("--base-index", required=True); p.add_argument("--base-manifest", required=True)
    p.add_argument("--hash-version", type=int, required=True); p.add_argument("--out", required=True)
    p.add_argument("--tmp", default="/tmp"); p.set_defaults(fn=cmd_plan)
    b = sub.add_parser("build"); b.add_argument("--data", required=True); b.set_defaults(fn=cmd_build)
    g = sub.add_parser("gate"); g.add_argument("--dir", required=True); g.add_argument("--hash-version", type=int, required=True)
    g.set_defaults(fn=cmd_gate)
    a = ap.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
