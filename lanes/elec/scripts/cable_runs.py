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

    python3 lanes/elec/scripts/cable_runs.py        exit 1 if a wire channel is too narrow, as drawn or as ICD-02 states it

CI (`elec cables`) runs it and `check_icd02.py`, which fails when a length here and in ICD-02 differ (T-0283).

The cover loop's fixed wires (T-0178, ICD-02 section 6) are added by `cover_loop_runs()`: one harness per column,
the same in every bin base, plus the tower's and the cap's lid sensor and the board's lead W15. Their places in the joint
frame, the lintel and the rail's slot are cad's (`bin_shell.py`); `channels()` counts the wires in each channel from the
same polylines the lengths come from, and `channel_problems()` holds cad's width and ICD-02's to that count (T-0289).
"""
import ast
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "simulation" / "twin"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import params as P  # noqa: E402  the twin's numbers: base height, shell, tower width (ADR-0015, ADR-0016)
import cover_sensor as CS  # noqa: E402  where the reeds are, and read_bin_shell(): cad's computed constants

BIN_SHELL = ROOT / "cad" / "parts" / "bin_shell.py"
ICD = ROOT / "docs" / "interfaces" / "ICD-02-electrical.md"


def cad_value(name, path=BIN_SHELL):
    """A literal constant from a cad part's source, read without build123d (T-0243). ADR-0021: a part's position is
    stated once, in cad; this script reads it there instead of copying it."""
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            return ast.literal_eval(node.value)
    raise KeyError(f"{name} is not a literal constant in {path}")


# --- fixed points -----------------------------------------------------------------------------------------------
BOARD = (356.0, 45.1, -50.0)         # T-0089 (lanes/mech/findings/T-0089.md): base 2 front, on 7 mm standoffs; was
                                     # (360, 41, -54), which entered the wire lane and stood 3 mm over the floor
TRACK_FIXED = (425.0, 92.0, -62.0)   # ADR-0027 sec. 4: fixed end at the starter's right edge x 425, lane y 85-100
TRACK_CHAIN = 600.0                  # ADR-0027 sec. 4: "Use 600 mm" [derived there]; serves N = 2, 3, 4 unchanged

# --- points on the cart, relative to the mast (dx from the mast's X) -------------------------------------------
TRACK_MOVING = (44.0, 145.0, -62.0)   # ADR-0027 Amendment 1, ICD-01 sec. 6: the loop's moving end on an arm at X +44,
                                      # moving run in the trough's front lane y 138-153 (was at the mast, dx 0)
LIFT_MOTOR = (-33.0, 217.6, -49.0)    # beside the mast on the screw side; connector at the body's lower end [assumed]
TRACK_MOTOR = (85.85, 181.85, -8.0)   # ADR-0027 Amendment 1, ICD-01 sec. 6: 17HS15-1504S1, axis X +85.85, y 203, shaft
                                      # down, body y 181.85-224.15, z -42 to -3. Its pin connector sits on the body's
                                      # top end; taken on the front face (toward the loop arm), 5 mm down [assumed: cad
                                      # orients it]. Was (55.65, 217.6, -1) with the 17HS19-2004S1
WALL_END = (91.3, 233.0, -8.4)        # the wall-end switch's lugs as drawn (T-0305): they face the tower at X +91.3, z -3.3 to
                                      # -13.5 (middle taken), y 233; its wires follow the motor's leads to the loop arm.
                                      # Was the case's datum, X +94.0 (T-0180)
MAST_FIXED = (10.0, 235.0, -40.0)     # foot of the mast loop on the cart, behind the screw (ADR-0016: y 230-240)

# --- the mast loop: vertical, fixed end on the cart, moving end on the lift carriage ----------------------------
CARRIAGE_TOP_Z = 190.0   # beam underside at the top level's travel height is 83.1 + 100 = 183.1 (components.json
                         # reference pose + pitch_z); the loop clamps on the carriage about 7 mm above it
MAST_R = 20.0            # ICD-02 sec. 4 / ADR-0016: 10 mm chain, 20 mm radius
# --- the beam loop: horizontal along the beam, fixed end at the root, moving end on the head --------------------
BEAM_ROOT_Y = 200.0      # beam root clamp y 194-210 (ADR-0016 table)
CUP_Y_MIN = 155.5 - 117.0  # reference pose cup Y 155.5 at the home end; reach travel 117 mm (twin TRAVEL_Y_MM)
BEAM_R = 12.5            # T-0165 (lanes/mech/findings/T-0165.md): the beam tube loop is R 12.5 (ADR-0016 had 15)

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
        # T-0180: the switch's wires follow the track motor's leads from the loop arm, then on to the switch
        ("wall-end switch", base + [("cart to motor", free(TRACK_MOVING, TRACK_MOTOR, f)),
                                    ("motor to switch", free(TRACK_MOTOR, WALL_END, f))]),
        ("reach motor Y", up + [("carriage to motor", CARRIAGE_TO["reach motor"] * f / 1.3)]),
        ("Y home switch", up + [("carriage to switch", CARRIAGE_TO["Y home switch"] * f / 1.3)]),
        ("Z home switch", up + [("carriage to switch", CARRIAGE_TO["Z home switch"] * f / 1.3)]),
        ("cup switch", up + [("carriage to beam root", CARRIAGE_TO["beam loop root"] * f / 1.3), ("beam loop", beam)]),
    ]
    return out


# --- the cover loop (T-0178): fixed wires, nothing moves ----------------------------------------------------------
# Wall frame, column origin x0 = c * 216. Contact halves sit at (y 68.5, z 24 above the base's underside) on each joint
# face (cad/parts/bin_shell.py CONTACT_YZ); the wires leave them from behind, 7 mm in (CONTACT_DEPTH).
_B = CS.read_bin_shell(("W", "Y_BACK", "RAIL_BACK", "RAIL_ZC", "SHELL", "WIRE_D", "WIRE_CLEAR", "CH_DEEP", "CH_W", "RH_ENDS"))
COL_W = _B["W"]
WIRE_D, WIRE_CLEAR, CH_DEEP = _B["WIRE_D"], _B["WIRE_CLEAR"], _B["CH_DEEP"]   # 1.2, 0.6, 1.5
_CY, _CZ = cad_value("CONTACT_YZ")    # y, z of a contact half's centre above the base's underside (bin_shell.py)
CONTACT = (_CY, _CZ - P.ENCLOSURE_BASE_MM)   # bin frame; was a copy, (68.5, -46), until cad moved it to y 67 (T-0243)
CONTACT_IN = 7.0                     # wires leave the half this far inside the face
POST_X = COL_W                       # x0 + 216, the seam: the joint frame's channels as drawn (frame_channels(), T-0270);
                                     # was x0 + 210, where the strut's would cut the root of the frame's hook tab
REAR_Y = _B["Y_BACK"] + CH_DEEP / 2  # 241.75: the channel in the post's FRONT face (and the base's rear wall below it);
                                     # was 245.5, behind the back cover, a line of sight into the machine
STRUT_Z = CS.TOP + CH_DEEP / 2       # 200.75: along the strut's underside, front to back
LINTEL_Z = CS.TOP - CH_DEEP / 2      # 199.25: along the top of the top bin's lintel, reed to seam
SLOT_Y = _B["RAIL_BACK"] - CH_DEEP / 2   # 238.25: in the mouth of the rail's rear slot, in front of the keeper (T-0308)
FLOOR_X = COL_W - 6.0                # x0 + 210: the groove under the base's floor and up its rear wall. Not drawn (T-0309): on
                                     # the seam it would lie between two bases' side walls [assumed]
FLOOR_Z = -68.5                      # groove under the base floor (floor 3 mm, groove 1.5 deep) [assumed]
LID_REED = (CS.LID_REED_X, CS.LID_REED_Y, CS.TOP - CS.REED_TOP_BELOW - CS.REED_D / 2)    # (176, 8, 198.3)
BACK_REED = (CS.BACK_REED_X, _B["RAIL_BACK"] - CS.BACK_REED_DEPTH, _B["RAIL_ZC"])        # (108, 235.6, 190)
END_REED_IN, END_REED_Y = CS.END_REED_IN, CS.END_REED_Y   # end lids: corner boss, from the outer wall's outer face
END_CH_IN = _B["SHELL"] - CH_DEEP / 2    # 2.25: the groove in the end wall's inner face, from its outer face (T-0270)
TOWER_X, CAP_W = CS.TOWER, CS.CAP    # -120, 82: the tower's outer face; the cap's width (ADR-0027 Amendment 1)
SPLICE_LID = 60.0                    # a lid reed's own 300 mm leads are cut to this and soldered to the run [assumed]
SPLICE_BACK = 40.0                   # a back reed's: at 60 the joint lies on the rail's keeper (T-0308) [derived from CAD]
# The plug at each post's foot (T-0362): one Molex 2181130204 cable, cut in two.
PLUG_CABLE = 425.0                   # mm, socket to plug, 28 AWG [verified: DigiKey and Molex, 2026-12-23]
POST_TAIL = 100.0                    # the socket half, on the post's wires
BASE_TAIL = PLUG_CABLE - POST_TAIL   # 325: the plug half, on the base's: long enough to put its joints at the contact, off the wall
PLUG_FREE = 60.0                     # each half reaches this far past its place, to be joined in the fingers [assumed]
PLUG_Z = 20.0                        # its middle, upright in the pocket in the post's foot [assumed]
PLUG_ROOM = (8.0, 4.0, 55.0)         # that pocket: x0 + 206 to 214, y 241 to 245, z 0 to 55 (T-0309 draws it) [assumed]
BASE_SPARE = 50.0                    # BL and BR over their way as drawn: a stripped joint at each end and a hand's pull (T-0400) [assumed]
BRIDGE = 25.0                        # the insulated wire from pin 1 to pin 6 behind each contact half (T-0385) [assumed]
STRUT_SLACK = 30.0                   # both wires in the strut: it is laid 27 mm aside when a column is added (T-0332) [assumed]


def _path(points, f):
    return sum(manhattan(a, b) for a, b in zip(points, points[1:])) * f


def cover_loop_paths(ncols=3, board_col=1):
    """Every cover-loop wire as (name, polyline, mm to add): one row per wire, each going its own way once. What is added
    is negative for the reed leads at its ends, positive for the slack it carries. Lengths and channel counts both come
    from these."""
    out = []
    for c in range(ncols):
        x0 = c * COL_W
        cl = (x0 + CONTACT_IN, *CONTACT)
        cr = (x0 + COL_W - CONTACT_IN, *CONTACT)
        foot = [(x0 + FLOOR_X, *CONTACT), (x0 + FLOOR_X, CONTACT[0], FLOOR_Z), (x0 + FLOOR_X, REAR_Y, FLOOR_Z),
                (x0 + FLOOR_X, REAR_Y, PLUG_Z)]                                     # contact zone to the plug in the post's foot
        post = [foot[-1], (x0 + FLOOR_X, REAR_Y, PLUG_ROOM[2]), (x0 + POST_X, REAR_Y, PLUG_ROOM[2])]   # out of the pocket's top
        top = (x0 + POST_X, REAR_Y, STRUT_Z)
        lid = (x0 + LID_REED[0], *LID_REED[1:])
        back = (x0 + BACK_REED[0], *BACK_REED[1:])
        to_lid = [(x0 + POST_X, LID_REED[1], STRUT_Z), (x0 + POST_X, LID_REED[1], LINTEL_Z),
                  (lid[0], LID_REED[1], LINTEL_Z), lid]                             # strut, down to the lintel, along it
        to_back = [(x0 + POST_X, REAR_Y, BACK_REED[2]), (x0 + POST_X, SLOT_Y, BACK_REED[2]),
                   (back[0], SLOT_Y, BACK_REED[2]), back]                           # out of the post at the rail's height
        out.append((f"col{c} base: left contact to plug", [cl, cr] + foot, PLUG_FREE - BASE_TAIL))
        out.append((f"col{c} post: plug to lid reed", post + [top] + to_lid, PLUG_FREE - POST_TAIL + STRUT_SLACK - SPLICE_LID))
        out.append((f"col{c} link: lid reed to back reed", to_lid[::-1] + [top] + to_back,
                    STRUT_SLACK - SPLICE_LID - SPLICE_BACK))
        # From the rail's height straight down: until T-0289 this wire was taken up to the strut and back (two passes more)
        out.append((f"col{c} post: back reed to plug", to_back[::-1] + post[::-1], PLUG_FREE - POST_TAIL - SPLICE_BACK))
        out.append((f"col{c} base: plug to right contact", foot[::-1] + [cr], PLUG_FREE - BASE_TAIL))
        if c == board_col:                       # the return leg is broken here into the board's lead W15
            out.append((f"col{c} W15 return in: right contact to board", [cr, BOARD], 0.0))
            out.append((f"col{c} W15 return out: board to left contact", [BOARD, cl], 0.0))
        else:
            out.append((f"col{c} return: right contact to left contact", [cr, cl], 0.0))
    for name, outer, sgn, face in (("tower", TOWER_X, 1, 0.0), ("cap", ncols * COL_W + CAP_W, -1, ncols * COL_W)):
        con = (face - sgn * CONTACT_IN, *CONTACT)
        reed = (outer + sgn * END_REED_IN, END_REED_Y, LID_REED[2])
        x = outer + sgn * END_CH_IN
        corner = [(x, *CONTACT), (x, END_REED_Y, CONTACT[1]), (x, END_REED_Y, LID_REED[2])]
        for leg in ("out", "return"):            # no plug: an open groove all the way, and the reed goes in from above, last (T-0362)
            out.append((f"{name} lid reed {leg}", [con] + corner + [reed], -SPLICE_LID))
    return out


def loop_wires(ncols=3, board_col=1):
    """[(end, end, which plug it passes or None)]: the loop as a circuit, joint by joint (T-0362). A joint's mated contacts are
    one node a leg ("j0 out", "j0 ret"); a reed is its own edge. The board's input is "PA0", pulled up; its other wire is "GND"."""
    out = [("j0 out", "tower reed a", None), ("j0 ret", "tower reed b", None), ("tower reed a", "tower reed b", None)]
    for c in range(ncols):
        lid, back, plug = f"col{c} lid reed", f"col{c} back reed", f"col{c} plug"
        out += [(f"j{c} out", lid + " a", plug), (lid + " a", lid + " b", None), (lid + " b", back + " a", None),
                (back + " a", back + " b", None), (back + " b", f"j{c + 1} out", plug)]
        out += [(f"j{c + 1} ret", "PA0", None), ("GND", f"j{c} ret", None)] if c == board_col else [(f"j{c + 1} ret", f"j{c} ret", None)]
    return out + [(f"j{ncols} out", "cap reed a", None), ("cap reed a", "cap reed b", None), ("cap reed b", f"j{ncols} ret", None)]


