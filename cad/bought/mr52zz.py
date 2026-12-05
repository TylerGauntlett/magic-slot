"""MR52ZZ miniature ball bearing, as bought (ADR-0026): two of them, stacked on a pin, are the mast's roller in the top
guide rail (ADR-0016 Amendment 2, B2). No register row yet (T-0102 adds it).

Drawn as the bearing looks from outside: outer ring, the two shields set a little into it, inner ring. The races and
balls inside are not drawn: nothing in the machine can see or touch them.
"""
from build123d import Align, Cylinder, Pos

VXB = "https://vxb.com/products/mr52zz-bearing-2x5x2-5mm-miniature-shielded"
OD, ID, W = 5.0, 2.0, 2.5     # mm [verified: VXB, 2026-12-05] "2x5x2.5mm"; SMB's data sheet gives the same (finding T-0126)
RING = 0.5                    # mm radial thickness of each ring seen beside the shield [assumed] no page read states it
SHIELD_SET = 0.1              # mm the shield face sits inside the rings' faces [assumed]
COLOUR = (0.72, 0.73, 0.75, 1.0)   # chrome steel, as the VXB page names the material [verified: VXB, 2026-12-05]
EVIDENCE = (f"outside {OD:g} mm, bore {ID:g} mm, width {W:g} mm, shielded, chrome steel [verified: {VXB}, 2026-12-05]; "
            f"rings {RING:g} mm and the shield's set {SHIELD_SET:g} mm [assumed]: no page read states them")
ENVELOPE = (OD, OD, W)

_MIN = (Align.CENTER, Align.CENTER, Align.MIN)


def build():
    """One bearing, its axis on z, centred on x = y = 0, lower face on z = 0."""
    b = Cylinder(OD / 2, W, align=_MIN) - Cylinder(ID / 2, W, align=_MIN)
    for z in (0.0, W - SHIELD_SET):               # the shields' recess on both faces, between the rings
        b -= Pos(0, 0, z) * (Cylinder(OD / 2 - RING, SHIELD_SET, align=_MIN) - Cylinder(ID / 2 + RING, SHIELD_SET, align=_MIN))
    return b
