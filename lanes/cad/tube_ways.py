"""Ways to lead the air tube from the pick head's plunger to the beam's flat, compared by the push of the free tube on the plunger (finding T-0586).

    python3 lanes/cad/tube_ways.py            the table
    python3 lanes/cad/tube_ways.py --search   looks for the elbow's best clip place again (minutes)
    python3 lanes/cad/tube_ways.py --link     a piece of silicone tube S-013 between fitting and clip, with its joints (T-0594), against the wall's solids (minutes)
    python3 lanes/cad/tube_ways.py --link-search   looks for the link's best clip places again (about 20 minutes)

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


# --- a link of silicone tube with its two joints (T-0594) ----------------------------------------------------------------
# S-013's 3 mm bore goes over the 4 mm tube at both ends: over a stub that stands in the fitting, and over the tube coming out of the clip.
E_SOFT, S_OD, S_ID = 2.5, 5.0, 3.0                              # MPa [assumed]: 50 Shore A, for which one maker prints 190 psi at 100 % (finding T-0594)
OD_JOINT = math.sqrt(H.OD ** 2 + S_OD ** 2 - S_ID ** 2)         # 5.66: stretched over the 4 mm tube, its wall's area kept [derived]
EI_JOINT = EI + E_SOFT * math.pi / 64 * (OD_JOINT ** 4 - H.OD ** 4)
GAP = 0.5                                                       # mm of bare 4 mm tube before a joint, at the button and at the clip [assumed design value]
MOUTH_X = H.MOUTH[0]                                            # 20.0: the bought fitting's
BARB_X = PH.HUB_X[1] + 9.0                                      # 14.3: a barb SMC M-5AU-4 in the same port: A 12 [verified: finding T-0594] less 3 of thread [assumed]
WALL_X = 32.45                                                  # x of a pocket's wall beside the cup in the middle; from z 37 up it leans away by 30 degrees
Q_PITCH = 10.2                                                  # mm the tube bends down at before the clip, where a clip slopes


def sloped(deg, cx, cy, pitch):
    """Where the free tube ends if the clip turns with its centre at cx, cy up to `deg` and then slopes down by `pitch` degrees."""
    a, f = math.radians(deg), math.radians(pitch)
    hx, hy, run = -math.sin(a), math.cos(a), Q_PITCH * math.sin(f)
    return (cx + PH.TG_R * math.cos(a) - hx * run, cy + PH.TG_R * math.sin(a) - hy * run, PH.TG_Z - Q_PITCH * (1 - math.cos(f))), \
        (hx * math.cos(f), hy * math.cos(f), math.sin(f))


def wall_air(pts, od):
    """mm of air to a pocket's wall after PLACE_ERR, from the two planes the wall shows the tube (quick; H.check_wall() has the solids)."""
    x, z = pts[:, 0], pts[:, 2]
    return float((np.maximum(WALL_X - x, 9.98 + 0.5 * (z - 40.0) - 0.866 * (x - 24.0)) - od / 2 - PH.R.PLACE_ERR).min())


def link(length, joint, mouth_x=MOUTH_X, end=DRAWN):
    """A link in a free tube of `length` with `joint` mm of overlap at each end (at a barb: only at the clip). Figures as in way(), and the shape at 1.2 mm of rise."""
    s = np.linspace(0.0, length, H.N + 1)
    e = length - s
    g, j = (GAP, joint) if mouth_x == MOUTH_X else (0.0, 0.0)
    tube, sleeve = (s < g) | (e < GAP), (s <= g + j) | (e <= GAP + joint)
    if g == 0.0:
        sleeve = e <= GAP + joint
    stiff = np.where(tube, EI, np.where(sleeve, EI_JOINT, SILICONE)) / SILICONE
    od = np.where(tube, H.OD, np.where(sleeve, OD_JOINT, S_OD))
    seed, energy, bend, right, top, shape = None, [], math.inf, -math.inf, -math.inf, None
    ta, (p, tp) = (1.0, 0.0, 0.0), end
    for u in (0.0, 0.2, PH.TRIP - 0.2, PH.TRIP + 0.2, PH.TRAVEL - 0.2, PH.TRAVEL + 0.2):
        pts, _, en, seed = H._rod((mouth_x, 0.0, PH.PORT_Z + u), ta, p, tp, length, seed, stiff)
        t = seed.reshape(-1, 3)
        t = np.vstack([ta, t / np.linalg.norm(t, axis=1)[:, None], tp])
        k = np.linalg.norm(np.diff(t, axis=0), axis=1) * H.N / length
        k[[0, -1]] *= 2
        bend = min(bend, 1 / k[~(tube | sleeve)].max())
        right, top = max(right, (pts[:, 0] + od / 2).max()), max(top, (pts[:, 2] + od / 2).max())
        energy.append(en)
        if u == PH.TRIP + 0.2:
            shape = pts
    push = [SILICONE * (energy[k + 1] - energy[k]) / d for k, d in ((0, 0.2), (2, 0.4), (4, 0.4))]
    return {"push": push, "bend": bend, "right": right, "over_b": top - PH.HEAD_DROP, "air": wall_air(shape, od), "shape": shape, "od": od,
            "soft": length - g - j - GAP - joint}


