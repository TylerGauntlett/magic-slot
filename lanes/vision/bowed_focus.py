#!/usr/bin/env python3
"""Where the photo station's focus goes for a card the pick head has bowed, and what is sharp then (T-0508).

    python3 lanes/vision/bowed_focus.py          # the tables the finding and ICD-06 section 1 quote; exits 1 if a check fails

Heights are mm of the card's face beyond a flat card on the relaxed lip (112.8 mm from the lens, ICD-06 section 1): plus is
further from the lens. They come from `lanes/mech/peel_posts.py`, all its cases (two card stiffnesses, two models of the card,
two ways the lip holds it, three pulls of the bellows) with the posts as drawn, and two cards that are not bent: one hanging on
the relaxed lip (the bellows does not close at all) and one just drawn up to the posts. Everything is [derived from assumed];
B-001 step 5 and row A4 measure the lens, B-002 step 38 the closing.

"Disc" is the blur disc of a point, px of the full sensor: aperture 4.74 mm / 1.8, thin lens. ADR-0006 calls up to 2 px sharp.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path[:0] = [HERE, os.path.join(ROOT, "lanes", "mech"), os.path.join(ROOT, "software", "recognition")]
import peel_posts as M  # noqa: E402
import recog  # noqa: E402
import station_geometry as G  # noqa: E402
import synth  # noqa: E402

FOCUS = 2.0                          # mm beyond the flat card: this task's answer, the middle of the range below (rounded)
SHARP_PX = 2.0                       # ADR-0006's blur limit [assumed]
LENS_PX = 0.6                        # the picture's own blur at best focus, sigma [assumed: simulation/camera/camera.py blur_px]
APERTURE = synth.StationBow.APERTURE_MM
HX, HY = M.HALF_X, M.HALF_Y
X, Y = (v.ravel() for v in np.meshgrid(np.linspace(0, HX, 33), np.linspace(0, HY, 45)))        # a quarter card: the bow is symmetric

# Which part of the card: |x| across and |y| along, mm from its middle. A card lies either way up; the quarter covers both.
_x0, _y0, _x1, _y1 = recog.COLLECTOR_BOX
PARTS = {"collector line": (0.0, HX - _x0 * 2 * HX, (_y0 - 0.5) * 2 * HY, (_y1 - 0.5) * 2 * HY),
         "name line": (0.0, 28.0, 34.0, 41.0),                                                  # [assumed: a modern frame's title bar]
         "middle": (0.0, synth.StationBow.LIP_MM, 0.0, synth.StationBow.LIP_MM),
         "whole face": (0.0, HX, 0.0, HY)}


def part(name):
    x0, x1, y0, y1 = PARTS[name]
    return (X >= x0 - 1e-9) & (X <= x1 + 1e-9) & (Y >= y0 - 1e-9) & (Y <= y1 + 1e-9)


def shape(setback, spacing, card, pull, model, flat):
    """The face's height at X, Y."""
    h = M.held(setback, spacing, card, pull, model, flat)
    if model == "strip":                                                      # the profile `synth.StationBow` draws, for either lip
        lip = M.LIP_R if flat else 0.0
        span = spacing / 2 - lip
        t = np.clip((X - lip) / span, 0, 1)
        up = 1 - (1.5 * t ** 2 - 0.5 * t ** 3 + 1.5 / span * np.clip(X - spacing / 2, 0, None))
        return setback + h["bow"] * up
    keep, M.EDGE = M.EDGE, (X, Y)
    try:
        _, edge, sag = M.plate(spacing, card, flat)
    finally:
        M.EDGE = keep
    return setback + edge * h["bow"] + sag


def cards():
    """{name: height field}: every way a held card may stand."""
    s, w = M.Q.SETBACKS[1], M.Q.SPACING
    out = {"flat, on the relaxed lip": np.zeros_like(X), "flat, at the posts": np.full_like(X, s)}
    for p, pull in M.PULL.items():
        for c, m, f in M.cases():
            out[f"{c}, {m}, {'lip holds' if f else 'free'}, {p}"] = shape(s, w, M.CARDS[c], pull, m, f)
    return out


def disc_px(height, focus, offset=0.0):
    """Blur disc of a face `height` beyond the flat card, the lens set `focus` beyond it, level 1 `offset` higher than the lens was set for."""
    s, f = G.D + offset + height, G.D + focus
    return APERTURE * np.abs(s - f) / f * G.px_per_mm(s)


def worst(fields, name, focus, offset=0.0):
    p = part(name)
    return max(float(disc_px(h[p], focus, offset).max()) for h in fields)


def peak(field, where="whole face"):
    """Where a focus sweep over this part of one card would stop, mm beyond the flat card. Sharpness is the energy of the picture's second
    derivative; for a picture whose detail falls off as 1/frequency, as photographs' does, that goes with the blur's sigma to the power -4."""
    at = np.arange(-3, 7, 0.02)
    h = field[part(where)][:, None]
    sigma2 = LENS_PX ** 2 + (disc_px(h, at[None, :]) / 4) ** 2
    return float(at[(sigma2 ** -2).mean(axis=0).argmax()])


