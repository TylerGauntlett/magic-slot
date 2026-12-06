"""The photo station's optics module, drawn once as the B-001 card stand (T-0061; ADR-0006, ADR-0013).

Two printed pieces, one design:

- `photo_station` (B-001's P-001, the card stand, with the frame): an open-topped box, matte black. A Camera Module 3 (standard lens) sits on four
  bosses in its floor, looking up; two 100 mm LED strips lie on two ledges along its long walls, 60 mm either side of
  the lens axis and 40 mm below the card; the walls keep room light out.
- `photo_station_frame` (the rest of P-001): the card rest that sits on the box, printed in mid-grey (T-0058: a grey
  surround reads 6 points better than black). A card lies face down in its recess, held by four corner tabs, so its
  face is exactly `LENS_TO_CARD` above the lens and the whole outline is in view.

The bench stand of B-001 is this pair on a table; in the machine the card on the cup takes the frame's place at the
same height above the lens, so what the bench measures is what the machine has (ADR-0013, "Why D", reason 5).

Frame: lens axis at x = y = 0, z up from the underside of the box. The card's long side runs along y, like the
sensor's long side (ADR-0006, "Orientation"), and like a card in a pocket (ICD-01: 72 mm columns along x, 97 mm rows
along y). Every number is named here with its tag; `checks()` asserts ADR-0006's three figures and the glare rule.

Where the module goes in the wall is not drawn: at the twin's interim position (19 over 1, ICD-01 section 3) it does
not fit, and nowhere in the stacked wall does a light 40 mm below the card stay out of the retriever's path.
`machine_fit()` works it out from the twin's numbers; the finding (lanes/cad/findings/T-0061.md) hands it to T-0088.
"""
import math
import sys
from pathlib import Path

from build123d import Align, Box, Cylinder, Polygon, Pos, extrude

_HERE = Path(__file__).resolve().parent
if str(_HERE.parent.parent) not in sys.path:
    sys.path.insert(0, str(_HERE.parent.parent))

# --- ADR-0006 and ADR-0013: what the optics need --------------------------------------------------------------------
LENS_TO_CARD = 110.0         # mm lens face to card face, Camera Module 3 standard lens [derived] ADR-0006
BOARD_AND_MOUNT = 15.0       # mm below the lens face for the board and its mount [derived] ADR-0006
CLEAR_H = LENS_TO_CARD + BOARD_AND_MOUNT   # 125 mm clear, dark height below the card face [derived] ADR-0006
LIGHT_OFFSET = 60.0          # mm each strip's centre from the lens axis, across the card [derived] ADR-0006
LIGHT_BELOW = 40.0           # mm strips below the card face [derived] ADR-0006
STRIP_W, STRIP_T, STRIP_L = 8.0, 2.0, 100.0   # mm 5 V FCOB strip: 8 mm wide [verified in ADR-0006]; 2 mm thick
                             # [assumed]; two 100 mm pieces (ADR-0006; the cut interval is still to be checked by bom)
CHANNEL_W = 10.0             # mm a strip's ledge: the strip plus 1 mm each side
LIGHT_W = 2 * LIGHT_OFFSET + CHANNEL_W     # 130 mm across both ledges [derived] ADR-0006 "at least 130 mm wide"
VIEW = (82.0, 143.0)         # mm field seen at the card, x by y (short by long) [derived] ADR-0006, Module 3 at 110 mm
CARD = (63.5, 88.9)          # mm card, x by y: the larger published size [verified in ADR-0006]
SKEW = 5.0                   # mm allowance for a card off centre or skewed on the cup, every side [assumed] ADR-0006

# --- the camera: Camera Module 3, cad's model of it ------------------------------------------------------------------
CAM_BOARD = (25.0, 24.0)     # mm board, x by y [verified: https://cdn.sparkfun.com/assets/c/b/3/a/1/Camera_Module_3_Product_Brief.pdf, 2026-12-06] "25 x 24 x 11.5mm"
CAM_H = 11.5                 # mm board back to lens face [verified: same brief]
CAM_HOLE_D = 2.2             # mm mounting holes: "ø2.2" is on the brief's drawing, unlabelled [verified, weak]
CAM_HOLES = (21.0, 12.5)     # mm hole spacing, x by y [assumed]: the brief says only "the same as for Camera Module 2"
                             # and gives the spacing on a drawing not read as text. A wrong figure moves the lens by
                             # less than SKEW; the bench re-drills the bosses (they are solid round the pilot hole)
