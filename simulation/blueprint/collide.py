#!/usr/bin/env python3
"""Prove the replay is possible: sweep the retriever through every move and fail on any interference (T-0081, T-0135).

ADR-0017 decision 2.2, ADR-0023 OP-6. The demo replays what the twin does; this file checks that the machine as `cad/`
draws it could do it. Both sides come from cad's assembly manifest (`cad/assembly.py build()`, T-0079):

  * **what moves**: every manifest instance that rides an axis (the drawn reach, head, mast cap and follower, the
    bought models with their shafts, and the envelope boxes that stand for parts not drawn yet), plus the moving bought
    parts `demo/components.json` places inside cad's envelopes (the cup, its fitting and switch, the springs, the home
    switches). Each is swept as the box `bbox(part ∩ envelope)` for every envelope of `retriever_envelope.py` it lies
    in, which holds the drawn part (verify() keeps it inside them), plus the box of any piece of it outside every
    envelope (a motor's pilot ring). A box inside another box of the same motion is not swept twice, but the outer box
    keeps its name (`Body.holds`), and when the outer box hits something the report names every part inside it that hits
    it too (T-0222). The held card is not a
    part of the machine: it is taken from `retriever_envelope.retriever()`;
  * **what stands**: every static manifest instance (51 printed pieces, the rails in their pieces, the cover magnets,
    the screen, frame and cable, and the track loop as the room it rolls in, T-0406; the track motor rides the cart since T-0190)
    as its drawn solid, or its box if it has none; and every fixed bought part `demo/components.json` places that cad does
    not draw (Pi, board, pump, valve, tray switches ...) as its box, and as the shape that is bought.

A bought part only the page places is swept twice: as the box its seat keeps, and as its model from `cad/bought/`, body by body
(`as_bought.py`, T-0554), because a part larger than its box used to pass. `as_bought.check()` then sets the same bodies against
everything cad draws where they stand. Both must pass. The air tubes that stand still are obstacles at their own diameter (T-0609), and
`tubes.check()` sets them against the same drawing and holds their bends to the maker's least radius (T-0564). The tubes on the retriever
and in the chains are not swept (`tubes.ELSEWHERE` names each and who looks at it), and no wire or cord is.

Nothing drops out unseen: `unaccounted()` lists every component and every manifest instance that is neither moved, nor
standing, nor named in `NOT_SWEPT` with its reason, and the sweep fails while that list is not empty (T-0222).

It moves the retriever through two sets of moves:

  * **trace**: every motion command of the demo session (`demo/build.py`, the frames the page replays), with the
    poses the twin reports, the stack heights it touches and whether a card is on the cup;
  * **exhaustive**: from every grid position on one level to every grid position on the other (by way of the well,
    as the firmware's `_GOTO` does), with and without a card; down to the floor and back at every pocket and tray;
    `HOME` from every position, up and down. The firmware's `TRAY_RELEASE` has no moves of its own here: its 1.5 mm press
    lies inside the plunge to that tray's floor (T-0222; `test_collide.py` holds the two to each other).

A move is swept, not sampled: each body's box at the start and at the end of a straight segment is joined into
one box, which contains every position in between. A move along one axis is then exact; a diagonal move (track
and reach together) gives a larger box, and only if that box touches something is the segment cut in halves, down
to 1 mm, before an interference is reported. So nothing is missed and nothing is reported that a finer sweep clears.

Interference is overlapping volume (above 0.001 mm³) between a swept body and a static part. Contact by design
is not interference: the track wheels run on the track rail and the follower's bearings on the top guide rail's
lip, and the head and a held card come to rest on what is in a pocket (their clearance is then measured from 1 mm
above the resting surface, as T-0068 does). A known conflict is an **accepted exception** only while `ACCEPTED`
names it with the task that owns clearing it; any other interference fails, and so does an exception that no longer
happens (remove it). No dynamics, no contact physics (ADR-0017 decision 4).

    python3 simulation/blueprint/collide.py            # both sets, prints clearance per move class
    python3 simulation/blueprint/collide.py --json out.json --summary "$GITHUB_STEP_SUMMARY"

Exits 1 on any interference that is not an accepted exception, and on any part left out. Needs build123d (cad/requirements.txt).
"""
from __future__ import annotations

import argparse
import json
import math
import multiprocessing as mp
import os
import sys
import time
from dataclasses import dataclass, field, replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for sub in ("", "cad/parts", "cad", "simulation/twin", "demo", "simulation/blueprint"):
    if str(ROOT / sub) not in sys.path:
        sys.path.insert(0, str(ROOT / sub))

import as_bought as A            # noqa: E402  the bought parts' own shapes, placed (T-0554)
import tubes as T                # noqa: E402  the air tubes that stand still (T-0564)
import build as D                # noqa: E402  demo/build.py, imported first: cad/build.py has the same name
import retriever_envelope as R   # noqa: E402  the retriever's envelopes and the shell (T-0068)
import movetime as M             # noqa: E402  the twin's travel path, with the carried-card rule (T-0123)

B, P = R.B, R.P
CLASSES = ("travel", "plunge", "level change", "home")
EPS_VOL = 1e-3        # mm³: overlap above this is interference
MIN_STEP = 1.0        # mm: a diagonal segment is cut no finer than this before an overlap is reported
NEAR = R.NEAR         # mm: clearance is measured to every part whose bounding box comes this close
REST = R.REST         # mm: resting on a surface, clearance is measured from this far above it
TOP = 4               # bodies listed per move class in the report
# Contact by design, by the manifest's part names (a body is named by its instance id; an obstacle carries its part):
X_HOME_STEM = "x_home_stem"        # an obstacle of its own, cut off cad's one print
RUNS_ON = {           # not checked at all against these: they roll on them (as T-0068)
    "track_wheels_front": ("track_rail", "track_rail_addon"), "track_wheels_rear": ("track_rail", "track_rail_addon"),
    "cart-wheel-1": ("track_rail", "track_rail_addon"), "cart-wheel-2": ("track_rail", "track_rail_addon"),
    "cart-wheel-3": ("track_rail", "track_rail_addon"), "cart-wheel-4": ("track_rail", "track_rail_addon"),
    "follower_bearing_lower": ("top_guide_rail", "top_guide_rail_addon"), "follower_bearing_upper": ("top_guide_rail", "top_guide_rail_addon"),   # roll on its rear lip (O-3); in pieces since T-0252
    # the track pinion meshes with the rack on every base's trough floor (T-0190): retriever_envelope.verify() checks it
    # against the bases with the band of the teeth taken out, and track_motor_mount.mesh() checks the mesh itself
    "track_pinion": ("bin_base", "bin_base_pi", "bin_base_board", "bin_cap_base"),   # the cap's stub too (T-0191)
    "track-pinion": ("bin_base", "bin_base_pi", "bin_base_board", "bin_cap_base"),     # demo/components.json's entry, placed on cad's instance
    # the wall-end switch's lever meets the end cap's striker leaf, which is how the count ends (T-0305): checked, with the leaf
    # bending, by track_motor_mount.wall_end(), and against the rest of the cap by retriever_envelope.verify() 4f
    "wall_end_lever": ("bin_cap_base",),
    # the cart plate's left edge pushes the X home switch's bending stem, which is how X homes (T-0379): checked, with the stem bending,
    # by cad/parts/_xhome.py check(). `obstacles()` takes the stem off the tower base, so the plate is still swept against all the rest
    # (and the switch's own lever, a third of a millimetre before the stem: the same check() holds that)
    "track_cart": (X_HOME_STEM, "as bought:x-home-switch:lever"), "cart-plate": (X_HOME_STEM, "as bought:x-home-switch:lever"),
    "follower-bearing-1": ("top_guide_rail", "top_guide_rail_addon"), "follower-bearing-2": ("top_guide_rail", "top_guide_rail_addon"),
}
GUIDED = {            # checked for overlap, but run in the rail's slot by design: no clearance reported
    "mast_cap": ("top_guide_rail", "top_guide_rail_addon"), "follower_pin": ("top_guide_rail", "top_guide_rail_addon"),
    "follower-pin": ("top_guide_rail", "top_guide_rail_addon"),
}

