#!/usr/bin/env python3
"""How long must every wire that moves be, from the control board to the part at its end? (T-0071)

ADR-0027 puts the track motor on the cart, so every moving wire now leaves the starter's base through ONE rolling
loop (the track loop, a 600 mm chain whose fixed end is at the starter's right edge), then a vertical loop up the
mast (the mast loop) and, for the cup switch only, a loop along the beam (the beam loop). This script adds up each
wire's run, segment by segment, and prints the length to buy or cut, with the working.

Frame: cad's wall frame (demo/components.json "frame": X along the wall from the first bin's left edge, tower X -120
to 0; Y from the front of the pocket block; Z up from the underside of the bottom bins, base Z -70 to 0).
`xm` is the mast's X; every cart-mounted point is given relative to it, so the answer does not depend on where the
cart is: inside a rolling loop the cable length is constant (that is what the loop is for).

Every input is [assumed] unless its comment says otherwise. The routing factor is swept (ladder rung 3) and the
length to buy is taken at the worst factor plus the end allowance.

    python3 lanes/elec/scripts/cable_runs.py

The cover loop's fixed wires (T-0178, ICD-02 section 6) are added by `cover_loop_runs()`: one harness per column,
the same in every bin base, plus the tower's and the cap's lid sensor and the board's lead W15.
"""
import math

# --- fixed points -----------------------------------------------------------------------------------------------
BOARD = (360.0, 41.0, -54.0)         # proposed here: base 2 front compartment, long side along X (ADR-0027 sec. 5)
TRACK_FIXED = (425.0, 92.0, -62.0)   # ADR-0027 sec. 4: fixed end at the starter's right edge x 425, lane y 85-100
TRACK_CHAIN = 600.0                  # ADR-0027 sec. 4: "Use 600 mm" [derived there]; serves N = 2, 3, 4 unchanged

# --- points on the cart, relative to the mast (dx from the mast's X) -------------------------------------------
TRACK_MOVING = (0.0, 145.0, -62.0)    # moving run in the trough's front lane y 138-153 (ADR-0027 sec. 4)
LIFT_MOTOR = (-33.0, 217.6, -49.0)    # beside the mast on the screw side; connector at the body's lower end
TRACK_MOTOR = (55.65, 217.6, -1.0)    # ADR-0027: x + 55.65, upright, shaft down, body z -49 to -1: lead leaves the top
WALL_END = (70.0, 150.0, -55.0)       # ADR-0027 sec. 6: on the right-hand side of the cart
MAST_FIXED = (10.0, 235.0, -40.0)     # foot of the mast loop on the cart, behind the screw (ADR-0016: y 230-240)

# --- the mast loop: vertical, fixed end on the cart, moving end on the lift carriage ----------------------------
CARRIAGE_TOP_Z = 190.0   # beam underside at the top level's travel height is 83.1 + 100 = 183.1 (components.json
                         # reference pose + pitch_z); the loop clamps on the carriage about 7 mm above it
MAST_R = 20.0            # ICD-02 sec. 4 / ADR-0016: 10 mm chain, 20 mm radius
# --- the beam loop: horizontal along the beam, fixed end at the root, moving end on the head --------------------
BEAM_ROOT_Y = 200.0      # beam root clamp y 194-210 (ADR-0016 table)
CUP_Y_MIN = 155.5 - 117.0  # reference pose cup Y 155.5 at the home end; reach travel 117 mm (twin TRAVEL_Y_MM)
BEAM_R = 15.0            # ADR-0016: 15 mm beam loop

# --- on the lift carriage, from the mast loop's clamp ----------------------------------------------------------
CARRIAGE_TO = {"reach motor": 80.0, "Y home switch": 60.0, "Z home switch": 100.0, "beam loop root": 50.0}

ROUTE_FACTORS = (1.15, 1.3, 1.45)    # routed / straight-line (manhattan) for the free runs; loops are exact
END_ALLOWANCE = 100.0                # per wire: 50 mm at each end for the connector, a strain relief and a drip bend
CLAMP = 20.0                         # cable held straight at each end of a chain


def manhattan(a, b):
    return sum(abs(p - q) for p, q in zip(a, b))


def free(a, b, f):
    return manhattan(a, b) * f


