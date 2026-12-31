"""The air tube from the pick head's fitting to the beam's flat, and its loop on the flat (T-0558). Not a printed part; checked by cad/tests/test_head_tube.py.

The way, from the cup: straight out of the fitting (+x, 9 mm under b), a FREE bow up and to the rear outside the belt's outer strand, a tie at the
guide on the mount plate (`pick_head.tube_guide()`), half a turn at 10.5 mm onto the flat, forward along the flat's right side, the loop's big
turn, back along the LEFT side, across between the flat's two screws, and onto the cable post. The moving side has to be the right one: the fitting
points right, and a tube coming from the left side would have to cross its own fixed side with 0.1 mm of height to spare.

The free bow is what lets the plunger rise by 4 mm. Nothing shapes it, so it is not drawn but computed: the shape of least bending energy of an
elastic rod of given length, clamped at the fitting and at the tie, free to turn about its own axis. Its shape needs no stiffness; the push it gives
the plunger does, and that is [assumed] until B-002: E_TUBE, no set from the roll, no pressure.

Frame: pick_head.py's (cup's axis, z 0 at the lip, b at 40), or x from the mast, y of the bin frame and z from b on the beam.
"""
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import pick_head as PH   # noqa: E402
from bought import kq2   # noqa: E402

R, S, B = PH.R, PH.S, PH.R.B
OD, ID = S.TUBE_OD, 2.5       # mm S-011 [verified: https://pneumaticdepot.com/u-5-32-2-5-100f-w.html, 2026-12-29]
BEND = 10.0                   # mm least radius its maker allows [verified: the same page, finding T-0533]
FREE_L = 38.3                 # mm of tube between the fitting's mouth and the tie [assumed design value]: here the bow hardly pushes the plunger at rest
E_TUBE = 45.0                 # MPa [assumed]: polyurethane of Shore A 95 at small strain; pages give 30 to 60, none for this tube
N = 40                        # pieces of the rod
MOUTH = (PH.HUB_X[1] + PH.FIT_ABOVE, 0.0, PH.PORT_Z)      # 20, 0, 30.9: the fitting's mouth, plunger at rest
TIED = (PH.TG_C[0] + PH.TG_R, PH.TG_C[1], PH.TG_Z)        # where the round corner takes the tube, heading to the rear
ON_FLAT = PH.HEAD_DROP + PH.FLAT_Z + S.FLAT_T + OD / 2    # 52.88: the tube's middle lying on the flat
AIR = 0.3                     # mm least air beside the free bow; it touches nothing hard


# --- the free bow ---------------------------------------------------------------------------------------------------
def _rod(a, ta, b, tb, length, start=None):
    """(points, least radius, bending energy / EI, tangents) of the rod from a (heading ta) to b (heading tb)."""
    from scipy.optimize import minimize
    a, b, ta, tb = (np.asarray(v, float) for v in (a, b, ta, tb))
    ds, want = length / N, (b - a) * N / length
    ends = np.ones(N + 1)
    ends[[0, -1]] = 2.0                                                          # a clamp stands half a piece from the first tangent

    def unit(q):
        v = q.reshape(-1, 3)
        n = np.linalg.norm(v, axis=1)
        return v / n[:, None], n

    def energy(q):
        t, n = unit(q)
        d = np.diff(np.vstack([ta, t, tb]), axis=0)
        g = np.zeros((N + 2, 3))
        g[1:] += 2 * ends[:, None] * d
        g[:-1] -= 2 * ends[:, None] * d
        g = g[1:-1]
        g = (g - (g * t).sum(1)[:, None] * t) / n[:, None] + 0.2 * (n - 1)[:, None] * t
        return (ends[:, None] * d * d).sum() + 0.1 * ((n - 1) ** 2).sum(), g.ravel()

    def slope(q):
        t, n = unit(q)
        return ((np.eye(3)[None] - t[:, :, None] * t[:, None, :]) / n[:, None, None]).transpose(1, 0, 2).reshape(3, -1)
    if start is None:
        s = np.linspace(0, 1, N)[:, None]
        start = (ta * (1 - s) ** 2 + tb * s ** 2 + (b - a) / length * 2 * s * (1 - s) + np.array([0.02, 0.01, 0.03])).ravel()
    got = minimize(energy, start, jac=True, method="SLSQP", constraints={"type": "eq", "fun": lambda q: unit(q)[0].sum(0) - want, "jac": slope},
                   options={"maxiter": 800, "ftol": 1e-11})
    t = unit(got.x)[0]
    pts = np.vstack([a, a + np.cumsum(t, 0) * ds])
    assert np.linalg.norm(pts[-1] - b) < 0.02, f"no shape found for a tube of {length:g} mm: {got.message}"
    k = np.linalg.norm(np.diff(np.vstack([ta, t, tb]), axis=0), axis=1) / ds
    k[[0, -1]] *= 2
    return pts, 1 / k.max(), got.fun / ds / 2, got.x


