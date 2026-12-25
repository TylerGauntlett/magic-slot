#!/usr/bin/env python3
"""Find the sets whose cards do not print Scryfall's collector number (T-0101). Meant for GitHub Actions.

The printing rule (T-0073) derives each printing's printed collector line from Scryfall's `collector_number`. For a
few sets that is wrong: Scryfall numbers them afresh, while each card prints the line of the set it was first
printed in (Mystery Booster, The List of Un-cards: `ulst 42` prints `072/096 UND`). Those sets belong in
`recog.RENUMBERED_SETS`; a missing one is how the rule can still call a wrong printing certain. This script looks
for them in two stages:

  renumber_audit.py fields --out DIR       Default Cards -> DIR/fields.json: per-set statistics from Scryfall
                                           fields alone, the candidate sets, and which cards of them to read
  renumber_audit.py key    --data DIR      prints key=<the audit's AUDIT_KEY>, named after its Default Cards file
  renumber_audit.py ocr    --data DIR      read the printed collector line of those cards from Scryfall's scans
                                           (in memory, nothing kept) -> DIR/ocr.json
  renumber_audit.py report --data DIR [--check]   per-set verdicts as markdown; with --check, exit 1 if a set
                                           shown to be renumbered is missing from recog.RENUMBERED_SETS

Stage 1, fields. For every eligible printing (the population of `real_eval.slim`), its *source* is the earliest
printing in another set, released before it, with the same `oracle_id`, the same `illustration_id` and the same
`frame`: the card it is a visual copy of. A set is a **candidate** when at least half its printings have a source
and at least half of those carry a derived number different from their source's. A reprint collection that keeps
the original cards' lines looks exactly like that; so does an ordinary reprint set (a Masters set reusing art), which
is why stage 2 exists. Every set already in RENUMBERED_SETS and a seeded random control group are read as well.

Stage 2, the printed line. Up to PER_SET cards of each set to read, preferring copies whose derived number differs
from their source's (the only cards that can tell the two readings apart), are fetched as Scryfall's "large" scan
and read with the pipeline's own OCR (`recog.ocr_collector_line`). Each read is scored against the card's own derived
line and against its source's: `own` (only its own number found), `source` (only the source's), or neither / both.
A set is **renumbered** when `source` reads are at least MIN_READS and more than twice the `own` reads; **as
numbered** when the reverse holds. Otherwise (too few readable lines: old frames, playtest cards, print unreadable at
Scryfall's ~11.7 px per mm) it is **unconfirmed** if any card read is in a frame of SET_CODE_FRAMES, and must then
be listed, failing safe, unless it is neither a candidate nor listed (**undecided, no look-alike**: a confident error
needs a look-alike printing whose derived line is what the card prints, i.e. a copy numbered differently); or
**undecided, old frame**, which is harmless: with no printed set code the rule never
calls a printing certain by its line (REQUIRE_SET_CODE), so a wrong number there cannot make a confident error.

The same reads check SET_CODE_FRAMES: for each frame, among cards whose number was read, how often the set code was
read beside it.

Scryfall's rules followed are those quoted in `real_eval.py`: one request to api.scryfall.com (the bulk listing),
images only from *.scryfall.io, a pause after every file, stop on HTTP 429, nothing downloaded is kept.
"""
import argparse
import collections
import json
import os
import pathlib
import random
import sys
import time

import numpy as np

import recog

UA = "magic-slot-recognition-audit/0.1 (https://github.com/TylerGauntlett/magic-slot; task T-0101)"
PAUSE = 0.1                     # seconds after every image file
PER_SET = 8                     # cards read per set
CONTROL_SETS = 60               # non-candidate sets read as a control
MIN_READS = 2                   # readable lines needed before a set gets a verdict
SEED = 101
READ_FRAMES = ("2015", "future", "2003")      # frames whose collector line prints a number in the box OCR reads [assumed]


