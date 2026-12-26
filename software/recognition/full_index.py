#!/usr/bin/env python3
"""Build the full-size hash index: every English paper printing in Scryfall's Default Cards (T-0074). For GitHub Actions.

  full_index.py plan   --out DIR [--limit N]      download Default Cards, list every eligible face, write DIR/plan.json.gz
  full_index.py build  --data DIR --shard I --of N   stream each face image of one shard, hash it, discard it
  full_index.py merge  --data DIR --shards DIR2   join the shards into DIR/index.npz; fail if a record lacks LINE_FIELDS
  full_index.py report --data DIR [--photos N]    measure the index and print the results as markdown
  full_index.py probe  --index FILE               (used by report) load the index in a fresh process: memory, time, search
  full_index.py memory --index FILE [--built-by URL]   only the memory and search table, for an index an earlier run built
  full_index.py verify --index FILE --manifest JSON   check index.npz against the sha256 in a release's index.json
  full_index.py score  --index FILE [--manifest JSON] --photos N   score N test photos against a stored index (T-0185):
                       image addresses from one fresh copy of Default Cards; only the N photos' "large" JPGs are fetched

Agent sessions cannot reach Scryfall; a CI runner can (`.github/workflows/vision-index.yml`).

Scryfall's rules this script follows, read again on 2026-12-04 (quotes in `lanes/vision/findings/T-0074.md`):
  - "The direct file origins located at *.scryfall.io do not have rate limits."
    [verified: https://scryfall.com/docs/api/rate-limits, 2026-12-04]  -> every image comes from that origin; an address
    on any other host is skipped and counted as failed.
  - "If you need to rapidly look up card names, prices, or resolve a large number of card images, you must use the
    bulk data files" [same page]  -> one request to api.scryfall.com per run (the bulk-data listing); every image
    address is read from the bulk file, none from the card API.
  - "We kindly ask that you insert 50 – 100 milliseconds of delay between the requests you send to the server"
    [verified: https://scryfall.com/docs/api, 2026-12-04]. That sentence is about the API server, which this script
    calls once; the same pause is kept between image files anyway (PAUSE), on each of a few connections.
  - "It is not acceptable to ignore HTTP 429 responses." [rate-limits page]  -> a 429 stops the shard at once.
  - "We encourage you to cache the data you download from Scryfall" [both pages]  -> the workflow caches the finished
    index; a later run downloads no image.
  - Nothing that is downloaded is kept: each JPG is decoded in memory, hashed (32 bytes) and dropped. No image is
    written to disk, uploaded or committed. The test photos of `report` are made and scored in memory the same way.
"""
import argparse
import collections
import gzip
import hashlib
import json
import os
import pathlib
import platform
import subprocess
import sys
import time
import urllib.parse

import cv2
import numpy as np

import real_eval
import recog
import synth

UA = "magic-slot-recognition-index/0.1 (https://github.com/TylerGauntlett/magic-slot; task T-0074)"
PAUSE = 0.1                     # seconds between image files on one connection (the smoke run at 0.05 reached 16 files a second per connection)
SEED = 74
KEEP = ("id", "name", "set", "collector_number") + tuple(recog.LINE_FIELDS)     # what an index record carries


def run_url():
    if not os.environ.get("GITHUB_RUN_ID"):
        return ""
    return f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"


def is_scryfall_file(url):
    """True only for an https address on a host under scryfall.io, the file origin Scryfall says is not rate limited.
    A substring test would pass https://example.com/x.scryfall.io/... (review of T-0074)."""
    try:
        u = urllib.parse.urlsplit(url)
        host, port = (u.hostname or "").lower(), u.port
    except (AttributeError, TypeError, ValueError):
        return False
    return u.scheme == "https" and host.endswith(".scryfall.io") and port in (None, 443)


def missing_line_fields(records):
    """Records the printing rule cannot be trusted on: without these fields it treats a promo as an ordinary card."""
    return [r.get("id") for r in records if any(k not in r or r[k] is None and k != "set_type" for k in recog.LINE_FIELDS)
            or not isinstance(r.get("promo_types"), list)]


# ---------------------------------------------------------------- plan

def plan_faces(cards):
    """Every face of the slimmed Default Cards records, in id order, with the fields an index record carries and the
    face's image addresses; and the counts. Exits if a face lacks a field the printing rule needs."""
    cards.sort(key=lambda c: c["id"])
    n_print = collections.Counter(c["name"] for c in cards)
    faces = [{**{k: c[k] for k in KEEP}, "face": i, "normal": f["normal"], "large": f["large"],
              "printings_of_name": n_print[c["name"]]} for c in cards for i, f in enumerate(c["faces"])]
    bad = missing_line_fields(faces)
    if bad:
        sys.exit(f"{len(bad)} records lack the fields the printing rule needs {recog.LINE_FIELDS}; first: {bad[:5]}")
    return faces, {"eligible_printings": len(cards), "eligible_names": len(n_print), "eligible_faces": len(faces),
                   "max_printings_of_one_name": max(n_print.values(), default=0)}


def cmd_plan(a):
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    entry, uri, bulk, t_dl = real_eval.download_bulk(a.tmp)
    total, cards = 0, []
    for card in recog.read_bulk(str(bulk)):
        total += 1
        c = real_eval.slim(card)
        if c:
            cards.append(c)
    bulk.unlink()
    faces, stats = plan_faces(cards)
    full = len(faces)
    if a.limit and a.limit < full:                      # a smoke run: a seeded random sample of faces
        pick = np.random.default_rng(SEED).permutation(full)[:a.limit]
        faces = [faces[i] for i in sorted(pick)]
    stats = {"bulk_file": uri.rsplit("/", 1)[-1], "bulk_updated_at": entry.get("updated_at"), "objects": total, **stats,
             "planned_faces": len(faces), "limit": a.limit or 0, "bulk_download_seconds": round(t_dl, 1)}
    with gzip.open(out / "plan.json.gz", "wt") as f:
        json.dump(faces, f)
    (out / "plan-stats.json").write_text(json.dumps(stats, indent=1))
    print(json.dumps(stats, indent=1))


