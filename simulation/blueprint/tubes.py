"""The air tubes and the wires that stand still, set against what cad draws, and the tubes' bends against what the maker allows (T-0564, T-0610; ADR-0017,
ADR-0026).

Both tubes at the valve ran through ribs of the board deck and no check saw it: `demo/build.py --check` compares parts, and the sweep in
`collide.py` took parts only. Here every run of kind `tube` in `demo/components.json` that rides nothing is made solid at
its own diameter and held to three things:

  * **its way**: against every solid cad draws, printed and bought, and every model of `as_bought.py`. What rides is taken at the reference
    pose and a cable chain as the room it rolls in; that the moving retriever clears them is the sweep's to say, where the same solids
    stand as obstacles (`collide.obstacles()`, T-0609);
  * **its ends**: the part a tube is pushed into (`connects_to`) may share `END_VOL` with it, the edge of an end drawn a little off square;
  * **its bends**: `least_bend()` against the least radius its maker gives (`RADIUS`). A tube whose maker gives none may only be straight.

Anything else fails unless `KNOWN` lists it with its owner and its reason; an entry nothing meets any more fails too. Tubes are not set against
each other. The tubes on the retriever and in the chains are not checked here and are in no sweep: `ELSEWHERE` names each and who looks at it, and one it does not
name fails, so a new tube is never silently left out.

The wires and cords that stand still are held to the first two (`wires()`, T-0610): six of them ran through a printed piece. Each is a round of its
drawn diameter, a pair as one. This file holds all their ways; `lanes/elec/scripts/cable_runs.py` holds none of them against a part, but says how
long each is cut and how many wires a channel takes. Their bends are not checked, because no cable's least radius has been read, and they
are not set against each other. The wires on the retriever and in the chains are left out and counted by name in the report.

`collide.py` runs this in the `collide` job of `demo` (it needs build123d, which `demo / build` does not install).
"""
from __future__ import annotations

import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PART = "air tube"  # what an obstacle of the sweep that is one of these tubes carries where cad's carry their part's name
END_VOL = 0.5      # mm3 [assumed design value]: a 4 mm end 3 degrees off square dips about 0.1 into the mouth it stands at
OFF_LINE = 0.5     # mm [assumed design value]: how far the real tube may lie from its drawn corner; TUBE_AIR of lanes/mech/base_layout.py

# register row -> where its least bend radius is stated, with its tag: that one line, read and not copied
RADIUS = {"S-011": ("lanes/mech/base_layout.py", "TUBE_BEND")}

# (tube, what it shares volume with) -> (most mm3, owner, why)
KNOWN = {
    ("t-pump-sleeve", "pump: body"): (52.0, "B-002", "the soft sleeve goes over the pump's port and is drawn as a full round, not as a pipe; 51.3. The port is 4 mm by the maker's drawing (T-0566); B-002 step 1 measures it"),
}

# every tube that moves, or lies in a chain -> who looks at it
ELSEWHERE = {
    "w-loop-track": "in the track chain: cad/parts/_loops.py check(), the chain's radius against the tube's",
    "w-way-cart": "lanes/elec/scripts/cable_runs.py WAY, in `elec cables`: its way against cad's parts; drawn with square corners",
    "w-loop-mast": "in the mast chain: cad/parts/_loops.py check()",
    "w-way-lift": "lanes/elec/scripts/cable_runs.py LIFT_WAY, in `elec cables`; drawn with square corners",
    "w-loop-beam": "cad/parts/_head_tube.py, cad/tests/test_head_tube.py: its way and its bends, at rest and with the plunger risen",
}


def fixed(paths: list[dict]) -> list[dict]:
    return [p for p in paths if p["kind"] == "tube" and not p["rides"] and not p["tail"]]


def wires(paths: list[dict]) -> list[dict]:
    """The wires and cords that stand still. A chain's own feed is drawn with the chain (`tail`) and a belt is no wire."""
    return [p for p in paths if p["kind"] in ("wire", "cord") and not p["rides"] and not p["tail"]]


