#!/usr/bin/env python3
"""Do column 2's two bins leave past everything drawn that stays standing? (T-0513; ICD-02 section 7, "USB cable, board end")

    python3 lanes/elec/scripts/bins_out.py           the way out, in a wall of two and of three columns; exit 1 and names if a piece is in it
    python3 lanes/elec/scripts/bins_out.py --test    the same, and that planted obstacles are named

The control board is reached only with column 2 open. The user manual's chapters 19 and 20 open it: back cover and lid off, the
retriever rolled aside, the lid's sensor out, both struts laid on the lids beside them, the prop in, three clips out, then the two
bins straight up, with the end cap, both posts and the top guide rail left standing. This moves cad's solids that way (`OPENING`),
by `simulation/blueprint/join_check.py`'s own mover, against every other piece that stands there: cad's instances as drawn, the bought parts
that only `demo/components.json` places as their boxes, the air tubes that stand still (T-0609), and the retriever where the manual has it put. Closing the column (chapter
21) is the same way backwards. T-0462 did this once by hand; its poses are these.

Not in it, so still `[assumed]` in ICD-02: wires, cable ties, tape and the air tube on the retriever, which are no solids here; the lid's sensor
hanging from its strut; the rail leaning (`lanes/mech/rail_open.py`); room for hands. Needs cad/requirements.txt, about 3 minutes.
Frame: the bin frame of ICD-01. The covers' own way off is cad's to check (`bin_shell.py` verify()).
"""
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "simulation" / "blueprint"), str(ROOT / "cad"), str(ROOT)]
import collide as C      # noqa: E402
import join_check as J   # noqa: E402
import assembly          # noqa: E402

B = assembly._shell()
W = B.W
RETRIEVER_ASIDE = 120.0  # mm the mast's middle stands left of column 2's left edge: "about 12 cm" (manual, step 19.3)
GONE = ("back1", "lid1", "reed_lid1")            # off before anything here moves, with what is seated in them (steps 19.2, 19.4, 19.5)
# (what the manual does, its step, what moves, poses in mm from the drawn place, off the machine afterwards?)
OPENING = [
    ("left strut onto the lid beside it", "19.7", ["strut0"], [[0, 0, 0], [0, 0, 12], [-24, 0, 12], [-24, 0, 11]], False),
    ("right strut onto the lid beside it", "19.7", ["strut1"], [[0, 0, 0], [0, 0, 12], [24, 0, 12], [24, 0, 11]], False),
    ("prop in from behind", "20.1", ["prop"], [[0, 260, 0.1], [0, 0, 0.1], [0, 0, 0]], False),
    ("clips out to the front", "20.2", ["clip110", "clip111", "clip112"], [[0, 0, 0], [0, -80, 0]], True),
    ("upper bin straight up", "20.3", ["bin11", "pane11"], [[0, 0, 0], [0, 0, 260]], True),
    ("prop off", "20.4", ["prop"], [[0, 0, 0], [0, 0, 260]], True),
    ("bottom bin straight up", "20.4", ["bin10", "pane10"], [[0, 0, 0], [0, 0, 380]], True),
]


def standing(columns):
    """{id: solid} of everything drawn in a wall of this many columns, covers of column 2 off and the retriever aside; and the prop's place."""
    from build123d import Pos
    manifest, solids = C.cad()
    insts = {i["id"]: i for i in manifest["instances"]}
    units = {u["id"]: set(u["instances"]) for u in manifest["wall"]["units"]}
    unknown = ({i for _, _, ids, _, _ in OPENING for i in ids} | set(GONE)) - set(insts)
    if unknown:
        raise ValueError(f"cad draws no {sorted(unknown)}: OPENING must follow its names")
    out = {}
    for ident, _, solid, _ in C.obstacles():                       # what stands still, bought parts of components.json included
        name = ident.split(":")[0]
        if name in GONE or insts.get(name, {}).get("seated_in") in GONE:
            continue
        if columns == 2 and name in units["addon-1"]:
            continue
        out[ident] = Pos(-W, 0, 0) * solid if columns == 2 and name in units["cap"] else solid
    mast = B._bb(C._placed_solid(insts["mast"], manifest, solids))
    aside = W - RETRIEVER_ASIDE - (mast[0] + mast[3]) / 2
    rides = [i for i in insts.values() if "X" in (i["moves_with"] or ()) and i["position_mm"] is not None]
    for i in rides:
        out[i["id"]] = Pos(aside, 0, 0) * C._placed_solid(i, manifest, solids)
    (tool,) = J.plan()["tools"]                                    # the prop, one column to the left of where demo/grow.json stands it
    x, y, z = tool["stands_mm"]
    return out, Pos(x - W, y, z) * solids[insts["prop"]["part"]], len(rides)


