"""BIGTREETECH SKR Mini E3 V3.0 control board, as bought (ADR-0026, T-0535): register row S-017.

Frame of the model: the board's outline centred on the origin in x and y, component side up, as the maker's SIZE drawing
shows it: the POWER terminal at -x, the terminals and end-stop sockets along -y, the motor sockets along +y, the USB and
microSD sockets at +x. In z the origin is the middle of the 20 mm box the parts list keeps for the board with its plugs
in, so the underside is z = -10; the tallest thing drawn ends about 8 mm below that box's top.

Outline, holes and the two sockets at +x are printed on the SIZE drawing (rendered in CI, `demo-datasheets`, T-0535, at the commit
`elec-board` reads); the other connectors are scaled off it (13.9 px a mm of its 2,000 px view, good to about 0.2 mm).
Every height is [assumed]: the drawing is flat, and no page read gives one. Not drawn: small components, lettering.
"""
from build123d import Align, Axis, Box, Compound, Plane, Polyline, Pos, RegularPolygon, extrude, fillet, make_face

DRAWING = "https://github.com/bigtreetech/BIGTREETECH-SKR-mini-E3"   # hardware/…V3.0/Hardware/BTT E3 SKR MINI V3.0_SIZE_20220301.pdf at d7fd822

LENGTH, WIDTH = 103.75, 70.25   # mm                              [verified: DRAWING, 2026-12-30] "103.75", "70.25"
CHAMFER = 7.05                  # mm the corner at the X motor's socket [scaled off the drawing]
CORNER_R = 2.0                  # mm the other three              [scaled off the drawing]
HOLES = [(23.39, 67.03), (85.55, 67.23), (5.53, 32.05), (37.34, 29.41), (101.22, 2.56)]   # mm from the corner at POWER and the terminals
                                #                                 [verified: DRAWING, 2026-12-30] as ICD-02 section 7
HOLE_D = 3.7                    # mm [scaled off the drawing]
PCB_T = 1.6                     # mm [assumed] as cad/parts/bin_shell.py PCB
BOX_Z = 20.0                    # mm the stated box, plugs included [assumed]

# (x0, x1, y0, y1) from the same corner, scaled off the drawing but for the two marked; the height of each kind [assumed]
WHITE = (7.0, [(6.9, 19.6, 63.6, 69.4), (27.1, 39.8, 63.6, 69.4), (40.6, 53.3, 63.6, 69.4), (53.9, 66.7, 63.6, 69.4), (67.4, 80.2, 63.6, 69.4),   # the five motor sockets
               (41.0, 48.6, 0.2, 6.3), (49.2, 56.8, 0.2, 6.3), (57.4, 65.0, 0.2, 6.3), (65.6, 73.3, 0.2, 6.3), (73.9, 81.5, 0.2, 6.3),
               (82.1, 89.7, 0.2, 6.3), (90.4, 98.0, 0.2, 6.3),                                       # FAN2 FAN0 X- Y- Z-STOP THB TH0
               (49.1, 56.7, 13.1, 19.1), (57.4, 65.0, 13.1, 19.1), (65.5, 75.7, 13.2, 19.1), (76.2, 86.4, 13.2, 19.1),   # FAN1 PS-ON PWR-DET E0-STOP
               (76.0, 86.2, 24.7, 30.5), (87.7, 93.6, 12.9, 28.3)])                                    # NEOPIXEL Z-PROBE
GREEN = (10.0, [(3.2, 13.4, 0.4, 10.4), (16.6, 26.6, 0.2, 10.3), (27.5, 37.5, 0.2, 10.3)])           # POWER HB E0
DARK = (9.0, [(95.0, 103.5, 7.1, 27.1)])                                                              # EXP1
CHIP = (1.6, [(55.2, 63.8, 30.1, 38.5)])                                                              # the processor
FUSE = (8.0, [(3.2, 18.2, 11.4, 16.4)])
HEATSINK = (9.0, 1.0, 7, [(3.2, 79.2, 47.1, 56.2)])   # height, thickness of its foot and fins, fins: one bar over the four drivers [assumed but for its outline]
CAPS = (6.5, 7.7, [(23.7, 59.7), (43.7, 59.7), (63.6, 59.7), (81.7, 59.7), (12.6, 25.4)])            # diameter; height [assumed]; middles
CARD_SOCKET = (93.5, 105.1, WIDTH - 16.49, WIDTH - 2.79, 1.8)     # y [verified: DRAWING, 2026-12-30] "2.79", "16.49"
USB = (99.4, 105.3, WIDTH - 30.26, WIDTH - 21.88, 3.9)            # y [verified: DRAWING, 2026-12-30] "21.88", "30.26"

