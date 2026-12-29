"""The peel posts' set-back and spacing, for the hang of a held card and for doubles (T-0482; B-002 steps 5, 8 and 38, TH-P16).

The cup's bellows closes under vacuum and draws the card up; two posts on the head stand in its way, so the card bends over
them: its middle goes up and its long edges go down. This script works out how far, for any set-back and spacing. All of it
is geometry and elasticity with inputs that are mostly [assumed]: it is no evidence for how cards peel. B-002 measures both.

Two models of the card, because the truth lies between them:
  * strip: the card bends about one axis only, the same along its whole 88 mm (T-0471's estimate, `lanes/qa/held_card_hang.py`). A thin
    sheet bent by many times its own thickness tends to this, because bending both ways would stretch it.
  * plate: an orthotropic plate, small deflections, held at the two posts and the cup (Ritz, Legendre polynomials). It lets the card
    dish, so it is softer. It ignores stretching.
Each with the card's middle free to bend under the cup, and held flat by the cup's lip. The reading is TH-P16's: the relaxed lip's
height less the card's underside's, the lowest of the corners and the middles of the long edges.

How far the bellows closes is where its pull meets the card's stiffness, never more than its stroke. T-0471 did not know the pull and
swept the closing instead; the maker's sheet has it.

Run: python3 lanes/mech/peel_posts.py          the tables, and the drawn posts against TH-P16 (exit 1 if they miss)
     python3 lanes/mech/peel_posts.py --test   the models against closed solutions, T-0471's estimate, and planted faults
"""
import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
from numpy.polynomial import legendre as L

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("held_card_hang", ROOT / "lanes/qa/held_card_hang.py")
Q = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(Q)          # the marks, and the posts and cup as drawn in cad/parts/pick_head.py

# --- inputs ---------------------------------------------------------------------------------------------------------------
HALF_X, HALF_Y = Q.CARD_HALF, 44.0   # mm half the card: the posts stand across its short side [verified: ICD-01 section 2, 63 x 88]
CARD_T = Q.CARD_T                    # mm 0.3, as TH-P16 counts it
CARD_N = 1.8e-3 * 9.81               # N [verified: ADR-0002, 1.8 g]
STROKE = Q.STROKE                    # mm 4.0, the bellows' whole stroke [verified: SHEET]
LIP_R = Q.LIP_D / 2                  # mm 5.2 [verified: SHEET, "Ds 10.4"]
SHEET = ("https://media.schmalz.com/MAM_Library/Dokumente/Datenblatt_Artikel/1/100/10010600086/"
         "12de301843bf_Datasheet_Article_10.01.06.00086_en-EN.pdf")   # read 2026-12-28
SUCTION_N = 1.2                      # N "Suction force (-600mbar)", theoretical [verified: SHEET]
PULL_OFF_N = 3.8                     # N "Pull-off force", at a vacuum the sheet does not give [verified: SHEET]
VACUUM = (0.2, 0.6)                  # bar the pump's; no page states it [assumed]: ADR-0002's low case, and the most the cup is rated for
# What the bellows pulls with while it closes is not on the sheet. Least: the suction force at the low vacuum. Most: the pull-off force. [assumed]
PULL = {"least": SUCTION_N * VACUUM[0] / 0.6, "sheet": SUCTION_N, "most": PULL_OFF_N}
BELLOWS_N_MM = 0.0                   # N/mm the bellows' own spring, not on the sheet: 0 closes it furthest, so hangs worst [assumed]


def stiffness(force_mn, length=0.050, width=0.038, deg=15.0):
    """mN m (per metre of width) from a 15 degree bending force: a cantilever `length` long, ISO 2493 (length and width [assumed: the method's own])."""
    return force_mn * 60 * length ** 2 / (math.pi * deg * width)


