"""The air tube from the pick head's fitting to the beam's flat, and its loop on the flat (T-0558). Not a printed part; checked by cad/tests/test_head_tube.py.

The way, from the cup: straight out of the fitting (+x, 9 mm under b), a FREE bow up and to the rear outside the belt's outer strand, a clip on
the mount plate's guide (`pick_head.tube_guide()`, T-0586), on round at 10.5 mm onto the flat, forward along the flat's right side, the loop's big
turn, back along the LEFT side, across between the flat's two screws, and onto the cable post. The moving side has to be the right one: the fitting
points right, and a tube coming from the left side would have to cross its own fixed side with 0.1 mm of height to spare.

The free bow is what lets the plunger rise by 4 mm. Nothing shapes it, so it is not drawn but computed: the shape of least bending energy of an
elastic rod of given length, clamped at the fitting and at the clip, free to turn about its own axis. Its shape needs no stiffness; the push it gives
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
FREE_L = 40.0                 # mm of tube between the fitting's mouth and the clip [assumed design value]: here the bow lifts the plunger a little at rest
E_TUBE = 45.0                 # MPa [assumed]: polyurethane of Shore A 95 at small strain; pages give 30 to 60, none for this tube
N = 40                        # pieces of the rod
MOUTH = (PH.HUB_X[1] + PH.FIT_ABOVE, 0.0, PH.PORT_Z)      # 20, 0, 30.9: the fitting's mouth, plunger at rest
TIED, HEADING = PH.guide_end()                            # where the guide's clip takes the tube, and which way it goes there: to the rear, already inward, and up
ON_FLAT = PH.HEAD_DROP + PH.FLAT_Z + S.FLAT_T + OD / 2    # 52.88: the tube's middle lying on the flat
AIR = 0.3                     # mm least air beside the free bow; it touches nothing hard


# --- the free bow ---------------------------------------------------------------------------------------------------
def _rod(a, ta, b, tb, length, start=None, stiff=None):
    """(points, least radius, bending energy / EI, tangents) of the rod from a (heading ta) to b (heading tb). `stiff`: how many times stiffer than EI
    it is at each of the N + 1 places it bends at, for a tube put together from two kinds (lanes/cad/tube_ways.py); without it, one tube all along."""
    from scipy.optimize import minimize
    a, b, ta, tb = (np.asarray(v, float) for v in (a, b, ta, tb))
    ds, want = length / N, (b - a) * N / length
    ends = np.ones(N + 1)
    ends[[0, -1]] = 2.0                                                          # a clamp stands half a piece from the first tangent

    if stiff is not None:
        ends *= stiff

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
    start = None if u <= 0.0 else _rod(MOUTH, (1, 0, 0), TIED, HEADING, length)[3]
    pts, r, e, _ = _rod((MOUTH[0], MOUTH[1], MOUTH[2] + u), (1, 0, 0), TIED, HEADING, length, start)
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
    """From the clip's near end up its slope and round onto the flat, head frame; from the slope's end on at the flat's height."""
    a0, (pitch, q) = PH.TG_CLIP[0], PH.TG_SLOPE
    (x, y, z), n = TIED, 6
    hx, hy = -math.sin(math.radians(a0)), math.cos(math.radians(a0))
    up = []
    for k in range(n):
        f = math.radians(pitch * (1 - k / n))
        d = q * (math.sin(math.radians(pitch)) - math.sin(f))
        up.append((x + hx * d, y + hy * d, PH.TG_Z - q * (1 - math.cos(f))))
    return up + _arc(*PH.TG_C, PH.TG_R, a0, 180.0, PH.TG_Z, 36)