@lru_cache(maxsize=None)
def bow(u=0.0, length=FREE_L):
    """(points in the head frame, least radius mm, energy / EI) of the free bow with the plunger risen by u."""
    start = None if u <= 0.0 else _rod(MOUTH, (1, 0, 0), TIED, (0, 1, 0), length)[3]
    pts, r, e, _ = _rod((MOUTH[0], MOUTH[1], MOUTH[2] + u), (1, 0, 0), TIED, (0, 1, 0), length, start)
    return pts, r, e


def push_n(u, length=FREE_L, e_mpa=E_TUBE):
    """N the bow pushes the plunger DOWN with, risen by u [derived from assumed]; negative: it lifts it."""
    ei = e_mpa * math.pi / 64 * (OD ** 4 - ID ** 4)
    lo, hi = max(u - 0.2, 0.0), u + 0.2
    return ei * (bow(hi, length)[2] - bow(lo, length)[2]) / (hi - lo)


# --- on the guide and the flat ----------------------------------------------------------------------------------------
def _arc(cx, cy, r, a0, a1, z, n=24):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)), z) for k in range(n + 1)]


def turn():
    """From the tie half round onto the flat, head frame; it climbs the 1.2 mm to the flat's top behind the tie, before it is over the flat."""
    out = []
    for k in range(61):
        a = 180.0 * k / 60
        s = min(max((a - 20.0) / 92.0, 0.0), 1.0)
        z = PH.TG_Z + (ON_FLAT - PH.TG_Z) * s * s * (3 - 2 * s)
        out.append((PH.TG_C[0] + PH.TG_R * math.cos(math.radians(a)), PH.TG_C[1] + PH.TG_R * math.sin(math.radians(a)), z))
    return out


LEG_X = S.BEND_R["y"]                 # 12.5: the loop's two sides, left and right of the beam's middle
CROSS_R = 10.2                        # mm the bends where the fixed side crosses to the left
CROSS_Y = 196.0                       # y it crosses at: half way between the flat's two screws (186 and 206)
U_FRONT = S.FLAT_Y0 + LEG_X + OD / 2 + 0.6     # 33.6: the big turn's centre with the head at the front: the tube ends 0.6 behind the beam's tip


def _ess(x0, y0, x1, y1, r, z, along):
    """Two equal bends of radius r from (x0, y0) to (x1, y1), entering and leaving along x or y; what is over in that direction is left straight."""
    side, run = (x1 - x0, y1 - y0) if along == "y" else (y1 - y0, x1 - x0)
    if abs(side) >= 2 * r:
        a, straight = 90.0, abs(side) - 2 * r
    else:
        a, straight = math.degrees(math.acos(1 - abs(side) / 2 / r)), 0.0
    need = 2 * r * math.sin(math.radians(a))
    assert need <= abs(run) + 1e-6, f"{abs(run):.1f} mm are too short for two bends of {r:g} (they take {need:.1f})"
    f, sg = math.copysign(1.0, run), math.copysign(1.0, side)
    pq = [(r * math.sin(math.radians(a * k / 16)), r * (1 - math.cos(math.radians(a * k / 16)))) for k in range(17)]
    lead = (abs(run) - need) / 2
    first = [(lead + p, q) for p, q in pq]
    second = [(abs(run) - lead - p, abs(side) - q) for p, q in reversed(pq)]
    assert abs(second[0][1] - first[-1][1] - straight) < 1e-6
    pts = [(0.0, 0.0)] + first + second + [(abs(run), abs(side))]
    return [(x0 + sg * q, y0 + f * p, z) if along == "y" else (x0 + f * p, y0 + sg * q, z) for p, q in pts]


