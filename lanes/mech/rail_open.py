#!/usr/bin/env python3
"""What holds the top guide rail while column 2 is open and both struts beside it are off (T-0509; user manual chapters 19 to 21).

A joint frame's strut ties its post to the bins' fronts. With it off, the post stands on a foot 6 mm deep and the rail hangs 12 mm in
front of that foot, so post and rail want to fall forward, over the open column. What is left to stop them is the lids still in place:
a lid's grooves sit over tongues on its bin's front wall, and its ribs stand in the rail's top slot, so the lid does what the strut did,
with 0.2 mm of room at each fit. This script asks three things of the drawn pieces:

  lean    how far forward the rail can go before every fit that still holds it is taken up, and whether the posts' plates, 6 mm behind
          the bins, then stand in the way of a bin going straight up. A linear programme over the fits; no friction is counted on.
  loads   what those fits carry: the weight hanging in front of the feet, and the mast's push with the cart where it may stand.
  lift    what it takes to lift the rail off, for instance by catching it with a bin.

    python3 lanes/mech/rail_open.py          the tables; exit 1 if a row fails (needs build123d: it reads the drawn shell)
    python3 lanes/mech/rail_open.py --test   the same, and that the check bites (planted faults)

Rigid pieces, nothing measured: B-006 step 4.11 tries it. Frame: the bin frame of ICD-01; "forward" is toward the front, -y. Run by cad.yml.
"""
import sys
from pathlib import Path

from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "cad" / "parts"))
import bin_shell as B            # noqa: E402
from build123d import Pos        # noqa: E402

S, W = B.section(), B.W
G = 9.81
TOP = B.NZ * B.H                                    # 200: the lids' plane, where ribs, tongues and the posts' plates are
ALU_G_CM3 = 2.70                                    # [assumed] 6063 aluminium
B._vslot()
from bought.vslot2020 import AREA_PUBLISHED         # noqa: E402  mm2 [verified there]
RAIL_KG_MM = AREA_PUBLISHED[0] * ALU_G_CM3 / 1e6    # 0.44 kg a metre
PRINT_PLAY = 0.15                                   # mm [assumed] more room at every fit than drawn: a loose print; a slot 6.3 wide is this much a side
BIN_ROOM = 2.0                                      # mm [assumed] left between a post's plate and a bin's way up, for the hands that lift it
PLA_MPA, FRICTION = 10.0, S.FRICTION                # section_check.py's limit for PLA under a load that stays, and its friction, both [assumed]
PUSH = S.foll_hi                                    # 3.7 N backward, the most the mast's roller presses [derived from assumed: section_check.py]
RIB_X = [(x - 10.0, x + 10.0) for x in B.SADDLE_X]  # a bin lid's two ribs, in its column (build_lid)
TONGUES = B.FRONT_TONGUE_X
X_SOCKET = (B._rail_x0(), -B.TOWER + B.SHELL + B.END_SEAT_L)                     # -111 to -77: the rail in the tower's socket
X_SCREW = -B.TOWER + B.PAD_SCREW_X                                               # -91
TOWER_LID_X, TOWER_RIB_X = [x - B.TOWER for x in B._end_runs(B.TOWER)[0][1]], (-B.TOWER / 2 - 10.0, -B.TOWER / 2 + 10.0)
P_HALF = B.PX / 2                                   # the last pocket column's middle is this far from its column's edge
SEAMS = (int(W), int(2 * W))                                  # the posts beside column 2


def grams(solid, rho=B.PLA_G_CM3):
    return solid.volume / 1000 * rho


def room(piece, other, sign):
    """How far `piece` moves along y (sign +1 back, -1 forward) before it meets `other`; up to 1 mm."""
    hit = lambda d: B._common(Pos(0, sign * d, 0) * piece, other) > 1e-3      # noqa: E731
    lo, hi = 0.0, 1.0
    assert not hit(0.0) and hit(hi), "no fit found within 1 mm: the pieces no longer locate each other"
    for _ in range(12):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if hit(mid) else (mid, hi)
    return hi


def drawn():
    """Rooms and weights read off cad's solids."""
    lid, shell = Pos(0, 0, TOP) * B.build_lid(first=True), Pos(0, 0, TOP - B.H) * B.build_shell()
    rail = B.rail_body(*B.top_rail_pieces()[0], B.GUIDE_Y, TOP, up=-1, back_slot=True, far_slot=True)
    frame = B.build_frame()
    c = frame.center()
    return {"tongue": max(room(lid, shell, s) for s in (-1, 1)), "rib": max(room(lid, rail, s) for s in (-1, 1)),
            "bin_back": shell.bounding_box().max.Y, "plate_front": frame.bounding_box().min.Y, "lid_g": grams(lid), "frame_g": grams(frame),
            "frame_y": c.Y, "strut_g": grams(B.build_strut()), "lid_y": lid.center().Y}


