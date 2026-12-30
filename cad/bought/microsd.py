"""microSD card, as bought (ADR-0026, T-0535): register row S-028 (SanDisk, 32 GB).

Frame of the model: centred on the origin, the contact end at +x and the contacts facing +z, as the card lies in the slot
under the Raspberry Pi: contacts toward the board, label down. From SanDisk's OEM manual, Figures 4 and 5, read in CI
(`demo-datasheets`, T-0535). Not drawn: corner rounds, the label.
"""
from build123d import Align, Box, Compound, Plane, Polyline, Pos, extrude, make_face

MANUAL = "https://cdn-shop.adafruit.com/product-files/1294/P1294+C11713-001SDSDQM-008G-Z35+%281%29.pdf"

LENGTH, WIDTH, THICK = 15.0, 11.0, 1.0   # mm      [verified: MANUAL, 2026-12-30] "15", "11", "1"
END_WIDTH = 9.7                 # mm the contact end   [verified: MANUAL, 2026-12-30] "9.7"
SHOULDER = 6.4                  # mm from the contact end to the full width   [verified: MANUAL, 2026-12-30] "6.4"
NOTCH = (7.9, 1.2, 0.6)         # mm from the contact end, length, depth      [verified: MANUAL, 2026-12-30] "7.9", "1.2", "0.6"
BODY_T, BACK_T = 0.7, 0.1       # mm the card, and the raised back behind the contacts   [verified: MANUAL, 2026-12-30] "0.7", "0.1"
GRIP = 1.8                      # mm of the thick end a fingernail catches [scaled off the same figure]
BACK = (5.6, 14.4)              # mm from the contact end, where the back is raised [scaled off the same figure]
PAD = (0.8, 2.9, 1.1, 1.1, 8)   # mm width, length, pitch, from the end; how many  [verified: MANUAL, 2026-12-30] "0.8", "2.9", "1.1", "1.1"
COLOUR = (0.08, 0.08, 0.09, 1.0)       # black [assumed]
PAD_COLOUR = (0.83, 0.66, 0.25, 1.0)   # gilt [assumed]

ENVELOPE = (LENGTH, WIDTH, THICK)
EVIDENCE = (f"{LENGTH:g} x {WIDTH:g} x {THICK:g} mm, {BODY_T:g} thick before the grip, contact end {END_WIDTH:g} wide to {SHOULDER:g}, notch "
            f"{NOTCH[2]:g} deep at {NOTCH[0]:g}, eight contacts at {PAD[2]:g} [verified: {MANUAL}, 2026-12-30]. That S-028's card is this one is "
            "the standard's. Not drawn: corner rounds, the label")

_CMIN = (Align.CENTER, Align.CENTER, Align.MIN)


def _outline(z, h):
    e, w, s = LENGTH / 2, WIDTH / 2, WIDTH - END_WIDTH
    at, long, deep = NOTCH
    pts = [(e, -w), (e, w - s), (e - SHOULDER + s, w - s), (e - SHOULDER, w), (e - at, w), (e - at, w - deep),
           (e - at - long, w - deep), (e - at - long - deep, w), (-e, w), (-e, -w)]
    return extrude(Plane.XY.offset(z) * make_face(Polyline(*pts, close=True)), h)


def body():
    top = THICK / 2 - BACK_T                      # the contacts' face
    b = _outline(top - BODY_T, BODY_T)
    b += _outline(-THICK / 2, THICK - BODY_T - BACK_T + 0.01) & Pos(-LENGTH / 2 + GRIP / 2, 0, 0) * Box(GRIP, 2 * WIDTH, 2)
    x0, x1 = LENGTH / 2 - BACK[1], LENGTH / 2 - BACK[0]
    return b + Pos((x0 + x1) / 2, -0.4, top - 0.01) * Box(x1 - x0, WIDTH - 2.0, BACK_T + 0.01, align=_CMIN)


def pads():
    w, long, pitch, end, n = PAD
    return Compound([Pos(LENGTH / 2 - end - long / 2, -WIDTH / 2 + END_WIDTH / 2 + (i - (n - 1) / 2) * pitch, THICK / 2 - BACK_T) *
                     Box(long, w, 0.03, align=_CMIN) for i in range(n)])


def bodies():
    return {"body": (body(), COLOUR), "contacts": (pads(), PAD_COLOUR)}