# Bending stiffness of playing-card board. A Magic card is about 0.305 mm; whether its grain runs along or across is not known, so both
# directions count. [derived from verified, both read 2026-12-28: Fedrigoni SYMBOL CARD 300 g, 0.36 mm, 200 mN long / 125 cross +-15 %,
# https://specialpapers.fedrigoni.com/wp-content/uploads/2021/09/SYMBOL-CARD-6.pdf ; Koehler playing card board 300 g, 0.272 mm, over 140 mN
# long, https://store.paper.co.uk/pub/pdfs/Essential-Opaque-Board-275gsm.pdf ]. That a printed, varnished card is like its board: [assumed]
T_CARD = 0.305
_long = (stiffness(200) * (T_CARD / 0.36) ** 3, stiffness(140) * (T_CARD / 0.272) ** 3)
CROSS = 125 / 200
CARDS = {"soft": (_long[0] * CROSS * 0.85, _long[0] * 0.85), "stiff": (_long[1] * 1.15, _long[1] * CROSS * 1.15)}   # (across the posts, the other way) mN m
NU = 0.3                             # Poisson's ratio, geometric mean of the two directions [assumed]
MARGIN = 0.2                         # mm to keep under TH-P16's first mark [assumed design value]: two depth-rod readings' error (0.1), and as much again
N = 9                                # polynomials per direction, even ones only


# --- the plate -------------------------------------------------------------------------------------------------------------
_q, _wq = L.leggauss(2 * N + 2)


def _basis(t, d=0):
    """The even Legendre polynomials (d-th derivative) at t, one row per point."""
    t = np.atleast_1d(t)
    return np.stack([L.legval(t, L.legder(np.eye(2 * N)[2 * i], d) if d else np.eye(2 * N)[2 * i]) for i in range(N)], axis=1)


def _at(x, y):
    return np.einsum("pi,pj->pij", _basis(np.asarray(x) / HALF_X), _basis(np.asarray(y) / HALF_Y)).reshape(-1, N * N)


def _gram(a, b):
    return np.einsum("q,qi,qj->ij", _wq, _basis(_q, a), _basis(_q, b))


def _energy(dx, dy):
    """The bending energy's matrix (N mm) for stiffness dx across the posts, dy the other way (mN m = N mm per mm of width)."""
    g, hx, hy = {(a, b): _gram(a, b) for a in range(3) for b in range(3)}, HALF_X, HALF_Y
    mean = math.sqrt(dx * dy)
    k = dx * np.kron(g[2, 2], g[0, 0]) * hy / hx ** 3 + dy * np.kron(g[0, 0], g[2, 2]) * hx / hy ** 3
    k += NU * mean * (np.kron(g[2, 0], g[0, 2]) + np.kron(g[0, 2], g[2, 0])) / (hx * hy)
    return k + 2 * (1 - NU) * mean * np.kron(g[1, 1], g[1, 1]) / (hx * hy)


def _lip_points():
    a = np.linspace(0, math.pi / 2, 5)
    return np.r_[0.0, LIP_R * np.cos(a)], np.r_[0.0, LIP_R * np.sin(a)]


EDGE = (np.array([HALF_X, HALF_X, 0.0]), np.array([0.0, HALF_Y, HALF_Y]))     # the long edge's middle, a corner, the short edge's middle


def plate(spacing, card, flat):
    """The card on posts `spacing` apart, its middle drawn up by 1 mm past the tips: (force N, heights of EDGE from the tips, mm), then the same
    for its own weight alone, middle and posts level. Linear in both."""
    k = _energy(*card)
    x, y = _lip_points()
    c = np.vstack([_at(spacing / 2, 0.0), _at(x, y) if flat else _at(x, y).mean(axis=0, keepdims=True)])
    up = np.r_[0.0, np.ones(len(c) - 1)]
    weight = np.zeros(N * N)
    weight[0] = -CARD_N                                          # only the constant polynomial has a mean
    # constraints as very stiff springs would do; exactly, by a least-squares KKT solve (the flat lip's points are not independent)
    kkt = np.block([[k, c.T], [c, np.zeros((len(c), len(c)))]])
    scale = np.r_[1 / np.sqrt(np.maximum(np.diag(k), 1e-3)), np.ones(len(c))]
    out = []
    for f, g in ((np.zeros(N * N), up), (weight, 0 * up)):
        a = scale * np.linalg.lstsq(kkt * scale[:, None] * scale[None, :], scale * np.r_[f, g], rcond=1e-12)[0]
        a = a[:N * N]
        out += [float(a @ k @ a), _at(*EDGE) @ a]               # at 1 mm the force is twice the energy: a K a
    return out[0], out[1], out[3]


