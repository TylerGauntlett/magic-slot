"""One half of the Adafruit 5467 magnetic connector, six pins, as bought (ADR-0026): register row S-051. The joint contacts
that carry the cover loop from base to base (ADR-0027, ICD-02 section 6); one pair at every joint.

The maker's figures and our reading of them stand once, in cad/parts/bin_shell.py `CONTACT_HALF`, which the seats are cut
from (T-0202); `half()` is given one of its rows.

Frame of the model: the contact face (the nose's end) is x = 0 and the half goes back toward +x, its long side along y, centred
on y = z = 0. Racetracks: the nose, then the flange, then the body at the nose's size, then six solder pins.

Left out: the contacts in the face (sprung in the socket, flat in the plug: they stand within 1 mm of it) and the magnets' seams.
"""
from build123d import Align, Cylinder, Plane, Pos, SlotOverall, extrude

PLUG = "https://cdn-shop.adafruit.com/product-files/5467/magcon+2.2mm+M_v2.jpg"
SOCKET = "https://cdn-shop.adafruit.com/product-files/5467/magcon+2.2mm+F_v2.jpg"

PINS, PITCH = 6, 2.2      # [verified: PLUG, 2026-12-11] (read through CI by T-0202)
BODY = 2.5                # mm the body behind the flange             [assumed]: the side views' chains carry no label
TAIL_L, TAIL_D = 3.0, 0.8 # mm a solder pin past the body             [assumed]: same
COLOUR = (0.10, 0.10, 0.11, 1.0)    # black moulding [assumed]
EVIDENCE = (f"flange and nose, across and high, {PINS} pins at {PITCH:g} mm [verified: {PLUG} and {SOCKET}, 2026-12-11, read through CI (T-0202)]; the flange's thickness and "
            f"the nose's length are our reading of unlabelled dimension chains, the {BODY:g} mm body behind the flange and the {TAIL_L:g} mm solder pins are [assumed]: B-006 "
            f"measures a half")


def _track(y, z, t):
    """A racetrack y by z, t thick, from x = 0 on."""
    return extrude(Plane.YZ * SlotOverall(y, z), t)


def half(row):
    """`row`: (flange y, flange z, flange thickness, nose y, nose z, nose in front of the flange)."""
    fy, fz, ft, ny, nz, nf = row
    s = _track(ny, nz, nf + ft + BODY) + Pos(nf, 0, 0) * _track(fy, fz, ft)
    for k in range(PINS):
        s += Pos(nf + ft + BODY, (k - (PINS - 1) / 2) * PITCH, 0) * (Plane.YZ.location * Cylinder(TAIL_D / 2, TAIL_L, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    return s


def envelope(row):
    fy, fz, ft, ny, nz, nf = row
    return (nf + ft + BODY + TAIL_L, fy, fz)