def ncols_plugs(ncols):
    """Plugs in a wall: one at each bin column's post."""
    return len({p for _, _, p in loop_wires(ncols) if p})


def input_low(wires):
    """True when the input is pulled to ground (every cover on): PA0 reaches GND through these wires."""
    seen, grew = {"PA0"}, True
    while grew:
        more = {q for a, b, _ in wires for p, q in ((a, b), (b, a)) if p in seen} - seen
        seen, grew = seen | more, bool(more)
    return "GND" in seen


def plug_problems():
    """One line per plug that can be left apart, or half in on either pin, with the input still low; at 2, 3 and 4 columns."""
    out = []
    for n in (2, 3, 4):
        wires = loop_wires(n)
        if not input_low(wires):
            out.append(f"{n} columns: the loop reads open with everything joined")
        if ncols_plugs(n) != n:
            out.append(f"{n} columns: {ncols_plugs(n)} plugs, one a column expected")
        for plug in sorted({p for _, _, p in wires if p}):
            pins = [w for w in wires if w[2] == plug]
            assert len(pins) == 2, plug
            for gone in ([pins[0]], [pins[1]], pins):
                if input_low([w for w in wires if w not in gone]):
                    out.append(f"{n} columns: {plug} apart ({len(gone)} of 2 pins) still reads closed")
    return out