EASE = 22.0                           # mm the moving side takes to ease out from the turn's end to LEG_X, in two equal bends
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
    y_leg, x_leg = cup_y + PH.TG_C[1], PH.TG_C[0] - PH.TG_R                           # 2.2: it eases out to 12.5 in the next EASE mm
    yu = U_FRONT + (cup_y - R.HEAD_Y[0]) / 2
    side = LEG_X - x_leg
    pts = _ess(x_leg, y_leg, LEG_X, y_leg - EASE, (side ** 2 + EASE ** 2) / 4 / side - 1e-6, z, "y")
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


def beside_the_bow():
    """What stands still on the head and beam beside the free bow, head frame, but for the guide itself, which holds it (check_bow() looks at that by itself)."""
    up = PH.Pos(0, 0, PH.HEAD_DROP)
    plate = PH.mount() - PH.box(PH.guide_room()[0], 40.0, PH.TG_FOOT[2] - 0.1, 40.0, PH.CAGE_TOP - 1.0, PH.TG_TOP + 1.0)
    belt = PH.box(S.x_out - S.BELT_T / 2, S.x_out + S.BELT_T / 2, -60.0, 60.0, *PH.BELT_Z)
    flat = PH.box(-S.FLAT_W / 2, S.FLAT_W / 2, -60.0, 60.0, PH.FLAT_Z, PH.FLAT_Z + S.FLAT_T)
    return {"cage": PH.cage(), "plate": plate, "belt": up * belt, "flat": up * flat}


def check_bow(length_mm=FREE_L):
    """The free bow over the plunger's whole travel: its bends, its air to the head, belt and flat, and its push on the plunger. Raises; returns figures."""
    us = (0.0, PH.TRIP, 1.5, PH.TRAVEL)
    fixed, out = beside_the_bow(), {}
    bends = {u: bow(u, length_mm)[1] for u in us}
    assert min(bends.values()) >= BEND, f"the free bow bends at {min(bends.values()):.1f} mm; the tube's maker allows {BEND:g}"
    # its first 3 mm are in the slot of cage and plate, which is cut for the fitting's button
    gaps = {u: air(bow(u, length_mm)[0], fixed) for u in us}
    worst = min(gaps.values())
    guide = PH.tube_guide()                                                    # but for the last 3 mm before the clip, which opens to the bow
    by_guide = min(air(bow(u, length_mm)[0][:-round(3.0 * N / length_mm)], {"guide": guide})[0] for u in us)
    assert by_guide >= AIR, f"the free bow passes {by_guide:.2f} mm from the guide it runs into"
    assert worst[0] >= AIR, f"the free bow passes {worst[0]:.2f} mm from the {worst[1]}"
    top = max(float(bow(u, length_mm)[0][:, 2].max()) for u in us) + OD / 2 - PH.HEAD_DROP
    assert top <= R.BAND, f"the free bow rises to b + {top:.1f}"
    out["least_bend_mm"], out["air_mm"] = round(float(min(bends.values())), 2), (round(worst[0], 2), worst[1])
    out["air_to_the_guide_mm"] = round(by_guide, 2)
    out["reaches_x_y_mm"] = tuple(round(max(float(bow(u, length_mm)[0][:, k].max()) for u in us) + OD / 2, 1) for k in (0, 1))
    push = {u: round(float(push_n(u, length_mm)), 2) for u in (0.0, PH.TRIP, PH.TRAVEL)}
    assert push[0.0] > -(PH.PRELOAD_N + PH.PLUNGER_N_B002) / 2, f"the bow lifts the plunger with {-push[0.0]:.2f} N: spring and weight may not bring it down"
    out["push_on_the_plunger_n"] = push
    return out


