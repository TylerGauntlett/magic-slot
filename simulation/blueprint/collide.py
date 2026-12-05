#!/usr/bin/env python3
"""Prove the replay is possible: sweep the retriever through every move and fail on any interference (T-0081).

ADR-0017 decision 2.2. The demo replays what the twin does; this file checks that the machine as `cad/` draws it
could do it. It takes the retriever's geometry from `cad/parts/retriever_envelope.py` (T-0068: cart, mast, lift
carriage, beam, head and a held card, each an envelope box the real part must stay inside) and the static parts
from `bin_shell.wall_assembly()` (all 51 printed pieces of the MVP) plus the two bought 2020 rails. It moves the
retriever through two sets of moves:

  * **trace**: every motion command of the demo session (`demo/build.py`, the frames the page replays), with the
    poses the twin reports, the stack heights it touches and whether a card is on the cup;
  * **exhaustive**: from every grid position on one level to every grid position on the other (by way of the well,
    as the firmware's `_GOTO` does), with and without a card; down to the floor and back at every pocket and tray;
    the release press at every tray; `HOME` from every position, up and down.

A move is swept, not sampled: each envelope's box at the start and at the end of a straight segment is joined into
one box, which contains every position in between. A move along one axis is then exact; a diagonal move (track
and reach together) gives a larger box, and only if that box touches something is the segment cut in halves, down
to 1 mm, before an interference is reported. So nothing is missed and nothing is reported that a finer sweep clears.

Interference is overlapping volume (above 0.001 mm³) between a swept envelope and a static part. Contact by design
is not interference: the track wheels run on the track rail, and the head and a held card come to rest on what is
in a pocket (their clearance is then measured from 1 mm above the resting surface, as T-0068 does). No dynamics,
no contact physics (ADR-0017 decision 4).

The static parts are cad's drawn shell and rails only. The bought parts in `demo/components.json` are not
obstacles yet: their positions are concept placeholders that disagree with cad's manifest (T-0110).

    python3 simulation/blueprint/collide.py            # both sets, prints clearance per move class
    python3 simulation/blueprint/collide.py --json out.json --summary "$GITHUB_STEP_SUMMARY"

Exits 1 on any interference. Needs build123d (cad/requirements.txt).
"""
from __future__ import annotations

import argparse
import json
import math
import multiprocessing as mp
import os
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for sub in ("cad/parts", "demo", "simulation/twin"):
    if str(ROOT / sub) not in sys.path:
        sys.path.insert(0, str(ROOT / sub))

import retriever_envelope as R   # noqa: E402  the retriever's envelopes and the shell (T-0068)
import movetime as M             # noqa: E402  the twin's travel path, with the carried-card rule (T-0123)

B, P = R.B, R.P
CLASSES = ("travel", "plunge", "level change", "tray release", "home")
EPS_VOL = 1e-3        # mm³: overlap above this is interference
MIN_STEP = 1.0        # mm: a diagonal segment is cut no finer than this before an overlap is reported
NEAR = R.NEAR         # mm: clearance is measured to every part whose bounding box comes this close
REST = R.REST         # mm: resting on a surface, clearance is measured from this far above it
RUNS_ON = {"track wheels, front": "track rail", "track wheels, rear": "track rail"}   # not checked at all: they roll on it (as T-0068)
GUIDED = {"top follower": "top guide rail"}   # checked for overlap, but runs in the slot by design: no clearance reported
TOP = 4               # envelopes listed per move class in the report
RESTS = ("head", "held card")    # envelopes that come to rest on a card or a floor at the bottom of a plunge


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
    """Where the lift's upward home switch trips (machine.cfg): `trip` over travel height; in the well, the top level's."""
    lv = R.NZ - 1 if abs(x - R.X_WELL) < 1e-6 else level
    return R.b_travel(lv) + R.TRIP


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
        else:
            out.append(Seg("travel", f"{label}: to the well" if abs(xb - R.X_WELL) < 1e-9 else f"{label}: along the rear row (travel rule)", a, b, card, source=source))
    return out


def plunge(label: str, x: float, y: float, lv: int, b_low: float, surface: float, card: bool, source: str) -> list[Seg]:
    top, low = Pose(x, y, R.b_travel(lv)), Pose(x, y, b_low)
    return [Seg("plunge", f"{label}: down", top, low, card, surface, source=source),
            Seg("plunge", f"{label}: up", low, top, card, surface, source=source)]


