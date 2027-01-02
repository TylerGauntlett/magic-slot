#!/usr/bin/env python3
"""How long must every wire that moves be, from the control board to the part at its end? (T-0071)

ADR-0027 puts the track motor on the cart, so every moving wire leaves the starter's base through ONE rolling loop (the
track loop), then for what rides the lift a second one beside the reach motor (the mast loop, drawn by T-0406) and, for
the cup switch only, a loop along the beam (the beam loop) and the way round the pick head to the switch. This script adds up each wire's run, segment by segment, and
prints the length to buy or cut, with the working. The two chains' ends, lengths and radii are read from cad's source
(T-0422); between them the cables go as `WAY` says and on the lift as `LIFT_WAY`, and `way_problems()` and `lift_way_problems()` fail
if cad puts something in that way. What they are tied to on both is cad's (T-0443). From the cable post on, the air tube is cad's own line
(`cad/parts/_head_tube.py`), counted to the stop inside the fitting, and the cup switch's pair lies beside it and goes on to the lugs (T-0587).

The wires that stand still have only their lengths and their channels here. Whether their way as the page draws it is clear of every part is held by
`simulation/blueprint/tubes.py`, for all of them (T-0610).

Frame: cad's wall frame (demo/components.json "frame": X along the wall from the first bin's left edge, tower X -120
to 0; Y from the front of the pocket block; Z up from the underside of the bottom bins, base Z -70 to 0).
`xm` is the mast's X; every cart-mounted point is given relative to it, so the answer does not depend on where the
cart is: inside a rolling loop the cable length is constant (that is what the loop is for).

Every input is [assumed] unless its comment says otherwise. The routing factor is swept (ladder rung 3) and the
length to buy is taken at the worst factor plus the end allowance.

    python3 lanes/elec/scripts/cable_runs.py        exit 1 if a wire channel is too narrow, as drawn or as ICD-02 states it

CI (`elec cables`) runs it and `check_icd02.py`, which fails when a length here and in ICD-02 differ (T-0283).

The cover loop's fixed wires (T-0178, ICD-02 section 6) are added by `cover_loop_runs()`: one harness per column,
the same in every bin base, plus the tower's and the cap's lid sensor and the board's lead W15. Their places in the joint
frame, the lintel and the rail's slot are cad's (`bin_shell.py`); `channels()` counts the wires in each channel from the
same polylines the lengths come from, and `channel_problems()` holds cad's width and ICD-02's to that count (T-0289).
"""
import ast
import csv
import functools
import json
import math
import re
import sys
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "simulation" / "twin"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import params as P  # noqa: E402  the twin's numbers: base height, shell, tower width (ADR-0015, ADR-0016)
import cover_sensor as CS  # noqa: E402  where the reeds are, and read_bin_shell(): cad's computed constants

BIN_SHELL = ROOT / "cad" / "parts" / "bin_shell.py"
RETRIEVER = ROOT / "cad" / "parts" / "retriever_envelope.py"
BEAM_ROOT = ROOT / "cad" / "parts" / "beam_root.py"
LOOPS = ROOT / "cad" / "parts" / "_loops.py"
DRAG_CHAIN = ROOT / "cad" / "bought" / "drag_chain.py"
POSITIONS = ROOT / "demo" / "cad_positions.json"      # cad's boxes, written by demo/cad_sync.py; `demo` in CI fails while it is stale
XHOME_PART = ROOT / "cad" / "parts" / "_xhome.py"
ICD = ROOT / "docs" / "interfaces" / "ICD-02-electrical.md"


def cad_value(name, path=BIN_SHELL):
    """A literal constant from a cad part's source, read without build123d (T-0243). ADR-0021: a part's position is
    stated once, in cad; this script reads it there instead of copying it."""
    for node in ast.parse(path.read_text()).body:
        for t in node.targets if isinstance(node, ast.Assign) else []:
            if isinstance(t, ast.Name) and t.id == name:
                return ast.literal_eval(node.value)
            if isinstance(t, ast.Tuple) and isinstance(node.value, ast.Tuple):        # A, B = 1.0, 2.0
                for one, value in zip(t.elts, node.value.elts):
                    if isinstance(one, ast.Name) and one.id == name:
                        return ast.literal_eval(value)
    raise KeyError(f"{name} is not a literal constant in {path}")


def cad_path(name, path, **known):
    """A list of points in a cad part's source whose coordinates are numbers or names of another file (`S.XH_Y`), given in `known`."""
    def number(node):
        return known[node.attr] if isinstance(node, ast.Attribute) else ast.literal_eval(node)
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            return [tuple(number(c) for c in point.elts) for point in node.value.elts]
    raise KeyError(f"{name} is not a list of points in {path}")


def cad_chain(size):
    """The numbers of one chain in drag_chain.py's CHAINS (its texts are not literals, so they are left out)."""
    for node in ast.parse(DRAG_CHAIN.read_text()).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "CHAINS" for t in node.targets):
            for k, v in zip(node.value.keys, node.value.values):
                if ast.literal_eval(k) == size:
                    return {ast.literal_eval(a): b.value for a, b in zip(v.keys, v.values)
                            if isinstance(b, ast.Constant) and isinstance(b.value, (int, float))}
    raise KeyError(f"no chain {size} in {DRAG_CHAIN}")


# --- fixed points -----------------------------------------------------------------------------------------------
BOARD = (356.0, 45.1, -50.0)         # T-0089 (lanes/mech/findings/T-0089.md): base 2 front, on 7 mm standoffs; was
                                     # (360, 41, -54), which entered the wire lane and stood 3 mm over the floor
# --- the two chains, as cad draws them (T-0406; cad/parts/_loops.py). dx is from the mast's X, `b` the lift's height ----
C10, C7 = cad_chain("10x10"), cad_chain("7x7")
TRACK_Z = -P.ENCLOSURE_BASE_MM + P.ENCLOSURE_SHELL_MM + C10["w"] / 2        # -58.3: the chain lies on the floor, pins upright
TRACK_FIXED = (cad_value("LOOP_FIX_X"), cad_value("LOOP_FIX_Y"), TRACK_Z)   # (416, 94.2): its mouth, facing the cap, under the board's deck
TRACK_MOVING = (cad_value("LOOP_MOUTH_X", RETRIEVER), cad_value("LOOP_LANE_Y", RETRIEVER), TRACK_Z)     # (61, 143.4): its mouth, facing the cap
TRACK_CHAIN = (cad_value("TRACK_FLEX", LOOPS) + 2) * C10["pitch"]           # 600; serves 2, 3 and 4 columns
TRACK_R = (TRACK_MOVING[1] - TRACK_FIXED[1]) / 2                            # 24.6
ML_X, ML_Y, ML_PITCH = (cad_value(n, RETRIEVER) for n in ("ML_X", "ML_Y", "ML_PITCH"))
MAST_FIXED = (ML_X[1], ML_Y, cad_value("ML_FOOT_Z", RETRIEVER) - ML_PITCH)      # (101, 209, 19.3): on its foot, mouth down, over the track motor
MAST_MOVING = (ML_X[0], ML_Y, cad_value("ML_LIFT_Z", RETRIEVER) - ML_PITCH)     # (71, 209, b - 31.7): on the reach motor mount's tongue, mouth down
MAST_CHAIN = (cad_value("ML_FLEX", RETRIEVER) + 2) * ML_PITCH                   # 217.1
MAST_R = (ML_X[1] - ML_X[0]) / 2                                                # 15

# --- the cables' way on the cart, from the track loop's mouth to the mast loop's (T-0422) [derived from CAD; tied down all the way since
# T-0443: arm's leg, beam and foot, the wall-end web's tab, the mast loop's foot]. `way_problems()` keeps a tube's half width all along it clear of what cad draws.
OVER_RAIL_Z = -5.5            # over the track rail (top -11) and under the bins' floor (0): beside the loop arm's beam
SLOT_X = 62.35                # down past the loop arm's beam (x 60), beside the track motor (x 64.7)
TIED_X = cad_value("LA_X1", RETRIEVER) + 3.6    # 60.6: behind it, against the narrower post and foot (x 57), a tie's 1.1 mm and more left to the motor
BEHIND_RAIL_Y = 178.75        # between the rail's back (y 175) and the track motor's front (y 182.47)
UNDER_LIFT_Z = -33.0          # the tube on top of twelve wires tied down on the track motor mount's arm (-42), under the reach motor at the lift's lowest
                              # (-21.2) [derived: twelve wires of 1.51 and a tube of 4, 70 % full, 6.6 wide, are 9.4 high]; was -28.5, tied to nothing
