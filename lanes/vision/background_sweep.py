#!/usr/bin/env python3
"""What the camera may see round the card: sweep the background in the synthetic photo (T-0108).

    python3 lanes/vision/background_sweep.py                    # about 60 minutes on one CPU (0.7 s a photo)
    python3 lanes/vision/background_sweep.py --sections 1 4     # only some sections; the header is printed once
    python3 lanes/vision/background_sweep.py --quick            # smaller sets, a smoke run

Same stand-in cards, index and "expected" photo level as `software/recognition/evaluate.py` (T-0017), with four
things varied one at a time round the tested case (uniform grey 110 of 255, about 10 mm of it round the card):

1. the background's grey level, for black-bordered and white-bordered cards;
2. a band of another level hugging the card's edge (what a gap between card and wall shows), 0 to 5 mm wide;
3. a brightness slope across the background (uneven light on the walls), as a +-amplitude round 110;
4. how much background is in the picture: the photo cropped to the card plus m mm a side, card within +-1.5 mm;
5. the card's calibrated place offered to the hash search as a third candidate, against a dark band;
6. finding the card against a picture of the empty station taken at calibration, against a slope and a band.

White-bordered cards are the stand-ins with their border repainted white; their collector line is printed white, so
it vanishes and fewer of them are confident in every row. Compare white rows with each other, not with black rows.

Drawn stand-ins, not Magic cards and not camera photographs: every figure is [assumed] for real use. It says which
way and roughly how far each variable can go before recognition degrades; B-001 part A measures the real station.
"""
import argparse
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "software", "recognition"))
import recog  # noqa: E402
import synth  # noqa: E402
from evaluate import build  # noqa: E402

PX = synth.PX_PER_MM
WHITE = 232


def card_and_alpha(master, white_border):
    card = master.copy()
    if white_border:                                   # the stand-in's border is exactly (18, 18, 18)
        card[(card == 18).all(axis=2)] = WHITE
    r = int(2.5 * PX)
    alpha = np.zeros((synth.MH, synth.MW), np.uint8)
    cv2.rectangle(alpha, (r, 0), (synth.MW - r, synth.MH), 255, -1)
    cv2.rectangle(alpha, (0, r), (synth.MW, synth.MH - r), 255, -1)
    for c in ((r, r), (synth.MW - r, r), (r, synth.MH - r), (synth.MW - r, synth.MH - r)):
        cv2.circle(alpha, c, r, 255, -1)
    return card, alpha


CALIBRATED = {"quad": None}
EMPTY = {"img": None}                                 # section 6: the station photographed empty at calibration                         # section 5: where calibration says the card is
_locate = recog.locate


def locate_with_calibration(photo_bgr):
    found = _locate(photo_bgr)
    return ([CALIBRATED["quad"]] if CALIBRATED["quad"] is not None else []) + found


