#!/usr/bin/env python3
"""Where the calibration's wall searches come down on what lies in a pocket (T-0488, for B-002 step 11c).

Runs the service's own calibration job (`lanes/fw/calibration_sim.py`) on simulated built walls with 100 cards in every
storage and scratch pocket, and collects every wall-search touch that lands on the pile, by the twin's ground truth. For
each axis it prints how many there are, where the job sent the cup (from the *drawn* centre) and where the cup really was
(from the pocket's *true* centre), and how far the lip then was from the pocket's wall. The two differ because a search
only lands on the pile where the pocket is off its drawing or the lip is small: on the drawing itself the first try is on
the slope.

`--posts` asks a second question the twin does not: what the head's two peel posts meet meanwhile. They stand on the X axis
either side of the cup, behind its lip, and the outer one is over the next pocket when the cup is at a side wall. The
twin knows only the lip; here the lowest 3 mm of each post (a dome, then a cylinder) is laid over the drawn walls, this
pocket's cards and the neighbour's, and whichever is met first trips the switch, because the posts ride on the same
plunger. Post, spacing and lip are read from `cad/parts/pick_head.py`. Neighbours are taken at their drawn distance.
The legs above the posts, the cage and the spring tube are left out, so it can only find too little.

Run:  python3 lanes/qa/pile_edge_points.py [walls]              where the touches land; 200 walls by default, seconds
      python3 lanes/qa/pile_edge_points.py --posts [walls]      the job with and without the posts, for several fillings
Standard library only; writes nothing. Every figure is [computed from assumed] (`as_built.ASSUMED`).
"""
from __future__ import annotations

import math
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fw"))
import calibration_sim as S  # noqa: E402  puts the twin and the service on the path
import params as P  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import held_card_hang as Q  # noqa: E402  the head as drawn

CARDS = 100


def watch(t, out: list) -> None:
    """Append (pocket, axis, side, sent, true, gap from lip to wall) for each wall-search touch that lands on the pile."""
    surface, plain = t.built.surface, t.cal_touch
    where: dict = {}

    def seen(pid, x, y, inside):
        where["at"] = (x, y)
        return surface(pid, x, y, inside)

    def cal_touch(pid, dx, dy):
        z = plain(pid, dx, dy)
        pile = len(t.pockets[pid].stack) * P.CARD_THICKNESS_MM
        if pid not in t.layout.trays and (dx or dy) and abs(dx) != P.PITCH_X_MM / 2 and abs(t._surface_mm - pile) < 1e-3:
            axis = "x" if dx else "y"
            sent, true = (dx, where["at"][0]) if dx else (dy, where["at"][1])
            side = 1 if sent > 0 else -1
            out.append((pid, axis, side, side * sent, side * true,
                        P.POCKET_HALF_INSIDE_MM[axis] - side * true - t.built.lip_r))
        return z
    t.built.surface, t.cal_touch = seen, cal_touch


def pct(v: list, f: float) -> float:
    v = sorted(v)
    return v[round(f * (len(v) - 1))]


# --- the posts ------------------------------------------------------------------------------------------------------------
ARM, BACK, TIP_R = Q.SPACING / 2, Q.SETBACKS[1], Q._drawn("POST_TIP_R")[0]     # 17, 2.5 (the fitted pair), 3
HALF, LEAD, PITCH = P.POCKET_HALF_INSIDE_MM["x"], P.LEAD_IN_WIDTH_MM, P.PITCH_X_MM
OFFS = [i * TIP_R / 20 for i in range(-20, 21)]
RISE = [BACK + TIP_R - math.sqrt(TIP_R ** 2 - u * u) for u in OFFS]             # the post's underside over the lip, across it


def ground(x: float, own: float, left: float, right: float) -> float:
    """Height of what stands at `x` from the pocket's centre, over the bin's underside: a pile's top, a lead-in or the land."""
    inside = own
    if abs(x) > PITCH / 2:
        inside, x = (right, x - PITCH) if x > 0 else (left, x + PITCH)
    up = abs(x) - HALF
    if up <= 0:
        return inside
    top = P.POCKET_WALL_TOP_MM
    return top if up >= LEAD else top - (LEAD - up) / math.tan(math.radians(P.LEAD_IN_ANGLE_DEG))


def posts_meet(ux: float, own: float, left: float, right: float) -> float:
    """The lip's height when the first post lands, with the cup `ux` from the pocket's true centre."""
    return max(ground(ux + side * ARM + u, own, left, right) - r for side in (-1, 1) for u, r in zip(OFFS, RISE))


