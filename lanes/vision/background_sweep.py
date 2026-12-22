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

Sections 7 and 8 (T-0208) draw the station ADR-0013 Amendment 1 decided instead of varying one thing: a dark gap of
fixed size round the card's calibrated place (what the camera sees past the card's edge, above it), grey pocket wall
outside the gap, the card off centre by up to the placing tolerance, the picture cropped to the wall's edge plus 2.5 mm.

7. that station, with each way of finding the card;
8. the alternatives: the card lowered into the pocket's narrow part, a gap that reads grey, a looser tolerance;
9. that station with walls darker than section 1a's grey (they get a quarter to a third of the card's light).

Section 10 (T-0282) stops assuming the calibration: sections 7 to 9 are told the drawn place and the exact empty
station, section 10 makes each calibration with `recog.calibrate()` from pictures of stand-in cards; section 11 asks
how far off the calibrated place lands with the mean or the median of how many cards.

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


# The station of ADR-0013 Amendment 1, at the card plane as the lens sees it (T-0208; `station_geometry.py` derives them)
GAP_X, GAP_Y = 2.63, 3.38      # mm from a centred card's edge to position 7's narrow edge: across, along (sections 8 and 9 were run at 2.62, 3.37, T-0208)
TOL = 1.45                     # mm the card may sit off centre, each way (ICD-01 section 4 + the feed tray's play)
WALL = 2.5                     # mm of pocket wall kept in the picture outside the gap
GRID = {"quads": None}         # the calibrated place and its neighbours, a step apart, out to the tolerance


def station_photo(master, rng, gap=(GAP_X, GAP_Y), tol=TOL, rot=2.0, gap_level=20, wall=110, white_border=False):
    """One picture of the station as decided: wall grey outside, a dark gap of fixed size round the card's place,
    the card anywhere within +-tol and +-rot, its height fixed (scale +-0.5 %). Sets EMPTY and CALIBRATED too."""
    p = dict(synth.LEVELS["expected"])
    MH, MW = synth.MH, synth.MW
    H, W = int(MH * 1.25), int(MW * 1.30)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    gx, gy = gap[0] * PX, gap[1] * PX
    canvas = np.full((H, W, 3), float(wall), np.float32)
    x0, x1 = int(round((W - MW) / 2 - gx)), int(round((W + MW) / 2 + gx))
    y0, y1 = int(round((H - MH) / 2 - gy)), int(round((H + MH) / 2 + gy))
    canvas[y0:y1, x0:x1] = gap_level
    card, alpha = card_and_alpha(master, white_border)
    ang = rng.uniform(-rot, rot) + (180 if rng.random() < 0.5 else 0)
    m = cv2.getRotationMatrix2D((MW / 2, MH / 2), ang, rng.uniform(0.995, 1.005))
    m[0, 2] += (W - MW) / 2 + rng.uniform(-tol, tol) * PX
    m[1, 2] += (H - MH) / 2 + rng.uniform(-tol, tol) * PX
    wc = cv2.warpAffine(card, m, (W, H), flags=cv2.INTER_LINEAR)
    wa = cv2.warpAffine(alpha, m, (W, H), flags=cv2.INTER_LINEAR)
    wa[:y0], wa[y1:], wa[:, :x0], wa[:, x1:] = 0, 0, 0, 0      # the wall's edge hides whatever of the card passes it
    a = (wa.astype(np.float32) / 255)[..., None]
    img = canvas * (1 - a) + wc * a
    if p["glare"] > 0 and rng.random() < 0.7:
        cx, cy = rng.uniform(0.25, 0.75) * W, rng.uniform(0.2, 0.8) * H
        g = np.exp(-(((xx - cx) / (W * 0.18)) ** 2 + ((yy - cy) / (H * 0.10)) ** 2))
        img = img + (255 - img) * (g[..., None] * p["glare"] * rng.uniform(0.5, 1.0))
    img = img * rng.uniform(1 - p["gain"], 1 + p["gain"])
    img = img * (1 + rng.uniform(-p["tint"], p["tint"], 3))
    img = cv2.GaussianBlur(img, (0, 0), rng.uniform(0.3, 1.0) * p["blur"] + 0.01)
    img = img + rng.normal(0, p["noise"], img.shape)
    ox, oy = max(0, int(x0 - WALL * PX)), max(0, int(y0 - WALL * PX))      # crop: the gap plus WALL of wall
    ex, ey = min(W, int(x1 + WALL * PX)), min(H, int(y1 + WALL * PX))
    img = img[oy:ey, ox:ex]
    EMPTY["img"] = canvas[oy:ey, ox:ex]
    nx, ny = (W - MW) / 2 - ox, (H - MH) / 2 - oy
    nominal = np.array([[nx, ny], [nx + MW, ny], [nx + MW, ny + MH], [nx, ny + MH]], np.float32)
    CALIBRATED["nominal"] = nominal
    steps = [s * PX for s in np.linspace(-tol, tol, 5)]
    GRID["quads"] = [nominal + np.array([dx, dy], np.float32) for dx in steps for dy in steps]
    img = np.clip(img, 0, 255).astype(np.uint8)
    ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, p["jpeg"]])
    return cv2.imdecode(buf, cv2.IMREAD_COLOR)