def others(paths: list[dict]) -> list[str]:
    """The runs that are or carry an air tube and are not in `fixed()`."""
    mine = {p["id"] for p in fixed(paths)}
    return [p["id"] for p in paths if p["id"] not in mine and (p["kind"] == "tube" or p["bom_id"] in RADIUS or any("tube" in c for c in p["carries"]))]


def radius(bom_id: str) -> tuple[float, str] | None:
    """(mm, its evidence tag) from the one line that states it, or None where no maker's figure has been read."""
    if bom_id not in RADIUS:
        return None
    file, name = RADIUS[bom_id]
    m = re.search(rf"^{name} = ([\d.]+)\s*#.*?(\[(?:verified|measured|assumed)[^\]]*\])", (ROOT / file).read_text(), re.M)
    if not m:
        raise ValueError(f"{file}: no line `{name} = <mm>  # ... [tag]`")
    return float(m.group(1)), m.group(2)


def least_bend(points: list) -> float:
    """The tightest bend a run drawn as points asks for (mm), inf if straight. At each point: the largest arc that touches both sides, by half
    a side's length (all of it at an end of the run), and passes the point within OFF_LINE. So a bend drawn in steps reads as its own
    radius, and a corner drawn as one point fails however long its sides are: there the tube would not lie where it is drawn."""
    out, last = math.inf, len(points) - 2
    for i in range(last):
        u, v = ([q - p for p, q in zip(points[i + k], points[i + k + 1])] for k in (0, 1))
        lu, lv = math.hypot(*u), math.hypot(*v)
        half = math.acos(max(-1.0, min(1.0, sum(a * b for a, b in zip(u, v)) / (lu * lv)))) / 2
        if half > 1e-4:
            room = min(lu if i == 0 else lu / 2, lv if i == last - 1 else lv / 2)
            out = min(out, room / math.tan(half), OFF_LINE / (1 / math.cos(half) - 1) if half < 1.57 else 0.0)
    return out


def solid(points: list, d: float):
    """The run at its own diameter: a cylinder a stretch and a ball at each joint, but none so near an end that it would stand out of it."""
    from build123d import Align, Cylinder, Plane, Pos, Shape, Sphere
    s = None
    for a, b in zip(points, points[1:]):
        way = tuple(q - p for p, q in zip(a, b))
        rod = Plane(origin=tuple(a), z_dir=way) * Cylinder(d / 2, math.hypot(*way), align=(Align.CENTER, Align.CENTER, Align.MIN))
        s = rod if s is None else s + rod
    for p in points[1:-1]:
        if min(math.dist(p, points[0]), math.dist(p, points[-1])) >= d / 2:
            s = s + Pos(*p) * Sphere(d / 2)
    if not s.is_valid or len(s.solids()) != 1:                # a broken solid shares no volume with anything: never let it pass as clear
        raise ValueError(f"the run from {points[0]} to {points[-1]} does not make one sound solid")
    return Shape.cast(s.wrapped)


def line(run: dict) -> list:
    """A run's points, back to the first one where it is a closed coil."""
    return run["points_mm"] + run["points_mm"][:1] * bool(run.get("closed"))


_MET: dict = {}      # what each run meets, by its line: the parts stand still, and the tests ask for the same runs again


def crossings(C, tubes: list[dict]) -> list[dict]:
    """Every part a tube or a wire shares volume with, its own ends' mouths left out."""
    import as_bought as A
    stands = [(c[0], c[0], c[2], c[3]) for c in A._cads(C)]
    stands += [(p.name, p.ident, p.solid, p.box) for p in A.pieces(C.placed_components()["components"])]
    out = []
    for t in tubes:
        key = (t["id"], str(line(t)), t["diameter_mm"], *t["connects_to"])
        if key in _MET:
            out += _MET[key]
            continue
        s, first = solid(line(t), t["diameter_mm"]), len(out)
        box = A._box(s)
        for name, ident, other, obox in stands:
            v = A._meet(C, s, box, other, obox)
            if v and not (ident in t["connects_to"] and v <= END_VOL):
                out.append({"tube": t["id"], "meets": name, "mm3": round(v, 2)})
        _MET[key] = out[first:]
    return out