def way_out(columns, plant=None, skip=(), only=()):
    """[(step, moving, standing, mm3, pose)]: what meets on the way. `plant(here)` changes what stands; `skip` leaves steps' pieces where they
    are; with `only`, the other steps are carried out unchecked."""
    here, prop, _ = standing(columns)
    if plant:
        plant(here)
    drawn, bad = {**here, "prop": prop}, []
    for what, step, ids, poses, off in OPENING:
        if what in skip:
            continue
        met = {}
        J._carry(here, drawn, {"ids": ids, "poses": poses}, what, met, check=not only or what in only, coarse=J.FINE)
        bad += [(f"{what} (manual step {step})", i, j, v, pose) for (i, j), (v, _, pose) in sorted(met.items())]
        if off:
            low = min(B._bb(here[i])[2] for i in ids)
            top = max(B._bb(s)[5] for i, s in here.items() if i not in ids)
            if poses[-1][2] and low < top:
                raise ValueError(f"{what} ends at z {low:.0f}, under the highest piece standing ({top:.0f}): lengthen its way in OPENING")
            for i in ids:
                del here[i]
        elif not J._stands_on(here, ids[0]):
            raise ValueError(f"{what}: {ids[0]} ends in the air")
    return bad


def say(bad):
    return [f"{i} shares {v} mm3 with {j}, {step}, at {pose[:3]}" for step, i, j, v, pose in bad]


def test():
    """Each planted fault must be named."""
    from build123d import Pos

    def shift(ident, *mm):
        return lambda here: here.__setitem__(ident, Pos(*mm) * here[ident])

    def box(here):
        here["planted"] = B.box(300, 310, 100, 110, 203, 206)       # nothing but a small block over the bins, as a bracket would be

    cases = [("a block over the open column", box, (), "bin10", "planted"),
             ("the rail 26 mm further forward", shift("top_guide_rail", 0, -26, 0), (), "bin11", "top_guide_rail"),
             ("the next bin 0.5 mm into the column", shift("bin00", 0.5, 0, 0), (), "bin10", "bin00"),
             ("the left strut left in its place", None, ("left strut onto the lid beside it",), "bin11", "strut0"),
             ("the retriever left in the column, its arm over the bin", shift("beam", 170, 0, 0), (), "bin10", "beam")]
    wrong = []
    for name, plant, skip, moving, still in cases:
        bad = way_out(2, plant, skip, only=[what for what, _, ids, poses, _ in OPENING if moving in ids])
        ok = any(i == moving and j == still for _, i, j, _, _ in bad)
        print(f"  {'caught' if ok else 'NOT CAUGHT'}: {name}: " + "; ".join(say(bad)[:3]))
        wrong += [] if ok else [name]
    return wrong


def main():
    t, bad = time.time(), []
    for columns in (2, 3):
        here, _, riding = standing(columns)
        met = say(way_out(columns))
        print(f"{columns} columns: {len(here)} drawn pieces stand ({riding} of them the retriever's, its mast {RETRIEVER_ASIDE:.0f} mm left of column 2): "
              + ("; ".join(met) if met else "both bins, the struts, the prop and the clips pass all of them"))
        bad += met
    print(f"({time.time() - t:.0f} s)")
    if "--test" in sys.argv:
        bad += [f"not caught: {n}" for n in test()]
    print("bins_out: " + ("IN THE WAY, so ICD-02 section 7 is no longer true: " + "; ".join(bad) if bad else "nothing drawn is in the way of column 2's bins"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
