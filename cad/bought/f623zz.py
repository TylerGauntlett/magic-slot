"""An idler of two F623ZZ flanged ball bearings back to back, as bought (ADR-0026; ADR-0016 Amendment 3, C3).

The two bearings are drawn as one body: they turn together on their pin. Flanges at the two ends, so the belt runs in
the 6.0 mm channel between them. Frame: the bore's axis on z, centred on x = y = 0, the lower flange's face on z = 0.
No register row yet (bom, T-0102).
"""
from build123d import Align, Cylinder, Pos

ZORO = "https://www.zoro.com/ezo-ball-bearing-01181in-dia-49-lb-flanged-f623hzzp6mc3srl/i/G2403110"
BORE, OD, W = 3.0, 10.0, 4.0          # mm [verified: ZORO, 2026-12-05] 3 x 10 x 4
FLANGE_D, FLANGE_T = 11.5, 1.0        # mm [verified: ZORO, 2026-12-05]
N = 2                                 # bearings per idler (ADR-0016 Amendment 3, C3)
H = N * W                             # 8.0 mm
COLOUR = (0.78, 0.79, 0.81, 1.0)      # bright steel shields [assumed]
EVIDENCE = (f"two F623ZZ back to back: {BORE:g} x {OD:g} x {W:g} mm each, flange {FLANGE_D:g} x {FLANGE_T:g} "
            f"[verified: {ZORO}, 2026-12-05]; 175 N static [verified: https://vxb.com/products/f623zz-flanged-ball-bearing-3x10x4mm-shielded-chro, 2026-12-05]")
ENVELOPE = (FLANGE_D, FLANGE_D, H)


def build():
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    b = Cylinder(OD / 2, H, align=c)
    b += Cylinder(FLANGE_D / 2, FLANGE_T, align=c)
    b += Pos(0, 0, H - FLANGE_T) * Cylinder(FLANGE_D / 2, FLANGE_T, align=c)
    return b - Pos(0, 0, -0.01) * Cylinder(BORE / 2, H + 0.02, align=c)
