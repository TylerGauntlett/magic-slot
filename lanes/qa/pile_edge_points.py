#!/usr/bin/env python3
"""Where the calibration's wall searches come down on what lies in a pocket (T-0488, for B-002 step 11c).

Runs the service's own calibration job (`lanes/fw/calibration_sim.py`) on simulated built walls with 100 cards in every
storage and scratch pocket, and collects every wall-search touch that lands on the pile, by the twin's ground truth. For
each axis it prints how many there are, where the job sent the cup (from the *drawn* centre) and where the cup really was
(from the pocket's *true* centre), and how far the lip then was from the pocket's wall. The two differ because a search
only lands on the pile where the pocket is off its drawing or the lip is small: on the drawing itself the first try is on
the slope.

`--head` asks a second question the twin does not: what the rest of the head meets meanwhile. The twin knows only the lip.
Here the lowest parts of the drawn head (posts, legs, the spring's tube, the cage) are laid over the drawn walls, this
pocket's cards and the neighbours', beside the lip:
  * a part of the plunger that lands first trips the switch, and the job takes that height for the lip's;
  * the cage hangs from the carriage: where it lands first nothing trips, and the lift drives it onto the wall ("crash").
Sizes come from `cad/parts/pick_head.py`, simplified to boxes; checked against its solids in finding T-0488. Neighbours are
taken at their drawn distance.

Run:  python3 lanes/qa/pile_edge_points.py [walls]              where the touches land; 200 walls by default, seconds
      python3 lanes/qa/pile_edge_points.py --head [walls]       the job with and without the rest of the head, for several fillings
      python3 lanes/qa/pile_edge_points.py --head --from-land [walls]     the same with each wall searched from the land inward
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


# --- the rest of the head --------------------------------------------------------------------------------------------------
ARM, BACK, TIP_R = Q.SPACING / 2, Q.SETBACKS[1], Q._drawn("POST_TIP_R")[0]     # 17, 2.5 (the fitted pair), 3
TRIP = Q._drawn("TRIP")[0]                                                       # 1.0: the plunger's rise when the switch trips
# (x0, x1, y0, y1, lowest z over the relaxed lip), the cup's axis at 0, in pick_head.py's frame turned to the motion frame (its +y
# is toward the corridor, motion's -Y: ICD-01 section 1). Legs: LEG_Z0, 6 wide. Tube: SPRING_XY, TUBE_Z0, radius 3.2.
PLUNGER = [(sx * 15 - 3, sx * 15 + 3, -2.0, 2.0, 9.0) for sx in (-1, 1)] + [(-19.7, -13.3, 8.8, 15.2, 5.7)]
for _i in range(-10, 11):                                                        # the posts' domes, in slices across x
    _u = _i * TIP_R / 10
    PLUNGER += [(sx * ARM + _u, sx * ARM + _u, 0.0, 0.0, BACK + TIP_R - math.sqrt(TIP_R ** 2 - _u * _u)) for sx in (-1, 1)]
CAGE = (-19.5, 19.5, -19.5, 19.5, 25.0 + TRIP)                                   # CAGE_HALF; its height while nothing has tripped
TOP, SLOPE = P.POCKET_WALL_TOP_MM, 1 / math.tan(math.radians(P.LEAD_IN_ANGLE_DEG))


def wall_under(a: float, b: float, half: float, pitch: float, grid: list) -> float:
    """The highest wall (lead-in or land) between `a` and `b` from the pocket's centre along one axis; -inf over pockets only.
    `grid`: whether there is a pocket on the - and + side. Where there is none the land goes on."""
    best = -math.inf
    for q in [a + (b - a) * i / 40 for i in range(41)] if b > a else [a]:
        side = 1 if q > 0 else -1
        r = abs(q)
        if r > pitch / 2:
            if not grid[side > 0]:
                return TOP
            r = pitch - r
        up = r - half
        if up > 0:
            best = max(best, TOP - max(0.0, P.LEAD_IN_WIDTH_MM - up) * SLOPE)
    return best


def lands(box: tuple, ux: float, uy: float, pile) -> float:
    """The lip's height (over the bin's underside) when `box` of the head lands, the cup at (ux, uy) from the pocket's centre.
    `pile(i, j)`: the height of what lies in the pocket `i` columns and `j` rows away, None where there is no pocket."""
    x0, x1, y0, y1, z = box
    x0, x1, y0, y1 = x0 + ux, x1 + ux, y0 + uy, y1 + uy
    hx, hy = P.POCKET_HALF_INSIDE_MM["x"], P.POCKET_HALF_INSIDE_MM["y"]
    high = max(wall_under(x0, x1, hx, P.PITCH_X_MM, [pile(-1, 0) is not None, pile(1, 0) is not None]),
               wall_under(y0, y1, hy, P.PITCH_Y_MM, [pile(0, -1) is not None, pile(0, 1) is not None]))
    for i in {round(x0 / P.PITCH_X_MM), round(x1 / P.PITCH_X_MM)}:
        for j in {round(y0 / P.PITCH_Y_MM), round(y1 / P.PITCH_Y_MM)}:
            high = max(high, pile(i, j) if pile(i, j) is not None else TOP)
    return high - z


def with_head(t, count: Counter) -> None:
    """Every CAL_TOUCH on twin `t` meets the whole head. `count`: `first` (a part of the plunger landed over 0.5 mm before
    the lip) and `crash` (the cage did; the reading is then left as the lip's, which flatters the job)."""
    surface = t.built.surface
    at = {t.wall.position(p): p for p in t.pockets}

    def meets(pid, x, y, inside):
        h, slope = surface(pid, x, y, inside)
        col, row, level = t.wall.position(pid)

        def pile(i, j):
            if not i and not j:
                return inside
            if not (0 <= col + i < t.wall.pocket_cols and 0 <= row + j < 2):
                return None
            p = at.get((col + i, row + j, level))
            return P.POCKET_FLOOR_MM + (len(t.pockets[p].stack) * P.CARD_THICKNESS_MM if p else 0.0)
        first = max(lands(b, x, y, pile) for b in PLUNGER)
        count["crash"] += lands(CAGE, x, y, pile) > max(h, first) + 0.5
        if first > h + 0.5:
            count["first"] += 1
        return (first, False) if first > h else (h, slope)
    t.built.surface = meets


class FromLand(S.S.Job):
    """The service's job with each wall searched from the land inward: the first try OUT mm further out, so that the lip
    comes to a slope from above and no try goes down beside a wall. A try outside the reach moves in until one is allowed."""
    OUT = 3 * S.C.STEP                          # 3.75: the lip is past the slope's foot for any pocket within +-3 mm

    def edge(self, pid, axis, side, top, floor=None):
        plain = S.C.start
        for k in (3, 2, 1, 0):                  # the start furthest out that the reach allows
            s = side * (plain(axis) + k * S.C.STEP)
            if self.reachable(pid, s if axis == "x" else 0.0, s if axis == "y" else 0.0):
                break
        S.C.start = lambda a: plain(a) + k * S.C.STEP
        try:
            return super().edge(pid, axis, side, top, floor)
        finally:
            S.C.start = plain

    def reachable(self, pid, dx, dy):
        x, y, _ = self.t.pockets[pid].xyz
        return (abs(dx) <= P.PITCH_X_MM / 2 and abs(dy) <= P.PITCH_Y_MM / 2 and 0 <= x + dx <= self.t.x_max + 1e-6
                and 0 <= y + dy <= P.TRAVEL_Y_MM + P.AXIS_OVERTRAVEL_MM)


FILLS = {
    "every pocket empty": lambda r, t, p: 0,
    "100 cards in every pocket": lambda r, t, p: 100,
    "0 to 100 cards, at random": lambda r, t, p: r.randint(0, 100),
    "95 to 100 cards, at random": lambda r, t, p: r.randint(95, 100),
}


def head(walls: int = 200, lip: float | None = None, from_land: bool = False) -> dict:
    """The job on the same walls with the lip alone (the twin's model) and with the whole head, for each filling."""
    out = {}
    errors = S.replace(S.sweeps.BASE, lip_r=(lip, lip)) if lip else S.sweeps.BASE
    print(f"lip radius {lip or 'as the twin sweeps it, 5.5 to 6.5'}; {walls} walls each; walls searched "
          f"{'from the land inward' if from_land else 'as the service does'}")
    for name, fill in FILLS.items():
        for on in (False, True):
            stops, worst, touches, count = 0, [], 0, Counter()
            for seed in range(walls):
                t, r = S.build(errors, 0.030, seed), random.Random(seed)
                for p in t.pockets:
                    if p not in t.layout.trays:
                        t.load(p, ["card"] * fill(r, t, p))
                if on:
                    with_head(t, count)
                try:
                    if from_land:
                        t.home()
                        t.measure_wall()
                        rec = FromLand(t).run()
                    else:
                        rec = S.run_job(t, "service")
                except S.C.CalibrationStopped:
                    stops += 1
                    continue
                touches += rec.touches
                worst.append(max(v for p, v in S.C.errors(t).items() if p != t.layout.station[0]))
            over = sum(w > S.BAR_MM for w in worst)
            out[name, on] = (stops, over, max(worst, default=math.nan), count["first"] / walls, count["crash"] / walls)
            print(f"  {name:<28} {'whole head' if on else 'lip alone '}: {stops:3d} stopped, {over:3d} finished over {S.BAR_MM} mm, "
                  f"worst {max(worst, default=math.nan):.2f} mm, {touches / len(worst) if worst else math.nan:.0f} touches; "
                  f"a wall: {count['first'] / walls:.1f} times another part first, {count['crash'] / walls:.1f} crashes")
    return out


def main(walls: int = 200, lip: float | None = None) -> int:
    errors = S.replace(S.sweeps.BASE, lip_r=(lip, lip)) if lip else S.sweeps.BASE
    rows, per, pockets = [], Counter(), 0
    for seed in range(walls):
        t = S.store(S.build(errors, 0.030, seed), CARDS)
        got: list = []
        watch(t, got)
        S.run_job(t, "service")
        pockets += sum(p not in t.layout.trays for p in t.pockets)
        rows += got
        per.update(Counter((seed, *r[:3]) for r in got).values())
    print(f"lip radius {lip or 'as the twin sweeps it, 5.5 to 6.5'}: {walls} walls, {pockets} pockets, {CARDS} cards in each: {len(rows) / pockets:.2f} wall-search touches a pocket on the pile")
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
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    n = int(args[0]) if args else 200
    if "--head" in sys.argv:
        for radius in (None, P.CUP_LIP_RADIUS_MM):
            head(n, radius, "--from-land" in sys.argv)
        sys.exit(0)
    sys.exit(main(n) or main(n, P.CUP_LIP_RADIUS_MM))
