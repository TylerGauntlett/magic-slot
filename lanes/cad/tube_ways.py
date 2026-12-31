"""Ways to lead the air tube from the pick head's plunger to the beam's flat, compared by the push of the free tube on the plunger (finding T-0586).

    python3 lanes/cad/tube_ways.py            the table
    python3 lanes/cad/tube_ways.py --search   looks for the elbow's best clip place again (minutes)

Every way is the same elastic rod as `_head_tube.push_n()`: E 45 MPa [assumed], no set from the roll. The limits that decide are the tube's 10 mm of bend,
the pocket's wall, and how far right the head may reach in the lift's tower (REACH_X). The elbow is SMC KQ2L04-M5A, L1 15.4, L2 14.8, thread 3 mm
[verified: https://docs.rs-online.com/35f3/A700000013284524.pdf p. 108, 2026-12-31; the thread by its total: A 15.9 less half of D1 8.2 is 11.8 over the seat]."""
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "cad" / "parts"), str(ROOT / "cad")]
import _head_tube as H   # noqa: E402
import pick_head as PH   # noqa: E402

REACH_X = 35.9            # mm right of the cup's axis: T-0558's bow reached 35.8 and passed the tower's lid and bins with 1.9
ELBOW_AXIS = PH.HUB_X[1] + 11.8       # 17.1: the elbow's axis, screwed into the plunger's own port
ELBOW_L1 = 15.4
EI = H.E_TUBE * math.pi / 64 * (H.OD ** 4 - H.ID ** 4)
STRAIGHT = (H.MOUTH, (1.0, 0.0, 0.0))


def elbow(tilt=0.0, way=-1):
    """Mouth and heading of the elbow turned to the front (-1) or the rear (+1), tilted up by `tilt` degrees."""
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    return (ELBOW_AXIS, way * ELBOW_L1 * c, PH.PORT_Z + ELBOW_L1 * s), (0.0, way * c, s)


def held(deg, cx, cy, r, z=PH.TG_Z):
    a = math.radians(deg)
    return (cx + r * math.cos(a), cy + r * math.sin(a), z), (-math.sin(a), math.cos(a), 0.0)


def way(start, end, length, ei=EI):
    """(push at rest, trip, hard stop in N; least bend; furthest right, front and top of the tube) of a free tube from `start` to `end`."""
    (m, tm), (p, tp) = start, end
    seed, energy, bend, all_ = None, {}, math.inf, []
    for u in (0.0, 0.2, PH.TRIP - 0.2, PH.TRIP + 0.2, PH.TRAVEL - 0.2, PH.TRAVEL + 0.2):
        pts, r, e, seed = H._rod((m[0], m[1], m[2] + u), tm, p, tp, length, seed)
        energy[u], bend = e, min(bend, r)
        all_.append(pts)
    e = list(energy.values())
    a = np.vstack(all_)
    push = [ei * (e[1] - e[0]) / 0.2, ei * (e[3] - e[2]) / 0.4, ei * (e[5] - e[4]) / 0.4]
    return push, bend, a[:, 0].max() + H.OD / 2, a[:, 1].min() - H.OD / 2, a[:, 2].max() + H.OD / 2


T0558 = (30.5, 20.5, 51.7), (0.0, 1.0, 0.0)
DRAWN = held(PH.TG_CLIP[0], *PH.TG_C, PH.TG_R)
ELBOW = {"tilt": -9.5, "end": (28.5, 14.7, 11.9, 11.1), "length": 72.6}        # the best place --search finds inside the limits
SILICONE = 2.5 * math.pi / 64 * (5.0 ** 4 - 3.0 ** 4)    # N mm2: S-013, 3 x 5 mm, E 2.5 MPa [assumed]
WAYS = [("T-0558: tie outside, straight fitting", STRAIGHT, T0558, 38.3, EI),
        ("T-0558's place, tube shorter by 0.25", STRAIGHT, T0558, 38.05, EI),
        ("T-0558's place, a longer tube", STRAIGHT, T0558, 42.7, EI),
        ("drawn: clip further in, at the flat's height", STRAIGHT, DRAWN, H.FREE_L, EI),
        ("elbow to the front, best clip place", elbow(ELBOW["tilt"]), held(*ELBOW["end"]), ELBOW["length"], EI),
        ("elbow to the front, reach not limited", elbow(), held(75.0, 22.0, 18.0, 12.5), 92.0, EI),
        ("drawn place, all of silicone tube S-013", STRAIGHT, DRAWN, H.FREE_L, SILICONE)]


def cost(q):
    deg, cx, cy, r, length, tilt = q
    try:
        push, bend, right, front, top = way(elbow(tilt), held(deg, cx, cy, r), length)
    except AssertionError:
        return 1e3
    a = math.radians(deg)
    inner = cx + (r - 3.5) * math.cos(a) - 1.6 * math.sin(a)                  # the clip's inner wall has to stay off the flat, x 15.9
    return 5 * max(0, -0.15 - push[0]) + abs(push[1]) + 0.3 * abs(push[2]) + 4 * max(0, 10.4 - bend) + 3 * max(0, right - REACH_X) \
        + 3 * max(0, cy + r - 31.0) + 3 * max(0, 16.6 - inner) + 3 * max(0, top - 55.0)


if __name__ == "__main__":
    if "--search" in sys.argv:
        from scipy.optimize import differential_evolution
        H.N = 20
        for seed in (1, 2):
            got = differential_evolution(cost, [(-20, 110), (9, 24), (5, 20.5), (10.4, 13), (55, 100), (-10, 30)], seed=seed, popsize=8, maxiter=35, polish=False, init="sobol")
            print([round(float(v), 1) for v in got.x], round(float(got.fun), 2), flush=True)
        sys.exit()
    print("| Way | Free tube (mm) | At rest (N) | At the trip (N) | At the hard stop (N) | Least bend (mm) | Reaches right / front / top (mm) |\n| --- | --- | --- | --- | --- | --- | --- |")
    for name, start, end, length, ei in WAYS:
        for d in (-0.5, 0.0, 0.5):
            try:
                push, bend, right, front, top = way(start, end, length + d, ei)
                print(f"| {name} | {length + d:g} | " + " | ".join(f"{v:.2f}" for v in push) + f" | {bend:.1f} | {right:.1f} / {front:.1f} / {top:.1f} |", flush=True)
            except AssertionError as err:
                print(f"| {name} | {length + d:g} | {err} |")
