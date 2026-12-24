"""The two rolling cable loops (T-0406): where the bought chains (cad/bought/drag_chain.py) lie at any position of the cart and lift.

Frame: the bin frame, mast at x, lift at b (retriever_envelope.py). A loop is a flexible stretch of whole links between two end
links that lie straight: the fixed end link and the moving one. Both legs run the same way (`along`) from the ends to a half
circle of radius r, which rolls half as far as the moving end moves. The same law, from `data()`, moves the links on the page.

  track loop  the 10 x 10 chain (S-039), flat on the starter's floor, pins upright. Fixed end tied up under the board's deck
              (bin_deck_board's four slots), moving end tied under the loop arm (P-034, loop_arm.py) on the cart; 30 links, 600 mm.
              The fixed end stands at x 415, not at ICD-02's 425: base 2's left wall is whole at x 432, and the tube (R10) has to
              turn to the front between the chain's mouth and it.
  mast loop   a 7 x 7 chain, standing over the track motor beside the reach motor, bend up, pins along y. Fixed end tied to the mast
              loop's foot (P-035, mast_loop_foot.py) on the cart, moving end to the tongue of the reach motor mount (P-029).
              15 links, 225 mm. Not behind the lift screw (ICD-02 section 4, ADR-0016): that room is 10 mm front to back, and the
              10 x 10 chain is 17.2 mm wide, the 7 x 7 chain 13.3.
"""
import math

import retriever_envelope as R
from bought import drag_chain as DC
from build123d import Compound, Plane

B, S = R.B, R.S
FLOOR = R.BASE_FLOOR                                     # -67: inside floor of the bases
C10, C7 = DC.CHAINS["10x10"], DC.CHAINS["7x7"]

# --- the track loop [assumed design values unless derived] ---------------------------------------------------------------
TRACK_FIX_X = B.LOOP_FIX_X                               # 415: where the fixed end link's mouth stands
TRACK_Y = (B.LOOP_FIX_Y, R.LOOP_LANE_Y)                          # the two runs' middles: 93.5 and 144.0
TRACK_ARM_X = R.LOOP_ARM_X[1] - C10["pitch"]             # 40: the moving run's last pivot; the end link lies under the arm, to x 60 (ICD-02: the arm at +44)
TRACK_FLEX = 28                                          # links between the end links: 560 mm
TRACK_Z = FLOOR + C10["w"] / 2                           # -58.4
# --- the mast loop ----------------------------------------------------------------------------------------------------------
MAST_X = R.ML_X                                          # (71, 101) the legs' middles from the mast: moving, fixed
MAST_Y = R.ML_Y                                          # 209
MAST_FLEX = R.ML_FLEX                                    # 13 links, 195 mm


def track(x):
    """The track loop with the mast at x: (fixed pivot, moving pivot, along, across, r, chain, flexible links)."""
    return {"fixed": (TRACK_FIX_X - C10["pitch"], TRACK_Y[0], TRACK_Z), "moving": (x + TRACK_ARM_X, TRACK_Y[1], TRACK_Z),
            "along": (-1.0, 0.0, 0.0), "across": (0.0, 1.0, 0.0), "r": (TRACK_Y[1] - TRACK_Y[0]) / 2, "size": "10x10", "flex": TRACK_FLEX}


def mast(x, b):
    """The mast loop with the mast at x and the lift at b."""
    return {"fixed": (x + MAST_X[1], MAST_Y, R.ML_FOOT_Z), "moving": (x + MAST_X[0], MAST_Y, b + R.ML_LIFT_Z),
            "along": (0.0, 0.0, 1.0), "across": (-1.0, 0.0, 0.0), "r": (MAST_X[1] - MAST_X[0]) / 2, "size": "7x7", "flex": MAST_FLEX}


def _dot(a, b):
    return sum(p * q for p, q in zip(a, b))


def legs(lp):
    """(straight run on the fixed side, on the moving side), mm. Negative: the chain does not reach."""
    length = lp["flex"] * DC.CHAINS[lp["size"]]["pitch"]
    step = _dot(lp["along"], [m - f for m, f in zip(lp["moving"], lp["fixed"])])     # how far the moving end stands ahead
    return (length - math.pi * lp["r"] + step) / 2, (length - math.pi * lp["r"] - step) / 2


def point(lp, s):
    """(along, across) of the chain's middle line, from the fixed pivot, `s` mm along it (negative: the fixed end link)."""
    lf, lm = legs(lp)
    r = lp["r"]
    if s <= lf:
        return s, 0.0
    if s <= lf + math.pi * r:
        t = (s - lf) / r
        return lf + r * math.sin(t), r - r * math.cos(t)
    return lf - (s - lf - math.pi * r), 2 * r