def locate_on_difference(photo_bgr):
    """recog.locate's rule, run on |photo - empty station| scaled to the photo's brightness, with background 0."""
    g = cv2.cvtColor(photo_bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    e = cv2.cvtColor(np.clip(EMPTY["img"], 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    h, w = g.shape
    k = max(8, min(h, w) // 40)
    corners = (slice(0, k), slice(0, k)), (slice(0, k), slice(-k, None)), (slice(-k, None), slice(0, k)), \
        (slice(-k, None), slice(-k, None))
    gain = np.median([g[c].mean() / max(1.0, e[c].mean()) for c in corners])
    d = np.abs(g - gain * e)
    d = np.clip(d, 0, 255).astype(np.uint8)
    return _locate(cv2.cvtColor(d, cv2.COLOR_GRAY2BGR))


def photograph(master, rng, bg=110, white_border=False, band_mm=0.0, band_level=20, slope=0.0,
               crop_mm=None, shift_mm=None, rot_deg=None):
    """synth.photograph's 'expected' level, plus the four variables above."""
    p = dict(synth.LEVELS["expected"])
    if shift_mm is not None:
        p["shift"] = shift_mm
    if rot_deg is not None:
        p["rot"] = rot_deg
    MH, MW = synth.MH, synth.MW
    H, W = int(MH * 1.25), int(MW * 1.30)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    canvas = np.full((H, W), float(bg), np.float32)
    if slope:                                          # a straight slope across the long way, -slope to +slope
        canvas += slope * (2 * yy / (H - 1) - 1)
    canvas = np.repeat(canvas[..., None], 3, axis=2)
    card, alpha = card_and_alpha(master, white_border)
    ang = rng.uniform(-p["rot"], p["rot"]) + (180 if rng.random() < 0.5 else 0)
    sc = rng.uniform(0.97, 1.03)
    shift = p["shift"] * PX
    m = cv2.getRotationMatrix2D((MW / 2, MH / 2), ang, sc)
    dx, dy = rng.uniform(-shift, shift), rng.uniform(-shift, shift)
    m[0, 2] += (W - MW) / 2 + dx
    m[1, 2] += (H - MH) / 2 + dy
    wc = cv2.warpAffine(card, m, (W, H), flags=cv2.INTER_LINEAR)
    wa = cv2.warpAffine(alpha, m, (W, H), flags=cv2.INTER_LINEAR)
    if band_mm > 0:                                    # a band of band_level hugging the card's outline
        k = int(round(2 * band_mm * PX)) | 1
        grown = cv2.dilate(wa, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
        b = (grown.astype(np.float32) / 255)[..., None]
        canvas = canvas * (1 - b) + band_level * b
    nominal = np.zeros((H, W), np.uint8)               # the empty station: same background, no card
    nominal[(H - MH) // 2:(H + MH) // 2, (W - MW) // 2:(W + MW) // 2] = 255
    if band_mm > 0:                                    # with no card, the card's place and the band show what is above
        k = int(round(2 * band_mm * PX)) | 1
        grown = cv2.dilate(nominal, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
        b = (grown.astype(np.float32) / 255)[..., None]
        EMPTY["img"] = canvas * (1 - b) + band_level * b
    else:
        EMPTY["img"] = canvas.copy()
    a = (wa.astype(np.float32) / 255)[..., None]
    img = canvas * (1 - a) + wc * a
    if p["glare"] > 0 and rng.random() < 0.7:
        gx, gy = rng.uniform(0.25, 0.75) * W, rng.uniform(0.2, 0.8) * H
        g = np.exp(-(((xx - gx) / (W * 0.18)) ** 2 + ((yy - gy) / (H * 0.10)) ** 2))
        img = img + (255 - img) * (g[..., None] * p["glare"] * rng.uniform(0.5, 1.0))
    img = img * rng.uniform(1 - p["gain"], 1 + p["gain"])
    img = img * (1 + rng.uniform(-p["tint"], p["tint"], 3))
    img = cv2.GaussianBlur(img, (0, 0), rng.uniform(0.3, 1.0) * p["blur"] + 0.01)
    img = img + rng.normal(0, p["noise"], img.shape)
    ox = oy = 0
    if crop_mm is not None:                            # keep the nominal card outline plus crop_mm a side
        cx, cy = W / 2, H / 2
        hw, hh = MW / 2 + crop_mm * PX, MH / 2 + crop_mm * PX
        ox, oy = max(0, int(cx - hw)), max(0, int(cy - hh))
        img = img[oy:int(cy + hh), ox:int(cx + hw)]
        EMPTY["img"] = EMPTY["img"][oy:int(cy + hh), ox:int(cx + hw)]
    x0, y0 = (W - MW) / 2 - ox, (H - MH) / 2 - oy       # the nominal place, as a calibration would record it
    CALIBRATED["nominal"] = np.array([[x0, y0], [x0 + MW, y0], [x0 + MW, y0 + MH], [x0, y0 + MH]], np.float32)
    img = np.clip(img, 0, 255).astype(np.uint8)
    ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, p["jpeg"]])
    return cv2.imdecode(buf, cv2.IMREAD_COLOR)


def score(index, recs, specs, n, seed, calibrated=False, difference=False, **kw):
    rng = np.random.default_rng(seed)
    recog.locate = locate_on_difference if difference else locate_with_calibration if calibrated else _locate
    s = dict(n=0, name=0, conf=0, wrong=0)
    for i in rng.permutation(len(recs))[:n]:
        r = recs[i]
        photo = photograph(synth.render(**specs[r["id"]]), rng, **kw)
        CALIBRATED["quad"] = CALIBRATED["nominal"] if calibrated else None
        res = index.identify(photo)
        s["n"] += 1
        s["name"] += res.name == r["name"]
        s["conf"] += bool(res.confident)
        s["wrong"] += bool(res.confident) and res.card_id != r["id"]
    return s


def line(label, s):
    return (f"| {label} | {s['n']} | {100 * s['name'] / s['n']:.1f} % | {100 * s['conf'] / s['n']:.1f} % | "
            f"{s['wrong']} |")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--sections", type=int, nargs="*", default=[1, 2, 3, 4, 5, 6])
    a = ap.parse_args()
    n_index, n = (400, 20) if a.quick else (2000, 100)
    recs, specs, index, _ = build(n_index, seed=1)
    out = print
    out("# Background sweep (T-0108)\n")
    out("Generated by `python3 lanes/vision/background_sweep.py`. Drawn stand-in cards, `expected` photo level, "
        f"index of {len(recs)} printings, {n} photos a row, same photos (seed) in every row of a section. "
        "Tag for use elsewhere: `[assumed]` (synthetic).\n")
    head = "| Case | Photos | Name right | Confident | Confident and wrong |\n| --- | --- | --- | --- | --- |"

    if 1 in a.sections:
        section1(index, recs, specs, n, out, head)
    if 2 in a.sections:
        section2(index, recs, specs, n, out, head)
    if 3 in a.sections:
        section3(index, recs, specs, n, out, head)
    if 4 in a.sections:
        section4(index, recs, specs, n, out, head)
    if 5 in a.sections:
        section5(index, recs, specs, n, out, head)
    if 6 in a.sections:
        section6(index, recs, specs, n, out, head)


def section1(index, recs, specs, n, out, head):
    out("## 1. Grey level of a uniform background (0 = black, 255 = white)\n")
    out(head)
    for wb in (False, True):
        for bg in (20, 50, 80, 110, 140, 170, 200, 230):
            out(line(f"{'white' if wb else 'black'} border, background {bg}",
                     score(index, recs, specs, n, 21, bg=bg, white_border=wb)))
            sys.stdout.flush()


def section2(index, recs, specs, n, out, head):
    out("\n## 2. A band hugging the card's edge, on background 110\n")
    out(head)
    for level in (20, 230):
        for wb in (False, True):
            for w in (0.0, 1.0, 2.0, 3.0, 5.0):
                out(line(f"band {level}, {w} mm, {'white' if wb else 'black'} border",
                         score(index, recs, specs, n, 22, band_mm=w, band_level=level, white_border=wb)))
                sys.stdout.flush()


def section3(index, recs, specs, n, out, head):
    out("\n## 3. Brightness slope across the background, round 110\n")
    out(head)
    for wb in (False, True):
        for sl in (0, 10, 20, 30, 45, 60):
            out(line(f"slope ±{sl}, {'white' if wb else 'black'} border",
                     score(index, recs, specs, n, 23, slope=sl, white_border=wb)))
            sys.stdout.flush()


def section4(index, recs, specs, n, out, head):
    out("\n## 4. Background in the picture: card plus m mm a side, card within ±1.5 mm\n")
    out(head)
    for m in (1.5, 2.5, 4.0, 6.0, 9.0):
        out(line(f"{m} mm a side", score(index, recs, specs, n, 24, crop_mm=m, shift_mm=1.5)))
        sys.stdout.flush()



def section5(index, recs, specs, n, out, head):
    out("\n## 5. The calibrated place as a third candidate: a dark band, card within ±1.5 mm and ±1°\n")
    out("`recog.locate` returns its two guesses; with calibration it also returns the card's nominal place, as a "
        "setup step would record it. The hash search keeps whichever candidate is nearest.\n")
    out(head)
    for wb in (False, True):
        for w in (0.0, 3.0, 5.0):
            for cal in (False, True):
                out(line(f"band 20, {w} mm, {'white' if wb else 'black'} border, "
                         f"{'with' if cal else 'without'} the calibrated place",
                         score(index, recs, specs, n, 25, calibrated=cal, band_mm=w, white_border=wb,
                               shift_mm=1.5, rot_deg=1.0)))
                sys.stdout.flush()



def section6(index, recs, specs, n, out, head):
    out("\n## 6. Finding the card against the empty station: uneven background and a dark band, black border\n")
    out("`recog.locate`'s rule run on the difference between the photo and a picture of the empty station (same "
        "background, no card; in its place and band, what is above), scaled to the photo's brightness.\n")
    out(head)
    for label, kw in (("slope ±30", dict(slope=30)), ("slope ±45", dict(slope=45)),
                      ("band 20, 3 mm", dict(band_mm=3.0)), ("band 20, 3 mm, slope ±30", dict(band_mm=3.0, slope=30))):
        for diff in (False, True):
            out(line(f"{label}, {'against the empty station' if diff else 'as today'}",
                     score(index, recs, specs, n, 26, difference=diff, **kw)))
            sys.stdout.flush()


if __name__ == "__main__":
    main()