def load_plan(data):
    with gzip.open(pathlib.Path(data) / "plan.json.gz", "rt") as f:
        return json.load(f)


# ---------------------------------------------------------------- build (one shard)

def fetch_image(session, url):
    """One image, decoded in memory. Returns (image or None, bytes). Exits on HTTP 429."""
    if not is_scryfall_file(url):                       # only the file origin Scryfall says is not rate limited
        return None, 0
    for attempt in range(3):
        try:
            r = session.get(url, timeout=60)
        except Exception as e:                          # a dropped connection: wait and try again
            print("retry after", type(e).__name__, file=sys.stderr)
            time.sleep(5 * (attempt + 1))
            continue
        if r.status_code == 429:
            sys.exit("HTTP 429 from Scryfall: stopping, as their rules require.")
        if r.status_code == 200 and r.content:
            img = cv2.imdecode(np.frombuffer(r.content, np.uint8), cv2.IMREAD_COLOR)
            return img, len(r.content)
        time.sleep(2 * (attempt + 1))
    return None, 0


def canon(img):
    if img.shape[:2] != (recog.CANON_H, recog.CANON_W):
        img = cv2.resize(img, (recog.CANON_W, recog.CANON_H), interpolation=cv2.INTER_AREA)
    return img


def cmd_build(a):
    import requests
    data = pathlib.Path(a.data)
    faces = load_plan(data)
    mine = list(range(a.shard, len(faces), a.of))
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept": "image/jpeg,*/*"})
    rows, hashes, failed, nbytes, t0, t_hash = [], [], [], 0, time.perf_counter(), 0.0
    for k, i in enumerate(mine):
        img, n = fetch_image(s, faces[i]["normal"])
        if img is None:
            failed.append(faces[i]["id"])
        else:
            t = time.perf_counter()
            hashes.append(recog.hash_card(canon(img)))
            t_hash += time.perf_counter() - t
            rows.append(i)
            nbytes += n
        del img                                          # nothing of the image is kept
        if k % 2000 == 0:
            print(f"shard {a.shard}: {k:,} of {len(mine):,}, {time.perf_counter() - t0:.0f} s, {len(failed)} failed", flush=True)
        time.sleep(PAUSE)
    out = data / "shards"
    out.mkdir(exist_ok=True)
    np.savez_compressed(out / f"shard-{a.shard}.npz", rows=np.array(rows, dtype=np.int64),
                        hashes=np.array(hashes, dtype=np.uint8).reshape(-1, recog.HASH_BITS // 8))
    info = {"shard": a.shard, "of": a.of, "faces": len(mine), "hashed": len(rows), "failed": len(failed),
            "failed_ids": failed[:50], "megabytes": round(nbytes / 1e6), "seconds": round(time.perf_counter() - t0),
            "hash_seconds": round(t_hash, 1), "pause": PAUSE}
    (out / f"shard-{a.shard}.json").write_text(json.dumps(info))
    print(json.dumps(info))


# ---------------------------------------------------------------- merge

def cmd_merge(a):
    data, shards = pathlib.Path(a.data), pathlib.Path(a.shards)
    faces = load_plan(data)
    rows, hashes, infos = [], [], []
    for f in sorted(shards.glob("**/shard-*.npz")):
        z = np.load(f)
        rows.append(z["rows"])
        hashes.append(z["hashes"])
        infos.append(json.loads(f.with_suffix(".json").read_text()))
    rows, hashes = np.concatenate(rows), np.concatenate(hashes)
    order = np.argsort(rows)
    rows, hashes = rows[order], hashes[order]
    # A field the plan lacks stays absent (no KeyError here), so missing_line_fields names the record below.
    records = [{**{k: faces[i][k] for k in KEEP if k in faces[i]}, "face": faces[i].get("face", 0)} for i in rows]
    bad = missing_line_fields(records)
    if bad:                                              # T-0073: without them the printing rule fails open
        sys.exit(f"{len(bad)} index records lack {recog.LINE_FIELDS}; first: {bad[:5]}. Not writing the index.")
    recog.Index(records, hashes).save(str(data / "index.npz"))
    np.save(data / "rows.npy", rows)
    build = {"shards": len(infos), "planned_faces": len(faces), "hashed": int(len(rows)),
             "failed": sum(i["failed"] for i in infos), "failed_ids": [x for i in infos for x in i["failed_ids"]][:50],
             "megabytes_downloaded": sum(i["megabytes"] for i in infos),
             "shard_seconds": [i["seconds"] for i in infos], "hash_seconds": round(sum(i["hash_seconds"] for i in infos), 1),
             "pause": infos[0]["pause"] if infos else None, "index_bytes": (data / "index.npz").stat().st_size,
             "built_by_run": run_url(), "built_on": time.strftime("%Y-%m-%d", time.gmtime())}
    (data / "build.json").write_text(json.dumps(build, indent=1))
    print(json.dumps(build, indent=1))


# ---------------------------------------------------------------- probe: a fresh process, as the machine would start

def vm(field):
    """VmRSS or VmHWM of this process, in MB. Read from /proc: unlike getrusage's ru_maxrss, which Linux carries over
    from the parent across exec (the first run reported the parent's 435 MB as this process's), VmHWM starts afresh
    with the new program."""
    for line in pathlib.Path("/proc/self/status").read_text().splitlines():
        if line.startswith(field + ":"):
            return int(line.split()[1]) / 1024
    return float("nan")


