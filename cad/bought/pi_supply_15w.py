"""Raspberry Pi 15 W USB-C power supply, US plug (KSA-15E-051300HU), as bought (ADR-0026, T-0535): register row S-029.

Frame of the model: it lies on its side on the table. The case and its two blades fill a 44 x 45 x 45 mm box centred on the
origin, the blades pointing to +x; the cord leaves the -y side, 7 mm from the case's front, its sleeve drawn outside that box. The
cord and its USB-C plug are the page's run `w-pi-power`. From the maker's product brief RP-008244, "Physical specification",
read in CI (`demo-datasheets`, T-0535). Not drawn: the logo, the holes in the blades.
"""
from build123d import Axis, Box, Compound, Cylinder, Pos, Rot, fillet

BRIEF = ("https://pip-assets.raspberrypi.com/categories/501-raspberry-pi-15w-usb-c-power-supply/documents/"
         "RP-008244-DS-1-15w-usb-c-power-supply-product-brief.pdf")

SIDE, CASE_D = 45.0, 27.0       # mm the square face, the case's depth   [verified: BRIEF, 2026-12-30] "45.00", "45.00", "27.00"
BLADE_L, BLADE_W, BLADE_PITCH = 17.0, 6.3, 12.7   # mm                    [verified: BRIEF, 2026-12-30] "17.00", "6.30", "12.70"
BLADE_T = 1.5                   # mm [assumed] the US plug's usual blade
BLADE_IN = 13.2                 # mm the blades' middle from the side away from the cord [scaled off the drawing]
CORNER_R = 5.0                  # mm [scaled off the drawing]
CORD_IN = 7.0                   # mm the cord's middle behind the case's front [scaled off the drawing]
SLEEVE = ((8.8, 1.5), (6.0, 10.0))   # mm diameter and length of its collar and its sleeve [scaled off the drawing]
PLUG = (12.0, 6.65, 30.0, 6.7)  # mm the USB-C plug: width, thickness, body with its sleeve, tongue  [verified: BRIEF, 2026-12-30] "12", "6.65",
                                # "19.2" + "10.8", "6.7". Not drawn; kept for the lanes that need the plug's room
COLOUR = (0.90, 0.90, 0.89, 1.0)       # white, the register does not say which of the two colours [assumed]
METAL = (0.75, 0.76, 0.78, 1.0)        # "Brass (Ni-plated)"

ENVELOPE = (CASE_D + BLADE_L, SIDE, SIDE)
EVIDENCE = (f"case {SIDE:g} x {SIDE:g} x {CASE_D:g} mm, two blades {BLADE_L:g} x {BLADE_W:g} mm, {BLADE_PITCH:g} apart [verified: {BRIEF}, 2026-12-30]; where the blades "
            f"and the cord stand, the sleeve and the corners scaled off the same drawing; blades {BLADE_T:g} thick, white [assumed]. Not drawn: the logo")
FRONT = -ENVELOPE[0] / 2


def cord_end():
    """Where the cord leaves its sleeve, in the model's frame."""
    return (FRONT + CORD_IN, -SIDE / 2 - sum(length for _, length in SLEEVE), 0.0)


def body():
    b = fillet((Pos(FRONT + CASE_D / 2, 0, 0) * Box(CASE_D, SIDE, SIDE)).edges().filter_by(Axis.X), CORNER_R)
    y = -SIDE / 2
    for d, long in SLEEVE:
        b += Pos(FRONT + CORD_IN, y - long / 2 + 0.01, 0) * Rot(90, 0, 0) * Cylinder(d / 2, long + 0.02)
        y -= long
    return b


def blades():
    return Compound([Pos(-FRONT - BLADE_L / 2, SIDE / 2 - BLADE_IN, s * BLADE_PITCH / 2) * Box(BLADE_L, BLADE_W, BLADE_T) for s in (-1, 1)])


def bodies():
    return {"body": (body(), COLOUR), "blades": (blades(), METAL)}