BEHIND_MOTOR_Y = 235.0        # behind the track motor (224.8) and the web's nuts (231.7), in front of the back covers (241)
TAB_X = cad_value("WT_X0", RETRIEVER) + 4.5     # 81: up against the back of the wall-end web's tab, between its two ties' ways; was 83.35
UP_X = TRACK_MOVING[0] + 10.0 # 71: the tube turns up on its 10 mm from the chain's mouth
WAY = [TRACK_MOVING, (UP_X, TRACK_MOVING[1], TRACK_Z), (UP_X, TRACK_MOVING[1], OVER_RAIL_Z), (UP_X, BEHIND_RAIL_Y, OVER_RAIL_Z),
       (SLOT_X, BEHIND_RAIL_Y, OVER_RAIL_Z), (SLOT_X, BEHIND_RAIL_Y, UNDER_LIFT_Z), (TIED_X, BEHIND_RAIL_Y, UNDER_LIFT_Z),
       (TIED_X, BEHIND_MOTOR_Y, UNDER_LIFT_Z), (TAB_X, BEHIND_MOTOR_Y, UNDER_LIFT_Z), (TAB_X, BEHIND_MOTOR_Y, 4.0), (MAST_FIXED[0], BEHIND_MOTOR_Y, 4.0),
       (MAST_FIXED[0], ML_Y, 4.0), MAST_FIXED]
TUBE_R = 2.0                  # S-011, 4 mm outside
TRACK_MOTOR = (85.85, 181.85, -8.0)   # ICD-01 sec. 6: axis X +85.85, body y 182.47 to 224.77, z -42 to -3; its connector on the
                                      # front face, 5 mm under the top [assumed: cad does not draw it]
LIFT_MOTOR = (-55.65, 194.0, -50.0)   # the lift motor's front face, over the rack's curb (-54) [assumed: cad does not draw the
                                      # connector]. Was (-33, 217.6, -49), in the 2 mm between the cart bridge and the motor (T-0422)
WALL_END = (91.3, 233.0, -8.4)        # the wall-end switch's lugs as drawn (T-0305): they face the tower at X +91.3, z -3.3 to
                                      # -13.5 (middle taken), y 233
TO_TRACK_MOTOR = WAY[:4] + [TRACK_MOTOR]
LIFT_LANE_Y = 180.3                   # along the rail's back, in front of the mounts, under the cart's rear wheels and stem
TO_LIFT_MOTOR = WAY[:6] + [(SLOT_X, LIFT_LANE_Y, -40.0), (LIFT_MOTOR[0], LIFT_LANE_Y, -40.0), LIFT_MOTOR]
TO_WALL_END = WAY[:9] + [(TAB_X, BEHIND_MOTOR_Y, WALL_END[2]), WALL_END]

# --- on the lift, z from b (the underside of the beam band): down out of the mast loop's mouth, round on the tube's 10 mm toward the cap and the
# front, up in front of the chain, back over the tab on the reach motor mount, over its plate and the belt to the post on the root block, and
# onto the beam's flat [derived from CAD]. Until T-0443 it went up behind the mount, y 229.5: that is where the top guide rail lies (y 219 to
# 239, from z 180) once the lift is high.
_CT_Y = cad_value("CT_Y", RETRIEVER)
IN_FRONT_Y = sum(_CT_Y) / 2           # 198.75: the tab's middle, between the bins' backs (194) and the chain (202.5)
RISER_X = ML_X[0] + 17.5              # 88.5: 20 mm from the mouth, and 2.5 mm off the mast loop's foot (x 93) with the tube's half
ON_TAB_Z = -4.0                       # on the mount's plate and tab (b - 7.5), tube and six wires, over its front screws' heads (b - 5)
CP_X, CP_Y = (cad_value(n, BEAM_ROOT) for n in ("CP_X", "CP_Y"))
POST = (sum(CP_X) / 2, sum(CP_Y) / 2, cad_value("CP_TOP", BEAM_ROOT) + 2.0)      # (24.75, 210.1, b + 11.5): on the post between the belt's strands
CORNER = (-18.2, sum(cad_value("CC_Y", BEAM_ROOT)) / 2, 0.6)                     # (-18.2, 205.5, b + 0.6): on the block's corner, tower side
BEHIND_FLAT_Y = 212.8                 # behind the beam's flat (211.1 when it is slid right back), over the left column (b + 8.5)
TO_POST = [MAST_MOVING, (ML_X[0], ML_Y, -42.0), (RISER_X, ML_Y, -42.0), (RISER_X, IN_FRONT_Y, -42.0), (RISER_X, IN_FRONT_Y, ON_TAB_Z),
           (45.0, IN_FRONT_Y, ON_TAB_Z), (45.0, IN_FRONT_Y, POST[2]), (45.0, *POST[1:]), POST]
LIFT_WAY = TO_POST + [(10.5, *POST[1:]), (10.5, 200.0, 12.9)]
TO_HOMES = TO_POST + [(16.0, POST[1], 10.0), (16.0, BEHIND_FLAT_Y, 10.0), (CORNER[0], BEHIND_FLAT_Y, 10.0), (CORNER[0], BEHIND_FLAT_Y, CORNER[2]), CORNER,
                      (CORNER[0], 195.6, 2.0)]
PAIR_R = 1.5                          # half of what the home switches' four wires are, two and two
REACH_MOTOR = (48.6, 226.0, -58.0)    # the NEMA 11's lower end, rear face [assumed: cad does not draw the connector]
TO_Y_HOME = TO_HOMES + [(-28.1, 195.6, 2.0), (-28.1, 176.0, 2.0)]     # along the foot of the lift switch's ear, under the key that turns its screws
TO_REACH_MOTOR = [MAST_MOVING, *((x, y, z) for x, y, z in ((ML_X[0], ML_Y, -42.0), (ML_X[0], 229.5, -42.0), (REACH_MOTOR[0], 229.5, -42.0),
                                                            (REACH_MOTOR[0], 229.5, REACH_MOTOR[2]))), REACH_MOTOR]    # behind the motor, over the track motor (T-0443)
Y_HOME = (-28.95, 171.6, 8.4)         # the reach's home switch, middle of its lugs' travel [derived from CAD: finding T-0417]
Z_HOME = (-20.8, 187.4, 5.0)          # the lift's home switch, under its case (x -23.7 to -17.9, y 181 to 193.8, from b + 7.1)
# --- from the cable post to the cup: the loop on the beam's flat, the clip and the free bow, all cad's own line (T-0558, T-0586, T-0587) --------------


@functools.lru_cache(maxsize=None)
def head():
    """cad/parts/_head_tube.py itself, so that its line is measured and not copied. Only its arithmetic is used, so build123d, which `elec cables` does
    not install, is stood in for, as in demo/tests/test_models.py. Whatever this loads is taken out of sys.modules again."""
    import numpy  # noqa: F401  before the patch: numpy must not be loaded twice
    parts = ROOT / "cad" / "parts"
    with mock.patch.dict(sys.modules, {"build123d": mock.MagicMock()}), mock.patch.object(sys, "path", [str(parts), str(parts.parent), *sys.path]):
        import _head_tube
    return _head_tube


def beside(points, off):
    """mm of a line that runs `off` to the left of `points` (seen from above) all the way: each turn to the left takes off x its angle away."""
    turned = 0.0
    way = [p for p, q in zip(points, [None, *points]) if q is None or math.dist(p, q) > 0.05]
    for a, b, c in zip(way, way[1:], way[2:]):
        u, v = (b[0] - a[0], b[1] - a[1]), (c[0] - b[0], c[1] - b[1])
        turned += math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1])
    return head().length(points) - off * turned


def head_tube():
    """[(segment, mm)] of the air tube from the post to the stop inside the pick head's fitting. The loop is as long at every reach (cad's check_flat())."""
    H = head()
    loop = H.loop(H.R.HEAD_Y[1])
    return [("post to beam loop", manhattan(POST, loop[-1])), ("beam loop", H.length(loop)), ("clip at the head", H.length(H.turn())),
            ("free bow", H.FREE_L), ("into the fitting", H.kq2.TUBE_IN)]


def head_pair(f):
    """[(segment, mm)] of the cup switch's two wires from the post to its lugs: taped to the tube's side that is outside in the loop, down through the guide's
    foot and round the head's rear as cad's `PAIR_WAY` leaves room, in at the cage's rim, to the farther of the lugs C and NC."""
    H = head()
    PH, d2f = H.PH, H.PH.d2f
    loop, line = H.loop(H.R.HEAD_Y[1]), H.pair_line()                       # line: from the guide's hole to where the tube's turn points at the tower
    last = H._arc(*PH.TG_C, PH.TG_R, 90.0, 180.0, PH.TG_Z)                   # the tube's turn from there on
    off = H.OD / 2 + PH.WIRE_D / 2                                          # the two wires stand one over the other beside it
    (_, wy, *_), (rim, along, side, up) = PH.WIRE_HOLE, PH.PAIR_WAY

    def mid(room, k):
        return (room[2 * k] + room[2 * k + 1]) / 2
    lugs = [(PH.SW_C[0] + s * d2f.LUG_PITCH, PH.SW_C[1] + d2f.HEIGHT / 2 + d2f.HOLE_Z + d2f.LUG[2], PH.SW_C[2]) for s in (-1, 1)]
    ways = [[line[0], (mid(up, 0), mid(up, 1), mid(side, 2)), (mid(side, 0), mid(along, 1), mid(along, 2)), (mid(rim, 0), mid(along, 1), mid(along, 2)),
             (mid(rim, 0), mid(along, 1), mid(rim, 2)), (mid(rim, 0), wy, mid(rim, 2)), lug] for lug in lugs]
    return [("post to beam loop", manhattan(POST, loop[-1])), ("beam loop", beside(loop, off)), ("clip at the head", beside(last, off) + H.length(line)),
            ("round the head to the lugs", max(drawn(w, f) for w in ways))]


