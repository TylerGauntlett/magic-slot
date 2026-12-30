"""Raspberry Pi 4 Model B, as bought (ADR-0026, T-0535): register row S-001.

Frame of the model: the board's outline (85 x 56) is centred on the origin in x and y, with the microSD end at -x, the USB
and Ethernet end at +x, the USB-C and HDMI edge at -y and the pin header at +y. In z the origin is the middle of the 17 mm
box the parts list states, so the board's underside is z = -8.5 and the USB sockets end 0.5 above that box: 1.5 of board
and "Z=16.0". The sockets that overhang the board's edges are drawn overhanging (3 mm at +x, up to 2.5 at -y).

Places and heights ("Z=") are the maker's mechanical drawing RP-008343, read in CI (`demo-datasheets`, T-0535). A figure the
drawing prints is quoted beside it. A socket's outline without a printed figure is scaled off the same drawing (9.75 px a mm
of its 2,000 px view), good to about 0.2 mm. Not drawn: small components, lettering, insides of the sockets.
"""
from build123d import Align, Axis, Box, Compound, Cylinder, Pos, Rot, fillet

DRAWING = ("https://pip-assets.raspberrypi.com/categories/545-raspberry-pi-4-model-b/documents/"
           "RP-008343-DS-1-raspberry-pi-4-mechanical-drawing.pdf")

LENGTH, WIDTH = 85.0, 56.0      # mm the board                     [verified: DRAWING, 2026-12-30] "85", "56"
CORNER_R = 3.0                  # mm                               [verified: DRAWING, 2026-12-30] "CORNER RADIUS = 3.0mm"
HOLE_D, HOLE_IN = 2.7, 3.5      # mm; in from the edges            [verified: DRAWING, 2026-12-30] "2.7", "3.5"
HOLE_PITCH = (58.0, 49.0)       # mm                               [verified: DRAWING, 2026-12-30] "58", "49"
PCB_T = 1.5                     # mm [assumed] the drawing gives no thickness; as lanes/elec/scripts/pi_reach.py PCB_T
BOX_Z = 17.0                    # mm the stated box, on whose middle the origin sits

# (x0, x1, y0, y1, height) from the board's corner at the microSD end and the USB-C edge, over the board's top face.
# Heights [verified: DRAWING, 2026-12-30] "Z=…"; middles as noted; the rest of each outline scaled off the drawing.
METAL = {
    "USB-C": (6.9, 15.6, -1.25, 6.15, 3.2),            # "7.7" from the first hole: x 11.2
    "micro HDMI 0": (22.9, 29.1, -1.4, 6.55, 3.0),     # "14.8" on: x 26.0
    "micro HDMI 1": (36.4, 42.6, -1.4, 6.55, 3.0),     # "13.5" on: x 39.5
    "Ethernet": (66.65, 88.0, 38.0, 53.5, 13.5),       # y "45.75"
    "USB upper": (70.4, 88.0, 20.45, 33.55, 16.0),     # y "27"
    "USB lower": (70.4, 88.0, 2.45, 15.55, 16.0),      # y "9"
    "processor": (21.75, 36.75, 25.0, 40.0, 2.4),      # "25.75" from the first hole, "32.5" up
}
DARK = {
    "pin header": (7.1, 57.9, 50.0, 55.0, 2.5),        # "29" from the holes, on their line; its plastic is 2.5 high [assumed]
    "camera socket": (45.0, 49.0, 0.3, 22.7, 5.5),     # "7" on from HDMI 1, "11.5" up
    "display socket": (2.0, 6.0, 16.8, 39.2, 5.5),     # "4", "24.5" over the holes' line
    "audio": (50.5, 57.5, 0.0, 12.5, 6.0),             # "7.5" on from the camera socket
    "memory": (39.0, 50.5, 25.0, 40.0, 1.0),           # height [assumed]
}
AUDIO_NOSE = (54.0, 6.0, 2.5)   # mm x, diameter, how far past the edge  [verified: DRAWING, 2026-12-30] for x; the rest scaled off it
PINS = (20, 2, 2.54, 0.64, 8.5) # header pins: columns, rows, pitch, square [assumed: the usual 0.1 in header], top [verified: DRAWING, 2026-12-30] "Z=8.5"
SLOT = (0.6, 14.4, 14.0, 1.6)   # mm the microSD slot under the board: x0, x1, width, depth [assumed] the drawing shows the top side only
SLOT_Y = WIDTH / 2              # mm its middle [assumed]
CHANNEL = (11.4, 1.1, 0.2)      # mm the card's way through it: width, height, below the board [assumed]

