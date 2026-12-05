"""Steel dowel pin, DIN 6325 / ISO 8734 A, as bought (ADR-0026): the axle of the mast's roller (ADR-0016 Amendment 2, B2),
2 x 10 mm. No register row yet (T-0102 adds it).
"""
from build123d import Align, Cylinder, Pos, chamfer

ZORO = "https://www.zoro.com/i/G3423631/"
D, L = 2.0, 10.0              # mm [verified: ZORO, 2026-12-05] "2mm x 10mm" dowel pin, DIN 6325 / ISO 8734A
END = 0.2                     # mm chamfer at each end [assumed] the standard's form; not on the page
COLOUR = (0.62, 0.63, 0.66, 1.0)   # bright hardened steel [assumed]
EVIDENCE = (f"{D:g} mm across, {L:g} mm long, DIN 6325 / ISO 8734A [verified: {ZORO}, 2026-12-05]; "
            f"{END:g} mm end chamfers [assumed]")
ENVELOPE = (D, D, L)


def build(d=D, length=L):
    """One pin, its axis on z, centred on x = y = 0, lower end on z = 0."""
    p = Cylinder(d / 2, length, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return chamfer(p.edges(), END)