def head_way():
    """mm of tube from the post to the fitting's mouth: what cad's check_flat() calls fitting_to_post_mm, and the few mm on the post before it."""
    return sum(mm for name, mm in head_tube() if name != "into the fitting")


def head_problems():
    """The way on the lift, which the page draws and `lift_way_problems()` checks, must end on cad's tube."""
    H = head()
    off = min(math.dist(LIFT_WAY[-1], p) for p in H.loop(H.R.HEAD_Y[1]))
    return [f"the way on the lift ends {off:.1f} mm beside the tube's middle on the flat as cad draws it"] if off > 1.0 else []


# --- the air tube (T-0240): from the tee on base 2's deck, whose way out is to the right, down through the deck's end into the track loop -----
TEE_Z = -42.0            # the tee's middle over the deck [assumed: T-0089 (lanes/mech/findings/T-0089.md)]
(_, _tee_x1), _tee_y = cad_value("STRAPS")[1]        # its seat, right end and front to back
TEE_OUT = (_tee_x1, sum(_tee_y) / 2, TEE_Z)          # (391, 105, -42)

ROUTE_FACTORS = (1.15, 1.3, 1.45)    # routed / straight-line (manhattan) for the free runs; loops are exact
END_ALLOWANCE = 100.0                # per wire: 50 mm at each end for the connector, a strain relief and a drip bend
CLAMP = 20.0                         # cable held straight at each end of a chain


def manhattan(a, b):
    return sum(abs(p - q) for p, q in zip(a, b))


def drawn(points, f):
    """mm of a way on the cart that `way_problems()` holds to cad's drawing: its corners are given and counted square, which already
    takes about a tenth more than a cable that rounds them, so it takes a third of the free runs' spread (T-0422) [assumed]."""
    return _path(points, 1.0 + (f - 1.0) / 3.0)


def then(points, f):
    """A way on the cart whose last leg, to a connector or a switch's lugs, is not drawn."""
    return drawn(points[:-1], f) + _path(points[-2:], f)


def runs(f):
    """Length of each wire for routing factor f, as a list of (name, [(segment, mm), ...])."""
    feed = _path([BOARD, (TRACK_FIXED[0] + 10.0, *TRACK_FIXED[1:]), TRACK_FIXED], f)     # 10 mm past the mouth, where the tube turns
    track, mast = TRACK_CHAIN + 2 * CLAMP, MAST_CHAIN + 2 * CLAMP
    base = [("board to track loop", feed), ("track loop", track)]
    up = base + [("arm to mast loop", drawn(WAY, f)), ("mast loop", mast)]
    root = ("mast loop to post", drawn(TO_POST, f))
    return [
        ("track motor X", base + [("arm to motor", then(TO_TRACK_MOTOR, f))]),
        ("lift motor Z", base + [("arm to motor", then(TO_LIFT_MOTOR, f))]),
        ("wall-end switch", base + [("arm to switch", then(TO_WALL_END, f))]),
        ("reach motor Y", up + [("mast loop to motor", then(TO_REACH_MOTOR, f))]),
        ("Y home switch", up + [("mast loop to switch", then(TO_Y_HOME + [Y_HOME], f))]),
        ("Z home switch", up + [("mast loop to switch", then(TO_HOMES + [Z_HOME], f))]),
        ("cup switch", up + [root] + head_pair(f)),
    ]


def tube_segments(f):
    """[(segment, mm)] of the one piece of air tube that moves, from the stop inside the tee to the stop inside the cup's fitting. It goes through the same
    two chains as the cup switch's pair, which are as long at 2, 3 and 4 columns, so one length serves every wall."""
    turn = TRACK_FIXED[0] + 10.0                     # 10 mm past the mouth, where the tube turns
    feed = _path([TEE_OUT, (turn, *TEE_OUT[1:]), (turn, *TRACK_FIXED[1:]), TRACK_FIXED], f)
    same = [(name, mm) for name, mm in dict(runs(f))["cup switch"] if name in ("track loop", "arm to mast loop", "mast loop", "mast loop to post")]
    return [("into the tee", head().kq2.TUBE_IN), ("tee to track loop", feed)] + same + head_tube()


def tube_run(f):
    return sum(mm for _, mm in tube_segments(f))


def tube_cut():
    """(mm at factor 1.3, mm to cut)."""
    return tube_run(1.3), to_cut(max(tube_run(f) for f in ROUTE_FACTORS))


def cart_boxes():
    """{name: box}, x from the mast: what cad draws on the cart, the track rail, and the lift's parts at its lowest."""
    cad = json.loads(POSITIONS.read_text())
    mast_x, b_ref = cad["reference_pose"]["envelope"]["x"], cad["reference_pose"]["envelope"]["b"]
    env = cad["envelopes"]
    b_low = env["mast umbilical"]["box"][2] + ML_PITCH - cad_value("ML_LIFT_Z", RETRIEVER)      # 41.8: that room starts at the moving end's lowest
    out = {"track rail": [-1e3, *cad["instances"]["track_rail"]["box"][1:3], 1e3, *cad["instances"]["track_rail"]["box"][4:]]}
    for name, e in env.items():
        if name.startswith("mast umbilical") or e["rides"] not in ("track", "lift"):            # the chain is where the way ends
            continue
        x0, y0, z0, x1, y1, z1 = e["box"]
        dz = b_low - b_ref if e["rides"] == "lift" else 0.0
        out[name] = [x0 - mast_x, y0, z0 + dz, x1 - mast_x, y1, z1 + dz]
    return out


def way_problems(ways=None, boxes=None, half=TUBE_R):
    """One line per leg of the cables' ways on the cart that comes within `half` of something cad draws, or of the bins' floor."""
    ways = ways or {"arm to mast loop": WAY, "arm to track motor": TO_TRACK_MOTOR[:-1], "arm to lift motor": TO_LIFT_MOTOR[:-1],
                    "arm to wall-end switch": TO_WALL_END[:-1]}      # a connector's or lug's own last leg meets its part
    out = []
    for way, pts in ways.items():
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            leg = [min(p, q) - half for p, q in zip(a, b)] + [max(p, q) + half for p, q in zip(a, b)]
            if leg[5] > 0.0 and min(a[1], b[1]) < 194.0:             # the bins stand over y 0 to 194
                out.append(f"{way}, leg {i + 1}: {leg[5]:.1f} mm into the bins' floor")
            for name, bx in (boxes or cart_boxes()).items():
                if all(leg[k] < bx[k + 3] - 1e-6 and leg[k + 3] > bx[k] + 1e-6 for k in range(3)):
                    out.append(f"{way}, leg {i + 1}: runs through cad's {name}")
    return out


def lift_way_problems(ways=None, half=TUBE_R, step=2.0):
    """One line per leg of the ways on the lift that, at some height of the lift, comes within `half` of the bins, of the top guide rail, of
    what cad draws on the cart, of the mast chain, or of the lift's own parts below the beam band. In the band the drive and the switches
    stand too close for boxes: `beam_root.cable_check()` has their solids. Heights every `step` mm, from the lowest to the home switch."""
    cad = json.loads(POSITIONS.read_text())
    mast_x, b_ref, env = cad["reference_pose"]["envelope"]["x"], cad["reference_pose"]["envelope"]["b"], cad["envelopes"]
    low = env["mast umbilical"]["box"][2] + ML_PITCH - cad_value("ML_LIFT_Z", RETRIEVER)
    top = 183.1 + cad_value("ML_OVER", RETRIEVER)                                           # B_MAX, and what the home switch takes over it
    own, cart = {}, {}
    for name, e in env.items():
        x0, y0, z0, x1, y1, z1 = e["box"]
        if e["rides"] == "lift" and z1 - b_ref <= 0.0:
            top_z = min(z1 - b_ref, cad_value("ROOT_TOP", BEAM_ROOT)) if name.startswith("beam root block") else z1 - b_ref     # its envelope ends 1 mm over it
            own[name] = [x0 - mast_x, y0, z0 - b_ref, x1 - mast_x, y1, top_z]
        elif e["rides"] == "track" and not name.startswith("mast umbilical"):
            cart[name] = [x0 - mast_x, y0, z0, x1 - mast_x, y1, z1]
    tr = cad["instances"]["top_guide_rail"]["box"]
    cart["top guide rail"] = [-1e3, tr[1], tr[2], 1e3, tr[4], tr[5]]
    chain = [ML_X[0] - 5.0, ML_Y - 6.5, MAST_MOVING[2] + half, ML_X[1] + 5.0, ML_Y + 6.5, 1e3]     # both legs and the bend between them
    out = []
    for way, pts in (ways or {"mast loop to beam root": LIFT_WAY, "mast loop to post": TO_POST,
                                "mast loop to reach motor": TO_REACH_MOTOR[:-1]}).items():
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            leg = [min(p, q) - half for p, q in zip(a, b)] + [max(p, q) + half for p, q in zip(a, b)]
            hit = lambda bx, dz=0.0: all(leg[k] + (dz if k == 2 else 0.0) < bx[k + 3] - 1e-6 and leg[k + 3] + (dz if k == 2 else 0.0) > bx[k] + 1e-6 for k in range(3))  # noqa: E731,B023
            names = [n for n, bx in own.items() if hit(bx)] + (["mast chain"] if hit(chain) else [])
            n = int((top - low) / step)
            for k in range(n + 2):
                names += [c for c, bx in cart.items() if c not in names and hit(bx, min(low + k * step, top))]
            if leg[1] < 194.0 and leg[2] < 0.0:
                names.append("bins")
            if leg[5] > 15.0:
                names.append("room over the beam band")
            out += [f"{way}, leg {i + 1}: runs through cad's {n}" for n in names]
    return out


