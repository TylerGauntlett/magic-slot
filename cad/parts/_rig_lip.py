"""P-006, the lip inserts of B-002's test pocket, and the seat for them in its rear wall (T-0579). For the bench only.

The seat is a slot through the middle of the pocket's rear short wall, open at the rim, from the pocket's floor up. The insert is the piece of wall that
was cut out: same lead-in slope, same thickness, and its own lip or none. So
- every seam on the inside runs up and down, the way a card travels, and is narrower than a card is thick; none lies across its way;
- nothing bridges over the slot, so the lead-in beside it prints as it does on a bin;
- the insert prints standing, like the wall of a bin: the lip's underside hangs in the air here as it does there.

In and out: from **outside**, pushed in until its two ears lie on the slot's shoulders, then a strip of tape across the back. Out: tape off, push from
inside. The ears end below the lead-in, where the wall is thick. Round dents in the back tell which is which: none, one, two.

Frame: the pocket's (rig_pocket.py). A file of one insert is moved to the bed by `piece()`; `place()` puts it back.
"""
import sys
from pathlib import Path

from build123d import Align, Axis, Box, Cylinder, Plane, Polygon, Pos, Rot, chamfer, extrude

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pocket_study as PS  # noqa: E402

WALL = PS.POCKET_L / 2                                                      # the rear wall's inner face
BACK = PS.required_pitch(PS.CARD_L, PS.CLEARANCE, PS.LEAD_IN) / 2           # its outer face, rig_pocket.OUT_Y / 2
BESIDE = 1.0          # mm of plain wall on the insert beside each end of the lip [assumed design value]
NECK = PS.LIP_W + 2 * BESIDE                                                # the insert's width on the pocket's side
EAR = 3.0             # mm an ear stands out on each side [assumed design value]
EAR_T = 1.5           # mm an ear is thick, leaving 1.84 mm of wall for it to lie on [assumed design value]
GAP = 0.2             # mm air on each side [assumed: slides in by hand, and a card of 0.30 mm does not go in]
FOOT = 0.4            # mm broken off the foot's edges but the one on the pocket's side, so a first layer squeezed wide does not jam [assumed]
DENT = (4.0, 0.6, 7.0)                                                      # mm wide, deep, apart
DENT_Z = 20.0
STACK_AIR = 1.0       # mm at least between a full stack and the lip's underside [assumed design value]

OVERHANG = {"rig_lip_0": 0.0, "rig_lip_0_5": PS.LIP_OVERHANG, "rig_lip_1": 1.0}     # mm; the middle one is the machine's, 1.0 is B-002's
DENTS = {"rig_lip_0": 0, "rig_lip_0_5": 1, "rig_lip_1": 2}


def _slab(half, y0, z1, ear=0.0, slant=0.0):
    """From the floor up to z1 and from y0 to the back, `half` wide each way; with `ear`, an ear beside it instead, its top falling away at 45 degrees
    from `slant` under the throat."""
    if not ear:
        return Pos(0, y0, PS.FLOOR) * Box(2 * half, BACK - y0, z1 - PS.FLOOR, align=(Align.CENTER, Align.MIN, Align.MIN))
    top = PS.THROAT_Z - slant
    outline = Polygon((-half - ear, PS.FLOOR), (half + ear, PS.FLOOR), (half + ear, top - ear), (half, top), (-half, top), (-half - ear, top - ear), align=None)
    return extrude(Plane.XZ.offset(-BACK) * outline, BACK - y0)


def seat():
    """What is cut from the pocket."""
    half = NECK / 2 + GAP
    return _slab(half, WALL, PS.HEIGHT) + _slab(half, BACK - EAR_T, 0, ear=EAR)


def insert(name):
    """One insert where it sits in the pocket."""
    body = _slab(NECK / 2, WALL, PS.HEIGHT) + _slab(NECK / 2, BACK - EAR_T, 0, ear=EAR, slant=GAP / 2)
    foot = [e for e in body.faces().sort_by(Axis.Z)[0].edges() if abs(e.center().Y - WALL) > 1e-3]
    body = chamfer(foot, FOOT) - PS._cavity()
    n = DENTS[name]
    for k in range(n):
        body -= Pos((k - (n - 1) / 2) * DENT[2], BACK, DENT_Z) * Rot(90, 0, 0) * Cylinder(DENT[0] / 2, 2 * DENT[1])
    if OVERHANG[name]:
        body += PS._lip(OVERHANG[name])
    return body


def place(solid):
    """From the file's frame into the pocket."""
    return Pos(0, BACK, PS.FLOOR) * solid


def piece(name):
    """As it prints: standing on its foot, its back at y = 0."""
    verify()
    return Pos(0, -BACK, -PS.FLOOR) * insert(name)


def verify():
    """Returns the figures; raises AssertionError on the first failure."""
    assert NECK > PS.LIP_W, "the lip is wider than its insert"
    assert GAP < PS.CARD_T, f"a card of {PS.CARD_T} mm goes into the {GAP} mm seam"
    out = {"seat_mm": (round(NECK + 2 * GAP, 2), round(NECK + 2 * EAR + 2 * GAP, 2)), "shoulder_mm": round(BACK - WALL - EAR_T, 2)}
    assert out["shoulder_mm"] >= 3 * 0.42, f"{out['shoulder_mm']} mm of wall for the ears to lie on"
    for name, o in OVERHANG.items():
        if not o:
            continue
        under = PS._lip(o).bounding_box().min.Z
        air, room = under - PS.FLOOR - PS.STACK_H, PS.POCKET_L - o - PS.CARD_L
        assert air >= STACK_AIR, f"{name}: the lip hangs {air:.2f} mm over a full stack"
        assert room > 0, f"{name}: a card does not pass the lip"
        out[name] = {"over_a_full_stack_mm": round(air, 2), "room_for_a_card_lengthwise_mm": round(room, 2)}
    return out


if __name__ == "__main__":
    for key, value in verify().items():
        print(f"{key}: {value}")
