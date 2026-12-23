"""Flat washer M3, DIN 125-1A, stainless, as bought (ADR-0026). Register row F-022 (Zoro G5355725).

Drawn where the washer is part of the design: under the heads of the root block's two M3 screws (T-0358), whose seats in
the print would otherwise be at their limit. Frame: axis on z, centred on x = y = 0, lower face on z = 0.
"""
from build123d import Align, Cylinder, Pos

PAGE = "https://zoro.com/zoro-select-flat-washer-for-screw-size-m3-stainless-steel-plain-finish-50-pk-m514200300001/i/G5355725"
OD, ID = 7.0, 3.38            # mm [verified: PAGE, 2026-12-22, read by T-0320]
T = 0.5                       # mm, 0.45 to 0.55 [verified: PAGE, 2026-12-22, read by T-0320]
COLOUR = (0.76, 0.77, 0.79, 1.0)   # stainless
EVIDENCE = f"{OD:g} mm outside, {ID:g} inside, {T:g} thick (0.45 to 0.55), DIN 125-1A [verified: {PAGE}, 2026-12-22]"
ENVELOPE = (OD, OD, T)


def build():
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    return Cylinder(OD / 2, T, align=c) - Pos(0, 0, -0.01) * Cylinder(ID / 2, T + 0.02, align=c)