# name, free length, joint, mouth, end: the drawn clip, and the best places --link-search found
LINKS = [("drawn clip, no joints counted", 42.7, 0.0, MOUTH_X, DRAWN),
         ("drawn clip, joints of 5", 42.7, 5.0, MOUTH_X, DRAWN),
         ("drawn clip, joints of 5, longer", 50.0, 5.0, MOUTH_X, DRAWN),
         ("best place, joints of 5", 41.6, 5.0, MOUTH_X, sloped(21.6, 12.4, 18.0, 14.9)),
         ("best place, joints of 3", 38.4, 3.0, MOUTH_X, sloped(21.6, 15.0, 16.9, 16.4)),
         ("a barb in the fitting's place, clip sloped", 45.2, 5.0, BARB_X, sloped(43.0, 13.8, 20.3, 16.1))]


def solids(got):
    """(least air in a pocket, least air along the wall and in the lift's tower) of a link, against the wall as drawn."""
    pts, od = got["shape"], got["od"]
    out = []
    for d in sorted(set(od)):
        idx = np.flatnonzero(od == d)
        for run in np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1):
            if len(run) > 1:
                out.append(H.check_wall(down=[tuple(map(float, q)) for q in pts[run]], od=float(d), refuse=False))
    pocket = [o["in a pocket"] for o in out if "in a pocket" in o]
    return min(pocket), min(v for o in out for k, v in o.items() if "pocket" not in k)


def link_cost(q, joint, mouth_x, least):
    deg, cx, cy, pitch, length = q
    try:
        g = link(length, joint, mouth_x, sloped(deg, cx, cy, pitch))
    except AssertionError:
        return 1e3
    inner = cx + (PH.TG_R - 3.5) * math.cos(math.radians(deg))
    return max(0, 0.35 - g["air"]) + 3 * max(0, g["right"] - 36.5) + 3 * max(0, least + 0.2 - g["bend"]) + 3 * max(0, g["over_b"] - 15.0) \
        + 3 * max(0, 16.6 - inner) + 3 * max(0, cy + PH.TG_R - 31.0) + 2 * max(0, -0.15 - g["push"][0]) + 2 * max(0, g["push"][1] - 0.03)


if __name__ == "__main__":
    if "--link-search" in sys.argv:
        from scipy.optimize import differential_evolution
        H.N = 30
        for joint, mouth_x, least in ((5.0, MOUTH_X, 10.0), (5.0, MOUTH_X, 8.0), (4.0, MOUTH_X, 8.0), (3.0, MOUTH_X, 10.0), (3.0, MOUTH_X, 8.0), (5.0, BARB_X, 10.0)):
            got = differential_evolution(link_cost, [(0, 75), (10, 22), (5, 20.5), (0, 50), (28, 60)], args=(joint, mouth_x, least), seed=2, popsize=7, maxiter=28,
                                         polish=False, init="sobol")
            print(joint, mouth_x, least, [round(float(v), 1) for v in got.x], round(float(got.fun), 2), flush=True)
        sys.exit()
    if "--link" in sys.argv:
        print("| Link | Free / soft (mm) | Push at rest / trip / stop (N) | Least bend of the silicone (mm) | Top over b, 15 allowed (mm) | Air in a pocket, 0.3 wanted (mm) | "
              "Air along the wall and in the tower, 1 wanted (mm) |\n| --- | --- | --- | --- | --- | --- | --- |")
        for name, length, joint, mouth_x, end in LINKS:
            g = link(length, joint, mouth_x, end)
            (a, _), (b, who) = solids(g)
            print(f"| {name} | {length:g} / {g['soft']:.1f} | " + " / ".join(f"{v:.2f}" for v in g["push"]) + f" | {g['bend']:.1f} | {g['over_b']:.1f} | {a:.2f} | {b:.2f} {who} |", flush=True)
        sys.exit()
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