def with_posts(t) -> None:
    """Every CAL_TOUCH on twin `t` stops at the posts too. Beyond the wall's ends the land goes on."""
    surface = t.built.surface
    at = {t.wall.position(p): p for p in t.pockets}

    def pile(pos) -> float:
        if not 0 <= pos[0] < t.wall.pocket_cols:
            return P.POCKET_WALL_TOP_MM
        p = at.get(pos)
        return P.POCKET_FLOOR_MM + (len(t.pockets[p].stack) * P.CARD_THICKNESS_MM if p else 0.0)

    def meets(pid, x, y, inside):
        h, slope = surface(pid, x, y, inside)
        col, *rest = t.wall.position(pid)
        post = posts_meet(x, inside, pile((col - 1, *rest)), pile((col + 1, *rest)))
        return (post, False) if post > h else (h, slope)
    t.built.surface = meets


FILLS = {
    "every pocket empty": lambda r, t, p: 0,
    "100 cards in every pocket": lambda r, t, p: 100,
    "0 to 100 cards, at random": lambda r, t, p: r.randint(0, 100),
    "95 to 100 cards, at random": lambda r, t, p: r.randint(95, 100),
}


def posts(walls: int = 200, lip: float | None = None) -> dict:
    """The service's job on the same walls with the lip alone (the twin's model) and with the posts, for each filling."""
    out = {}
    errors = S.replace(S.sweeps.BASE, lip_r=(lip, lip)) if lip else S.sweeps.BASE
    print(f"lip radius {lip or 'as the twin sweeps it, 5.5 to 6.5'}; {walls} walls each")
    for name, fill in FILLS.items():
        for on in (False, True):
            stops = over = false = touches = 0
            worst = []
            for seed in range(walls):
                t, r = S.build(errors, 0.030, seed), random.Random(seed)
                for p in t.pockets:
                    if p not in t.layout.trays:
                        t.load(p, ["card"] * fill(r, t, p))
                if on:
                    lip_only = t.built.surface
                    with_posts(t)
                    both = t.built.surface

                    def counted(pid, x, y, inside, a=lip_only, b=both):
                        nonlocal false
                        false += b(pid, x, y, inside)[0] > a(pid, x, y, inside)[0] + 0.5
                        return b(pid, x, y, inside)
                    t.built.surface = counted
                try:
                    rec = S.run_job(t, "service")
                except S.C.CalibrationStopped:
                    stops += 1
                    continue
                touches += rec.touches
                e = max(v for p, v in S.C.errors(t).items() if p != t.layout.station[0])
                worst.append(e)
                over += e > S.BAR_MM
            out[name, on] = (stops, over, max(worst, default=math.nan), false / walls)
            print(f"  {name:<28} {'posts too' if on else 'lip alone'}: {stops:3d} stopped, {over:3d} finished over {S.BAR_MM} mm, "
                  f"worst {max(worst, default=math.nan):.2f} mm; a post first {false / walls:.1f} times a wall")
    return out


def main(walls: int = 200) -> int:
    rows, per, pockets = [], Counter(), 0
    for seed in range(walls):
        t = S.store(S.build(S.sweeps.BASE, 0.030, seed), CARDS)
        got: list = []
        watch(t, got)
        S.run_job(t, "service")
        pockets += sum(p not in t.layout.trays for p in t.pockets)
        rows += got
        per.update(Counter((seed, *r[:3]) for r in got).values())
    print(f"{walls} walls, {pockets} pockets, {CARDS} cards in each: {len(rows) / pockets:.2f} wall-search touches a pocket on the pile")
    print("touches on one edge of one pile in a run (edges): " + ", ".join(f"{n}: {c}" for n, c in sorted(per.items())))
    print("mm, 5 % / middle / 95 % / most")
    for axis, card in (("x", 31.5), ("y", 44.0)):      # half a 63 x 88 mm card
        r = [q for q in rows if q[1] == axis]
        for name, i in (("sent, from the drawn centre", 3), ("cup, from the true centre", 4), ("lip to the pocket's wall", 5)):
            v = [q[i] for q in r]
            print(f"  {axis}  {name:<28} {pct(v, .05):6.2f} {pct(v, .5):6.2f} {pct(v, .95):6.2f} {max(v):6.2f}   least {min(v):.2f}")
        inside = [card - q[4] for q in r]
        print(f"  {axis}  {'cup centre to card edge':<28} {pct(inside, .05):6.2f} {pct(inside, .5):6.2f} {pct(inside, .95):6.2f} {max(inside):6.2f}"
              f"   least {min(inside):.2f}   ({len(r)} touches)")
    return 0


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--posts"]
    n = int(args[0]) if args else 200
    if "--posts" in sys.argv:
        for radius in (None, P.CUP_LIP_RADIUS_MM):
            posts(n, radius)
        sys.exit(0)
    sys.exit(main(n))