def home(label: str, x: float, y: float, lv: int, b: float, card: bool, source: str, rest: float | None = None) -> list[Seg]:
    """HOME (machine.cfg [homing_override]): lift up to the switch, back down `trip`, head home, track home, then up the tower."""
    ceil, tr = ceiling_b(lv, x), R.b_travel(lv) if abs(x - R.X_WELL) > 1e-6 else R.b_travel(R.NZ - 1)
    top = R.b_travel(R.NZ - 1)
    segs = [Seg("home", f"{label}: lift up to its switch", Pose(x, y, b), Pose(x, y, ceil), card, rest, source=source),
            Seg("home", f"{label}: back down to travel height", Pose(x, y, ceil), Pose(x, y, tr), card, source=source),
            Seg("home", f"{label}: head home", Pose(x, y, tr), Pose(x, Y_HOME, tr), card, source=source),
            Seg("home", f"{label}: track home", Pose(x, Y_HOME, tr), Pose(R.X_WELL, Y_HOME, tr), card, source=source),
            Seg("home", f"{label}: up the tower to its switch", Pose(R.X_WELL, Y_HOME, tr), Pose(R.X_WELL, Y_HOME, top + R.TRIP), card, source=source),
            Seg("home", f"{label}: back down to the top level", Pose(R.X_WELL, Y_HOME, top + R.TRIP), Pose(R.X_WELL, Y_HOME, top), card, source=source)]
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
    """Every position from every position on the other level, the floor of every pocket and tray, every press, every HOME."""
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
    for t in pos:
        if t["tray"]:
            segs += press(f"release of {t['name']}", t["x"], t["y"], t["level"], "exhaustive")
    return segs


def press(label: str, x: float, y: float, lv: int, source: str) -> list[Seg]:
    """TRAY_RELEASE's press: the lift goes down 1.5 mm with no card held (ADR-0016, trays) and back."""
    top, low = Pose(x, y, R.b_travel(lv)), Pose(x, y, R.b_travel(lv) - R.TRIP)
    return [Seg("tray release", f"{label}: press", top, low, False, source=source),
            Seg("tray release", f"{label}: let go", low, top, False, source=source)]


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
        elif op in ("park", "goto_pocket", "goto_station", "tray_release"):
            # the corners the twin itself travelled (frame "path", T-0123), the travel rule included
            path = [(x_bin(px), y_bin(py), pl) for px, py, pl in f["path"]]
            assert abs(path[0][0] - x) < 1e-6 and abs(path[0][1] - y) < 1e-6 and path[0][2] == lv, f"{label}: the twin's path starts elsewhere"
            segs += segs_along("travel", label, path, held, "trace")
            x, y, lv, b = tx, ty, pose["level"], R.b_travel(pose["level"])
            if op == "tray_release":
                assert not held, f"{label}: the release is pressed with a card on the cup"
                segs += press(label, x, y, lv, "trace")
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


# --- the retriever at a pose -----------------------------------------------------------------------------------
ARM_RETRACTED = R.D - R.ROW_FRONT + 40.0   # 185.5: ADR-0016's arm, front-row reach plus 40 held in its bearing [assumed there]


def bodies(p: Pose, card: bool, rest: float | None, variant: str) -> dict[str, tuple]:
    """Every envelope at one pose, as boxes (x0, x1, y0, y1, z0, z1). Head and card stop on `rest` (their switch trips)."""
    out = {name: bx for name, _, bx in R.retriever(p.x, p.b, p.y, card=card)}
    lip = p.b - R.HEAD_DROP
    if card:
        z0 = lip - R.CARD_T if rest is None else max(lip - R.CARD_T, rest)
        c = out["held card"]
        out["held card"] = (c[0], c[1], c[2], c[3], z0, z0 + R.CARD_T)
        lip = z0 + R.CARD_T
    elif rest is not None:
        lip = max(lip, rest)
    h = out["head"]
    out["head"] = (h[0], h[1], h[2], h[3], lip, p.b)
    if variant == "adr0015":           # no fixed beam: the arm is pulled back behind the cup, into the corridor
        del out["beam band"], out["beam root clamp"]
        out["retracted arm"] = (p.x - 10.0, p.x + 10.0, p.y - R.HEAD_HALF, p.y - R.HEAD_HALF + ARM_RETRACTED, p.b, p.b + R.BAND)
        if card:                       # a held card turned so its short side runs across the corridor
            c = out["held card"]
            out["held card"] = (p.x - R.CARD_L / 2, p.x + R.CARD_L / 2, p.y - R.CARD_W / 2, p.y + R.CARD_W / 2, c[4], c[5])
    return out


