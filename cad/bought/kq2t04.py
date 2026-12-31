"""SMC KQ2T04-00A push-in union tee for 4 mm tube, as bought (ADR-0026, T-0536): register row S-014.

The number has no "1" at its end, so this is the maker's round type (catalogue p. 120), not the oval one (KQ2T04-00A1, p. 19), as drawn until T-0563.

Frame of the model: the straight way lies along x, the third mouth points up, +z, and the origin is the middle of ENVELOPE, the standing tee's
own box: 30.6 long, 8.2 thick, 19.4 from its straight way's underside to its third mouth. The straight way's axis is AXIS_Z from the origin.
It stands in the board deck's seat (tee_seat() in cad/parts/bin_shell.py, T-0558). Not drawn: the insides, lettering.
"""
from build123d import Cylinder, Pos, Rot

from .kq2 import BUTTON_D, BUTTON_T, CATALOGUE, NECK, TUBE_D, WHITE, button

D = 8.2              # mm each way's diameter              [verified: CATALOGUE, 2026-12-31] p. 120, KQ2T04-00A: "øD 8.2"
L1 = 15.3            # mm middle to a button's face        [verified: CATALOGUE, 2026-12-31] "L1 15.3"
L2 = 19.4            # mm that face to the far side        [verified: CATALOGUE, 2026-12-31] "L2 19.4"
EAR_AT, EAR_D, EAR_HOLE, EAR_T = 5.7, 6.0, 3.2, 8.2     # mm [verified: CATALOGUE, 2026-12-31] "Q 5.7", "øO 6", "øN 3.2", "Thickness 8.2"
PORT = 3.0           # mm                                  [verified: CATALOGUE, 2026-12-31] "Min. port size 3"
COLOUR = WHITE

ENVELOPE = (round(2 * L1, 3), EAR_T, L2)      # mm 30.6 x 8.2 x 19.4, standing: L2 is L1 and half of D
AXIS_Z = D / 2 - ENVELOPE[2] / 2                    # -5.6
EVIDENCE = (f"{2 * L1:g} mm long, ways {D:g}, third mouth {L1:g} from the middle, {L2:g} over all, two {EAR_HOLE:g} mm holes {2 * EAR_AT:g} apart "
            f"[verified: {CATALOGUE}, 2026-12-31] p. 120; the release buttons {BUTTON_D:g} by that maker's other round buttons, their thickness scaled off the drawing there")
WAYS = [Rot(0, 90, 0), Rot(0, -90, 0), Rot(0, 0, 0)]


def body():
    long = L1 - BUTTON_T - NECK[1]
    b = None
    for way in WAYS:
        c = way * Pos(0, 0, long / 2) * Cylinder(D / 2, long)
        b = c if b is None else b + c
    for s in (-1, 1):
        b += Pos(s * EAR_AT, 0, EAR_AT) * Rot(90, 0, 0) * Cylinder(EAR_D / 2, EAR_T)
    for way in WAYS:
        b -= way * Pos(0, 0, L1 - 5) * Cylinder(TUBE_D / 2, 10)
        b -= way * Pos(0, 0, L1 / 2) * Cylinder(PORT / 2, L1)
    for s in (-1, 1):
        b -= Pos(s * EAR_AT, 0, EAR_AT) * Rot(90, 0, 0) * Cylinder(EAR_HOLE / 2, EAR_T + 2)
    return b


def buttons():
    mouths = [way * Pos(0, 0, L1) * button() for way in WAYS]
    return mouths[0] + mouths[1] + mouths[2]


def bodies():
    at = Pos(0, 0, AXIS_Z)
    return {"body": (at * body(), COLOUR), "buttons": (at * buttons(), (0.84, 0.85, 0.85, 1.0))}
