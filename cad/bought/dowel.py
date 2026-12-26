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
# The three rows: size -> (register row, its page). The register's reader took the sizes from the pages (T-0205).
ROWS = {(2.0, 10.0): ("F-016", "https://zoro.com/zoro-select-pin-stainless-steel-a2-2mm-dia-pk10-m515800200010/i/G3414148"),
        (3.0, 10.0): ("F-014", "https://www.zoro.com/i/G3411759/"),
        (3.0, 16.0): ("F-015", "https://www.zoro.com/i/G3411725/")}


def row(d, length):
    """(register row, evidence) of the pin `d` across and `length` long."""
    bom, page = ROWS[d, length]
    return bom, f"{d:g} mm across, {length:g} mm long [verified: {page}, 2026-12-11]; {END:g} mm end chamfers [assumed]"


def build(d=D, length=L):
    """One pin, its axis on z, centred on x = y = 0, lower end on z = 0."""
    p = Cylinder(d / 2, length, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return chamfer(p.edges(), END)