def loop(cup_y):
    """The tube on the flat with the cup at cup_y, x from the mast, y of the bin frame, z from b: from the end of the guide's turn to the cable post."""
    z = ON_FLAT - PH.HEAD_DROP
    y_leg, x_leg = cup_y + PH.TG_C[1], PH.TG_C[0] - PH.TG_R                           # 9.5: it eases out to 12.5 in the next 20 mm
    yu = U_FRONT + (cup_y - R.HEAD_Y[0]) / 2
    pts = _ess(x_leg, y_leg, LEG_X, y_leg - 20.0, 30.0, z, "y")
    pts += _arc(0.0, yu, LEG_X, 0.0, -180.0, z, 48)
    pts += [(-LEG_X, CROSS_Y - CROSS_R, z)] + _arc(-LEG_X + CROSS_R, CROSS_Y - CROSS_R, CROSS_R, 180.0, 90.0, z)
    pts += _ess(1.0, CROSS_Y, 22.0, POST_Y, CROSS_R, z, "x")
    return pts


POST_Y = 210.1                        # y of the tube on the cable post (beam_root.CP_Y's middle; lanes/elec/scripts/cable_runs.py POST)


def to_beam(points, cup_y):
    """Head frame to the beam's (z from b)."""
    return [(float(x), float(y) + cup_y, float(z) - PH.HEAD_DROP) for x, y, z in points]


def whole(cup_y, u=0.0):
    """The tube from the fitting's mouth to the cable post, in the beam's frame."""
    return to_beam(bow(u)[0], cup_y) + to_beam(turn(), cup_y) + loop(cup_y)


def length(points):
    return sum(math.dist(a, b) for a, b in zip(points, points[1:]))


def least_bend(points):
    """Least radius of a run drawn as points: of the circle through every three, straight joints left out. Points closer than 0.05 mm count once."""
    pts = [points[0]]
    for p in points[1:]:
        if math.dist(p, pts[-1]) > 0.05:
            pts.append(p)
    out = math.inf
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        ab, bc = np.subtract(b, a), np.subtract(c, b)
        cos = float(ab @ bc / np.linalg.norm(ab) / np.linalg.norm(bc))
        ang = math.acos(max(-1.0, min(1.0, cos)))
        if ang > 1e-4:
            out = min(out, min(np.linalg.norm(ab), np.linalg.norm(bc)) / ang)     # the shorter side: a bend drawn between a short and a long piece
    return out


# --- against what is drawn ---------------------------------------------------------------------------------------------
def line(points):
    from build123d import Polyline
    pts = [points[0]]
    for p in points[1:]:
        if math.dist(p, pts[-1]) > 0.05:
            pts.append(p)
    return Polyline(*[tuple(map(float, p)) for p in pts])


def air(points, solids):
    """(mm, name): least air between the tube along `points` and the named solids; negative: it is inside one by up to its radius."""
    w = line(points)
    return min((w.distance_to(s) - OD / 2, n) for n, s in _each(solids))


def _each(solids):
    """(name, solid) of a dict whose values are solids or lists of them."""
    return [(n, s) for n, v in solids.items() for s in (v if isinstance(v, (list, tuple)) else [v])]