def cover_loop_runs(f, ncols=3, board_col=1):
    """Every cover-loop wire, as (name, mm), for routing factor f. Single wires; a pair is two rows."""
    return [(n, _path(pts, f) + add) for n, pts, add in cover_loop_paths(ncols, board_col)]


# --- the loop's channels (ICD-02 section 6, T-0272; counted from the polylines above since T-0289) -------------------
# name in ICD-02: (axis the channel runs along, the two other coordinates in column 0's wall frame, its name in cad's CH_W)
CHANNELS = {
    "Lintel": ("x", (LID_REED[1], LINTEL_Z), "lintel"),
    "Strut": ("y", (POST_X, STRUT_Z), "strut"),
    "Post": ("z", (POST_X, REAR_Y), "post"),
    "Rail's rear slot": ("x", (SLOT_Y, BACK_REED[2]), None),        # cad: back_reed_wire_room(), 2 wires wide
    "Base's rear wall": ("z", (FLOOR_X, REAR_Y), None),             # not drawn (T-0309)
    "Base's floor groove": ("y", (FLOOR_X, FLOOR_Z), None),         # not drawn (T-0309)
    "End corner": ("z", (TOWER_X + END_CH_IN, END_REED_Y), "end"),
}


def width_for(wires):
    """mm: the wires lying side by side, plus the clearance."""
    return wires * WIRE_D + WIRE_CLEAR