COLOUR = (0.06, 0.07, 0.09, 1.0)        # black board [assumed]
WHITE_COLOUR = (0.88, 0.87, 0.82, 1.0)  # [assumed]
GREEN_COLOUR = (0.16, 0.50, 0.28, 1.0)  # [assumed]
METAL_COLOUR = (0.70, 0.71, 0.73, 1.0)

ENVELOPE = (LENGTH, WIDTH, BOX_Z)
EVIDENCE = (f"board {LENGTH:g} x {WIDTH:g} mm, five holes at {', '.join(f'({x:g}, {y:g})' for x, y in HOLES)}, the microSD and USB sockets' places along the +x edge "
            f"[verified: {DRAWING}, 2026-12-30] (the SIZE drawing of the V3.0); the other connectors, the holes' {HOLE_D:g} mm and the cut corner scaled off it, about 0.2 mm; every height, and "
            f"the {PCB_T:g} mm board [assumed]. Not drawn: small components, lettering")

_MIN = (Align.MIN, Align.MIN, Align.MIN)
UNDER = -BOX_Z / 2
TOP = UNDER + PCB_T


def _block(x0, x1, y0, y1, h, z=0.0):
    return Pos(x0 - LENGTH / 2, y0 - WIDTH / 2, TOP + z) * Box(x1 - x0, y1 - y0, h, align=_MIN)


def _round(x, y, z, r, h, sides=16):
    """A round thing as a prism: this part has sixteen of them, and one part's meshes may take 60 kB (ADR-0026 decision 6)."""
    return Pos(x - LENGTH / 2, y - WIDTH / 2, 0) * extrude(Plane.XY.offset(z) * RegularPolygon(r, sides), h)


def board():
    a, b, c = LENGTH / 2, WIDTH / 2, CHAMFER
    p = extrude(Plane.XY.offset(UNDER) * make_face(Polyline((-a, -b), (a, -b), (a, b), (-a + c, b), (-a, b - c), close=True)), PCB_T)
    square = [e for e in p.edges().filter_by(Axis.Z) if abs(abs(e.center().X) - a) < 0.01 and abs(abs(e.center().Y) - b) < 0.01]
    p = fillet(square, CORNER_R)
    for x, y in HOLES:
        p -= _round(x, y, UNDER - 0.5, HOLE_D / 2, PCB_T + 1)
    return p


def sockets():
    """The plug-in sockets, each a shroud open at the top."""
    h, at = WHITE
    return Compound([_block(*r, h) - _block(r[0] + 0.8, r[1] - 0.8, r[2] + 0.8, r[3] - 0.8, h, 1.5) for r in at])


def terminals():
    """The three screw terminals, two screws each."""
    h, at = GREEN
    out = []
    for i, (x0, x1, y0, y1) in enumerate(at):
        t = _block(x0, x1, y0, y1, h)
        for k in (0.25, 0.75):
            x, y = (x0 + 6.9, y0 + k * (y1 - y0)) if i == 0 else (x0 + k * (x1 - x0), y1 - 6.9 + 1.5)
            t -= _round(x, y, TOP + h - 1.5, 1.9, 2.0, 8)
        out.append(t)
    return Compound(out)


def metal():
    h, t, n, ((x0, x1, y0, y1),) = HEATSINK
    sink = [_block(x0, x1, y0, y1, t, 1.0)]
    sink += [_block(x0, x1, y, y + t * 0.7, h - 2.0, 1.99) for y in (y0 + k * (y1 - y0 - t * 0.7) / (n - 1) for k in range(n))]
    d, ch, at = CAPS
    s = sink[0]
    for f in sink[1:]:
        s += f
    return Compound([s, _block(*CARD_SOCKET), _block(*USB)] +
                    [_round(x, y, TOP, d / 2, ch) for x, y in at])


def dark():
    h, (r,) = DARK
    return Compound([_block(*r, h) - _block(r[0] + 1, r[1] - 1, r[2] + 1, r[3] - 1, h, 2.0)] + [_block(*q, k) for k, at in (CHIP, FUSE) for q in at])


def bodies():
    return {"body": (board(), COLOUR), "sockets": (sockets(), WHITE_COLOUR), "terminals": (terminals(), GREEN_COLOUR),
            "metal": (metal(), METAL_COLOUR), "dark": (dark(), (0.10, 0.10, 0.11, 1.0))}