FINDERS = {
    "as today": lambda ph: _locate(ph),
    "with the calibrated place": lambda ph: [CALIBRATED["nominal"]] + _locate(ph),
    "against the empty station": lambda ph: locate_on_difference(ph),
    "against the empty station, with the calibrated place": lambda ph: [CALIBRATED["nominal"]] + locate_on_difference(ph),
    "the calibrated place and 24 places round it": lambda ph: list(GRID["quads"]),
    "against the empty station, with the 25 places": lambda ph: list(GRID["quads"]) + locate_on_difference(ph),
}
RECOG_STATION = "recog with a station calibration (T-0237)"   # the same method as the line above, as `recog` does it


def recog_station():
    """The calibration `recog.StationCalibration` would hold for this picture: it is already cut to the window, the
    card's place is the nominal one, the empty picture is EMPTY."""
    e = np.clip(EMPTY["img"], 0, 255).astype(np.uint8)
    h, w = e.shape[:2]
    return recog.StationCalibration((h, w), (0, 0, w, h), CALIBRATED["nominal"], TOL * PX, e)


def score_station(index, recs, specs, n, seed, finder, **kw):
    rng = np.random.default_rng(seed)
    recog.locate = _locate if finder == RECOG_STATION else FINDERS[finder]
    s = dict(n=0, name=0, conf=0, wrong=0)
    for i in rng.permutation(len(recs))[:n]:
        r = recs[i]
        photo = station_photo(synth.render(**specs[r["id"]]), rng, **kw)
        res = index.identify(photo, station=recog_station()) if finder == RECOG_STATION else index.identify(photo)
        s["n"] += 1
        s["name"] += res.name == r["name"]
        s["conf"] += bool(res.confident)
        s["wrong"] += bool(res.confident) and res.card_id != r["id"]
    return s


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
    ap.add_argument("--sections", type=int, nargs="*", default=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11])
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
    if 7 in a.sections:
        section7(index, recs, specs, n, out, head)
    if 8 in a.sections:
        section8(index, recs, specs, n, out, head)
    if 9 in a.sections:
        section9(index, recs, specs, n, out, head)
    if 10 in a.sections:
        section10(index, recs, specs, n, out)
    if 11 in a.sections:
        section11(recs, specs, 20 if a.quick else 160, out)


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


def section7(index, recs, specs, n, out, head):
    out("\n## 7. The station as decided (ADR-0013 Amendment 1): each way of finding the card\n")
    out(f"A dark gap (20 of 255) of fixed size round the card's calibrated place, {GAP_X} mm a side across and "
        f"{GAP_Y} mm along; pocket wall at 110 outside it; the card anywhere within ±{TOL} mm each way and ±2°, at "
        f"one height (scale ±0.5 %); the picture cropped to the gap plus {WALL} mm of wall. \"25 places\": the "
        "calibrated place and 24 more on a 5 × 5 grid out to the tolerance, all offered to the hash search.\n")
    out(head)
    for wb in (False, True):
        for finder in list(FINDERS) + [RECOG_STATION]:
            if wb and finder in ("as today", "with the calibrated place"):
                continue
            out(line(f"{'white' if wb else 'black'} border, {finder}",
                     score_station(index, recs, specs, n, 27, finder, white_border=wb)))
            sys.stdout.flush()