def home_wire_problems():
    """`lift_way_problems()` for the home switches' four wires past the post, which are thinner than the tube."""
    return lift_way_problems({"post to home switches": TO_Y_HOME[len(TO_POST) - 1:]}, PAIR_R)


# --- the cover loop (T-0178): fixed wires, nothing moves ----------------------------------------------------------
# Wall frame, column origin x0 = c * 216. Contact halves sit at (y 68.5, z 24 above the base's underside) on each joint
# face (cad/parts/bin_shell.py CONTACT_YZ); the wires leave them from behind, 7 mm in (CONTACT_DEPTH).
_B = CS.read_bin_shell(("W", "Y_BACK", "RAIL_BACK", "RAIL_ZC", "SHELL", "WIRE_D", "WIRE_CLEAR", "CH_DEEP", "CH_W", "RH_ENDS", "BASE_CH_X",
                        "PLUG_POCKET", "PLUG_SOLE"))
COL_W = _B["W"]
WIRE_D, WIRE_CLEAR, CH_DEEP = _B["WIRE_D"], _B["WIRE_CLEAR"], _B["CH_DEEP"]   # 1.2, 0.6, 1.5
_CY, _CZ = cad_value("CONTACT_YZ")    # y, z of a contact half's centre above the base's underside (bin_shell.py)
CONTACT = (_CY, _CZ - P.ENCLOSURE_BASE_MM)   # bin frame; was a copy, (68.5, -46), until cad moved it to y 67 (T-0243)
CONTACT_IN = 7.0                     # wires leave the half this far inside the face
POST_X = COL_W                       # x0 + 216, the seam: the joint frame's channels as drawn (frame_channels(), T-0270);
                                     # was x0 + 210, where the strut's would cut the root of the frame's hook tab
REAR_Y = _B["Y_BACK"] + CH_DEEP / 2  # 241.75: the channel in the post's FRONT face (and the base's rear wall below it);
                                     # was 245.5, behind the back cover, a line of sight into the machine
STRUT_Z = CS.TOP + CH_DEEP / 2       # 200.75: along the strut's underside, front to back
LINTEL_Z = CS.TOP - CH_DEEP / 2      # 199.25: along the top of the top bin's lintel, reed to seam
SLOT_Y = _B["RAIL_BACK"] - CH_DEEP / 2   # 238.25: in the mouth of the rail's rear slot, in front of the keeper (T-0308)
FLOOR_X = _B["BASE_CH_X"]            # x0 + 210: the groove in the base's floor and the channel up its rear wall, as drawn (T-0309); on
                                     # the seam it would lie between two bases' side walls
FLOOR_Z = _B["SHELL"] - CH_DEEP / 2 - P.ENCLOSURE_BASE_MM   # -67.75: in the top of the floor, 1.5 of its 3 mm left under it
LID_REED = (CS.LID_REED_X, CS.LID_REED_Y, CS.TOP - CS.REED_TOP_BELOW - CS.REED_D / 2)    # (176, 8, 198.3)
BACK_REED = (CS.BACK_REED_X, _B["RAIL_BACK"] - CS.BACK_REED_DEPTH, _B["RAIL_ZC"])        # (108, 235.6, 190)
END_REED_IN, END_REED_Y = CS.END_REED_IN, CS.END_REED_Y   # end lids: corner boss, from the outer wall's outer face
END_CH_IN = _B["SHELL"] - CH_DEEP / 2    # 2.25: the groove in the end wall's inner face, from its outer face (T-0270)
TOWER_X, CAP_W = CS.TOWER, CS.CAP    # -120, 82: the tower's outer face; the cap's width (ADR-0027 Amendment 1)
SPLICE_LID = 60.0                    # a lid reed's own 300 mm leads are cut to this and soldered to the run [assumed]
SPLICE_BACK = 40.0                   # a back reed's: at 60 the joint lies on the rail's keeper (T-0308) [derived from CAD]
# The plug at each post's foot (T-0362): one Molex 2181130204 cable, cut in two.
PLUG_CABLE = 425.0                   # mm, socket to plug, 28 AWG [verified: DigiKey and Molex, 2026-12-23]
POST_TAIL = 100.0                    # the socket half, on the post's wires
BASE_TAIL = PLUG_CABLE - POST_TAIL   # 325: the plug half, on the base's: long enough to put its joints at the contact, off the wall
PLUG_FREE = 60.0                     # each half reaches this far past its place, to be joined in the fingers [assumed]
PLUG_Z = 20.0                        # its middle, upright in the pocket in the post's foot [assumed]
PLUG_ROOM = _B["PLUG_POCKET"]        # (8, 4, 55), as drawn (T-0309): x0 + 206 to 214, y 241 to 245, over the foot's 3 mm sole [assumed size]
PLUG_TOP = _B["PLUG_SOLE"] + PLUG_ROOM[2]   # 58: the pocket's top, where the post's channel begins
BASE_SPARE = 50.0                    # BL, BR and Return over their way as drawn: a stripped joint at each end and a hand's pull (T-0400) [assumed]
JOINT_STRIP = 5.0                    # of it, what each soldered end takes [assumed]
BRIDGE = 25.0                        # the insulated wire from pin 1 to pin 6 behind each contact half (T-0385) [assumed]
STRUT_SLACK = 30.0                   # both wires in the strut: it is laid 27 mm aside when a column is added (T-0332) [assumed]


def _path(points, f):
    return sum(manhattan(a, b) for a, b in zip(points, points[1:])) * f


# BL and Return in the two bases that hold the electronics (T-0581): straight across the floor stand the regulator, the pump and the board's
# tray, so the wires are taped along the deck wall's front face, close under its top edge, and round the front of its three posts (guide 2.11).
_WALL_Y = cad_value("DECK_WALL_Y")[0] - WIRE_D / 2                           # 82.4: a wire's middle, against the wall
_WALL_Z = cad_value("DECK_TOP") - cad_value("DECK_T") - WIRE_D - P.ENCLOSURE_BASE_MM    # -50.2: the middle of two wires, one over the other
_POSTS, _POST_Y0 = cad_value("DECK_POSTS"), cad_value("DECK_POST_Y0")
_BY_THE_WALL = {"pi": cad_value("REG_BODY"), "board": cad_value("TRAY_RECT")}    # what stands within a post's depth of the wall: the way back
                                     # to it is as steep as the room beside the post makes it. The pump (to y 72) stands clear of both slants


def deck_wall_way(which):
    """[(x, y, z)] of a wire's middle along the deck wall of base `which` ("pi" or "board"), left to right: before each post it comes forward,
    behind it it goes back, over a length no longer than the post is deep and than the room to what stands beside it."""
    front, (left, right) = _POST_Y0[which] - WIRE_D / 2, _BY_THE_WALL[which][:2]
    deep, posts, out = _WALL_Y - front, sorted(p[:2] for p in _POSTS[which]), []
    for i, (xa, xb) in enumerate(posts):
        xa, xb = xa - WIRE_D / 2, xb + WIRE_D / 2
        before = max(0.0, min(deep, xa - right)) if left < xa else deep       # 0: straight back, beside the post
        after = max(0.0, min(deep, left - xb)) if right > xb else deep
        out += [] if i == 0 else [(xa - before, _WALL_Y, _WALL_Z)]           # the first and the last post stand beside the contacts
        out += [(xa, front, _WALL_Z), (xb, front, _WALL_Z)]
        out += [] if i == len(posts) - 1 else [(xb + after, _WALL_Y, _WALL_Z)]
    assert all(b[0] >= a[0] for a, b in zip(out, out[1:])), out
    return out


def slants(points):
    """mm a wire saves on `_path()`'s square corners where it runs slantwise across the floor plan."""
    return sum(manhattan(a, b) - math.dist(a, b) for a, b in zip(points, points[1:]))


