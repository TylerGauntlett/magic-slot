"""The screen's frame (no P-number yet) on the front of the lift tower, and the display cable's way to the Pi (T-0144).

ADR-0025 stands a 5-inch Raspberry Pi Touch Display 2 upright in a printed frame proud of the lift tower's front. The
panel is 143.5 mm tall and a tower segment 100 mm (ADR-0016), so the frame cannot sit on one segment's face without
reaching past the joint. How it crosses the joint, decided here:

  **The frame is fixed to the lower tower segment only and stands 1 mm clear of the upper one.** Two side flanges
  bear on the lower segment's face from z 10 to 97 and take four M3 x 8 thread-forming screws from the front into
  pilot holes in that face, their tips flush with its inside: nothing stands inside the tower, where a held card
  passes 2.55 mm behind the face in the well. Above z 97 the frame's back stands 1 mm in front of the face, so the upper segment drops onto its tongues
  past it with nothing to undo, and nothing the frame holds is passed between the two segments. The frame overhangs
  the joint by 62 mm as a stiff open box (its bending under a press on the glass is worked out in `verify()`).

The display drops into the frame's pocket from the front, glass flush with the frame's front edge, and four M2.5 screws
from the frame's back go into its stand-offs: so the display is screwed in before the frame goes on the tower. A press
on the glass goes straight back through the stand-offs into the back plate. The flat cable and the display's three-wire
power lead leave the display's back through one slot in the back plate and a matching slot in the tower's face, at
its left, then run down the inside of the tower front (y 5) left of everything the retriever sweeps in the well (a
held card reaches x -69.5 and y 2.55 there), back across the tower base, through the port in its side wall into base 1,
and to the Pi's display socket (T-0089's route, moved left inside the tower).

Frame: the bin frame of ICD-01 (x along the wall, tower at x -120 to 0; y back from the pocket block, the tower's front
face at y = -3; z up from the underside of the bottom bins). `in_place()` gives the frame, the display and the cable
where they sit; `build()` gives the frame turned to print: standing on its bottom edge, without supports. The top bar over
the pocket grows out of the back plate at 45 degrees behind the panel (`gusset()`, T-0311), so only its last 6 mm, over the
panel's own thickness, hangs level; the other overhangs are the tops of its holes and slot (`verify()` step 8 measures them all). `tower_cuts()` is what `bin_shell.build_end()` cuts
into the lower tower segment. Numbers are named here with their evidence.
"""
import math
import sys
from pathlib import Path

from build123d import Align, Box, Cylinder, GeomType, Plane, Polygon, Pos, Rot, extrude

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent, _HERE.parents[1] / "simulation" / "twin", _HERE.parents[1] / "lanes" / "elec" / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import params as P                    # noqa: E402  simulation/twin/params.py
import pi_reach as PR                 # noqa: E402  lanes/elec/scripts/pi_reach.py: where the Pi's sockets are, from bin_shell's PI_HOLES
from bought import touch_display2 as TD   # noqa: E402  the display as bought

# --- the tower, from the twin (change them there) ------------------------------------------------------------------
TOWER = P.ENCLOSURE_TOWER_MM         # 120 mm [assumed] ADR-0016
SHELL = P.ENCLOSURE_SHELL_MM         # 3 mm front wall [assumed]
H = P.PITCH_Z_MM                     # 100 mm a tower segment (level pitch) [assumed] ADR-0016
FACE_Y = -SHELL                      # -3: the tower's front face
X_MID = -TOWER / 2                   # -60: the frame is centred on the tower's front

# --- the frame ------------------------------------------------------------------------------------------------------
FIT = 0.3                            # mm round the display in its pocket, per side [assumed] (cad's 0.2 plus room for the glass's tolerance)
WALL = 2.5                           # mm side walls of the pocket [assumed]; six lines of a 0.4 mm nozzle
BACK_T = 4.0                         # mm back plate behind the stand-offs [assumed]
GAP = 1.0                            # mm the frame's back stands in front of the upper segment [assumed]: a segment's face is flat to
                                     # well under this as printed; B-003 can show otherwise
