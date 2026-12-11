"""GT2 pulley, 16 teeth, 5 mm bore, as bought (ADR-0026): the reach drive's pulley (ADR-0016 Amendment 3, C3).

Frame: the bore's axis on z, centred on x = y = 0, the hub's end on z = 0; the teeth run between the two flanges at
the top. No register row yet (bom, T-0102).
"""
import math

from build123d import Align, Cylinder, Pos

URL = "https://solarbotics.com/?p=88376"   # Solarbotics SKU 14400, "16 Tooth GT2", "5mm bore", "1.5 x 1.1 x 1.1 cm" (T-0202)
TEETH, PITCH = 16, 2.0                # [verified: URL, 2026-12-11] 16T GT2, 5 mm bore
BORE = 5.0
PITCH_D = TEETH * PITCH / math.pi     # 10.19 mm [derived]
TIP_D = PITCH_D - 2 * 0.254           # mm outside the teeth: pitch line 0.254 mm outside the tips, the GT2 standard [assumed]
FLANGE_D = 13.0                       # mm [assumed] section_check.py PULLEY_FLANGE_R 6.5. The page's 15 x 11 x 11 does not say
                                      # which figure is the flange: if 15, the flange reaches 1.0 mm further (T-0202 finding)
FLANGE_T = 1.0                        # mm [assumed]
TEETH_H = 6.0                         # mm the belt's width: the channel b + 1 to b + 7 [derived]
HUB_D, HUB_H = 9.0, 3.0               # mm [assumed] grub-screw hub, so overall 11 mm as the seller's "15 x 11 x 11"
LENGTH = HUB_H + 2 * FLANGE_T + TEETH_H   # 11.0 mm
COLOUR = (0.72, 0.73, 0.75, 1.0)      # aluminium [assumed]
EVIDENCE = (f"GT2, {TEETH} teeth, {BORE:g} mm bore, 15 x 11 x 11 mm overall [verified: {URL}, 2026-12-11]; "
            f"flange {FLANGE_D:g} mm, hub {HUB_D:g} x {HUB_H:g} mm [assumed]")
ENVELOPE = (FLANGE_D, FLANGE_D, LENGTH)


def build():
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    p = Cylinder(HUB_D / 2, HUB_H, align=c)
    p += Pos(0, 0, HUB_H) * Cylinder(FLANGE_D / 2, FLANGE_T, align=c)
    p += Pos(0, 0, HUB_H + FLANGE_T) * Cylinder(TIP_D / 2, TEETH_H, align=c)
    p += Pos(0, 0, HUB_H + FLANGE_T + TEETH_H) * Cylinder(FLANGE_D / 2, FLANGE_T, align=c)
    return p - Pos(0, 0, -0.01) * Cylinder(BORE / 2, LENGTH + 0.02, align=c)
