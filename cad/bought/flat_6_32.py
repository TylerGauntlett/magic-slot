"""Flat head machine screw #6-32 x 1/4 in, 82 degrees, as bought (ADR-0026): register row F-029. Two hold the vent valve (S-089) to
the board deck from below (cad/parts/bin_shell.py VALVE_SCREW, valve_screws()).

Frame of the model: the head's flat face on z = 0, centred on x = y = 0, the shank upward. The thread is drawn as a plain
cylinder at its outside diameter; the cross in the head is not drawn.
"""
import math

from build123d import Align, Cone, Cylinder

PAGE = "https://www.zoro.com/zoro-select-6-32-x-14-in-phillips-flat-machine-screw-plain-18-8-stainless-steel-100-pk-u513000130025/i/G2598915/"
D = 3.505                 # mm, #6 (0.138 in), the size's definition
L = 6.35                  # mm overall, 1/4 in; a flat head's length counts its head     [verified: PAGE, 2026-12-30]
HEAD_D, HEAD_D_MIN = 6.65, 6.05    # mm, 0.262 to 0.238 in                             [verified: PAGE, 2026-12-30]
ANGLE = 82.0              # degrees                                                     [verified: PAGE, 2026-12-30]
COLOUR = (0.76, 0.77, 0.79, 1.0)   # stainless
ENVELOPE = (HEAD_D, HEAD_D, L)
EVIDENCE = f"#6-32 x 1/4 in, head {HEAD_D_MIN:g} to {HEAD_D:g} mm across, {ANGLE:g} degrees [verified: {PAGE}, 2026-12-30]"


def build():
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    head = (HEAD_D - D) / 2 / math.tan(math.radians(ANGLE / 2))
    return Cone(HEAD_D / 2, D / 2, head, align=c) + Cylinder(D / 2, L, align=c)
