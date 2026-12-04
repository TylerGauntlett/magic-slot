#!/usr/bin/env python3
"""Run the recognition prototype on real Scryfall card images (T-0058). Meant for GitHub Actions.

  real_eval.py sample --out DIR      download Default Cards, choose the sample, write DIR/sample.json + DIR/stats.json
  real_eval.py fetch  --data DIR     download the sample's images into DIR/normal and DIR/large (skips files present)
  real_eval.py eval   --data DIR     build the index, score degraded copies, print the results as markdown

Agent sessions cannot reach Scryfall; a CI runner can (`.github/workflows/vision-real.yml`).

Scryfall's rules this script follows [verified: https://scryfall.com/docs/api/rate-limits, 2026-12-04] and
[verified: https://scryfall.com/docs/api, 2026-12-04]:
  - "If you need to rapidly look up card names, prices, or resolve a large number of card images, you must use
    the bulk data files."  -> one request to api.scryfall.com (the bulk-data listing); every image address is
    read from the bulk file, none from the card API.
  - "The direct file origins located at *.scryfall.io do not have rate limits."  -> images and the bulk file
    come from there; a short pause is kept between files anyway.
  - "We encourage you to cache the data you download from Scryfall ... at least for 24 hours."  -> the
    workflow caches DIR; a re-run downloads nothing.
  - "It is not acceptable to ignore HTTP 429 responses."  -> a 429 stops the download at once.
  - The image rules ("Do not distort, skew, or stretch", "Do not blur, sharpen, desaturate, or color-shift")
    are about showing images to people. The degraded copies made here are scored in memory and never written
    to disk, uploaded or published; only numbers and card ids leave the runner.
"""
import argparse
import collections
import json
import os
import pathlib
import platform
import random
import resource
import statistics
import sys
import time

import cv2
import numpy as np

import recog
import synth

UA = "magic-slot-recognition-eval/0.1 (https://github.com/TylerGauntlett/magic-slot; task T-0058)"
BULK_LIST = "https://api.scryfall.com/bulk-data"           # address from Scryfall's bulk-data page
SEED = 58
BASICS = ["Plains", "Island", "Swamp", "Mountain", "Forest"]
OLD_FRAMES = ("1993", "1997")
DFC_LAYOUTS = ("transform", "modal_dfc")
# Not cards the machine files: oversized or not real Magic cards. [assumed] scope, see the finding.
SKIP_LAYOUTS = ("token", "double_faced_token", "emblem", "art_series", "planar", "scheme", "vanguard")
N_BASIC_EACH, N_OLD_NAMES, N_DFC_NAMES, CAP_PER_NAME, TARGET_PRINTINGS = 60, 150, 100, 12, 3200
PAUSE = 0.05                                               # seconds between image files


def maxrss_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


# ---------------------------------------------------------------- sample

def slim(card):
    """The fields kept from a card object, or None if the card is outside the test population."""
    if card.get("lang") != "en" or card.get("oversized") or card.get("layout") in SKIP_LAYOUTS:
        return None
    if "paper" not in card.get("games", []) or card.get("image_status") in ("missing", "placeholder"):
        return None
    faces = []
    if card.get("image_uris"):
        faces.append(card["image_uris"])
    else:
        faces = [f["image_uris"] for f in card.get("card_faces", []) if f.get("image_uris")]
    faces = [{"normal": f["normal"], "large": f["large"]} for f in faces if f.get("normal") and f.get("large")]
    if not faces:
        return None
    return {"id": card["id"], "name": card["name"], "set": card["set"], "collector_number": card["collector_number"],
            "frame": card.get("frame"), "layout": card.get("layout"), "released_at": card.get("released_at"),
            "image_status": card.get("image_status"), "faces": faces}