LENS_OFFSET = (0.0, 0.0)     # mm lens axis from the board centre [assumed]; B-001 records it
STANDOFF = BOARD_AND_MOUNT - CAM_H         # 3.5 mm: the board's back above the floor, on the bosses
BOSS_D, PILOT_D = 5.0, 1.8   # mm boss, and its pilot for an M2 self-tapping screw [assumed]

# --- the box ---------------------------------------------------------------------------------------------------------
WALL = 2.4                   # mm walls: six lines of a 0.4 mm nozzle [assumed]
FLOOR_T = 3.0                # mm floor
INNER_X = LIGHT_W            # 130 mm: the ledges fill the box across the card
INNER_Y = 150.0              # mm along the card: the 143 mm view at the card plus 3.5 mm each end, so no wall is in view
LENS_Z = FLOOR_T + STANDOFF + CAM_H        # 18.0: lens face above the box's underside
CARD_Z = LENS_Z + LENS_TO_CARD             # 128.0: the card face
WALL_TOP = CARD_Z - 3.0      # 125.0: the frame's recess floor is 3 mm under the card face; the frame sits here
LEDGE_TOP = CARD_Z - LIGHT_BELOW - STRIP_T # 86.0: a strip lies on its ledge with its face 40 mm below the card
LEDGE_T = 3.0                # mm ledge thickness; a 45 degree web under it prints without support
LIP_H = 2.5                  # mm lip at the ledge's inner edge: holds a strip and a 1 mm diffuser strip on top of it
CABLE_SLOT = (20.0, 4.0)     # mm camera flat cable (16 mm wide [verified in elec T-0142]) out through the -y wall, at the floor
LEAD_HOLE = 6.0              # mm a strip's two leads out through the -y wall, beside the ledge

# --- the frame (card rest) -------------------------------------------------------------------------------------------
FRAME_T = 6.0                # mm plate: 3 mm under the card face, 3 mm above it
CARD_FIT = 0.3               # mm card to recess, per side [assumed]; B-003 range
TAB = 6.0                    # mm legs of each triangular corner tab the card rests on
FRAME_LIP = 2.0              # mm the frame overlaps the box walls outside, so it drops on square

_C, _MIN = Align.CENTER, Align.MIN


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def mirror_reach(offset, below, d=LENS_TO_CARD):
    """Where on the card plane a point light at `offset` from the axis, `below` the card, is seen mirrored: x d / (d + h).
    ADR-0006 'Lighting geometry'."""
    return offset * d / (d + below)


def glare_free_offset(below, d=LENS_TO_CARD, half=CARD[0] / 2 + SKEW):
    """The least offset from the axis at which a light `below` the card is not mirrored onto the card (ADR-0006)."""
    return half * (d + below) / d


def cone_half(z_below, at_card):
    """Half the view cone `z_below` the card plane, for a half field `at_card` at the card (narrows to the lens)."""
    return at_card * (LENS_TO_CARD - z_below) / LENS_TO_CARD


def cam_holes():
    hx, hy = CAM_HOLES[0] / 2, CAM_HOLES[1] / 2
    ox, oy = -LENS_OFFSET[0], -LENS_OFFSET[1]
    return [(ox + sx * hx, oy + sy * hy) for sx in (-1, 1) for sy in (-1, 1)]


def checks():
    """ADR-0006's figures and the glare rule, on the drawn numbers. Returns rows (name, value, ok); raises on a fail."""
    strip_in = LIGHT_OFFSET - STRIP_W / 2
    rows = [
        ("lens face to card face, mm", CARD_Z - LENS_Z, abs(CARD_Z - LENS_Z - 110.0) < 1e-9),
        ("clear height below the card face, mm", CARD_Z - FLOOR_T, CARD_Z - FLOOR_T >= 125.0 - 1e-9),
        ("light width across both ledges, mm", INNER_X, INNER_X >= 130.0 - 1e-9),
        ("strip inner edge mirrored onto the card plane, mm from axis (card + skew half 36.75)",
         mirror_reach(strip_in, LIGHT_BELOW), mirror_reach(strip_in, LIGHT_BELOW) > CARD[0] / 2 + SKEW),
        ("strips out of the view cone at their height: inner edge minus cone half, mm",
         strip_in - cone_half(LIGHT_BELOW, VIEW[0] / 2), strip_in > cone_half(LIGHT_BELOW, VIEW[0] / 2)),
        ("ledge lip below the view cone's edge, mm to spare",
         (LIGHT_OFFSET - CHANNEL_W / 2) - cone_half(CARD_Z - (LEDGE_TOP + LIP_H), VIEW[0] / 2),
         (LIGHT_OFFSET - CHANNEL_W / 2) > cone_half(CARD_Z - (LEDGE_TOP + LIP_H), VIEW[0] / 2)),
        ("box end walls out of the view along the card, mm to spare", INNER_Y / 2 - VIEW[1] / 2, INNER_Y > VIEW[1]),
        ("card + skew inside the view, short side, mm to spare", VIEW[0] / 2 - (CARD[0] / 2 + SKEW),
         VIEW[0] / 2 > CARD[0] / 2 + SKEW),
        ("strip fits its ledge between wall and lip, mm to spare", CHANNEL_W - STRIP_W, CHANNEL_W > STRIP_W),
        ("every piece within 250 mm (largest extent of the box), mm", max(INNER_X, INNER_Y) + 2 * WALL,
         max(INNER_X, INNER_Y) + 2 * WALL <= 250.0),
    ]
    bad = [r for r in rows if not r[2]]
    if bad:
        raise AssertionError(f"photo station: {bad}")
    assert abs(CARD_Z - LENS_Z - 110.0) < 1e-9 and CARD_Z - FLOOR_T >= 125.0 and INNER_X >= 130.0   # ADR-0006, explicitly
    return rows


