"""Raspberry Pi Camera Module 3, standard lens, as bought (ADR-0026): register row S-002. The photo station's camera,
lens up in bay 1 on four bosses (cad/parts/photo_station.py, T-0217).

Two bodies: the board with the flat cable's socket on its back, and the lens with its holder (part of the same bought
module; a body of its own so the page can show it). Frame of the model: the lens axis is the z axis, the board's back
face is z = 0 and the lens faces +z. The board's 25 mm edges run along y; the edge the cable's socket stands on is the
+x edge, so the cable leaves toward +x. Not drawn: the components, the sensor's flex on the front.

Read from the maker's mechanical drawing RP-008153 (rendered and read through CI, workflow `cad-camera-drawing`, ladder
rung 2, T-0217; the PNG is on branch datasheets/camera). Front view: the board 25 x 23.862; four 2.2 mm holes 2.0 in from
the short sides (21 apart) on two rows 2.0 and 14.5 from the lower 25 mm edge; the lens 12.5 from the side (centred)
and 14.4 from that lower edge; holder 10.8 square, barrel 5.75. Side view: board 1.12 thick; lens tip 6.98 in front of
the holder's base; holder 3.875 high; overall 11.3 from the lens tip to the back of a block 2.75 deep standing on the
board's back along its upper 5.71 mm, which is the cable's socket (the lower edge carries only the sensor's flex, 8.9
wide, on the front). So the socket's edge is 9.462 from the lens axis, and the lens face is 11.3 - 2.75 = 8.55 above the
board's back: the brief's "11.5" is the depth over the socket.
"""
from build123d import Align, Box, Cylinder, Pos

DRAWING = ("https://pip-assets.raspberrypi.com/categories/1207-design-files/documents/"
           "RP-008153-DS-1-camera-module-3-standard-mechanical-drawing.pdf")
BRIEF = "https://cdn.sparkfun.com/assets/c/b/3/a/1/Camera_Module_3_Product_Brief.pdf"

BOARD_Y = 25.0       # mm along the socket's edge                   [verified: DRAWING, 2026-12-11] "25"
BOARD_X = 23.862     # mm across it                                  [verified: DRAWING, 2026-12-11] "23.862"
BOARD_T = 1.12       # mm                                            [verified: DRAWING, 2026-12-11] "1.12"
HOLE_D = 2.2         # mm                                            [verified: DRAWING, 2026-12-11] "ø2.2" (pads "ø4.75")
HOLE_SIDE = 2.0      # mm hole centres in from each short side: 21 apart   [verified: DRAWING, 2026-12-11] "2.0"
HOLE_ROWS = (2.0, 14.5)   # mm hole rows from the far edge (the one without the socket): 12.5 apart   [verified: DRAWING, 2026-12-11]
LENS_FROM_FAR = 14.4      # mm lens axis from the far edge            [verified: DRAWING, 2026-12-11] "14.4"; "12.5" from the side
HOLDER = 10.8        # mm the lens holder, square                    [verified: DRAWING, 2026-12-11] "10.8", "10.8"
HOLDER_H = 3.875     # mm the holder's height                         [verified: DRAWING, 2026-12-11] "3.875"
TIP_TO_BASE = 6.98   # mm lens tip to the holder's base              [verified: DRAWING, 2026-12-11] "6.98"
BARREL_D = 5.75      # mm the lens barrel                            [verified: DRAWING, 2026-12-11] "ø5.75"
OVERALL = 11.3       # mm lens tip to the back of the socket          [verified: DRAWING, 2026-12-11] "11.3"; the brief says 11.5
SOCKET_T = 2.75      # mm the socket behind the board's back          [verified: DRAWING, 2026-12-11] "2.75"
SOCKET_X = 5.71      # mm the socket's band in from its edge          [verified: DRAWING, 2026-12-11] "5.71"
SOCKET_Y = 19.61     # mm the socket along the edge                   [verified: DRAWING, 2026-12-11] "19.61", the view from the socket's edge (T-0269)
COLOUR = (0.10, 0.35, 0.20, 1.0)       # green board [assumed]
LENS_COLOUR = (0.06, 0.06, 0.07, 1.0)  # black holder and barrel [assumed]