SEAT_Z1 = H - 3.0                    # 97: the frame bears on the lower segment's face up to 3 mm under the joint
Z0 = 10.0                            # mm the frame's bottom above the base's top [assumed]: clear of the joint at z 0 and its tongues
FLANGE_W = 10.0                      # mm a side flange [assumed]
FLANGE_T = 5.0                       # mm its thickness, front to back: back plate plus the gap, so it bears on the face
POCKET = (TD.WIDTH + 2 * FIT, TD.HEIGHT + 2 * FIT)              # 92.1 x 144.1
OUTER_W = POCKET[0] + 2 * WALL                                  # 97.1
WIDTH = OUTER_W + 2 * FLANGE_W                                  # 117.1: inside the tower's 120 mm front
Z1 = Z0 + POCKET[1] + 2 * WALL                                  # 159.1: the frame's top
FRONT_Y = FACE_Y - GAP - BACK_T - TD.DEPTH                      # -24: the frame's front edge and the glass
BACK_Y = FACE_Y - GAP                                           # -4: the back plate's back face over the upper segment
PANEL_Z0 = Z0 + WALL + FIT                                      # 12.8: the display's bottom edge
FLANGE_Z = (Z0, SEAT_Z1 - 2.0)                                  # 10 to 95: flanges stop 5 mm under the joint
FRAME_SCREW_X = OUTER_W / 2 + FLANGE_W / 2                      # 53.55 either side of the middle
FRAME_SCREW_Z = (22.0, 83.0)         # mm [assumed]: 12 mm from each end of the flange's seat
M3_CLEAR = 3.4                       # mm [assumed] clearance hole for M3, as printed holes come out about 0.1 mm small
M3_PILOT = 2.6                       # mm [assumed] pilot for an M3 thread-forming screw for plastics in PLA; B-003's coupon can confirm
M3_LEN = 8.0                         # mm: flange 5 plus wall 3, so the tip ends flush with the wall's inside face [derived]
M25_CLEAR = 2.9                      # mm [assumed] clearance hole for M2.5
M25_HEAD = (5.0, 2.0)                # mm counterbore for an M2.5 pan head (4.5 x 1.8 [assumed]) in the back plate: diameter, least depth
M25_UNDER_HEAD = 2.0                 # mm of back plate left under each head, so an M2.5 x 6 goes 4 mm into a stand-off [assumed]
SCREWS = {"display": ("M2.5 x 6 pan head, in the box with the display", 4), "frame": ("M3 x 8 pan head thread-forming, for plastics", 4)}

# --- the cable --------------------------------------------------------------------------------------------------------
CABLE_W = 16.0                       # mm flat cable [verified: https://www.adafruit.com/products/1731, 2026-12-05] via T-0142 ("16 mm wide")
CABLE_T = 1.0                        # mm drawn thickness of the ribbon with its fold [assumed]
CABLE_LIMIT = 457.0                  # mm the bought cable, register S-056 (ICD-02 section 5) [verified: https://www.adafruit.com/products/1730, 2026-12-09]
LEAD_W = 4.0                         # mm the display's three-wire power lead lying beside the ribbon [assumed]
SLOT = (CABLE_W + LEAD_W + 6.0, 10.0)   # 26 x 10 mm: ribbon, lead and 3 mm a side to feed the plug end through [assumed]
SOCKET_UP = 57.2                     # mm the display's flat-cable socket above the panel's bottom edge [assumed]; puts it at z 70,
                                     # inside T-0142's 50 to 120 (its sweep holds at either end)
SOCKET = (X_MID, FRONT_Y + TD.PANEL_T, PANEL_Z0 + SOCKET_UP)   # (-60, -18, 70): on the board's back
SLOT_X = -91.0                       # mm the slot's middle: as far left as the display's pocket allows (pocket from x -106.05)
LANE_Y = 5.0                         # mm the ribbon's face inside the tower front: T-0089 keeps y 0 to 10 for it
CARD_WELL_X0 = -69.5                 # mm the left edge of a held card in the well (retriever_envelope.sweeps): the lane stays left of it
FLOOR_Z = -21.0                      # mm the ribbon's run across the tower base: 9 mm under the port's top (z -30 to -10)
PORT_RUN_Y = 60.0                    # mm the run through the tower base's side port (y 40 to 100)
PI_SOCKET = (*PR.connector(PR.PI_AT, 0, PR.DSI_ON_BOARD), PR.SOCKET_Z)   # (21.5, 98, -37): the top of the Pi's display socket [derived: pi_reach.py]
END_ALLOWANCE = 10.0                 # mm per end: the bend out of each socket (T-0142's allowance)