def cover_loop_paths(ncols=3, board_col=1, pi_col=0):
    """Every cover-loop wire as (name, polyline, mm to add): one row per wire, each going its own way once. What is added
    is negative for the reed leads at its ends, positive for the slack it carries. Lengths and channel counts both come
    from these. The Pi's base is column `pi_col`, the board's `board_col`; None: a wall without it."""
    out = []
    for c in range(ncols):
        which = "pi" if c == pi_col else "board" if c == board_col else None
        wall = deck_wall_way(which) if which else []
        x0 = c * COL_W
        cl = (x0 + CONTACT_IN, *CONTACT)
        cr = (x0 + COL_W - CONTACT_IN, *CONTACT)
        foot = [(x0 + FLOOR_X, *CONTACT), (x0 + FLOOR_X, CONTACT[0], FLOOR_Z), (x0 + FLOOR_X, REAR_Y, FLOOR_Z),
                (x0 + FLOOR_X, REAR_Y, PLUG_Z)]                                     # contact zone to the plug in the post's foot
        post = [foot[-1], (x0 + FLOOR_X, REAR_Y, PLUG_TOP), (x0 + POST_X, REAR_Y, PLUG_TOP)]   # out of the pocket's top
        top = (x0 + POST_X, REAR_Y, STRUT_Z)
        lid = (x0 + LID_REED[0], *LID_REED[1:])
        back = (x0 + BACK_REED[0], *BACK_REED[1:])
        to_lid = [(x0 + POST_X, LID_REED[1], STRUT_Z), (x0 + POST_X, LID_REED[1], LINTEL_Z),
                  (lid[0], LID_REED[1], LINTEL_Z), lid]                             # strut, down to the lintel, along it
        to_back = [(x0 + POST_X, REAR_Y, BACK_REED[2]), (x0 + POST_X, SLOT_Y, BACK_REED[2]),
                   (back[0], SLOT_Y, BACK_REED[2]), back]                           # out of the post at the rail's height
        out.append((f"col{c} base: left contact to plug", [cl] + wall + [cr] + foot, PLUG_FREE - BASE_TAIL - slants(wall)))
        out.append((f"col{c} post: plug to lid reed", post + [top] + to_lid, PLUG_FREE - POST_TAIL + STRUT_SLACK - SPLICE_LID))
        out.append((f"col{c} link: lid reed to back reed", to_lid[::-1] + [top] + to_back,
                    STRUT_SLACK - SPLICE_LID - SPLICE_BACK))
        # From the rail's height straight down: until T-0289 this wire was taken up to the strut and back (two passes more)
        out.append((f"col{c} post: back reed to plug", to_back[::-1] + post[::-1], PLUG_FREE - POST_TAIL - SPLICE_BACK))
        out.append((f"col{c} base: plug to right contact", foot[::-1] + [cr], PLUG_FREE - BASE_TAIL))
        if c == board_col:                       # the return leg is broken here into the board's lead W15
            out.append((f"col{c} W15 return in: right contact to board", [cr, BOARD], 0.0))
            out.append((f"col{c} W15 return out: board to left contact", [BOARD, cl], 0.0))
        else:
            out.append((f"col{c} return: right contact to left contact", [cr] + wall[::-1] + [cl], -slants(wall)))
    for name, outer, sgn, face in (("tower", TOWER_X, 1, 0.0), ("cap", ncols * COL_W + CAP_W, -1, ncols * COL_W)):
        con = (face - sgn * CONTACT_IN, *CONTACT)
        reed = (outer + sgn * END_REED_IN, END_REED_Y, LID_REED[2])
        x = outer + sgn * END_CH_IN
        corner = [(x, *CONTACT), (x, END_REED_Y, CONTACT[1]), (x, END_REED_Y, LID_REED[2])]
        for leg in ("out", "return"):            # no plug: an open groove all the way, and the reed goes in from above, last (T-0362)
            out.append((f"{name} lid reed {leg}", [con] + corner + [reed], -SPLICE_LID))
    return out


def loop_wires(ncols=3, board_col=1):
    """[(end, end, which plug it passes or None)]: the loop as a circuit, joint by joint (T-0362). A joint's mated contacts are
    one node a leg ("j0 out", "j0 ret"); a reed is its own edge. The board's input is "PA0", pulled up; its other wire is "GND"."""
    out = [("j0 out", "tower reed a", None), ("j0 ret", "tower reed b", None), ("tower reed a", "tower reed b", None)]
    for c in range(ncols):
        lid, back, plug = f"col{c} lid reed", f"col{c} back reed", f"col{c} plug"
        out += [(f"j{c} out", lid + " a", plug), (lid + " a", lid + " b", None), (lid + " b", back + " a", None),
                (back + " a", back + " b", None), (back + " b", f"j{c + 1} out", plug)]
        out += [(f"j{c + 1} ret", "PA0", None), ("GND", f"j{c} ret", None)] if c == board_col else [(f"j{c + 1} ret", f"j{c} ret", None)]
    return out + [(f"j{ncols} out", "cap reed a", None), ("cap reed a", "cap reed b", None), ("cap reed b", f"j{ncols} ret", None)]


def ncols_plugs(ncols):
    """Plugs in a wall: one at each bin column's post."""
    return len({p for _, _, p in loop_wires(ncols) if p})


def input_low(wires):
    """True when the input is pulled to ground (every cover on): PA0 reaches GND through these wires."""
    seen, grew = {"PA0"}, True
    while grew:
        more = {q for a, b, _ in wires for p, q in ((a, b), (b, a)) if p in seen} - seen
        seen, grew = seen | more, bool(more)
    return "GND" in seen


def plug_problems():
    """One line per plug that can be left apart, or half in on either pin, with the input still low; at 2, 3 and 4 columns."""
    out = []
    for n in (2, 3, 4):
        wires = loop_wires(n)
        if not input_low(wires):
            out.append(f"{n} columns: the loop reads open with everything joined")
        if ncols_plugs(n) != n:
            out.append(f"{n} columns: {ncols_plugs(n)} plugs, one a column expected")
        for plug in sorted({p for _, _, p in wires if p}):
            pins = [w for w in wires if w[2] == plug]
            assert len(pins) == 2, plug
            for gone in ([pins[0]], [pins[1]], pins):
                if input_low([w for w in wires if w not in gone]):
                    out.append(f"{n} columns: {plug} apart ({len(gone)} of 2 pins) still reads closed")
    return out


def cover_loop_runs(f, ncols=3, board_col=1, pi_col=0):
    """Every cover-loop wire, as (name, mm), for routing factor f. Single wires; a pair is two rows."""
    return [(n, _path(pts, f) + add) for n, pts, add in cover_loop_paths(ncols, board_col, pi_col)]


# --- the loop's channels (ICD-02 section 6, T-0272; counted from the polylines above since T-0289) -------------------
# name in ICD-02: (axis the channel runs along, the two other coordinates in column 0's wall frame, its name in cad's CH_W)
CHANNELS = {
    "Lintel": ("x", (LID_REED[1], LINTEL_Z), "lintel"),
    "Strut": ("y", (POST_X, STRUT_Z), "strut"),
    "Post": ("z", (POST_X, REAR_Y), "post"),
    "Rail's rear slot": ("x", (SLOT_Y, BACK_REED[2]), None),        # cad: back_reed_wire_room(), 2 wires wide
    "Base's rear wall": ("z", (FLOOR_X, REAR_Y), "base"),
    "Base's floor groove": ("y", (FLOOR_X, FLOOR_Z), "base"),
    "End corner": ("z", (TOWER_X + END_CH_IN, END_REED_Y), "end"),
}


def width_for(wires):
    """mm: the wires lying side by side, plus the clearance."""
    return wires * WIRE_D + WIRE_CLEAR


def passes(paths, axis, at):
    """The most wire passes any one cross-section of a channel sees: a wire that goes up and comes back counts twice."""
    i = "xyz".index(axis)
    legs = [tuple(sorted((a[i], b[i]))) for _, pts, _ in paths for a, b in zip(pts, pts[1:])
            if abs(a[i] - b[i]) > 1e-6
            and all(abs(q - v) < 1e-6 for p in (a, b) for q, v in zip([c for j, c in enumerate(p) if j != i], at))]
    cuts = sorted({v for leg in legs for v in leg})
    return max((sum(lo < (u + v) / 2 < hi for lo, hi in legs) for u, v in zip(cuts, cuts[1:])), default=0)


def channels():
    """{name: (wires, mm wide they need, mm wide cad draws it or None)}, for one bin column and the tower's corner."""
    paths = cover_loop_paths(1, board_col=None)      # with the Pi base's way along the deck wall
    out = {}
    for name, (axis, at, key) in CHANNELS.items():
        n = passes(paths, axis, at)
        out[name] = (n, width_for(n), _B["CH_W"][key] if key else None)
    return out


def stated_channels(text):
    """{name: (wires, mm wide, mm deep)} as ICD-02 section 6's channel table states them."""
    rows = re.findall(r"^\| \*\*([^|*]+)\*\* \| (\d+) \| ([\d.]+) × ([\d.]+) mm \|", text, re.M)
    return {n: (int(w), float(wide), float(deep)) for n, w, wide, deep in rows}


