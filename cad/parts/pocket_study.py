"""Pocket-mouth study (T-0057): one card pocket with its eight neighbours cut off at half a pocket.

Not a machine part. It exists to show, with real geometry, whether a card clearance, a lead-in (the flared mouth
that steers a card in, required by ADR-0003), a printable wall and a separator lip (ADR-0002) all fit the pocket
pitch. Change the constants, run `python3 cad/parts/pocket_study.py` for the numbers, rebuild for the shape.

Layout along one axis, between the edges of two neighbouring cards:

    card | clearance | lead-in | land | lead-in | clearance | card
          <-- c ---> <-- f --> <-L-> <-- f --> <-- c --->

so pitch = card + 2c + 2f + L. Below the lead-in the wall is L + 2f thick.
"""
import math

from build123d import Align, Box, Plane, Polygon, Pos, Rectangle, extrude, loft

# --- inputs -------------------------------------------------------------------------------------------------
CARD_W, CARD_L = 63.5, 88.9   # mm card, X by Y: the larger of the two published sizes (docs/ARCHITECTURE.md)
CARD_T = 0.3048               # mm card thickness (ADR-0003 input table)
PITCH_X, PITCH_Y = 72.0, 97.0 # mm pocket pitch [assumed] 216 / 3 and 194 / 2 (ADR-0003)
BLOCK_NX, BLOCK_NY = 3, 2     # pockets per block across and deep [assumed] (ADR-0003)
LEVEL_PITCH = 100.0           # mm from one level's floor to the next [assumed] (ADR-0016; was 90, ADR-0003)
CLEARANCE = 0.7               # mm card to wall, per side [assumed]; B-003 measures what cards need
LEAD_IN = 2.5                 # mm lead-in width per side: the minimum ADR-0003 requires
LEAD_ANGLE_DEG = 30.0         # lead-in slope, measured from vertical [assumed]; friction is a bench question
MIN_OUTER_LAND = 0.84         # mm thinnest wall top allowed: two 0.42 mm lines [assumed] for a 0.4 mm nozzle
FLOOR = 3.0                   # mm pocket floor [assumed] (ADR-0003)
STACK_CARDS = 100             # cards per pocket (ADR-0001)
STACK_MARGIN = 3.0            # mm between a full, pressed stack and the bottom of the lead-in [assumed]
LIP_OVERHANG = 0.5            # mm the separator lip stands in from the rear wall [assumed]; B-002 range is 0 to 1.0
LIP_W = 20.0                  # mm lip width along the wall [assumed]

# --- derived ------------------------------------------------------------------------------------------------
POCKET_W, POCKET_L = CARD_W + 2 * CLEARANCE, CARD_L + 2 * CLEARANCE
LAND_X = PITCH_X - POCKET_W - 2 * LEAD_IN   # wall top between two mouths; a block's outer wall gets half of it
LAND_Y = PITCH_Y - POCKET_L - 2 * LEAD_IN
LEAD_H = LEAD_IN / math.tan(math.radians(LEAD_ANGLE_DEG))
STACK_H = STACK_CARDS * CARD_T
THROAT_Z = FLOOR + STACK_H + STACK_MARGIN   # bottom of the lead-in; the lip hangs just below it
HEIGHT = THROAT_Z + LEAD_H                  # top of the pocket walls
LIP_T = LIP_OVERHANG / math.tan(math.radians(LEAD_ANGLE_DEG))  # lip thickness: its top continues the lead-in slope
HEADROOM = LEVEL_PITCH - HEIGHT             # clear height above the walls, below the next level's floor

_CMIN = (Align.CENTER, Align.CENTER, Align.MIN)


def required_pitch(card, clearance, lead_in, min_outer_land=MIN_OUTER_LAND):
    """Smallest uniform pitch at which a block's outer wall (half a land) is still printable."""
    return card + 2 * clearance + 2 * lead_in + 2 * min_outer_land