REACH = 6.0                          # mm an overhang held along one side prints bare [assumed] lanes/qa/supports.md
E_PLA = 3000.0                       # MPa [assumed] short-term; creep roughly halves it
PRESS_N = 10.0                       # N a firm press on the glass [assumed]; capacitive touch needs far less


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def _ycyl(x, z, y0, y1, d):
    return Pos(x, y0, z) * Rot(-90, 0, 0) * Cylinder(d / 2, y1 - y0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def frame_screws():
    """(x, z) of the four M3 screws, through the flanges into the lower segment."""
    return [(X_MID + sx * FRAME_SCREW_X, z) for sx in (-1, 1) for z in FRAME_SCREW_Z]


def display_screws():
    """(x, z) of the four M2.5 screws into the display's stand-offs."""
    return [(X_MID + x, PANEL_Z0 + z) for x, z in TD.holes()]


def slot_box(y0, y1):
    """The cable slot, at the socket's height and SLOT_X, through y0..y1."""
    return box(SLOT_X - SLOT[0] / 2, SLOT_X + SLOT[0] / 2, y0, y1, SOCKET[2] - SLOT[1] / 2, SOCKET[2] + SLOT[1] / 2)


def gusset():
    """The slope under the top bar: from the back plate up to the pocket's ceiling at the panel's back, 45 degrees, the pocket's
    whole width. It takes the top 10 mm of the room behind the panel, above the stand-offs. The maker's page gives no part
    heights there: that room is empty as `touch_display2.PANEL_T` (6 mm) is [assumed]."""
    back, panel, top = FACE_Y - FLANGE_T, FRONT_Y + TD.PANEL_T, PANEL_Z0 - FIT + POCKET[1]
    side = Plane(origin=(X_MID - POCKET[0] / 2, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    return extrude(side * Polygon((panel, top), (back, top - (back - panel)), (back, top), align=None), POCKET[0])


def frame():
    """The printed frame in place."""
    x0, x1 = X_MID - OUTER_W / 2, X_MID + OUTER_W / 2
    back = FACE_Y - FLANGE_T                                     # -8: the back plate's front face, where the stand-offs bear
    f = box(x0, x1, FRONT_Y, BACK_Y, Z0, Z1)
    f += box(x0, x1, BACK_Y, FACE_Y, Z0, SEAT_Z1)                # bears on the lower segment, up to 3 mm under the joint
    f -= box(X_MID - POCKET[0] / 2, X_MID + POCKET[0] / 2, FRONT_Y - 1, back, PANEL_Z0 - FIT, PANEL_Z0 - FIT + POCKET[1])
    f += gusset()
    for sx in (-1, 1):
        xa, xb = sorted((X_MID + sx * OUTER_W / 2, X_MID + sx * (OUTER_W / 2 + FLANGE_W)))
        f += box(xa, xb, back, FACE_Y, *FLANGE_Z)
    for x, z in frame_screws():
        f -= _ycyl(x, z, back - 1, FACE_Y + 1, M3_CLEAR)
    for x, z in display_screws():
        f -= _ycyl(x, z, back - 1, FACE_Y + 1, M25_CLEAR)
        bf = FACE_Y if z < SEAT_Z1 else BACK_Y                   # the back face there: on the lower segment, or 1 mm off the upper
        f -= _ycyl(x, z, back + M25_UNDER_HEAD, bf + 1, M25_HEAD[0])
    f -= slot_box(back - 1, FACE_Y + 1)
    return f


def display():
    """The display as bought, glass flush with the frame's front."""
    return Pos(X_MID, FRONT_Y, PANEL_Z0) * TD.build()


def cable_path():
    """The ribbon's centre line from the display's socket to the Pi's: a list of points (x, y, z)."""
    lane = LANE_Y + CABLE_T / 2
    run = FLOOR_Z + CABLE_T / 2
    back = SOCKET[1] + CABLE_T / 2
    return [SOCKET, (SLOT_X, back, SOCKET[2]), (SLOT_X, lane, SOCKET[2]), (SLOT_X, lane, run), (SLOT_X, PORT_RUN_Y + CABLE_W / 2, run),
            (PI_SOCKET[0], PORT_RUN_Y + CABLE_W / 2, run), (PI_SOCKET[0], PI_SOCKET[1], run), PI_SOCKET]


def cable_length():
    """Length of the route as drawn plus the bend out of each socket, mm."""
    pts = cable_path()
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:])) + 2 * END_ALLOWANCE


