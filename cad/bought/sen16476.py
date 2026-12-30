"""SparkFun Qwiic MicroPressure, SEN-16476, as bought (ADR-0026, T-0536): register row S-049, with Honeywell's MPRLS0025PA00001A on it.

Frame of the model: the board's middle in x and y, seen from above with the six solder holes at -y and a Qwiic socket at each x end.
In z the origin is the middle of the 8 mm the machine keeps for it (lanes/mech/base_layout.py): the board's underside is z = -4 and the
sensor's port ends at z = +3.4. Not drawn: resistors, capacitors, the light, lettering.
"""
from build123d import Axis, Box, Compound, Cylinder, Pos, Rot, fillet

GUIDE = "https://learn.sparkfun.com/tutorials/sparkfun-qwiic-micropressure-hookup-guide/all"
BOARD_FILE = "https://github.com/sparkfun/MicroPressure_Sensor"
SENSOR = "https://www.farnell.com/datasheets/2548296.pdf"

SIDE = 25.4              # mm square               [verified: GUIDE, 2026-12-30] the dimension picture: "1.00inch", "1.00"
HOLE_IN = 2.54           # mm in from the edges    [verified: GUIDE, 2026-12-30] "0.10"
HOLE_D = 3.302           # mm                      [verified: BOARD_FILE, 2026-12-30] the board file's STAND-OFF, drill 3.302
PCB_T = 1.6              # mm [assumed] as cad/parts/bin_shell.py PCB["sensor"]
PINS = (6, 2.54, 1.0, 1.27)      # solder holes: how many, pitch, drill [assumed], in from the front edge [verified: BOARD_FILE, 2026-12-30] y 1.27, x 6.35 to 19.05
CHIP = (5.0, 0.6)        # mm its base, square and thick        [verified: SENSOR, 2026-12-30] p. 17, long port: "5,00", "0,60"
CAN = (4.1, 2.18)        # mm the metal can: square, top        [verified: SENSOR, 2026-12-30] "4,10", "2,18 Wet media": the S in its number is silicone gel, p. 5
PORT = (2.5, 5.88)       # mm the port: diameter, top           [verified: SENSOR, 2026-12-30] "Ø2,50", "3,70" over the can; the page also rounds the sum to "5,8"
PORT_BORE = 1.9          # mm [assumed] scaled off SparkFun's photograph
SOCKET = (4.25, 6.0, 2.95)       # mm a Qwiic (JST SH) socket: x, y, height [assumed]; x and y as SparkFun's photograph shows
SOCKET_IN = 0.5          # mm its mouth in from the board's edge, from the same photograph
BOX_Z = 8.0              # mm the machine keeps for it

COLOUR = (0.72, 0.10, 0.12, 1.0)       # SparkFun red
DARK = (0.09, 0.09, 0.10, 1.0)
METAL = (0.78, 0.77, 0.74, 1.0)

ENVELOPE = (SIDE, SIDE, BOX_Z)
EVIDENCE = (f"board {SIDE:g} mm square, holes {HOLE_IN:g} in from its edges [verified: {GUIDE}, 2026-12-30], {HOLE_D:g} mm wide [verified: {BOARD_FILE}, 2026-12-30]; "
            f"sensor {CHIP[0]:g} mm square with a port {PORT[0]:g} mm across, 3.7 long [verified: {SENSOR}, 2026-12-30] p. 17; board {PCB_T:g} thick and the sockets "
            f"{SOCKET[2]:g} high [assumed]. The box's {BOX_Z:g} mm of height is the room kept. Not drawn: small components, lettering")
UNDER = -BOX_Z / 2
TOP = UNDER + PCB_T


def body():
    b = Pos(0, 0, UNDER + PCB_T / 2) * Box(SIDE, SIDE, PCB_T)
    at = SIDE / 2 - HOLE_IN
    for sx in (-1, 1):
        for sy in (-1, 1):
            b -= Pos(sx * at, sy * at, UNDER) * Cylinder(HOLE_D / 2, 10)
    n, pitch, d, inset = PINS
    for i in range(n):
        b -= Pos((i - (n - 1) / 2) * pitch, inset - SIDE / 2, UNDER) * Cylinder(d / 2, 10)
    return b


def sensor():
    side, thick = CHIP
    s = Pos(0, 0, TOP + thick / 2) * Box(side, side, thick)
    w, top = CAN
    can = Pos(0, 0, TOP + (thick + top) / 2) * Box(w, w, top - thick)
    s += fillet(can.edges().filter_by(Axis.Z), 1.0)
    d, end = PORT
    s += Pos(0, 0, TOP + (top + end) / 2) * Cylinder(d / 2, end - top)
    return s - Pos(0, 0, TOP + end) * Cylinder(PORT_BORE / 2, 2 * (end - 1.0))


def sockets():
    lx, ly, h = SOCKET
    one = Pos(SIDE / 2 - SOCKET_IN - lx / 2, 0, TOP + h / 2) * Box(lx, ly, h)
    one -= Pos(SIDE / 2 - SOCKET_IN, 0, TOP + h / 2 + 0.1) * Box(5.0, ly - 1.4, h - 1.2)
    return Compound([one, Rot(0, 0, 180) * one])


def bodies():
    return {"body": (body(), COLOUR), "sensor": (sensor(), METAL), "sockets": (sockets(), DARK)}