def raw_line(rec):
    """The printed line derived from the fields as if the set were not listed as renumbered."""
    keep = recog.RENUMBERED_SETS
    recog.RENUMBERED_SETS = ()
    try:
        return recog.printed_line(rec)
    finally:
        recog.RENUMBERED_SETS = keep


def card_fields(card):
    """What stage 1 keeps of one Scryfall card object, or None if outside the population."""
    import real_eval
    c = real_eval.slim(card)
    if not c:
        return None
    face0 = (card.get("card_faces") or [{}])[0]
    return {"id": c["id"], "name": c["name"], "set": c["set"], "set_name": card.get("set_name"),
            "collector_number": c["collector_number"], "frame": c["frame"], "released_at": c["released_at"] or "",
            "oracle_id": card.get("oracle_id") or face0.get("oracle_id"),
            "illustration_id": card.get("illustration_id") or face0.get("illustration_id"),
            "large": c["faces"][0]["large"],
            **{k: c[k] for k in ("promo", "promo_types", "variation", "set_type")}}


def find_sources(cards):
    """For each card id: the id of the earliest earlier printing in another set with the same art and frame."""
    groups = collections.defaultdict(list)
    for c in cards:
        if c["oracle_id"] and c["illustration_id"]:
            groups[(c["oracle_id"], c["illustration_id"], c["frame"])].append(c)
    src = {}
    for g in groups.values():
        if len(g) < 2:
            continue
        g.sort(key=lambda c: (c["released_at"], c["set"], c["collector_number"]))
        for c in g:
            first = next((o for o in g if o["set"] != c["set"] and o["released_at"] < c["released_at"]), None)
            if first:
                src[c["id"]] = first["id"]
    return src


def set_stats(cards, sources):
    """Per-set field statistics and the candidate flag."""
    by_id = {c["id"]: c for c in cards}
    stats = collections.defaultdict(lambda: collections.Counter())
    meta = {}
    for c in cards:
        s = stats[c["set"]]
        meta.setdefault(c["set"], {"set_name": c["set_name"], "set_type": c["set_type"], "released_at": c["released_at"]})
        meta[c["set"]]["released_at"] = min(meta[c["set"]]["released_at"], c["released_at"])
        s["printings"] += 1
        s["dash_number"] += "-" in c["collector_number"]
        if c["id"] in sources:
            s["copies"] += 1
            if raw_line(c).number != raw_line(by_id[sources[c["id"]]]).number:
                s["copies_renumbered"] += 1
    out = {}
    for k, s in stats.items():
        copy_share = s["copies"] / s["printings"]
        diff_share = s["copies_renumbered"] / s["copies"] if s["copies"] else 0.0
        out[k] = {**meta[k], **s, "copy_share": round(copy_share, 3), "renumbered_share": round(diff_share, 3),
                  "candidate": copy_share >= 0.5 and diff_share >= 0.5 and s["dash_number"] < s["printings"] / 2}
    return out


def choose_reads(cards, sources, stats, rng):
    """Which cards to read: up to PER_SET from each candidate, listed and control set."""
    by_set = collections.defaultdict(list)
    for c in cards:
        by_set[c["set"]].append(c)
    by_id = {c["id"]: c for c in cards}
    listed = set(recog.RENUMBERED_SETS)
    cands = sorted(k for k, s in stats.items() if s["candidate"])
    rest = sorted(k for k in stats if not stats[k]["candidate"] and k not in listed
                  and any(c["frame"] in READ_FRAMES for c in by_set[k]))
    control = sorted(rng.sample(rest, min(CONTROL_SETS, len(rest))))
    why = {**{k: "control" for k in control}, **{k: "candidate" for k in cands}, **{k: "listed" for k in listed if k in by_set}}
    plan = []
    for k in sorted(why):
        pool = sorted(by_set[k], key=lambda c: c["id"])
        rng.shuffle(pool)

        def rank(c):
            s = by_id.get(sources.get(c["id"]))
            telling = s is not None and raw_line(c).number != raw_line(s).number
            return (not telling, c["frame"] not in READ_FRAMES)
        pool.sort(key=rank)
        for c in pool[:PER_SET]:
            plan.append({"card": c, "source": by_id.get(sources.get(c["id"])), "why": why[k]})
    return plan, why