def forward(d, columns, extra=0.0, off=(), at=2 * W):
    """mm the rail can go forward at x = `at`, nothing but the fits holding it. `off`: lids taken away ("lid0", "tower_lid", "lid2").

    Each piece is a straight line y = a + b x at the lids' height. Unknowns: the starter's rail, the lid of column 1, the lift tower's
    lid, and with a third column its rail piece (hinged to the starter's in the frame at x 432) and its lid."""
    tongue, rib = d["tongue"] + extra, d["rib"] + extra
    names = ["rail", "lid0", "tower_lid"] + (["rail2", "lid2"] if columns > 2 else [])
    col = {n: 2 * i for i, n in enumerate(names)}
    a_ub, b_ub, a_eq, b_eq = [], [], [], []

    def row(terms):
        r = [0.0] * (2 * len(names))
        for n, x, s in terms:
            r[col[n]] += s
            r[col[n] + 1] += s * x
        return r

    def within(terms, lo, hi):
        a_ub.extend([row(terms), [-v for v in row(terms)]])
        b_ub.extend([hi, -lo])

    for x in X_SOCKET:
        within([("rail", x, 1)], -B.SOCKET_Y_PLAY - extra, B.SOCKET_Y_PLAY + extra)
    within([("rail", X_SCREW, 1)], -B.SOCKET_Y_PLAY - extra, B.PAD_SET)
    if "tower_lid" not in off:
        for x in TOWER_LID_X:
            within([("tower_lid", x, 1)], -tongue, tongue)
        for x in TOWER_RIB_X:
            within([("rail", x, 1), ("tower_lid", x, -1)], -rib, rib)
    for lid, rail, x0 in (("lid0", "rail", 0.0), ("lid2", "rail2", 2 * W)):
        if lid in off or lid not in names:
            continue
        for a, b in TONGUES:
            for x in (a, b):
                within([(lid, x0 + x, 1)], -tongue, tongue)
        for a, b in RIB_X:
            for x in (a, b):
                within([(rail, x0 + x, 1), (lid, x0 + x, -1)], -rib, rib)
    if columns > 2:                                                       # one line at the seam; the next frame still has its strut
        a_eq.append(row([("rail", 2 * W, 1), ("rail2", 2 * W, -1)]))
        b_eq.append(0.0)
        within([("rail2", 3 * W, 1)], -(B.SLOT_Y[1] - B.SLOT_Y[0] - B.TAB_T) - extra, 0.0)
    r = linprog(row([("rail", at, 1)]), A_ub=a_ub, b_ub=b_ub, A_eq=a_eq or None, b_eq=b_eq or None, bounds=[(None, None)] * (2 * len(names)))
    assert r.status == 0, r.message
    return -r.fun


def hanging(d):
    """[(what, kg, mm in front of the posts' feet, x)] of everything that hangs on the starter's rail and could tip it forward."""
    x0, x1 = B.top_rail_pieces()[0]
    foot = B.Y_BACK                                                       # 241: the front edge of a post's foot, what it would tip over
    half_lid = d["lid_g"] / 1000 * d["lid_y"] / B.GUIDE_Y                 # the lid's share on the rail, its front lying on the bin
    return [("the rail", RAIL_KG_MM * (x1 - x0), foot - B.GUIDE_Y, (x0 + x1) / 2)] + \
        [(f"the post at x {x:.0f}", d["frame_g"] / 1000, max(0.0, foot - d["frame_y"]), x) for x in SEAMS] + \
        [("column 1's lid, its rear half", half_lid, foot - B.GUIDE_Y, W / 2), ("the strut laid on it", d["strut_g"] / 1000, foot - B.GUIDE_Y, W - 34.0)]


def on_lid(p, x):
    """(N on a rib, N on a tongue) of one lid that alone holds a side force p at x of its column: the ends of its ribs, then of its tongues."""
    out = []
    for a, b in ((RIB_X[0][0], RIB_X[1][1]), (TONGUES[0][0], TONGUES[1][1])):
        r = p * (x - a) / (b - a)
        out.append(max(abs(r), abs(p - r)))
    return tuple(out)


def tongue_mpa(n):
    """MPa at the foot of a tongue pushed at its tip by its end half (a lid that has turned touches with one end)."""
    a, b = TONGUES[0]
    return 6 * n * B.TONGUE_H / ((b - a) / 2 * B.PANEL_TONGUE_W ** 2)


def lift_n(d, at=1.5 * W):
    """N straight up at x = `at` that lift the starter's rail, pivoting on its end in the tower's socket (no snap or magnet counted)."""
    x0 = X_SOCKET[0]
    return sum(kg * G * (x - x0) for _, kg, _, x in hanging(d)) / (at - x0)


