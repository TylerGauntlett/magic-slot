"""B-003 coupon TC-02: three bottomless card pockets in one frame, to find the smallest pocket a real card drops into.

Lay the frame on a flat table and drop cards in. Pockets are marked by 1, 2 and 3 notches in the front wall.
Sizes are the pocket opening as modelled; card sizes are from docs/ARCHITECTURE.md (63 x 88 mm nominal,
63.5 x 88.9 mm by the inch definition) and the 64.5 x 89.5 mm pocket is the spec pocket (evidence audit C-07).
"""
from build123d import Align, Box, Pos, RectangleRounded, extrude

POCKETS = (          # (width X, length Y) in mm
    (63.5, 88.5),    # 1 notch: 63 x 88 card + 0.25 mm per side [assumed clearance]
    (64.0, 89.4),    # 2 notches: 63.5 x 88.9 card + 0.25 mm per side [assumed clearance]
    (64.5, 89.5),    # 3 notches: spec pocket; 0.5 / 0.3 mm per side on a 63.5 x 88.9 card
)
WALL = 2.0           # mm [assumed]; five 0.4 mm lines
HEIGHT = 5.0         # mm; holds about 16 cards at 0.305 mm
CORNER_R = 1.0       # mm inside corner radius, well under the card's 2.5 mm corner
NOTCH = 1.5          # mm

_MIN = (Align.MIN, Align.MIN, Align.MIN)


def build():
    length = sum(w for w, _ in POCKETS) + WALL * (len(POCKETS) + 1)
    depth = max(l for _, l in POCKETS) + 2 * WALL
    frame = Box(length, depth, HEIGHT, align=_MIN)
    x = WALL
    for n, (w, l) in enumerate(POCKETS, start=1):
        frame -= Pos(x, WALL, 0) * extrude(RectangleRounded(w, l, CORNER_R, align=(Align.MIN, Align.MIN)), HEIGHT)
        for k in range(n):
            cx = x + w / 2 + (k - (n - 1) / 2) * 2 * NOTCH
            frame -= Pos(cx - NOTCH / 2, 0, HEIGHT - 1) * Box(NOTCH, WALL / 2, 1, align=_MIN)
        x += w + WALL
    return frame