def strip(spacing, card, flat):
    """As `plate`, for a card that bends across the posts only. Weight left out: a bent sheet is stiff the other way."""
    ei, arm = card[0] * 2 * HALF_Y, spacing / 2 - (LIP_R if flat else 0.0)     # N mm2; each half a cantilever from the middle (or the lip's edge)
    slope = 1.5 / arm
    return 2 * 3 * ei / arm ** 3, -slope * (HALF_X - spacing / 2) * np.array([1.0, 1.0, 0.0]) + np.array([0, 0, 1.0]), np.zeros(3)


MODELS = {"strip": strip, "plate": plate}


def held(setback, spacing, card, pull, model="strip", flat=False, used=None):
    """One held card. `used` forces the bellows' closing. Returns the closing, the bow (middle over the tips), the reading of TH-P16
    and the moment in the card at the middle (N mm per mm of width), which is what bends a second card off."""
    force, edge, sag = MODELS[model](spacing, card, flat)
    if used is None:
        free = pull - CARD_N - BELLOWS_N_MM * setback
        used = min(STROKE, setback + max(0.0, free) / (force + BELLOWS_N_MM))
    bow = used - setback
    if bow <= 0:
        return {"used": used, "bow": 0.0, "reading": CARD_T - used - float(min(sag)), "moment": 0.0}
    low = min(edge * bow + sag)
    return {"used": used, "bow": bow, "reading": CARD_T - setback - float(low), "moment": force * bow * spacing / 4 / (2 * HALF_Y)}


def cases():
    return [(c, m, f) for c in CARDS for m in MODELS for f in (False, True)]


def readings(setback, spacing, pull):
    """(least, most) reading over the two cards, the two models and the two ways the lip holds the card."""
    r = [held(setback, spacing, CARDS[c], pull, m, f)["reading"] for c, m, f in cases()]
    return min(r), max(r)


def bend(setback, spacing, pull):
    """(least, most) curvature of the card between lip and post, 1/m, over the same cases: how hard it bends away from a second one."""
    r = [held(setback, spacing, CARDS[c], pull, m, f)["moment"] / CARDS[c][0] * 1000 for c, m, f in cases()]
    return min(r), max(r)


def closed(setback, spacing):
    """(least, most) reading with the bellows closed by its whole stroke, whatever that takes: rests on no pull and on no stiffness."""
    r = [held(setback, spacing, CARDS[c], 0.0, m, f, used=STROKE)["reading"] for c, m, f in cases()]
    return min(r), max(r)


def against(setback, spacing, pull, old):
    """(least, most) moment at the card's middle over that of the posts `old`, case by case: under 1, a second card is bent off less hard."""
    r = [held(setback, spacing, CARDS[c], pull, m, f)["moment"] / held(*old, CARDS[c], pull, m, f)["moment"] for c, m, f in cases()]
    return min(r), max(r)


def photo(setback, spacing):
    """(highest, lowest) face of the card (its underside) from the relaxed lip's height, mm, over every case and pull: what the photo station sees."""
    high, low = -9.0, 9.0
    for pull in PULL.values():
        for c, m, f in cases():
            h = held(setback, spacing, CARDS[c], pull, m, f)
            high, low = max(high, h["used"] - CARD_T), min(low, -h["reading"])
    return high, low


def bowed(setback, spacing):
    """The most the card's middle stands over its lowest edge, mm."""
    return max(h["used"] - CARD_T + h["reading"] for pull in PULL.values() for c, m, f in cases()
               for h in [held(setback, spacing, CARDS[c], pull, m, f)])


def passes(setback, spacing):
    """TH-P16's first mark with MARGIN to spare, for a flat card, however far the bellows closes."""
    return max(closed(setback, spacing)[1], *(readings(setback, spacing, p)[1] for p in PULL.values())) <= Q.PASS - MARGIN + 1e-9


OLD = (2.0, 30.0)                    # the posts as drawn until T-0482
TABLE = [(s, w) for w in (30.0, 34.0, 40.0) for s in (1.0, 2.0, 2.5, 3.0)]


