"""P-005, the pick rig's test pocket (T-0528): one pocket of the machine, standing alone. For bench B-002 only; two are printed.

Not a part of the machine. The inside is `pocket_study._cavity()`, the shape every storage bin is cut with: floor, walls, 100 cards
deep, the 30 degree lead-in round the mouth. **Without the separator lip** the bins have on the rear wall: in the middle of that short
wall is an open seat, and an insert (P-006, `_rig_lip.py`) fills it with a lip or without one. A pocket is never used with its seat empty.

The outside is as small as prints: at the mouth's edge two lines are left of the wall, as on a bin's outer wall.
- Two would stand side by side at the machine's own pitch; the shuttle (P-009) gives them 3 mm more, for a fence between them.
- Across its short side it ends well inside `pick_head.RIG_OUT_X`, so in B-002 step 11b the outer peel post passes outside the wall.
The foot's outer edge is broken, so a first layer squeezed wide does not close the gap or tilt the pocket in the shuttle.

Prints the way it stands: floor down, mouth up, no supports.
"""
import sys
from pathlib import Path

from build123d import Align, Axis, Box, chamfer

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pick_head as PH  # noqa: E402
import pocket_study as PS  # noqa: E402
import _rig_lip as RL  # noqa: E402

OUT_X = PS.required_pitch(PS.CARD_W, PS.CLEARANCE, PS.LEAD_IN)    # 71.58 mm across the card's short side: the mouth and two lines each side
OUT_Y = PS.required_pitch(PS.CARD_L, PS.CLEARANCE, PS.LEAD_IN)    # 96.98 mm along its long side
FOOT = 0.5            # mm broken off the foot's outer edge at 45 degrees [assumed]: more than a first layer spreads
PRINT_ERR = 0.2       # mm a 100 mm length may come out wrong: TH-C1's pass mark (lanes/qa/thresholds.md)
SPACERS = (1.0, 1.5, 2.0, 2.5)   # mm: P-009's, by which the second pocket is moved (B-002 steps 22 and 58; _rig_shuttle.py)


def gap(pitch=PS.PITCH_X):
    """mm between two of them, side by side, middles `pitch` apart."""
    return pitch - OUT_X


def verify():
    """What B-002 and the shuttle need of the outside. Returns the figures; raises AssertionError on the first failure."""
    assert OUT_X / 2 <= PH.RIG_OUT_X, f"a long side ends {OUT_X / 2:.2f} mm from the middle: the outer peel post may land on it (B-002 step 11b)"
    # both may be printed too wide: each half by its share of PRINT_ERR per 100 mm
    fat = OUT_X * PRINT_ERR / 100
    assert gap() - fat >= 0.2, f"two pockets at {PS.PITCH_X:g} mm have {gap():.2f} mm between them, {gap() - fat:.2f} if printed too wide"
    return {
        "outside_mm": (round(OUT_X, 2), round(OUT_Y, 2), round(PS.HEIGHT, 2)),
        "inside_mm": (round(PS.POCKET_W, 2), round(PS.POCKET_L, 2)),
        "long_side_from_the_middle_mm": round(OUT_X / 2, 2),
        "gap_at_the_machines_pitch_mm": round(gap(), 2),
        "gap_if_both_print_too_wide_mm": round(gap() - fat, 2),
        "wall_below_the_lead_in_mm": (round((OUT_X - PS.POCKET_W) / 2, 2), round((OUT_Y - PS.POCKET_L) / 2, 2)),
        # a spacer moves the second pocket away from the first: toward it there is only the gap
        "second_pocket_reaches_with_the_largest_spacer_mm": round(PS.PITCH_X + max(SPACERS) + OUT_X / 2, 2),
    }


def build():
    verify()
    RL.verify()
    body = Box(OUT_X, OUT_Y, PS.HEIGHT, align=(Align.CENTER, Align.CENTER, Align.MIN))
    body = chamfer(body.faces().sort_by(Axis.Z)[0].edges(), FOOT)
    return body - PS._cavity() - RL.seat()


if __name__ == "__main__":
    for key, value in verify().items():
        print(f"{key}: {value}")