def check_guide():
    """The tube in the guide's clip: it lies on the floor, the walls squeeze it a little, the lips keep it in, and all of it stays in the band and off belt and flat."""
    g, run = PH.tube_guide(), turn()
    assert least_bend(run) >= BEND, f"the guide's turn is {least_bend(run):.2f} mm"
    gap = air(run, {"guide": g})[0]
    assert -0.2 <= gap <= -0.05, f"the clip squeezes the tube by {-gap:.2f} mm; 0.05 to 0.2 are meant to hold it"
    k0, k1 = PH.TG_CLIP
    held = math.radians(k1 - k0) * PH.TG_R
    assert held >= 4.0, f"the clip holds {held:.1f} mm of tube"
    top = g.bounding_box().max.Z
    assert top <= PH.HEAD_DROP + R.BAND and ON_FLAT + OD / 2 <= PH.HEAD_DROP + R.BAND, "clip or tube stands over the band"
    wide, mouth, z_lip = PH.TG_WAY
    chord = 2 * math.sqrt((OD / 2) ** 2 - (z_lip - PH.TG_Z) ** 2)
    assert chord - mouth >= 0.25, f"the lips leave the tube {chord - mouth:.2f} mm to slip out by"
    flat = PH.box(-S.FLAT_W / 2, S.FLAT_W / 2, -60.0, 60.0, PH.HEAD_DROP + PH.FLAT_Z, PH.HEAD_DROP + PH.FLAT_Z + S.FLAT_T)
    belt = PH.box(S.x_out - S.BELT_T / 2, S.x_out + S.BELT_T / 2, -60.0, 60.0, *(PH.HEAD_DROP + v for v in PH.BELT_Z))
    off = {"flat": g.distance_to(flat), "belt": g.distance_to(belt)}
    assert min(off.values()) >= 0.5, f"the guide stands too near: {off}"
    return {"turn_mm": round(float(least_bend(run)), 2), "squeeze_mm": round(-gap, 2), "held_mm": round(held, 1), "off_mm": {k: round(v, 2) for k, v in off.items()}}


def pair_line():
    """Middle of the cup switch's two wires, one over the other, from the guide's hole inside the clip's inner wall to the tube's inner side behind it:
    on the loop that is the outer side, where they are taped (ADR-0016 Amendment 3)."""
    h = PH.TG_HOLE
    x, y, z = (h[0] + h[1]) / 2, (h[2] + h[3]) / 2, ON_FLAT - 0.3
    r = PH.TG_R - PH.TG_WAY[0] / 2 - PH.TG_WALL - PH.WIRE_D - 0.3
    return [(x, y, PH.TG_FOOT[4] + 0.5), (x - 0.8, y + 2.0, z)] + _arc(*PH.TG_C[:2], r, 35.0, 90.0, z, 12)


def check_pair():
    """That way is free: guide, flat, band and the tube's bow."""
    pts, half = pair_line(), PH.WIRE_D                                         # two wires high: a round of that radius holds both
    flat = PH.box(-S.FLAT_W / 2, S.FLAT_W / 2, -60.0, 60.0, PH.HEAD_DROP + PH.FLAT_Z, PH.HEAD_DROP + PH.FLAT_Z + S.FLAT_T)
    w = line(pts[1:])
    gaps = {"guide": w.distance_to(PH.tube_guide()) - half, "flat": w.distance_to(flat) - half,
            "tube": min(line(bow(u)[0]).distance_to(line(pts)) for u in (0.0, PH.TRAVEL)) - OD / 2 - half}
    assert min(gaps.values()) >= 0.1, f"no way for the cup switch's wires beside the clip: {gaps}"
    assert max(p[2] for p in pts) + half <= PH.HEAD_DROP + R.BAND, "the cup switch's wires stand over the band"
    return {k: round(v, 2) for k, v in gaps.items()}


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