TOUCHES = ("z-home-switch: lever",)      # checked for overlap, but it rides on every level's ceiling by design: no clearance reported (T-0554)

# Interferences that are known, owned and not this lane's to clear (T-0135 criterion 2). Key: (moving body id, obstacle
# id); value: (owner task, what). An interference not named here fails the sweep; an entry that no longer happens fails
# too, so the list cannot outlive its conflict. The page lists these as cad's conflicts: after changing this table run
# `python3 demo/cad_sync.py` (it copies the table into demo/cad_positions.json; the demo workflow fails until then, T-0271).
ACCEPTED: dict[tuple[str, str], tuple[str, str]] = {}

# What cad's manifest or demo/components.json names and the sweep neither moves nor stands up, and why (T-0222). Anything
# else that is missing fails the sweep, and so does an entry that has come into the sweep after all.
NOT_SWEPT = {
    "prop": "a loose tool that holds an upper bin level while its clips go in, with the wall open and the motors stopped; it has no place in the machine. join_check.py moves it (T-0334)",
}


def _lift_trip() -> float:
    """How far over travel height the lift's home switch stops it (T-0129): machine.cfg `_CC.trip`, where the switch
    trips, plus the worst stop past the trip at the first approach from `lanes/fw/home_overtravel.py` (0.20 mm)."""
    import importlib.util
    import re
    cfg = (ROOT / "simulation/klipper/config/machine.cfg").read_text()
    trip = float(re.search(r"^variable_trip:\s*([\d.]+)", cfg, re.M).group(1))
    spec = importlib.util.spec_from_file_location("fw_home_overtravel", ROOT / "lanes/fw/home_overtravel.py")
    ho = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ho)
    c = ho.worst_corner()
    return trip + ho.stop_distance(ho.SPEEDS["first approach"], c["mode_hz"], c["rotor_steps"])["total"]


LIFT_TRIP = _lift_trip()   # 1.0 + 0.199 [derived from assumed: machine.cfg, lanes/fw/home_overtravel.py]; not R.TRIP, the cup switch's 1.5


# --- poses and moves --------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Pose:
    """Mast centre x and cup centre y in the bin frame; `b` the lift position (underside of the beam band)."""
    x: float
    y: float
    b: float


@dataclass
class Seg:
    """One straight move of the retriever from `a` to `b`."""
    cls: str
    label: str
    a: Pose
    b: Pose
    card: bool
    rest: float | None = None     # z of the surface the head (or its card) comes down onto, if it does
    variant: str = ""             # "" the retriever as drawn; "adr0015" the retracting arm ADR-0016 rejected
    source: str = "exhaustive"


def x_bin(x_motion: float) -> float:
    return R.X_WELL + x_motion


def y_bin(y_motion: float) -> float:
    return R.ROW_REAR + P.REACH_HOME_TO_REAR_ROW_MM - y_motion


def y_motion(y_bin_mm: float) -> float:
    return R.ROW_REAR + P.REACH_HOME_TO_REAR_ROW_MM - y_bin_mm


Y_HOME = y_bin(0.0)                       # 155.5: the head homes toward the corridor end of the beam


def ceiling_b(level: int, x: float) -> float:
    """Where the lift stops on its upward home switch: `LIFT_TRIP` over travel height (T-0129); in the well, the top level's."""
    lv = R.NZ - 1 if abs(x - R.X_WELL) < 1e-6 else level
    return R.b_travel(lv) + LIFT_TRIP


def goto(cls: str, label: str, x0: float, y0: float, lv0: int, x1: float, y1: float, lv1: int, card: bool, source: str) -> list[Seg]:
    """GOTO at travel height: the corners the twin's `movetime.travel_path` gives (machine.cfg `_GOTO`), taken into the
    bin frame. Another level goes by way of the well. With a card held the travel rule applies (ADR-0016 Amendment 1,
    A2): the track and the lift move only with the cup at or behind the rear-row centre plus 0.75 mm, so a held card
    forward of that is drawn back first and reaches forward last. One copy of the rule, the twin's (T-0123); T-0121
    kept a second one here until then. The last move carries `label` itself; the others say what they are."""
    path = [(x_bin(x), y_bin(y), lv) for x, y, lv in M.travel_path((x0 - R.X_WELL, y_motion(y0), lv0), (x1 - R.X_WELL, y_motion(y1), lv1), card)]
    path[0], path[-1] = (x0, y0, lv0), (x1, y1, lv1)          # exact ends: no round trip through the motion frame
    return segs_along(cls, label, path, card, source)


def segs_along(cls: str, label: str, path: list[tuple[float, float, int]], card: bool, source: str) -> list[Seg]:
    """Straight moves at travel height between consecutive corners (bin frame x, y and a level)."""
    out = []
    for n, ((xa, ya, la), (xb, yb, lb)) in enumerate(zip(path, path[1:])):
        a, b = Pose(xa, ya, R.b_travel(la)), Pose(xb, yb, R.b_travel(lb))
        if la != lb:
            out.append(Seg("level change", f"{label}: level {la} to {lb} in the well", a, b, card, source=source))
        elif n == len(path) - 2:
            out.append(Seg(cls, label, a, b, card, source=source))
        elif xa == xb:
            out.append(Seg("travel", f"{label}: head back to the rear row (travel rule)" if yb > ya else f"{label}: head forward", a, b, card, source=source))
        elif n > 0 and path[n - 1][0] > xa < xb and abs(xb - xa - M.LIMITS.arrive_over) < 1e-6:
            out.append(Seg("travel", f"{label}: back from 1 mm past (one-sided arrival)", a, b, card, source=source))
        else:
            out.append(Seg("travel", f"{label}: to the well" if abs(xb - R.X_WELL) < 1e-9 else f"{label}: along the rear row (travel rule)", a, b, card, source=source))
    return out


def plunge(label: str, x: float, y: float, lv: int, b_low: float, surface: float, card: bool, source: str) -> list[Seg]:
    top, low = Pose(x, y, R.b_travel(lv)), Pose(x, y, b_low)
    return [Seg("plunge", f"{label}: down", top, low, card, surface, source=source),
            Seg("plunge", f"{label}: up", low, top, card, surface, source=source)]