def passes(paths, axis, at):
    """The most wire passes any one cross-section of a channel sees: a wire that goes up and comes back counts twice."""
    i = "xyz".index(axis)
    legs = [tuple(sorted((a[i], b[i]))) for _, pts, _ in paths for a, b in zip(pts, pts[1:])
            if abs(a[i] - b[i]) > 1e-6
            and all(abs(q - v) < 1e-6 for p in (a, b) for q, v in zip([c for j, c in enumerate(p) if j != i], at))]
    cuts = sorted({v for leg in legs for v in leg})
    return max((sum(lo < (u + v) / 2 < hi for lo, hi in legs) for u, v in zip(cuts, cuts[1:])), default=0)


def channels():
    """{name: (wires, mm wide they need, mm wide cad draws it or None)}, for one bin column and the tower's corner."""
    paths = cover_loop_paths(1, board_col=None)
    out = {}
    for name, (axis, at, key) in CHANNELS.items():
        n = passes(paths, axis, at)
        out[name] = (n, width_for(n), _B["CH_W"][key] if key else None)
    return out


def stated_channels(text):
    """{name: (wires, mm wide, mm deep)} as ICD-02 section 6's channel table states them."""
    rows = re.findall(r"^\| \*\*([^|*]+)\*\* \| (\d+) \| ([\d.]+) × ([\d.]+) mm \|", text, re.M)
    return {n: (int(w), float(wide), float(deep)) for n, w, wide, deep in rows}


