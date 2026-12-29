#!/usr/bin/env python3
"""Is the card still found with the bridge across position 7's opening in the picture? (T-0468, ADR-0020 Amendment 1)

    python3 lanes/vision/bridge_sweep.py                 # all cases, about 65 min on two CPUs
    python3 lanes/vision/bridge_sweep.py --n 20 --index 400     # a smoke run
    python3 lanes/vision/bridge_sweep.py --only harsh    # cases whose name holds the word

The station of ICD-06 section 1a drawn by `synth.station_photo`, each photo identified through a calibration that
`recog.calibrate()` makes for it from five pictures (five of 30, as BACKGROUND-SWEEP.md section 10), at the levels
`expected` and `harsh`. Every case of a group has the same cards, poses, noise and choice of calibration pictures, so
a photo can be compared with itself: "lost" and "gained" count the photos that change between the group's first case
(no bar) and this one. Bar and light come from `station_geometry.bridge()`. Drawn stand-ins: every figure is [assumed].
"""
import argparse
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from background_sweep import card_and_alpha  # noqa: E402  (puts software/recognition on the path)
import recog  # noqa: E402
import station_geometry as G  # noqa: E402
import synth  # noqa: E402
from evaluate import build  # noqa: E402

PX = synth.PX_PER_MM
CAL_SHOTS = 30


def bar(reflects=0.2, inward=0.0, shaded=True, drawn=True):
    """A StationBridge printed in a colour that reflects this share. inward: its near edge moved toward the card, mm at the bar."""
    y0, y1, _ = G._bridge_section()
    b = G.bridge(y0=y0 - inward, y1=y1)
    lost = b["lost"].mean(axis=1)
    light = tuple((float(y), float(1 - v)) for y, v in zip(b["ys"], lost) if y > 0) + ((50.0, float(1 - b["wall_lost"])),)
    far = 1e3
    return synth.StationBridge(b["top"] if drawn else far, b["under"] if drawn else far, b["far"] if drawn else far,
                               G.level_of(b["side"], reflects), G.level_of(b["below"], reflects), b["blur_sigma"],
                               light if shaded else ((0.0, 1.0), (50.0, 1.0)))


BARS = [("no bar", None), ("mid-grey, as the walls", {}), ("white", dict(reflects=0.85)), ("black", dict(reflects=0.05))]
PARTS = [("the bar without its shadow", dict(shaded=False)), ("the shadow without the bar", dict(drawn=False))]
GROUPS = [                                            # (name, level, white border, light falls off to the corners, bars)
    ("expected, even light", "expected", False, False, BARS[:2]),
    ("harsh, even light", "harsh", False, False, BARS[:2]),
    ("expected, light as computed", "expected", False, True, BARS + PARTS),
    ("harsh, light as computed", "harsh", False, True, BARS + PARTS),
    ("expected, light as computed, white border", "expected", True, True, BARS[:2]),
    ("harsh, light as computed, white border", "harsh", True, True, BARS[:2]),
    ("expected, light as computed, a wider bar", "expected", False, True,
     [BARS[0]] + [(f"mid-grey, {v:.0f} mm nearer the card", dict(inward=v)) for v in (1.0, 2.0, 3.0)]),
]
STATE = {}


def run(job):
    n_index, n, level, white, falloff, kw, mirror, bow, cal_bows = (*job, *(None, None, (None,))[len(job) - 6:])
    # mirror: a synth.StationMirror (cable_sweep.py); bow, cal_bows: a synth.StationBow, and those of the calibration's cards in turn (bowed_sweep.py)
    if n_index not in STATE:
        STATE[n_index] = build(n_index, seed=1)[:3]
    recs, specs, index = STATE[n_index]
    cv2.setNumThreads(1)
    look = dict(level=level, margin=1.36, bridge=None if kw is None else bar(**kw), falloff=G.bridge()["light"] if falloff else None,
                mirror=mirror)
    order = np.random.default_rng(51).permutation(len(recs))
    master = lambda j: card_and_alpha(synth.render(**specs[recs[order[j % len(order)]]["id"]]), white)[0]     # noqa: E731
    cal_shots = []
    for j in range(CAL_SHOTS):
        photo, e, nominal = synth.station_photo(master(n + j), np.random.default_rng([52, j]), bow=cal_bows[j % len(cal_bows)], **look)
        cal_shots.append(photo)
        empty = e if j == 0 else empty
    # calibrate() looks for the card in each of its pictures; every picture is in many calibrations, so once is enough
    found = {id(p): recog.locate_on_difference(p, empty) for p in cal_shots}
    look_up = lambda p, e: found[id(p)]                                  # noqa: E731
    find = recog.locate_on_difference
    out = []
    for i in range(n):
        r = recs[order[i % len(order)]]
        photo, _, _ = synth.station_photo(master(i), np.random.default_rng([53, i]), bow=bow, **look)
        use = np.random.default_rng([54, i]).choice(CAL_SHOTS, recog.CALIBRATION_CARDS, replace=False)
        try:
            recog.locate_on_difference = look_up
            cal = recog.calibrate(empty, [cal_shots[j] for j in use], PX)
        except ValueError:
            out.append(dict(refused=True, name=False, conf=False, wrong=False, off=np.nan, end=np.nan))
            continue
        finally:
            recog.locate_on_difference = find
        res = index.identify(photo, station=cal)
        out.append(dict(refused=False, name=res.outcome != "none" and res.name == r["name"], conf=bool(res.confident),
                        wrong=bool(res.confident) and res.card_id != r["id"],
                        off=np.abs(cal.place + np.float32(cal.window[:2]) - nominal).max() / PX,
                        end=(cal.window[1] + cal.window[3] - photo.shape[0] / 2) / PX))      # where the window ends, mm
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--index", type=int, default=2000)
    ap.add_argument("--only", default="")
    ap.add_argument("--jobs", type=int, default=os.cpu_count())
    a = ap.parse_args()
    groups = [g for g in GROUPS if a.only in g[0]]
    print("# The bridge in the station's picture (T-0468)\n")
    print(f"Generated by `python3 lanes/vision/bridge_sweep.py`: drawn stand-in cards, index of {a.index} printings, {a.n} photos a "
          "row. What each column means is in the script's docstring. Tag for use elsewhere: `[assumed]` (synthetic).\n")
    print("| Case | Bar | Name right | Confident | Lost / gained against no bar | Confident and wrong | Calibrations refused | "
          "Place off, mean | Pictures with the bar in the window |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    with ProcessPoolExecutor(a.jobs) as pool:
        futures = [(g, [(name, kw, pool.submit(run, (a.index, a.n, *g[1:4], kw))) for name, kw in g[4]]) for g in groups]
        for g, cases in futures:
            base = None
            for name, kw, f in cases:
                s = f.result()
                base = base or s
                t = lambda k: sum(x[k] for x in s)                       # noqa: E731
                lost, gained = (sum(p["conf"] and not q["conf"] for p, q in zip(*pair)) for pair in ((base, s), (s, base)))
                b = None if kw is None else bar(**kw)
                seen = "—" if b is None or b.top_mm > 100 else f"{100 * np.mean([x['end'] > b.top_mm for x in s]):.0f} %"
                print(f"| {g[0]} | {name} | {100 * t('name') / a.n:.1f} % | {100 * t('conf') / a.n:.1f} % | "
                      f"{'—' if s is base else f'{lost} / {gained}'} | {t('wrong')} | {t('refused')} | "
                      f"{np.nanmean([x['off'] for x in s]):.2f} mm | {seen} |", flush=True)


if __name__ == "__main__":
    main()
