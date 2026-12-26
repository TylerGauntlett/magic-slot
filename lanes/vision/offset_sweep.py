#!/usr/bin/env python3
"""Is the card still read when the station's stored X/Y offset changes after the camera was calibrated? (T-0325)

    python3 lanes/vision/offset_sweep.py                 # both parts, about an hour on two CPUs
    python3 lanes/vision/offset_sweep.py --n 20 --index 400     # a smoke run
    python3 lanes/vision/offset_sweep.py --only walls    # part 2 alone, about a minute

**Part 1, the picture.** The station of ICD-06 section 1a with its bridge and its light, drawn by `synth.station_photo`,
each photo identified through a calibration `recog.calibrate()` makes for it from five pictures. After the calibration
the card's place moves by d mm **across and along at once**, a quarter of the photos toward each corner, so the card is
1.41 d from where it was: the worst direction for a stored offset whose dx and dy change by d. Two things can move it:
  card      only the card (and the head): the offset was measured again, or the gantry goes elsewhere, over a bin that stands still;
  station   card, walls and bridge together: the bin was seated again and the offset follows it, over a camera that stands still.
`kept` uses the calibration from before the move, `retaken` a new one from five pictures after it. For `station` a
retaken one sees the first row's picture again. Cards, poses, noise and calibration pictures are the same in every row of a level,
so "lost" and "gained" count the photos that change against the first row.

**Part 2, the offset.** The service's calibration job (`software/service/calibration.py`) run twice on one built wall in the
twin: how far apart are the station's two offsets when nothing has moved? Drawn stand-ins and a model: every figure is [assumed].
"""
import argparse
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bridge_sweep as B  # noqa: E402  (puts software/recognition on the path)
import recog  # noqa: E402
import station_geometry as G  # noqa: E402
import synth  # noqa: E402

PX = synth.PX_PER_MM
SHIFTS = (0.5, 1.0, 2.0, 3.0)                         # the task asks for 0.5, 1 and 2; 3.0 is a pocket offset's own limit
FAR = 5.0                                             # a bin seated again from one end of the +-2.5 mm the twin assumes to the other
CORNERS = ((1, 1), (-1, 1), (1, -1), (-1, -1))
CASES = [("nothing", 0.0, "kept")] + [(what, d, cal) for what, cal in (("card", "kept"), ("card", "retaken"), ("station", "kept"))
                                      for d in SHIFTS] + [("station", FAR, "kept")]


def run(job):
    n_index, n, level, what, d, which = job
    if n_index not in B.STATE:
        B.STATE[n_index] = B.build(n_index, seed=1)[:3]
    recs, specs, index = B.STATE[n_index]
    cv2.setNumThreads(1)
    look = dict(level=level, margin=1.36, bridge=B.bar(), falloff=G.bridge()["light"])
    order = np.random.default_rng(51).permutation(len(recs))
    master = lambda j: B.card_and_alpha(synth.render(**specs[recs[order[j % len(order)]]["id"]]), False)[0]     # noqa: E731

    def moved(corner):
        at = tuple(d * s for s in corner)
        return dict(card_at_mm=at, walls_at_mm=at if what == "station" else (0.0, 0.0))

    def pool(corner):
        shots, empty = [], None
        for j in range(B.CAL_SHOTS):
            photo, e, _ = synth.station_photo(master(n + j), np.random.default_rng([52, j]), **look,
                                              **(moved(corner) if which == "retaken" else {}))
            shots.append(photo)
            empty = e if j == 0 else empty
        return shots, empty, {id(p): recog.locate_on_difference(p, empty) for p in shots}

    pools = {c: pool(c) for c in (CORNERS if which == "retaken" else CORNERS[:1])}
    find, out = recog.locate_on_difference, []
    for i in range(n):
        r, corner = recs[order[i % len(order)]], CORNERS[i % 4]
        photo, _, nominal = synth.station_photo(master(i), np.random.default_rng([53, i]), **look, **moved(corner))
        shots, empty, found = pools.get(corner) or pools[CORNERS[0]]
        use = np.random.default_rng([54, i]).choice(B.CAL_SHOTS, recog.CALIBRATION_CARDS, replace=False)
        try:
            recog.locate_on_difference = lambda p, e: found[id(p)]
            cal = recog.calibrate(empty, [shots[j] for j in use], PX)
        finally:
            recog.locate_on_difference = find
        res = index.identify(photo, station=cal)
        out.append(dict(name=res.outcome != "none" and res.name == r["name"], conf=bool(res.confident),
                        wrong=bool(res.confident) and res.card_id != r["id"],
                        off=np.abs(cal.place + np.float32(cal.window[:2]) - nominal).max() / PX))
    return out