def cmd_probe(a):
    base = vm("VmRSS")                                   # Python, numpy, OpenCV and recog imported: what the service has anyway
    t = time.perf_counter()
    index = recog.Index.load(a.index)
    t_load = time.perf_counter() - t
    loaded, peak = vm("VmRSS"), vm("VmHWM")
    rng = np.random.default_rng(1)
    times = []
    for i in rng.integers(0, len(index.records), 50):
        q = index.hashes[i].copy()
        q[rng.integers(0, 32)] ^= 0x5A                   # a few bits off, like a photo
        t = time.perf_counter()
        d = recog.hamming(q, index.hashes)
        int(d.argmin())
        times.append(time.perf_counter() - t)
    print(json.dumps({"rows": len(index.records), "load_seconds": round(t_load, 2), "rss_before_mb": round(base),
                      "rss_loaded_mb": round(loaded), "peak_mb": round(peak), "hashes_mb": round(index.hashes.nbytes / 1e6, 1),
                      "search_ms_mean": round(1000 * float(np.mean(times)), 2),
                      "search_ms_max": round(1000 * float(np.max(times)), 2)}))


def probe_table(index_path, tag):
    """Markdown rows for memory and search, from a fresh process (as the machine would start)."""
    p = json.loads(subprocess.run([sys.executable, __file__, "probe", "--index", str(index_path)],
                                  capture_output=True, text=True, check=True).stdout)
    rows = [f"A fresh Python process on a {platform.machine()} {'GitHub-hosted runner' if os.environ.get('GITHUB_RUN_ID') else 'machine'} ({os.cpu_count()} CPUs), **not a Raspberry Pi**. "
            "Memory is the process's resident size read from `/proc/self/status`.\n",
            "| | | Tag |", "| --- | --- | --- |",
            f"| Load `index.npz` ({p['rows']:,} rows) | {p['load_seconds']} s | {tag} |",
            f"| Resident memory before loading (Python, numpy, OpenCV and `recog` imported) | {p['rss_before_mb']} MB | {tag} |",
            f"| Resident memory with the index loaded | **{p['rss_loaded_mb']} MB**, so the index costs **{p['rss_loaded_mb'] - p['rss_before_mb']} MB** "
            f"(of which the hash table is {p['hashes_mb']} MB; the rest is the card records as Python objects) | {tag} |",
            f"| Peak during the load | {p['peak_mb']} MB | {tag} |",
            f"| One search of all {p['rows']:,} hashes | {p['search_ms_mean']} ms mean, {p['search_ms_max']} ms slowest of 50 "
            "(an identification searches once per card outline found and side, so two to four times this) | {tag} |".replace("{tag}", tag),
            "| The same on a Pi 4 | not measured | [assumed] several times slower; B-001 or a Pi run measures it |"]
    return "\n".join(rows), p


def cmd_memory(a):
    """Only the memory and search figures, for an index built by an earlier run (no Scryfall request)."""
    url = run_url()
    tag = f"[verified: {url or 'local run'}, {time.strftime('%Y-%m-%d', time.gmtime())}]"
    print("## Memory to load, time to search\n")
    print(f"Index from {a.built_by or 'this run'}; measured by {url or 'a local run'} · commit `{os.environ.get('GITHUB_SHA', 'unknown')[:10]}`.\n")
    print(probe_table(a.index, tag)[0])


# ---------------------------------------------------------------- station-time: one card at the station, full index

def station_frame(master, rng):
    """(photo, empty, nominal) as the station's camera takes them: `synth.station_photo` drawn in a portrait frame the
    shape of the field (84.3 x 150.0 mm at ICD-06 section 1's 30.7 px/mm), turned so the card's long side runs along
    the sensor's, and enlarged to 4608 x 2592 px. Enlarging adds no detail; it gives the code the pixels it must move."""
    W, H = 2592, 4608                                       # the sensor, portrait
    f = W / (84.348 * synth.PX_PER_MM)                      # synth's px/mm -> the station's (2.0)
    photo, empty, nominal = synth.station_photo(master, rng, frame=(int(round(H / f)), int(round(W / f))))
    out = []
    for img in (photo, empty):
        img = cv2.resize(img, (W, H), interpolation=cv2.INTER_LINEAR)
        out.append(np.ascontiguousarray(np.rot90(img)))     # landscape 4608 x 2592
    h0 = photo.shape[0]
    nominal = recog._portrait([[y * H / h0, (photo.shape[1] - x) * W / photo.shape[1]] for x, y in nominal])
    return out[0], out[1], nominal


STATION_TIME_LIMIT = 1.0            # s a card, mean, on the CI runner [assumed]: TH-R4's 3 s on a Pi 4 at 3 x the runner's time
STATION_NAMED_SHARE = 0.9           # of the stand-ins named right; the sweep names all of them (BACKGROUND-SWEEP.md section 10)

STATION_PLACE_LIMIT_MM = 3.0        # the calibrated place's worst corner: 1.45 mm and 2 degrees of a card's half length
                                    # (1.55 mm) are the most that cards inside the tolerance can put it off


def station_failures(mean_s, wrong, named, n, place_off_mm=0.0, limit=STATION_TIME_LIMIT):
    """Why the station timing is red, one sentence each; empty when it is green (T-0282)."""
    out = []
    if mean_s > limit:
        out.append(f"{mean_s:.2f} s a card on average, over the limit of {limit:.2f} s")
    if wrong:
        out.append(f"{wrong} of {n} confident and wrong; none may be")
    if named < STATION_NAMED_SHARE * n:
        out.append(f"{named} of {n} named right, under {STATION_NAMED_SHARE:.0%}")
    if place_off_mm > STATION_PLACE_LIMIT_MM:
        out.append(f"the calibrated place is {place_off_mm:.2f} mm off, over {STATION_PLACE_LIMIT_MM} mm")
    return out