def beside_the_bow(guide=None):
    """What stands still on the head and beam beside the free bow, head frame, but for the guide itself, which it is tied to."""
    up = PH.Pos(0, 0, PH.HEAD_DROP)
    plate = PH.mount() - PH.box(PH.TG_FOOT[0] - 0.2, 40.0, PH.TG_FOOT[2] - 0.1, 40.0, PH.CAGE_TOP - 1.0, PH.TG_TOP + 1.0)
    belt = PH.box(S.x_out - S.BELT_T / 2, S.x_out + S.BELT_T / 2, -60.0, 60.0, *PH.BELT_Z)
    flat = PH.box(-S.FLAT_W / 2, S.FLAT_W / 2, -60.0, 60.0, PH.FLAT_Z, PH.FLAT_Z + S.FLAT_T)
    f = PH.TG_FOOT
    foot = PH.box(*f[:4], PH.CAGE_TOP, f[4])
    return {"cage": PH.cage(), "plate": plate, "belt": up * belt, "flat": up * flat, "guide's foot": guide or foot}


def check_bow(length_mm=FREE_L):
    """The free bow over the plunger's whole travel: its bends, its air to the head, belt and flat, and its push on the plunger. Raises; returns figures."""
    us = (0.0, PH.TRIP, 1.5, PH.TRAVEL)
    fixed, out = beside_the_bow(), {}
    bends = {u: bow(u, length_mm)[1] for u in us}
    assert min(bends.values()) >= BEND, f"the free bow bends at {min(bends.values()):.1f} mm; the tube's maker allows {BEND:g}"
    # its first 3 mm are in the slot of cage and plate, which is cut for the fitting's button
    gaps = {u: air(bow(u, length_mm)[0], fixed) for u in us}
    worst = min(gaps.values())
    assert worst[0] >= AIR, f"the free bow passes {worst[0]:.2f} mm from the {worst[1]}"
    top = max(float(bow(u, length_mm)[0][:, 2].max()) for u in us) + OD / 2 - PH.HEAD_DROP
    assert top <= R.BAND, f"the free bow rises to b + {top:.1f}"
    out["least_bend_mm"], out["air_mm"] = round(float(min(bends.values())), 2), (round(worst[0], 2), worst[1])
    out["reaches_x_y_mm"] = tuple(round(max(float(bow(u, length_mm)[0][:, k].max()) for u in us) + OD / 2, 1) for k in (0, 1))
    push = {u: round(float(push_n(u, length_mm)), 2) for u in (0.0, PH.TRIP, PH.TRAVEL)}
    assert push[0.0] > -(PH.PRELOAD_N + PH.PLUNGER_N_B002) / 2, f"the bow lifts the plunger with {-push[0.0]:.2f} N: spring and weight may not bring it down"
    out["push_on_the_plunger_n"] = push
    return out


def check_guide():
    """The tube's half turn in the guide: it lies on the ledge against the corner, and tube and tie stay inside the band."""
    g, run = PH.tube_guide(), turn()
    assert least_bend(run) >= BEND, f"the guide's turn is {least_bend(run):.2f} mm"
    gap = air(run, {"guide": g})[0]
    assert -0.01 <= gap <= 0.15, f"the tube is {gap:.2f} mm off its guide"
    tie_top = PH.TG_Z + OD / 2 + R.TIE
    assert tie_top <= PH.HEAD_DROP + R.BAND, f"the tie ends at b + {tie_top - PH.HEAD_DROP:.2f}, over the band"
    # the tie's loop: down through the corner, out under the tube, up outside it, back over the top; 2.4 wide, 1.1 thick
    at, w, shaft, window = PH.TG_TIE
    r_out = PH.TG_R + OD / 2
    loop_ = PH.box(shaft[0] + 0.3, shaft[0] + 1.4, -1.2, 1.2, window[0] + 0.5, tie_top) + PH.box(shaft[0] + 0.3, r_out + 1.2, -1.2, 1.2, window[0] + 0.5, window[0] + 1.6) \
        + PH.box(r_out + 0.1, r_out + 1.2, -1.2, 1.2, window[0] + 0.5, tie_top) + PH.box(shaft[0] + 0.3, r_out + 1.2, -1.2, 1.2, tie_top - R.TIE, tie_top)
    loop_ = PH.Pos(PH.TG_C[0], PH.TG_C[1], 0) * PH.Rot(0, 0, at) * loop_
    assert PH._vol(loop_, g) < 1e-3, "no way for the guide's tie"
    return {"turn_mm": round(float(least_bend(run)), 2), "tie_under_the_band_mm": round(PH.HEAD_DROP + R.BAND - tie_top, 2)}


