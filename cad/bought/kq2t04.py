"""SMC KQ2T04-00A push-in union tee for 4 mm tube, as bought (ADR-0026, T-0536): register row S-014.

Frame of the model: the straight way lies along x with its axis through the origin, the third mouth points up, +z. The real tee is
30.6 long, 8.2 thick and 20.3 tall, so standing it is taller than the 37 x 25 x 10 mm room cad keeps for it lying down (STRAPS in
cad/parts/bin_shell.py, lanes/mech/base_layout.py); ENVELOPE is that room, on whose middle the origin sits, and the third mouth stands
10.3 out of its top. Why it is drawn standing: finding T-0536. Not drawn: the insides, lettering.
"""
from build123d import Cylinder, Pos, Rot

from .kq2 import BUTTON, BUTTON_T, CATALOGUE, NECK, TUBE_D, WHITE, button

D = 8.2              # mm each way's diameter              [verified: CATALOGUE, 2026-12-30] p. 19, KQ2T04-00A: "øD 8.2"
L1 = 15.3            # mm middle to a button's face        [verified: CATALOGUE, 2026-12-30] "L1 15.3"
L2 = 19.4            # mm that face to the far side        [verified: CATALOGUE, 2026-12-30] "L2 19.4"
EAR_AT, EAR_D, EAR_HOLE, EAR_T = 5.7, 6.0, 3.2, 8.2     # mm [verified: CATALOGUE, 2026-12-30] "Q 5.7", "øO 6", "øN 3.2", "Thickness 8.2"
PORT = 3.0           # mm                                  [verified: CATALOGUE, 2026-12-30] "Min. port size 3"
ROOM = (37.0, 25.0, 10.0)      # mm the room cad's deck keeps [assumed], larger than the part lying down
COLOUR = WHITE

ENVELOPE = ROOM
EVIDENCE = (f"{2 * L1:g} mm long, ways {D:g}, third mouth {L1:g} from the middle, buttons {BUTTON[0]:g} x {BUTTON[1]:g}, two {EAR_HOLE:g} mm holes {2 * EAR_AT:g} apart "
            f"[verified: {CATALOGUE}, 2026-12-30] p. 19; the button's thickness scaled off the drawing there. The box {ROOM[0]:g} x {ROOM[1]:g} x {ROOM[2]:g} is the room cad keeps, not the part")
WAYS = [Rot(0, 90, 0) * Rot(0, 0, 90), Rot(0, -90, 0) * Rot(0, 0, 90), Rot(0, 0, 90)]    # the quarter turn lays each button's long way in the tee's own plane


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
    return {"body": (body(), COLOUR), "buttons": (buttons(), (0.84, 0.85, 0.85, 1.0))}