def score_read(text, card, source):
    """Score one OCR text against a card's own derived line and its source's."""
    own_line = raw_line(card)
    own = recog.line_score(text, own_line)
    src = recog.line_score(text, raw_line(source)) if source else 0
    same = source is not None and own_line.number is not None and own_line.number == raw_line(source).number
    code_read = bool(own_line.number) and recog.collector_score(text, card["set"], own_line.number) == 2
    kind = ("same number" if same and (own or src) else
            "own" if own and not src else "source" if src and not own else "both" if own and src else "neither")
    return {"own_score": own, "source_score": src, "kind": kind, "code_read": code_read}


def verdict(kinds):
    """renumbered / as numbered / undecided, from the counts of read kinds in one set. A read of a number the card
    shares with its source supports the derived number: it is right whichever line the card prints."""
    o, s = kinds.get("own", 0) + kinds.get("same number", 0), kinds.get("source", 0)
    if s >= MIN_READS and s > 2 * o:
        return "renumbered"
    if o >= MIN_READS and o > 2 * s:
        return "as numbered"
    return "undecided"


# ---------------------------------------------------------------- commands

def run_url():
    if not os.environ.get("GITHUB_RUN_ID"):
        return ""
    return f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"


def audit_key(bulk_file):
    """The AUDIT_KEY of an audit read from this Default Cards file (ICD-06 section 5)."""
    return "renumber-audit-" + bulk_file.split(".")[0]


def write_fields(cards, bulk_file, bulk_updated_at, out):
    """Stage 1 on the population `cards` (card_fields records): writes OUT/fields.json, returns its `info`."""
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    sources = find_sources(cards)
    stats = set_stats(cards, sources)
    plan, why = choose_reads(cards, sources, stats, random.Random(SEED))
    info = {"bulk_file": bulk_file, "bulk_updated_at": bulk_updated_at, "printings": len(cards),
            "sets": len(stats), "with_source": len(sources), "candidates": sum(s["candidate"] for s in stats.values()),
            "read_sets": len(why), "read_cards": len(plan), "built_by_run": run_url()}
    (out / "fields.json").write_text(json.dumps({"info": info, "sets": stats, "why": why, "plan": plan}))
    print(json.dumps(info, indent=1))
    return info


def cmd_fields(a):
    import real_eval
    entry, uri, bulk, _ = real_eval.download_bulk(a.tmp)
    cards = [c for c in (card_fields(x) for x in recog.read_bulk(str(bulk))) if c]
    bulk.unlink()
    write_fields(cards, uri.rsplit("/", 1)[-1], entry.get("updated_at"), a.out)


def cmd_key(a):
    info = json.loads((pathlib.Path(a.data) / "fields.json").read_text())["info"]
    print(f"key={audit_key(info['bulk_file'])}")


def fetch(session, url):
    import cv2
    if ".scryfall.io/" not in url:
        return None
    for attempt in range(3):
        try:
            r = session.get(url, timeout=60)
        except Exception:
            time.sleep(5 * (attempt + 1))
            continue
        if r.status_code == 429:
            sys.exit("HTTP 429 from Scryfall: stopping, as their rules require.")
        if r.status_code == 200 and r.content:
            return cv2.imdecode(np.frombuffer(r.content, np.uint8), cv2.IMREAD_COLOR)
        time.sleep(2 * (attempt + 1))
    return None