def channel_problems(text, need=None):
    """One line per channel that is too small for its wires, as cad draws it or as ICD-02 (`text`) states it."""
    need, said, out = need or channels(), stated_channels(text), []
    for name, (n, wide, drawn) in need.items():
        if n == 0:
            out.append(f"{name}: no wire runs in it; cable_runs.py's CHANNELS and its polylines have come apart")
        if drawn is not None and drawn < wide - 1e-6:
            out.append(f"{name}: {n} wires need {wide:.1f} mm, cad draws {drawn:.1f}")
        if name not in said:
            out.append(f"{name}: ICD-02 section 6 has no row for it")
            continue
        wires, w, d = said[name]
        if wires != n:
            out.append(f"{name}: ICD-02 says {wires} wires, the route has {n}")
        if w < wide - 1e-6:
            out.append(f"{name}: {n} wires need {wide:.1f} mm, ICD-02 says {w} mm")
        if drawn is not None and abs(w - drawn) > 0.05:
            out.append(f"{name}: ICD-02 says {w} mm wide, cad draws {drawn:.1f}")
        if d < WIRE_D or abs(d - CH_DEEP) > 1e-6:
            out.append(f"{name}: ICD-02 says {d} mm deep, cad's CH_DEEP is {CH_DEEP}, a wire {WIRE_D}")
    out += [f"{name}: a row in ICD-02 that cable_runs.py does not know" for name in said if name not in need]
    return out


def splice_places():
    """[(reed, where the middle of its solder joint falls)]: x from the column's left edge, y from the front."""
    end = LID_REED[0] + CS.REED_L / 2
    over = SPLICE_LID - (POST_X - end)              # what is left of a lid reed's lead once it is at the seam
    return [("lid reed", f"in the strut's channel, y {LID_REED[1] + over:.0f}"),
            ("back reed", f"in the rail's rear slot, x0 + {BACK_REED[0] + CS.REED_L / 2 + SPLICE_BACK:.0f} "
                          f"(clip ends at {BACK_REED[0] + _B['RH_ENDS'][1]:.0f}, the keeper starts at 174)")]


# --- fixed runs on the base floor (T-0089, as T-0183 drew them; T-0243): the 24 V pair and the X home pair --------
# Every place below is read from cad/parts/bin_shell.py (section "what stands in the bases"), never retyped. A base
# piece's frame is the bin frame with z + BASE_H and, for the tower base, x + TOWER.
FLOOR_TOP = -P.ENCLOSURE_BASE_MM + P.ENCLOSURE_SHELL_MM          # -67: the inside floor of every base
LANE_Y, LANE_Z = 3.0, FLOOR_TOP + 1.5  # the floor wire lane along the front wall, y 0 to 6, a pair lying on the floor:
                                     # in front of the regulator (y 7 up), the pump's collars (y 6.5 up) and the board's
                                     # tray (y 8 up) as drawn [derived from bin_shell.py REG_BODY, PUMP_FEET, TRAY_RECT]
_N0, _N1, _NH = cad_value("WIRE_NOTCH")                 # 10 x 6 mm notch at floor level through each facing side wall
NOTCH_Y = (_N0 + _N1) / 2                               # 35: y 30 to 40, not on the lane (T-0089 put them at y 0 to 6)
JOG = cad_value("FIT_RESERVE")                          # 12: wires leave the lane this far from a joint wall, clear of
                                                        # the regulator (x 47), the comb (to x 190), the pump (x 243)
JOINT_X = (0.0, COL_W)                                  # the notched walls the two pairs cross: tower | base 1 | base 2
_jx0, _jx1, _jy0, _jy1, _jz0, _jz1 = cad_value("JACK_BODY")   # tower-base frame
JACK = (_jx0 - P.ENCLOSURE_TOWER_MM + (_jx1 - _jx0) / 2, (_jy0 + _jy1) / 2,
        _jz0 - P.ENCLOSURE_BASE_MM + (_jz1 - _jz0) / 2)      # (-98, 30, -45): the jack's body centre
JACK_TERM = (_jx1 - P.ENCLOSURE_TOWER_MM, JACK[1], JACK[2])  # its screw terminals at the body's inner end, x -79
_fx0, _fx1, _fy0, _fy1 = cad_value("FUSE")[:4]
FUSE_IN = (_fx0 - P.ENCLOSURE_TOWER_MM, (_fy0 + _fy1) / 2, LANE_Z)   # the fuse holder in its cradle, x -65 to -25
FUSE_OUT = (_fx1 - P.ENCLOSURE_TOWER_MM, FUSE_IN[1], LANE_Z)
_gx0, _gx1, _gd, _gy = cad_value("XHOME")               # tower-base frame: the groove in the floor and its far end
X_CHANNEL_X = (_gx0 + _gx1) / 2 - P.ENCLOSURE_TOWER_MM  # -115.5, along the outer wall
X_CHANNEL_Z = FLOOR_TOP - _gd / 2                       # -68: in the floor, 1 mm of floor under it (was -65.5, a rib)
X_CHANNEL_END = _gy                                     # 185.5: across to the switch at y 184 to 187
X_HOME_WAY = cad_path("WIRE_PATH", XHOME_PART, XH_Y=X_CHANNEL_END)[::-1]    # the X home switch's lugs, (-79, 181.1, 0.25), round
                                     # the back of the stem's head and down between its legs to the groove, as cad draws it (T-0379; read since T-0240)
X_HOME = X_HOME_WAY[0]               # was (-77.5, 186, -20), T-0110's place, straight down


def _through_notches(x_from, x_to):
    """The lane-to-notch jogs a floor pair makes from x_from to x_to: up to y 35 at each joint wall and back."""
    pts = []
    for xw in JOINT_X:
        if x_from < xw < x_to:
            pts += [(xw - JOG, LANE_Y, LANE_Z), (xw - JOG, NOTCH_Y, LANE_Z),
                    (xw + JOG, NOTCH_Y, LANE_Z), (xw + JOG, LANE_Y, LANE_Z)]
    return pts


def fixed_runs(f):
    """(name, mm) for the fixed board-to-part wires on the base floor, at routing factor f."""
    up = (BOARD[0], LANE_Y, LANE_Z)
    # From the lugs to the groove's front end cad draws the way, and the pair is pressed into the groove: `drawn()`, as on the cart. Only the
    # rest, loose along the lane and through the notches, takes the whole factor (T-0240).
    groove = [(X_CHANNEL_X, X_CHANNEL_END, X_CHANNEL_Z), (X_CHANNEL_X, LANE_Y, X_CHANNEL_Z)]
    x_home = (drawn(X_HOME_WAY + [(X_HOME_WAY[-1][0], X_CHANNEL_END, X_CHANNEL_Z)] + groove, f)
              + _path([groove[-1], (X_CHANNEL_X, LANE_Y, LANE_Z)] + _through_notches(X_CHANNEL_X, BOARD[0]) + [up, BOARD], f))
    jack = ([JACK, JACK_TERM, FUSE_IN, FUSE_OUT, (-JOG, FUSE_IN[1], LANE_Z), (-JOG, NOTCH_Y, LANE_Z),
             (JOG, NOTCH_Y, LANE_Z), (JOG, LANE_Y, LANE_Z)]
            + _through_notches(JOG + 1, BOARD[0]) + [up, BOARD])
    return [("X home pair (W10)", x_home), ("24 V pair (W01)", _path(jack, f))]


def to_cut(worst_mm):
    """Length to buy or cut: the worst routing factor's length plus the end allowance, up to the next 50 mm."""
    return math.ceil((worst_mm + END_ALLOWANCE) / 50.0) * 50


def cut_lengths():
    """{wire: (mm at factor 1.3, mm to buy or cut)} for the moving wires and the two fixed floor runs, by the names main()
    prints. `check_icd02.py` compares these with ICD-02 (T-0283)."""
    each = {f: [(n, sum(mm for _, mm in segs)) for n, segs in runs(f)] + fixed_runs(f) for f in ROUTE_FACTORS}
    return {n: (at13, to_cut(max(each[f][i][1] for f in ROUTE_FACTORS))) for i, (n, at13) in enumerate(each[1.3])}


# --- the lights' 24 V pair, W08 (T-0602), and what the 18 AWG on the order has to cover -------------------------------
# The blueprint draws the way (`w-lights-in`, T-0560): FAN1, the side-wall port, down to the floor wire lane, round to the regulator's left end.
# It is read there when asked for, not at import: cad's tests import this script and do not start on demo/components.json.
COMPONENTS = ROOT / "demo" / "components.json"
BOM = ROOT / "release" / "bom" / "bom.csv"
SKR = ROOT / "cad" / "bought" / "skr_mini_e3.py"
PIGTAIL = 150.0 - 11.0               # the FAN1 pigtail (S-055), 22 mm bare folded in half to 11 (ADR-0019 decision 3)
W09_CUT = 150.0                      # the regulator's output to the comb (ICD-02 section 8, T-0478)
FUSE_PIECE = 100.0                   # red only: if the fuse holder's own lead is too short (ICD-02 section 8, "Fuse holder") [assumed]
ROLL = {"red": "S-066", "black": "S-067"}


def _drawn_entry(kind, name):
    return next(e for e in json.loads(COMPONENTS.read_text())[kind] if e["id"] == name)


def lights_way():
    """[(x, y, z)] of W08 as the blueprint draws it, from the board's FAN1 to the regulator's input terminals."""
    return [tuple(p) for p in _drawn_entry("paths", "w-lights-in")["points_mm"]]