def channel_problems(text, need=None):
    """One line per channel that is too small for its wires, as cad draws it or as ICD-02 (`text`) states it."""
    need, said, out = need or channels(), stated_channels(text), []
    for name, (n, wide, drawn) in need.items():
        if n == 0:
            out.append(f"{name}: no wire runs in it; cable_runs.py's CHANNELS and its polylines have come apart")
        if drawn is not None and drawn < wide - 1e-6:
            out.append(f"{name}: {n} wires need {wide:.1f} mm, cad draws {drawn:.1f}")
        if name not in said:
            out.append(f"{name}: ICD-02 section 6 has no row for it")
            continue
        wires, w, d = said[name]
        if wires != n:
            out.append(f"{name}: ICD-02 says {wires} wires, the route has {n}")
        if w < wide - 1e-6:
            out.append(f"{name}: {n} wires need {wide:.1f} mm, ICD-02 says {w} mm")
        if drawn is not None and abs(w - drawn) > 0.05:
            out.append(f"{name}: ICD-02 says {w} mm wide, cad draws {drawn:.1f}")
        if d < WIRE_D or abs(d - CH_DEEP) > 1e-6:
            out.append(f"{name}: ICD-02 says {d} mm deep, cad's CH_DEEP is {CH_DEEP}, a wire {WIRE_D}")
    out += [f"{name}: a row in ICD-02 that cable_runs.py does not know" for name in said if name not in need]
    return out


def splice_places():
    """[(reed, where the middle of its solder joint falls)]: x from the column's left edge, y from the front."""
    end = LID_REED[0] + CS.REED_L / 2
    over = SPLICE_LID - (POST_X - end)              # what is left of a lid reed's lead once it is at the seam
    return [("lid reed", f"in the strut's channel, y {LID_REED[1] + over:.0f}"),
            ("back reed", f"in the rail's rear slot, x0 + {BACK_REED[0] + CS.REED_L / 2 + SPLICE_BACK:.0f} "
                          f"(clip ends at {BACK_REED[0] + _B['RH_ENDS'][1]:.0f}, the keeper starts at 174)")]


# --- fixed runs on the base floor (T-0089, as T-0183 drew them; T-0243): the 24 V pair and the X home pair --------
# Every place below is read from cad/parts/bin_shell.py (section "what stands in the bases"), never retyped. A base
# piece's frame is the bin frame with z + BASE_H and, for the tower base, x + TOWER.
FLOOR_TOP = -P.ENCLOSURE_BASE_MM + P.ENCLOSURE_SHELL_MM          # -67: the inside floor of every base
LANE_Y, LANE_Z = 3.0, FLOOR_TOP + 1.5  # the floor wire lane along the front wall, y 0 to 6, a pair lying on the floor:
                                     # in front of the regulator (y 7 up), the pump's collars (y 6.5 up) and the board's
                                     # tray (y 8 up) as drawn [derived from bin_shell.py REG_BODY, PUMP_FEET, TRAY_RECT]
_N0, _N1, _NH = cad_value("WIRE_NOTCH")                 # 10 x 6 mm notch at floor level through each facing side wall
NOTCH_Y = (_N0 + _N1) / 2                               # 35: y 30 to 40, not on the lane (T-0089 put them at y 0 to 6)
JOG = cad_value("FIT_RESERVE")                          # 12: wires leave the lane this far from a joint wall, clear of
                                                        # the regulator (x 50), the comb (to x 190), the pump (x 243)