def cmd_station_time(a):
    """Time per card at the station (ICD-06 section 1a's way of finding the card) against the full index: stand-in
    cards are added to the stored index so that each one is found, read and decided as a real card would be. Exits 1
    when `station_failures` finds a reason, after the figures are printed. `--no-ocr` leaves out reading the collector
    line, for a machine without tesseract: fewer cards come back confident, and the time is without the OCR."""
    url = run_url()
    tag = f"[verified: {url or 'local run'}, {time.strftime('%Y-%m-%d', time.gmtime())}]"
    index = recog.Index.load(a.index)
    full = len(index.records)
    recs, specs = synth.make_collection(a.photos, seed=37)
    masters = {r["id"]: synth.render(**specs[r["id"]]) for r in recs}
    index = recog.Index(index.records + [recog.record_from_scryfall(r) for r in recs],
                        np.concatenate([index.hashes, np.array([recog.hash_card(synth.reference_image(masters[r["id"]]))
                                                                 for r in recs], np.uint8)]))
    rng = np.random.default_rng(37)
    px = 2592 / 84.348
    shots = [station_frame(masters[recs[i % len(recs)]["id"]], rng) for i in range(recog.CALIBRATION_CARDS)]
    t = time.perf_counter()
    cal = recog.calibrate(shots[0][1], [s[0] for s in shots], px)
    t_cal = time.perf_counter() - t
    place = cal.place + np.array(cal.window[:2], np.float32)       # the outline from either end: both ways up are tried
    err = min(float(np.abs(np.roll(place, r, axis=0) - shots[0][2]).max()) for r in (0, 2)) / px
    rows = {"station": [], "today": []}
    conf = {"station": 0, "today": 0}
    wrong = {"station": 0, "today": 0}
    named = {"station": 0, "today": 0}
    for r in recs:
        photo, _, _ = station_frame(masters[r["id"]], rng)
        for how, st in (("station", cal), ("today", None)):
            res = index.identify(photo, use_ocr=not a.no_ocr, station=st)
            tm = dict(res.timings)
            t = time.perf_counter()
            if res.timings.get("ocr", 0) < 1e-3 and how == "station" and not a.no_ocr:      # OCR not run (no close match): time it anyway
                recog.ocr_collector_line(recog.warp(cal.crop(photo), cal.place, scale=3))
                tm["ocr"] = time.perf_counter() - t
            rows[how].append(tm)
            conf[how] += bool(res.confident)
            wrong[how] += bool(res.confident) and res.card_id != r["id"]
            named[how] += res.name == r["name"]
    print("## Time per card at the station, full index (T-0237)\n")
    print(f"Index: the stored one ({full:,} rows) plus {len(recs)} stand-in cards; measured by {url or 'a local run'} · "
          f"commit `{os.environ.get('GITHUB_SHA', 'unknown')[:10]}`, on a {platform.machine()} "
          f"{'GitHub-hosted runner' if os.environ.get('GITHUB_RUN_ID') else 'machine'} ({os.cpu_count()} CPUs), "
          "**not a Raspberry Pi**. Pictures: `synth.station_photo` enlarged to the sensor's 4608 x 2592 px "
          f"(30.7 px/mm). Calibration from one empty picture and {len(shots)} with a card: {t_cal:.2f} s; its place is "
          f"{err:.2f} mm from the drawn one at the worst corner.\n")
    print("| Way of finding the card | Find (crop, outlines) | Hash search | OCR | **Total, mean** | Slowest | Named right | Confident | Confident and wrong | Tag |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for how, label in (("station", "ICD-06 section 1a: 25 places + the empty station (`station=`)"),
                       ("today", "`locate` on the whole picture (no calibration)")):
        ts = rows[how]
        tot = [sum(x.values()) for x in ts]
        m = {k: float(np.mean([x.get(k, 0.0) for x in ts])) for k in ("locate", "hash", "ocr")}
        print(f"| {label} | {m['locate']:.2f} s | {m['hash']:.2f} s | {m['ocr']:.2f} s | **{np.mean(tot):.2f} s** | "
              f"{max(tot):.2f} s | {named[how]} of {len(ts)} | {conf[how]} of {len(ts)} | {wrong[how]} | {tag} |")
    print("\nBudget: TH-R4, recognition 3 s mean and 6 s slowest on the Pi 4, 5 s of the 18 s a filed card takes "
          "(`lanes/qa/thresholds.md`). A Pi 4 is several times slower than this runner `[assumed]`: B-001 B5 measures it.")
    if a.no_ocr:
        print("\n**Without OCR** (`--no-ocr`): the collector line was not read, so the times leave it out and fewer "
              "cards are confident.")
    if a.summary:
        pathlib.Path(a.summary).write_text(json.dumps({k: [sum(x.values()) for x in v] for k, v in rows.items()}))
    bad = station_failures(float(np.mean([sum(x.values()) for x in rows["station"]])), wrong["station"],
                           named["station"], len(recs), err, a.limit)
    print(f"\nVerdict: {'**failed**: ' + '; '.join(bad) if bad else 'passed'} (limits: {a.limit:.2f} s a card on "
          f"average, 0 confident and wrong, {STATION_NAMED_SHARE:.0%} named right, the place within "
          f"{STATION_PLACE_LIMIT_MM} mm).")
    if bad:
        sys.exit(1)


# ---------------------------------------------------------------- report

def nearest_other_name(index):
    """For every row: distance to, and row of, the nearest hash that belongs to a different card name."""
    names = sorted(index.by_name)
    code = np.zeros(len(index.records), dtype=np.int32)
    for k, n in enumerate(names):
        code[index.by_name[n]] = k
    dist = np.zeros(len(code), dtype=np.int16)
    who = np.zeros(len(code), dtype=np.int64)
    for i in range(len(code)):
        d = recog.hamming(index.hashes[i], index.hashes)
        d[code == code[i]] = 999
        who[i] = int(d.argmin())
        dist[i] = d[who[i]]
    return dist, who