def section8(index, recs, specs, n, out, head):
    out("\n## 8. The alternatives to section 7's station\n")
    out("Same picture model. \"Lowered\": the card's face inside position 7's narrow part, where the walls are 0.7 mm "
        "from a centred card and hold it within ±0.7 mm and ±0.9°. \"Gap reads\": the card at travel height, but "
        "what shows through the gap is lit to that level instead of dark. \"Within\": a looser placing tolerance.\n")
    out(head)
    for wb in (False, True):
        out(line(f"lowered, {'white' if wb else 'black'} border, as today",
                 score_station(index, recs, specs, n, 28, "as today", gap=(0.7, 0.7), tol=0.7, rot=0.9,
                               white_border=wb)))
        sys.stdout.flush()
    for level in (60, 90, 100, 110):
        out(line(f"gap reads {level}, black border, as today",
                 score_station(index, recs, specs, n, 28, "as today", gap_level=level)))
        sys.stdout.flush()
    best = "against the empty station, with the 25 places"
    for tol in (2.0, 2.6):
        out(line(f"within ±{tol} mm, black border, {best}",
                 score_station(index, recs, specs, n, 28, best, tol=tol)))
        sys.stdout.flush()
    out(line(f"gap reads 60, black border, {best}", score_station(index, recs, specs, n, 28, best, gap_level=60)))
    out(line(f"wall reads 170, black border, {best}", score_station(index, recs, specs, n, 28, best, wall=170)))
    sys.stdout.flush()


def section9(index, recs, specs, n, out, head):
    out("\n## 9. Section 7's station with darker walls\n")
    out("`station_geometry.py`: position 7's walls get 0.22 (long walls) to 0.33 (end walls) of the light at the card's "
        "centre, so a mid-grey print reads about 60 to 86 in the picture and only a white one reaches 110.\n")
    out(head)
    best = "against the empty station, with the 25 places"
    for wall in (80, 60, 30):
        for wb in (False, True):
            out(line(f"wall reads {wall}, {'white' if wb else 'black'} border, {best}",
                     score_station(index, recs, specs, n, 29, best, wall=wall, white_border=wb)))
            sys.stdout.flush()
    out(line("wall reads 60, black border, as today", score_station(index, recs, specs, n, 29, "as today", wall=60)))
    sys.stdout.flush()
    for tol in (4.0, 6.0):                             # past the gap: the wall's edge hides up to tol - gap of the card
        out(line(f"wall reads 110, within ±{tol} mm, black border, {best}",
                 score_station(index, recs, specs, n, 29, best, tol=tol)))
    sys.stdout.flush()


def packed(img):                                       # a hundred whole frames do not fit in memory as arrays
    return cv2.imencode(".png", img, [cv2.IMWRITE_PNG_COMPRESSION, 1])[1]


