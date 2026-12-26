"""Steel dowel pin, DIN 6325 / ISO 8734 A, as bought (ADR-0026): the axle of the mast's roller (ADR-0016 Amendment 2, B2),
2 x 10 mm, register row F-016; and the reach's idler pins (T-0168), 3 x 10 mm, F-014, and 3 x 16 mm, F-015.
"""
from build123d import Align, Cylinder, Pos, chamfer

ZORO = "https://www.zoro.com/i/G3423631/"
D, L = 2.0, 10.0              # mm [verified: ZORO, 2026-12-05] "2mm x 10mm" dowel pin, DIN 6325 / ISO 8734A
END = 0.2                     # mm chamfer at each end [assumed] the standard's form; not on the page
COLOUR = (0.62, 0.63, 0.66, 1.0)   # bright hardened steel [assumed]
EVIDENCE = (f"{D:g} mm across, {L:g} mm long, DIN 6325 / ISO 8734A [verified: {ZORO}, 2026-12-05]; "
            f"{END:g} mm end chamfers [assumed]")
ENVELOPE = (D, D, L)
# The three register rows. Their sizes are in the pages' titles, read for the register (T-0205).
F016 = "https://zoro.com/zoro-select-pin-stainless-steel-a2-2mm-dia-pk10-m515800200010/i/G3414148"
F014 = "https://www.zoro.com/i/G3411759/"
F015 = "https://www.zoro.com/i/G3411725/"
ROWS = {(2.0, 10.0): ("F-016", F016, f"2 x 10 mm [verified: {F016}, 2026-12-11]"),
        (3.0, 10.0): ("F-014", F014, f"3 x 10 mm [verified: {F014}, 2026-12-11]"),
        (3.0, 16.0): ("F-015", F015, f"3 x 16 mm [verified: {F015}, 2026-12-11]")}


def row(d, length):
    """(register row, evidence) of the pin `d` across and `length` long."""
    bom, _, size = ROWS[d, length]
    return bom, f"{size}; {END:g} mm end chamfers [assumed]"


def build(d=D, length=L):
    """One pin, its axis on z, centred on x = y = 0, lower end on z = 0."""
    p = Cylinder(d / 2, length, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return chamfer(p.edges(), END)