def label(r):
    tags = ", ".join(r.get("promo_types") or [])
    return f"{r['name']} ({r['set']} {r['collector_number']}, frame {r.get('frame')}{', ' + tags if tags else ''}{', back face' if r.get('face') else ''})"


def cmd_report(a):
    data = pathlib.Path(a.data)
    out = print
    stats = json.loads((data / "plan-stats.json").read_text())
    build = json.loads((data / "build.json").read_text())
    faces = load_plan(data)
    rows = np.load(data / "rows.npy")
    index = recog.Index.load(str(data / "index.npz"))
    bad = missing_line_fields(index.records)
    if bad:
        sys.exit(f"{len(bad)} index records lack {recog.LINE_FIELDS}")
    n = len(index.records)
    url = run_url()
    tag = f"[verified: {url or 'local run'}, {time.strftime('%Y-%m-%d', time.gmtime())}]"
    built_tag = f"[verified: {build['built_by_run'] or 'local run'}, {build['built_on']}]"
    whole = not stats["limit"]

    out("# Recognition prototype — the full-size hash index\n")
    out("Generated by `software/recognition/full_index.py report` in the `vision-index` workflow (T-0074). Do not edit by hand.")
    out(f"Run: {url or 'local run, not CI'} · commit `{os.environ.get('GITHUB_SHA', 'unknown')[:10]}`. Figures below are from that "
        f"run, {tag}, except the build figures, which are from the run that downloaded the images: {built_tag}.\n")
    if not whole:
        out(f"**This is a smoke run on {stats['planned_faces']:,} of {stats['eligible_faces']:,} faces, not the full index.** "
            "Its distances are optimistic.\n")
    out("**What this is:** one 256-bit hash for every face of every English paper printing in Scryfall's Default Cards "
        "(the filter of `real_eval.slim`: no tokens, emblems, art cards or oversized cards). Each \"normal\" JPG was "
        "streamed, hashed and discarded; no image was stored, uploaded or committed. Hashes are of Scryfall's scans, "
        "not of photographs: how a photographed card lands among them is B-001's question.\n")

    out("## Build\n")
    out("| | | Tag |\n| --- | --- | --- |")
    out(f"| Default Cards file | `{stats['bulk_file']}`, updated {stats['bulk_updated_at']}, {stats['objects']:,} card objects | {built_tag} |")
    out(f"| Eligible | {stats['eligible_printings']:,} printings of {stats['eligible_names']:,} names; {stats['eligible_faces']:,} face images; "
        f"the most-printed name has {stats['max_printings_of_one_name']:,} | {built_tag} |")
    out(f"| Hashed | **{build['hashed']:,}** of {build['planned_faces']:,} planned; {build['failed']} failed | {built_tag} |")
    out(f"| Downloaded and discarded | {build['megabytes_downloaded']:,} MB of JPG | {built_tag} |")
    secs = build["shard_seconds"]
    out(f"| Build time | {build['shards']} parallel jobs, {min(secs) / 60:.0f} to {max(secs) / 60:.0f} min each "
        f"({sum(secs) / 3600:.1f} h of runner time in all); {build['pause'] * 1000:.0f} ms pause after every file on each connection; "
        f"hashing itself {build['hash_seconds']:.0f} s in all ({1000 * build['hash_seconds'] / max(1, build['hashed']):.1f} ms per image) | {built_tag} |")
    out(f"| Index file | `index.npz`: **{build['index_bytes'] / 1e6:.1f} MB** on disk (hashes {n * recog.HASH_BITS // 8 / 1e6:.1f} MB before "
        f"compression, plus id, name, set, collector number and the printing-rule fields for each row) | {built_tag} |")
    out(f"| Every record carries {', '.join('`' + k + '`' for k in recog.LINE_FIELDS)} | yes: the build fails otherwise (T-0073) | {tag} |")
    if build["failed_ids"]:
        out(f"\nFaces that could not be fetched (first {len(build['failed_ids'])} Scryfall ids): " + ", ".join(build["failed_ids"]) + ".")

    out("\n## Memory to load, time to search\n")
    out(probe_table(data / "index.npz", tag)[0])

    out("\n## How close different card names come\n")
    t = time.perf_counter()
    dist, who = nearest_other_name(index)
    t_nn = time.perf_counter() - t
    q = np.percentile(dist, [0, 0.1, 1, 5, 25, 50])
    m = recog.AMBIGUOUS_MARGIN
    out(f"For each of the {n:,} indexed faces, the hash distance (of {recog.HASH_BITS} bits) to the nearest face of a *different* "
        f"card name ({t_nn:.0f} s to compute). {tag}\n")
    out("| Smallest | 0.1st percentile | 1st percentile | 5th percentile | 25th percentile | Median |\n| --- | --- | --- | --- | --- | --- |")
    out("| " + " | ".join(f"{v:.0f}" for v in q) + " |\n")
    out("| Nearest different name within | Faces | Share | What the pipeline does |\n| --- | --- | --- | --- |")
    edges = [(0, 0, "identical hash: the picture cannot tell the two names apart"),
             (1, 8, "closer than a photo's own noise: name not trusted"),
             (9, m, f"inside the {m}-bit ambiguity margin: name not trusted whenever both are near the photo"),
             (m + 1, 40, "outside the margin"), (41, 70, "outside the margin"), (71, 256, "further than the no-match limit")]
    for lo, hi, what in edges:
        k = int(((dist >= lo) & (dist <= hi)).sum())
        out(f"| {lo} bits | {k:,} | {100 * k / n:.2f} % | {what} |" if lo == hi else f"| {lo} to {hi} bits | {k:,} | {100 * k / n:.2f} % | {what} |")
    close = dist <= m
    names_close = {index.records[i]["name"] for i in np.flatnonzero(close)}
    out(f"\n**{int(close.sum()):,} faces ({100 * close.mean():.2f} %), of {len(names_close):,} card names, have a different name within "
        f"the {m}-bit margin.** For those the hash alone cannot name the card with confidence; the pipeline reports them for "
        f"review or needs the printed name read. {tag}\n")
    kinds = collections.Counter()
    for i in np.flatnonzero(close):
        a_, b_ = index.records[i], index.records[who[i]]
        kinds["one is a back face" if a_.get("face") or b_.get("face") else
              "same set" if a_["set"] == b_["set"] else
              "both from promo or memorabilia sets" if a_["set_type"] in recog.PROMO_SET_TYPES and b_["set_type"] in recog.PROMO_SET_TYPES
              else "different sets"] += 1
    if kinds:
        out("The close pairs, by a rough kind (first rule that fits): " + "; ".join(f"{v:,} {k}" for k, v in kinds.most_common()) + ".\n")
    out("The 40 closest pairs of different names:\n")
    out("| Distance | Face | Nearest face of another name |\n| --- | --- | --- |")
    seen, shown = set(), 0
    for i in np.argsort(dist, kind="stable"):
        pair = frozenset((index.records[i]["name"], index.records[who[i]]["name"]))
        if pair in seen:
            continue
        seen.add(pair)
        out(f"| {dist[i]} | {label(index.records[i])} | {label(index.records[who[i]])} |")
        shown += 1
        if shown == 40:
            break

    if a.photos:
        out("\n## Review rate against the full index\n")
        summary = score_photos(index, lambda j: faces[rows[j]], a.photos, tag, out)
        summary["index_sha256"] = sha256_of(data / "index.npz")
        if a.summary:
            pathlib.Path(a.summary).write_text(json.dumps(summary, indent=1))