def on_foot(d, push):
    """(N the foot of the post at x 216 is pushed back with, N standing on it). The lids hold the rail at its top, so what turns it
    about that line ends at the feet: the weight in front of them, and the roller's push, which meets the slot's lip 18 mm lower.
    All of it is given to this one post; its weight is what two simple spans, socket to post and post to post, hand it."""
    x0, x1 = (X_SOCKET[0] + X_SOCKET[1]) / 2, SEAMS[0]
    n = 0.0
    for name, kg, _, x in hanging(d):
        if name == "the rail":
            a, b = B.top_rail_pieces()[0]
            n += RAIL_KG_MM * G * ((x1 - a) * ((a + x1) / 2 - x0) / (x1 - x0) + (b - x1) / 2)
        elif x <= x1:
            n += kg * G * (x - x0) / (x1 - x0)
    lip = S.RAIL_Z0 + S.LIP_T - S.LIP_LAND / 2                             # 181.6: where the roller bears
    return (n * (B.Y_BACK - B.GUIDE_Y) + push * (TOP - lip)) / TOP, n


def rows(d, extra=PRINT_PLAY, off=()):
    """[(name, value, limit, holds, note)]."""
    out = []
    gap = d["plate_front"] - d["bin_back"]
    for n in (2, 3):                                                      # a fourth column adds a rail piece beyond a frame that keeps its strut
        for label, more in (("as drawn", 0.0), (f"{extra} mm looser at every fit", extra)):
            lean = forward(d, n, more, off)
            left = gap - lean
            out.append((f"{n} columns, {label}: a post's plate behind a bin's way up (mm)", left, BIN_ROOM, left >= BIN_ROOM,
                        f"{gap:.1f} drawn; the rail can go {lean:.1f} forward at x {SEAMS[1]}, {forward(d, n, more, off, W):.1f} at x {SEAMS[0]}"))
    parts = hanging(d)
    lean_n = sum(kg * G * arm for _, kg, arm, _ in parts) / TOP           # all of it given to the posts, none to the tower's ledge
    for label, push in (("no push", 0.0), ("the cart's whole push on it", PUSH)):
        kick, on = on_foot(d, push)
        out.append((f"the post at x {SEAMS[0]}, {label}: slip of its foot (share)", kick / (FRICTION * on), 1.0, kick <= FRICTION * on,
                    f"{kick:.2f} N back, {on:.1f} N standing on it, friction {FRICTION}"))
    for label, p, x in (("no push, all the leaning at x 432", lean_n, 2 * W), ("cart in the lift tower", PUSH, -37.0),
                        ("cart 12 cm short of column 2 (step 19.3)", PUSH, W - 120.0), ("cart left behind column 2", PUSH, 1.5 * W),
                        ("cart behind column 3 or 4, that column's own lid", PUSH, W - P_HALF)):
        rib, tongue = on_lid(p, x)
        out.append((f"{label}: a lid's tongue on the bin (MPa)", tongue_mpa(tongue), PLA_MPA, tongue_mpa(tongue) <= PLA_MPA,
                    f"{p:.2f} N there; {rib:.1f} N at a rib, {tongue:.1f} at a tongue, that lid alone holding"))
    return out


def show(rs):
    for name, v, lim, ok, note in rs:
        print(f"{name:<86}{v:7.2f}{lim:7.2f}  {'ok' if ok else 'FAIL'}  ({note})")
    return all(r[3] for r in rs)


def main():
    d = drawn()
    ok = show(rows(d))
    print("\nWithout a lid that is still on in chapter 19 (rail forward at x 432 / room left, mm; as drawn):")
    for off, n in ((("lid0",), 2), (("lid2",), 3), (("tower_lid",), 2), (("lid0", "tower_lid"), 2)):
        f = forward(d, n, 0.0, off)
        print(f"  {n} columns, {' and '.join(off)} off: {f:.1f} / {d['plate_front'] - d['bin_back'] - f:.1f}")
    up = lift_n(d)
    print(f"To lift the rail in the middle of column 2: {up:.1f} N, {up / G * 1000:.0f} g on a scale (two columns; more with a third)")
    if "--test" in sys.argv:
        room_left = d["plate_front"] - d["bin_back"]
        assert not all(r[3] for r in rows(d, off=("lid0",))), "column 1's lid off is not caught"
        assert not all(r[3] for r in rows({**d, "plate_front": d["bin_back"] + 2.0})), "a plate drawn 2 mm behind the bins is not caught"
        assert not all(r[3] for r in rows(d, extra=1.5)), "fits 1.5 mm loose are not caught"
        assert forward(d, 3) <= forward(d, 2) + 1e-6 and 0 < forward(d, 2, at=W) < forward(d, 2) < room_left
        # by hand, with the socket's and the tower lid's holds far away: one lid alone, its own turn and the rail's turn in it
        a, b, c, e = TONGUES[0][0], TONGUES[1][1], RIB_X[0][0], RIB_X[1][1]
        x = 2 * W
        by_hand = d["tongue"] * (2 * x - a - b) / (b - a) + d["rib"] * (2 * x - c - e) / (e - c)
        assert forward(d, 2) <= by_hand + 1e-6, "the programme lets the rail go further than column 1's lid alone does"
        print(f"tests pass (column 1's lid alone, by hand: {by_hand:.2f} mm)")
    print("rail_open: " + ("the rail stays up with both struts off" if ok else "FAILS"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