def check_flat(step=13.0):
    """The loop on the flat at every reach, from the front to the hard stop: its bends, the flat's screws, itself, the root; and the head with its
    guide against the drive, right back."""
    import beam_root as BR
    screws = {f"flat screw {k + 1}": s for k, s in enumerate(BR.flat_screws())}
    root = {"root block": BR.root_block(), "z home switch": sum(BR.z_home_switch()[1:], BR.z_home_switch()[0]), "z home screws": [v for pair in BR.z_home_screws() for v in pair],
            "belt": BR.belt(), "pulley": BR.pulley(), "outer idler": BR.idler(BR.C_OUT), "inner idler": BR.idler(BR.C_IN)}
    stop = S.YH_CUP + S.YH_GAUGE
    ys = [R.HEAD_Y[0] + step * k for k in range(int((stop - R.HEAD_Y[0]) / step) + 1)] + [stop]
    bend, near, own, lengths = math.inf, (math.inf, ""), math.inf, []
    for y in ys:
        run = to_beam(turn(), y) + loop(y)
        bend = min(bend, least_bend(run))
        lengths.append(length(whole(y)))
        assert min(p[1] for p in run) - OD / 2 >= S.FLAT_Y0, f"the loop stands {S.FLAT_Y0 - min(p[1] for p in run) + OD / 2:.1f} mm in front of the beam's tip"
        assert max(abs(p[0]) for p in loop(y) if p[1] < 190.0) + OD / 2 <= S.FLAT_W / 2, "the loop hangs over the flat's edge"
        near = min(near, air(run + [run[-1]], {**screws, **root}))
        k = len(turn()) + 18                                                   # the head's side against the crossing behind it
        front, back = np.array(run[:k]), np.array(run[k + 60:])
        own = min(own, float(np.linalg.norm(front[:, None] - back[None], axis=2).min()) - OD)
    assert bend >= BEND, f"the loop on the flat bends at {bend:.2f} mm"
    assert near[0] >= AIR, f"the tube passes {near[0]:.2f} mm from the {near[1]}"
    assert own >= S.GAP, f"the tube's moving side comes within {own:.2f} mm of its fixed side"
    assert max(lengths) - min(lengths) < 0.6, f"the loop does not keep its length: {min(lengths):.1f} to {max(lengths):.1f} mm"
    head = PH.Pos(0, stop, -PH.HEAD_DROP) * PH.tube_guide()
    gap, who = min((head.distance_to(s), n) for n, s in _each({**root, "flat": BR.flat()}))
    assert gap >= 0.5, f"the guide passes {gap:.2f} mm from the {who}, the head on its stop"
    return {"loop_bend_mm": round(float(bend), 2), "tube_to": (round(near[0], 2), near[1]), "tube_to_itself_mm": round(own, 1),
            "guide_to": (round(gap, 2), who), "fitting_to_post_mm": round(max(lengths), 1)}


