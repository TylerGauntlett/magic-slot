"""5 V COB LED strip, 5 mm wide, as bought and cut (ADR-0026): register row S-004. The photo station's two lights are a
75 mm piece each, three of the strip's 25 mm cuts (ICD-06 section 1, T-0208), lying emitting face up in bay 1's seats
(cad/parts/photo_station.py, T-0217).

One body: the flexible board with its adhesive tape underneath and the continuous phosphor line on top. Frame of the
model: the board's underside on z = 0, its low corner at x = y = 0; the strip runs along y, the phosphor faces +z.
"""
from build123d import Align, Box, Pos

PAGE = "https://www.superlightingled.com/5mm-thin-dimmable-white-5v-battery-powered-cob-led-strip-light-320-chips-m-p-6582.html"

WIDTH = 5.0          # mm                    [verified: PAGE, 2026-12-04] "5mm" wide (register S-004's source, via release/bom/bom.csv)
CUT = 25.0           # mm cut pitch           [verified: PAGE, 2026-12-04] "cut every 25 mm" (register S-004)
LENGTH = 3 * CUT     # 75 mm: the longest whole cut that fits bay 1's 90.3 mm [assumed] (chosen in ICD-06 section 1, T-0208)
THICK = 2.0          # mm board, tape and phosphor together [assumed] (photo_station.STRIP_T; no page read states it)
LINE_W = 3.0         # mm the yellow phosphor line across [assumed]
LINE_T = 0.6         # mm of THICK that is the phosphor line [assumed]
COLOUR = (0.93, 0.93, 0.90, 1.0)       # white board [assumed]
LINE_COLOUR = (0.98, 0.85, 0.35, 1.0)  # yellow phosphor [assumed]

ENVELOPE = (WIDTH, LENGTH, THICK)
EVIDENCE = (f"{WIDTH:g} mm wide, cut every {CUT:g} mm [verified: {PAGE}, 2026-12-04]; drawn {LENGTH:g} mm, three cuts "
            f"(ICD-06 section 1); {THICK:g} mm thick with a {LINE_W:g} mm phosphor line [assumed]: no page read states them")


def build():
    """The cut strip as one solid, in the frame of the docstring."""
    board = Box(WIDTH, LENGTH, THICK - LINE_T, align=(Align.MIN, Align.MIN, Align.MIN))
    line = Pos((WIDTH - LINE_W) / 2, 0, THICK - LINE_T) * Box(LINE_W, LENGTH, LINE_T, align=(Align.MIN, Align.MIN, Align.MIN))
    return board + line