def main():
    fitted, spacing = Q.SETBACKS[1], Q.SPACING
    print("Card stiffness across the posts / the other way (mN m): " + ", ".join(f"{k} {a:.1f} / {b:.1f}" for k, (a, b) in CARDS.items()))
    print("Bellows' pull (N): " + ", ".join(f"{k} {v:.1f}" for k, v in PULL.items()) + f"; stroke {STROKE:g} mm")
    print(f"\nFLAT card, reading of B-002 step 38 (mm), least to most over 8 cases (2 cards, 2 models, 2 ways the lip holds). Mark {Q.PASS:g}, asked {Q.PASS - MARGIN:g}")
    print("The last column: how hard the card is bent off a second one, against the 2 mm posts 30 mm apart, at the sheet's pull and at the most")
    print(f"  set-back  apart {'pull ' + format(PULL['least'], '.1f'):>16} {'pull 1.2':>16} {'pull 3.8':>16} {'fully closed':>16}  ok   bent off, at 1.2 and 3.8 N")
    for s, w in TABLE:
        cells = [readings(s, w, p) for p in PULL.values()] + [closed(s, w)]
        ratio = [against(s, w, PULL[p], OLD) for p in ("sheet", "most")]
        print(f"  {s:>8g} {w:>6g} " + " ".join(f"{f'{a:+.2f} to {b:+.2f}':>16}" for a, b in cells) + f"  {'yes' if passes(s, w) else 'NO':<4} "
              + ", ".join(f"{a:.2f} to {b:.2f}" for a, b in ratio) + (" <- drawn" if (s, w) == (fitted, spacing) else ""))
    print("\nOver the photo station, face from the relaxed lip's height (mm): highest / lowest, and the most the middle stands over the lowest edge")
    for s, w in (OLD, (fitted, spacing)):
        print(f"  {s:g} mm, {w:g} apart: {photo(s, w)[0]:+.1f} / {photo(s, w)[1]:+.1f}, {bowed(s, w):.1f}")
    ok, top = passes(fitted, spacing), closed(fitted, spacing)[1]
    print(f"\nAs drawn ({fitted:g} mm, {spacing:g} apart): at most {top:.2f} with the bellows fully closed, {Q.PASS - top:.2f} under the mark: {'ok' if ok else 'FAIL'}")
    return ok


def test():
    soft, gone = CARDS["soft"], 0
    for w in (24.0, 30.0, 34.0, 40.0):                             # the strip is T-0471's estimate, once the closing is given
        for s in (1.0, 2.0, 2.5, 3.0):
            for u in (3.0, 3.5, STROKE):
                a = [held(s, w, soft, 0.0, "strip", f, used=u)["reading"] for f in (False, True)]
                assert np.allclose(a, Q.flat_card_reading(s, u, w), atol=1e-9), (w, s, u, a, Q.flat_card_reading(s, u, w))
        assert abs(strip(w, soft, False)[0] / (48 * soft[0] * 2 * HALF_Y / w ** 3) - 1) < 1e-9      # a beam on two supports
    d = plate(34.0, (soft[0], soft[1] * 1e4), False)                # stiff the other way, the plate can only bend as the strip does
    b = strip(34.0, soft, False)
    #   the plate's 1 mm is the mean under the lip, so its ridge (the short edge's middle, where nothing presses) stands a little higher
    assert abs(d[0] / b[0] - 1) < 0.05 and np.allclose(d[1][:2] / d[1][2], b[1][:2], atol=0.04), (d, b)
    p = plate(34.0, soft, False)
    assert p[0] < b[0], "a plate held at points must be softer than the strip"
    global N, _q, _wq
    keep = N, _q, _wq
    N = 11
    _q, _wq = L.leggauss(2 * N + 2)
    more = plate(34.0, soft, False)
    N, _q, _wq = keep
    assert abs(more[0] / p[0] - 1) < 0.05 and np.allclose(more[1], p[1], atol=0.05), (more, p)      # enough polynomials
    assert abs(stiffness(200) - 16.75) < 0.05
    for bad in (OLD, (1.0, 30.0), (2.0, 34.0), (2.5, 26.0)):        # the old posts; the old first try; the shorter new pair; the new pair turned inward
        assert not passes(*bad), bad
        gone += 1
    assert passes(3.0, 34.0) and passes(3.0, 30.0) and passes(Q.SETBACKS[1], Q.SPACING)
    print(f"ok: strip = T-0471's estimate, plate = strip when it must be, {gone} sets of posts that should miss do")
    return True


if __name__ == "__main__":
    sys.exit(0 if (test() if "--test" in sys.argv else main()) else 1)