def check_wall(err=None):
    """Bow, guide and turn against every printed piece of the wall: down and up at every pocket and tray, along the wall on both levels, and up and
    down in the lift's tower. Raises under AIR in a pocket, 1 mm elsewhere; returns the nearest of each."""
    err = PH.R.PLACE_ERR if err is None else err
    wall = [(tag, s, B._bb(s)) for tag, _, s in B.wall_assembly()]
    guide = PH.tube_guide()
    gb = PH.guide_room()
    down = [tuple(p) for p in bow(1.5)[0]] + turn()[:31]
    best = {}

    def note(k, mm, what):
        best[k] = min(best.get(k, (math.inf, "")), (round(mm, 2), what))
    for p in R.pockets():
        low = R.b_down(p["surface"])
        for lift in (0.0, 3.0, 8.0):                                             # the wall's top is 40.8: 8 mm up the bow is over it
            dz = low + lift - PH.HEAD_DROP
            pts = [(x + p["x"], y + p["y"], z + dz) for x, y, z in down]
            lo, hi = np.min(pts, 0) - OD / 2 - 4, np.max(pts, 0) + OD / 2 + 4
            for tag, s, bb in wall:
                if all(bb[k] < hi[k] and bb[k + 3] > lo[k] for k in range(3)):
                    note("in a pocket", line(pts).distance_to(s) - OD / 2 - err, f"{tag} at {p['name']}, {lift:g} mm up")
                    note("guide in a pocket", (PH.Pos(p["x"], p["y"], dz) * guide).distance_to(s) - err, f"{tag} at {p['name']}")
    reach = [(min(q[k] for q in down) - OD / 2, max(q[k] for q in down) + OD / 2) for k in range(3)]
    x0, x1 = min(reach[0][0], gb[0]), max(reach[0][1], gb[1])
    y1, z1 = max(reach[1][1], gb[3]), max(reach[2][1], PH.HEAD_DROP + R.BAND)

    def room(xa, xb, ba, bb_):
        return B.box(xa + x0, xb + x1, R.HEAD_Y[0] + reach[1][0], R.HEAD_Y[1] + y1, ba - PH.HEAD_DROP + reach[2][0], bb_ - PH.HEAD_DROP + z1)
    for key, bx in {"along level 0": room(R.X_HOME, R.X_LAST, R.b_travel(0), R.b_travel(0)), "along level 1": room(R.X_HOME, R.X_LAST, R.b_travel(1), R.b_travel(1)),
                    "in the lift's tower": room(R.X_WELL, R.X_WELL, R.B_MIN, R.B_MAX)}.items():
        for tag, s, _ in wall:
            note(key, bx.distance_to(s), tag)
    for k, (mm, what) in best.items():
        assert mm >= (AIR if "pocket" in k else 1.0), f"{k}: {mm:.2f} mm to {what}"
    return best


def for_the_page():
    """What demo/components.json draws as `w-loop-beam`: {"points_mm", "tail": {"rides", "from"}, "cad": {"points"}}, from the root to the fitting at the
    page's own pose (head home, in the tower, level 0). The page moves a run's far end with the head but rolls no loop, so the big turn is
    drawn where it is with the head at the front, and only the straight side behind it grows longer than the tube is. Points in cad's beam band say
    where in it they lie, as the page asks."""
    cup_y, x_mast, b = R.HEAD_Y[1], R.X_WELL, R.b_travel(0)
    fixed = [p for p in loop(R.HEAD_Y[0]) if p[0] < 12.4]                          # the head at the front: the side that moves with it left out
    fixed = [p for k, p in enumerate(fixed) if p[1] >= U_FRONT + 0.01 or k % 2 == 0]
    fixed = [p for p in fixed if not (p[0] > 8.0 and p[1] > U_FRONT)]                      # neither its first bend nor what lies beside the way onto the flat
    root = [(10.5, 200.0, ON_FLAT - PH.HEAD_DROP)] + fixed[::-1][::3]
    moving = [loop(cup_y)[0]] + to_beam(turn(), cup_y)[-6::-6] + to_beam(bow(0.0)[0], cup_y)[-1::-4] 
    out, band = [], []
    for k, (x, y, z) in enumerate(root + moving):
        if -R.HEAD_HALF <= x <= R.HEAD_HALF and R.BEAM[2] <= y <= R.BEAM[3] and z >= 0.0:
            out.append({"at": [1, 1, 1], "offset_mm": [round(x - R.HEAD_HALF, 2), round(y - R.BEAM[3], 2), round(z - R.BAND, 2)]})
            band.append(k)
        else:
            out.append([round(x + x_mast, 2), round(y, 2), round(z + b, 2)])
    assert band == list(range(band[0], band[-1] + 1)), "the run leaves the beam band and comes back"
    return {"points_mm": out, "tail": {"rides": "reach", "from": len(root)}, "cad": {"points": [band[0], band[-1]]}}


if __name__ == "__main__":
    if "--page" in sys.argv:
        import json
        print(json.dumps(for_the_page()))
        sys.exit()
    for f in (check_bow, check_guide, check_flat, check_wall):
        print(f.__name__, f())