# ---------------------------------------------------------------- test photos (report and score)

PHOTO_TEXT = ("{n:,} faces drawn at random from the index (seed {seed}), each photographed the way `real_eval.py` does it: "
              "that printing's \"large\" JPG, fetched into memory, enlarged, placed on a grey background, rotated, blurred, lit "
              "unevenly and re-compressed (`synth.photograph`, level \"expected\"), then identified against the whole index with "
              "the T-0073 rule. **Not photographs of physical cards.** The photo detail is about 10.6 px per mm: Scryfall's "
              "largest scan is 745 px wide (about 11.7 px per mm), so the camera's roughly 31 px per mm cannot be tried from this data.\n")
FIRST_DRAW = 1200                # T-0074 scored the first 1,200 faces of this seed's permutation


def at_short_side(photo, short):
    """The same photo as a camera of another resolution would hand it over: resized so its short side is `short` px."""
    f = short / min(photo.shape[:2])
    return cv2.resize(photo, None, fx=f, fy=f, interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC)


def score_photos(index, truth_of_row, photos, tag, out, seed=SEED, session=None, sizes=()):
    """Photograph `photos` faces drawn from the index (a seeded permutation of its rows) and identify each against the
    whole index. `truth_of_row(j)` gives the truth for row j with its "large" address and `printings_of_name`, or None
    when no address is known (counted as lost, and no random number is drawn for it). Returns a summary dict.
    The same seed draws the same faces in the same order for any `photos`, so a larger run contains a smaller one.
    Every photo is the same size, so one size of `recog.locate`'s kernel is all this draw can try. `sizes` identifies
    each photo again at other short sides, in a table of their own; "all" and the CI marks stay the full-size ones."""
    import synth
    n = len(index.records)
    out(PHOTO_TEXT.format(n=photos, seed=seed))
    s = session
    if s is None:
        import requests
        s = requests.Session()
        s.headers.update({"User-Agent": UA, "Accept": "image/jpeg,*/*"})
    rng = np.random.default_rng(seed)
    tall, reasons, wrong, lost, times = collections.defaultdict(real_eval.Tally), collections.Counter(), [], 0, []
    by_size, dist = collections.defaultdict(real_eval.Tally), collections.defaultdict(list)
    for k, j in enumerate(rng.permutation(n)[:photos]):
        f = truth_of_row(int(j))
        large = None
        if f is not None:
            large, _ = fetch_image(s, f["large"])
            time.sleep(PAUSE)
        if large is None:
            lost += 1
            continue
        master = cv2.resize(large, (synth.MW, synth.MH), interpolation=cv2.INTER_CUBIC)
        photo = synth.photograph(master, "expected", rng)
        del large, master
        t = time.perf_counter()
        res = index.identify(photo)
        times.append(time.perf_counter() - t)
        if sizes:
            short = min(photo.shape[:2])
            for size, got in [(short, res)] + [(x, index.identify(at_short_side(photo, x))) for x in sizes]:
                by_size[size].add(got, f)
                if got.distance is not None:
                    dist[size].append(got.distance)
        draw = f"draw: photos 1 to {FIRST_DRAW:,}" if k < FIRST_DRAW else f"draw: photos {FIRST_DRAW + 1:,} on"
        for g in ("all", draw, "reprints: " + real_eval.reprint_bucket(f["printings_of_name"]), "frame: " + str(f.get("frame"))):
            tall[g].add(res, f)
        why = "nearest hash is further than the no-match limit" if (res.reason or "").startswith("nearest hash is") else res.reason
        reasons[(res.confident, why)] += 1
        if res.confident and res.card_id != f["id"]:
            wrong.append((f, res))
        if k % 250 == 0:
            print(f"photo {k:,} of {photos:,}", file=sys.stderr, flush=True)
    out(real_eval.HEAD.format("Group"))
    for g in ["all"] + sorted(g for g in tall if g != "all"):
        out(tall[g].row(g))
    t_all = tall["all"]
    out(f"\n**Sent to review: {t_all.n - t_all.conf} of {t_all.n} ({real_eval.pct(t_all.n - t_all.conf, t_all.n)}).** "
        f"Confident and wrong printing: **{t_all.conf_wrong}**; confident with the wrong card name: **{t_all.conf_wrong_name}**. "
        f"{lost} photos could not be made (no address, or image not fetched). {tag}\n")
    out("| Photos | Name reported certain | …of which wrong name | Name certain, printing open | …true printing is in the list | "
        "List of 2 | 3–5 | 6–12 | more than 12 | Name not certain |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    out(f"| {t_all.n} | {t_all.named} | {t_all.named_wrong} | {t_all.named_review} | {t_all.in_cands} | {t_all.sizes['2']} | "
        f"{t_all.sizes['3–5']} | {t_all.sizes['6–12']} | {t_all.sizes['more than 12']} | {t_all.n - t_all.named} |\n")
    out("| Reported | Reason | Photos |\n| --- | --- | --- |")
    for (conf, reason), k in reasons.most_common():
        out(f"| {'confident' if conf else 'review'} | {reason or '(none)'} | {k} |")
    if wrong:
        out("\nConfident and wrong:\n\n| True printing | Reported as | Reason |\n| --- | --- | --- |")
        by_id = {r["id"]: r for r in index.records}
        for f, res in wrong[:40]:
            out(f"| {label(f)} | {label(by_id[res.card_id]) if res.card_id in by_id else '?'} | {res.reason} |")
    if by_size:
        out("\nThe same photos at other sizes (the first row is \"all\" again). `recog.locate`'s kernel follows the short "
            "side, so each row tries another one:\n")
        out(real_eval.HEAD.format("Short side").replace(" |\n", " | Mean hash distance |\n", 1) + " --- |")
        for size, t in by_size.items():
            out(t.row(f"{size} px") + f" {np.mean(dist[size]) if dist[size] else float('nan'):.2f} |")
    if times:
        out(f"\nWhole identification against the full index: {1000 * float(np.mean(times)):.0f} ms mean, "
            f"{1000 * float(np.max(times)):.0f} ms slowest, on the runner (tesseract started per card). {tag}")
    return {"requested": photos, "scored": t_all.n, "lost": lost, "seed": seed, "confident": t_all.conf,
            "confident_wrong_printing": t_all.conf_wrong, "confident_wrong_name": t_all.conf_wrong_name,
            "name_certain_wrong": t_all.named_wrong, "review": t_all.n - t_all.conf, "none": t_all.none,
            "true_printing_in_list": t_all.in_cands, "name_certain_printing_open": t_all.named_review,
            "sizes": {str(size): {"scored": t.n, "confident": t.conf, "confident_wrong_printing": t.conf_wrong,
                                  "name_certain_wrong": t.named_wrong,
                                  "mean_hash_distance": float(np.mean(dist[size])) if dist[size] else None}
                      for size, t in by_size.items()}}