def main():
    ok, all_ = True, cards()
    fields, bent = list(all_.values()), list(all_.values())[2:]
    low, high = min(h.min() for h in fields), max(h.max() for h in fields)
    print(f"# The focus for a bowed card (T-0508)\n\nface of a held card, all {len(bent)} cases: {min(h.min() for h in bent):+.2f} to {max(h.max() for h in bent):+.2f} mm "
          f"beyond a flat card on the relaxed lip ({G.D:.1f} mm from the lens); with the two flat cards {low:+.2f} to {high:+.2f}; middle of that {(low + high) / 2:+.2f}")
    print("\n| Part of the card | Its heights, mm |\n| --- | --- |")
    for name in PARTS:
        p = part(name)
        print(f"| {name} | {min(h[p].min() for h in bent):+.1f} to {max(h[p].max() for h in bent):+.1f} |")

    print(f"\n## The largest blur disc, px, over every card (sharp: up to {SHARP_PX:g})\n")
    print("| Focus set beyond the flat card | Dioptres | " + " | ".join(PARTS) + " |\n| --- | --- |" + " --- |" * len(PARTS))
    for f in (0.0, 1.0, FOCUS, 2.5, 3.0):
        print(f"| {f:+.1f} mm | {1000 / (G.D + f):.2f} | " + " | ".join(f"{worst(fields, n, f):.2f}" for n in PARTS) + " |")
    ok &= worst(fields, "whole face", FOCUS) <= SHARP_PX and worst(fields, "whole face", 0.0) > SHARP_PX
    best = min(np.arange(0, 4, 0.05), key=lambda f: worst(fields, "whole face", f))
    print(f"\nleast worst disc over the whole face at {best:+.2f} mm")
    ok &= abs(best - FOCUS) < 0.15

    print("\n## With level 1's offset (the card moves, the lens does not)\n")
    print("| Offset | Dioptres that follow it | Disc if the focus follows: whole face | if it stays at the drawing's | the same in dioptres off, at worst |\n| --- | --- | --- | --- | --- |")
    off = 0.0
    for dz in G.OFFSETS:
        stay = worst(fields, "whole face", FOCUS, dz)
        d = max(abs(1000 / (G.D + dz + h) - 1000 / (G.D + FOCUS)) for h in (low, high))
        off = max(off, d)
        k = G.D + dz + FOCUS
        follows = max(float((APERTURE * np.abs(h - FOCUS) / k * G.px_per_mm(G.D + dz + h)).max()) for h in fields)
        print(f"| {dz:+.1f} mm | {1000 / k:.2f} | {follows:.2f} | {stay:.2f} | {d:.2f} |")
        ok &= follows <= SHARP_PX
    print(f"B-001 row A4 asks for a readable collector line over +-0.5 dioptres round the best: {off:.2f} is used at most, bow and offset together")
    ok &= off < 0.5

    print("\n## Where a focus sweep on the machine would stop, mm beyond the flat card\n")
    print("| Looking at | Least | Mean | Most | Mean of five cards, 95 of 100 | Largest disc with the focus at either end of that |\n| --- | --- | --- | --- | --- | --- |")
    rng = np.random.default_rng(508)
    for name in PARTS:
        p = np.array([peak(h, name) for h in bent])
        five = np.quantile(rng.choice(p, (4000, 5)).mean(axis=1), (0.025, 0.975))
        print(f"| {name} | {p.min():+.1f} | {p.mean():+.1f} | {p.max():+.1f} | {five[0]:+.1f} to {five[1]:+.1f} | "
              f"{max(worst(fields, 'whole face', v) for v in five):.2f} |")

    print("\n## What `synth.StationBow` draws\n")
    b = synth.StationBow
    top = max(M.bowed(M.Q.SETBACKS[1], M.Q.SPACING), 0)
    drawn = b(top, M.Q.SETBACKS[1])
    strip = shape(M.Q.SETBACKS[1], M.Q.SPACING, M.CARDS["soft"], 3.8, "strip", True)
    typed = [(b.DISTANCE_MM, G.D), (b.POST_MM, M.Q.SPACING / 2), (b.LIP_MM, M.LIP_R), (b.HALF_MM, HX), (b.held_mm, M.Q.SETBACKS[1]), (round(b.bow_mm, 1), round(top, 1))]
    same = all(abs(p - q) < 0.051 for p, q in typed) and np.abs(drawn.height(X) - strip).max() < 0.02
    print(f"bow {top:.2f} mm: middle {drawn.height(0):+.2f}, long edges {drawn.height(HX):+.2f}; the figures and the curve are peel_posts.py's:", "yes" if same else "NO: correct it")
    for v in (0.0, 2.0, 4.3):
        s = b(v)
        _, larger, _ = s.lines(np.array([0.0, 29.5]))
        half = np.interp(HX, s.lines(np.linspace(0, 40, 4001))[0], np.linspace(0, 40, 4001))
        ends = HY / larger
        print(f"bow {v:g}: the card looks {2 * half:.2f} mm wide (flat {2 * HX:g}), a short end bends by {abs(ends[0] - ends[1]):.2f} mm between its middle and the card's edge")
    ok &= same
    print("\nchecks:", "ok" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