JOINT_X = (0.0, COL_W)                                  # the notched walls the two pairs cross: tower | base 1 | base 2
_jx0, _jx1, _jy0, _jy1, _jz0, _jz1 = cad_value("JACK_BODY")   # tower-base frame
JACK = (_jx0 - P.ENCLOSURE_TOWER_MM + (_jx1 - _jx0) / 2, (_jy0 + _jy1) / 2,
        _jz0 - P.ENCLOSURE_BASE_MM + (_jz1 - _jz0) / 2)      # (-98, 30, -45): the jack's body centre
JACK_TERM = (_jx1 - P.ENCLOSURE_TOWER_MM, JACK[1], JACK[2])  # its screw terminals at the body's inner end, x -79
_fx0, _fx1, _fy0, _fy1 = cad_value("FUSE")[:4]
FUSE_IN = (_fx0 - P.ENCLOSURE_TOWER_MM, (_fy0 + _fy1) / 2, LANE_Z)   # the fuse holder in its cradle, x -65 to -25
FUSE_OUT = (_fx1 - P.ENCLOSURE_TOWER_MM, FUSE_IN[1], LANE_Z)
X_HOME = (cad_value("XHOME_SWITCH_X"), 186.0, -20.0)    # ICD-02 sec. 2, T-0110: the X home switch (components.json)
_gx0, _gx1, _gd, _gy = cad_value("XHOME")               # tower-base frame: the groove in the floor and its far end
X_CHANNEL_X = (_gx0 + _gx1) / 2 - P.ENCLOSURE_TOWER_MM  # -115.5, along the outer wall
X_CHANNEL_Z = FLOOR_TOP - _gd / 2                       # -68: in the floor, 1 mm of floor under it (was -65.5, a rib)
X_CHANNEL_END = _gy                                     # 185.5: across to the switch at y 184 to 187


def _through_notches(x_from, x_to):
    """The lane-to-notch jogs a floor pair makes from x_from to x_to: up to y 35 at each joint wall and back."""
    pts = []
    for xw in JOINT_X:
        if x_from < xw < x_to:
            pts += [(xw - JOG, LANE_Y, LANE_Z), (xw - JOG, NOTCH_Y, LANE_Z),
                    (xw + JOG, NOTCH_Y, LANE_Z), (xw + JOG, LANE_Y, LANE_Z)]
    return pts


def fixed_runs(f):
    """(name, mm) for the fixed board-to-part wires on the base floor, at routing factor f."""
    up = (BOARD[0], LANE_Y, LANE_Z)
    x_home = ([X_HOME, (X_HOME[0], X_CHANNEL_END, X_CHANNEL_Z), (X_CHANNEL_X, X_CHANNEL_END, X_CHANNEL_Z),
               (X_CHANNEL_X, LANE_Y, X_CHANNEL_Z), (X_CHANNEL_X, LANE_Y, LANE_Z)]
              + _through_notches(X_CHANNEL_X, BOARD[0]) + [up, BOARD])
    jack = ([JACK, JACK_TERM, FUSE_IN, FUSE_OUT, (-JOG, FUSE_IN[1], LANE_Z), (-JOG, NOTCH_Y, LANE_Z),
             (JOG, NOTCH_Y, LANE_Z), (JOG, LANE_Y, LANE_Z)]
            + _through_notches(JOG + 1, BOARD[0]) + [up, BOARD])
    return [("X home pair (W10)", _path(x_home, f)), ("24 V pair (W01)", _path(jack, f))]


def to_cut(worst_mm):
    """Length to buy or cut: the worst routing factor's length plus the end allowance, up to the next 50 mm."""
    return math.ceil((worst_mm + END_ALLOWANCE) / 50.0) * 50


def cut_lengths():
    """{wire: (mm at factor 1.3, mm to buy or cut)} for the moving wires and the two fixed floor runs, by the names main()
    prints. `check_icd02.py` compares these with ICD-02 (T-0283)."""
    each = {f: [(n, sum(mm for _, mm in segs)) for n, segs in runs(f)] + fixed_runs(f) for f in ROUTE_FACTORS}
    return {n: (at13, to_cut(max(each[f][i][1] for f in ROUTE_FACTORS))) for i, (n, at13) in enumerate(each[1.3])}


def in_groove(name):
    """BL and BR (T-0400): the base's two wires on the plug's long lead. They lie in a groove, or straight across the floor from
    contact to contact, so nothing wanders and the way as drawn is the length."""
    return " base: " in name


def cut_groove(way_mm):
    """Length to cut a wire that lies in a groove: its way as drawn, BASE_SPARE for its two joints, up to the next 50 mm."""
    return math.ceil((way_mm + BASE_SPARE) / 50.0) * 50