def check_wall(err=None, down=None, od=OD, refuse=True):
    """Bow, guide and turn against every printed piece of the wall: down and up at every pocket and tray, along the wall on both levels, and up and
    down in the lift's tower. Raises under AIR in a pocket, 1 mm elsewhere; returns the nearest of each. `down`, `od`: another tube than the drawn one,
    its points with the plunger risen by 1.5 (lanes/cad/tube_ways.py); `refuse` off: it only measures."""
    err = PH.R.PLACE_ERR if err is None else err
    wall = [(tag, s, B._bb(s)) for tag, _, s in B.wall_assembly()]
    guide = PH.tube_guide()
    gb = PH.guide_room()
    down = down or [tuple(p) for p in bow(1.5)[0]] + turn()
    best = {}

    def note(k, mm, what):
        best[k] = min(best.get(k, (math.inf, "")), (round(mm, 2), what))
    for p in R.pockets():
        low = R.b_down(p["surface"])
        for lift in (0.0, 3.0, 8.0):                                             # the wall's top is 40.8: 8 mm up the bow is over it
            dz = low + lift - PH.HEAD_DROP
            pts = [(x + p["x"], y + p["y"], z + dz) for x, y, z in down]
            lo, hi = np.min(pts, 0) - od / 2 - 4, np.max(pts, 0) + od / 2 + 4
            for tag, s, bb in wall:
                if all(bb[k] < hi[k] and bb[k + 3] > lo[k] for k in range(3)):
                    note("in a pocket", line(pts).distance_to(s) - od / 2 - err, f"{tag} at {p['name']}, {lift:g} mm up")
                    note("guide in a pocket", (PH.Pos(p["x"], p["y"], dz) * guide).distance_to(s) - err, f"{tag} at {p['name']}")
    reach = [(min(q[k] for q in down) - od / 2, max(q[k] for q in down) + od / 2) for k in range(3)]
    x0, x1 = min(reach[0][0], gb[0]), max(reach[0][1], gb[1])
    y1, z1 = max(reach[1][1], gb[3]), max(reach[2][1], PH.HEAD_DROP + R.BAND)

    def room(xa, xb, ba, bb_):
        return B.box(xa + x0, xb + x1, R.HEAD_Y[0] + reach[1][0], R.HEAD_Y[1] + y1, ba - PH.HEAD_DROP + reach[2][0], bb_ - PH.HEAD_DROP + z1)
    for key, bx in {"along level 0": room(R.X_HOME, R.X_LAST, R.b_travel(0), R.b_travel(0)), "along level 1": room(R.X_HOME, R.X_LAST, R.b_travel(1), R.b_travel(1)),
                    "in the lift's tower": room(R.X_WELL, R.X_WELL, R.B_MIN, R.B_MAX)}.items():
        for tag, s, _ in wall:
            note(key, bx.distance_to(s), tag)
    for k, (mm, what) in best.items():
        assert not refuse or mm >= (AIR if "pocket" in k else 1.0), f"{k}: {mm:.2f} mm to {what}"
    return best


def for_the_page():
    """What demo/components.json draws as `w-loop-beam`: {"points_mm", "tail": {"rides", "from"}, "cad": {"points"}}, from the root to the fitting at the
    page's own pose (head home, in the tower, level 0). The page moves a run's far end with the head but rolls no loop, so the big turn is
    drawn where it is with the head at the front, and only the straight side behind it grows longer than the tube is. Points in cad's beam band say
    where in it they lie, as the page asks."""
    cup_y, x_mast, b = R.HEAD_Y[1], R.X_WELL, R.b_travel(0)
    fixed = [p for p in loop(R.HEAD_Y[0]) if p[0] < 12.4]                          # the head at the front: the side that moves with it left out
    fixed = [p for k, p in enumerate(fixed) if p[1] >= U_FRONT + 0.01 or k % 2 == 0]
    fixed = [p for p in fixed if not (p[1] > U_FRONT and (p[0] > 8.0 or p[0] > -10.0 and p[1] < 190.0))]                      # neither its first bend nor what lies beside the way onto the flat
    root = [(10.5, 200.0, ON_FLAT - PH.HEAD_DROP)] + fixed[::-1][::3]
    moving = [loop(cup_y)[0]] + to_beam(turn(), cup_y)[-4::-4] + to_beam(bow(0.0)[0], cup_y)[-1::-4] 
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
    for f in (check_bow, check_guide, check_pair, check_flat, check_wall):
        print(f.__name__, f())