def cable_boxes():
    """The ribbon as boxes along its route: flat on the display's back to the slot, through both slots, down the tower
    front, back across the tower base, through the port into base 1, and down onto the Pi's socket. The power lead lies
    beside it and is not drawn."""
    w, t = CABLE_W / 2, CABLE_T
    xa, xb = SLOT_X - w, SLOT_X + w
    zs = SOCKET[2]
    px0, px1 = PI_SOCKET[0] - w, PI_SOCKET[0] + w
    return [
        box(xa, X_MID + w, SOCKET[1], SOCKET[1] + t, zs - w, zs + w),                 # flat on the display's back, socket to slot
        box(xa, xb, SOCKET[1], LANE_Y + t, zs - t / 2, zs + t / 2),                    # folded, through both slots
        box(xa, xb, LANE_Y, LANE_Y + t, FLOOR_Z, zs + t / 2),                         # down the inside of the tower front
        box(xa, xb, LANE_Y, PORT_RUN_Y + 2 * w, FLOOR_Z, FLOOR_Z + t),                # back, across the tower base
        box(xa, px1, PORT_RUN_Y, PORT_RUN_Y + 2 * w, FLOOR_Z, FLOOR_Z + t),           # along x through the port, into base 1
        box(px0, px1, PORT_RUN_Y, PI_SOCKET[1] + t, FLOOR_Z, FLOOR_Z + t),             # back to above the Pi's socket
        box(px0, px1, PI_SOCKET[1], PI_SOCKET[1] + t, PI_SOCKET[2], FLOOR_Z + t),      # down into it
    ]


def cable():
    out = None
    for b in cable_boxes():
        out = b if out is None else out + b
    return out


def in_place():
    """{"screen_frame", "touch_display", "display_cable"}: each solid where it sits on the tower."""
    return {"screen_frame": frame(), "touch_display": display(), "display_cable": cable()}


# --- what the lower tower segment gets (bin_shell.build_end(..., screen=True)) -----------------------------------
def _local(shape):
    """From the wall frame into the tower segment's own frame (outer wall at x = 0, underside at z = 0)."""
    return Pos(TOWER, 0, 0) * shape


def tower_cuts():
    """The four pilot holes and the cable slot cut through the lower segment's face, in the segment's own frame."""
    cuts = [_local(slot_box(FACE_Y - 1, 1.0))]
    for x, z in frame_screws():
        cuts.append(_local(_ycyl(x, z, FACE_Y - 1, 1.0, M3_PILOT)))
    return cuts


def front_closures():
    """What closes the openings `tower_cuts()` makes in the tower's face once the screen is on, in the wall frame: the four
    screws fill their pilot holes, and the display, behind the frame's matching slot, closes the cable slot from the
    front. `bin_shell.verify()` counts them in its see-through check of the front; `verify()` here proves the display
    does cover the slot and the flanges do cover the holes."""
    out = [slot_box(FACE_Y - 0.01, 0.01)]
    for x, z in frame_screws():
        out.append(_ycyl(x, z, FACE_Y - 0.01, 0.01, M3_PILOT + 0.02))
    return out


# --- checks ---------------------------------------------------------------------------------------------------------
def bending():
    """(mm, MPa): how far the frame's top moves back under PRESS_N at its top edge, and the stress at the joint line,
    the overhang above SEAT_Z1 taken as a cantilever of the pocket's U section (back plate and two walls)."""
    t, w, d = BACK_T, OUTER_W, TD.DEPTH
    parts = [(w * t, BACK_Y - t / 2, w * t ** 3 / 12)] + [(WALL * d, FRONT_Y + d / 2, WALL * d ** 3 / 12)] * 2
    area = sum(a for a, _, _ in parts)
    yc = sum(a * y for a, y, _ in parts) / area
    i = sum(i0 + a * (y - yc) ** 2 for a, y, i0 in parts)
    c = max(abs(FRONT_Y - yc), abs(BACK_Y - yc))
    length = Z1 - SEAT_Z1
    return PRESS_N * length ** 3 / (3 * E_PLA * i), PRESS_N * length * c / i


