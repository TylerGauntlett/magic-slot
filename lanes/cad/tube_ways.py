"""Ways to lead the air tube from the pick head's plunger to the beam's flat, compared by the push of the free tube on the plunger (finding T-0586).

    python3 lanes/cad/tube_ways.py            the table
    python3 lanes/cad/tube_ways.py --search   looks for the elbow's best clip place again (minutes)
    python3 lanes/cad/tube_ways.py --link     a piece of silicone tube S-013 between fitting and clip, with its joints (T-0594, T-0600), against the wall's solids (minutes)
    python3 lanes/cad/tube_ways.py --barb     the link on the barb S-092 in the head as drawn: every check of it (T-0600)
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
T0586 = held(31.0, 12.7, 18.0, 10.5)                                            # the level clip, drawn until T-0600
DRAWN = PH.guide_end()                                                         # the clip with its slope
ELBOW = {"tilt": -9.5, "end": (28.5, 14.7, 11.9, 11.1), "length": 72.6}        # the best place --search finds inside the limits
SILICONE = 2.5 * math.pi / 64 * (5.0 ** 4 - 3.0 ** 4)    # N mm2: S-013, 3 x 5 mm, E 2.5 MPa [assumed]
WAYS = [("T-0558: tie outside, straight fitting", STRAIGHT, T0558, 38.3, EI),
        ("T-0558's place, tube shorter by 0.25", STRAIGHT, T0558, 38.05, EI),
        ("T-0558's place, a longer tube", STRAIGHT, T0558, 42.7, EI),
        ("T-0586: clip further in, level, at the flat's height", STRAIGHT, T0586, 42.7, EI),
        ("drawn: the clip slopes down to the bow (T-0600)", STRAIGHT, DRAWN, H.FREE_L, EI),
        ("elbow to the front, best clip place", elbow(ELBOW["tilt"]), held(*ELBOW["end"]), ELBOW["length"], EI),
        ("elbow to the front, reach not limited", elbow(), held(75.0, 22.0, 18.0, 12.5), 92.0, EI),
        ("T-0586's place, all of silicone tube S-013", STRAIGHT, T0586, 42.7, SILICONE)]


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
# SMC M-5AU-4, S-092, in the same port [verified: https://ca01.smcworld.com/catalog/BEST-5-6-en/pdf/6-p0144-0154-m_en.pdf p. 151, 2027-01-01]: 12 overall, barb 5, thread and
# seal 4, hex 7, bore 1.8. Scaled off that drawing, which has no figure for them: barb 3.7 across, neck 2.6, the seal 0.7 thick, so 3.3 of thread
BARB_ABOVE, BARB_L, BARB_AF, BARB_OD, BARB_THREAD = 8.7, 5.0, 7.0, 3.7, 3.3
BARB_X = PH.HUB_X[1] + BARB_ABOVE                               # 14.0: the barb's tip, where the link begins to bend
LINK_L = 41.5                                                   # mm from the barb's tip to the clip [assumed design value], of it the last BARE bare 4 mm tube
BARE = 1.0                                                      # mm: nearer to the clip the joint's thick end would stand over the band [derived: check_barb()]
LINK_CUT = BARB_L + LINK_L - BARE                               # 45.5: the piece of S-013 to cut
LINK_BEND = 10.0                                                # mm least bend for S-013 [assumed]: 8 to 10 (finding T-0594)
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


def link(length, joint, mouth_x=MOUTH_X, end=T0586, rise=None, gap=GAP):
    """A link in a free tube of `length` with `joint` mm of overlap at each end (at a barb: only at the clip). Figures as in way(), and the shape at 1.2 mm of rise, or at `rise`. `gap`: the bare tube at the clip."""
    s = np.linspace(0.0, length, H.N + 1)
    e = length - s
    g, j = (GAP, joint) if mouth_x == MOUTH_X else (0.0, 0.0)
    tube, sleeve = (s < g) | (e < gap), (s <= g + j) | (e <= gap + joint)
    if g == 0.0:
        sleeve = e <= gap + joint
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
    if rise is not None:
        shape = H._rod((mouth_x, 0.0, PH.PORT_Z + rise), ta, p, tp, length, None, stiff)[0]
    push = [SILICONE * (energy[k + 1] - energy[k]) / d for k, d in ((0, 0.2), (2, 0.4), (4, 0.4))]
    return {"push": push, "bend": bend, "right": right, "over_b": top - PH.HEAD_DROP, "air": wall_air(shape, od), "shape": shape, "od": od,
            "soft": length - g - j - gap - joint}


# name, free length, joint, mouth, end: the level clip of T-0586, the best places --link-search found, and the head as drawn
LINKS = [("level clip, no joints counted", 42.7, 0.0, MOUTH_X, T0586),
         ("level clip, joints of 5", 42.7, 5.0, MOUTH_X, T0586),
         ("level clip, joints of 5, longer", 50.0, 5.0, MOUTH_X, T0586),
         ("best place, joints of 5", 41.6, 5.0, MOUTH_X, sloped(21.6, 12.4, 18.0, 14.9)),
         ("best place, joints of 3", 38.4, 3.0, MOUTH_X, sloped(21.6, 15.0, 16.9, 16.4)),
         ("drawn clip, behind the bought fitting", 40.0, 5.0, MOUTH_X, DRAWN),
         ("drawn clip, on the barb", LINK_L, 5.0, BARB_X, DRAWN)]


def solids(got):
    """(least air in a pocket, least air along the wall and in the lift's tower) of a link, against the wall as drawn."""
    out = [H.check_wall(down=pts, od=d, refuse=False) for pts, d in _stretches(got)]
    pocket = [o["in a pocket"] for o in out if "in a pocket" in o]
    return min(pocket), min(v for o in out for k, v in o.items() if "pocket" not in k)


def _stretches(got):
    """(points, diameter) of each stretch of a link that is equally thick all along."""
    pts, od = got["shape"], got["od"]
    for d in sorted(set(od)):
        idx = np.flatnonzero(od == d)
        for run in np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1):
            if len(run) > 1:
                yield [tuple(map(float, q)) for q in pts[run]], float(d)


