#!/usr/bin/env python3
"""Run the recognition prototype on real Scryfall card images (T-0058). Meant for GitHub Actions.

  real_eval.py sample --out DIR      download Default Cards, choose the sample, write DIR/sample.json + DIR/stats.json
  real_eval.py fetch  --data DIR     download the sample's images into DIR/normal and DIR/large (skips files present)
  real_eval.py annotate --data DIR --out DIR2   download Default Cards again and write DIR2/extra.json: the fields
                                     the printing rule needs (promo, promo_types, variation, set_type) for the sample,
                                     and how the rule groups every eligible printing (T-0073)
  real_eval.py eval   --data DIR     build the index, score degraded copies, print the results as markdown. With
                                     --check, exit 1 when an answer the pipeline's own rule reports as certain is
                                     wrong or nothing was scored (T-0455)
  real_eval.py camera --data DIR     the same cards photographed by the station camera model (simulation/camera,
                                     T-0042) and by synth.photograph at clean / expected / harsh, plus a tilt sweep
                                     (T-0160); degraded photos exist only in memory. With --check, exit 1
                                     when a certain answer is wrong or nothing was scored (T-0221)
  real_eval.py bowed --data DIR      the same cards held in the photo station flat and bowed by the pick head (T-0508)
  real_eval.py calibration --data DIR   sets of five cards given to the camera's calibration: how many are refused, how
                                     far off the place is, and whether a card out of place is refused (T-0548)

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
import re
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
    """Peak resident size of this process in MB: VmHWM from /proc/self/status, which starts afresh when the program
    starts. getrusage's ru_maxrss carries the parent's peak across fork and exec (T-0074 read a parent's 435 MB that
    way), so it is only the fallback where there is no /proc (T-0185)."""
    try:
        for line in pathlib.Path("/proc/self/status").read_text().splitlines():
            if line.startswith("VmHWM:"):
                return int(line.split()[1]) / 1024
    except OSError:
        pass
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
            "image_status": card.get("image_status"), "faces": faces, **line_fields(card)}


def line_fields(card):
    """The fields recog.printed_line reads beyond set, collector_number and frame (T-0073)."""
    return {"promo": bool(card.get("promo")), "promo_types": card.get("promo_types") or [],
            "variation": bool(card.get("variation")), "set_type": card.get("set_type")}


def download_bulk(tmp):
    """One request to api.scryfall.com for the listing, then the Default Cards file from *.scryfall.io."""
    import requests
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept": "application/json"})
    r = s.get(BULK_LIST, timeout=60)                       # the only request to api.scryfall.com
    r.raise_for_status()
    listing = r.json()
    entry = next(e for e in listing.get("data", listing) if e.get("type") == "default_cards")
    print("bulk-data entry:", json.dumps(entry), file=sys.stderr)
    # The documented field is download_uri; fall back to any file address on the *.scryfall.io origin.
    uri = entry.get("download_uri") or next(
        (v for v in entry.values() if isinstance(v, str) and ".scryfall.io/" in v), None)
    if not uri:
        sys.exit("no download address in the default_cards entry (printed above)")
    bulk = pathlib.Path(tmp) / "default-cards.json"
    t = time.perf_counter()
    with s.get(uri, stream=True, timeout=300) as resp:
        resp.raise_for_status()
        with open(bulk, "wb") as f:
            while True:                                    # raw bytes: the file may be gzip, read_bulk handles it
                chunk = resp.raw.read(1 << 20)
                if not chunk:
                    break
                f.write(chunk)
    return entry, uri, bulk, time.perf_counter() - t


def cmd_sample(a):
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    entry, uri, bulk, t_dl = download_bulk(a.tmp)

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


# ---------------------------------------------------------------- annotate (T-0073)

def line_census(cards):
    """Apply the printed-line rule to every eligible printing: who has a rival that could print the same line?"""
    by_name = collections.defaultdict(list)
    for c in cards:
        by_name[c["name"]].append(c)
    n = collections.Counter()
    rival_promo, rival_set, rival_set_type = collections.Counter(), collections.Counter(), collections.Counter()
    for group in by_name.values():
        lines = [recog.printed_line(c) for c in group]
        for i, (c, li) in enumerate(zip(group, lines)):
            n["printings"] += 1
            n["plain"] += li.plain
            n["line unknown (renumbered set or no digits)"] += li.number is None
            if len(group) == 1:
                n["only printing of its name"] += 1
                continue
            rivals = sum(1 for k, lk in enumerate(lines) if k != i and not recog.lines_differ(li, lk))
            if not li.sets:
                n["reprinted name, frame prints no set code"] += 1
                n["...of which a rival could print the same number"] += rivals > 0
                continue
            if rivals:
                n["reprinted name, modern frame, a rival could print the same line"] += 1
                for t in c["promo_types"] or ["(none)"]:
                    rival_promo[t] += 1
                rival_set[c["set"]] += 1
                rival_set_type[str(c["set_type"])] += 1
            else:
                n["reprinted name, modern frame, line is its own"] += 1
    return {"counts": dict(n), "rival_by_promo_type": rival_promo.most_common(15),
            "rival_by_set": rival_set.most_common(15), "rival_by_set_type": rival_set_type.most_common(10)}


def cmd_annotate(a):
    data, out = pathlib.Path(a.data), pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    want = {c["id"] for c in json.loads((data / "sample.json").read_text())}
    entry, uri, bulk, t_dl = download_bulk(a.tmp)
    extra, cards, promo_types, set_types = {}, [], collections.Counter(), collections.Counter()
    for card in recog.read_bulk(str(bulk)):
        if card["id"] in want:
            extra[card["id"]] = line_fields(card)
        c = slim(card)
        if c:
            c.pop("faces")
            cards.append(c)
            set_types[str(c["set_type"])] += 1
            for t in c["promo_types"]:
                promo_types[t] += 1
    bulk.unlink()
    census = line_census(cards)
    info = {"bulk_file": uri.rsplit("/", 1)[-1], "bulk_updated_at": entry.get("updated_at"),
            "sample_ids": len(want), "sample_ids_found": len(extra), "eligible_printings": len(cards),
            "promo_types": promo_types.most_common(40), "set_types": set_types.most_common(30), "census": census}
    (out / "extra.json").write_text(json.dumps({"info": info, "cards": extra}))
    (out / "census.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info, indent=1))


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
        self.named = self.named_wrong = self.named_review = self.in_cands = 0
        self.sizes = collections.Counter()

    def add(self, res, truth):
        right = res.card_id == truth["id"]
        self.n += 1
        self.name += res.name == truth["name"]
        self.exact += right
        self.conf += res.confident
        self.conf_wrong += res.confident and not right
        self.conf_wrong_name += res.confident and res.name != truth["name"]
        self.none += res.card_id is None
        self.named += res.name_confident
        self.named_wrong += res.name_confident and res.name != truth["name"]
        if res.name_confident and not res.confident:          # "name certain, printing one of these ids"
            self.named_review += 1
            self.in_cands += truth["id"] in res.candidates
            k = len(res.candidates)
            self.sizes["2" if k == 2 else "3–5" if k <= 5 else "6–12" if k <= 12 else "more than 12"] += 1

    def row(self, label):
        return (f"| {label} | {self.n} | {pct(self.name, self.n)} | {pct(self.exact, self.n)} | {self.conf} | "
                f"{self.conf_wrong} | {self.conf_wrong_name} | {self.n - self.conf} |")


RULES = ("honest", "number", "legacy")       # the first is the pipeline's default and fills the main tables
RULE_LABEL = {"honest": "T-0073: whole line read, and no look-alike printing prints it",
              "number": "T-0073, but a collector number without its set code is enough",
              "legacy": "before (T-0017 rule, as measured in T-0058)"}

HEAD = ("| {} | Photos | Name right | Exact printing right | Reported confident | Confident and wrong printing | "
        "…of which wrong card name | Sent to review |\n| --- | --- | --- | --- | --- | --- | --- | --- |")


# The scenarios `eval` scores, in the report's order; the first has --n photos, the others a third of that.
EVAL_RUNS = (("expected, grey background, hash + OCR", dict(level="expected", seed=10)),
             ("clean, grey background, hash + OCR", dict(level="clean", seed=11)),
             ("harsh, grey background, hash + OCR", dict(level="harsh", seed=12)),
             ("expected, hash only (no OCR)", dict(level="expected", seed=13, use_ocr=False)),
             ("expected, matte black background", dict(level="expected", seed=14, background=20)))


def tally_faults(label, t):
    """What is wrong with one row of a report: no photos, or an answer reported as certain that is wrong (TH-R1a, TH-R1b)."""
    if not t or not t.n:
        return [f"{label}: no photo was scored"]
    faults = []
    if t.conf_wrong:
        faults.append(f"{label}: {t.conf_wrong} of {t.n} photos confident and wrong (TH-R1b), "
                      f"{t.conf_wrong_name} of them the wrong card name (TH-R1a)")
    if t.named_wrong:
        faults.append(f"{label}: {t.named_wrong} of {t.n} photos with a wrong card name reported as certain (TH-R1a)")
    return faults


def eval_faults(runs):
    """Why the `eval` run must not be green (T-0455); an empty list when it may be. `runs` is {scenario: {rule: {group:
    Tally}}}. Only the pipeline's own rule, RULES[0], is held to 0: the others are there to be compared with it."""
    own = {label: runs.get(label, {}).get(RULES[0], {}).get("all") for label, _ in EVAL_RUNS}
    faults = [f for label, t in own.items() for f in tally_faults(label, t)]
    if not faults and not any(t.conf for t in own.values()):
        faults.append("no photo in any scenario was reported confident, so 0 confident and wrong shows nothing")
    return faults