def cover_loop_summary(ncols=3):
    """(wire to cut per leg with allowance, total cut, worst factor) for a wall of ncols columns. Without the contacts' bridges."""
    worst = max(ROUTE_FACTORS)
    drawn = dict(cover_loop_runs(1.0, ncols))
    rows = [(n, cut_groove(drawn[n]) if in_groove(n) else to_cut(mm)) for n, mm in cover_loop_runs(worst, ncols)]
    return rows, sum(mm for _, mm in rows)


def bridges(ncols=3):
    """(how many, mm of wire in all): the short wire over the inner pins of each contact half, pin 1 to pin 6 (T-0385)."""
    n = 2 * (ncols + 1)
    return n, n * BRIDGE


def lead_joint():
    """mm of the plug's long lead past the floor groove's front end, the plug hanging PLUG_FREE out: the joints on BL and BR, under
    sleeves thicker than the groove is deep, must lie outside it (T-0400). Negative: they lie in the groove."""
    foot = cover_loop_paths(1, None)[0][1][2:]             # contact zone, down to the floor, back along it, up to the plug
    return BASE_TAIL - PLUG_FREE - _path(foot[1:], 1.0)


# --- the tray switches (T-0400): Pi header to a join in the lift tower, and from there to each switch ----------------
# The switches sit in the input/output bin (column 0, top level). Both halves of each pair hang free at the tower's front inner
# corner until the top tower segment goes on, so the join is made in the open, at the lower segment's top edge.
PI_HEADER = (sum(x for x, _ in cad_value("PI_HOLES")) / 4, max(y for _, y in cad_value("PI_HOLES")), cad_value("DECK_TOP") - 70.0 + 12.0)
                                     # (50, 122.5, -35): the header's middle, on the rear holes' line, 12 over the deck [assumed]
PI_LEFT_X = 12.0                     # past the Pi's left end (x 17.5) and in front of the deck's edge (x 15) [assumed]
TRAY_CORNER = (-12.0, 8.0)           # x, y in the tower, by the first bin: 10 mm in front of the beam's tip (y 18.5) [assumed]
TRAY_JOIN_Z = 100.0                  # the lower tower segment's top edge
TRAY_FREE = 60.0                     # each half reaches this far past the join, to be joined in the fingers [assumed]
JUMPER = 140.0                       # a 150 mm socket jumper with one plug cut off (S-065)
TRAY_C = [36.0 + 72.0 * i + 19.35 + 6.4 - 5.08 for i in range(3)]  # each switch's lug C: pocket column's centre, the case's end from it
                                     # (section_check.py sw_x0), half the case, one lug pitch: 56.7, 128.7, 200.7
TRAY_LUG_Z, TRAY_HOLLOW_Z = 161.9, 175.0   # the lugs' height; the wires in the lintel's hollow, over its floor at z 170 (IO_SOLID_TO)


def tray_runs(f):
    """[(name, mm)]: one wire of each tray pair's two halves, for routing factor f."""
    cx, cy = TRAY_CORNER
    base = [PI_HEADER, (PI_LEFT_X, PI_HEADER[1], PI_HEADER[2]), (PI_LEFT_X, NOTCH_Y, PI_HEADER[2]), (PI_LEFT_X, NOTCH_Y, LANE_Z),
            (cx, NOTCH_Y, LANE_Z), (cx, cy, LANE_Z), (cx, cy, TRAY_JOIN_Z)]
    out = [("trays, Pi to tower", _path(base, f) + TRAY_FREE - JUMPER)]
    for label, x in zip("ABC", TRAY_C):
        way = [(x, 13.0, TRAY_LUG_Z), (x, 13.0, TRAY_HOLLOW_Z), (cx, 13.0, TRAY_HOLLOW_Z), (cx, cy, TRAY_HOLLOW_Z), (cx, cy, TRAY_JOIN_Z)]
        out.append((f"tray {label}, tower to switch", _path(way, f) + TRAY_FREE))
    return out


def tray_cuts():
    """{name: mm to cut}, at the worst factor plus the end allowance."""
    return {n: to_cut(mm) for n, mm in tray_runs(max(ROUTE_FACTORS))}