def section10(index, recs, specs, n, out):
    """Every identification uses its own calibration, made by `recog.calibrate()` from `cards` pictures drawn at random
    from 30, so a row averages over calibrations and not over the luck of one."""
    out("\n## 10. Section 7's station through a real calibration: `recog.calibrate()` on stand-in cards\n")
    out(f"`synth.station_photo` (whole frames, the empty picture with its own noise), the card anywhere within ±{TOL} mm "
        "and ±2° in the calibration pictures as in the others. Each photo is identified with its own calibration, made "
        "from that many of 30 calibration pictures. \"Place off\": the calibrated place from the drawn one at the worst "
        "corner, across or along. (a): the 25 places; (b): the difference from the empty station.\n")
    out("| Case | Photos | Place off, mean | 95 % within | Worst | Name right | Confident | Confident and wrong |\n"
        "| --- | --- | --- | --- | --- | --- | --- | --- |")
    for wb in (False, True):
        rng = np.random.default_rng(30)
        master = {}
        for i in rng.permutation(len(recs))[:n]:
            m = synth.render(**specs[recs[i]["id"]])
            master[i] = card_and_alpha(m, wb)[0]
        order = list(master)
        shots = [(i, packed(synth.station_photo(master[i], rng)[0])) for i in order]
        cal_rng = np.random.default_rng(31)
        cal_shots = [synth.station_photo(master[order[j % len(order)]], cal_rng) for j in range(30)]
        empty, nominal = cal_shots[0][1], cal_shots[0][2]
        cal_shots = [packed(c[0]) for c in cal_shots]
        cases = [(c, p) for p in ("(a) and (b)", "(a) alone", "(b) alone") for c in (0, 3, 5, 9)
                 if not (wb and (p != "(a) and (b)" or c == 9)) and not (p == "(b) alone" and c in (5, 9))]
        for cards, parts in cases:
            pick = np.random.default_rng(32)
            s = dict(name=0, conf=0, wrong=0)
            err = []
            for i, shot in shots:
                use = pick.choice(30, max(cards, 1), replace=False)
                cal = recog.calibrate(empty, [cv2.imdecode(cal_shots[j], cv2.IMREAD_COLOR) for j in use], PX)
                if cards == 0:                         # the drawn place: what sections 7 to 9 assume
                    x, y, w, h = [int(v) for v in (nominal[0][0] - recog.STATION_MARGIN_MM[0] * PX,
                                                   nominal[0][1] - recog.STATION_MARGIN_MM[1] * PX,
                                                   synth.MW + 2 * recog.STATION_MARGIN_MM[0] * PX,
                                                   synth.MH + 2 * recog.STATION_MARGIN_MM[1] * PX)]
                    cal = recog.StationCalibration(empty.shape[:2], (x, y, w, h), nominal - np.float32([x, y]),
                                                   TOL * PX, empty[y:y + h, x:x + w].copy())
                err.append(np.abs(cal.place + np.float32(cal.window[:2]) - nominal).max() / PX)
                if parts == "(a) alone":
                    cal.candidates = lambda window, c=cal: c.places()
                elif parts == "(b) alone":
                    cal.candidates = lambda window, c=cal: recog.locate_on_difference(window, c.empty)
                res = index.identify(cv2.imdecode(shot, cv2.IMREAD_COLOR), station=cal)
                r = recs[i]
                s["name"] += res.name == r["name"]
                s["conf"] += bool(res.confident)
                s["wrong"] += bool(res.confident) and res.card_id != r["id"]
            k = len(shots)
            out(f"| {'white' if wb else 'black'} border, {'the drawn place' if cards == 0 else f'{cards} cards'}, {parts} | "
                f"{k} | {np.mean(err):.2f} mm | {np.quantile(err, .95):.2f} mm | {max(err):.2f} mm | "
                f"{100 * s['name'] / k:.1f} % | {100 * s['conf'] / k:.1f} % | {s['wrong']} |")
            sys.stdout.flush()


def section11(recs, specs, n, out):
    """No identification: where one card is found, n times, then 2,000 calibrations of k cards drawn from those."""
    out("\n## 11. How many cards a calibration needs, and mean or median\n")
    out(f"{n} pictures as in section 10 (black border), each calibrated from alone to get where one card is found; then "
        "2,000 sets of that many cards drawn from them. \"Place off\" as in section 10; the grid spans "
        f"±{TOL} mm.\n")
    rng = np.random.default_rng(33)
    found = []
    for j in range(n):
        photo, empty, nominal = synth.station_photo(synth.render(**specs[recs[j]["id"]]), rng)
        cal = recog.calibrate(empty, [photo], PX)
        q = cal.place + np.float32(cal.window[:2])
        side = q[3] - q[0]                             # the long side, which stands upright when the turn is 0
        found.append([*((q.mean(axis=0) - nominal.mean(axis=0)) / PX), np.arctan2(-side[0], side[1])])
    found = np.array(found)
    corners = np.array([[x, y] for x in (-31.75, 31.75) for y in (-44.45, 44.45)])
    out("| Cards | Taken as | Place off, middle | 95 % within | Worst | Further than the grid spans |\n"
        "| --- | --- | --- | --- | --- | --- |")
    for how, mid in (("median", np.median), ("mean", np.mean)):
        for k in (3, 5, 7, 9):
            err = []
            for _ in range(2000):
                dx, dy, t = mid(found[rng.integers(0, n, k)], axis=0)
                turned = corners @ np.array([[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]])
                err.append(np.abs(turned + [dx, dy] - corners).max())
            err = np.array(err)
            out(f"| {k} | {how} | {np.median(err):.2f} mm | {np.quantile(err, .95):.2f} mm | {err.max():.2f} mm | "
                f"{100 * (err > TOL).mean():.1f} % |")
    sys.stdout.flush()


if __name__ == "__main__":
    main()