def home(label: str, x: float, y: float, lv: int, b: float, card: bool, source: str, rest: float | None = None) -> list[Seg]:
    """HOME (machine.cfg [homing_override]): lift up to the switch, back down to travel height, head home, track home, then up the tower."""
    ceil, tr = ceiling_b(lv, x), R.b_travel(lv) if abs(x - R.X_WELL) > 1e-6 else R.b_travel(R.NZ - 1)
    top = R.b_travel(R.NZ - 1)
    segs = [Seg("home", f"{label}: lift up to its switch", Pose(x, y, b), Pose(x, y, ceil), card, rest, source=source),
            Seg("home", f"{label}: back down to travel height", Pose(x, y, ceil), Pose(x, y, tr), card, source=source),
            Seg("home", f"{label}: head home", Pose(x, y, tr), Pose(x, Y_HOME, tr), card, source=source),
            Seg("home", f"{label}: track home", Pose(x, Y_HOME, tr), Pose(R.X_WELL, Y_HOME, tr), card, source=source),
            Seg("home", f"{label}: up the tower to its switch", Pose(R.X_WELL, Y_HOME, tr), Pose(R.X_WELL, Y_HOME, top + LIFT_TRIP), card, source=source),
            Seg("home", f"{label}: back down to the top level", Pose(R.X_WELL, Y_HOME, top + LIFT_TRIP), Pose(R.X_WELL, Y_HOME, top), card, source=source)]
    return [s for s in segs if s.a != s.b]


def grid():
    """Every grid position as the twin numbers it (pockets, trays and the two station positions)."""
    import twin as T
    out = []
    for p in T.default_pockets(layout=P.ENCLOSED_LAYOUT, with_station=True):
        x, y, _ = p.xyz
        surface = p.level * R.H + (B.TRAY_DATUM if p.tray else R.FLOOR)
        out.append({"id": p.pocket_id, "name": f"{p.role} {p.pocket_id} ({p.label})", "x": x_bin(x), "y": y_bin(y), "level": p.level,
                    "role": p.role, "tray": p.tray, "surface": surface})
    return out


def exhaustive() -> list[Seg]:
    """Every position from every position on the other level, the floor of every pocket and tray, every HOME."""
    segs, pos = [], grid()
    for card in (False, True):
        for t in pos:
            for s in pos:
                if s["level"] != t["level"]:
                    segs += goto("travel", f"{s['name']} to {t['name']}", s["x"], s["y"], s["level"], t["x"], t["y"], t["level"], card, "exhaustive")
            if t["role"] != "station":   # the station has no floor: the cup never goes down there
                b_low = R.b_down(t["surface"])
                segs += plunge(f"floor of {t['name']}", t["x"], t["y"], t["level"], b_low, t["surface"], card, "exhaustive")
                segs += home(f"HOME from the floor of {t['name']}", t["x"], t["y"], t["level"], b_low, card, "exhaustive", t["surface"])
            segs += home(f"HOME from over {t['name']}", t["x"], t["y"], t["level"], R.b_travel(t["level"]), card, "exhaustive")
    return segs


def from_trace(frames: list[dict]) -> list[Seg]:
    """The demo session's motion commands as moves. Poses are the twin's, and so are the travels' corners (each travel
    frame's "path", T-0123): a GOTO to another level goes through the well, a held card is drawn back to the rear row
    before the track moves, PARK ends at the top level in the well. HOME is the firmware's sequence (machine.cfg)."""
    segs = []
    pos = {p["id"]: p for p in grid()}
    x, y, lv, b = R.X_WELL, Y_HOME, R.NZ - 1, R.b_travel(R.NZ - 1)    # assumed start: parked (ICD-03), not yet homed
    held, stacks, rest = False, {}, None
    for f in frames:
        op, pose, now_held = f["op"], f["pose"], bool(f["held"])
        label = f"frame {f['i']} {op}{'' if f['pocket'] is None else ' ' + str(f['pocket'])}"
        tx, ty = x_bin(pose["x"]), y_bin(pose["y"])
        if op == "home":
            segs += home(label, x, y, lv, b, held, "trace", rest if b < R.b_travel(lv) else None)
            x, y, lv, b = R.X_WELL, Y_HOME, R.NZ - 1, R.b_travel(R.NZ - 1)
        elif op in ("park", "goto_pocket", "goto_station"):
            # the corners the twin itself travelled (frame "path", T-0123), the travel rule included
            path = [(x_bin(px), y_bin(py), pl) for px, py, pl in f["path"]]
            assert abs(path[0][0] - x) < 1e-6 and abs(path[0][1] - y) < 1e-6 and path[0][2] == lv, f"{label}: the twin's path starts elsewhere"
            segs += segs_along("travel", label, path, held, "trace")
            x, y, lv, b = tx, ty, pose["level"], R.b_travel(pose["level"])
        elif op == "measure_wall":
            # out along the home row to where the wall-end switch tripped, and back (T-0171). The replay's first count is on
            # the two-column starter: its run is part of the later one's, and its cap stands as far from the cart as here
            path = [(x_bin(px), y_bin(py), pl) for px, py, pl in f["path"]]
            assert abs(path[0][0] - x) < 1e-6 and abs(path[0][1] - y) < 1e-6 and path[0][2] == lv, f"{label}: the count starts elsewhere"
            segs += [Seg("travel", f"{label}: {'back to the well' if n else 'to the end cap'}", Pose(*a[:2], R.b_travel(a[2])),
                         Pose(*c[:2], R.b_travel(c[2])), held, source="trace") for n, (a, c) in enumerate(zip(path, path[1:]))]
            x, y, lv, b = tx, ty, pose["level"], R.b_travel(pose["level"])
        elif op == "touch":
            target = pos[f["pocket"]]
            surface = target["surface"] + len(stacks.get(str(f["pocket"]), [])) * R.CARD_T
            b_low = R.b_travel(lv) - pose["depth"]
            segs.append(Seg("plunge", f"{label}: down", Pose(x, y, b), Pose(x, y, b_low), held, surface, source="trace"))
            b, rest = b_low, surface
        elif op == "lift":
            if b != R.b_travel(lv):
                segs.append(Seg("plunge", f"{label}: up", Pose(x, y, b), Pose(x, y, R.b_travel(lv)), held or now_held, rest, source="trace"))
            b = R.b_travel(lv)
        elif op == "tray_release":      # no trace has had one since T-0182; it must not be dropped in silence if one does
            raise ValueError(f"{label}: the replay presses a tray's release, which no tray has (ADR-0016 Amendment 4)")
        held, stacks = now_held, f["stacks"]
    return segs


def adr0015_retract() -> list[Seg]:
    """The move ADR-0016 struck out: the arm retracts into the corridor with the card and changes level there,
    over the middle of the wall. The check must find it (T-0081's first criterion)."""
    x, corridor = R.COL_X[4], (R.D + R.Y_BACK) / 2
    a, b = Pose(x, corridor, R.b_travel(0)), Pose(x, corridor, R.b_travel(1))
    return [Seg("level change", "ADR-0015: arm retracted into the corridor, level 0 to 1 at column 4", a, b, True, variant="adr0015", source="what-if")]