def ci_mark(summary, need=1500):
    """TH-R1a and TH-R1b's CI marks (lanes/qa/thresholds.md section 6): none wrong in at least `need` photos."""
    enough = summary["scored"] >= need
    return {"TH-R1a": enough and summary["confident_wrong_name"] == 0 and summary["name_certain_wrong"] == 0,
            "TH-R1b": enough and summary["confident_wrong_printing"] == 0}


# ---------------------------------------------------------------- verify and score: a stored index, no new image pass

def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_index(index_path, manifest_path):
    """The manifest's sha256 against the file. Returns the manifest; exits on a mismatch or a manifest without one."""
    man = json.loads(pathlib.Path(manifest_path).read_text())
    want = (man.get("sha256") or "").lower()
    if len(want) != 64:
        sys.exit(f"{manifest_path} has no sha256 for index.npz")
    got = sha256_of(index_path)
    if got != want:
        sys.exit(f"{index_path} is sha256 {got}; {manifest_path} says {want}. Not using it.")
    return man


def cmd_verify(a):
    man = verify_index(a.index, a.manifest)
    print(f"index.npz matches index.json: sha256 {man['sha256']}, {man.get('faces')} faces, built from {man.get('bulk_file')}")


def addresses(cards):
    """(id, face) -> that face's "large" address, from slimmed Default Cards records (real_eval.slim)."""
    return {(c["id"], i): f["large"] for c in cards for i, f in enumerate(c["faces"])}


def truth_rows(records, large_of):
    """A truth function for score_photos over index records: printings_of_name counted in the index itself (every
    printing is in it, so this is the count the build's plan used), the address from `large_of`."""
    n_print = collections.Counter()
    seen = set()
    for r in records:
        if r["id"] not in seen:
            seen.add(r["id"])
            n_print[r["name"]] += 1

    def truth(j):
        r = records[j]
        url = large_of.get((r["id"], r.get("face", 0)))
        return None if url is None else {**r, "large": url, "printings_of_name": n_print[r["name"]]}
    return truth


