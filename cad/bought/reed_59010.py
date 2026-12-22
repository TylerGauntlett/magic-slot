"""Littelfuse 59010 reed sensor, as bought (ADR-0026, S-042): the cover loop's sensor (ICD-02 section 6, T-0178), drawn
in its seats by T-0270. A 3.0 x 9.0 mm cylinder; its two leads are cut to 60 mm and spliced to the loop's wire.
"""
from build123d import Align, Cylinder, Rot, chamfer

SHEET = "https://www.mouser.com/datasheet/2/240/Littelfuse_Reed_Sensors_59010_Datasheet.pdf-934398.pdf"
D, L = 3.0, 9.0               # mm body [verified: SHEET, rev. 02/08/19, read 2026-12-10, via ICD-02 section 6]
END = 0.3                     # mm round-off at each end of the potting [assumed]; the sheet draws the body square
COLOUR = (0.12, 0.12, 0.13, 1.0)   # black potted body [assumed]
EVIDENCE = (f"{D:g} mm across, {L:g} mm long [verified: {SHEET}, rev. 02/08/19, 2026-12-10, via ICD-02 section 6]; "
            f"{END:g} mm end chamfers [assumed]; leads not drawn")
ENVELOPE = (L, D, D)


def build(d=D, length=L):
    """One sensor, its axis on x, centred on the origin."""
    body = Rot(0, 90, 0) * Cylinder(d / 2, length, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    return chamfer(body.edges(), END)