def cmd_sample(a):
    import requests
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept": "application/json"})
    r = s.get(BULK_LIST, timeout=60)                       # the only request to api.scryfall.com
    r.raise_for_status()
    listing = r.json()
    entry = next(e for e in listing.get("data", listing) if e.get("type") == "default_cards")
    print("bulk-data entry:", json.dumps(entry))
    # The documented field is download_uri; fall back to any file address on the *.scryfall.io origin.
    uri = entry.get("download_uri") or next(
        (v for v in entry.values() if isinstance(v, str) and ".scryfall.io/" in v), None)
    if not uri:
        sys.exit("no download address in the default_cards entry (printed above)")
    bulk = pathlib.Path(a.tmp) / "default-cards.json"
    t = time.perf_counter()
    with s.get(uri, stream=True, timeout=300) as resp:
        resp.raise_for_status()
        with open(bulk, "wb") as f:
            while True:                                    # raw bytes: the file may be gzip, read_bulk handles it
                chunk = resp.raw.read(1 << 20)
                if not chunk:
                    break
                f.write(chunk)
    t_dl = time.perf_counter() - t

    t = time.perf_counter()
    total, cards, where = 0, [], collections.Counter()
    for card in recog.read_bulk(str(bulk)):
        total += 1
        where["top-level image_uris" if card.get("image_uris") else
              "card_faces[].image_uris" if any(f.get("image_uris") for f in card.get("card_faces", [])) else "no image"] += 1
        c = slim(card)
        if c:
            cards.append(c)
    t_read = time.perf_counter() - t
    by_name = collections.defaultdict(list)
    for c in cards:
        by_name[c["name"]].append(c)
    for v in by_name.values():
        v.sort(key=lambda c: c["id"])
    n_print = {n: len(v) for n, v in by_name.items()}

    rng = random.Random(SEED)
    names = sorted(by_name)
    chosen = {}                                            # name -> stratum

    def take(pool, k, stratum):
        pool = [n for n in pool if n not in chosen]
        for n in rng.sample(pool, min(k, len(pool))):
            chosen[n] = stratum

    for n in BASICS:
        if n in by_name:
            chosen[n] = "basic land"
    take([n for n in names if any(c["frame"] in OLD_FRAMES for c in by_name[n])], N_OLD_NAMES, "has an old-frame printing")
    take([n for n in names if any(c["layout"] in DFC_LAYOUTS for c in by_name[n])], N_DFC_NAMES, "double-faced")
    sample = []
    for n, stratum in chosen.items():
        cap = N_BASIC_EACH if stratum == "basic land" else CAP_PER_NAME
        pick = by_name[n] if len(by_name[n]) <= cap else rng.sample(by_name[n], cap)
        sample += [dict(c, stratum=stratum) for c in pick]
    rest = [n for n in names if n not in chosen]
    rng.shuffle(rest)
    for n in rest:                                         # random names, with every printing (up to the cap)
        if len(sample) >= TARGET_PRINTINGS:
            break
        chosen[n] = "random"
        pick = by_name[n] if len(by_name[n]) <= CAP_PER_NAME else rng.sample(by_name[n], CAP_PER_NAME)
        sample += [dict(c, stratum="random") for c in pick]
    for c in sample:
        c["printings_of_name"] = n_print[c["name"]]

    stats = {
        "bulk_updated_at": entry.get("updated_at"), "bulk_bytes": bulk.stat().st_size, "bulk_uri_field": next(k for k, v in entry.items() if v == uri),
        "bulk_file": uri.rsplit("/", 1)[-1],
        "bulk_download_seconds": round(t_dl, 1), "bulk_read_seconds": round(t_read, 1),
        "bulk_read_peak_mb": round(maxrss_mb()), "objects": total, "image_location": dict(where),
        "eligible_printings": len(cards), "eligible_names": len(by_name),
        "printings_whose_name_has_reprints": sum(v for v in n_print.values() if v > 1),
        "names_with_reprints": sum(1 for v in n_print.values() if v > 1),
        "by_frame": dict(collections.Counter(c["frame"] for c in cards)),
        "double_faced_printings": sum(1 for c in cards if len(c["faces"]) > 1),
        "max_printings_of_one_name": max(n_print.values()),
        "sample_printings": len(sample), "sample_names": len(chosen),
        "sample_images": sum(len(c["faces"]) for c in sample),
    }
    (out / "sample.json").write_text(json.dumps(sample))
    (out / "stats.json").write_text(json.dumps(stats, indent=1))
    bulk.unlink()
    print(json.dumps(stats, indent=1))