def cmd_score(a):
    man = verify_index(a.index, a.manifest) if a.manifest else {}
    index = recog.Index.load(a.index)
    bad = missing_line_fields(index.records)
    if bad:
        sys.exit(f"{len(bad)} index records lack {recog.LINE_FIELDS}")
    if a.plan:                                              # the refresh: its plan already holds every address
        stats = json.loads((pathlib.Path(a.plan) / "plan-stats.json").read_text())
        man = man or stats
        address_file, updated, t_dl = stats["bulk_file"], stats["bulk_updated_at"], stats["bulk_download_seconds"]
        large_of = {(f["id"], f["face"]): f["large"] for f in load_plan(a.plan)}
    else:
        entry, uri, bulk, t_dl = real_eval.download_bulk(a.tmp)     # the one api.scryfall.com request
        address_file, updated = uri.rsplit("/", 1)[-1], entry.get("updated_at")
        cards = [c for c in (real_eval.slim(x) for x in recog.read_bulk(str(bulk))) if c]
        bulk.unlink()
        large_of = addresses(cards)
        del cards
    sha = sha256_of(a.index)
    ids = {r["id"] for r in index.records}
    no_addr = sum(1 for r in index.records if (r["id"], r.get("face", 0)) not in large_of)
    url = run_url()
    tag = f"[verified: {url or 'local run'}, {time.strftime('%Y-%m-%d', time.gmtime())}]"
    out = print
    out("# Recognition prototype — test photos scored against the stored full index\n")
    out("Generated by `software/recognition/full_index.py score` in the `vision-index` workflow (T-0185). Do not edit by hand.")
    out(f"Run: {url or 'local run, not CI'} · commit `{os.environ.get('GITHUB_SHA', 'unknown')[:10]}`. Every figure is from that run: {tag}.\n")
    out("**No image pass in this step.** The index is " + ("this run's refresh. " if a.plan else
        "the stored one, checked against its manifest; nothing was hashed again. ") +
        "The only images fetched are the test photos' own \"large\" JPGs, one per photo, each made into a photo in memory "
        "and dropped. Their addresses come from " + ("the Default Cards file the index was planned from" if a.plan else
        "one fresh copy of Default Cards (one request to `api.scryfall.com`, the bulk-data listing)")
        + ", because the index holds no addresses.\n")
    out("| | | Tag |\n| --- | --- | --- |")
    out(f"| Index | {a.built_by or a.index}: {len(index.records):,} faces of {len(ids):,} printings; "
        f"built from `{man.get('bulk_file', 'unknown')}`; sha256 `{sha}` "
        f"{'matches its manifest' if a.manifest else '(no manifest given)'} | {tag} |")
    out(f"| Addresses | `{address_file}` (updated {updated}), downloaded in {t_dl:.1f} s; "
        f"{no_addr:,} index faces have no address in it (printing dropped or re-imaged since the index was built) | {tag} |\n")
    out("## Review rate against the full index\n")
    summary = score_photos(index, truth_rows(index.records, large_of), a.photos, tag, out, sizes=a.sizes)
    marks = ci_mark(summary, a.need)
    out(f"\n## The CI marks (`lanes/qa/thresholds.md` section 6)\n")
    out("| Threshold | CI mark | This run | Met | Tag |\n| --- | --- | --- | --- | --- |")
    out(f"| TH-R1a wrong name reported as certain | 0 in at least {a.need:,} | {summary['confident_wrong_name']} confident, "
        f"{summary['name_certain_wrong']} name-certain, in {summary['scored']:,} | **{'met' if marks['TH-R1a'] else 'not met'}** | {tag} |")
    out(f"| TH-R1b wrong printing reported as `exact`, on the full-size index | 0 in at least {a.need:,} | "
        f"{summary['confident_wrong_printing']} in {summary['scored']:,} | **{'met' if marks['TH-R1b'] else 'not met'}** | {tag} |")
    out("\nThe photos are degraded Scryfall scans, not photographs of cards: B-001 keeps its own marks.")
    summary.update({"marks": marks, "need": a.need, "index_sha256": sha, "address_file": address_file,
                    "index_faces_without_address": no_addr, "run": url})
    if a.summary:
        pathlib.Path(a.summary).write_text(json.dumps(summary, indent=1))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan"); p.add_argument("--out", required=True); p.add_argument("--tmp", default="/tmp"); p.add_argument("--limit", type=int, default=0); p.set_defaults(fn=cmd_plan)
    b = sub.add_parser("build"); b.add_argument("--data", required=True); b.add_argument("--shard", type=int, required=True); b.add_argument("--of", type=int, required=True); b.set_defaults(fn=cmd_build)
    m = sub.add_parser("merge"); m.add_argument("--data", required=True); m.add_argument("--shards", required=True); m.set_defaults(fn=cmd_merge)
    r = sub.add_parser("report"); r.add_argument("--data", required=True); r.add_argument("--photos", type=int, default=0); r.add_argument("--summary", default=""); r.set_defaults(fn=cmd_report)
    q = sub.add_parser("probe"); q.add_argument("--index", required=True); q.set_defaults(fn=cmd_probe)
    y = sub.add_parser("memory"); y.add_argument("--index", required=True); y.add_argument("--built-by", default=""); y.set_defaults(fn=cmd_memory)
    st = sub.add_parser("station-time"); st.add_argument("--index", required=True); st.add_argument("--photos", type=int, default=20)
    st.add_argument("--limit", type=float, default=STATION_TIME_LIMIT); st.add_argument("--no-ocr", action="store_true")
    st.add_argument("--summary", default=""); st.set_defaults(fn=cmd_station_time)
    v = sub.add_parser("verify"); v.add_argument("--index", required=True); v.add_argument("--manifest", required=True); v.set_defaults(fn=cmd_verify)
    c = sub.add_parser("score"); c.add_argument("--index", required=True); c.add_argument("--manifest", default="")
    c.add_argument("--photos", type=int, default=1500); c.add_argument("--need", type=int, default=1500)
    c.add_argument("--sizes", type=int, nargs="*", default=[], help="identify every photo again with its short side at these px")
    c.add_argument("--plan", default="", help="read the addresses from this plan instead of Default Cards")
    c.add_argument("--tmp", default="/tmp"); c.add_argument("--built-by", default=""); c.add_argument("--summary", default="")
    c.set_defaults(fn=cmd_score)
    a = ap.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
