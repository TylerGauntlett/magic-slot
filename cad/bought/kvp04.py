"""Kamoer KVP04-1.1-24 vacuum pump, as bought (ADR-0026, T-0536): register row S-007.

EVERY SIZE OF THE PUMP THAT THE PAGE DRAWS IS IN THIS FILE: when B-002 step 1 has measured its ports and its body, correct them here
(and the two tubes' ends in demo/components.json if the ports move).

Frame of the model: the 27 x 61 x 27 mm box, centred on the origin, the pump's axis along y with the ports at +y. The middle port stands
on the axis; the other, the suction port, is drawn straight above it (+z): which way round the pump is laid is free, it is round.

The maker publishes the outside box only. The form is as the seller's two photographs show this very pump (label "KVP04-1.1-24"), lengths
scaled off them, about 1 mm. The ports are the ones the maker draws for its sister pump HDVP1 (62 x 27 x 27, the same head by the
pictures): that they are the same here is [assumed] until B-002. Not drawn: wires, labels, lettering.
"""
from build123d import Cylinder, Pos, Rot

CATALOGUE = "https://shop12456.sfstatic.io/upload_dir/shop/slangepumper/catalogues/Kamoer-OEM-Catalogue-2025.pdf"
PHOTO = "https://www.electronicscomp.com/kamoer-24v-0.17a-1100ml-min-mini-vacuum-pump"
SISTER = "https://robu.in/wp-content/uploads/2024/03/10130.pdf"

LENGTH, DIA = 61.0, 27.0         # mm over everything         [verified: CATALOGUE, 2026-12-29] p. 30: "61 x 27 x 27"
PORT_L = 9.0                     # mm out of the face         [assumed] the sister pump's "9" (SISTER p. 3)
PORT_APART = 10.0                # mm middle to middle        [assumed] the sister pump's "10"
PORT_MID = (4.2, 5.5, 2.5)       # mm the middle port, out: shaft, barb, bore      [assumed] the sister's "ø5.5" for the barb; the rest scaled
PORT_EDGE = (4.2, 4.6, 2.5)      # mm the edge port, in: tip, foot, bore           [assumed] the sister's "ø4.2" for the tip; the rest scaled
MOTOR = (24.4, 19.5)             # mm diameter, length        [assumed] scaled off PHOTO
REAR = (4.0, 1.5)                # mm the bearing's boss behind the motor: diameter, length     [assumed] scaled off PHOTO
SEALS = ((4.3, 0.9), (10.6, 0.9))        # mm each black seal: from the face, thickness        [assumed] scaled off PHOTO
SCREWS = (3, 11.0, 3.6)          # the face's screws: how many, on what radius, head           [assumed] as PHOTO and SISTER show

COLOUR = (0.90, 0.87, 0.76, 1.0)       # cream plastic, as the photographs show
DARK = (0.08, 0.08, 0.09, 1.0)
METAL = (0.72, 0.73, 0.75, 1.0)

ENVELOPE = (DIA, LENGTH, DIA)
EVIDENCE = (f"{LENGTH:g} x {DIA:g} x {DIA:g} mm over everything [verified: {CATALOGUE}, 2026-12-29] p. 30; its form as the seller's photographs show it (read 2026-12-30), "
            f"motor, seals and screws scaled off them [assumed]; ports {PORT_L:g} long and {PORT_APART:g} apart [assumed] from the maker's drawing of its sister pump HDVP1 "
            f"({SISTER}). B-002 step 1 measures them. Not drawn: wires, labels")
END = LENGTH / 2                 # y of the ports' ends
FACE = END - PORT_L              # y of the head's face
MOTOR_FACE = -END + REAR[1] + MOTOR[1]           # y where the head ends and the motor starts


def _y(y0, y1, d0, x=0.0, z=0.0):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d0 / 2, abs(y1 - y0))


def body():
    """The plastic head with its two ports, grooved where the seals show."""
    b = _y(MOTOR_FACE, FACE, DIA)
    for at, t in SEALS:
        b -= _y(FACE - at - t, FACE - at, DIA + 1) - _y(FACE - at - t, FACE - at, DIA - 1.0)
    shaft, barb, bore = PORT_MID
    b += _y(FACE - 0.01, END, shaft) + _y(END - 4.0, END - 1.5, barb)
    b -= _y(FACE - 2, END + 1, bore)
    tip, foot, bore = PORT_EDGE
    b += _y(FACE - 0.01, FACE + 4.0, foot, 0, PORT_APART) + _y(FACE + 3.9, END, tip, 0, PORT_APART)
    return b - _y(FACE - 2, END + 1, bore, 0, PORT_APART)


def seals():
    out = None
    for at, t in SEALS:
        s = _y(FACE - at - t, FACE - at, DIA - 0.4) - _y(FACE - at - t - 1, FACE - at + 1, DIA - 1.0)
        out = s if out is None else out + s
    return out


def metal():
    """The motor's can, its rear boss and the screws in the face."""
    m = _y(-END + REAR[1], MOTOR_FACE, MOTOR[0]) + _y(-END, -END + REAR[1] + 0.01, REAR[0])
    n, r, d = SCREWS
    for k in range(n):                                   # one straight across from the edge port, as the sister's drawing has it
        turn = Rot(0, 60 + 360 * k / n, 0)
        m += turn * _y(FACE - 1.0, FACE + 0.8, d, 0, r)
    return m


def bodies():
    return {"body": (body(), COLOUR), "seals": (seals(), DARK), "metal": (metal(), METAL)}
