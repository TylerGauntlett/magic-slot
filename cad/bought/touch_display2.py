"""Raspberry Pi Touch Display 2, 5-inch, as bought (ADR-0025, ADR-0026): the machine's screen, upright (portrait).
No register row yet (T-0143 adds it).

One body: the panel (glass, display module and the board behind it) and the four corner stand-offs the maker puts on
its back for a Raspberry Pi to be mounted on. Frame of the model: the glass face is the plane y = 0 and the panel goes
back toward +y (into the machine); x across the panel, centred; z up the panel from its bottom edge. The stand-offs'
ends are the back of the model (y = DEPTH), where the screen's printed frame (cad/parts/screen_frame.py) carries it.

What the maker's text states is the outline, the depth and the screws; it publishes the hole positions only as a
drawing that no session has read as text (finding T-0144). The stand-offs are drawn on the Pi 4's 58 x 49 mm hole
pattern, because the maker says a Pi mounts on them directly; how thick the panel is and how long the stand-offs
are is split [assumed]. Not drawn: the flat-cable socket and the power plug (their place is the frame's `SOCKET`), the
board's parts, the glass's black border.
"""
from build123d import Align, Box, Cylinder, Pos, Rot

DOCS = ("https://github.com/raspberrypi/documentation/blob/dca9d9cedacc285d6376b89a3079dfea04a304d2/documentation/"
        "asciidoc/accessories/touch-display-2/")
BRIEF = ("https://pip-assets.raspberrypi.com/categories/1083-raspberry-pi-touch-display-2/documents/"
         "RP-010430-MM-1-touch-display-2-5-inch-product-brief.pdf")

WIDTH = 91.5         # mm across                 [verified: DOCS, 2026-12-05] "91.5 x 143.5 mm"; the brief says 91.5 x 143.4
HEIGHT = 143.5       # mm up (portrait)           [verified: DOCS, 2026-12-05]; the larger of the two figures, so the frame fits either
DEPTH = 16.0         # mm glass to stand-off ends [verified: DOCS, 2026-12-05] "Depth 16 mm" (also read 2026-12-06 in a session)
PRODUCT = "https://raspberrypi.com/products/touch-display-2"
ACTIVE = (62.1, 110.4)   # mm active area        [verified: PRODUCT, 2026-12-05] (ADR-0025's table); its offset from the edges is
                         # published only as a drawing no session has read: drawn centred [assumed]
PIXELS = (720, 1280)     # across, up             [verified: PRODUCT, 2026-12-05] "720 x 1280", portrait (ADR-0025)
SCREW = "M2.5"       # eight in the box           [verified: BRIEF, 2026-12-05] "eight M2.5 mounting screws"
HOLES = (49.0, 58.0) # mm hole pattern, across x up z  [assumed] the Pi 4's 58 x 49 mm pattern, stood upright; the maker's
                     # docs say "four corner stand-offs" carry a Pi directly on the back, the drawing with the numbers is not read
PANEL_T = 6.0        # mm glass, module and board [assumed] of the 16 mm depth
STANDOFF_D = 5.0     # mm                         [assumed] a usual M2.5 stand-off across its flats
COLOUR = (0.08, 0.08, 0.09, 1.0)   # black glass and back [assumed]

ENVELOPE = (WIDTH, DEPTH, HEIGHT)
EVIDENCE = (f"outline {WIDTH:g} x {HEIGHT:g} mm, depth {DEPTH:g} mm [verified: {DOCS}, 2026-12-05]; active area "
            f"{ACTIVE[0]:g} x {ACTIVE[1]:g} mm, {PIXELS[0]} x {PIXELS[1]} pixels [verified: {PRODUCT}, 2026-12-05]; "
            f"{SCREW} screws [verified: {BRIEF}, 2026-12-05]; hole pattern "
            f"{HOLES[0]:g} x {HOLES[1]:g} mm (the Pi 4's), panel {PANEL_T:g} mm thick, stand-offs {STANDOFF_D:g} mm across, "
            "active area centred [assumed]. Not drawn: sockets, board parts, the glass's border")


# What the glass shows, for the blueprint (T-0145): the active area on the glass, in the frame of the model's envelope as
# the manifest boxes it (corner at the envelope's low x, y, z; the glass is the envelope's y = 0 face, looking toward -y).
FACE = {"normal": [0, -1, 0], "centre_mm": [WIDTH / 2, 0.0, HEIGHT / 2], "size_mm": list(ACTIVE), "pixels": list(PIXELS),
        "shows": "the companion app full screen, opening on Home (ADR-0025 decision 4)",
        "evidence": f"active area and pixels [verified: {PRODUCT}, 2026-12-05]; centred on the glass [assumed]"}


def holes():
    """(x, z) of the four stand-offs in the model's frame."""
    return [(sx * HOLES[0] / 2, HEIGHT / 2 + sz * HOLES[1] / 2) for sx in (-1, 1) for sz in (-1, 1)]


def build():
    """The panel and its four stand-offs, one solid, in the frame of the docstring."""
    b = Box(WIDTH, PANEL_T, HEIGHT, align=(Align.CENTER, Align.MIN, Align.MIN))
    for x, z in holes():
        b += Pos(x, PANEL_T, z) * Rot(-90, 0, 0) * Cylinder(STANDOFF_D / 2, DEPTH - PANEL_T,
                                                             align=(Align.CENTER, Align.CENTER, Align.MIN))
    return b


if __name__ == "__main__":
    bb = build().bounding_box()
    print(f"Touch Display 2 (5-inch): {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f} mm, holes {holes()}")