def main():
    print("Loops (exact, no routing factor):")
    print(f"  track loop  {TRACK_CHAIN:.0f} chain + 2 x {CLAMP:.0f} clamp = {TRACK_CHAIN + 2 * CLAMP:.0f} mm")
    m = (CARRIAGE_TOP_Z - MAST_FIXED[2]) + math.pi * MAST_R + 2 * CLAMP
    print(f"  mast loop   rise {CARRIAGE_TOP_Z:.0f} - ({MAST_FIXED[2]:.0f}) = {CARRIAGE_TOP_Z - MAST_FIXED[2]:.0f}"
          f" + pi x {MAST_R:.0f} + 2 x {CLAMP:.0f} = {m:.0f} mm")
    b = (BEAM_ROOT_Y - CUP_Y_MIN) + math.pi * BEAM_R + 2 * CLAMP
    print(f"  beam loop   span {BEAM_ROOT_Y:.0f} - {CUP_Y_MIN:.1f} = {BEAM_ROOT_Y - CUP_Y_MIN:.1f}"
          f" + pi x {BEAM_R:.1f} + 2 x {CLAMP:.0f} = {b:.0f} mm")
    print()
    table = {f: runs(f) for f in ROUTE_FACTORS}
    print(f"{'wire':18s}" + "".join(f"  x{f:<5}" for f in ROUTE_FACTORS) + "  buy/cut (worst + 100 mm, to 50 mm up)")
    for i, (name, _) in enumerate(table[ROUTE_FACTORS[0]]):
        totals = [sum(mm for _, mm in table[f][i][1]) for f in ROUTE_FACTORS]
        buy = to_cut(max(totals))
        print(f"{name:18s}" + "".join(f"  {t:6.0f}" for t in totals) + f"  {buy:6d} mm")
    print()
    print("Working at x1.3:")
    for name, segs in table[1.3]:
        print(f"  {name:16s} " + " + ".join(f"{s} {mm:.0f}" for s, mm in segs)
              + f" = {sum(mm for _, mm in segs):.0f} mm")
    print()
    print("Fixed runs (T-0089 routes), cut at the worst factor + 100 mm, to 50 mm up:")
    for i, (name, _) in enumerate(fixed_runs(1.3)):
        vals = [fixed_runs(f)[i][1] for f in ROUTE_FACTORS]
        buy = to_cut(max(vals))
        print(f"  {name:18s}" + "".join(f"  {v:6.0f}" for v in vals) + f"  {buy:6d} mm")
    print()
    print("Tray switches (T-0400), single 24 AWG wires, two of each, cut at the worst factor + 100 mm, to 50 mm up:")
    for (name, at13), cut in zip(tray_runs(1.3), tray_cuts().values()):
        print(f"  {name:28s} {at13:6.0f} at x1.3  {cut:5d} mm")
    print()
    print("Cover loop (T-0178), fixed 28 AWG single wires, cut at the worst factor + 100 mm, to 50 mm up; the base's two on the")
    print(f"plug's lead (T-0400) at their way as drawn + {BASE_SPARE:.0f} mm, to 50 mm up:")
    rows, total = cover_loop_summary(3)
    for n, mm in rows:
        print(f"  {n:44s} {mm:5d} mm")
    print(f"  three columns: {len(rows)} wires, {total} mm in all ({total / 1000:.2f} m)")
    for n in (2, 4):
        r, t = cover_loop_summary(n)
        print(f"  {n} columns: {len(r)} wires, {t / 1000:.2f} m;", end="")
    per_col = [mm for n, mm in cover_loop_summary(3)[0] if n.startswith("col0")]
    print(f"\n  one add-on column's harness: {len(per_col)} wires, {sum(per_col)} mm")
    way = dict(cover_loop_runs(1.0, 1, None))
    for n in way:
        if in_groove(n):
            print(f"  {n}: {way[n]:.0f} mm as drawn, past the lead's {BASE_TAIL:.0f}")
    print(f"  and {bridges(3)[0]} bridges of {BRIDGE:.0f} mm behind the contact halves at three columns, {bridges(3)[1]:.0f} mm in all")
    print(f"  the lead's joints lie {lead_joint():.1f} mm past the front end of the floor groove")
    print()
    print(f"The loop's channels: {WIRE_D} mm a wire side by side + {WIRE_CLEAR}, {CH_DEEP} deep:")
    for name, (n, wide, drawn) in channels().items():
        print(f"  {name:22s} {n} wires  needs {wide:.1f} mm  " + (f"drawn {drawn:.1f}" if drawn else "no width of its own in cad"))
    print("  solder joints: " + "; ".join(f"{who} {where}" for who, where in splice_places()))
    print(f"  plugs: {ncols_plugs(3)} at three columns; leads {POST_TAIL:.0f} mm on the post, {BASE_TAIL:.0f} mm on the base, of a {PLUG_CABLE:.0f} mm cable")
    problems = channel_problems(ICD.read_text()) + plug_problems()
    for p in problems:
        print("  WRONG: " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