def lights_lift():
    """mm the regulator rises from its seat until its underside is level with the base's rim (z 0), where its terminals can be
    screwed: it goes in with W08 on it, and comes up again with W08 on it when W09 is joined (guide step 20.2)."""
    reg = _drawn_entry("components", "regulator")
    return reg["size_mm"][2] / 2 - reg["position_mm"][2]


def lights_pair(way=None):
    """{"line": mm along the drawn way, "way": the same counted square, as every run here, "lift": mm, "at13": mm of 18 AWG at x1.3, "cut": mm}.
    The pigtail's reach is taken off; the lift is added once, after the routing factor, because it is not a matter of how the wire lies."""
    way, lift = way or lights_way(), lights_lift()
    need = {f: _path(way, f) + lift - PIGTAIL for f in ROUTE_FACTORS}
    return {"line": sum(math.dist(a, b) for a, b in zip(way, way[1:])), "way": _path(way, 1.0), "lift": lift,
            "at13": need[1.3], "cut": to_cut(max(need.values()))}


def pump_piece():
    """mm of each colour W06 takes if the pump's own leads had no length at all (B-002 step 1 reads it): E0's terminal to the pump's motor end,
    20 mm up and down again over the board's parts [assumed]."""
    x0, x1, y0, y1 = cad_value("GREEN", SKR)[1][2]
    bx, by = cad_value("BOARD_AT")
    px, py = cad_value("PUMP_AT")
    e0, motor = (bx + (x0 + x1) / 2, by + (y0 + y1) / 2), (px, py - cad_value("PUMP_BODY")[1] / 2)
    return to_cut((manhattan(e0, motor) + 2 * 20.0) * max(ROUTE_FACTORS))


def power_wire():
    """{"red" | "black": [(run, mm)]}: every piece cut from the 18 AWG. W07 takes none: the valve's own leads are 457 mm (ICD-02 section 8)."""
    both = [("W01", cut_lengths()["24 V pair (W01)"][1]), ("W08", lights_pair()["cut"]), ("W09", W09_CUT), ("W06, at most", pump_piece())]
    return {"red": both + [("fuse holder, if short", FUSE_PIECE)], "black": both}


def power_wire_bought():
    """{"red" | "black": (rolls, mm a roll)} by the register's own rows."""
    rows = {r[0]: r for r in csv.reader(BOM.open(encoding="utf-8"))}
    return {c: (int(rows[i][2]), 1000.0 * float(re.search(r"18 AWG, \w+, ([\d.]+) m\b", rows[i][1]).group(1))) for c, i in ROLL.items()}


def power_wire_problems(bought=None):
    """One line per colour whose pieces do not all come out of ONE roll: then no piece can fall on the end of a roll, and the second is the spare."""
    bought = bought or power_wire_bought()
    return [f"18 AWG {c}: {sum(mm for _, mm in runs):.0f} mm of pieces, {bought[c][0]} roll(s) of {bought[c][1]:.0f} mm on the order"
            for c, runs in power_wire().items() if bought[c][0] < 1 or sum(mm for _, mm in runs) > bought[c][1]]


def in_groove(name):
    """BL and BR (T-0400): the base's two wires on the plug's long lead. BL crosses the base from contact to contact, taped down."""
    return " base: " in name


def laid(name):
    """BL, BR and Return: taped down in a groove, straight across the floor or along the deck wall (T-0581), so nothing wanders and
    the way as drawn is the length."""
    return in_groove(name) or " return: " in name


def cut_groove(way_mm):
    """Length to cut a wire that is laid: its way as drawn, BASE_SPARE for its two joints, up to the next 50 mm."""
    return math.ceil((way_mm + BASE_SPARE) / 50.0) * 50


def cover_loop_summary(ncols=3):
    """(wire to cut per leg with allowance, total cut, worst factor) for a wall of ncols columns. Without the contacts' bridges."""
    worst = max(ROUTE_FACTORS)
    way = laid_ways(ncols)
    rows = [(n, cut_groove(max(way[_kind(n)].values())) if laid(n) else to_cut(mm)) for n, mm in cover_loop_runs(worst, ncols)]
    return rows, sum(mm for _, mm in rows)


def _kind(name):
    return name.split(" ", 1)[1]                 # without the column: every base gets the same wire, cut for the longest way


def laid_ways(ncols=3):
    """{wire: {"pi" | "board" | "plain": mm as drawn}} for BL, BR and Return in each kind of base."""
    out = {}
    for base, cols in (("pi", (None, 0)), ("board", (1, None)), ("plain", (None, None))):
        c = 1 if base == "board" else 0
        for n, mm in cover_loop_runs(1.0, max(ncols, 2), *cols):
            if laid(n) and n.startswith(f"col{c} "):
                out.setdefault(_kind(n), {})[base] = mm
    return out


def laid_problems():
    """One line per laid wire too short when it is pressed into every corner of the deck wall instead of cutting them (T-0581)."""
    cut = {_kind(n): mm for n, mm in cover_loop_summary(3)[0] if laid(n)}
    tight = {b: slants(deck_wall_way(b)) for b in ("pi", "board")}
    return [f"{n}, {b} base: {mm + tight.get(b, 0.0):.0f} mm round square corners, {cut[n] - 2 * JOINT_STRIP:.0f} mm of wire between its joints"
            for n, ways in laid_ways().items() if n != "base: plug to right contact"          # BR goes nowhere near the wall
            for b, mm in ways.items() if mm + tight.get(b, 0.0) > cut[n] - 2 * JOINT_STRIP]


def bridges(ncols=3):
    """(how many, mm of wire in all): the short wire over the inner pins of each contact half, pin 1 to pin 6 (T-0385)."""
    n = 2 * (ncols + 1)
    return n, n * BRIDGE


def lead_joint():
    """mm of the plug's long lead past the floor groove's front end, the plug hanging PLUG_FREE out: the joints on BL and BR, under
    sleeves thicker than the groove is deep, must lie outside it (T-0400). Negative: they lie in the groove."""
    foot = cover_loop_paths(1, None, None)[0][1][2:]             # contact zone, down to the floor, back along it, up to the plug
    return BASE_TAIL - PLUG_FREE - _path(foot[1:], 1.0)


# --- the tray switches (T-0400): Pi header to a join in the lift tower, and from there to each switch ----------------
# The switches sit in the input/output bin (column 0, top level). Both halves of each pair hang free at the tower's front inner
# corner until the top tower segment goes on, so the join is made in the open, at the lower segment's top edge.
PI_HEADER = (sum(x for x, _ in cad_value("PI_HOLES")) / 4, max(y for _, y in cad_value("PI_HOLES")), cad_value("DECK_TOP") - 70.0 + 12.0)
                                     # (50, 122.5, -35): the header's middle, on the rear holes' line, 12 over the deck [assumed]
PI_LEFT_X = 12.0                     # past the Pi's left end (x 17.5) and in front of the deck's edge (x 15) [assumed]
TRAY_CORNER = (-12.0, 8.0)           # x, y in the tower, by the first bin: 10 mm in front of the beam's tip (y 18.5) [assumed]
TRAY_JOIN_Z = 100.0                  # the lower tower segment's top edge
TRAY_FREE = 60.0                     # each half reaches this far past the join, to be joined in the fingers [assumed]
JUMPER = 140.0 - 22.0                # a 150 mm socket jumper with one plug cut off (S-065), 33 mm bare folded in three to 11 (T-0591)
TRAY_C = [36.0 + 72.0 * i + 19.35 + 6.4 - 5.08 for i in range(3)]  # each switch's lug C: pocket column's centre, the case's end from it
                                     # (section_check.py sw_x0), half the case, one lug pitch: 56.7, 128.7, 200.7
TRAY_LUG_Z = 161.9                   # the lugs' height
TRAY_HOLLOW_Z = 170.8                # the wires lie on the lintel hollow's floor, z 170 (section_check.py IO_SOLID_TO; T-0415), half a wire up; was 175


def tray_runs(f):
    """[(name, mm)]: one wire of each tray pair's two halves, for routing factor f."""
    cx, cy = TRAY_CORNER
    base = [PI_HEADER, (PI_LEFT_X, PI_HEADER[1], PI_HEADER[2]), (PI_LEFT_X, NOTCH_Y, PI_HEADER[2]), (PI_LEFT_X, NOTCH_Y, LANE_Z),
            (cx, NOTCH_Y, LANE_Z), (cx, cy, LANE_Z), (cx, cy, TRAY_JOIN_Z)]
    out = [("trays, Pi to tower", _path(base, f) + TRAY_FREE - JUMPER)]
    for label, x in zip("ABC", TRAY_C):
        way = [(x, 13.0, TRAY_LUG_Z), (x, 13.0, TRAY_HOLLOW_Z), (cx, 13.0, TRAY_HOLLOW_Z), (cx, cy, TRAY_HOLLOW_Z), (cx, cy, TRAY_JOIN_Z)]
        out.append((f"tray {label}, tower to switch", _path(way, f) + TRAY_FREE))
    return out