def front_row_carry() -> list[Seg]:
    """What the travel rule forbids: a held card carried along the front row of the upper level, column 4 to column 1,
    straight over the land webs (ADR-0016 Amendment 1, A2)."""
    path = [(R.COL_X[4], R.ROW_FRONT, 1), (R.COL_X[1], R.ROW_FRONT, 1)]
    return segs_along("travel", "front-row carry: column 4 to 1 on level 1, no rule", path, True, "what-if")


def level_change_at_column() -> list[Seg]:
    """The fixed beam of ADR-0016 changing level anywhere but the well: through the bin above."""
    x = R.COL_X[4]
    return [Seg("level change", "fixed beam: level 0 to 1 at column 4, not in the well", Pose(x, Y_HOME, R.b_travel(0)), Pose(x, Y_HOME, R.b_travel(1)), False,
                source="what-if")]


# --- what moves and what stands: cad's manifest (T-0135) -------------------------------------------------------
REF = Pose(R.X_WELL, Y_HOME, R.b_travel(0))     # the manifest's reference pose: parked in the well on level 0, head home
GROUP_OF_AXES = {("X",): "cart", ("X", "Z"): "lift", ("X", "Z", "Y"): "head"}
GROUP_OF_RIDES = {"track": "cart", "lift": "lift", "reach": "head"}     # demo/components.json's names for the same


@dataclass(frozen=True)
class Body:
    """One box that moves with the retriever, at the reference pose. `ident` is the manifest instance or component id."""
    name: str
    ident: str
    group: str            # cart (X), lift (X, Z), head (X, Z, Y)
    box: tuple            # x0, x1, y0, y1, z0, z1
    source: str           # "manifest" or "components"
    holds: tuple = ()     # the bodies inside this box, which it is swept for (same motion, same contact rules)


_CAD: dict = {}


def cad() -> tuple[dict, dict]:
    """cad's assembly manifest and its solids (`cad/assembly.py build()`), built once per process (about 30 s)."""
    if "manifest" not in _CAD:
        import assembly
        _CAD["manifest"], _CAD["solids"] = assembly.build()
    return _CAD["manifest"], _CAD["solids"]


def placed_components() -> dict:
    """demo/components.json with every part cad places put in cad's box (demo/build.py, T-0110)."""
    if "components" not in _CAD:
        doc, problems = D.components()
        assert not problems, problems
        _CAD["components"] = doc
    return _CAD["components"]


def _placed_solid(inst: dict, manifest: dict, solids: dict):
    """An instance's solid where it stands: its own ("@id"), its part's moved there, or its manifest box."""
    from build123d import Pos
    import assembly
    if "@" + inst["id"] in solids:
        return solids["@" + inst["id"]]
    if inst["part"] in solids:
        return Pos(*inst["position_mm"]) * solids[inst["part"]]
    bb = assembly._instance_box(manifest, inst)
    return B.box(bb[0], bb[3], bb[1], bb[4], bb[2], bb[5])


def _comp_box(e: dict) -> tuple:
    half = D.extents(e)
    return tuple(v for k in range(3) for v in (e["position_mm"][k] - half[k], e["position_mm"][k] + half[k]))


def _tbox(bb) -> tuple:
    """build123d BoundBox -> (x0, x1, y0, y1, z0, z1)."""
    return (bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z, bb.max.Z)


def _inside(a: tuple, b: tuple, tol: float = 1e-6) -> bool:
    return all(b[2 * k] - tol <= a[2 * k] and a[2 * k + 1] <= b[2 * k + 1] + tol for k in range(3))


GROW = 0.02            # mm: a piece of a part is outside the envelopes only if it is outside them grown by this (no slivers). 0.02, not 0.01: a gantry
                       # wheel is 10.23 mm thick and its envelope 10.2, and that 0.015 mm of its face would join its axle's end to a wide box (T-0453)
TOL_IN_MM = 0.05       # mm: a component whose box stands out of its cad instance's by no more than this is that instance
_MOVING: list = []
OUTSIDE: list = []      # (ident, box) pieces of moving parts outside every envelope: swept as their own box


def moving() -> list[Body]:
    """Every moving body at the reference pose, cut to the envelopes that hold it (see the module's docstring)."""
    if _MOVING:
        return _MOVING
    manifest, solids = cad()
    drawn = R.retriever(REF.x, REF.b, REF.y, card=False)
    envs = [(n, R.solid(bx)) for n, _, bx in drawn]
    grown = [R.solid((bx[0] - GROW, bx[1] + GROW, bx[2] - GROW, bx[3] + GROW, bx[4] - GROW, bx[5] + GROW)) for _, _, bx in drawn]
    every = grown[0]
    for s in grown[1:]:
        every = every + s
    raw = []

    def cut(ident, group, s, source, label=None):
        pieces = []
        for n, e in envs:
            common = s & e
            if B._vol(common) > EPS_VOL:
                pieces.append((n, _tbox(common.bounding_box())))
        left = s - every
        # one box a separate piece: a wheel's rim in the rail's groove and its axle's end under it share no box (T-0453)
        rest = [p for p in left.solids() if B._vol(p) > EPS_VOL] if B._vol(left) > EPS_VOL else []
        for k, p in enumerate(rest):
            pieces.append(("outside the envelopes" + (f", piece {k + 1}" if len(rest) > 1 else ""), _tbox(p.bounding_box())))
            OUTSIDE.append((ident, pieces[-1][1]))
        label = label or (ident if source == "manifest" or not any(b.ident == ident for b in raw) else f"{ident} [components]")
        for n, bx in pieces:
            raw.append(Body(label if len(pieces) == 1 else f"{label} ({n})", ident, group, tuple(round(v, 4) for v in bx), source))

    for inst in manifest["instances"]:
        axes = tuple(inst["moves_with"] or ())
        if inst["position_mm"] is None or axes not in GROUP_OF_AXES:
            continue
        room = manifest["parts"][inst["part"]].get("room_mm")
        if room:                                      # a cable chain (T-0406): it rolls as the lift moves, so its room is swept, not its shape at one pose
            raw.extend(Body(f"{inst['id']} (room {k})", inst["id"], GROUP_OF_AXES[axes], (r[0], r[3], r[1], r[4], r[2], r[5]), "manifest")
                       for k, r in enumerate(room))
            continue
        cut(inst["id"], GROUP_OF_AXES[axes], _placed_solid(inst, manifest, solids), "manifest")
    for e in placed_components()["components"]:
        if e.get("rides") and e["position_mm"] is not None:
            cut(e["id"], GROUP_OF_RIDES[e["rides"]], R.solid(_comp_box(e)), "components")
    for p in A.pieces(placed_components()["components"]):      # and as bought: a lever, a lug or a shoulder stands out of that box (T-0554)
        if p.rides:
            cut(p.ident, GROUP_OF_RIDES[p.rides], p.in_moves or p.solid, "components", p.name)
    # a box inside another box of the same motion and the same contact rules adds nothing: keep the outer one
    role = lambda b: (b.group, RUNS_ON.get(body_ident(b.name)), GUIDED.get(body_ident(b.name)))   # noqa: E731
    inner = lambda n, b, m, o: m != n and role(o) == role(b) and _inside(b.box, o.box) and (o.box != b.box or m < n)   # noqa: E731
    kept = [(n, b, []) for n, b in enumerate(raw) if not any(inner(n, b, m, o) for m, o in enumerate(raw))]
    for n, b in enumerate(raw):
        if not any(n == k for k, _, _ in kept):       # its name goes with the smallest box that is swept for it (T-0222)
            homes = [(math.prod(o.box[2 * k + 1] - o.box[2 * k] for k in range(3)), m) for m, (_, o, _) in enumerate(kept)
                     if role(o) == role(b) and _inside(b.box, o.box, 1e-5)]
            kept[min(homes)[1]][2].append(b)
    _MOVING.extend(replace(b, holds=tuple(h)) for _, b, h in kept)
    return _MOVING