def exit_on(faults):
    """Under --check, after the report: one GitHub error line per fault, and exit 1."""
    if faults:
        sys.stdout.flush()
        sys.exit("\n".join("::error::" + f for f in faults))


def reprint_bucket(n):
    return "1 printing" if n == 1 else "2–5 printings" if n <= 5 else "6–20 printings" if n <= 20 else "more than 20 printings"


def load_sample(data, extra_dir):
    """The cached sample with the printing rule's fields merged in. Returns (sample, stats, extra, n_extra)."""
    sample = json.loads((data / "sample.json").read_text())
    stats = json.loads((data / "stats.json").read_text())
    extra = json.loads(pathlib.Path(extra_dir, "extra.json").read_text()) if extra_dir else {"cards": {}, "info": None}
    n_extra = 0
    for c in sample:                                       # samples cached before T-0073 lack these fields
        if c["id"] in extra["cards"]:
            c.update(extra["cards"][c["id"]])
            n_extra += 1
    return sample, stats, extra, n_extra


def build_index(data, sample):
    """One index row per face with a usable image. Returns (rows, index, missing, seconds per reference)."""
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
    return rows, recog.Index(rows, hashes), missing, per_ref


def cmd_eval(a):
    data = pathlib.Path(a.data)
    sample, stats, extra, n_extra = load_sample(data, a.extra)
    have_fields = sum(1 for c in sample if "promo_types" in c)
    fetch = json.loads((data / "fetch.json").read_text()) if (data / "fetch.json").exists() else {}
    out = print

    # index: one row per face
    rows, index, missing, per_ref = build_index(data, sample)
    rss_index = maxrss_mb()

    # how close do different cards sit in hash space?
    nearest_other = []
    names = np.array([r["name"] for r in rows])
    for i in range(len(rows)):
        d = recog.hamming(index.hashes[i], index.hashes)
        d[names == names[i]] = 999
        nearest_other.append(int(d.min()))
    nearest_other = np.array(nearest_other)

    by_id = {}
    for x in rows:
        by_id.setdefault(x["id"], x)

    def run(level, n, seed, use_ocr=True, background=110):
        """Photograph n sample cards, measure each once, and decide under every rule in RULES."""
        rng = np.random.default_rng(seed)
        order = rng.permutation(len(rows))[:n]
        tall = {rule: collections.defaultdict(Tally) for rule in RULES}
        reasons = {rule: collections.Counter() for rule in RULES}
        wrong = {rule: [] for rule in RULES}
        times, stages = [], collections.defaultdict(list)
        for i in order:
            r = rows[i]
            large = cv2.imread(str(data / "large" / face_file(r, r["face"])))
            master = cv2.resize(large, (synth.MW, synth.MH), interpolation=cv2.INTER_CUBIC)
            photo = synth.photograph(master, level, rng, background=background)
            t = time.perf_counter()
            ev = index.measure(photo, use_ocr=use_ocr)
            first = index.decide(ev, RULES[0])
            times.append(time.perf_counter() - t)
            for k, v in ev.timings.items():
                stages[k].append(v)
            keys = ["all", "stratum: " + r["stratum"], "frame: " + str(r["frame"]),
                    "reprints: " + reprint_bucket(r["printings_of_name"]),
                    "face: " + ("back" if r["face"] else "front") if r["stratum"] == "double-faced" else None,
                    "scan: " + str(r["image_status"])]
            for rule in RULES:
                res = first if rule == RULES[0] else index.decide(ev, rule)
                for k in keys:
                    if k:
                        tall[rule][k].add(res, r)
                reasons[rule][(res.confident, res.reason)] += 1
                if res.confident and res.card_id != r["id"]:
                    wrong[rule].append((r, by_id.get(res.card_id, {}), res))
        return dict(tall=tall, times=times, stages=stages, reasons=reasons, wrong=wrong, n=len(order))

    n_main = min(a.n, len(rows))
    n_side = min(max(50, a.n // 3), len(rows))
    first_label, first_kw = EVAL_RUNS[0]
    exp = run(n=n_main, **first_kw)

    run_url = ""
    if os.environ.get("GITHUB_RUN_ID"):
        run_url = f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
    tag = f"[verified: {run_url or 'local run'}, {time.strftime('%Y-%m-%d', time.gmtime())}]"

    out("# Recognition prototype — results on real Scryfall card images\n")
    out("Generated by `software/recognition/real_eval.py eval` in the `vision-real` workflow (T-0058; printing rule of T-0073). Do not edit by hand.")
    out(f"Run: {run_url or 'local run, not CI'} · commit `{os.environ.get('GITHUB_SHA', 'unknown')[:10]}`. "
        f"Every figure below is from that run: {tag}.\n")
    out("**What this is:** reference images are Scryfall's 488 × 680 \"normal\" JPGs; each test \"photo\" is the *same "
        "printing's* 672 × 936 \"large\" JPG, enlarged, placed on a grey background, rotated, blurred, lit unevenly and "
        "re-compressed by `synth.photograph`. **It is not a photograph of a physical card** (that is B-001), and the "
        "index holds a sample, not all printings — both make these figures optimistic for name matching. The photo "
        "detail is about 10.6 px per mm against about 31 planned for the camera (ADR-0006), which is pessimistic for "
        "reading the collector line. Results on drawn stand-in cards (T-0017) are in `RESULTS-synthetic.md`.\n")
    # Figures from other runs, each with its own tag (kept here so a regeneration keeps the pointer: T-0185).
    out("**Full-size index (T-0074, T-0185):** every one of the 102,848 printed faces hashed, with no cap on printings per "
        "name: `RESULTS-full-index.md` [verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/47404038115, 2026-12-04]. "
        "Against it, as published in the release `index-20261204`, 786 of 1,500 test photos (52.4 %) go to review and none "
        "is confident and wrong, by name or printing: `RESULTS-full-index-photos.md` "
        "[verified: https://github.com/TylerGauntlett/magic-slot/actions/runs/48576770395, 2026-12-10].\n")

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

    info = extra.get("info")
    out("## The printing rule (T-0073)\n")
    out("Scryfall's `collector_number` and `set` are labels, not always what the card prints: a prerelease card is "
        "`pxln 243s` and prints `243/279 XLN`; a card from The List is `plst MM3-75` and prints `075/249 MM3`. "
        "`recog.printed_line` derives the printed line from `collector_number`, `set`, `frame`, `promo`, `promo_types`, "
        "`variation` and `set_type` (the rule is its docstring). The printing is reported as certain only when the whole "
        "line was read, it belongs to a printing that also looks like the photo, and no other printing that looks like "
        "the photo could print the same line. Otherwise the result is \"name certain, printing one of these ids\".\n")
    out(f"Of the sample's {len(sample):,} printings, {have_fields:,} carry the promo fields ({n_extra:,} added by the "
        "`annotate` step from a fresh copy of Default Cards). A printing without them is treated as ordinary.")
    if info:
        c = info["census"]["counts"]
        tot = c["printings"]
        out(f"\nThe rule applied to **every** eligible printing in `{info['bulk_file']}` ({tot:,}), before any photo is taken — "
            "what reading the line perfectly could settle:\n")
        out("| Printings | Count | Share |\n| --- | --- | --- |")
        for k in ("only printing of its name", "reprinted name, modern frame, line is its own",
                  "reprinted name, modern frame, a rival could print the same line",
                  "reprinted name, frame prints no set code", "...of which a rival could print the same number",
                  "line unknown (renumbered set or no digits)", "plain"):
            out(f"| {k} | {c.get(k, 0):,} | {pct(c.get(k, 0), tot)} |")
        out("\n\"Rival\" here ignores the picture; in the pipeline a rival counts only if it also looks like the photo. "
            "\"Plain\" = no promo flag, no promo type, digits-only number, not a promo or memorabilia set.")
        out("Printings with a rival, by `promo_types` (a printing can have several): "
            + ", ".join(f"{k}: {v:,}" for k, v in info["census"]["rival_by_promo_type"]) + ".")
        out("By set: " + ", ".join(f"{k}: {v:,}" for k, v in info["census"]["rival_by_set"]) + ".")
        out("By set type: " + ", ".join(f"{k}: {v:,}" for k, v in info["census"]["rival_by_set_type"]) + ".\n")

    out("## Accuracy\n")
    out(f"Decision rule: {RULE_LABEL[RULES[0]]}.\n")
    out(HEAD.format("Scenario"))
    out(exp["tall"][RULES[0]]["all"].row(first_label))
    sys.stdout.flush()
    runs = {first_label: exp}
    for label, kw in EVAL_RUNS[1:]:
        runs[label] = run(n=n_side, **kw)
        out(runs[label]["tall"][RULES[0]]["all"].row(label))
        sys.stdout.flush()
    out("\n\"Name right\" and \"exact printing right\" count the best guess whether or not it was reported confident. "
        "\"Confident and wrong printing\" is what would corrupt the catalog. Degradation levels are those of "
        "`RESULTS-synthetic.md` (expected: ±4°, ±5 mm, mild blur, glare, noise).\n")

    out("### Before and after, on the same photos\n")
    out("Each photo was measured once (outline, hash, OCR) and then decided under each rule, so the rows of a "
        "scenario differ only in the decision.\n")
    out("| Scenario | Rule | Photos | Reported confident | Confident and wrong printing | …of which wrong card name | "
        "Sent to review | Review rate |\n| --- | --- | --- | --- | --- | --- | --- | --- |")
    for label, r in runs.items():
        for rule in ("legacy", "honest", "number"):
            t = r["tall"][rule]["all"]
            out(f"| {label} | {RULE_LABEL[rule]} | {t.n} | {t.conf} | {t.conf_wrong} | {t.conf_wrong_name} | "
                f"{t.n - t.conf} | {pct(t.n - t.conf, t.n)} |")

    out("\n### What a review item says (rule: " + RULES[0] + ")\n")
    out("A result that is not confident about the printing can still be certain of the name and list the printings "
        "it may be (`Result.name_confident`, `Result.candidates`).\n")
    out("| Scenario | Photos | Name reported certain | …of which wrong name | Name certain, printing open | "
        "…true printing is in the list | List of 2 | 3–5 | 6–12 | more than 12 | Name not certain |\n"
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for label, r in runs.items():
        t = r["tall"][RULES[0]]["all"]
        out(f"| {label} | {t.n} | {t.named} | {t.named_wrong} | {t.named_review} | {t.in_cands} | {t.sizes['2']} | "
            f"{t.sizes['3–5']} | {t.sizes['6–12']} | {t.sizes['more than 12']} | {t.n - t.named} |")

    out("\n### Expected conditions, by kind of card\n")
    out(HEAD.format("Group"))
    for k in sorted(k for k in exp["tall"][RULES[0]] if k != "all"):
        out(exp["tall"][RULES[0]][k].row(k))

    out("\n### Why cards were or were not trusted (expected conditions)\n")
    out("| Reported | Reason | Photos |\n| --- | --- | --- |")
    for (conf, reason), n in exp["reasons"][RULES[0]].most_common():
        out(f"| {'confident' if conf else 'review'} | {reason or '(none)'} | {n} |")

    def describe(c):
        if not c:
            return "?"
        tags = ", ".join(c.get("promo_types") or []) or ("promo" if c.get("promo") else "")
        return (f"{c.get('name')} ({c.get('set')} {c.get('collector_number')}, frame {c.get('frame')}, "
                f"{c.get('set_type')}{', ' + tags if tags else ''})")

    for rule in RULES:
        allwrong = [w for r in runs.values() for w in r["wrong"][rule]]
        total = sum(r["n"] for r in runs.values())
        limit = 25 if rule == "legacy" else 60
        out(f"\n### Confident and wrong, all scenarios, rule \"{rule}\": {len(allwrong)} of {total:,}"
            + (f" (first {limit})" if len(allwrong) > limit else "") + "\n")
        if not allwrong:
            out("None.")
            continue
        kinds = collections.Counter()
        for r, g, res in allwrong:
            if res.name != r["name"]:
                kinds["wrong card name"] += 1
            elif not recog.lines_differ(recog.printed_line(r), recog.printed_line(g)):
                kinds["the two printings print the same line by the rule (should not happen under T-0073 rules)"
                      if rule != "legacy" else "the two printings print the same line by the rule"] += 1
            elif recog.printed_line(r).number == recog.printed_line(g).number:
                kinds["same printed number, set codes taken as different"] += 1
            else:
                kinds["a different number: read from noise, or the rule derives the true printing's line wrongly"] += 1
        out("By cause: " + "; ".join(f"**{v}** {k}" for k, v in kinds.most_common()) + ".\n")
        out("| True printing | Reported as | Hash distance | Reason | OCR text |\n| --- | --- | --- | --- | --- |")
        for r, g, res in allwrong[:limit]:
            txt = " ".join(res.ocr_text.split())[:40].replace("|", "/")
            out(f"| {describe(r)} | {describe(g)} | {res.distance} | {res.reason} | `{txt}` |")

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
        v = exp["stages"].get(k) or [0]
        out(f"| {labels[k]} | {1000 * statistics.mean(v):.0f} ms | {1000 * max(v):.0f} ms |")
    out(f"| **Whole identification, per card** | **{1000 * statistics.mean(exp['times'] or [0]):.0f} ms** | **{1000 * max(exp['times'] or [0]):.0f} ms** |")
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
    if a.check:
        exit_on(eval_faults({label: r["tall"] for label, r in runs.items()}))


# ---------------------------------------------------------------- camera (T-0160)
#
# The same real cards photographed by the station camera model of T-0042 (`simulation/camera`), which places the
# card at the station's geometry, lights it with ADR-0006's strips (uneven light, glare once the card tilts),
# defocuses it by its height error and adds sensor noise. Each card is also photographed by `synth.photograph`, the
# photo model `eval` uses, so the two models are compared on the same cards at the same level.
# Every degradation value is [assumed] until B-001 fits it: the figures are "computed from [assumed]", never [measured].

CAMERA_DIR = pathlib.Path(__file__).resolve().parents[2] / "simulation" / "camera"
SOURCES = {"camera": "station camera (T-0042)", "synth": "photo model of T-0058 (`synth.photograph`)"}
LEVEL_NAMES = ("clean", "expected", "harsh")
CAMERA_SCALE = 0.5          # half-size frames, 15.75 px/mm: above the 7.6 px/mm of Scryfall's "large" scans
TILT_SWEEP = (0.0, 2.0, 4.0, 6.0)
# ADR-0013 Amendment 1 moved the strips in to ±29.9 mm, where their mirror image falls on a flat card, and takes the
# glare out with crossed polarisers. `simulation/camera` still draws ADR-0006's station (strips ±60 mm, 110 mm) and
# has no polarisers, so the nearest it can show of the amended station is its own light with the glare lobe off.
NO_GLARE = "camera, glare off"
NO_GLARE_LEVELS = ("expected", "harsh")


def _station():
    if str(CAMERA_DIR) not in sys.path:
        sys.path.insert(0, str(CAMERA_DIR))
    import camera
    return camera


def photograph_with(source, large_bgr, level, rng, scale=CAMERA_SCALE, overrides=None):
    """One test photo of a real card image. `source` is "camera" (the station model, `large_bgr` used as it is)
    or "synth" (T-0058's model, on the image enlarged to synth's master size as `eval` does)."""
    if source == "camera":
        cam = _station()
        deg = cam.LEVELS[level].replace(**(overrides or {}))
        img, _ = cam.photograph(large_bgr, deg, rng, scale=scale)
        return img
    if overrides:
        raise ValueError("overrides apply to the station camera only")
    master = cv2.resize(large_bgr, (synth.MW, synth.MH), interpolation=cv2.INTER_CUBIC)
    return synth.photograph(master, level, rng)


def score_one(index, large_bgr, source, level, seed, scale=CAMERA_SCALE, overrides=None, rule=RULES[0]):
    """Photograph one card and identify it. Returns (Result, seconds to make the photo, seconds to identify).
    The photo exists only in memory (C-35)."""
    rng = np.random.default_rng(seed)
    t0 = time.perf_counter()
    photo = photograph_with(source, large_bgr, level, rng, scale=scale, overrides=overrides)
    t1 = time.perf_counter()
    res = index.decide(index.measure(photo), rule)
    res.timings = {}                                   # keep the result small: it crosses a process boundary
    res.candidates = list(res.candidates)[:13]
    return res, t1 - t0, time.perf_counter() - t1


_WORK = {}                                             # filled before the pool forks; read by _job in each worker


def _job(job):
    key, i, source, level, overrides, seed = job
    r = _WORK["rows"][i]
    large = cv2.imread(str(_WORK["data"] / "large" / face_file(r, r["face"])))
    res, t_make, t_id = score_one(_WORK["index"], large, source, level, seed, _WORK["scale"], overrides)
    return key, i, res, t_make, t_id


def run_jobs(jobs, workers, progress_every=200):
    """Run the photo jobs, `workers` processes at a time, printing progress to stderr so a job that runs out of time
    still shows how far it got. OpenCV's own thread pool is switched off before the pool forks (a forked child that
    inherits a started OpenCV pool can hang, and the processes are the parallelism here), and tesseract is held to
    one thread per call."""
    cv2.setNumThreads(1)
    os.environ["OMP_THREAD_LIMIT"] = "1"
    t0, done, out = time.perf_counter(), 0, []

    def tick():
        if done % progress_every == 0 or done == len(jobs):
            print(f"camera: {done}/{len(jobs)} photos, {time.perf_counter() - t0:.0f} s", file=sys.stderr, flush=True)

    if workers <= 1:
        for j in jobs:
            out.append(_job(j)); done += 1; tick()
        return out
    import multiprocessing
    with multiprocessing.get_context("fork").Pool(workers) as pool:
        for r in pool.imap_unordered(_job, jobs, chunksize=4):
            out.append(r); done += 1; tick()
    return out


def cmd_camera(a):
    data = pathlib.Path(a.data)
    cv2.setNumThreads(1)                               # before any OpenCV call: see run_jobs
    sample, stats, extra, _ = load_sample(data, a.extra)
    t = time.perf_counter()
    rows, index, missing, _ = build_index(data, sample)
    t_index = time.perf_counter() - t
    _WORK.update(rows=rows, index=index, data=data, scale=a.scale)
    workers = a.workers or os.cpu_count() or 1

    # the same cards at every level and under both photo models, so rows differ only in how the photo was made;
    # each photo's random draw is seeded by (level, card), so a card gets the same pose under a level whatever the
    # pool's order
    order = np.random.default_rng(160).permutation(len(rows))
    main_cards, sweep_cards = order[:min(a.n, len(rows))], order[:min(a.n_sweep, len(rows))]
    jobs = []
    for li, level in enumerate(LEVEL_NAMES):
        for source in SOURCES:
            jobs += [((source, level), int(i), source, level, None, (160, li, int(i))) for i in main_cards]
    for level in NO_GLARE_LEVELS:
        li = LEVEL_NAMES.index(level)
        jobs += [((NO_GLARE, level), int(i), "camera", level, {"glare": 0.0}, (160, li, int(i))) for i in main_cards]
    if a.n_sweep:
        for tilt in TILT_SWEEP:
            jobs += [(("tilt", tilt), int(i), "camera", "expected", {"tilt_deg": tilt}, (161, int(10 * tilt), int(i)))
                     for i in sweep_cards]
    t = time.perf_counter()
    results = run_jobs(jobs, workers)
    wall = time.perf_counter() - t

    tall = collections.defaultdict(Tally)
    groups = collections.defaultdict(Tally)
    make, ident = collections.defaultdict(list), collections.defaultdict(list)
    wrong = collections.defaultdict(list)
    by_id = {}
    for x in rows:
        by_id.setdefault(x["id"], x)
    for key, i, res, t_make, t_id in results:
        r = rows[i]
        tall[key].add(res, r)
        make[key].append(t_make)
        ident[key].append(t_id)
        if key[0] == "camera":
            groups[(key[1], "stratum: " + r["stratum"])].add(res, r)
        if res.confident and res.card_id != r["id"]:
            wrong[key].append((r, by_id.get(res.card_id, {}), res))
    print(camera_report(tall, groups, make, ident, wrong, dict(
        rows=len(rows), missing=missing, n=len(main_cards), n_sweep=len(sweep_cards), workers=workers,
        wall=wall, t_index=t_index, scale=a.scale, bulk_file=stats.get("bulk_file"))))
    if a.check:
        exit_on(camera_faults(tall, bool(a.n_sweep)))


def camera_faults(tall, sweep=True):
    """Why the camera run must not be green (T-0221); an empty list when it may be. The rule is TH-R1a and TH-R1b at
    every level: nothing reported as certain is wrong. A run that scored nothing, or was certain of nothing, shows
    0 wrong as well, so those are faults too."""
    faults = []
    want = [(s, level) for level in LEVEL_NAMES for s in SOURCES] + [(NO_GLARE, level) for level in NO_GLARE_LEVELS]
    want += [("tilt", t) for t in TILT_SWEEP] if sweep else []
    for k in want:
        faults += tally_faults(f"{k[0]} {k[1]}", tall.get(k))
    if not faults and not any(tall[k].conf for k in want):
        faults.append("no photo at any level was reported confident, so 0 confident and wrong shows nothing")
    return faults


def camera_report(tall, groups, make, ident, wrong, info):
    """The markdown the `camera` job prints. Kept apart from cmd_camera so a test can render it from stand-ins."""
    cam = _station()
    run_url = ""
    if os.environ.get("GITHUB_RUN_ID"):
        run_url = f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
    day = time.strftime('%Y-%m-%d', time.gmtime())
    tag = f"[computed from assumed: {run_url or 'local run, not CI'}, {day}]"
    L = []
    out = L.append
    out("# Recognition on real cards through the station camera model\n")
    out("Generated by `software/recognition/real_eval.py camera` in the `vision real` workflow (T-0160). Do not edit by hand.")
    out(f"Run: {run_url or 'local run, not CI'} · commit `{os.environ.get('GITHUB_SHA', 'unknown')[:10]}`. "
        f"Every figure below is {tag}: **computed on [assumed] degradation, not [measured]**.\n")
    out("**What this is.** The cards are real: Scryfall's 672 × 936 \"large\" scans of the `vision real` sample, "
        f"indexed from their 488 × 680 \"normal\" scans ({info['rows']:,} index rows, {info['missing']} without a usable "
        "image). Each test photo is made in memory and never kept (C-35), by one of two models:\n")
    out(f"- **{SOURCES['camera']}**: `simulation/camera` places the card at the station's 110 mm (ADR-0006, ICD-06), "
        "lights it with the two strips where ADR-0006 puts them (uneven light, glare when the card tilts), defocuses "
        "it by its height error, adds vignetting, white-balance error, sensor noise and JPEG. Frames are "
        f"{int(4608 * info['scale'])} × {int(2592 * info['scale'])} (scale {info['scale']}, "
        f"{31.5 * info['scale']:.2f} px/mm on the card). This is ADR-0006's station; ADR-0013 Amendment 1 has since "
        "moved the card to 112.8 mm (30.7 px/mm) and the strips in to ±29.9 mm behind crossed polarisers, which the "
        "model does not draw yet (see the \"glare off\" rows).")
    out(f"- **{SOURCES['synth']}**: the model `eval` uses (grey background, rotation, blur, a light gradient, a "
        "glare spot, JPEG), about 10.6 px/mm.\n")
    out("**What it is evidence for:** whether the station's light and glare as modelled change recognition of *real* "
        "card designs against the simpler photo model, and how sensitive the result is to card tilt. **What it is "
        "not evidence for:** accuracy on photographs of physical cards (B-001), the camera's real noise, focus or "
        "colour, card curl, real glare on foil, or a full index: the index is the sample, which makes name matching "
        "easier than on the Pi. The detail on the card is capped by the scan (about 7.6 px/mm) in both models, "
        "below the camera's 31.5 px/mm, which makes reading the collector line harder than at the station.\n")
    lv = {k: cam.LEVELS[k] for k in LEVEL_NAMES}
    out("Camera levels (`simulation/camera/camera.py` `LEVELS`, all [assumed]): "
        + "; ".join(f"**{k}** shift ±{d.shift_mm} mm, height ±{d.height_mm} mm, yaw ±{d.yaw_deg}°, tilt ±{d.tilt_deg}°, "
                    f"focus error {d.focus_error_mm} mm, glare {d.glare} × white" for k, d in lv.items()) + ".\n")

    out("## Accuracy by level\n")
    out(f"The same {info['n']:,} cards at every level and under both models; the decision rule is the pipeline's "
        f"default ({RULE_LABEL[RULES[0]]}).\n")
    out("| Level | Photo model | Photos | Name right | Exact printing right | Reported confident | "
        "Confident and wrong printing | …of which wrong card name | No card found | Make photo, s | Identify, s |\n"
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for level in LEVEL_NAMES:
        for source in (*SOURCES, NO_GLARE):
            k = (source, level)
            t = tall.get(k)
            if not t:
                continue
            out(f"| {level} | {SOURCES.get(source, source)} | {t.n} | {pct(t.name, t.n)} | {pct(t.exact, t.n)} | "
                f"{pct(t.conf, t.n)} | {t.conf_wrong} | {t.conf_wrong_name} | {t.none} | "
                f"{statistics.mean(make[k]):.2f} | {statistics.mean(ident[k]):.2f} |")
    named = [t for k, t in tall.items() if k[0] != "tilt"]
    out(f"\nA wrong card name reported as certain, whether or not the printing was (TH-R1a): "
        f"{sum(t.named_wrong for t in named)} of {sum(t.named for t in named):,} names reported certain in these rows.")
    out(f"\n\"{NO_GLARE}\" is the station camera with the same seed, so the same pose, and its glare lobe set to 0: the "
        "nearest this model comes to ADR-0013 Amendment 1's crossed polarisers. It keeps ADR-0006's strip places and "
        "light, and does not model the light the polarisers absorb. That glare would cost more with the amended "
        "station's strips, whose mirror image falls on a flat card, is an inference: no run has drawn them (T-0221).\n")
    out("\"Name right\" and \"exact printing right\" count the best guess whether or not it was reported confident. "
        "\"Confident and wrong printing\" is what would corrupt the catalog (TH-R1a, TH-R1b). Times are per photo in "
        f"one of {info['workers']} worker processes on a CI runner, not a Raspberry Pi.\n")

    if any(k[0] == "tilt" for k in tall):
        out("## Card tilt (station camera, expected level otherwise)\n")
        out(f"`tilt_deg` is the half-range of a uniform draw per photo about each card axis; glare reaches the card "
            f"from about 3° (finding T-0042). {info['n_sweep']:,} cards a point.\n")
        out("| Tilt ± | Photos | Name right | Exact printing right | Reported confident | Confident and wrong printing | No card found |\n"
            "| --- | --- | --- | --- | --- | --- | --- |")
        for tilt in TILT_SWEEP:
            t = tall.get(("tilt", tilt))
            if t:
                out(f"| {tilt:g}° | {t.n} | {pct(t.name, t.n)} | {pct(t.exact, t.n)} | {pct(t.conf, t.n)} | "
                    f"{t.conf_wrong} | {t.none} |")
        out(f"\nRead the trend, not the steps: at {info['n_sweep']:,} photos a point a rate near 40 % carries about "
            f"±{196 * (0.24 / max(1, info['n_sweep'])) ** 0.5:.0f} points of sampling noise (95 %, binomial). That "
            "tilt matters more than light is an inference: no run has varied the two over comparable ranges (T-0221).\n")

    if groups:
        out("## Station camera, by kind of card\n")
        out("| Level | Group | Photos | Name right | Exact printing right | Reported confident | Confident and wrong printing |\n"
            "| --- | --- | --- | --- | --- | --- | --- |")
        for (level, g), t in sorted(groups.items(), key=lambda kv: (LEVEL_NAMES.index(kv[0][0]), kv[0][1])):
            out(f"| {level} | {g} | {t.n} | {pct(t.name, t.n)} | {pct(t.exact, t.n)} | {pct(t.conf, t.n)} | {t.conf_wrong} |")
        out("")

    allwrong = [(k, w) for k, ws in wrong.items() for w in ws]
    out(f"## Confident and wrong: {len(allwrong)}\n")
    if not allwrong:
        out("None.")
    else:
        out("| Run | True printing | Reported as | Hash distance | Reason | OCR text |\n| --- | --- | --- | --- | --- | --- |")
        for k, (r, g, res) in allwrong[:40]:
            txt = " ".join((res.ocr_text or "").split())[:40].replace("|", "/")
            out(f"| {k[0]} {k[1]} | {r.get('name')} ({r.get('set')} {r.get('collector_number')}) | "
                f"{g.get('name', '?')} ({g.get('set', '?')} {g.get('collector_number', '?')}) | {res.distance} | {res.reason} | `{txt}` |")
    out(f"\nIndex built in {info['t_index']:.0f} s; {sum(t.n for t in tall.values()):,} photos scored in "
        f"{info['wall']:.0f} s on {info['workers']} processes.")
    return "\n".join(L)


# ---------------------------------------------------------------- bowed (T-0508)
#
# The same real cards held in the station of ICD-06 section 1a, flat and bent by the pick head (`synth.StationBow`: further from the
# lens, foreshortened, out of focus where it leaves the focus), found through a station calibration as on the machine. Every row has
# the same cards, poses, noise and light, so a photo is compared with itself.

BOWED_LEVELS = ("expected", "harsh")
BOWED_CALIBRATIONS = 10      # station calibrations a row, each from five cards; each serves a tenth of the photos
BOWED_NAME_LOSS = 0.03       # share of names a bowed row may lose against the flat one at "expected" [assumed]: 3 of 100, inside TH-R3's 10


def bowed_job(job):
    """One calibration and the photos that use it: [(row, level, card, Result)]."""
    row, level, k, cards, cal_cards = job
    _, bow, cal_bows, px_per_mm = synth.BOWED_ROWS[row]
    li = BOWED_LEVELS.index(level)

    def master(i):
        r = _WORK["rows"][i]
        return cv2.resize(cv2.imread(str(_WORK["data"] / "large" / face_file(r, r["face"]))), (synth.MW, synth.MH), interpolation=cv2.INTER_CUBIC)

    def shoot(i, seed, b):
        return synth.station_photo(master(i), np.random.default_rng(seed), level=level, margin=1.36, bridge=synth.StationBridge(), bow=b)
    for five in cal_cards:                              # `calibrate` refused the pictures: five others, as the machine's user is told
        shots = [shoot(i, (508, li, k, j), cal_bows[(k + j) % len(cal_bows)]) for j, i in enumerate(five)]
        try:
            cal = recog.calibrate(shots[0][1], [s[0] for s in shots], px_per_mm)
            break
        except ValueError as err:
            print(f"bowed: calibration {k} of row {row}, {level}, refused: {err}", file=sys.stderr, flush=True)
    else:
        raise RuntimeError("no calibration from three sets of cards")
    out = []
    for i in cards:
        res = _WORK["index"].identify(shoot(i, (509, li, i), bow)[0], station=cal)
        res.timings, res.candidates = {}, list(res.candidates)[:13]
        out.append((row, level, i, res))
    return out


def cmd_bowed(a):
    data = pathlib.Path(a.data)
    cv2.setNumThreads(1)
    os.environ["OMP_THREAD_LIMIT"] = "1"
    sample, _, _, _ = load_sample(data, a.extra)
    rows, index, _, _ = build_index(data, sample)
    _WORK.update(rows=rows, index=index, data=data)
    order = [int(i) for i in np.random.default_rng(508).permutation(len(rows))]
    cards, spare = order[:a.n], order[a.n:] or order                    # the calibration's cards are others, when there are any
    five = recog.CALIBRATION_CARDS
    jobs = [(row, level, k, cards[k::BOWED_CALIBRATIONS], [[spare[(five * (k + BOWED_CALIBRATIONS * again) + j) % len(spare)] for j in range(five)] for again in range(3)])
            for level in BOWED_LEVELS for row in range(len(synth.BOWED_ROWS)) for k in range(BOWED_CALIBRATIONS)]
    t = time.perf_counter()
    workers, results = a.workers or os.cpu_count() or 1, []
    import multiprocessing
    with multiprocessing.get_context("fork").Pool(workers) as pool:
        for n, r in enumerate(pool.imap_unordered(bowed_job, jobs), 1):
            results += r
            print(f"bowed: {n}/{len(jobs)} calibrations, {time.perf_counter() - t:.0f} s", file=sys.stderr, flush=True)
    found = {(row, level, i): res for row, level, i, res in results}
    print(bowed_report(found, rows, time.perf_counter() - t, workers))
    if a.check:
        exit_on(bowed_faults(bowed_tallies(found, rows)))


def bowed_tallies(found, rows):
    tall = collections.defaultdict(Tally)
    for (row, level, i), res in found.items():
        tall[row, level].add(res, rows[i])
    return tall


def bowed_faults(tall):
    """Why the run must not be green: an empty row, a certain answer that is wrong, nothing certain, or a bow that costs names."""
    want = [(row, level) for level in BOWED_LEVELS for row in range(len(synth.BOWED_ROWS))]
    faults = [f for row, level in want for f in tally_faults(f"{level}, {synth.BOWED_ROWS[row][0]}", tall.get((row, level)))]
    if faults:
        return faults
    if not any(tall[k].conf for k in want):
        return ["no photo was reported confident, so 0 confident and wrong shows nothing"]
    flat = tall[0, "expected"]
    return [f"expected, {synth.BOWED_ROWS[row][0]}: name right {pct(t.name, t.n)}, flat {pct(flat.name, flat.n)}: more than {BOWED_NAME_LOSS:.0%} lost"
            for row in range(1, len(synth.BOWED_ROWS)) for t in [tall[row, "expected"]]
            if t.name / t.n < flat.name / flat.n - BOWED_NAME_LOSS]


def bowed_report(found, rows, wall, workers):
    run_url = "local run, not CI"
    if os.environ.get("GITHUB_RUN_ID"):
        run_url = f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
    tall = bowed_tallies(found, rows)
    n = max((t.n for t in tall.values()), default=0)
    L = ["# Real cards, flat and bowed by the pick head\n",
         "Generated by `software/recognition/real_eval.py bowed` in the `vision real` workflow (T-0508). Do not edit by hand.",
         f"Run: {run_url}, {time.strftime('%Y-%m-%d', time.gmtime())}. Real card scans, drawn into the photo station with [assumed] light, noise and bend: "
         "**computed, not measured**.\n",
         f"{n} cards, {len(rows):,} index rows, {BOWED_CALIBRATIONS} station calibrations a row, each from {recog.CALIBRATION_CARDS} cards (flat ones for the first row, "
         "cards bowed by 0, 2 and 4.3 mm in turn for the others). Lost and gained count single photos against the first row of the level. The scans hold about "
         "7.6 px/mm, a quarter of the camera's, so fewer printings are certain here than the station should give: compare rows, not levels with the bench.\n",
         "| Level | The card | Focus beyond a flat card | Outline sized for | Name right | Names lost / gained | Exact printing right | Reported confident | Confident lost / gained | "
         "Confident and wrong printing | …of which wrong card name | No card |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for level in BOWED_LEVELS:
        for row, (name, bow, _, px) in enumerate(synth.BOWED_ROWS):
            t = tall.get((row, level))
            if not t:
                continue
            moved = []
            for good in (lambda q, i: q.name == rows[i]["name"], lambda q, i: q.confident):
                pair = [(good(found[0, level, i], i), good(q, i)) for (r, lv, i), q in found.items() if (r, lv) == (row, level)]
                moved.append("—" if row == 0 else f"{sum(p and not q for p, q in pair)} / {sum(q and not p for p, q in pair)}")
            L.append(f"| {level} | {name} | {bow.focus_mm:g} mm | {'a flat card' if px == synth.PX_PER_MM else 'a held card'} | {pct(t.name, t.n)} | {moved[0]} | {pct(t.exact, t.n)} | {pct(t.conf, t.n)} | {moved[1]} | "
                     f"{t.conf_wrong} | {t.conf_wrong_name} | {t.none} |")
    L.append(f"\n{sum(t.n for t in tall.values()):,} photos in {wall:.0f} s on {workers} processes.")
    return "\n".join(L)


# ---------------------------------------------------------------- calibration (T-0548)
#
# Sets of five real cards, held as the head holds them, each given to `recog.calibrate` and to the rule it had until T-0548. Sets 4 and 8
# are the two that T-0508's run saw refused.

CALIB_SETS = 100
CALIB_OUT_MM = 6.0           # how far the fourth card of each set is moved in the second reading: it must be refused
CALIB_REFUSED = 0.03         # share of sound sets that may be refused [assumed]
CALIB_TAKEN = 0.10           # share of sets with a card out of place that may be taken: a card black at the end that is hidden cannot be told
#                              from one in place, and is left out of the mean, so it does no harm [assumed]
CALIB_HARMED = 0.03          # share of sets, of either kind, that may give a place further off than the grid of places reaches [assumed]


def calibrate_until_t0548(empty, photos, px_per_mm):
    """The middle of the place, px, by the rule until T-0548: the largest piece's middle, and no question how much of a card it is."""
    found = []
    for n, pic in enumerate(photos, 1):
        quads = recog.locate_on_difference(pic, empty)
        if not quads:
            raise ValueError(f"no card in picture {n}")
        found.append(cv2.minAreaRect(quads[0])[0])
    off = np.abs(np.array(found) - np.median(found, axis=0)).max(axis=1) / px_per_mm
    if off.max() > 2 * recog.STATION_TOLERANCE_MM + 0.5:
        raise ValueError(f"card in picture {off.argmax() + 1} found {off.max():.1f} mm from the others")
    return np.mean(found, axis=0)


def calibration_job(job):
    """(level, moved, set, {rule: (mm the place is off, or None; why refused)})."""
    level, moved, k, five = job
    li, px = BOWED_LEVELS.index(level), synth.HELD_PX_PER_MM
    shots = []
    for j, i in enumerate(five):
        r = _WORK["rows"][i]
        card = cv2.resize(cv2.imread(str(_WORK["data"] / "large" / face_file(r, r["face"]))), (synth.MW, synth.MH), interpolation=cv2.INTER_CUBIC)
        at = ((CALIB_OUT_MM, 0.0), (-CALIB_OUT_MM, 0.0), (0.0, CALIB_OUT_MM), (0.0, -CALIB_OUT_MM))[k % 4] if moved and j == 3 else (0.0, 0.0)
        shots.append(synth.station_photo(card, np.random.default_rng((508, li, k, j)), level=level, margin=1.36, bridge=synth.StationBridge(),
                                         bow=synth._SET[(k + j) % len(synth._SET)], card_at_mm=at))
    empty, photos = shots[0][1], [s[0] for s in shots]
    middle = np.array(empty.shape[1::-1]) / 2

    def now():
        cal = recog.calibrate(empty, photos, px)
        return cal.place.mean(axis=0) + cal.window[:2]
    out = {}
    for rule, place in (("until T-0548", lambda: calibrate_until_t0548(empty, photos, px)), ("now", now)):
        try:
            out[rule] = float(np.abs(place() - middle).max() / px), None
        except ValueError as err:
            out[rule] = None, str(err)
    return level, moved, k, out


def cmd_calibration(a):
    data = pathlib.Path(a.data)
    cv2.setNumThreads(1)
    rows, index, _, _ = build_index(data, load_sample(data, a.extra)[0])
    _WORK.update(rows=rows, data=data)
    order = [int(i) for i in np.random.default_rng(508).permutation(len(rows))]
    spare = order[250:] or order                                        # the cards `bowed` leaves for its calibrations
    sets = [[spare[(5 * k + j) % len(spare)] for j in range(5)] for k in range(a.sets)]
    jobs = [(level, moved, k, five) for level in BOWED_LEVELS for moved in (False, True) for k, five in enumerate(sets)]
    import multiprocessing
    with multiprocessing.get_context("fork").Pool(a.workers or os.cpu_count() or 1) as pool:
        results = pool.map(calibration_job, jobs, chunksize=4)
    print(calibration_report(results, rows, sets))
    if a.check:
        exit_on(calibration_faults(results))


def calibration_faults(results):
    faults = []
    for level in BOWED_LEVELS:
        for moved, what, most in ((False, "sound sets refused", CALIB_REFUSED), (True, "sets with a card out of place taken", CALIB_TAKEN)):
            off = [out["now"][0] for lv, mv, _, out in results if (lv, mv) == (level, moved)]
            bad = sum((v is None) != moved for v in off)
            harmed = sum(v is not None and v > recog.STATION_TOLERANCE_MM for v in off)
            if not off or bad > most * len(off):
                faults.append(f"{level}: {bad} of {len(off)} {what}; at most {most:.0%}")
            if harmed > CALIB_HARMED * len(off):
                faults.append(f"{level}: {harmed} of {len(off)} places over {recog.STATION_TOLERANCE_MM} mm off, {'a card' if moved else 'no card'} out of place; at most {CALIB_HARMED:.0%}")
    return faults


def calibration_report(results, rows, sets):
    L = ["# The camera's calibration on sets of five real cards\n",
         "Generated by `software/recognition/real_eval.py calibration` in the `vision real` workflow (T-0548). Do not edit by hand. "
         "**Computed, not measured**: real card scans drawn into the photo station as the head holds them, with [assumed] light and noise.\n",
         f"| Level | The cards | Rule | Sets | Refused | Place off its true middle, median | 95 of 100 | Over {recog.STATION_TOLERANCE_MM} mm |\n"
         "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for level in BOWED_LEVELS:
        for moved in (False, True):
            for rule in ("until T-0548", "now"):
                got = [out[rule][0] for lv, mv, _, out in results if (lv, mv) == (level, moved)]
                off = [v for v in got if v is not None]
                mm = [f"{q:.2f} mm" for q in np.percentile(off, (50, 95))] if off else ["—", "—"]
                L.append(f"| {level} | {f'the fourth {CALIB_OUT_MM:g} mm out of place' if moved else 'all in place'} | {rule} | {len(got)} | {pct(got.count(None), len(got))} | "
                         f"{mm[0]} | {mm[1]} | {sum(v > recog.STATION_TOLERANCE_MM for v in off)} |")
    L.append("\nSound sets refused, `expected`:\n")
    for lv, moved, k, out in results:
        for rule, (_, why) in out.items():
            if lv == BOWED_LEVELS[0] and not moved and why:
                at = re.search(r"picture (\d+)", why)
                r = rows[sets[k][int(at.group(1)) - 1]] if at else None
                L.append(f"- set {k}, {rule}: {why}" + (f" — {r['name']} [{r['set']} {r['collector_number']}]" if r else ""))
    L.append(f"\nSets taken although the fourth card was {CALIB_OUT_MM:g} mm out of place:\n")
    for lv, moved, k, out in results:
        for rule, (off, _) in out.items():
            if moved and off is not None:
                r = rows[sets[k][3]]
                L.append(f"- {lv}, set {k}, {rule}: the place is {off:.2f} mm off — {r['name']} [{r['set']} {r['collector_number']}]")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("annotate"); n.add_argument("--data", required=True); n.add_argument("--out", required=True); n.add_argument("--tmp", default="/tmp"); n.set_defaults(fn=cmd_annotate)
    s = sub.add_parser("sample"); s.add_argument("--out", required=True); s.add_argument("--tmp", default="/tmp"); s.set_defaults(fn=cmd_sample)
    f = sub.add_parser("fetch"); f.add_argument("--data", required=True); f.set_defaults(fn=cmd_fetch)
    e = sub.add_parser("eval"); e.add_argument("--data", required=True); e.add_argument("--extra", default=None); e.add_argument("--n", type=int, default=1200)
    e.add_argument("--check", action="store_true",
                   help="after the report, exit 1 if an answer the pipeline's own rule was certain of is wrong, or nothing was scored")
    e.set_defaults(fn=cmd_eval)
    c = sub.add_parser("camera"); c.add_argument("--data", required=True); c.add_argument("--extra", default=None)
    c.add_argument("--n", type=int, default=300, help="cards per level, each photographed by both models")
    c.add_argument("--n-sweep", type=int, default=100, help="cards per tilt point (0 skips the sweep)")
    c.add_argument("--scale", type=float, default=CAMERA_SCALE); c.add_argument("--workers", type=int, default=0)
    c.add_argument("--check", action="store_true",
                   help="after the report, exit 1 if a certain answer was wrong or nothing was scored")
    c.set_defaults(fn=cmd_camera)
    b = sub.add_parser("bowed"); b.add_argument("--data", required=True); b.add_argument("--extra", default=None)
    b.add_argument("--n", type=int, default=250, help="cards per row"); b.add_argument("--workers", type=int, default=0)
    b.add_argument("--check", action="store_true",
                   help="after the report, exit 1 if a certain answer was wrong, nothing was scored, or the bow costs names")
    b.set_defaults(fn=cmd_bowed)
    k = sub.add_parser("calibration"); k.add_argument("--data", required=True); k.add_argument("--extra", default=None)
    k.add_argument("--sets", type=int, default=CALIB_SETS, help="sets of five cards"); k.add_argument("--workers", type=int, default=0)
    k.add_argument("--check", action="store_true", help="after the report, exit 1 if too many sound sets are refused or sets with a card out of place taken")
    k.set_defaults(fn=cmd_calibration)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