def picture(a, pool):
    print("## 1. The picture\n")
    print("| Level | What moved | By, each way | Calibration | Name right | Confident | Lost / gained against nothing moved | "
          "Confident and wrong | Calibrated place off, mean |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    futures = [(lv, c, pool.submit(run, (a.index, a.n, lv, *c))) for lv in ("expected", "harsh") if a.only in ("", lv) for c in CASES]
    base = {}
    for lv, (what, d, which), f in futures:
        s = f.result()
        b = base.setdefault(lv, s)
        t = lambda k: sum(x[k] for x in s)                       # noqa: E731
        lost, gained = (sum(p["conf"] and not q["conf"] for p, q in zip(*pair)) for pair in ((b, s), (s, b)))
        print(f"| {lv} | {what} | {d:.1f} mm | {which} | {100 * t('name') / a.n:.1f} % | {100 * t('conf') / a.n:.1f} % | "
              f"{'—' if s is b else f'{lost} / {gained}'} | {t('wrong')} | {np.mean([x['off'] for x in s]):.2f} mm |", flush=True)


def twice(job):
    noise, seed = job
    root = os.path.dirname(os.path.dirname(HERE))
    sys.path[:0] = [os.path.join(root, d) for d in ("lanes/fw", "simulation/twin", "software/service")]
    import calibration_sim as F
    from as_built import ASSUMED
    t = F.build(ASSUMED, noise, seed)
    st, got = t.layout.station[0], []
    try:
        for _ in range(2):
            F.run_job(t, "service")
            got.append(t.offsets[st])
    except F.C.CalibrationStopped:
        return None
    return max(abs(p - q) for p, q in zip(*got)), max(map(abs, got[0]))


def walls(a, pool):
    print("\n## 2. The station's offset, calibrated twice on a wall that did not move\n")
    print("Three columns, the build errors the twin assumes. The larger of |change of dx| and |change of dy|.\n")
    print("| Touch noise, sd | Walls | Stopped | Changed at all | Median | 95 of 100 | Largest | The first offset itself, median and largest |\n"
          "| --- | --- | --- | --- | --- | --- | --- | --- |")
    for noise in (0.02, 0.05, 0.07):
        got = list(pool.map(twice, [(noise, s) for s in range(a.walls)]))
        ok = [g for g in got if g]
        ch, first = np.array(ok).T
        print(f"| {noise:.2f} mm | {len(ok)} | {len(got) - len(ok)} | {100 * np.mean(ch > 0):.0f} % | {np.median(ch):.3f} mm | "
              f"{np.quantile(ch, 0.95):.3f} mm | {ch.max():.3f} mm | {np.median(first):.2f} and {first.max():.2f} mm |", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--index", type=int, default=2000)
    ap.add_argument("--walls", type=int, default=100)
    ap.add_argument("--only", default="", choices=["", "expected", "harsh", "walls"])
    ap.add_argument("--jobs", type=int, default=os.cpu_count())
    a = ap.parse_args()
    print("# The station's stored offset changes after the camera was calibrated (T-0325)\n")
    print(f"Generated by `python3 lanes/vision/offset_sweep.py`: part 1 on drawn stand-in cards, index of {a.index} printings, {a.n} "
          "photos a row; part 2 on the twin. What each column means is in the script's docstring. Tag for use elsewhere: "
          "`[assumed]` (synthetic).\n")
    with ProcessPoolExecutor(a.jobs) as pool:
        if a.only != "walls":
            picture(a, pool)
        if a.only in ("", "walls"):
            walls(a, pool)


if __name__ == "__main__":
    main()
