"""Kamoer KVP04-1.1-24 vacuum pump, as bought (ADR-0026, T-0536): register row S-007.

EVERY SIZE OF THE PUMP THAT THE PAGE DRAWS IS IN THIS FILE: when B-002 step 1 has measured its ports and its body, correct them here
(and the two tubes' ends in demo/components.json if the ports move).

Frame of the model: the 27 x 61 x 27 mm box, centred on the origin, the pump's axis along y with the ports at +y. The middle port, OUT,
stands on the axis; the edge port, IN (the suction side), is drawn straight above it (+z): which way round the pump is laid is free, it is round.

The sizes are the maker's own drawing of this pump (T-0566; until then its ports were borrowed from a sister pump). It prints 59.5, 19, 27, 24,
9 and twice 4; the rest is scaled off the same picture, which is drawn to scale: its printed sizes come back within 0.05 mm. The pump is
round from end to end: no flat to stand on. Its 59.5 runs from the motor's back to the ports' ends; the boss behind the motor makes it the newer
catalogue's 61. Not drawn: wires, labels, lettering, the tongues between the head's rings, the motor's tab, the sunk seat of the screw beside IN.
"""
from build123d import Cylinder, Pos, Rot

CATALOGUE = "https://shop12456.sfstatic.io/upload_dir/shop/slangepumper/catalogues/Kamoer-OEM-Catalogue-2025.pdf"
DRAWING = "https://robu-prod-media.s3.ap-south-1.amazonaws.com/uploads/2021/12/kamoer-catalog-1-32-92.pdf"     # printed p. 48, "Dimensional drawing"

LENGTH, DIA = 61.0, 27.0         # mm over everything         [verified: CATALOGUE, 2026-12-29] p. 30: "61 x 27 x 27"; "φ27" on DRAWING too
BODY_L = 59.5                    # mm the motor's back to the ports' ends      [verified: DRAWING, 2027-01-01] "59.5"
MOTOR = (24.0, 19.0)             # mm diameter, length        [verified: DRAWING, 2027-01-01] "φ24", "19"
PORT_APART = 9.0                 # mm middle to middle        [verified: DRAWING, 2027-01-01] "9"
PORT_D = 4.0                     # mm outside, both ports     [verified: DRAWING, 2027-01-01] "φ4" twice
PORT_L = 9.0                     # mm out of the face         [assumed] scaled off DRAWING (8.95)
BARB = (4.65, 2.9, 1.4)          # mm OUT's ring near its end: diameter, from where to where before the end      [assumed] scaled off DRAWING; IN has none
BORE = 2.8                       # mm both ports' bore        [assumed] scaled off DRAWING
REAR = (6.0, LENGTH - BODY_L)    # mm the boss behind the motor: diameter [assumed] scaled off DRAWING; length [derived] (1.7 on DRAWING)
SEALS = ((4.0, 1.1), (10.4, 1.1))        # mm each black seal: from the face, thickness        [assumed] scaled off DRAWING
SCREWS = ((80.0, 200.0, 320.0), 11.1, 3.3, 1.3)          # the face's screws: angles from IN against the clock as one looks at the ports, radius, head's diameter and height      [assumed] scaled off DRAWING

COLOUR = (0.90, 0.87, 0.76, 1.0)       # cream plastic, as the photographs show
DARK = (0.08, 0.08, 0.09, 1.0)
METAL = (0.72, 0.73, 0.75, 1.0)

ENVELOPE = (DIA, LENGTH, DIA)
EVIDENCE = (f"{LENGTH:g} x {DIA:g} x {DIA:g} mm over everything [verified: {CATALOGUE}, 2026-12-29] p. 30; motor {MOTOR[0]:g} across and {MOTOR[1]:g} long, both ports "
            f"{PORT_D:g} across and {PORT_APART:g} apart [verified: {DRAWING}, 2027-01-01] printed p. 48, the maker's drawing; ports {PORT_L:g} long, ring, bore, seals, screws and the "
            "motor's boss scaled off that drawing [assumed]. B-002 step 1 measures them. Not drawn: wires, labels")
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
    ring, a, e = BARB
    b += _y(FACE - 0.01, END, PORT_D) + _y(END - a, END - e, ring)
    b += _y(FACE - 0.01, END, PORT_D, 0, PORT_APART)
    return b - _y(FACE - 2, END + 1, BORE) - _y(FACE - 2, END + 1, BORE, 0, PORT_APART)


def seals():
    out = None
    for at, t in SEALS:
        s = _y(FACE - at - t, FACE - at, DIA - 0.4) - _y(FACE - at - t - 1, FACE - at + 1, DIA - 1.0)
        out = s if out is None else out + s
    return out


def metal():
    """The motor's can, its rear boss and the screws in the face."""
    m = _y(-END + REAR[1], MOTOR_FACE, MOTOR[0]) + _y(-END, -END + REAR[1] + 0.01, REAR[0])
    angles, r, d, h = SCREWS
    for a in angles:
        m += Rot(0, a, 0) * _y(FACE - 1.0, FACE + h, d, 0, r)
    return m


def bodies():
    return {"body": (body(), COLOUR), "seals": (seals(), DARK), "metal": (metal(), METAL)}