COLOUR = (0.05, 0.32, 0.14, 1.0)       # green board [assumed]
METAL_COLOUR = (0.72, 0.73, 0.75, 1.0)
DARK_COLOUR = (0.07, 0.07, 0.08, 1.0)
PIN_COLOUR = (0.83, 0.66, 0.25, 1.0)

ENVELOPE = (LENGTH, WIDTH, BOX_Z)
EVIDENCE = (f"board {LENGTH:g} x {WIDTH:g} mm, corners {CORNER_R:g}, four {HOLE_D:g} mm holes {HOLE_PITCH[0]:g} x {HOLE_PITCH[1]:g} apart, "
            f"{HOLE_IN:g} in; sockets' middles and heights (USB 16.0, Ethernet 13.5, flat-cable sockets 5.5, header 8.5) "
            f"[verified: {DRAWING}, 2026-12-30]; the sockets' outlines scaled off the same drawing, about 0.2 mm; board {PCB_T:g} mm thick, "
            "the microSD slot under it and the header's pins [assumed]. Not drawn: small components, lettering, insides")

_MIN = (Align.MIN, Align.MIN, Align.MIN)
UNDER = -BOX_Z / 2               # z of the board's underside
TOP = UNDER + PCB_T


def _block(x0, x1, y0, y1, h, z=None):
    return Pos(x0 - LENGTH / 2, y0 - WIDTH / 2, TOP if z is None else z) * Box(x1 - x0, y1 - y0, h, align=_MIN)


def board():
    b = Pos(0, 0, UNDER + PCB_T / 2) * Box(LENGTH, WIDTH, PCB_T)
    b = fillet(b.edges().filter_by(Axis.Z), CORNER_R)
    for i in (0, 1):
        for j in (0, 1):
            b -= Pos(HOLE_IN + i * HOLE_PITCH[0] - LENGTH / 2, HOLE_IN + j * HOLE_PITCH[1] - WIDTH / 2, UNDER + PCB_T / 2) * Cylinder(HOLE_D / 2, PCB_T + 1)
    return b


def metal():
    m = [_block(*v) for v in METAL.values()]
    x0, x1, w, d = SLOT
    slot = _block(x0, x1, SLOT_Y - w / 2, SLOT_Y + w / 2, d, UNDER - d)
    cw, ch, gap = CHANNEL
    slot -= _block(x0 - 1, x1 - 0.4, SLOT_Y - cw / 2, SLOT_Y + cw / 2, ch, UNDER - gap - ch)
    out = m[0]
    for s in (*m[1:], slot):
        out += s
    return out


def dark():
    out = None
    for v in DARK.values():
        out = _block(*v) if out is None else out + _block(*v)
    x, d, past = AUDIO_NOSE
    return out + Pos(x - LENGTH / 2, -WIDTH / 2 - past / 2, TOP + 3.0) * Rot(90, 0, 0) * Cylinder(d / 2, past)


def pins():
    n, rows, pitch, sq, top = PINS
    cx, cy = HOLE_IN + HOLE_PITCH[0] / 2, HOLE_IN + HOLE_PITCH[1]
    return Compound([_block(cx + (i - (n - 1) / 2) * pitch - sq / 2, cx + (i - (n - 1) / 2) * pitch + sq / 2,
                            cy + (j - (rows - 1) / 2) * pitch - sq / 2, cy + (j - (rows - 1) / 2) * pitch + sq / 2, top - 2.5, TOP + 2.5)
                     for i in range(n) for j in range(rows)])


def bodies():
    return {"body": (board(), COLOUR), "metal": (metal(), METAL_COLOUR), "dark": (dark(), DARK_COLOUR), "pins": (pins(), PIN_COLOUR)}