def body_ident(name: str) -> str:
    return name.split(" (", 1)[0].split(" [", 1)[0]


def moved_idents(source: str) -> set[str]:
    """What the sweep moves, those inside another's box included: cad's instances ("manifest") or the "components". Asked for one
    source at a time, because an id can be in both (`beam`)."""
    return {x.ident for b in moving() for x in (b, *b.holds) if x.source == source}


def in_its_instance(e: dict) -> bool:
    """A component on a cad instance, its box inside the instance's: the instance is that part, and stands or moves for it."""
    import assembly
    ref = (e.get("cad") or {}).get("ref", "")
    inst = next((i for i in cad()[0]["instances"] if ref == f"instance:{i['id']}"), None)
    if inst is None or inst["position_mm"] is None:
        return False
    return _inside(_comp_box(e), tuple(assembly._instance_box(cad()[0], inst)[k] for k in (0, 3, 1, 4, 2, 5)), TOL_IN_MM)


def how_swept() -> dict[tuple[str, str], str | None]:
    """("manifest", instance id) and ("components", component id) -> how the sweep has it: "moves", "stands", "stands as <cad's
    instance>", "not swept: <why>", or None if nothing has it (T-0222)."""
    stands = {(o[1] == "components.json", o[0]) for o in obstacles()}
    out = {}
    for i in cad()[0]["instances"]:
        out["manifest", i["id"]] = "moves" if i["id"] in moved_idents("manifest") else "stands" if (False, i["id"]) in stands else None
    for e in placed_components()["components"]:
        ref = (e.get("cad") or {}).get("ref", "").removeprefix("instance:")
        if e.get("rides"):                            # by its own name, whatever cad draws there: its box may not be cad's
            how = "moves" if e["id"] in moved_idents("components") else None
        elif (True, e["id"]) in stands:
            how = "stands"
        else:
            how = f"stands as {ref}" if (False, ref) in stands and in_its_instance(e) else None
        out["components", e["id"]] = how
    return {k: f"not swept: {NOT_SWEPT[k[1]]}" if v is None and k[1] in NOT_SWEPT else v for k, v in out.items()}


def unaccounted() -> list[str]:
    """What the sweep has left out without a reason, and any reason in NOT_SWEPT that no longer holds."""
    how = how_swept()
    used = {k[1] for k, v in how.items() if (v or "").startswith("not swept")}
    lost = {t["id"] for t in T.fixed(placed_components()["paths"])} - {o[0] for o in obstacles() if o[1] == T.PART}      # an air tube that stands still
    return sorted(lost | {k[1] for k, v in how.items() if v is None} | {f"{k} (named in NOT_SWEPT, but it is swept or gone)" for k in NOT_SWEPT if k not in used})


def tube_obstacles() -> list[str]:
    """The air tubes that stand in the sweep, by id (T-0609)."""
    return sorted(o[0] for o in obstacles() if o[1] == T.PART)


def undrawn() -> list[str]:
    """Moving bodies that are not a drawn part or a bought model: an instance cad has only a box or a placeholder for, or a
    component whose place cad has not drawn yet. OP-6 asks for none (ADR-0023; `drawn_retriever` in collide.json)."""
    manifest, solids = cad()
    out = [i["id"] for i in manifest["instances"] if i["id"] in moved_idents("manifest")
           and (manifest["parts"][i["part"]]["fidelity"] != "designed" or not ("@" + i["id"] in solids or i["part"] in solids))]
    return sorted(out + [e["id"] for e in placed_components()["components"] if e["id"] in moved_idents("components") and e["fidelity"] != "designed"])


def bought_obstacles() -> list[str]:
    """The bought parts that stand, by id: cad's bought instances, and what demo/components.json places on its own (all bought)."""
    manifest, _ = cad()
    kind = {i["id"]: manifest["parts"][i["part"]]["kind"] for i in manifest["instances"]}
    return sorted({o[0] for o in obstacles() if o[1] == "components.json" or kind.get(o[0]) == "bought"})


# --- the retriever at a pose -----------------------------------------------------------------------------------
ARM_RETRACTED = R.D - R.ROW_FRONT + 40.0   # 185.5: ADR-0016's arm, front-row reach plus 40 held in its bearing [assumed there]


def _at(bd: Body, p: Pose) -> tuple:
    """A body's box with the retriever at `p`."""
    dx, dy, dz = p.x - REF.x, p.y - REF.y, p.b - REF.b
    sx, sy, sz = {"cart": (dx, 0.0, 0.0), "lift": (dx, 0.0, dz), "head": (dx, dy, dz)}[bd.group]
    bx = bd.box
    return (bx[0] + sx, bx[1] + sx, bx[2] + sy, bx[3] + sy, bx[4] + sz, bx[5] + sz)


def _over(h: tuple, lip: float) -> tuple:
    """A box that rides the head, cut off at the lip's height."""
    return h[:4] + (min(max(h[4], lip), h[5]), h[5])


def bodies(p: Pose, card: bool, rest: float | None, variant: str, held: list | None = None) -> dict[str, tuple]:
    """Every moving body at one pose, as boxes (x0, x1, y0, y1, z0, z1). The head's plunger and a held card stop on
    `rest` (the cup switch trips): nothing that rides the head goes below the cup lip's resting height.
    With `held`, these bodies (some of the `holds` of others) instead of the ones that are swept, and no card."""
    out = {bd.name: _at(bd, p) for bd in moving()}
    lip = p.b - R.HEAD_DROP
    if card:
        c = dict((n, bx) for n, _, bx in R.retriever(p.x, p.b, p.y, card=True))["held card"]
        z0 = lip - R.CARD_T if rest is None else max(lip - R.CARD_T, rest)
        out["held card"] = (c[0], c[1], c[2], c[3], z0, z0 + R.CARD_T)
        lip = z0 + R.CARD_T
    elif rest is not None:
        lip = max(lip, rest)
    if held is not None:
        return {bd.name: _over(_at(bd, p), lip) if bd.group == "head" else _at(bd, p) for bd in held}
    for bd in moving():
        if bd.group == "head":
            out[bd.name] = _over(out[bd.name], lip)
    if variant == "adr0015":           # no fixed beam: the arm is pulled back behind the cup, into the corridor
        for bd in moving():
            if bd.group == "lift" and bd.box[2] < R.D:
                del out[bd.name]
        out["retracted arm"] = (p.x - 10.0, p.x + 10.0, p.y - R.HEAD_HALF, p.y - R.HEAD_HALF + ARM_RETRACTED, p.b, p.b + R.BAND)
        if card:                       # a held card turned so its short side runs across the corridor
            c = out["held card"]
            out["held card"] = (p.x - R.CARD_L / 2, p.x + R.CARD_L / 2, p.y - R.CARD_W / 2, p.y + R.CARD_W / 2, c[4], c[5])
    return out