def report():
    """The numbers the finding quotes."""
    return {
        "pocket_mm": (round(POCKET_W, 3), round(POCKET_L, 3)),
        "land_between_pockets_mm": (round(LAND_X, 3), round(LAND_Y, 3)),
        "land_block_outer_wall_mm": (round(LAND_X / 2, 3), round(LAND_Y / 2, 3)),
        "wall_below_lead_in_mm": (round(LAND_X + 2 * LEAD_IN, 3), round(LAND_Y + 2 * LEAD_IN, 3)),
        "lead_in_height_mm": round(LEAD_H, 3),
        "wall_height_mm": round(HEIGHT, 3),
        "headroom_mm": round(HEADROOM, 3),
        "lip_thickness_mm": round(LIP_T, 3),
        "opening_at_lip_mm": round(POCKET_L - LIP_OVERHANG, 3),
        "fits_pitch": LAND_X / 2 >= MIN_OUTER_LAND and LAND_Y / 2 >= MIN_OUTER_LAND,
        "max_clearance_at_this_pitch_mm": (
            round((PITCH_X - CARD_W - 2 * LEAD_IN - 2 * MIN_OUTER_LAND) / 2, 3),
            round((PITCH_Y - CARD_L - 2 * LEAD_IN - 2 * MIN_OUTER_LAND) / 2, 3),
        ),
    }


def _cavity():
    """One pocket's empty space, centred on the origin: straight sides up to the throat, flared above it."""
    straight = Pos(0, 0, FLOOR) * extrude(Rectangle(POCKET_W, POCKET_L), THROAT_Z - FLOOR)
    flare = loft([
        Pos(0, 0, THROAT_Z) * Rectangle(POCKET_W, POCKET_L),
        Pos(0, 0, HEIGHT) * Rectangle(POCKET_W + 2 * LEAD_IN, POCKET_L + 2 * LEAD_IN),
    ])
    return straight + flare


def _lip(overhang=LIP_OVERHANG):
    """Separator lip on the rear (+Y) wall of a pocket centred on the origin; the machine's, unless a bench part asks for another overhang (T-0579).

    A wedge: its top carries the lead-in slope on down past the throat, so a card sliding down the lead-in cannot
    come to rest on it; its underside is flat, which is the edge that scrapes a second card off.
    """
    wall = POCKET_L / 2
    under = THROAT_Z - overhang / math.tan(math.radians(LEAD_ANGLE_DEG))
    profile = Polygon((wall, THROAT_Z), (wall - overhang, under), (wall, under), align=None)
    return extrude(Plane.YZ * profile, LIP_W / 2, both=True)


def build():
    if LAND_X <= 0 or LAND_Y <= 0:
        raise ValueError(f"lead-ins overlap: land {LAND_X:.2f} x {LAND_Y:.2f} mm; grow the pitch")
    body = Box(2 * PITCH_X, 2 * PITCH_Y, HEIGHT, align=_CMIN)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            body -= Pos(i * PITCH_X, j * PITCH_Y, 0) * _cavity()
    for i in (-1, 0, 1):
        for j in (-1, 0):          # the +Y row's rear walls lie outside the study piece
            body += Pos(i * PITCH_X, j * PITCH_Y, 0) * _lip() & Box(2 * PITCH_X, 2 * PITCH_Y, HEIGHT, align=_CMIN)
    return body


if __name__ == "__main__":
    for key, value in report().items():
        print(f"{key}: {value}")
    for label, c, f in (("clearance 1.0, lead-in 2.5", 1.0, 2.5), ("clearance 0.7, lead-in 3.5", 0.7, 3.5),
                        ("clearance 1.0, lead-in 3.5", 1.0, 3.5)):
        px, py = required_pitch(CARD_W, c, f), required_pitch(CARD_L, c, f)
        print(f"{label}: pitch at least {px:.2f} x {py:.2f} mm; block {BLOCK_NX * px:.1f} x {BLOCK_NY * py:.1f} mm")