# ---------------------------------------------------------------- fetch

def face_file(c, i):
    return c["id"] + ("" if i == 0 else "_b%d" % i) + ".jpg"


def cmd_fetch(a):
    import requests
    data = pathlib.Path(a.data)
    sample = json.loads((data / "sample.json").read_text())
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept": "image/jpeg,*/*"})
    got = skipped = failed = nbytes = 0
    t0 = time.perf_counter()
    for size in ("normal", "large"):
        (data / size).mkdir(exist_ok=True)
        for c in sample:
            for i, f in enumerate(c["faces"]):
                path = data / size / face_file(c, i)
                if path.exists() and path.stat().st_size > 0:
                    skipped += 1
                    continue
                url = f[size]
                if ".scryfall.io/" not in url:             # only the unlimited file origin is fetched
                    failed += 1
                    continue
                for attempt in range(3):
                    r = s.get(url, timeout=60)
                    if r.status_code == 429:
                        sys.exit("HTTP 429 from Scryfall: stopping, as their rules require. Re-run later; the cache keeps progress.")
                    if r.status_code == 200 and r.content:
                        path.write_bytes(r.content)
                        got += 1
                        nbytes += len(r.content)
                        break
                    time.sleep(2 * (attempt + 1))
                else:
                    failed += 1
                time.sleep(PAUSE)
    info = {"downloaded": got, "already_cached": skipped, "failed": failed, "megabytes": round(nbytes / 1e6),
            "seconds": round(time.perf_counter() - t0)}
    if got:
        (data / "fetch.json").write_text(json.dumps(info))
    print(json.dumps(info))


# ---------------------------------------------------------------- eval

def pct(a, b):
    return "—" if not b else f"{100 * a / b:.1f} %"


class Tally:
    def __init__(self):
        self.n = self.name = self.exact = self.conf = self.conf_wrong = self.conf_wrong_name = self.none = 0

    def add(self, res, truth):
        right = res.card_id == truth["id"]
        self.n += 1
        self.name += res.name == truth["name"]
        self.exact += right
        self.conf += res.confident
        self.conf_wrong += res.confident and not right
        self.conf_wrong_name += res.confident and res.name != truth["name"]
        self.none += res.card_id is None

    def row(self, label):
        return (f"| {label} | {self.n} | {pct(self.name, self.n)} | {pct(self.exact, self.n)} | {self.conf} | "
                f"{self.conf_wrong} | {self.conf_wrong_name} | {self.n - self.conf} |")


HEAD = ("| {} | Photos | Name right | Exact printing right | Reported confident | Confident and wrong printing | "
        "…of which wrong card name | Sent to review |\n| --- | --- | --- | --- | --- | --- | --- | --- |")


def reprint_bucket(n):
    return "1 printing" if n == 1 else "2–5 printings" if n <= 5 else "6–20 printings" if n <= 20 else "more than 20 printings"


def cmd_eval(a):
    data = pathlib.Path(a.data)
    sample = json.loads((data / "sample.json").read_text())
    stats = json.loads((data / "stats.json").read_text())
    fetch = json.loads((data / "fetch.json").read_text()) if (data / "fetch.json").exists() else {}
    out = print

    # index: one row per face
    rows, hashes, missing, t = [], [], 0, time.perf_counter()
    for c in sample:
        for i in range(len(c["faces"])):
            img = cv2.imread(str(data / "normal" / face_file(c, i)))
            if img is None or not (data / "large" / face_file(c, i)).exists():
                missing += 1
                continue
            if img.shape[:2] != (recog.CANON_H, recog.CANON_W):
                img = cv2.resize(img, (recog.CANON_W, recog.CANON_H), interpolation=cv2.INTER_AREA)
            rows.append(dict(c, face=i, faces=None))
            hashes.append(recog.hash_card(img))
    per_ref = (time.perf_counter() - t) / max(1, len(rows))
    index = recog.Index(rows, hashes)
    rss_index = maxrss_mb()

    # how close do different cards sit in hash space?
    nearest_other = []
    names = np.array([r["name"] for r in rows])
    for i in range(len(rows)):
        d = recog.hamming(index.hashes[i], index.hashes)
        d[names == names[i]] = 999
        nearest_other.append(int(d.min()))
    nearest_other = np.array(nearest_other)

    def run(level, n, seed, use_ocr=True, background=110):
        rng = np.random.default_rng(seed)
        order = rng.permutation(len(rows))[:n]
        tall = collections.defaultdict(Tally)
        times, stages, reasons, wrong = [], collections.defaultdict(list), collections.Counter(), []
        for i in order:
            r = rows[i]
            large = cv2.imread(str(data / "large" / face_file(r, r["face"])))
            master = cv2.resize(large, (synth.MW, synth.MH), interpolation=cv2.INTER_CUBIC)
            photo = synth.photograph(master, level, rng, background=background)
            t = time.perf_counter()
            res = index.identify(photo, use_ocr=use_ocr)
            times.append(time.perf_counter() - t)
            for k, v in res.timings.items():
                stages[k].append(v)
            keys = ["all", "stratum: " + r["stratum"], "frame: " + str(r["frame"]),
                    "reprints: " + reprint_bucket(r["printings_of_name"]),
                    "face: " + ("back" if r["face"] else "front") if r["stratum"] == "double-faced" else None,
                    "scan: " + str(r["image_status"])]
            for k in keys:
                if k:
                    tall[k].add(res, r)
            reasons[(res.confident, res.reason)] += 1
            if res.confident and res.card_id != r["id"]:
                g = next((x for x in rows if x["id"] == res.card_id), {})
                wrong.append((r, g, res))
        return dict(tall=tall, times=times, stages=stages, reasons=reasons, wrong=wrong)

    n_main = min(a.n, len(rows))
    n_side = min(max(50, a.n // 3), len(rows))
    exp = run("expected", n_main, seed=10)

    run_url = ""
    if os.environ.get("GITHUB_RUN_ID"):
        run_url = f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
    tag = f"[verified: {run_url or 'local run'}, {time.strftime('%Y-%m-%d', time.gmtime())}]"

    out("# Recognition prototype — results on real Scryfall card images\n")
    out("Generated by `software/recognition/real_eval.py eval` in the `vision-real` workflow (T-0058). Do not edit by hand.")
    out(f"Run: {run_url or 'local run, not CI'} · commit `{os.environ.get('GITHUB_SHA', 'unknown')[:10]}`. "
        f"Every figure below is from that run: {tag}.\n")
    out("**What this is:** reference images are Scryfall's 488 × 680 \"normal\" JPGs; each test \"photo\" is the *same "
        "printing's* 672 × 936 \"large\" JPG, enlarged, placed on a grey background, rotated, blurred, lit unevenly and "
        "re-compressed by `synth.photograph`. **It is not a photograph of a physical card** (that is B-001), and the "
        "index holds a sample, not all printings — both make these figures optimistic for name matching. The photo "
        "detail is about 10.6 px per mm against about 31 planned for the camera (ADR-0006), which is pessimistic for "
        "reading the collector line. Results on drawn stand-in cards (T-0017) are in `RESULTS-synthetic.md`.\n")

    out("## What Scryfall's Default Cards file holds\n")
    out(f"File `{stats['bulk_file']}` (listed under `{stats['bulk_uri_field']}`, updated {stats['bulk_updated_at']}): "
        f"{stats['bulk_bytes'] / 1e6:.0f} MB as downloaded, {stats['objects']:,} card objects. "
        f"Images sit in: {', '.join(f'{k}: {v:,}' for k, v in sorted(stats['image_location'].items()))}.")
    out(f"Test population (English, printed on paper, has a real image, not a token, emblem, art card or oversized card): "
        f"**{stats['eligible_printings']:,} printings of {stats['eligible_names']:,} card names**. "
        f"{pct(stats['printings_whose_name_has_reprints'], stats['eligible_printings'])} of printings belong to a name printed "
        f"more than once ({stats['names_with_reprints']:,} names); the most-printed name has {stats['max_printings_of_one_name']:,}. "
        f"{stats['double_faced_printings']:,} printings carry an image per face.")
    out("Printings by frame: " + ", ".join(f"{k}: {v:,}" for k, v in sorted(stats["by_frame"].items(), key=lambda kv: str(kv[0]))) + ".\n")

    out("## The sample\n")
    out(f"{stats['sample_printings']:,} printings of {stats['sample_names']:,} names ({stats['sample_images']:,} face images; "
        f"{len(rows):,} indexed, {missing} without a usable image), chosen with seed {SEED}: the five basic lands "
        f"({N_BASIC_EACH} printings each), {N_OLD_NAMES} names with a 1993 or 1997-frame printing, {N_DFC_NAMES} double-faced names, "
        f"and random names up to {TARGET_PRINTINGS:,} printings. Every printing of a chosen name is included, up to "
        f"{CAP_PER_NAME} per name ({N_BASIC_EACH} for a basic land), so \"this name has reprints\" is true in the index whenever it is true in Magic.")
    if fetch:
        out(f"Download: {fetch['downloaded']:,} image files, {fetch['megabytes']:,} MB, {fetch['seconds']:,} s, {fetch['failed']} failed; "
            "then cached by the workflow.")
    c = collections.Counter(r["stratum"] for r in rows)
    out("Index rows by group: " + ", ".join(f"{k}: {v:,}" for k, v in sorted(c.items())) + ".\n")

    out("## Accuracy\n")
    out(HEAD.format("Scenario"))
    out(exp["tall"]["all"].row("expected, grey background, hash + OCR"))
    sys.stdout.flush()
    side = {}
    for label, kw in (("clean, grey background, hash + OCR", dict(level="clean", seed=11)),
                      ("harsh, grey background, hash + OCR", dict(level="harsh", seed=12)),
                      ("expected, hash only (no OCR)", dict(level="expected", seed=13, use_ocr=False)),
                      ("expected, matte black background", dict(level="expected", seed=14, background=20))):
        side[label] = run(n=n_side, **kw)
        out(side[label]["tall"]["all"].row(label))
        sys.stdout.flush()
    out("\n\"Name right\" and \"exact printing right\" count the best guess whether or not it was reported confident. "
        "\"Confident and wrong printing\" is what would corrupt the catalog. Degradation levels are those of "
        "`RESULTS-synthetic.md` (expected: ±4°, ±5 mm, mild blur, glare, noise).\n")

    out("### Expected conditions, by kind of card\n")
    out(HEAD.format("Group"))
    for k in sorted(k for k in exp["tall"] if k != "all"):
        out(exp["tall"][k].row(k))

    out("\n### Why cards were or were not trusted (expected conditions)\n")
    out("| Reported | Reason | Photos |\n| --- | --- | --- |")
    for (conf, reason), n in exp["reasons"].most_common():
        out(f"| {'confident' if conf else 'review'} | {reason or '(none)'} | {n} |")

    allwrong = exp["wrong"] + [w for s in side.values() for w in s["wrong"]]
    out(f"\n### Confident and wrong, all scenarios: {len(allwrong)} (first 25)\n")
    if allwrong:
        import re
        kinds = collections.Counter()
        for r, g, res in allwrong:
            mine = {x.lstrip("0") or "0" for x in re.findall(r"\d+", r["collector_number"])}
            theirs = (re.sub(r"\D", "", g.get("collector_number", "")).lstrip("0") or "0")
            twin = theirs in mine
            kinds[("same number as the true printing" if twin else "a different number, read from noise")
                  + ("; set code also matched" if res.reason == "collector line read" else "; set code not read")] += 1
        out("Sorted by how the reported printing's collector number relates to the true printing's (Scryfall's "
            "number with letters removed, e.g. `77s` → 77, `CMR-3` → 3): "
            + "; ".join(f"**{v}** {k}" for k, v in kinds.most_common()) + ".\n")
        out("| True printing | Reported as | Hash distance | Reason | OCR text |\n| --- | --- | --- | --- | --- |")
        for r, g, res in allwrong[:25]:
            txt = " ".join(res.ocr_text.split())[:40].replace("|", "/")
            out(f"| {r['name']} ({r['set']} {r['collector_number']}, frame {r['frame']}) | "
                f"{g.get('name')} ({g.get('set')} {g.get('collector_number')}) | {res.distance} | {res.reason} | `{txt}` |")

    out("\n## How far apart different cards are\n")
    q = np.percentile(nearest_other, [0, 1, 5, 50])
    out(f"For each of the {len(rows):,} indexed images, the hash distance (of {recog.HASH_BITS} bits) to the nearest image of a "
        f"*different* card name: smallest {q[0]:.0f}, 1st percentile {q[1]:.0f}, 5th percentile {q[2]:.0f}, median {q[3]:.0f}. "
        f"{int((nearest_other <= recog.AMBIGUOUS_MARGIN).sum())} images have another name within {recog.AMBIGUOUS_MARGIN} bits "
        f"(the pipeline's ambiguity margin) and {int((nearest_other == 0).sum())} have an identical hash. "
        f"A full index is about {stats['eligible_printings'] / max(1, len(rows)):.0f} times larger, so these gaps shrink.\n")

    out("## Speed and memory\n")
    out(f"Machine: {"GitHub-hosted runner" if os.environ.get("GITHUB_ACTIONS") else "local machine"}, {platform.machine()}, {os.cpu_count()} CPUs, Python {platform.python_version()}, one process. "
        "**Not a Raspberry Pi.**\n")
    out("| Step | Mean | Slowest |\n| --- | --- | --- |")
    labels = {"locate": "Find the card outline", "hash": "Cut out, hash and search (4 hypotheses)",
              "ocr": "OCR of the collector line (tesseract started per card)"}
    for k in ("locate", "hash", "ocr"):
        v = exp["stages"].get(k, [0])
        out(f"| {labels[k]} | {1000 * statistics.mean(v):.0f} ms | {1000 * max(v):.0f} ms |")
    out(f"| **Whole identification, per card** | **{1000 * statistics.mean(exp['times']):.0f} ms** | **{1000 * max(exp['times']):.0f} ms** |")
    out(f"| Hashing one reference image when building the index (includes reading the JPG) | {1000 * per_ref:.1f} ms | |")
    table = np.random.default_rng(0).integers(0, 256, (stats["eligible_printings"], recog.HASH_BITS // 8), dtype=np.uint8)
    h = table[123].copy()
    t = time.perf_counter()
    for _ in range(20):
        recog.hamming(h, table)
    out(f"| One hash search against {len(table):,} hashes (random data, the size of a full index) | {1000 * (time.perf_counter() - t) / 20:.1f} ms | |")
    del table
    out(f"\nMemory (peak resident size of the process): {rss_index:.0f} MB after building the {len(rows):,}-row index; "
        f"{maxrss_mb():.0f} MB at the end of the whole evaluation, which also draws the test photos and holds the "
        f"{stats['eligible_printings']:,}-row timing table. Hashes for a full index: "
        f"{stats['eligible_printings'] * recog.HASH_BITS // 8 / 1e6:.1f} MB.")
    out(f"Reading the real Default Cards file one card at a time (`recog.read_bulk`) took {stats['bulk_read_seconds']} s; "
        f"that process peaked at {stats['bulk_read_peak_mb']} MB while also keeping a slim record of every eligible printing.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sample"); s.add_argument("--out", required=True); s.add_argument("--tmp", default="/tmp"); s.set_defaults(fn=cmd_sample)
    f = sub.add_parser("fetch"); f.add_argument("--data", required=True); f.set_defaults(fn=cmd_fetch)
    e = sub.add_parser("eval"); e.add_argument("--data", required=True); e.add_argument("--n", type=int, default=1200); e.set_defaults(fn=cmd_eval)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