def overhangs(printed):
    """The widest face of the frame as printed that is past 45 degrees: its narrower side, mm. A hole's round wall counts by
    its box. Stricter than the scan behind lanes/qa/supports.md (T-0278), which also lets a wider face be a bridge."""
    worst = 0.0
    for face in printed.faces():
        b = face.bounding_box()
        flat = face.geom_type == GeomType.PLANE
        if b.min.Z < 0.2 or (flat and face.normal_at().Z > -math.sin(math.radians(45.0)) - 1e-3):
            continue                                                 # on the plate, or it prints on what is under it
        worst = max(worst, min(b.size.X, b.size.Y))
    return worst


def verify():
    """Checks of the frame against the task's criteria (T-0144). Returns figures for the finding; raises on a failure."""
    import bin_shell as B
    import retriever_envelope as R
    out = {}
    f, d, c = frame(), display(), cable()
    for name, s in (("frame", f), ("display", d), ("cable", c)):
        assert s.is_valid and len(s.solids()) == 1, f"the {name} is not one valid solid"
    fb = f.bounding_box()
    out["frame_mm"] = (round(fb.size.X, 2), round(fb.size.Y, 2), round(fb.size.Z, 2))
    assert max(fb.size.X, fb.size.Y, fb.size.Z) <= 250.0, "the frame does not fit the A1"
    assert fb.min.X > -TOWER and fb.max.X < 0.0, "the frame is wider than the tower's front"
    assert abs(fb.max.Y - FACE_Y) < 1e-6, "the frame does not bear on the tower's face"
    out["proud_mm"] = round(FACE_Y - fb.min.Y, 2)
    walls = {tag: s for tag, piece, s in B.wall_assembly() if piece in ("tower", "tower_top", "tower_base")}
    lower, upper = walls["tower0"], walls[f"tower{P.BLOCKS_HIGH - 1}"]
    # 1. it is held by the lower segment only, and never touches the upper one: a 0.5 mm skin round the upper segment is clear
    assert B._common(f, upper) < 1e-6 and B._common(f, lower) < 0.01, "the frame shares volume with a tower segment"
    grown = B.box(-TOWER - 1, 1, FACE_Y - GAP + 0.5, FACE_Y, H, 2 * H)
    assert B._common(f, grown) < 1e-6, f"the frame comes within {GAP - 0.5} mm of the upper segment's face"
    out["bearing_area_mm2"] = round(B._common(f, B.box(-TOWER, 0, FACE_Y - 0.01, FACE_Y, Z0, SEAT_Z1)) / 0.01)
    assert out["bearing_area_mm2"] > 1000, "the frame hardly bears on the lower segment"
    # 2. the display sits in its pocket, touching only where its stand-offs bear on the back plate
    shared = B._common(f, d)
    assert shared < 0.01, f"the display and the frame share {shared:.3f} mm3"
    for x, z in display_screws():
        ring = B.box(x + M25_CLEAR / 2 + 0.1, x + TD.STANDOFF_D / 2 - 0.1, FACE_Y - FLANGE_T, FACE_Y - FLANGE_T + 0.01, z - 0.3, z + 0.3)
        assert B._common(f, ring) > 0, \
            "a stand-off does not land on the back plate"
    # 3. screw lengths: the display's M2.5 x 6 goes 4 mm into a stand-off; an M3 x 8 ends flush with the wall's inside
    for x, z in display_screws():                                    # 2 mm of plate under every head, and a head-deep counterbore
        bf = FACE_Y if z < SEAT_Z1 else BACK_Y
        assert bf - (FACE_Y - FLANGE_T + M25_UNDER_HEAD) >= M25_HEAD[1] - 1e-9, "an M2.5 head stands out of the frame's back"
    out["m25_engagement_mm"] = 6.0 - M25_UNDER_HEAD
    assert out["m25_engagement_mm"] >= 3.5
    tip = FACE_Y - FLANGE_T + M3_LEN
    out["m3_tip_y"] = tip
    out["m3_thread_mm"] = SHELL
    assert abs(tip) < 1e-9, "an M3 x 8 does not end flush with the wall's inside"
    # 4. the slot and pilot holes are in the lower segment
    seg = lower
    for x, z in frame_screws():
        assert B._common(seg, B.box(x - 0.5, x + 0.5, FACE_Y, 0, z - 0.5, z + 0.5)) < 1e-6, "no screw hole through the face"
    assert B._common(seg, slot_box(FACE_Y, 0)) < 1e-6, "no cable slot through the face"
    # 4b. what front_closures() claims: the display's glass covers the slot's whole outline seen from the front, and
    #     each pilot hole lies under a flange with its screw's clearance hole
    db, sb = d.bounding_box(), slot_box(FACE_Y, 0).bounding_box()
    assert db.min.X < sb.min.X and db.max.X > sb.max.X and db.min.Z < sb.min.Z and db.max.Z > sb.max.Z, "the display does not hide the slot"
    for x, z in frame_screws():
        assert B._common(f, B.box(x - 2.5, x + 2.5, FACE_Y - 0.01, FACE_Y, z - 2.5, z + 2.5)) > 0, "a pilot hole is not under a flange"
    # 5. the cable: through both slots without touching, clear of every printed piece and the retriever's every sweep
    for tag, piece, s in B.wall_assembly():
        assert B._common(c, s) < 1e-6, f"the cable runs into {tag}"
    assert B._common(c, f) < 1e-6 and B._common(c, d) < 1e-6, "the cable runs into the frame or the display"
    assert SLOT_X + CABLE_W / 2 < CARD_WELL_X0 and SLOT_X - SLOT[0] / 2 > X_MID - POCKET[0] / 2, "the slot is not where the lane can be"
    near = []
    for name, where, bx in R.sweeps(True) + R.sweeps(False):
        for cb in cable_boxes():
            b = cb.bounding_box()
            if bx[0] < b.max.X and b.min.X < bx[1] and bx[2] < b.max.Y and b.min.Y < bx[3] and bx[4] < b.max.Z and b.min.Z < bx[5]:
                near.append((name, where))
    assert not near, f"the cable lies in the retriever's sweep: {near[:4]}"
    lane_x1 = SLOT_X + CABLE_W / 2
    out["lane_to_sweep_mm"] = round(min(bx[0] for _, _, bx in R.sweeps(True) + R.sweeps(False)
                                        if bx[2] < LANE_Y + CABLE_T and bx[5] > FLOOR_Z and bx[4] < SOCKET[2]) - lane_x1, 2)
    sweep_y = min(bx[2] for _, _, bx in R.sweeps(True) + R.sweeps(False))
    out["held_card_to_tower_face_mm"] = round(sweep_y, 2)
    out["cable_mm"] = round(cable_length(), 1)
    assert out["cable_mm"] <= CABLE_LIMIT, "the cable does not reach the Pi"
    out["cable_slack_mm"] = round(CABLE_LIMIT - out["cable_mm"], 1)
    assert PANEL_Z0 + SOCKET_UP == SOCKET[2] and 50.0 <= SOCKET[2] <= 120.0, "the socket is outside T-0142's range"
    # 6. the overhang above the joint
    defl, stress = bending()
    out["press_deflection_mm"], out["press_stress_mpa"] = round(defl, 4), round(stress, 2)
    assert defl < GAP / 10, "a press on the glass bends the frame onto the upper segment"
    # 7. the screws' pull under that press: a press pushes the frame onto the face, so it can only tip about the top of
    #    its seat (z 97); the two lower screws hold that, and the upper two carry nothing
    out["m3_pull_n"] = round(PRESS_N * (Z1 - SEAT_Z1) / (SEAT_Z1 - FRAME_SCREW_Z[0]) / 2, 2)
    # 8. it prints standing without supports: no face past 45 degrees is more than 6 mm across, the one-sided reach
    #    lanes/qa/supports.md takes to print bare (T-0278, [assumed]; B-006 settles it)
    printed = build()
    pb = printed.bounding_box()
    out["as_printed_mm"] = (round(pb.size.X, 2), round(pb.size.Y, 2), round(pb.size.Z, 2))
    out["overhang_across_mm"] = round(overhangs(printed), 2)
    assert out["overhang_across_mm"] <= REACH, f"a face {out['overhang_across_mm']} mm across hangs in the air as the frame is printed"
    return out


def build():
    """Turned to print: standing on its bottom edge (z = 10 down), lowest face on z = 0, centred in x and y."""
    f = frame()
    b = f.bounding_box()
    return Pos(-b.center().X, -b.center().Y, -b.min.Z) * f


if __name__ == "__main__":
    for k, v in verify().items():
        print(f"{k}: {v}")