def bends(tubes: list[dict]) -> list[dict]:
    out = []
    for t in tubes:
        r, got = radius(t["bom_id"]), least_bend(t["points_mm"])
        out.append({"tube": t["id"], "bom_id": t["bom_id"], "least_mm": None if got == math.inf else round(got, 2), "allowed_mm": r and r[0], "tag": r and r[1],
                    "ok": got == math.inf or (r is not None and got >= r[0])})
    return out


def check(C, paths: list[dict] | None = None) -> dict:
    """The whole answer, as collide.json carries it under `tubes`. `paths` in place of the page's own (a planted fault)."""
    paths = C.placed_components()["paths"] if paths is None else paths
    mine, rest, still = fixed(paths), others(paths), wires(paths)
    got = crossings(C, mine + still)
    allowed = [h for h in got if h["mm3"] <= KNOWN.get((h["tube"], h["meets"]), (0.0,))[0]]
    met = {(h["tube"], h["meets"]) for h in got}
    return {"checked": [t["id"] for t in mine], "wires": [w["id"] for w in still],
            "wires_not_checked": [p["id"] for p in paths if p["kind"] in ("wire", "cord") and p not in still], "crossings": [h for h in got if h not in allowed],
            "allowed": [{**h, "at_most_mm3": k[0], "owner": k[1], "why": k[2]} for h in allowed for k in [KNOWN[h["tube"], h["meets"]]]],
            "bends": bends(mine), "not_checked": {i: ELSEWHERE[i] for i in rest if i in ELSEWHERE},
            "unnamed": [i for i in rest if i not in ELSEWHERE],
            "stale": [" / ".join(k) for k in KNOWN if k not in met] + [i for i in ELSEWHERE if i not in rest]}


def bad(a: dict) -> bool:
    return bool(a["crossings"] or a["unnamed"] or a["stale"] or not a["checked"] or not a["wires"] or any(not b["ok"] for b in a["bends"]))


def report(a: dict) -> list[str]:
    tight = [b for b in a["bends"] if not b["ok"]]
    through = {True: [h for h in a["crossings"] if h["tube"] in a["wires"]], False: [h for h in a["crossings"] if h["tube"] not in a["wires"]]}
    out = [f"**Air tubes that stand still: {len(a['checked'])} checked, {len(through[False])} crossing{'' if len(through[False]) == 1 else 's'}, "
           f"{len(tight)} bent too tight.** Each at its own diameter against everything cad draws and every bought part's model, the retriever at its reference pose; the sweep below takes them as obstacles to every move.", ""]
    out += [f"- **{h['tube']} runs through {h['meets']}**: {h['mm3']} mm³" for h in through[False]]
    for b in a["bends"]:
        least = "straight" if b["least_mm"] is None else f"tightest bend {b['least_mm']} mm"
        rule = f"allowed {b['allowed_mm']:g} {b['tag']}" if b["allowed_mm"] else f"no least radius read for {b['bom_id']}, so it may only be straight"
        out.append(f"- {b['tube']}: {least}; {rule}" + ("" if b["ok"] else " **TOO TIGHT, or a corner drawn as one point**"))
    out += [f"- allowed: {h['tube']} and {h['meets']}, {h['mm3']} of at most {h['at_most_mm3']:g} mm³; {h['owner']}: {h['why']}" for h in a["allowed"]]
    out += [f"- an entry of KNOWN or ELSEWHERE that nothing meets any more, take it out: {k}" for k in a["stale"]]
    out += [f"- **{i}: a tube that is neither checked here nor named in ELSEWHERE**" for i in a["unnamed"]]
    return out + [f"- not checked here: {i}: {who}" for i, who in a["not_checked"].items()] + [
        "", f"**Wires and cords that stand still: {len(a['wires'])} checked, {len(through[True])} crossing{'' if len(through[True]) == 1 else 's'}; no bend is checked.** "
        "Each at its drawn diameter, a pair as one round, against the same. No cable's least bend radius has been read, so none is held to one.", ""] + [
        f"- **{h['tube']} runs through {h['meets']}**: {h['mm3']} mm³" for h in through[True]] + [
        f"- not checked here, on the retriever: {', '.join(a['wires_not_checked'])}", ""]
