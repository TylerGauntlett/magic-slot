"""The bought parts at the shape that is bought, not as the box their seat keeps (T-0554; ADR-0026, ADR-0023 OP-6).

`collide.py` swept every bought part that only `demo/components.json` places as its box. A part larger than its box passed: the
lights regulator is 58.4 mm deep over its rail feet and its seat took 54.5 (T-0535, T-0552). This file puts each model of
`cad/bought/` where `demo/components.json` stands it, one solid per body, and checks it twice:

  * **through every move**: `collide.obstacles()` and `collide.moving()` take these solids in beside the boxes (the box stays, so
    nothing that was held before is let go), and the sweep goes over both;
  * **where it stands** (`check()`): each against every solid cad draws, printed and bought, those that move at the reference pose
    included, and against every other model. Then the three motions the sweep has no word for, because both sides ride: the lift
    along the mast, the head along the beam, and the plunger's rise in the head (0, the trip and the hard stop).

Interference is shared volume above `collide.EPS_VOL`. Three tables say what may share volume, each entry with its owner and its
reason; anything else fails, more than an entry's limit fails, and so does an entry nothing meets any more:

  * `PRESSES`  a switch's lever and what presses it: contact is what the switch is for. The files that draw the pair check it;
  * `THREADS`  a screw thread in its hole, both drawn as plain cylinders;
  * `KNOWN`    a real misfit, owned by an open task.

A pass is a pass on the sizes as read. `rests_on()` names the bought parts still drawn as a box, and the models with an outer size
nobody has read (`[assumed]`), so that OP-6 can say what it rests on. Wires, ties and the air tubes that ride the retriever or
lie in a chain are in no sweep (ICD-02 section 7). The air tubes that stand still are obstacles in it (T-0609), and `tubes.py` sets them
against what is drawn.
What cad's own manifest draws of the bought parts (motors, rails, wheels, screen ...) is swept as its solid already, and set
against its standing neighbours by `cad/assembly.py --check`.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PREFIX = "as bought:"      # an obstacle of this file carries `as bought:<component>:<body>` where cad's carry their part's name

# (component, body) -> (what presses it, who checks the pair). A trailing * matches any ending.
PRESSES = {
    ("x-home-switch", "lever"): (("track_cart",), "cad/parts/_xhome.py check()"),
    ("y-home-switch", "lever"): (("pick_head_mount",), "lanes/mech/section_check.py, block T-0417"),
    ("cup-switch", "lever"): (("pick_head_plunger",), "cad/parts/pick_head.py verify()"),
    ("tray-switch-*", "lever"): (("tray_nose*",), "cad/parts/bin_shell.py seated_switch() and its checks"),
}
_THREAD = "a thread in its hole, both drawn as plain cylinders"
# (component, body, what it shares volume with) -> (most mm3, owner, why)
THREADS = {
    ("cup", "nipple", "pick_head_plunger"): (29.0, "cad", f"{_THREAD}: M5, 5 mm long, in a 4.2 mm bore: 28.9 when all of it is in, 23.1 until T-0557"),
    ("cup-fitting", "body", "pick_head_plunger"): (18.0, "cad", f"{_THREAD}: M5, cut into the print"),
    ("valve", "metal", "valve_screw*"): (16.0, "cad", f"{_THREAD}: #6-32"),
    ("valve-fitting-*", "body", "valve: metal"): (16.0, "demo", f"{_THREAD}: #10-32"),
}
# The pull request that clears a misfit takes its line out here: an entry nothing meets fails, and so does one whose task is done.
KNOWN: dict[tuple[str, str, str], tuple[float, str, str]] = {}      # empty since T-0557 cleared the cup fitting's button
HELPERS = {"kq2": "what the three SMC fittings share; no part of its own"}      # modules of cad/bought/ that are no part

# Models whose only [assumed] words are about something inside their outline: not named by rests_on().
INSIDE = {
    "cover_reed": "its end chamfers", "follower_pin": "its end chamfers", "reach_pin_corner": "their end chamfers", "reach_pin_tip": "its end chamfers",
    "coupler": "the grooves", "follower_bearing": "its rings and shield", "pump_foot": "its round-off", "base_umbilical": "the links' outline inside the chain's",
    "mast_umbilical": "the links' outline inside the chain's", "touch_display": "holes, panel and socket behind its outline",
}
NOT_A_SIZE = re.compile(r"colours? \[assumed\]|white \[assumed\]|film is linear")


@dataclass(frozen=True)
class Piece:
    """One body of a bought part, where it stands at the reference pose."""
    ident: str            # the component of demo/components.json
    body: str             # the model's own name for it
    rides: str | None     # track, lift, reach or None, as demo/components.json says
    solid: object
    box: tuple            # x0, x1, y0, y1, z0, z1
    in_moves: object = None   # the solid the sweep takes, where that is not `solid`: see place()

    @property
    def name(self) -> str:
        return f"{self.ident}: {self.body}"

    @property
    def part(self) -> str:
        return f"{PREFIX}{self.ident}:{self.body}"


def _box(s) -> tuple:
    bb = s.bounding_box()
    return (bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z, bb.max.Z)


def _like(name: str, pattern: str) -> bool:
    return name.startswith(pattern[:-1]) if pattern.endswith("*") else name == pattern


def _spring(e: dict):
    """A coil spring is a mesh of its wire, which no boolean takes: the tube its coils fill, at the length it is drawn at."""
    from build123d import Cylinder
    from bought import s016
    long = e["size_mm"][2]
    return Cylinder(s016.OD / 2, long) - Cylinder(s016.OD / 2 - s016.WIRE, long)


def place(e: dict, model: tuple) -> list[Piece]:
    """A component's model where the page draws it (demo/template.html): its bodies turned and moved with the component, a lever in
    both of its positions, a spring at the length it sits at.

    A lever that rides something (`moved_by: held`: the lift's home switch, on the ceiling of every level) goes through the moves pressed
    down. The ceiling keeps it lower than its rest angle all the way, and at the highest stop over travel height it still stands over the
    pressed position drawn here. So what a pressed lever meets is in its way, and what only a raised one meets is the ceiling."""
    from build123d import Axis, Pos, Rot, Shape
    _, bodies, moves = model
    at = Pos(*e["position_mm"]) * Rot(*e["rotation_deg"])
    out = []
    for body, (shape, _) in bodies.items():
        how, firm = moves.get(body), None
        if how is None:
            s = at * shape
        elif body == "body":
            s = at * _spring(e)
        else:
            free, down = (at * Pos(*how["hinge_mm"]) * shape.rotate(Axis((0, 0, 0), tuple(how["about"])), how[k]) for k in ("free_deg", "pressed_deg"))
            s = free + down
            if (e.get("moved_by") or {}).get("by") == "held":
                firm = Shape.cast(down.wrapped)
        s = Shape.cast(s.wrapped)           # drop the boolean history, which does not pickle
        out.append(Piece(e["id"], body, e.get("rides"), s, _box(s), firm))
    return out


_PIECES: dict = {}


def pieces(components: list[dict]) -> list[Piece]:
    """Every body of every model demo/components.json places, built once per process."""
    if "all" not in _PIECES:
        import bought
        models = bought.loose()
        _PIECES["all"] = [p for e in components if e.get("model") and e["position_mm"] is not None for p in place(e, models[e["model"]])]
    return _PIECES["all"]


# --- where each part stands -------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Hit:
    piece: str            # component: body
    other: str            # an instance of cad's, or another piece
    mm3: float
    when: str             # "standing", or the motion that brings them together


def _plunger_moves(C) -> list[tuple[str, float]]:
    import pick_head as H
    return [(f"the plunger risen {u:g} mm", u) for u in (H.TRIP, H.TRAVEL)]


RISES = ("cup", "cup-fitting")                  # what sits in the plunger, by component; the plunger itself, by cad's part
PLUNGER = "pick_head_plunger"
ORDER = (None, "track", "lift", "reach")        # each rides on the one before it


def _cads(C) -> list[tuple]:
    """(id, what it rides, solid, box) of everything cad draws. A chain is the room it rolls in (T-0406)."""
    manifest, solids = C.cad()
    rides = {"cart": "track", "lift": "lift", "head": "reach"}
    out = [(o[0], None, o[2], C._tbox(o[2].bounding_box())) for o in C.obstacles() if o[1] not in ("components.json", C.T.PART) and not o[1].startswith(PREFIX)]
    for i in manifest["instances"]:
        group = C.GROUP_OF_AXES.get(tuple(i["moves_with"] or ()))
        if i["position_mm"] is None or group is None:
            continue
        room = manifest["parts"][i["part"]].get("room_mm")
        for s in [C.B.box(r[0], r[3], r[1], r[4], r[2], r[5]) for r in room] if room else [C._placed_solid(i, manifest, solids)]:
            out.append((i["id"], rides[group], s, _box(s)))
    return out


def _meet(C, a, abox, b, bbox) -> float:
    if any(abox[2 * k] > bbox[2 * k + 1] or bbox[2 * k] > abox[2 * k + 1] for k in range(3)):
        return 0.0
    v = C.B._common(a, b)
    return v if v > C.EPS_VOL else 0.0


def _spans(C) -> dict[str, tuple[float, float]]:
    """How far lift and head travel from the reference pose (mm): from the lowest touch to the top switch, and from the front row home."""
    low = min(C.R.b_down(t["surface"]) for t in C.grid() if t["role"] != "station")
    return {"lift": (low - C.REF.b, C.R.b_travel(C.R.NZ - 1) + C.LIFT_TRIP - C.REF.b), "reach": (C.R.ROW_FRONT - C.REF.y, 0.0)}


def _past(C, p: Piece, other: tuple, spans: dict) -> float:
    """What a piece shares with a part that rides another axis, at the first place along the lift's and the head's travel where it does.
    First the box the piece sweeps; only where that touches, the piece itself every millimetre, from both ends of the travel inward."""
    from build123d import Pos
    _, ride, solid, box = other
    lo, hi = sorted((ORDER.index(p.rides), ORDER.index(ride)))
    axes = [a for a in ("lift", "reach") if lo < ORDER.index(a) <= hi]
    if not axes:
        return 0.0
    sign = 1.0 if ORDER.index(p.rides) > ORDER.index(ride) else -1.0
    ends = {a: sorted(sign * v for v in spans[a]) for a in axes}
    dz, dy = ends.get("lift", [0.0, 0.0]), ends.get("reach", [0.0, 0.0])
    b = p.box
    wide = (b[0], b[1], b[2] + dy[0], b[3] + dy[1], b[4] + dz[0], b[5] + dz[1])
    if not _meet(C, C.R.solid(wide), wide, solid, box):
        return 0.0
    steps = lambda lo, hi: [lo + (hi - lo) * n / max(1, math.ceil(hi - lo)) for n in range(max(1, math.ceil(hi - lo)) + 1)]   # noqa: E731
    ends_first = lambda v: [w for pair in zip(v, reversed(v)) for w in pair][:len(v)]   # noqa: E731
    for y in ends_first(steps(*dy)):
        for z in ends_first(steps(*dz)):
            at = (b[0], b[1], b[2] + y, b[3] + y, b[4] + z, b[5] + z)
            if all(at[2 * k] <= box[2 * k + 1] and box[2 * k] <= at[2 * k + 1] for k in range(3)):
                v = _meet(C, Pos(0, y, z) * p.solid, at, solid, box)
                if v:
                    return v
    return 0.0


def hits(C, mine: list[Piece] | None = None, only: set[str] | None = None) -> list[Hit]:
    """Every pair that shares volume, standing or along the motions above; what presses a lever is left out. `mine` in place of the
    pieces as placed (a planted fault), `only` these components."""
    from build123d import Pos
    mine = pieces(C.placed_components()["components"]) if mine is None else mine
    cads, spans, out = _cads(C), _spans(C), []
    ask = [p for p in mine if only is None or p.ident in only]
    pressed = lambda p, other: any(_like(p.ident, i) and p.body == b and any(_like(other, x) for x in by) for (i, b), (by, _) in PRESSES.items())   # noqa: E731
    for p in ask:
        for c in cads:
            if pressed(p, c[0]):
                continue
            v = _meet(C, p.solid, p.box, c[2], c[3])
            if v:
                out.append(Hit(p.name, c[0], round(v, 3), "standing"))
            elif p.rides and c[1] and p.rides != c[1]:
                v = _past(C, p, c, spans)
                if v:
                    out.append(Hit(p.name, c[0], round(v, 3), "as the lift or the head travels"))
    for n, p in enumerate(mine):
        for q in mine[n + 1:]:
            if p.ident != q.ident and (p in ask or q in ask):
                v = _meet(C, p.solid, p.box, q.solid, q.box)
                if v:
                    a, b = (q, p) if _keys(q, p.name) else (p, q)      # the way round the tables name them
                    out.append(Hit(a.name, b.name, round(v, 3), "standing"))
    head = [c for c in cads if c[1] in ("reach", "lift")]
    for when, u in _plunger_moves(C):
        for p in ask:
            if p.rides not in ("reach", "lift"):
                continue
            for c in head:
                if (p.ident in RISES) == (c[0] == PLUNGER) or pressed(p, c[0]) or p.ident.startswith("plunger-spring"):
                    continue                    # both rise, or neither; a spring in its bore is squeezed, not moved
                dz = u if p.ident in RISES else -u
                b = p.box[:4] + (p.box[4] + dz, p.box[5] + dz)
                v = _meet(C, Pos(0, 0, dz) * p.solid, b, c[2], c[3])
                if v:
                    out.append(Hit(p.name, c[0], round(v, 3), when))
    return out


def _keys(p: Piece, other: str) -> list[tuple]:
    return [k for k in (*THREADS, *KNOWN) if _like(p.ident, k[0]) and p.body == k[1] and _like(other, k[2])]


def judge(found: list[Hit], full: bool = True) -> dict:
    """{"interferences": what no table allows, "threads" and "known": what one does, "stale": entries nothing meets}."""
    out = {"interferences": [], "threads": [], "known": [], "stale": []}
    met = set()
    for h in found:
        ident, body = h.piece.split(": ", 1)
        for kind, table in (("known", KNOWN), ("threads", THREADS)):
            key = next((k for k in table if _like(ident, k[0]) and body == k[1] and _like(h.other, k[2])), None)
            if key:
                met.add(key)
                if h.mm3 <= table[key][0]:
                    out[kind].append((h, table[key]))
                    break
        else:
            out["interferences"].append(h)
    if full:
        out["stale"] = [k for k in (*THREADS, *KNOWN) if k not in met]
    return out


# --- what the pass rests on -------------------------------------------------------------------------------------------
def missing(C) -> list[str]:
    """Models of cad/bought/ that stand nowhere in the machine: a part drawn and not checked. Empty, or the check fails."""
    import bought
    used = {e.get("model") for e in C.placed_components()["components"] if e["position_mm"] is not None}
    files = {p["model"]["file"].rsplit("/", 1)[1][:-3] for p in C.cad()[0]["parts"].values() if p.get("model")}
    files |= {m.__name__.rsplit(".", 1)[1] for n, (m, _, _) in bought.LOOSE.items() if n in used}
    modules = {f.stem for f in (ROOT / "cad" / "bought").glob("*.py")} - {"__init__"}
    return sorted([f"model {n}: no component of demo/components.json names it" for n, (m, _, _) in bought.LOOSE.items()
                   if n not in used and m.__name__.rsplit(".", 1)[1] not in files]
                  + [f"cad/bought/{m}.py: neither cad's manifest nor demo/components.json draws it" for m in modules - files - set(HELPERS)]
                  + [f"cad/bought/{m}.py: named in HELPERS, but it is gone or a part" for m in HELPERS if m not in modules or m in files])


def _assumed(text: str) -> list[str]:
    """The clauses of an evidence text that are tagged [assumed ...] and speak of a size."""
    clauses = re.split(r"; |(?<=\])\. |\. (?=[A-Z])", text)
    return [c.strip() for c in clauses if "[assumed" in c and not NOT_A_SIZE.search(c)]


def rests_on(C) -> dict:
    """{"boxes": bought parts still drawn as a box, "assumed": {part: what of its size nobody has read}}."""
    import json
    import bought
    manifest, _ = C.cad()
    comps = C.placed_components()["components"]
    models = {n: m.EVIDENCE for n, (m, _, _) in bought.LOOSE.items()}
    same = json.loads((ROOT / "demo" / "blueprint.json").read_text())["same_part"]
    part_of = {i["id"]: i["part"] for i in manifest["instances"]}
    drawn = {c: part_of[i] for i, cs in same.items() for c in cs}
    boxes = [n for n, p in manifest["parts"].items() if p["kind"] == "bought" and not p.get("model")]
    assumed: dict[str, list] = {}
    for e in comps:
        if e.get("model"):
            assumed[e["id"]] = _assumed(e["size_tag"]) + _assumed(models[e["model"]])
            continue
        ref = (e.get("cad") or {}).get("ref", "").removeprefix("instance:")
        if not manifest["parts"].get(drawn.get(e["id"], part_of.get(ref)), {}).get("model"):
            boxes.append(e["id"])
    for n, p in manifest["parts"].items():
        if p["kind"] == "bought" and p.get("model") and n not in INSIDE:
            assumed[n] = _assumed(p["model"]["evidence"])
    return {"boxes": sorted(boxes), "assumed": {k: v for k, v in assumed.items() if v}}


# --- for collide.py ---------------------------------------------------------------------------------------------------
def check(C) -> dict:
    """The whole answer, as collide.json carries it under `as_bought`."""
    mine = pieces(C.placed_components()["components"])
    got = judge(hits(C, mine))
    line = lambda h: {"part": h.piece, "meets": h.other, "mm3": h.mm3, "when": h.when}   # noqa: E731
    return {"parts": len({p.ident for p in mine}), "bodies": len(mine), "models": sorted({p.ident for p in mine}),
            "interferences": [line(h) for h in got["interferences"]],
            "allowed": [{**line(h), "at_most_mm3": lim, "owner": owner, "why": why} for kind in ("known", "threads") for h, (lim, owner, why) in got[kind]],
            "presses": [{"lever": f"{i}: {b}", "by": list(by), "checked_by": who} for (i, b), (by, who) in PRESSES.items()],
            "stale": [" / ".join(k) for k in got["stale"]], "missing": missing(C), **rests_on(C)}


def bad(a: dict) -> bool:
    return bool(a["interferences"] or a["stale"] or a["missing"])


def report(a: dict) -> list[str]:
    head = "**Bought parts at their real shapes: "
    known = sum(h["owner"].startswith("T-") for h in a["allowed"])
    out = [head + (f"{len(a['interferences'])} interferences, {len(a['stale'])} entries nothing meets, {len(a['missing'])} models nowhere.**" if bad(a) else
                   f"no interference that is not owned ({known} known misfit{'' if known == 1 else 's'}).**") + f" {a['parts']} parts that only the page places, {a['bodies']} bodies, against everything cad draws and each other "
           "(standing, along lift and head, and as the plunger rises); the sweep below takes the same bodies through every move.", ""]
    out += [f"- {h['part']} and {h['meets']} share {h['mm3']} mm³ ({h['when']})" for h in a["interferences"]]
    out += [f"- nothing meets this entry of THREADS or KNOWN any more, take it out: {k}" for k in a["stale"]] + [f"- {m}" for m in a["missing"]]
    out += [f"- allowed: {h['part']} and {h['meets']}, {h['mm3']} of at most {h['at_most_mm3']:g} mm³ ({h['when']}); {h['owner']}: {h['why']}" for h in a["allowed"]]
    out += ["", f"Still drawn as a box: {', '.join(a['boxes']) or 'none'}.",
            f"A pass on these is a pass on sizes nobody has read ({len(a['assumed'])} parts):"]
    alike: dict[str, list] = {}                 # eight switches rest on one drawing: say it once
    for k, v in a["assumed"].items():
        alike.setdefault("; ".join(v), []).append(k)
    out += [f"- {', '.join(ks)}: {v}" for v, ks in alike.items()]
    return out + [""]