def join(a: tuple, b: tuple) -> tuple:
    return (min(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), max(a[3], b[3]), min(a[4], b[4]), max(a[5], b[5]))


def swept(seg: Seg, t0: float = 0.0, t1: float = 1.0) -> dict[str, tuple]:
    """Each envelope's swept box over the part of `seg` from fraction t0 to t1."""
    def at(t):
        return Pose(*(u + (v - u) * t for u, v in ((seg.a.x, seg.b.x), (seg.a.y, seg.b.y), (seg.a.b, seg.b.b))))
    ba, bb = bodies(at(t0), seg.card, seg.rest, seg.variant), bodies(at(t1), seg.card, seg.rest, seg.variant)
    return {n: join(ba[n], bb[n]) for n in ba}


def diagonal(seg: Seg) -> bool:
    d = [abs(u - v) > 1e-9 for u, v in ((seg.a.x, seg.b.x), (seg.a.y, seg.b.y), (seg.a.b, seg.b.b))]
    return sum(d) > 1


def length(seg: Seg) -> float:
    return math.dist((seg.a.x, seg.a.y, seg.a.b), (seg.b.x, seg.b.y, seg.b.b))


# --- the static parts and the geometry tests (run in worker processes) -----------------------------------------
_OBST: list = []


def obstacles() -> list:
    """cad's 51 printed pieces of the MVP and the two bought rails, each as (tag, kind, solid, bounding box)."""
    if not _OBST:
        out = [(tag, piece, s, B._bb(s)) for tag, piece, s in B.wall_assembly()]
        top, track = R.rail(R.MAST_Y, R.NZ * R.H, -1), R.rail(R.TRACK_Y, R.TRACK_TOP - R.RAIL, 1)
        out += [("top guide rail", "rail", top, B._bb(top)), ("track rail", "rail", track, B._bb(track))]
        _OBST.extend(out)
    return _OBST


def _bbt(bx):
    return (bx[0], bx[2], bx[4], bx[1], bx[3], bx[5])


def probe(job: tuple) -> tuple:
    """(name, box, resting surface) -> (overlaps [(tag, mm³)], least clearance, tag it is to). Clearance is None if nothing is near."""
    name, bx, rest = job
    near = [o for o in obstacles() if RUNS_ON.get(name) != o[0] and R._near(_bbt(bx), o[3], NEAR)]
    if not near:
        return [], None, None
    body = R.solid(bx)
    resting = rest is not None and name in RESTS
    raised = R.solid(bx[:4] + (max(bx[4], rest + REST), bx[5])) if resting else None
    hits, best = [], (math.inf, None)
    for tag, piece, s, sb in near:
        gap = body.distance_to(s)                     # distance first: the overlap test is four times dearer
        if gap < 1e-6 and R._near(_bbt(bx), sb):
            vol = B._common(body, s)
            if vol > EPS_VOL:
                hits.append((tag, round(vol, 3)))
                best = min(best, (0.0, tag))
                continue
        if resting:
            # resting on the surface is the purpose: measure from REST above it, to what stands beside and above
            gap = raised.distance_to(s)
            if gap >= REST - 1e-6:                    # may be the floor under the pile: measure without it
                window = B.box(bx[0] - NEAR, bx[1] + NEAR, bx[2] - NEAR, bx[3] + NEAR, rest + REST, bx[5] + NEAR)
                above = s & window
                if B._vol(above) < EPS_VOL:
                    continue
                gap = raised.distance_to(above)
        if GUIDED.get(name) != tag:
            best = min(best, (gap, tag))
    return hits, (None if best[0] == math.inf else best[0]), best[1]


