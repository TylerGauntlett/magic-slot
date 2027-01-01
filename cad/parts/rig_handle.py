"""P-007, the hand handle of B-002's pick rig (T-0568): what the pick head hangs from in stage 1, where there is no reach carriage. One is printed.

Not a part of the machine. Its lower end **is** the carriage as far as the head can tell: the same footprint in the same place, a flat face on the
mount plate's top, and the plate's own four carriage holes. So
- the plunger stops against that face after pick_head.TRAVEL, as in the machine (T-0557);
- the spring's boss, the belt clamp, the striker and the tube's guide have the room beside it that they have beside the carriage;
- it looks the same turned half round, so it cannot go on the wrong way.

Held by four M2 x 10 (F-008) from below, heads where the machine's M2 x 5 have theirs, into M2 nuts (F-009) that slide into slots from the two long
sides. Not by the cage's three screws, as B-002 first meant: those end below the plate's top, out of the tip idler's way (T-0392, T-0408).
The handle goes onto the plate before the cage does, which covers the heads.

Prints the way it stands here: stop face down, so the bed makes it flat; no supports. File frame: z = 0 is the stop face, x and y are the head frame's.
"""
import sys
from pathlib import Path

from build123d import Axis, Pos, chamfer, fillet

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pick_head as PH  # noqa: E402

X, Y = PH.CAR_X, (-PH.CAR_L / 2, PH.CAR_L / 2)    # -13 to 4 and +-15.4: the carriage's footprint
TALL = 110.0          # mm: a hand's breadth above the tube's guide (b + 15) [assumed design value]
ROUND = 3.0           # mm, the upright edges, for the hand and for the tube that goes round one of them [assumed design value]
FOOT = 0.4            # mm broken off the stop face's outer edge, so a first layer squeezed wide does not stand on the belt clamp's side [assumed]
TOP = 1.0             # mm broken off the top edge
SCREW_L = 10.0        # mm M2 x 10 [verified: release/bom/bom.csv F-008]
NUT_Z = 4.0           # mm of plastic between the stop face and the nut, which the screw squeezes [assumed design value]
NUT_SLOT = (PH.M2_NUT_AF + 0.3, PH.M2_NUT_T + 0.4)   # 4.3 wide, 2.0 high: slides in, cannot turn [assumed design values]
HOLE_OVER = 1.0       # mm the hole goes on past the screw's tip
TUBE_BEND = 15.0      # mm radius the air tube takes round the left rear edge, onto the left side (B-002 setup H)


def place(solid):
    """From the file's frame onto the plate, head frame."""
    return Pos(0, 0, PH.HEAD_DROP) * solid


def handle():
    h = PH.box(*X, *Y, 0.0, TALL)
    h = fillet(h.edges().filter_by(Axis.Z), ROUND)
    h = chamfer(h.faces().sort_by(Axis.Z)[0].edges(), FOOT)
    h = chamfer(h.faces().sort_by(Axis.Z)[-1].edges(), TOP)
    for x, y in PH.CAR_HOLES:
        h -= PH.cyl_z(x, y, PH.M2_CLEAR / 2, -0.1, screw_in() + HOLE_OVER)
        out, deep = (X[0] - 0.1, x + 2.5) if x < PH.RAIL_X else (x - 2.5, X[1] + 0.1)        # 2.5: half the nut over its corners, and 0.2
        h -= PH.box(out, deep, y - NUT_SLOT[0] / 2, y + NUT_SLOT[0] / 2, NUT_Z, NUT_Z + NUT_SLOT[1])
    return h


def screw_in():
    """mm of screw above the plate."""
    return SCREW_L - (PH.HEAD_DROP - PH.CAGE_TOP)


def screws():
    """The four screws where they sit, head frame."""
    z = PH.CAGE_TOP
    return [PH.cyl_z(x, y, PH.M2_HEAD_D / 2, z - PH.M2_HEAD_H, z) + PH.cyl_z(x, y, 1.0, z, z + SCREW_L) for x, y in PH.CAR_HOLES]


def nuts():
    """Their nuts on the slots' floors, flats along the slot, head frame."""
    z = PH.HEAD_DROP + NUT_Z
    bore = [PH.cyl_z(x, y, 1.0, z - 1, z + 3) for x, y in PH.CAR_HOLES]
    return [PH.hexagon_z(x, y, PH.M2_NUT_AF, z, z + PH.M2_NUT_T) - b for (x, y), b in zip(PH.CAR_HOLES, bore)]


def tube_way():
    """Middle of the air tube behind the clip, head frame: on round the guide's turn, left behind the handle, round its left rear edge and forward along
    its left side, where it is taped."""
    import _head_tube as HT
    z, r, lie = PH.TG_Z, TUBE_BEND, X[0] - HT.OD / 2
    cx, cy = lie + r, PH.TG_C[1] + PH.TG_R - r
    return HT._arc(*PH.TG_C, PH.TG_R, PH.TG_CLIP[1], 90.0, z) + HT._arc(cx, cy, r, 90.0, 180.0, z) + [(lie, cy - 15.0, z)]


def verify(h=None):
    """What the head needs of it. Returns the figures; raises AssertionError on the first failure."""
    h = place(h or handle())
    out = {"hard_stop_mm2": round(PH.stop_check(face=h))}
    assert abs(h.bounding_box().min.Z - PH.HEAD_DROP) < 1e-6, "its face does not lie on the plate's top"
    plate = PH.mount()
    assert PH._vol(h, plate) < 1e-3, "the handle and the plate share volume"
    beside = plate & PH.box(-40, 40, -40, 40, PH.HEAD_DROP + 0.01, PH.HEAD_DROP + 40)       # boss, clamp, striker, the tube's guide
    out["air_to_what_stands_on_the_plate_mm"] = round(min(s.distance_to(h) for s in beside.solids()), 2)
    assert out["air_to_what_stands_on_the_plate_mm"] >= 0.5, f"{out['air_to_what_stands_on_the_plate_mm']} mm beside what stands on the plate"
    for u in (0.0, PH.TRIP, PH.TRAVEL):
        for name, part in PH.bought_parts(u).items():
            assert PH._vol(h, part) < 1e-3, f"the {name} at u = {u:g} meets the handle"
    for k, bx in enumerate(PH.PAIR_WAY):
        assert PH._vol(h, PH.box(*bx)) < 1e-3, f"the cup switch's wires meet the handle on leg {k + 1} of their way"
    for s in PH.cage_screws() + PH.cage_nuts():
        assert PH._vol(h, s) < 1e-3, "a screw or nut of the cage stands into the handle"
    for s, n in zip(screws(), nuts()):
        assert PH._vol(s, h) < 1e-3 and PH._vol(s, plate) < 1e-3 and PH._vol(n, h) < 1e-3, "an M2 screw or its nut has no room"
    over = screw_in() - NUT_Z - PH.M2_NUT_T
    out["screw_past_its_nut_mm"] = round(over, 2)
    assert over >= 0.4 + (NUT_SLOT[1] - PH.M2_NUT_T), "the screw may end inside its nut"
    return out


def build():
    h = handle()
    verify(h)
    return h


if __name__ == "__main__":
    for key, value in verify().items():
        print(f"{key}: {value}")