def _ledge(sign):
    """A strip's ledge along one long wall, with a 45 degree web under it and a lip at its inner edge."""
    xo = sign * INNER_X / 2
    xi = sign * (INNER_X / 2 - CHANNEL_W)
    y0, y1 = -STRIP_L / 2 - 5.0, STRIP_L / 2 + 5.0
    z1 = LEDGE_TOP
    z0 = z1 - LEDGE_T
    web = [(xo, z0 - CHANNEL_W), (xo, z1), (xi, z1), (xi, z0)]    # 45 degrees from the wall up to the ledge's inner edge
    from build123d import Plane
    solid = extrude(Plane.XZ * Polygon(*_ccw(web), align=None), y1 - y0, both=False)
    bb = solid.bounding_box()
    solid = Pos(0, y0 - bb.min.Y, 0) * solid                       # the prism from y0 to y1, whichever way it was extruded
    lip_x = (xi, xi + sign * 1.2) if sign > 0 else (xi + sign * 1.2, xi)
    lip = box(min(lip_x), max(lip_x), y0, y1, z1, z1 + LIP_H)
    return solid + lip


def _ccw(points):
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]))
    return points if area > 0 else list(reversed(points))


def shroud():
    """The box, as it prints: floor down."""
    ox, oy = INNER_X / 2 + WALL, INNER_Y / 2 + WALL
    b = box(-ox, ox, -oy, oy, 0, WALL_TOP)
    b -= box(-INNER_X / 2, INNER_X / 2, -INNER_Y / 2, INNER_Y / 2, FLOOR_T, WALL_TOP + 1)
    for s in (-1, 1):
        led = _ledge(s)
        b += led
    for x, y in cam_holes():
        b += Pos(x, y, FLOOR_T) * Cylinder(BOSS_D / 2, STANDOFF, align=(_C, _C, _MIN))
        b -= Pos(x, y, FLOOR_T - 1.0) * Cylinder(PILOT_D / 2, STANDOFF + 1.01, align=(_C, _C, _MIN))
    w, h = CABLE_SLOT                                                  # camera cable out of the -y wall at the floor
    b -= box(-w / 2, w / 2, -oy - 0.1, -INNER_Y / 2 + 0.1, FLOOR_T, FLOOR_T + h)
    for s in (-1, 1):                                                  # strip leads, just above each ledge, -y wall
        x = s * LIGHT_OFFSET
        b -= Pos(x, -INNER_Y / 2 + WALL / 2 - WALL, LEDGE_TOP + LEAD_HOLE / 2 + 0.5) * Box(LEAD_HOLE, 3 * WALL, LEAD_HOLE)
    return b