def barb(u=0.0, turn=0.0):
    """The barb fitting over its seat, screwed home at `turn` degrees, and the silicone pushed over it, in the head frame with the plunger risen by u."""
    from build123d import Align, Cylinder, Pos, RegularPolygon, Rot, extrude
    over = math.sqrt(BARB_OD ** 2 + S_OD ** 2 - S_ID ** 2)                     # 5.45: stretched over the barb, its wall's area kept [derived]
    at = Pos(PH.HUB_X[1], 0, PH.PORT_Z + u) * Rot(0, 90, 0) * Rot(0, 0, turn)
    up = (Align.CENTER, Align.CENTER, Align.MIN)
    return at * (extrude(RegularPolygon(BARB_AF / 2, 6, major_radius=False), BARB_ABOVE - BARB_L) + Pos(0, 0, BARB_ABOVE - BARB_L) * Cylinder(over / 2, BARB_L, align=up))


def check_barb(length=LINK_L):
    """The second way through the head as drawn (T-0600): the barb in the fitting's port, the link over the plunger's travel against head, belt, flat and clip, its
    bends, the band over the beam, and its push. The wall is solids()' part. Raises; returns figures."""
    from build123d import Align, Cylinder, Plane, Pos
    assert BARB_THREAD <= PH.FIT_THREAD + 1.0, "the barb's thread meets the port's end before its seal seats"
    stretch = BARB_OD / S_ID - 1
    assert 0.1 <= stretch <= 0.5, f"the barb stretches the bore by {stretch:.0%}: loose under 10 %, hard to push on over 50 %"
    fixed = {**H.beside_the_bow(), "carriage": PH.carriage_face()}
    near = min((barb(u, t).distance_to(s), n) for u in (0.0, PH.TRAVEL / 2, PH.TRAVEL) for t in (0.0, 15.0, 30.0) for n, s in fixed.items())
    assert near[0] >= PH.CLEAR - 0.02, f"the barb passes {near[0]:.2f} mm from the {near[1]}"
    guide, gaps = PH.tube_guide(), []
    (p, t), up = DRAWN, (Align.CENTER, Align.CENTER, Align.MIN)                # the sleeve's end, cut square
    sleeve = Plane(origin=p, z_dir=tuple(-v for v in t)) * Pos(0, 0, BARE) * Cylinder(OD_JOINT / 2, 3.0, align=up)
    by_guide = [sleeve.distance_to(guide)]
    for rise in (0.0, PH.TRIP, PH.TRAVEL):
        g = link(length, 5.0, BARB_X, DRAWN, rise, BARE)
        for pts, d in _stretches(g):
            w = H.line(pts)
            gaps += [(w.distance_to(s) - d / 2, n) for n, s in fixed.items()]
        far = np.linalg.norm(g["shape"] - np.array(DRAWN[0]), axis=1) > 3.0
        by_guide.append(H.line([tuple(map(float, q)) for q in g["shape"][far]]).distance_to(guide) - OD_JOINT / 2)
    assert min(gaps)[0] >= H.AIR, f"the link passes {min(gaps)[0]:.2f} mm from the {min(gaps)[1]}"
    assert min(by_guide) >= 0.2, f"the link's joint stands {min(by_guide):.2f} mm from the clip"
    assert g["bend"] >= LINK_BEND, f"the silicone bends at {g['bend']:.1f} mm"
    top = max(sleeve.bounding_box().max.Z, (g["shape"][far][:, 2] + g["od"][far] / 2).max()) - PH.HEAD_DROP       # the sleeve slopes, so it is taken as a solid
    assert top <= PH.BAND, f"the link rises to b + {top:.2f}"
    assert g["push"][0] > -(PH.PRELOAD_N + PH.PLUNGER_N_B002) / 2, "the link lifts the plunger"
    return {"barb_to": (round(near[0], 2), near[1]), "link_to": (round(min(gaps)[0], 2), min(gaps)[1]), "joint_to_clip_mm": round(min(by_guide), 2), "bend_mm": round(float(g["bend"]), 1),
            "over_b_mm": round(float(top), 2), "push_n": [round(float(v), 2) for v in g["push"]], "bore_stretch": round(stretch, 2)}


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
    if "--barb" in sys.argv:
        print(check_barb(), "air in a pocket, and along the wall and in the tower:", solids(link(LINK_L, 5.0, BARB_X, DRAWN, None, BARE)))
        for d in (-1.0, -0.5, 0.5, 1.0):
            g = link(LINK_L + d, 5.0, BARB_X, DRAWN, None, BARE)
            print(f"{LINK_L + d:g} mm:", [round(float(v), 2) for v in g["push"]], f"bend {g['bend']:.1f}, b + {g['over_b']:.2f}, air {g['air']:.2f}")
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