def cmd_ocr(a):
    import requests
    data = pathlib.Path(a.data)
    f = json.loads((data / "fields.json").read_text())
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept": "image/jpeg,*/*"})
    reads = []
    for k, p in enumerate(f["plan"]):
        img = fetch(s, p["card"]["large"])
        text = recog.ocr_collector_line(img) if img is not None else None
        del img                                          # nothing of the image is kept
        row = {"id": p["card"]["id"], "set": p["card"]["set"], "frame": p["card"]["frame"], "why": p["why"],
               "number": p["card"]["collector_number"], "source": p["source"] and
               f"{p['source']['set']} {p['source']['collector_number']}", "text": (text or "").strip()[:80],
               "fetched": text is not None}
        if text is not None:
            row.update(score_read(text, p["card"], p["source"]))
        reads.append(row)
        if k % 200 == 0:
            print(f"{k:,} of {len(f['plan']):,}", flush=True)
        time.sleep(PAUSE)
    (data / "ocr.json").write_text(json.dumps({"reads": reads, "read_by_run": run_url()}))
    print(f"read {sum(r['fetched'] for r in reads):,} of {len(reads):,}")


def verdicts(reads, stats=None):
    """Per set: (verdict, read counts). An undecided set with a card in a frame that prints a set code becomes
    "unconfirmed": the rule could be certain on its cards, so it is listed until shown to be as numbered. An
    undecided set in older frames is harmless: without a printed set code the rule is never certain by the line.
    So is one with no look-alike copy numbered differently (not a candidate, not listed): a confident error needs a
    printing that looks like the card and whose derived line is the line the card prints, which is such a copy."""
    by = collections.defaultdict(collections.Counter)
    modern = collections.defaultdict(bool)
    for r in reads:
        if r.get("fetched"):
            by[r["set"]][r["kind"]] += 1
        modern[r["set"]] |= str(r["frame"]) in recog.SET_CODE_FRAMES
    out = {}
    for k, c in by.items():
        v = verdict(c)
        risky = stats is None or stats[k]["candidate"] or k in recog.RENUMBERED_SETS
        if v == "undecided":
            v = ("unconfirmed" if risky else "undecided, no look-alike") if modern[k] else "undecided, old frame"
        out[k] = (v, dict(c))
    return out


def cmd_report(a):
    data = pathlib.Path(a.data)
    f = json.loads((data / "fields.json").read_text())
    o = json.loads((data / "ocr.json").read_text())
    info, stats, why, reads = f["info"], f["sets"], f["why"], o["reads"]
    v = verdicts(reads, stats)
    tag_f = f"[verified: {info['built_by_run'] or 'local run'}, {time.strftime('%Y-%m-%d', time.gmtime())}]"
    tag_o = f"[verified: {o['read_by_run'] or 'local run'}, {time.strftime('%Y-%m-%d', time.gmtime())}]"
    listed = set(recog.RENUMBERED_SETS)
    renum = sorted(k for k, (vv, _) in v.items() if vv == "renumbered")
    unconf = sorted(k for k, (vv, _) in v.items() if vv == "unconfirmed")
    missing = sorted(set(renum + unconf) - listed)
    contradicted = sorted(k for k in listed if v.get(k, ("",))[0] == "as numbered")
    p = print
    p("# Renumbered sets — audit of the printed collector line\n")
    p("Generated by `software/recognition/renumber_audit.py` in the `vision-real` workflow (T-0101). Do not edit by hand. "
      f"Fields: {tag_f}. Reads: {tag_o}.\n")
    p(f"Default Cards `{info['bulk_file']}` (updated {info['bulk_updated_at']}): {info['printings']:,} eligible printings in "
      f"{info['sets']:,} sets; {info['with_source']:,} are visual copies of an earlier printing in another set (same oracle id, "
      f"illustration and frame). **{info['candidates']} sets are candidates** (at least half copies, at least half of those "
      f"numbered differently from their source). {info['read_sets']} sets read ({sum(1 for w in why.values() if w == 'listed')} listed, the candidates, "
      f"{sum(1 for w in why.values() if w == 'control')} control), {len(reads):,} cards, "
      f"{sum(r['fetched'] for r in reads):,} fetched. {tag_o}\n")
    p(f"**Shown renumbered: {', '.join(f'`{k}`' for k in renum) or 'none'}. Unconfirmed in a frame that prints a set "
      f"code (listed to be safe): {', '.join(f'`{k}`' for k in unconf) or 'none'}.** "
      f"Missing from `RENUMBERED_SETS`: {', '.join(f'`{k}`' for k in missing) or 'none'}. "
      f"Listed but read as numbered: {', '.join(f'`{k}`' for k in contradicted) or 'none'}.\n")
    p("## Every set read\n")
    p("| Set | Name | Type | Why read | Printings | Copies | …numbered differently | Reads: own / source / same number / both / neither | Verdict | Listed |")
    p("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    order = sorted(why, key=lambda k: ({"renumbered": 0, "unconfirmed": 1, "undecided, no look-alike": 2, "undecided, old frame": 3, "as numbered": 4}[v.get(k, ("undecided, old frame",))[0]],
                                        {"listed": 0, "candidate": 1, "control": 2}[why[k]], k))
    for k in order:
        s = stats[k]
        vv, c = v.get(k, ("undecided, old frame", {}))
        p(f"| `{k}` | {s['set_name']} | {s['set_type']} | {why[k]} | {s['printings']} | {s['copy_share']:.0%} | "
          f"{s['renumbered_share']:.0%} | {c.get('own', 0)} / {c.get('source', 0)} / {c.get('same number', 0)} / "
          f"{c.get('both', 0)} / {c.get('neither', 0)} | **{vv}** | {'yes' if k in listed else ''} |")
    p("\n## Does each frame print a set code?\n")
    p("Among cards whose own number was read, how often their set code was read beside it. A frame outside "
      f"`SET_CODE_FRAMES` ({', '.join(recog.SET_CODE_FRAMES)}) should be near 0 % (a code read there is chance). {tag_o}\n")
    p("| Frame | In SET_CODE_FRAMES | Cards read | Number read | …set code read too |\n| --- | --- | --- | --- | --- |")
    fr = collections.defaultdict(collections.Counter)
    for r in reads:
        if r.get("fetched"):
            fr[r["frame"]]["n"] += 1
            if r["own_score"]:
                fr[r["frame"]]["num"] += 1
                fr[r["frame"]]["code"] += r["code_read"]
    for k in sorted(fr):
        c = fr[k]
        share = f"{c['code']} ({c['code'] / c['num']:.0%})" if c["num"] else "–"
        p(f"| {k} | {'yes' if k in recog.SET_CODE_FRAMES else 'no'} | {c['n']} | {c['num']} | {share} |")
    p("\n## Reads that found the source's line\n")
    p("| Set | Scryfall number | Source | OCR text |\n| --- | --- | --- | --- |")
    for r in [r for r in reads if r.get("kind") == "source"][:60]:
        p(f"| `{r['set']}` | {r['number']} | {r['source']} | `{r['text']}` |")
    (data / "verdicts.json").write_text(json.dumps({"renumbered": renum, "unconfirmed": unconf, "missing": missing, "contradicted": contradicted,
                                                    "bulk_file": info["bulk_file"], "listed": sorted(listed), "cards": len(reads),
                                                    "fetched": sum(r["fetched"] for r in reads), "verdicts": v}, indent=1))
    if a.check and missing:
        print(f"\nFAIL: renumbered or unconfirmed modern-frame sets missing from recog.RENUMBERED_SETS: {missing}", file=sys.stderr)
        sys.exit(1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    x = sub.add_parser("fields"); x.add_argument("--out", required=True); x.add_argument("--tmp", default="/tmp"); x.set_defaults(fn=cmd_fields)
    x = sub.add_parser("key"); x.add_argument("--data", required=True); x.set_defaults(fn=cmd_key)
    x = sub.add_parser("ocr"); x.add_argument("--data", required=True); x.set_defaults(fn=cmd_ocr)
    x = sub.add_parser("report"); x.add_argument("--data", required=True); x.add_argument("--check", action="store_true"); x.set_defaults(fn=cmd_report)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