def runs(f):
    """Length of each wire for routing factor f, as a list of (name, [(segment, mm), ...])."""
    to_loop = free(BOARD, TRACK_FIXED, f)
    track = TRACK_CHAIN + 2 * CLAMP
    mast = (CARRIAGE_TOP_Z - MAST_FIXED[2]) + math.pi * MAST_R + 2 * CLAMP
    beam = (BEAM_ROOT_Y - CUP_Y_MIN) + math.pi * BEAM_R + 2 * CLAMP
    base = [("board to track loop", to_loop), ("track loop", track)]
    up = base + [("cart to mast loop", free(TRACK_MOVING, MAST_FIXED, f)), ("mast loop", mast)]
    out = [
        ("track motor X", base + [("cart to motor", free(TRACK_MOVING, TRACK_MOTOR, f))]),
        ("lift motor Z", base + [("cart to motor", free(TRACK_MOVING, LIFT_MOTOR, f))]),
        ("wall-end switch", base + [("cart to switch", free(TRACK_MOVING, WALL_END, f))]),
        ("reach motor Y", up + [("carriage to motor", CARRIAGE_TO["reach motor"] * f / 1.3)]),
        ("Y home switch", up + [("carriage to switch", CARRIAGE_TO["Y home switch"] * f / 1.3)]),
        ("Z home switch", up + [("carriage to switch", CARRIAGE_TO["Z home switch"] * f / 1.3)]),
        ("cup switch", up + [("carriage to beam root", CARRIAGE_TO["beam loop root"] * f / 1.3), ("beam loop", beam)]),
    ]
    return out


# --- the cover loop (T-0178): fixed wires, nothing moves ----------------------------------------------------------
# Wall frame, column origin x0 = c * 216. Contact halves sit at (y 68.5, z 24 above the base's underside) on each joint
# face (cad/parts/bin_shell.py CONTACT_YZ); the wires leave them from behind, 7 mm in (CONTACT_DEPTH).
COL_W = 216.0
CONTACT = (68.5, -46.0)              # y, z of a contact half's centre [verified in bin_shell.py: CONTACT_YZ, BASE_H 70]
CONTACT_IN = 7.0                     # wires leave the half this far inside the face
POST_X = COL_W - 6.0                 # x0 + 210: the wire channel in the joint frame's post and strut [assumed: the frame
                                     # is not drawn yet; ADR-0027 puts its post, 20 x 6 mm, at the column's right edge]
FLOOR_Z = -68.5                      # groove under the base floor (floor 3 mm, groove 1.5 deep) [assumed]
REAR_Y = 245.5                       # channel up the base's rear wall and the post, behind the back cover (244) [assumed]
STRUT_Z = 201.0                      # along the joint frame's strut, at lid height, front to back [assumed]
LID_REED = (176.0, 8.0, 198.3)       # T-0178, cover_sensor.py: x0 + W - 40, in the top bin's lintel
BACK_REED = (108.0, 235.6, 190.0)    # T-0178, cover_sensor.py: in the top rail's rear slot
END_REED_IN, END_REED_Y = 8.5, 4.5   # end lids: corner boss, from the outer wall's outer face (cover_sensor.py)
TOWER_X, CAP_W = -120.0, 82.0        # the tower's outer face; the cap's width (ADR-0027 Amendment 1)
SPLICE = 60.0                        # each reed's own 300 mm leads are cut to this and soldered to the run [assumed]


def _path(points, f):
    return sum(manhattan(a, b) for a, b in zip(points, points[1:])) * f


def cover_loop_runs(f, ncols=3, board_col=1):
    """Every cover-loop wire, as (name, mm), for routing factor f. Single wires; a pair is two rows."""
    out = []
    for c in range(ncols):
        x0 = c * COL_W
        cl = (x0 + CONTACT_IN, *CONTACT)
        cr = (x0 + COL_W - CONTACT_IN, *CONTACT)
        down = [(x0 + POST_X, CONTACT[0], CONTACT[1]), (x0 + POST_X, CONTACT[0], FLOOR_Z),
                (x0 + POST_X, REAR_Y, FLOOR_Z), (x0 + POST_X, REAR_Y, STRUT_Z)]            # contact zone up to the strut
        lid = (x0 + LID_REED[0], LID_REED[1], LID_REED[2])
        back = (x0 + BACK_REED[0], BACK_REED[1], BACK_REED[2])
        to_lid = [(x0 + POST_X, LID_REED[1], STRUT_Z), lid]
        to_back = [(x0 + POST_X, REAR_Y, BACK_REED[2]), (x0 + POST_X, BACK_REED[1], BACK_REED[2]), back]
        out.append((f"col{c} out: left contact to lid reed", _path([cl, cr] + down + to_lid, f) - SPLICE))
        out.append((f"col{c} link: lid reed to back reed", _path([lid] + to_lid[::-1][1:] + [down[-1]] + to_back, f) - 2 * SPLICE))
        out.append((f"col{c} out: back reed to right contact", _path(to_back[::-1] + down[::-1] + [cr], f) - SPLICE))
        if c == board_col:                       # the return leg is broken here into the board's lead W15
            board = (360.0, 41.0, -54.0)         # BOARD above
            out.append((f"col{c} W15 return in: right contact to board", _path([cr, board], f)))
            out.append((f"col{c} W15 return out: board to left contact", _path([board, cl], f)))
        else:
            out.append((f"col{c} return: right contact to left contact", _path([cr, cl], f)))
    for name, outer, sgn, face in (("tower", TOWER_X, 1, 0.0), ("cap", ncols * COL_W + CAP_W, -1, ncols * COL_W)):
        con = (face - sgn * CONTACT_IN, *CONTACT)
        reed = (outer + sgn * END_REED_IN, END_REED_Y, LID_REED[2])
        corner = [(outer + sgn * 5.0, CONTACT[0], CONTACT[1]), (outer + sgn * 5.0, END_REED_Y, CONTACT[1]),
                  (outer + sgn * 5.0, END_REED_Y, LID_REED[2])]
        for leg in ("out", "return"):
            out.append((f"{name} lid reed {leg}", _path([con] + corner + [reed], f) - SPLICE))
    return out


