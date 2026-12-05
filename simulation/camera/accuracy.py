#!/usr/bin/env python3
"""Score the recognition prototype (T-0017's pipeline, `software/recognition/recog.py`) on the synthetic station
camera instead of `synth.photograph` (T-0042).

    python3 simulation/camera/accuracy.py                  # 60 printings, 40 pictures a level, half-size frames
    python3 simulation/camera/accuracy.py --n 300 --pics 200 --scale 1.0
    python3 simulation/camera/accuracy.py --sweep tilt_deg=0,2,4,6,8   # one parameter across a range

Same stand-in cards and same index as `software/recognition/evaluate.py`; only the photograph differs. The output
is a Markdown table. Numbers it prints are computed from [assumed] camera parameters (`camera.Degradation`), never
[measured]: no physical card has been photographed (B-001).
"""
import argparse
import pathlib
import statistics
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent / "software" / "recognition"))

import camera as C  # noqa: E402
import recog  # noqa: E402
import synth  # noqa: E402


def build(n, seed):
    recs, specs = synth.make_collection(n, seed=seed)
    hashes = [recog.hash_card(synth.reference_image(synth.render(**specs[r["id"]]))) for r in recs]
    return recs, specs, recog.Index([recog.record_from_scryfall(r) for r in recs], hashes)


def score(index, recs, specs, deg, pics, seed, scale, use_ocr=True):
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(recs))
    picks = [recs[order[i % len(recs)]] for i in range(pics)]
    cam_card = {"r": None}
    cam = C.SyntheticCamera(lambda: (synth.render(**specs[cam_card["r"]["id"]]), {"id": cam_card["r"]["id"]}),
                            deg, seed=seed, scale=scale)
    s = dict(n=0, name=0, exact=0, conf=0, conf_wrong=0, none=0, t_cap=[], t_id=[])
    for r in picks:
        cam_card["r"] = r
        t0 = time.perf_counter()
        frame = cam.capture()
        t1 = time.perf_counter()
        res = index.identify(frame.image, use_ocr=use_ocr)
        s["t_cap"].append(t1 - t0)
        s["t_id"].append(time.perf_counter() - t1)
        s["n"] += 1
        s["name"] += res.name == r["name"]
        s["exact"] += res.card_id == r["id"]
        s["conf"] += res.confident
        s["conf_wrong"] += res.confident and res.card_id != r["id"]
        s["none"] += res.card_id is None
    return s


def pct(a, b):
    return "—" if not b else f"{100 * a / b:.1f} %"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=60, help="printings in the index")
    ap.add_argument("--pics", type=int, default=40, help="pictures per level")
    ap.add_argument("--scale", type=float, default=0.5, help="sensor read scale (1 = 4608 x 2592)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--levels", default="clean,expected,harsh")
    ap.add_argument("--no-ocr", action="store_true")
    ap.add_argument("--sweep", help="one Degradation field over values on the 'expected' level, e.g. tilt_deg=0,2,4,6")
    a = ap.parse_args()
    recs, specs, index = build(a.n, a.seed)
    print(f"Stand-in cards: {a.n} printings, {a.pics} pictures per level, frames {round(4608 * a.scale)} x "
          f"{round(2592 * a.scale)}, seed {a.seed}, OCR {'off' if a.no_ocr else 'on'}. Computed from [assumed] "
          "camera parameters.\n")
    print("| Level | Name right | Printing right | Confident | Confident and wrong | No card | Capture s | Identify s |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    if a.sweep:
        key, vals = a.sweep.split("=")
        runs = [(f"expected, {key} = {v}", C.LEVELS["expected"].replace(**{key: type(getattr(C.LEVELS["expected"], key))(float(v))}))
                for v in vals.split(",")]
    else:
        runs = [(lvl, C.LEVELS[lvl]) for lvl in a.levels.split(",")]
    for lvl, deg in runs:
        s = score(index, recs, specs, deg, a.pics, a.seed, a.scale, use_ocr=not a.no_ocr)
        print(f"| {lvl} | {pct(s['name'], s['n'])} | {pct(s['exact'], s['n'])} | {pct(s['conf'], s['n'])} | "
              f"{s['conf_wrong']} | {s['none']} | {statistics.mean(s['t_cap']):.2f} | {statistics.mean(s['t_id']):.2f} |")


if __name__ == "__main__":
    main()