def tray_cuts():
    """{name: mm to cut}, at the worst factor plus the end allowance."""
    return {n: to_cut(mm) for n, mm in tray_runs(max(ROUTE_FACTORS))}

# --- the screen's power lead, W19 (T-0618): its way from the screen's back to the Pi's first back-row pins -----------
# The flat cable's way (cad/parts/screen_frame.py cable_path()) as far as the run through the port into base 1, then on to header
# pins 2 to 6 instead of the display socket. The maker publishes neither the lead's length nor where J1 sits on the screen's back.
SCREEN_FRAME = ROOT / "cad" / "parts" / "screen_frame.py"
SCREEN_SOCKET = (-60.0, -18.0, 70.0) # the flat cable's socket on the screen's back: screen_frame.SOCKET, computed there [assumed]
J1_ASIDE = 45.0                      # mm more if J1 sits at the far edge of the 91.5 mm wide screen [assumed]
SCREEN_JUMPER = 285.0                # mm one 300 mm jumper (S-094) adds: its pin and its socket overlap others [assumed]
AWG28 = 0.21                         # ohm per metre of one wire, 7 strands of 0.127 mm: 0.194 from copper's 0.01724, and 8 % for lay and tin
SCREEN_AMPS = 0.28                   # ICD-02 section 3a
PIN_OHM = 0.020                      # ohm per pin in its socket [assumed]


def screen_lead():
    """{"way": mm as drawn with both bends, "need": mm with J1 at the far edge, "one": shortest lead that one pair of jumpers
    completes, "longest": mm of the longest lead and jumpers together, "drop": V lost there and back over it}."""
    x0, lane, floor, run, w = (cad_value(n, SCREEN_FRAME) for n in ("SLOT_X", "LANE_Y", "FLOOR_Z", "PORT_RUN_Y", "CABLE_W"))
    pin2 = (PI_HEADER[0] - 9.5 * 2.54, PI_HEADER[1] + 1.27, PI_HEADER[2])          # the back row's first pin
    sx, sy, sz = SCREEN_SOCKET
    pts = [(sx, sy, sz), (x0, sy, sz), (x0, lane, sz), (x0, lane, floor), (x0, run + w / 2, floor), (pin2[0], run + w / 2, floor),
           (pin2[0], pin2[1], floor), pin2]
    way = _path(pts, 1.0) + 2 * 10.0                                                # 10 mm a socket, as screen_frame.END_ALLOWANCE
    need = way + J1_ASIDE
    longest = need + SCREEN_JUMPER                                                 # a lead just too short, plus one pair
    drop = SCREEN_AMPS * (2 * longest / 1000 * AWG28 + 8 * PIN_OHM)                 # Pi, two joins at most, J1: four contacts a wire
    return {"way": way, "need": need, "one": need - SCREEN_JUMPER, "longest": longest, "drop": drop}


def main():
    print("Loops (exact, no routing factor):")
    print(f"  track loop  {TRACK_CHAIN:.0f} chain + 2 x {CLAMP:.0f} clamp = {TRACK_CHAIN + 2 * CLAMP:.0f} mm")
    print(f"  mast loop   {MAST_CHAIN:.0f} chain + 2 x {CLAMP:.0f} clamp = {MAST_CHAIN + 2 * CLAMP:.0f} mm")
    print(f"  beam loop   {dict(head_tube())['beam loop']:.0f} mm of tube on the flat, R {head().LEG_X:g}, as cad draws it; "
          f"post to the fitting's mouth {head_way():.0f} mm")
    print()
    table = {f: runs(f) for f in ROUTE_FACTORS}
    print(f"{'wire':18s}" + "".join(f"  x{f:<5}" for f in ROUTE_FACTORS) + "  buy/cut (worst + 100 mm, to 50 mm up)")
    for i, (name, _) in enumerate(table[ROUTE_FACTORS[0]]):
        totals = [sum(mm for _, mm in table[f][i][1]) for f in ROUTE_FACTORS]
        buy = to_cut(max(totals))
        print(f"{name:18s}" + "".join(f"  {t:6.0f}" for t in totals) + f"  {buy:6d} mm")
    print()
    print("Working at x1.3:")
    for name, segs in table[1.3]:
        print(f"  {name:16s} " + " + ".join(f"{s} {mm:.0f}" for s, mm in segs)
              + f" = {sum(mm for _, mm in segs):.0f} mm")
    print()
    print("Fixed runs (T-0089 routes), cut at the worst factor + 100 mm, to 50 mm up:")
    for i, (name, _) in enumerate(fixed_runs(1.3)):
        vals = [fixed_runs(f)[i][1] for f in ROUTE_FACTORS]
        buy = to_cut(max(vals))
        print(f"  {name:18s}" + "".join(f"  {v:6.0f}" for v in vals) + f"  {buy:6d} mm")
    w08 = lights_pair()
    print(f"Lights' 24 V pair W08 (T-0602), 18 AWG past the {PIGTAIL:.0f} mm the pigtail reaches: {w08['line']:.0f} mm along the drawn way, {w08['way']:.0f} counted square, "
          f"+ {w08['lift']:.0f} to lift the regulator out: {w08['at13']:.0f} mm at x1.3, {w08['cut']} mm to cut (worst + 100 mm, to 50 mm up)")
    for colour, pieces in power_wire().items():
        rolls, each = power_wire_bought()[colour]
        print(f"  18 AWG {colour}: " + " + ".join(f"{n} {mm:.0f}" for n, mm in pieces) + f" = {sum(mm for _, mm in pieces):.0f} mm; on the order {rolls} x {each:.0f} mm")
    print()
    at13, cut = tube_cut()
    print("Air tube at x1.3: " + " + ".join(f"{s} {mm:.0f}" for s, mm in tube_segments(1.3)))
    print(f"Air tube, tee to cup, one piece (T-0240): {at13:.0f} mm at x1.3, {cut} mm to cut (worst + 100 mm, to 50 mm up), at 2, 3 and 4 columns")
    print()
    print("Tray switches (T-0400), single 24 AWG wires, two of each, cut at the worst factor + 100 mm, to 50 mm up:")
    for (name, at13), cut in zip(tray_runs(1.3), tray_cuts().values()):
        print(f"  {name:28s} {at13:6.0f} at x1.3  {cut:5d} mm")
    print()
    lead = screen_lead()
    print(f"Screen's power lead W19 (T-0618): {lead['way']:.0f} mm as drawn, {lead['need']:.0f} with J1 at the far edge; one pair of jumpers from a lead of "
          f"{lead['one']:.0f}; at most {lead['longest']:.0f} mm in all, {lead['drop']:.2f} V lost there and back at {SCREEN_AMPS} A")
    print()
    print("Cover loop (T-0178), fixed 28 AWG single wires, cut at the worst factor + 100 mm, to 50 mm up; the base's two on the")
    print(f"plug's lead (T-0400) and the return wire (T-0581) at their way as drawn + {BASE_SPARE:.0f} mm, to 50 mm up:")
    rows, total = cover_loop_summary(3)
    for n, mm in rows:
        print(f"  {n:44s} {mm:5d} mm")
    print(f"  three columns: {len(rows)} wires, {total} mm in all ({total / 1000:.2f} m)")
    for n in (2, 4):
        r, t = cover_loop_summary(n)
        print(f"  {n} columns: {len(r)} wires, {t / 1000:.2f} m;", end="")
    per_col = [mm for n, mm in cover_loop_summary(3)[0] if n.startswith("col0")]
    print(f"\n  one add-on column's harness: {len(per_col)} wires, {sum(per_col)} mm")
    for n, ways in laid_ways().items():
        print(f"  {n}: " + ", ".join(f"{b} base {mm:.0f}" for b, mm in ways.items()) + " mm as drawn"
              + (f", past the lead's {BASE_TAIL:.0f}" if n.startswith("base: ") else ""))
    print("  round square corners at the deck wall: " + ", ".join(f"{b} base {slants(deck_wall_way(b)):.0f} mm more" for b in ("pi", "board")))
    print(f"  and {bridges(3)[0]} bridges of {BRIDGE:.0f} mm behind the contact halves at three columns, {bridges(3)[1]:.0f} mm in all")
    print(f"  the lead's joints lie {lead_joint():.1f} mm past the front end of the floor groove")
    print()
    print(f"The loop's channels: {WIRE_D} mm a wire side by side + {WIRE_CLEAR}, {CH_DEEP} deep:")
    for name, (n, wide, drawn) in channels().items():
        print(f"  {name:22s} {n} wires  needs {wide:.1f} mm  " + (f"drawn {drawn:.1f}" if drawn else "no width of its own in cad"))
    print("  solder joints: " + "; ".join(f"{who} {where}" for who, where in splice_places()))
    print(f"  plugs: {ncols_plugs(3)} at three columns; leads {POST_TAIL:.0f} mm on the post, {BASE_TAIL:.0f} mm on the base, of a {PLUG_CABLE:.0f} mm cable")
    problems = power_wire_problems() + channel_problems(ICD.read_text()) + plug_problems() + laid_problems() + way_problems() + lift_way_problems() + home_wire_problems() + head_problems()
    for p in problems:
        print("  WRONG: " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