def cover_loop_summary(ncols=3):
    """(wire to cut per leg with allowance, total cut, worst factor) for a wall of ncols columns."""
    worst = max(ROUTE_FACTORS)
    rows = [(n, math.ceil((mm + END_ALLOWANCE) / 50.0) * 50) for n, mm in cover_loop_runs(worst, ncols)]
    return rows, sum(mm for _, mm in rows)


def main():
    print("Loops (exact, no routing factor):")
    print(f"  track loop  {TRACK_CHAIN:.0f} chain + 2 x {CLAMP:.0f} clamp = {TRACK_CHAIN + 2 * CLAMP:.0f} mm")
    m = (CARRIAGE_TOP_Z - MAST_FIXED[2]) + math.pi * MAST_R + 2 * CLAMP
    print(f"  mast loop   rise {CARRIAGE_TOP_Z:.0f} - ({MAST_FIXED[2]:.0f}) = {CARRIAGE_TOP_Z - MAST_FIXED[2]:.0f}"
          f" + pi x {MAST_R:.0f} + 2 x {CLAMP:.0f} = {m:.0f} mm")
    b = (BEAM_ROOT_Y - CUP_Y_MIN) + math.pi * BEAM_R + 2 * CLAMP
    print(f"  beam loop   span {BEAM_ROOT_Y:.0f} - {CUP_Y_MIN:.1f} = {BEAM_ROOT_Y - CUP_Y_MIN:.1f}"
          f" + pi x {BEAM_R:.0f} + 2 x {CLAMP:.0f} = {b:.0f} mm")
    print()
    table = {f: runs(f) for f in ROUTE_FACTORS}
    print(f"{'wire':18s}" + "".join(f"  x{f:<5}" for f in ROUTE_FACTORS) + "  buy/cut (worst + 100 mm, to 50 mm up)")
    for i, (name, _) in enumerate(table[ROUTE_FACTORS[0]]):
        totals = [sum(mm for _, mm in table[f][i][1]) for f in ROUTE_FACTORS]
        buy = math.ceil((max(totals) + END_ALLOWANCE) / 50.0) * 50
        print(f"{name:18s}" + "".join(f"  {t:6.0f}" for t in totals) + f"  {buy:6d} mm")
    print()
    print("Working at x1.3:")
    for name, segs in table[1.3]:
        print(f"  {name:16s} " + " + ".join(f"{s} {mm:.0f}" for s, mm in segs)
              + f" = {sum(mm for _, mm in segs):.0f} mm")
    print()
    print("Cover loop (T-0178), fixed 28 AWG single wires, cut at the worst factor + 100 mm, to 50 mm up:")
    rows, total = cover_loop_summary(3)
    for n, mm in rows:
        print(f"  {n:44s} {mm:5d} mm")
    print(f"  three columns: {len(rows)} wires, {total} mm in all ({total / 1000:.2f} m)")
    for n in (2, 4):
        r, t = cover_loop_summary(n)
        print(f"  {n} columns: {len(r)} wires, {t / 1000:.2f} m;", end="")
    per_col = [mm for n, mm in cover_loop_summary(3)[0] if n.startswith("col0")]
    print(f"\n  one add-on column's harness: {len(per_col)} wires, {sum(per_col)} mm")


if __name__ == "__main__":
    main()