# Derived in the model's frame (lens axis at x = y = 0, board back z = 0)
DEPTH = OVERALL - SOCKET_T                   # 8.55: board back to lens face (11.3 - 2.75) [verified: DRAWING, 2026-12-11]
FAR_X = -LENS_FROM_FAR                       # -14.4: the far edge
EDGE_X = BOARD_X - LENS_FROM_FAR             # 9.462: the socket's edge, toward which the cable leaves
HOLE_X = tuple(FAR_X + r for r in HOLE_ROWS)  # -12.4, 0.1
HOLE_Y = (-(BOARD_Y / 2 - HOLE_SIDE), BOARD_Y / 2 - HOLE_SIDE)   # -10.5, 10.5
HOLES = (HOLE_ROWS[1] - HOLE_ROWS[0], BOARD_Y - 2 * HOLE_SIDE)  # 12.5 x 21.0: spacing, x by y
LENS_OFFSET = (LENS_FROM_FAR - sum(HOLE_ROWS) / 2, 0.0)        # (6.15, 0): the lens from the hole pattern's centre, toward the socket
HOLDER_BASE = DEPTH - TIP_TO_BASE            # 1.57: the holder's base above the board's back (0.45 over the board's face)

ENVELOPE = (BOARD_X, BOARD_Y, BOARD_T + SOCKET_T)   # the board body: board and socket
LENS_ENVELOPE = (HOLDER, HOLDER, DEPTH - BOARD_T)   # the lens body: from the board's face to the lens tip
EVIDENCE = (f"board {BOARD_Y:g} x {BOARD_X:g} x {BOARD_T:g} mm; holes {HOLE_D:g} mm, {HOLE_SIDE:g} mm in from the short sides, on "
            f"rows {HOLE_ROWS[0]:g} and {HOLE_ROWS[1]:g} mm from the edge without the socket; lens axis {LENS_FROM_FAR:g} mm from "
            f"that edge, centred along it; holder {HOLDER:g} mm square, {HOLDER_H:g} high, barrel {BARREL_D:g} mm; lens tip "
            f"{TIP_TO_BASE:g} mm over the holder's base, {OVERALL:g} mm over the back of the socket, which stands {SOCKET_T:g} mm "
            f"behind the board along its other edge, {SOCKET_X:g} mm in, {SOCKET_Y:g} mm long [verified: {DRAWING}, 2026-12-11]; overall "
            f"25 x 24 x 11.5 mm [verified: {BRIEF}, 2026-12-06]. Not drawn: "
            "components, the sensor's flex")

_MIN = (Align.MIN, Align.MIN, Align.MIN)
_CMIN = (Align.CENTER, Align.CENTER, Align.MIN)


def holes():
    """(x, y) of the four holes in the model's frame (lens axis at the origin)."""
    return [(x, y) for x in HOLE_X for y in HOLE_Y]


def board():
    """The board with its four holes, back face on z = 0, and the cable's socket behind it."""
    b = Pos(FAR_X, -BOARD_Y / 2, 0) * Box(BOARD_X, BOARD_Y, BOARD_T, align=_MIN)
    for x, y in holes():
        b -= Pos(x, y, -0.5) * Cylinder(HOLE_D / 2, BOARD_T + 1, align=_CMIN)
    return b + Pos(EDGE_X - SOCKET_X, -SOCKET_Y / 2, -SOCKET_T) * Box(SOCKET_X, SOCKET_Y, SOCKET_T + 0.01, align=_MIN)


def lens():
    """The holder (on a 0.45 mm pad over the board's face) and the barrel, the lens tip at z = DEPTH."""
    pad = Pos(0, 0, BOARD_T) * Box(HOLDER - 1.0, HOLDER - 1.0, HOLDER_BASE - BOARD_T + 0.01, align=_CMIN)
    h = Pos(0, 0, HOLDER_BASE) * Box(HOLDER, HOLDER, HOLDER_H, align=_CMIN)
    return pad + h + Pos(0, 0, HOLDER_BASE + HOLDER_H - 0.01) * Cylinder(BARREL_D / 2, DEPTH - HOLDER_BASE - HOLDER_H + 0.01, align=_CMIN)


def build():
    return board() + lens()