def resting(name: str) -> bool:
    """Bodies that come to rest on a card or a floor at the bottom of a plunge: the held card and what rides the head."""
    if "head" not in _CAD:
        _CAD["head"] = {x.name for bd in moving() if bd.group == "head" for x in (bd, *bd.holds)} | {"held card"}
    return name in _CAD["head"]


def join(a: tuple, b: tuple) -> tuple:
    return (min(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), max(a[3], b[3]), min(a[4], b[4]), max(a[5], b[5]))


def swept(seg: Seg, t0: float = 0.0, t1: float = 1.0, held: list | None = None) -> dict[str, tuple]:
    """Each body's swept box over the part of `seg` from fraction t0 to t1; with `held`, these bodies' (see bodies())."""
    more = () if held is None else (held,)
    def at(t):
        return Pose(*(u + (v - u) * t for u, v in ((seg.a.x, seg.b.x), (seg.a.y, seg.b.y), (seg.a.b, seg.b.b))))
    ba, bb = bodies(at(t0), seg.card, seg.rest, seg.variant, *more), bodies(at(t1), seg.card, seg.rest, seg.variant, *more)
    return {n: join(ba[n], bb[n]) for n in ba}


def diagonal(seg: Seg) -> bool:
    d = [abs(u - v) > 1e-9 for u, v in ((seg.a.x, seg.b.x), (seg.a.y, seg.b.y), (seg.a.b, seg.b.b))]
    return sum(d) > 1


def length(seg: Seg) -> float:
    return math.dist((seg.a.x, seg.a.y, seg.a.b), (seg.b.x, seg.b.y, seg.b.b))


# --- the static parts and the geometry tests (run in worker processes) -----------------------------------------
_OBST: list = []


def obstacles() -> list:
    """Everything that stands still, as (id, part, solid, bounding box): every static instance of cad's manifest (the
    trays shut) as drawn, and as its box every fixed part of demo/components.json that is not one of those instances: placed on
    its own, or placed from a cad part it does not lie in (a tray's switch, 10 mm behind its plug; T-0222). And every air tube
    that rides nothing, at its own diameter (`tubes.fixed()`, T-0609)."""
    if not _OBST:
        import assembly
        from build123d import Shape
        manifest, solids = cad()
        out = []
        for inst in assembly.static_instances(manifest):
            room = manifest["parts"][inst["part"]].get("room_mm")
            if room:                                  # the track loop: wherever its moving run may lie while the cart is somewhere else (T-0406)
                s = B.box(*[room[0][k] for k in (0, 3, 1, 4, 2, 5)])
                for r in room[1:]:
                    s = s + B.box(r[0], r[3], r[1], r[4], r[2], r[5])
            else:
                s = _placed_solid(inst, manifest, solids)
            pieces = [(inst["id"], inst["part"], s)]
            if inst["part"] == "bin_tower_base":                      # the stem that bends is no part of what stands still for the plate
                stem = B._xhome.stem()
                pieces = [(inst["id"], inst["part"], s - stem), (f"{inst['id']}: X home stem", X_HOME_STEM, s & stem)]
            for tag, part, s in pieces:
                s = Shape.cast(s.wrapped)     # drop the boolean history, which does not pickle
                out.append((tag, part, s, B._bb(s)))
        for e in placed_components()["components"]:
            if not e.get("rides") and e["position_mm"] is not None and not in_its_instance(e):
                s = R.solid(_comp_box(e))
                out.append((e["id"], "components.json", s, B._bb(s)))
        out += [(p.name, p.part, p.solid, B._bb(p.solid)) for p in A.pieces(placed_components()["components"]) if not p.rides]
        out += [(t["id"], T.PART, s, B._bb(s)) for t in T.fixed(placed_components()["paths"]) for s in [T.solid(t["points_mm"], t["diameter_mm"])]]
        _OBST.extend(out)
    return _OBST


def _set_obstacles(obst: list) -> None:
    """Pool initializer: the obstacles come pickled from the parent, so no worker builds the manifest again."""
    _OBST[:] = obst


def _bbt(bx):
    return (bx[0], bx[2], bx[4], bx[1], bx[3], bx[5])


def probe(job: tuple) -> tuple:
    """(name, box, resting surface, parts it runs on, parts it is guided by) -> (overlaps [(id, mm³)], least clearance,
    id it is to). Clearance is None if nothing is near."""
    name, bx, rest, runs_on, guided = job
    near = [o for o in obstacles() if o[1] not in runs_on and R._near(_bbt(bx), o[3], NEAR)]
    if not near:
        return [], None, None
    body = R.solid(bx)
    resting_ = rest is not None
    raised = R.solid(bx[:4] + (max(bx[4], rest + REST), max(bx[5], rest + REST + 1e-3))) if resting_ else None
    hits, best = [], (math.inf, None)
    for tag, part, s, sb in near:
        gap = body.distance_to(s)                     # distance first: the overlap test is four times dearer
        if gap < 1e-6 and R._near(_bbt(bx), sb):
            vol = B._common(body, s)
            if vol > EPS_VOL:
                hits.append((tag, round(vol, 3)))
                best = min(best, (0.0, tag))
                continue
        if resting_:
            # resting on the surface is the purpose: measure from REST above it, to what stands beside and above
            gap = raised.distance_to(s)
            if gap >= REST - 1e-6:                    # may be the floor under the pile: measure without it
                window = B.box(bx[0] - NEAR, bx[1] + NEAR, bx[2] - NEAR, bx[3] + NEAR, rest + REST, bx[5] + NEAR)
                above = s & window
                if B._vol(above) < EPS_VOL:
                    continue
                gap = raised.distance_to(above)
        if part not in guided:
            best = min(best, (gap, tag))
    return hits, (None if best[0] == math.inf else best[0]), best[1]


# --- the check -------------------------------------------------------------------------------------------------
@dataclass
class Result:
    interferences: list = field(default_factory=list)     # (seg, body, part, mm³), not accepted
    accepted: list = field(default_factory=list)           # (seg, body, part, mm³, owner task) named in ACCEPTED
    closest: dict = field(default_factory=dict)            # class -> (clearance, body, part, seg label, source)
    per_envelope: dict = field(default_factory=dict)       # (class, body) -> (clearance, part, seg label, source)
    also: dict = field(default_factory=dict)               # (id(seg), body, part) -> idents inside the body's box that hit the part too
    segments: int = 0
    probes: int = 0
    seconds: float = 0.0

    def names(self, s: Seg, name: str, tag: str) -> list[str]:
        """What to call the moving side of a row: the box, then every other part inside it that hits the same thing."""
        return [name] + sorted(self.also.get((id(s), name, tag), ()))


def _jobs_for(seg: Seg, t0: float, t1: float, held: list | None = None) -> list[tuple]:
    rest = seg.rest
    return [(n, tuple(round(v, 4) for v in bx), rest if resting(n) else None,
             RUNS_ON.get(body_ident(n), ()), GUIDED.get(body_ident(n), ()))
            for n, bx in swept(seg, t0, t1, held).items()]


