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


if __name__ == "__main__":
    main()
