#!/usr/bin/env python3
"""Command line for the recognition prototype (T-0017).

  cli.py demo-data DIR [--n 200]                 write stand-in data in the same layout as real data
  cli.py build-index --bulk FILE --images DIR --out index.npz
  cli.py identify --index index.npz PHOTO [PHOTO ...]

Layout expected by build-index, for real or stand-in data:
  FILE         a Scryfall bulk file (Default Cards): one JSON array of card objects
  DIR/<id>.jpg the "normal" image (488 x 680) of each card, named by its Scryfall id
Cards with no image file, or whose image_status is "missing" or "placeholder", are skipped and counted.
"""
import argparse
import json
import pathlib
import sys
import time

import cv2
import numpy as np

import recog


def demo_data(a):
    import synth
    out = pathlib.Path(a.dir)
    (out / "images").mkdir(parents=True, exist_ok=True)
    (out / "photos").mkdir(exist_ok=True)
    recs, specs = synth.make_collection(a.n, seed=a.seed)
    rng = np.random.default_rng(a.seed)
    for i, r in enumerate(recs):
        master = synth.render(**specs[r["id"]])
        cv2.imwrite(str(out / "images" / (r["id"] + ".jpg")), synth.reference_image(master), [cv2.IMWRITE_JPEG_QUALITY, 85])
        if i < a.photos:
            cv2.imwrite(str(out / "photos" / (r["id"] + ".jpg")), synth.photograph(master, "expected", rng))
    (out / "bulk.json").write_text("[\n" + ",\n".join(json.dumps(r) for r in recs) + "\n]\n")
    print(f"wrote {len(recs)} stand-in cards and {min(a.photos, len(recs))} photos to {out}")


def build_index(a):
    images = pathlib.Path(a.images)
    records, hashes, skipped, t = [], [], 0, time.perf_counter()
    for card in recog.read_bulk(a.bulk):
        if card.get("image_status") in ("missing", "placeholder"):
            skipped += 1
            continue
        img = cv2.imread(str(images / (card["id"] + ".jpg")))
        if img is None:
            skipped += 1
            continue
        if img.shape[:2] != (recog.CANON_H, recog.CANON_W):
            img = cv2.resize(img, (recog.CANON_W, recog.CANON_H), interpolation=cv2.INTER_AREA)
        records.append(recog.record_from_scryfall(card))
        hashes.append(recog.hash_card(img))
    if not records:
        sys.exit("no card had an image: nothing indexed")
    recog.Index(records, hashes).save(a.out)
    print(f"indexed {len(records)} printings, skipped {skipped}, in {time.perf_counter() - t:.1f} s -> {a.out}")


def identify(a):
    index = recog.Index.load(a.index)
    for p in a.photos:
        img = cv2.imread(p)
        if img is None:
            print(json.dumps({"photo": p, "error": "cannot read image"}))
            continue
        r = index.identify(img, use_ocr=not a.no_ocr)
        rec = next((x for x in index.records if x["id"] == r.card_id), {})
        print(json.dumps({"photo": p, "outcome": r.outcome, "id": r.card_id, "name": r.name, "set": rec.get("set"),
                          "collector_number": rec.get("collector_number"), "confident": r.confident,
                          "name_confident": r.name_confident, "candidates": r.candidates,
                          "confidence": r.confidence, "reason": r.reason, "hash_distance": r.distance,
                          "seconds": round(sum(r.timings.values()), 3)}))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("demo-data")
    d.add_argument("dir"); d.add_argument("--n", type=int, default=200)
    d.add_argument("--photos", type=int, default=10); d.add_argument("--seed", type=int, default=1)
    d.set_defaults(fn=demo_data)
    b = sub.add_parser("build-index")
    b.add_argument("--bulk", required=True); b.add_argument("--images", required=True); b.add_argument("--out", required=True)
    b.set_defaults(fn=build_index)
    i = sub.add_parser("identify")
    i.add_argument("--index", required=True); i.add_argument("--no-ocr", action="store_true"); i.add_argument("photos", nargs="+")
    i.set_defaults(fn=identify)
    a = ap.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