def check(segs: list[Seg], processes: int | None = None) -> Result:
    """Sweep every segment. Where a diagonal segment's swept box overlaps something, that body alone is refined: its
    halves are searched depth first, and the overlap counts only once a piece no longer than MIN_STEP still has it. So
    an overlap that is real along a whole move costs one descent, not every piece of it (T-0135)."""
    start = time.time()
    res = Result(segments=len(segs))
    cache: dict = {}
    # spawn, not fork: OpenCascade's threads do not survive a fork. The parent builds the manifest once and hands
    # every worker the obstacles, pickled.
    ctx = mp.get_context("spawn")
    n_proc = processes or os.cpu_count() or 1
    with ctx.Pool(n_proc, initializer=_set_obstacles, initargs=(obstacles(),)) as pool:
        def run(jobs):
            todo = list({j for j in jobs if j not in cache})
            for j, r in zip(todo, pool.map(probe, todo, chunksize=max(1, len(todo) // (8 * n_proc)))):
                cache[j] = r

        def note(s, j):
            gap, tag = cache[j][1], cache[j][2]
            if gap is None or body_ident(j[0]) in TOUCHES or (cache[j][0] and all((body_ident(j[0]), t) in ACCEPTED for t, _ in cache[j][0])):
                return                                # an accepted exception is listed on its own, not as a clearance
            key = (s.cls, j[0])
            if gap < res.per_envelope.get(key, (math.inf,))[0]:
                res.per_envelope[key] = (gap, tag, s.label, s.source)
            if gap < res.closest.get(s.cls, (math.inf,))[0]:
                res.closest[s.cls] = (gap, j[0], tag, s.label, s.source)

        def found(s, j):
            for tag, vol in cache[j][0]:
                owner = ACCEPTED.get((body_ident(j[0]), tag))
                if owner:
                    res.accepted.append((s, j[0], tag, vol, owner[0]))
                else:
                    res.interferences.append((s, j[0], tag, vol))

        def search(work, clear, hit, held=None):
            """`work`: {(segment number, body name): its job for the whole move}. Calls clear(s, n, j) for every box that
            touches nothing and hit(s, n, j) once for a body that does, on a piece it cannot cut any finer."""
            run(list(work.values()))
            stacks = {}                               # (segment, body) -> pieces (t0, t1) still to search, last first
            for (n, name), j in work.items():
                if not cache[j][0]:
                    clear(segs[n], n, j)
                elif diagonal(segs[n]) and length(segs[n]) > MIN_STEP:
                    stacks[(n, name)] = [(0.5, 1.0), (0.0, 0.5)]
                else:
                    hit(segs[n], n, j)
            while stacks:
                step = {}
                for (n, name), stack in stacks.items():
                    t0, t1 = stack.pop()
                    only = None if held is None else [held[name]]
                    step[(n, name)] = (t0, t1, next(j for j in _jobs_for(segs[n], t0, t1, only) if j[0] == name))
                run([j for _, _, j in step.values()])
                for (n, name), (t0, t1, j) in step.items():
                    s, stack = segs[n], stacks[(n, name)]
                    if cache[j][0]:
                        if (t1 - t0) * length(s) <= MIN_STEP:
                            hit(s, n, j)
                            stack.clear()
                        else:
                            tm = (t0 + t1) / 2
                            stack += [(tm, t1), (t0, tm)]
                    else:
                        clear(s, n, j)
                    if not stack:
                        del stacks[(n, name)]

        rows = []                                     # (segment number, body, parts it hits)

        def hit(s, n, j):
            found(s, j)
            note(s, j)
            rows.append((n, j[0], {tag for tag, _ in cache[j][0]}))

        search({(n, j[0]): j for n, s in enumerate(segs) for j in _jobs_for(s, 0.0, 1.0)}, lambda s, n, j: note(s, j), hit)
        # a box that hits stands for every part inside it: say which of them hit the same thing (T-0222)
        if rows:
            inside = {bd.name: bd.holds for bd in moving() if bd.holds}
            held = {h.name: h for hs in inside.values() for h in hs}
            work = {(n, j[0]): j for n, name, _ in rows if inside.get(name) for j in _jobs_for(segs[n], 0.0, 1.0, list(inside[name]))}
            own = {}                                  # (segment number, held body) -> the parts it hits itself
            search(work, lambda s, n, j: None, lambda s, n, j: own.setdefault((n, j[0]), {tag for tag, _ in cache[j][0]}), held)
            for n, name, tags in rows:
                for tag in tags:
                    names = {held[h.name].ident for h in inside.get(name, ()) if tag in own.get((n, h.name), ())} - {body_ident(name)}
                    if names:
                        res.also[(id(segs[n]), name, tag)] = names
    res.probes, res.seconds = len(cache), time.time() - start
    return res


def stale_exceptions(res: Result) -> list[tuple[str, str]]:
    """ACCEPTED entries the sweep no longer meets: the conflict is gone, so the entry must go too."""
    met = {(body_ident(n), t) for _, n, t, _, _ in res.accepted}
    return sorted(k for k in ACCEPTED if k not in met)


def failed(res: Result, full: bool = True) -> bool:
    """Interference not accepted; with `full` (the whole sweep) also an accepted exception that no longer happens, and a part
    left out of the sweep."""
    return bool(res.interferences) or (full and bool(stale_exceptions(res) or unaccounted()))


def op6(res: Result) -> str:
    """The order point's line OP-6 as this sweep sees it (ADR-0023), in one line; `meta/order_point.py` is the judge."""
    why = []
    if ACCEPTED:
        why.append(f"{len(ACCEPTED)} accepted exception{'' if len(ACCEPTED) == 1 else 's'} (owned by {', '.join(sorted({o for o, _ in ACCEPTED.values()}))})")
    if A.KNOWN:
        why.append(f"{len(A.KNOWN)} known misfit{'' if len(A.KNOWN) == 1 else 's'} of a bought part (owned by {', '.join(sorted({o for _, o, _ in A.KNOWN.values()}))})")
    if res.interferences:
        why.append(f"{len(res.interferences)} interferences")
    if undrawn():
        why.append(f"moving parts not drawn: {', '.join(undrawn())}")
    if unaccounted():
        why.append(f"left out of the sweep: {', '.join(unaccounted())}")
    if not bought_obstacles():
        why.append("no bought part stands as an obstacle")
    return ("**OP-6: not met.** " + "; ".join(why) + "." if why else
            f"**OP-6: nothing in this sweep stands against it.** The retriever is its drawn parts, {len(bought_obstacles())} bought parts stand "
            f"and {len(tube_obstacles())} fixed air tubes, no interference, no accepted exception. Not swept: the tubes on the retriever and in the chains, wires, cords and ties.")


def counts() -> dict:
    """What was moved and what stood, for collide.json and the report."""
    return {"moving_boxes": len(moving()), "moving_instances": len(moved_idents("manifest")), "moving_components": len(moved_idents("components")),
            "moving_boxes_from_manifest": sum(bd.source == "manifest" for bd in moving()),
            "obstacles": len(obstacles()), "bought_obstacles": len(bought_obstacles()), "tube_obstacles": len(tube_obstacles()), "accepted_exceptions": len(ACCEPTED)}


def report(res: Result, full: bool = True) -> list[str]:
    c = counts()
    lines = [f"Collision sweep (T-0081, T-0135): {res.segments} moves, {c['moving_boxes']} moving boxes ({c['moving_boxes_from_manifest']} from cad's "
             f"manifest, {c['moving_boxes'] - c['moving_boxes_from_manifest']} from demo/components.json) that hold {c['moving_instances']} instances of cad's and {c['moving_components']} bought parts the page places, and a held card, "
             f"{c['obstacles']} obstacles ({c['bought_obstacles']} of them bought parts, those the page places as their box and as bought; {c['tube_obstacles']} air tubes that stand still), {res.probes} distinct swept boxes, {res.seconds:.0f} s.", "",
             op6(res), ""]
    if full and unaccounted():
        lines += [f"**Left out of the sweep, or wrongly named in NOT_SWEPT: {k}**" for k in unaccounted()] + [""]
    if res.interferences:
        lines.append(f"**{len(res.interferences)} interferences** (the first 20):")
        for s, name, tag, vol in res.interferences[:20]:
            lines.append(f"- {' and '.join(res.names(s, name, tag))} hits {tag} by {vol} mm³ during {s.cls} move [{s.source}] {s.label}")
        lines.append("")
    if ACCEPTED:
        lines += ["Accepted exceptions (known conflicts, each owned by a task; `ACCEPTED` in collide.py):", "",
                  "| Moving | Obstacle | Owner | Moves that meet it | Worst overlap (mm³) | What |", "| --- | --- | --- | --- | --- | --- |"]
        for (ident, tag), (owner, what) in sorted(ACCEPTED.items()):
            mine = [a for a in res.accepted if (body_ident(a[1]), a[2]) == (ident, tag)]
            worst = max((a[3] for a in mine), default=0.0)
            others = sorted({x for a in mine for x in res.names(a[0], a[1], a[2])[1:]})
            lines.append(f"| {ident}{''.join(f', {x}' for x in others)} | {tag} | {owner} | {len(mine)} | {worst:g} | {what} |")
        lines.append("")
    if full and stale_exceptions(res):
        lines += [f"**Accepted exception no longer met, remove it from ACCEPTED: {k}**" for k in stale_exceptions(res)] + [""]
    if OUTSIDE:
        lines += ["Pieces of moving parts outside every envelope of retriever_envelope.py, swept as their own box: "
                  + ", ".join(f"{i} {tuple(round(v, 1) for v in bx)}" for i, bx in OUTSIDE), ""]
    lines += ["Smallest clearance per move class, smallest first; under each, the next envelopes in that class.", "",
              "| Move class | Clearance (mm) | Envelope | To | Move |", "| --- | --- | --- | --- | --- |"]
    for cls, (gap, name, tag, label, source) in sorted(res.closest.items(), key=lambda kv: kv[1][0]):
        lines.append(f"| **{cls}** | **{gap:.2f}** | {name} | {tag} | [{source}] {label} |")
        rest = sorted(((v, n) for (c, n), v in res.per_envelope.items() if c == cls and n != name), key=lambda kv: kv[0][0])
        for (g, t, l, src), n in rest[:TOP - 1]:
            lines.append(f"| | {g:.2f} | {n} | {t} | [{src}] {l} |")
    return lines


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--json", help="write the clearances and any interference here")
    ap.add_argument("--summary", help="append the report as markdown to this file (CI step summary)")
    ap.add_argument("--processes", type=int)
    args = ap.parse_args(argv)
    t0 = time.time()
    frames, _, _ = D.run_session()
    segs = from_trace(frames) + exhaustive()
    obstacles(), moving()                     # cad's manifest, built once here (about 30 s)
    setup = time.time() - t0
    t1 = time.time()
    bought = A.check(sys.modules[__name__])
    stood = time.time() - t1
    t1 = time.time()
    tubes = T.check(sys.modules[__name__])
    laid = time.time() - t1
    res = check(segs, args.processes)
    lines = A.report(bought) + T.report(tubes) + report(res) + ["", f"Setting the bought parts against what stands took {stood:.0f} s, the tubes {laid:.0f} s.", f"Building the manifest and the moves took {setup:.0f} s before the sweep."]
    print("\n".join(lines))
    if args.summary:
        with open(args.summary, "a") as fh:
            fh.write("\n".join(lines) + "\n")
    if args.json:
        Path(args.json).write_text(json.dumps({
            "moves": res.segments, "distinct_boxes": res.probes, "seconds": round(res.seconds, 1),
            "trace_moves": sum(s.source == "trace" for s in segs), "setup_seconds": round(setup, 1), "lift_trip_mm": round(LIFT_TRIP, 3),
            "moving_bodies": [{"name": bd.name, "id": bd.ident, "group": bd.group, "source": bd.source, "box_at_reference_pose": bd.box,
                               "holds": [h.name for h in bd.holds]}
                              for bd in moving()],
            # the fields meta/order_point.py reads for OP-6 are drawn_retriever, bought_obstacles, interferences and accepted (T-0215), and
            # as_bought (T-0567), where a misfit an open task owns (as_bought.py KNOWN) keeps OP-6 not met while this job stays green
            "obstacles": len(obstacles()), "bought_obstacles": len(bought_obstacles()), "bought_obstacle_ids": bought_obstacles(),
            "drawn_retriever": not undrawn() and not unaccounted(), "undrawn": undrawn(),
            "counts": counts(), "not_swept": NOT_SWEPT, "tube_obstacle_ids": tube_obstacles(), "unaccounted": unaccounted(), "op6": op6(res).replace("*", ""),
            "as_bought": {**bought, "seconds": round(stood, 1)},      # the real shapes where they stand (T-0554); in the moves they are bodies and obstacles like any other
            "tubes": {**tubes, "seconds": round(laid, 1)},            # the air tubes where they stand (T-0564); in the moves they are obstacles (T-0609)
            "accepted_exceptions": [{"moving": m, "obstacle": o, "owner": t, "what": w} for (m, o), (t, w) in sorted(ACCEPTED.items())],
            "outside_envelopes": [{"id": i, "box": bx} for i, bx in OUTSIDE],
            "accepted": [{"envelope": n, "also": res.names(s, n, t)[1:], "part": t, "mm3": v, "class": s.cls, "move": s.label, "source": s.source, "owner": o}
                         for s, n, t, v, o in res.accepted],
            "stale_exceptions": [list(k) for k in stale_exceptions(res)],
            "interferences": [{"envelope": n, "also": res.names(s, n, t)[1:], "part": t, "mm3": v, "class": s.cls, "move": s.label, "source": s.source} for s, n, t, v in res.interferences],
            "closest_by_class": {c: {"mm": round(g, 3), "envelope": n, "to": t, "move": l, "source": src}
                                 for c, (g, n, t, l, src) in sorted(res.closest.items(), key=lambda kv: kv[1][0])},
            "closest_by_class_and_envelope": [{"class": c, "envelope": n, "mm": round(g, 3), "to": t, "move": l, "source": src}
                                              for (c, n), (g, t, l, src) in sorted(res.per_envelope.items(), key=lambda kv: (kv[0][0], kv[1][0]))],
        }, indent=1))
    return 1 if failed(res) or A.bad(bought) or T.bad(tubes) else 0


if __name__ == "__main__":
    sys.exit(main())
