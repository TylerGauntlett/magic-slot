"""V-slot gantry kit 20 mm, its wheels on their axles, as bought (ADR-0026): register row S-024, two kits, one for the
track cart and one for the lift (ADR-0016 Amendment 3 C7).

One body: a pair of wheels, the two that share a face of a rail. Each stands on its axle as the kit is put together: low
head on the plate's far side, 3 mm plate (its hole; the plate is a part of its own, drawn by
cad/parts/retriever_envelope.py `lift_plate()` and `cart_plate()`), 6 mm spacer, two 625 bearings with a shim between
them inside the wheel, a lock nut on the end of the M5 x 25.

Frame of the model: the plate's wheel side is z = 0 and the wheels stand toward +z; one axle is the z axis, the other is
`pitch` away along x.

Left out: the V-wheel's slots and lettering, the eccentric spacers' hexagon (both spacers are drawn round), threads.
"""
from build123d import Align, Axis, Cylinder, Plane, Polygon, Pos, RegularPolygon, extrude, revolve

WHEEL = "https://us.openbuilds.com/solid-v-wheel"      # another maker's wheel of this type: VXB's page gives no wheel size
HEAD = "https://makertechstore.com/products/low-profile-m5-screws"
KIT = "https://vxb.com/products/black-2020-aluminum-extrusion-v-slot-gantry-suppor"      # the kit that is bought (T-0533)

OD, W = 23.90, 10.23      # mm the wheel, across and thick          [assumed: as WHEEL, read by T-0077; B-002 step 45]
BEARING_W = 5.0           # mm a 625 bearing, two of them            [assumed: as WHEEL, "5x16x5" (T-0077)]
SHIM = 1.0                # mm the shim between the bearings         [assumed] as lanes/mech/section_check.py WHEEL_HALF_STACK; the kit has "4 Shims", one a wheel
BORE = 5.0                # mm the bearings' bore, the M5 axle      [verified: KIT, 2026-12-29] "4 M5 Nuts" for its four screws
CROWN = 4.46              # mm flat at the wheel's rim               [assumed]: with 45 degree flanks it lies in a 9.16 mm V, 2.35 mm in (vslot2020.V_FACE)
INNER_D = 7.6             # mm the bearings' inner ring, what the spacer and the nut bear on   [assumed]
SPACER, SPACER_D = 6.0, 10.0   # mm long                             [verified: KIT, 2026-12-29] "Spacers (6mm)", plain and eccentric; 10 across [assumed]
SCREW_L = 25.0            # mm under the head                        [verified: KIT, 2026-12-29] "4 Low Profile Screws (25mm)"
PLATE_T = 3.0             # mm the plate between head and spacer     [verified: KIT, 2026-12-29] "3mm x 65.5mm x 65.5mm"
HEAD_D = 10.0             # mm the low head across                   [assumed] as retriever_envelope.AXLE_HEAD_D
HEAD_K = 1.5              # mm the low head's height                 [verified: HEAD, 2026-12-22] "Head Thickness - 1.5mm", another seller's
NUT_AF, NUT_M = 8.0, 5.0  # mm M5 lock nut, across flats and height  [assumed] the standard's (DIN 985); the kit's page gives none
COLOUR = (0.13, 0.13, 0.14, 1.0)    # black, as the page and its pictures show; the metal in it is the same body. The plastic is not named

HALF_STACK = BEARING_W + SHIM / 2           # 5.5: the wheel's middle to its bearings' outer face
MID = SPACER + HALF_STACK                   # 11.5: the plate's wheel side to the wheel's middle
BACK = max(SCREW_L - PLATE_T, 2 * HALF_STACK + SPACER + NUT_M)   # 22.0: to the axle's end, which the nut's end is level with

EVIDENCE = (f"{SPACER:g} mm spacers, {PLATE_T:g} mm plate, low profile M5 x {SCREW_L:g} axles [verified: {KIT}, 2026-12-29]; wheel {OD:g} mm across, {W:g} mm thick, on two 625 "
            f"bearings [assumed: another maker's wheel of this type, {WHEEL}; B-002 step 45]; heads {HEAD_K:g} mm high [verified: {HEAD}, 2026-12-22, another seller's]; {CROWN:g} mm crown between 45 degree flanks, {SHIM:g} mm shim, spacer {SPACER_D:g} mm "
            f"across, head {HEAD_D:g} mm across and lock nut {NUT_AF:g} x {NUT_M:g} mm [assumed]: no page states them")

_C = (Align.CENTER, Align.CENTER, Align.MIN)


def one():
    """One wheel on its axle: the axle on z, the plate's wheel side on z = 0."""
    r, c, h = OD / 2, CROWN / 2, W / 2
    rim = Polygon((0, -h), (r - (h - c), -h), (r, -c), (r, c), (r - (h - c), h), (0, h), align=None)
    wheel = Pos(0, 0, MID) * revolve(Plane.XZ * rim, Axis.Z)
    wheel += Pos(0, 0, MID - HALF_STACK) * Cylinder(INNER_D / 2, 2 * HALF_STACK, align=_C)       # the bearings' rings stand 0.385 proud
    wheel += Cylinder(SPACER_D / 2, SPACER, align=_C)
    wheel += Pos(0, 0, -PLATE_T) * Cylinder(BORE / 2, SCREW_L, align=_C)
    wheel += Pos(0, 0, -PLATE_T - HEAD_K) * Cylinder(HEAD_D / 2, HEAD_K, align=_C)
    wheel += Pos(0, 0, MID + HALF_STACK) * extrude(RegularPolygon(NUT_AF / 3 ** 0.5, 6), NUT_M)
    return wheel


def build(pitch=40.0):
    """The pair on one side of a rail, `pitch` apart along x."""
    w = one()
    return w + Pos(pitch, 0, 0) * w


def envelope(pitch=40.0):
    return (OD + pitch, OD, HEAD_K + PLATE_T + BACK)


ENVELOPE = envelope()