# --- the check -------------------------------------------------------------------------------------------------
@dataclass
class Result:
    interferences: list = field(default_factory=list)     # (seg, envelope, part, mm³)
    closest: dict = field(default_factory=dict)            # class -> (clearance, envelope, part, seg label, source)
    per_envelope: dict = field(default_factory=dict)       # (class, envelope) -> (clearance, part, seg label, source)
    segments: int = 0
    probes: int = 0
    seconds: float = 0.0


def _jobs_for(seg: Seg, t0: float, t1: float) -> list[tuple]:
    rest = seg.rest
    return [(n, tuple(round(v, 4) for v in bx), rest if n in RESTS else None) for n, bx in swept(seg, t0, t1).items()]


def check(segs: list[Seg], processes: int | None = None) -> Result:
    """Sweep every segment; refine diagonal ones where the joined box overlaps something."""
    start = time.time()
    res = Result(segments=len(segs))
    cache: dict = {}
    # spawn, not fork: OpenCascade's threads do not survive a fork. Each worker builds the shell once (about 6 s).
    ctx = mp.get_context("spawn")
    with ctx.Pool(processes or os.cpu_count(), initializer=obstacles) as pool:
        def run(jobs):
            todo = list({j for j in jobs if j not in cache})
            for j, r in zip(todo, pool.map(probe, todo, chunksize=max(1, len(todo) // (8 * (processes or os.cpu_count() or 1))))):
                cache[j] = r
        pieces = [(s, 0.0, 1.0) for s in segs]
        while pieces:
            run([j for s, t0, t1 in pieces for j in _jobs_for(s, t0, t1)])
            nxt = []
            for s, t0, t1 in pieces:
                jobs = _jobs_for(s, t0, t1)
                hit = [(j[0], tag, vol) for j in jobs for tag, vol in cache[j][0]]
                if hit and diagonal(s) and (t1 - t0) * length(s) > MIN_STEP:
                    tm = (t0 + t1) / 2
                    nxt += [(s, t0, tm), (s, tm, t1)]
                    continue
                for name, tag, vol in hit:
                    res.interferences.append((s, name, tag, vol))
                for j in jobs:
                    gap, tag = cache[j][1], cache[j][2]
                    if gap is None:
                        continue
                    key = (s.cls, j[0])
                    if gap < res.per_envelope.get(key, (math.inf,))[0]:
                        res.per_envelope[key] = (gap, tag, s.label, s.source)
                    if gap < res.closest.get(s.cls, (math.inf,))[0]:
                        res.closest[s.cls] = (gap, j[0], tag, s.label, s.source)
            pieces = nxt
    res.probes, res.seconds = len(cache), time.time() - start
    return res


def report(res: Result) -> list[str]:
    lines = [f"Collision sweep (T-0081): {res.segments} moves, {res.probes} distinct swept boxes, {res.seconds:.0f} s.", ""]
    if res.interferences:
        lines.append(f"**{len(res.interferences)} interferences** (the first 20):")
        for s, name, tag, vol in res.interferences[:20]:
            lines.append(f"- {name} hits {tag} by {vol} mm³ during {s.cls} move [{s.source}] {s.label}")
        lines.append("")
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
    import build
    frames, _, _ = build.run_session()
    segs = from_trace(frames) + exhaustive()
    res = check(segs, args.processes)
    lines = report(res)
    print("\n".join(lines))
    if args.summary:
        with open(args.summary, "a") as fh:
            fh.write("\n".join(lines) + "\n")
    if args.json:
        Path(args.json).write_text(json.dumps({
            "moves": res.segments, "distinct_boxes": res.probes, "seconds": round(res.seconds, 1),
            "trace_moves": sum(s.source == "trace" for s in segs),
            "interferences": [{"envelope": n, "part": t, "mm3": v, "class": s.cls, "move": s.label, "source": s.source} for s, n, t, v in res.interferences],
            "closest_by_class": {c: {"mm": round(g, 3), "envelope": n, "to": t, "move": l, "source": src}
                                 for c, (g, n, t, l, src) in sorted(res.closest.items(), key=lambda kv: kv[1][0])},
            "closest_by_class_and_envelope": [{"class": c, "envelope": n, "mm": round(g, 3), "to": t, "move": l, "source": src}
                                              for (c, n), (g, t, l, src) in sorted(res.per_envelope.items(), key=lambda kv: (kv[0][0], kv[1][0]))],
        }, indent=1))
    return 1 if res.interferences else 0


if __name__ == "__main__":
    sys.exit(main())