def solid(lp):
    """Every link of the loop where it lies, one compound of separate bodies."""
    p, links = DC.CHAINS[lp["size"]]["pitch"], []
    one = DC.link(lp["size"], lp["r"])
    al, ac = lp["along"], lp["across"]
    for k in range(-1, lp["flex"] + 1):
        (a0, c0), (a1, c1) = point(lp, k * p), point(lp, (k + 1) * p)
        n = math.hypot(a1 - a0, c1 - c0)
        t = ((a1 - a0) / n, (c1 - c0) / n)
        at = [f + (a0 + a1) / 2 * u + (c0 + c1) / 2 * v for f, u, v in zip(lp["fixed"], al, ac)]
        x_dir = [t[0] * u + t[1] * v for u, v in zip(al, ac)]
        y_dir = [-t[1] * u + t[0] * v for u, v in zip(al, ac)]
        z_dir = (x_dir[1] * y_dir[2] - x_dir[2] * y_dir[1], x_dir[2] * y_dir[0] - x_dir[0] * y_dir[2], x_dir[0] * y_dir[1] - x_dir[1] * y_dir[0])
        links.append(Plane(origin=at, x_dir=x_dir, z_dir=z_dir).location * one)
    return Compound([s for ln in links for s in ln.solids()])


def data(lp, fixed_rides, moving_rides):
    """What the page needs to roll the loop: `lp` at the manifest's reference pose and what each end rides."""
    c = DC.CHAINS[lp["size"]]
    r = lambda v: [round(q, 3) for q in v]   # noqa: E731
    return {"fixed_mm": r(lp["fixed"]), "moving_mm": r(lp["moving"]), "along": list(lp["along"]), "across": list(lp["across"]), "r_mm": round(lp["r"], 3),
            "pitch_mm": c["pitch"], "flex_links": lp["flex"], "link_mm": [c["pitch"], c["h"], c["w"]],
            "fixed_rides": fixed_rides, "moving_rides": moving_rides,
            "law": "both legs straight, a half circle between them that rolls half as far as the moving end moves (cad/parts/_loops.py)"}


def track_room(ncols):
    """Boxes (x0, x1, y0, y1, z0, z1) the track loop stays inside from homing's farthest to the hard stop of an `ncols` wall:
    the loop on the starter's floor, and the moving run's lane out to the cart's arm."""
    h, w = C10["h"], C10["w"]
    lp = track(R.X_HOME)
    left = lp["fixed"][0] - legs(lp)[0] - lp["r"] - h / 2
    far = R.X_STOP + (ncols - R.NX_BINS) * B.W + TRACK_ARM_X + C10["pitch"]
    z = (FLOOR, FLOOR + w)
    return [(left, TRACK_FIX_X, TRACK_Y[0] - h / 2, TRACK_Y[1] + h / 2, *z), (TRACK_FIX_X - 1.0, far, TRACK_Y[1] - h / 2, TRACK_Y[1] + h / 2, *z)]


def check(eps=1e-3):
    """Raise on the first failure; the figures the finding quotes. The walls at 2, 3 and 4 columns are tests/test_loops.py's."""
    out = {}
    for name, size, r in (("track", "10x10", (TRACK_Y[1] - TRACK_Y[0]) / 2), ("mast", "7x7", (MAST_X[1] - MAST_X[0]) / 2)):
        assert r >= DC.CHAINS[size]["r"] - 1e-9 and r >= S.TUBE_RATED_BEND, f"the {name} loop is bent tighter than its chain or tube is rated"
        out[f"{name}_loop_radius_mm"] = r
    # it reaches: whole links of straight run left at every end of travel, at 2, 3 and 4 columns
    for n in (2, 3, 4):
        stop = R.X_STOP + (n - R.NX_BINS) * B.W
        lf, lm = legs(track(stop))
        assert min(lf, lm) >= 0.0, f"the track loop does not reach the hard stop at {n} columns"
        spare = math.pi * (track(stop)["r"] - C10["r"])          # what the bend gives up before it is as tight as the chain goes
        out[f"track_loop_run_left_at_the_stop_{n}_columns_mm"] = {"drawn bend": round(2 * min(lf, lm), 1), "bend at R18": round(2 * min(lf, lm) + spare, 1)}
    assert min(legs(track(R.X_HOME))) >= 0.0, "the track loop does not reach home"
    lo, hi = legs(mast(0.0, R.B_MIN)), legs(mast(0.0, R.B_MAX + R.ML_OVER))
    assert min(lo + hi) >= 0.0, "the mast loop does not reach the lift's travel"
    out["mast_loop_run_left_mm"] = {"lift lowest": round(min(lo), 1), "lift on its home switch": round(min(hi), 1)}
    out["length_mm"] = {"track": (TRACK_FLEX + 2) * C10["pitch"], "mast": (MAST_FLEX + 2) * C7["pitch"]}
    # drawn inside its room at both ends of its travel: the sweeps take the room
    for x in (R.X_HOME, R.X_WELL, R.X_LAST, R.X_STOP):
        room = [B.box(*bx) for bx in track_room(R.NX_BINS)]
        left = solid(track(x)) - (room[0] + room[1])
        assert B._vol(left) < eps, f"the track loop leaves its room with the mast at {x:g}"
    rooms = [R.solid(bx) for n, bx in R.CART.items() if n.startswith("mast umbilical")]
    room = rooms[0]
    for bx in rooms[1:]:
        room = room + bx
    for b in (R.B_MIN, R.b_travel(0), R.B_MAX, R.B_MAX + R.ML_OVER):
        assert B._vol(solid(mast(0.0, b)) - room) < eps, f"the mast loop leaves its room with the lift at {b:.1f}"
    return out