def frame(in_place=False):
    """The card rest. Modelled as it prints (top face down, the recess up... see below); `in_place` gives it on the box.

    In place: the plate's underside sits on the wall tops at WALL_TOP, its skirt hangs FRAME_LIP outside them, the card's
    face rests on the four tabs at CARD_Z. The window is the card plus CARD_FIT each side, so all of the card is seen."""
    ox, oy = INNER_X / 2 + WALL, INNER_Y / 2 + WALL
    sx, sy = ox + 0.3 + 1.6, oy + 0.3 + 1.6                            # skirt: 0.3 mm fit, 1.6 mm thick
    z0, z1 = WALL_TOP, WALL_TOP + FRAME_T
    p = box(-sx, sx, -sy, sy, z0, z1)
    p += box(-sx, sx, -sy, sy, z0 - FRAME_LIP, z0) - box(-ox - 0.3, ox + 0.3, -oy - 0.3, oy + 0.3, z0 - FRAME_LIP - 1, z0)
    wx, wy = CARD[0] / 2 + CARD_FIT, CARD[1] / 2 + CARD_FIT
    p -= box(-wx, wx, -wy, wy, z0 - 1, z1 + 1)                         # the window and the recess are one opening
    for cx in (-1, 1):                                                 # corner tabs, top at the card face
        for cy in (-1, 1):
            pts = [(cx * wx, cy * wy), (cx * (wx - TAB), cy * wy), (cx * wx, cy * (wy - TAB))]
            p += Pos(0, 0, z0) * extrude(Polygon(*_ccw(pts), align=None), CARD_Z - z0)
    if in_place:
        return p
    from build123d import Axis
    q = p.rotate(Axis.X, 180)                                          # prints top face down: the tabs stand up off the bed
    bb = q.bounding_box()
    return Pos(0, 0, -bb.min.Z) * q


def machine_fit():
    """Where in the stacked wall the module could go, from the twin's numbers. Rows (place, what is in the way)."""
    from simulation.twin import params as P
    wall_top = P.POCKET_WALL_TOP_MM                                    # 40.8 above a bin's underside
    pitch = P.PITCH_Z_MM                                               # 100
    beam_under = wall_top + P.CARD_CLEARANCE_MM + 0.3 + P.HEAD_DROP_MM # 83.1: the beam's underside at travel height
    lowest_card = pitch                                                # a level-1 station with its floor gone: card at 100 at the lowest
    travel_card = pitch + wall_top + P.CARD_CLEARANCE_MM               # 142.8: the card at travel height on level 1
    out = []
    # 1. the twin's interim place: card over 19 (level 1, rear row, column 0), camera in 1 below it
    cx = 36.0
    for card in (lowest_card, 140.0, travel_card):
        light = card - LIGHT_BELOW
        swept = wall_top < light < pitch                               # level 0's headroom: the head and beam sweep it
        xs = (cx - LIGHT_W / 2, cx + LIGHT_W / 2)
        out.append((f"19 over 1, card face z {card:.1f}: lights at z {light:.1f}, x {xs[0]:.1f} to {xs[1]:.1f}",
                    ("in level 0's headroom (z 40.8 to 100), which the beam and head sweep; " if swept else
                     "at or above level 1's underside, in its floor and pocket walls; ") +
                    f"left ledge {-xs[0]:.1f} mm into the lift tower; right ledge {xs[1] - 72:.1f} mm into column 1"
                    + (" (pocket 20, scratch)" if light >= pitch else " (pocket 2's bay)")))
    # 2. lights low, inside the camera bay's own pocket walls: how wide must they be?
    h = 140.0 - wall_top
    need = glare_free_offset(h)
    out.append((f"lights in pocket 1 below its wall top (h >= {h:.1f} under a card at 140)",
                f"glare-free only beyond {need:.1f} mm from the axis: {2 * need:.0f} mm across against a 72 mm column"))
    # 3. lights high, in pocket 19 beside the card
    for hh in (5.0, 10.0, 20.0):
        out.append((f"lights {hh:.0f} mm under the card, inside pocket 19",
                    f"glare-free beyond {glare_free_offset(hh):.1f} mm; the pocket's opening is {64.9 / 2:.2f} mm each side"))
    # 4. the general case: a card at any height a station could hold it in a level >= 1
    out.append(("any pocket position on level >= 1",
                f"the card face is {lowest_card - pitch:.0f} to {travel_card - pitch:.1f} mm above that level's underside, so a "
                f"light 40 mm below it is in the level below's headroom (swept) or in the level's own floor and pocket "
                f"walls: never in free space"))
    out.append(("Wide lens (60 mm, lights 30 mm under, ADR-0006 fallback)",
                f"lights need {glare_free_offset(30.0, d=60.0):.1f} mm from the axis: still {2 * glare_free_offset(30.0, d=60.0):.0f} mm across"))
    return out


def build():
    """The box, as it prints."""
    checks()
    return shroud()


if __name__ == "__main__":
    for name, value, ok in checks():
        print(f"{'ok ' if ok else 'BAD'} {name}: {value:.2f}")
    for piece, f in (("photo_station", shroud), ("photo_station_frame", frame)):
        s = f()
        bb = s.bounding_box()
        print(f"{piece}: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm, {s.volume / 1000:.1f} cm3, valid {s.is_valid}")
    print("in the wall:")
    for place, why in machine_fit():
        print(f"  {place}: {why}")
