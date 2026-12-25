"""The lift's positioning tolerance at travel height, re-derived for the ADR-0016 retriever (T-0094).

ADR-0003 gave the lift +-2 mm "to enter a level", against 56.5 mm of headroom. Under ADR-0016 a travelling card
clears the wall tops by CARD_CLEARANCE_MM (2.0) and the beam band clears the bin above by LID_CLEARANCE_MM (1.9), so
+-2 mm touches something. This script sums what moves the lift away from its calibrated travel height, chooses a
tolerance, and checks it against both clearances, worst case and root-sum-square. It also sweeps the largest
unmeasured terms and prints the value at which each budget stops closing.

T-0198 adds the ceiling at HOME: the beam band's room over it when the lift's upward switch trips, at the three places
a trip happens (under a bin above, under a lid on the top level, and in the well under the tower's stop), with the
stop distance past the trip taken from fw's budget (`lanes/fw/home_overtravel.py`, T-0129: one set of figures for
both lanes), and the top level's travel height under a lid that carries a load (ADR-0018 Amendment 1).

T-0247 adds the tower's stack standing lower than column 0's: what the lift's lower zero does on HOME's way into the well and
to every travel height.

Nothing here is measured. Every term is [assumed] or carried from the document named beside it. Run:
    python3 lanes/mech/lift_tolerance.py         (exit 1 if a budget does not close)
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "simulation" / "twin"))
import params as P  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lanes" / "fw"))
import home_overtravel as H  # noqa: E402  (fw's stop distance and margin; stdlib only, runs nothing on import)

# --- the chosen tolerance -------------------------------------------------------------------------------------
LIFT_TOL_MM = 0.5   # +- at travel height, about the level's calibrated travel height (ICD-01 section 4, T-0094)

# --- what the drive itself contributes (these must fit inside LIFT_TOL_MM) -------------------------------------
# (name, +- mm, tag)
DRIVE = [
    ("zero across homes (TH-H4 spread 0.10 at the edge of its middle band, half of it)", 0.05,
     "[assumed] lanes/qa/thresholds.md TH-H4"),
    ("level offset measured by touch on the highest wall top (3 sd of TH-H2's 0.030)", 0.09,
     "[assumed] TH-H2; ICD-03 section 6 (d)"),
    ("T8 nut backlash, plain nut held on one flank by the carriage's weight, arrival from either side", 0.10,
     "[assumed] ADR-0016 C8 (T-0290); B-002 step 37 measures it"),
    ("step position: 8 mm lead / 200 full steps = 0.04 mm, half of it", 0.02,
     "[derived] ADR-0003 (0.04 mm per full step)"),
    ("PLA bins against the steel screw, 10 K from calibration, over the 200 mm from the switch",
     (68e-6 - 12e-6) * 200 * 10, "[assumed] textbook expansion of PLA 68e-6/K and steel 12e-6/K"),
]

# --- what the structure adds on one side only -------------------------------------------------------------------
# Ceiling side: the bin above comes nearer than nominal, measured from the level's calibrated wall top.
CEILING = [
    ("bin above: its height over the wall top below it, 0.2 % of 59.2 mm (TH-C1)", 0.002 * 59.2, "[assumed] TH-C1"),
    ("stacking seat between two bins", 0.10, "[assumed]"),
    ("upper shelf sag after calibration, empty to full, with creep", 0.15,
     "[derived from assumed PLA] lanes/mech/findings/T-0093.md via lanes/fw/findings/T-0098.md"),
]
# Card side: what a held card needs below the cup lip plane besides the lift's own error. Curl and sag of the
# held card are what CARD_CLEARANCE_MM was set for; this script gives them what is left.
CARD_CURL_NEEDED_MM = 1.0   # [assumed] a held, unsleeved card's edge below the lip plane; B-002 informs (ADR-0016)


def budget(clearance, terms, label):
    used = LIFT_TOL_MM + sum(v for _, v, _ in terms)
    left = clearance - used
    rss = math.sqrt(LIFT_TOL_MM ** 2 + sum(v ** 2 for _, v, _ in terms))
    ok = left >= 0.0
    print(f"{label}: clearance {clearance:.2f}; lift +-{LIFT_TOL_MM:.2f} + others {used - LIFT_TOL_MM:.2f} "
          f"= {used:.2f} worst case, {rss:.2f} root-sum-square; left {left:.2f} mm  {'ok' if ok else 'FAIL'}")
    return ok, left


def main() -> int:
    ok = True
    drive_wc = sum(v for _, v, _ in DRIVE)
    drive_rss = math.sqrt(sum(v ** 2 for _, v, _ in DRIVE))
    print("Lift error at travel height after level calibration (+- mm):")
    for name, v, tag in DRIVE:
        print(f"  {v:5.3f}  {name}  {tag}")
    drv_ok = drive_wc <= LIFT_TOL_MM
    ok &= drv_ok
    print(f"  drive, worst case {drive_wc:.3f}, root-sum-square {drive_rss:.3f}, against the tolerance "
          f"+-{LIFT_TOL_MM}: {'ok' if drv_ok else 'FAIL'}")
    print()
    c_ok, c_left = budget(P.LID_CLEARANCE_MM, CEILING, "ceiling (beam band to the bin above)")
    k_ok, k_left = budget(P.CARD_CLEARANCE_MM, [("held card curl and sag", CARD_CURL_NEEDED_MM, "[assumed]")],
                          "card (held card to the wall tops)")
    ok &= c_ok and k_ok
    print()
    # What breaks it: the single value at which each side stops closing, others held.
    print("What breaks it (others held):")
    print(f"  lift tolerance above +-{min(P.LID_CLEARANCE_MM - sum(v for _, v, _ in CEILING), P.CARD_CLEARANCE_MM - CARD_CURL_NEEDED_MM):.2f} mm")
    print(f"  held card curl over {P.CARD_CLEARANCE_MM - LIFT_TOL_MM:.2f} mm below the lip plane "
          f"(then CARD_CLEARANCE_MM must grow, and the level pitch with it, or the curl is taken from LID_CLEARANCE_MM)")
    print(f"  shelf sag after calibration over {0.15 + c_left:.2f} mm (B-005)")
    print(f"  backlash over {0.10 + LIFT_TOL_MM - drive_wc:.2f} mm (B-002 stage 2): the drive alone leaves the tolerance")
    print()
    print("ADR-0003's +-2 mm against the same clearances: "
          f"ceiling {P.LID_CLEARANCE_MM - 2.0 - sum(v for _, v, _ in CEILING):+.2f}, "
          f"card {P.CARD_CLEARANCE_MM - 2.0:+.2f} before any curl: does not close")
    print()
    ok &= home_report()
    print()
    ok &= tower_low_report()
    print()
    lid_report()
    return 0 if ok else 1


# ================================================================================================================
# T-0198: the ceiling at HOME
# ================================================================================================================
# HOME (machine.cfg [homing_override]) runs G28 Z twice: first WHEREVER the cart is (the lever then meets the floor of
# the bin above, or a lid on the top level), then, after Y and X, in the well, where the lever meets the stop tab under
# the tower lid (ADR-0016 Amendment 4 D4). Both trips are budgeted. At a trip the band's top is GAP_AT_TRIP under the
# ceiling the LEVER meets; what can take that room is: the set-up (how truly the lever was set 0.9 mm over the band),
# relief (anything over the band lower than what the lever meets), and how far the lift runs on past the trip (fw).
GAP_AT_TRIP = H.GAP_AT_TRIP          # 0.9 [derived: ADR-0016 Amendment 4 D4: 1.9 at travel height less the 1.0 trip]
HOME_SPEED = H.SPEEDS["first approach"]   # 10 mm/s [assumed] machine.cfg; the second approach (2 mm/s) stops shorter
MARGIN_WANTED = H.MARGIN_WANTED      # 0.1 mm kept at the worst corner [assumed] fw's figure, one for both lanes


def stop_worst(v=HOME_SPEED):
    """fw's stop distance at the worst corner of its sweep: lowest mode, most rotor run-on, a bounce."""
    return H.stop_distance(v, H.RANGES["mode_hz"][0], H.RANGES["rotor_steps"][1])["total"]


# The switch's set-up (D4, as worded by T-0198): lift under COLUMN 0's top-level lid with the band's top 1.9 mm under it
# (a 1.9 mm feeler stack, 1.0 + 0.9, just drags between them), a 1.0 mm feeler on the lever's tip, the switch raised in
# its slots FROM THE OPEN SIDE until it trips (T-0129: from the tripped side it sits up to MD = 0.5 mm high), tightened.
# Only errors that leave the lever HIGHER than 0.9 over the band count (the trip then comes with less room).
SET_UP = [
    ("band's top 1.9 under the lid at set-up, judged by a feeler stack that just drags", 0.05, "[assumed]"),
    ("the 1.0 mm feeler's own error", 0.02, "[assumed] a stock feeler blade"),
    ("slot screws shifting the switch as they are tightened", 0.10, "[assumed]"),
    ("lever root and stop, 10 K from set-up, about 15 mm of PLA", 68e-6 * 10 * 15, "[assumed] PLA 68e-6/K"),
]
FW_SET_ERROR = H.RANGES["set_error"][1]     # 0.2: the value fw assumed for mech (T-0129); SET_UP must stay inside it

# Relief at the first trip, under a bin above (every level but the top). The lever's tip A meets the bin's floor at y 179.85 (LEVER_Y,
# T-0228), beside the rear pocket's rear wall; the band runs under the whole floor (y 18.5 to 194). The corridor
# (y 194 to 241) is open upward between levels (ICD-01 section 5), so the reach drive there has no ceiling.
BAND_Y = (18.5, 194.0)               # [derived] ICD-01 / retriever_envelope BEAM_TIP_Y to the pockets' end
RELIEF_BIN = [
    ("bin above: its floor's underside not flat over the band against the lever's line", 0.10, "[assumed] printed face"),
    ("bin above tilted front to back: a seat 0.1 mm off over its 247 mm, across the band's 175.5 mm",
     0.10 * (BAND_Y[1] - BAND_Y[0]) / 247.0, "[derived from assumed 0.1 mm seat]"),
    ("bin above's floor full against empty, mid-pocket against the lever's line beside the rear wall", 0.15,
     "[assumed] taken equal to the shelf-sag term above (T-0093)"),
    ("beam rolled: the band's far edge against the switch, 2 mm off its left edge (40 mm)", 0.05, "[assumed]"),
]

# Lids (ADR-0018 Amendment 1; ADR-0027: one per column between joint frames, 195.6 mm wide, 205.8 in the starter's first column, the rail held at every seam so it leaves the sum).
# A lid is a one-way plate strip between the top bin's front and the top rail, PLA at half stiffness for creep, as
# cad/parts/bin_shell.py lid_sag() computes it (repeated here because that module needs build123d).
LID_SPAN = 222.5                     # mm between the support lines, y 6.5 to 229 [derived: bin_shell.lid_sag()]
LID_Y0 = 229.0 - LID_SPAN            # 6.5: the front support line; the rear one is the rail's centre, y 229
LID_W = 195.6                        # mm, an add-on column's lid as drawn (bin_shell.COVER_X, T-0251) [derived: cad; cover_check.py holds the
                                     # two equal]. The narrower of the two, so the one every limit below is for (T-0287; was 196)
LID_W_FIRST = 205.8                  # mm, the lid of the starter's first column, from the tower to the first frame [derived: cad, the same]
LID_T_DRAWN = 5.0                    # mm [measured in CAD: bin_shell.LID_T, finding T-0124]; T-0188 picks the thickness
E_LONG = 1500.0                      # MPa, PLA at half its short-term 3,000 for creep [assumed] bin_shell E_PLA / 2
PLA_DENSITY = 1.24                   # g/cm3 [assumed] bin_shell PLA_G_CM3
LEDGE_TOL = 0.2                      # mm a rail seat may print low [assumed] bin_shell LEDGE_TOL (B-003)
TOP_LOAD_KG = 0.45                   # "anywhere on top, left for months" [derived from assumed: ADR-0018 Amendment 2, cover_check.py LOAD_LIMIT_KG];
                                     # was 2.0, Amendment 1's, which counted neither the lift's error nor home (T-0247)
LEVER_Y = 179.85                     # mm, the lever's tip A, where it meets a lid (hinge at y 193.8, A 13.95 in front of it) [derived:
                                     # section_check.py ZH_A_Y, T-0228]; was 181, the case's front (T-0255)
DRIVE_Y = 196.0                      # front of the reach drive's box under the corridor (retriever_envelope DRIVE)


def lid_sag(t, w=LID_W):
    """(mm at mid-span per kg standing there, mm at mid-span under its own weight) for a t mm lid."""
    i = w * t ** 3 / 12.0
    per_kg = 9.81 * LID_SPAN ** 3 / (48 * E_LONG * i)
    own = w * t / 1000 * PLA_DENSITY / 1000 * 9.81            # N per mm of span
    return per_kg, 5 * own * LID_SPAN ** 4 / (384 * E_LONG * i)


def _xi(y):
    """Distance of y from the nearer support, as a fraction of the span."""
    a = (y - LID_Y0) / LID_SPAN
    return min(a, 1 - a)


def point_ratio(y):
    """Sag at y over sag at mid-span, for a load standing at mid-span."""
    x = _xi(y)
    return x * (3 - 4 * x * x)


def even_ratio(y):
    """Sag at y over sag at mid-span, for the lid's own weight."""
    x = _xi(y)
    return 16 / 5 * (x - 2 * x ** 3 + x ** 4)


# Mid-span (y 117.75) lies inside the band's y range, so the band always passes under the lowest point of a lid.
assert BAND_Y[0] < LID_Y0 + LID_SPAN / 2 < BAND_Y[1]


def relief_lid(t, kg):
    """Relief at the first trip under a lid on the top level: the lever meets the lid at y LEVER_Y (179.85), where a load at
    the middle sags it only point_ratio(LEVER_Y) of what it does over the band's lowest point."""
    per_kg, own = lid_sag(t)
    return [
        ("lid not flat over the band against the lever's line", 0.10, "[assumed] printed face"),
        ("lid tilted front to back: its front seat 0.1 mm off over the band", 0.10 * (BAND_Y[1] - BAND_Y[0]) / LID_SPAN,
         "[derived from assumed 0.1 mm seat]"),
        ("beam rolled", 0.05, "[assumed]"),
        (f"lid's own weight, mid-span against y {LEVER_Y:.0f}", (1 - even_ratio(LEVER_Y)) * own, "[derived from assumed]"),
        (f"{kg:g} kg on the lid's middle, mid-span against y {LEVER_Y:.0f}", (1 - point_ratio(LEVER_Y)) * kg * per_kg,
         "[derived from assumed]"),
    ]


# In the well the lever meets the stop tab (D4: x -61.7 to -54.9, y 178.8 to 195 since T-0228, under the tower lid). The beam band is
# then under the tower lid, but the reach drive (x 5 to 56 from the mast, y 196 to 217 at band height:
# cad/parts/retriever_envelope.py DRIVE) reaches x_bin -32 to +19: under COLUMN 0's lid. The tower and column 0 are two
# stacks of printed pieces (tower base, segment, top segment; base, bin, bin), nothing ties their tops together, so the
# tab may stand higher than column 0's lid by their difference:
STACK = [("a printed piece's height", 0.10, 3), ("a seat between two pieces", 0.10, 2)]   # per stack [assumed], B-003
STACK_SHELF = 0.10                   # step between the tower base's and column 0's base's feet [assumed] (T-0187 joint)
STACK_WC = 2 * sum(v * n for _, v, n in STACK) + STACK_SHELF                       # both stacks the wrong way: 1.1
STACK_RSS = math.sqrt(2 * sum(v * v * n for _, v, n in STACK) + STACK_SHELF ** 2)  # 0.33
# Decision (T-0198): the tab hangs on SLOTS that only let it come DOWN from the ceiling plane (z 200 to 198.5) and is
# set at assembly against column 0: with the lift held at the switch's set-up height under column 0's lid, the cart is
# moved into the well, the same 1.0 mm feeler laid on the lever's tip, and the tab lowered from its top onto it until
# the switch trips (from the open side again). The tab then stands where column 0's lid stood over the lever, wherever
# the two stacks ended up; a tower that stands LOW leaves the tab at its top, lower than column 0's lid. That costs no
# room at the trip; what it does cost (the way into the well, the travel heights) is budgeted in tower_low_report() (T-0247).
TAB_SET = [
    ("tab's slot screws shifting it as they are tightened", 0.10, "[assumed]"),
    ("the 1.0 mm feeler's own error, a second time", 0.02, "[assumed] a stock feeler blade"),
    ("tab lowered until the input changes: the operator stops within", 0.02, "[assumed] lowered by hand, read on the input"),
]


def well_tower_lid():
    """Relief under the tower lid in the well. The tab never stands above the lid's underside by more than its print."""
    return [
        ("tab's top position above the tower lid's underside (the slots' top end prints high)", 0.10, "[assumed]"),
        ("tower lid not flat over the band", 0.10, "[assumed] printed face"),
        ("beam rolled", 0.05, "[assumed]"),
    ]


def well_column0(t, kg):
    """Relief under column 0's lid at the reach drive, in the well, with the tab set against column 0."""
    per_kg, _ = lid_sag(t)
    return TAB_SET + [
        ("column 0's lid not flat at the reach drive against the lever's line at set-up", 0.10, "[assumed] printed face"),
        (f"{kg:g} kg on column 0's lid, at the drive's front (y {DRIVE_Y:.0f}); the tab does not sag",
         point_ratio(DRIVE_Y) * kg * per_kg, "[derived from assumed]"),
    ]


def home_margin(relief_terms, set_up=SET_UP):
    return GAP_AT_TRIP - sum(v for _, v, _ in set_up) - sum(v for _, v, _ in relief_terms) - stop_worst()


def _home_line(label, relief_terms, set_up=SET_UP):
    m = home_margin(relief_terms, set_up)
    ok = m >= MARGIN_WANTED
    print(f"  {label}: {GAP_AT_TRIP:.2f} - set-up {sum(v for _, v, _ in set_up):.3f} - relief "
          f"{sum(v for _, v, _ in relief_terms):.3f} - stop {stop_worst():.3f} = {m:+.3f} mm "
          f"(wanted >= {MARGIN_WANTED})  {'ok' if ok else 'FAIL'}")
    return ok, m


def home_report():
    """The ceiling at home, every term printed with its tag. Returns True if every budget keeps MARGIN_WANTED."""
    print("CEILING AT HOME (the lift's upward switch trips with the band's top 0.9 mm under what the lever meets)")
    s = sum(v for _, v, _ in SET_UP)
    print(f"Set-up of the switch, terms that leave the lever high (sum {s:.3f}; fw assumed 0 to {FW_SET_ERROR}):")
    for name, v, tag in SET_UP:
        print(f"  {v:5.3f}  {name}  {tag}")
    d = H.stop_distance(HOME_SPEED, H.RANGES["mode_hz"][0], H.RANGES["rotor_steps"][1])
    print(f"Stop past the trip at {HOME_SPEED:g} mm/s, fw's worst corner: detect {d['detect']:.3f} + rotor {d['rotor']:.3f}"
          f" + elastic {d['elastic']:.3f} = {d['total']:.3f}  [derived from assumed: lanes/fw/home_overtravel.py, T-0129]")
    print("The lift drive's own terms at travel height do not enter here:")
    print("  zero across homes, the level offset's touch and the 10 K screw expansion move travel heights from the zero;")
    print("  the trip itself is where the lever meets the ceiling, wherever the screw is. Step position is fw's detect term.")
    a_max = HOME_SPEED * 2 * math.pi * H.RANGES["mode_hz"][1]       # mm/s2, the stiffest mode's peak deceleration
    nut_ok = a_max < 9810.0
    print(f"  nut backlash: stopped dead, the carriage decelerates at most v * omega = {a_max / 9810:.2f} g "
          f"(150 Hz, fw's stiffest mode) < 1 g, so it stays on the nut's lower flank and does not rise into the "
          f"backlash: {'ok' if nut_ok else 'FAIL'} (breaks above {9810 / (2 * math.pi * HOME_SPEED):.0f} Hz at "
          f"{HOME_SPEED:g} mm/s)")
    ok = nut_ok and s <= FW_SET_ERROR
    print()
    rel_bin = sum(v for _, v, _ in RELIEF_BIN)
    print(f"1. First trip under a bin above (relief {rel_bin:.3f}; fw's home_overtravel.py sweeps from 0 to this same sum):")
    for name, v, tag in RELIEF_BIN:
        print(f"  {v:5.3f}  {name}  {tag}")
    o, m_bin = _home_line("margin", RELIEF_BIN)
    ok &= o
    print(f"  breaks: relief over {rel_bin + m_bin:.2f} mm; set-up over {s + m_bin:.2f} mm")
    print()
    print(f"2. First trip under a lid on the top level, {LID_T_DRAWN:g} mm lid as drawn (load: see the lid table below):")
    for name, v, tag in relief_lid(LID_T_DRAWN, 0.0):
        print(f"  {v:5.3f}  {name}  {tag}")
    o, _ = _home_line("margin, nothing on top", relief_lid(LID_T_DRAWN, 0.0))
    ok &= o
    print()
    print("3. Second trip, in the well, the lever on the stop tab:")
    print(f"  under the tower lid (beam band):")
    for name, v, tag in well_tower_lid():
        print(f"  {v:5.3f}  {name}  {tag}")
    o, _ = _home_line("margin", well_tower_lid())
    ok &= o
    print(f"  under column 0's lid (the reach drive, x_bin up to +19), tower and column 0 stacks differ by up to "
          f"{STACK_WC:.2f} worst case, {STACK_RSS:.2f} root-sum-square [derived from assumed]:")
    fixed = [("tab fixed in the ceiling plane (ADR-0016 D4 as it was): the stacks' difference", STACK_WC, "[derived from assumed]"),
             ("column 0's lid not flat at the reach drive", 0.10, "[assumed]")]
    m_fixed = home_margin(fixed)
    print(f"    tab fixed: {m_fixed:+.3f} mm worst case (FAIL); closes only while the tower stands no more than "
          f"{STACK_WC + m_fixed - MARGIN_WANTED:.2f} mm higher than column 0 (root-sum-square {STACK_RSS:.2f})")
    for name, v, tag in well_column0(LID_T_DRAWN, 0.0):
        print(f"  {v:5.3f}  {name}  {tag}")
    o, _ = _home_line("tab slotted and set against column 0 (DECIDED, T-0198), nothing on top", well_column0(LID_T_DRAWN, 0.0))
    ok &= o
    return ok


# ================================================================================================================
# T-0247: the tower's stack standing LOWER than column 0's
# ================================================================================================================
# The tab is then at the top of its slots, in the tower's own ceiling plane, and the lift's zero (the trip on the tab) is
# lower than column 0's lid would give by the stacks' difference. Three things follow, none of them at the trip itself:
#   the way in     HOME trips under column 0's lid, steps down 1.0 mm and drives into the well: the lever goes from that lid to
#                  the tower's lid and the tab, which stand lower. It must find a lead-in there and stay inside its overtravel.
#   travel height  every level's travel height hangs from the zero, so every level needs a POSITIVE offset to clear its wall
#                  tops as drawn; SET_LEVEL_OFFSET takes at most dz_max, and the calibration clips to it without a word
#                  (software/service/calibration.py). What is over it comes off the room under a carried card.
#   PARK           at dz_max the lift stands 0.1 mm under the trip in the well.
# Heights are taken with the wall on a flat shelf: a shelf that is not flat moves whole bases and is not in STACK_SHELF.
ZH_LEAD_TOWER = 2.5                  # mm [assumed design value, T-0247] the 45 degree lead-in on the two edges that meet at the tower's
                                     # seam over the Z home line: the first column's lid at x_bin 0 and the tower lid. Drawn so by T-0460
ZH_LEAD_ELSEWHERE = 1.0              # mm [derived: section_check.py ZH_LEAD] every other edge; it was drawn at this seam too until T-0460
FULL_STEP = H.FULL_STEP_MM            # 0.04 mm [derived: machine.cfg]
LEVER_W = 3.0                        # mm the lever along x [verified: https://www.farnell.com/datasheets/659393.pdf, 2026-12-10, via section_check.py SW_LEVER_W]
SEAM_GAP = 0.3                       # mm between the two lids: drawn touching, a base gap at most TH-J2c's mark [assumed] B-006
LID_LOCAL = [("a lid's seat", 0.10, "[assumed]"), ("a lid not flat at the lever's line", 0.10, "[assumed] printed face")]
HEAD_Z = 0.002 * 40.0                # mm the cup's lip under the beam, 0.2 % of 40.0 (TH-C1) [assumed]


def seam_steps():
    """The most the ceiling can step at the tower's seam: {direction: terms}. Worst case, STACK_WC as T-0198 has it. It is an
    upper bound: the rear edge of column 0's lid lies on the rail, whose tower end is on the tower, so part of a low tower
    is shared by that lid."""
    per_kg, own = lid_sag(LID_T_DRAWN)
    both = [(f"{n}, column 0's", v, t) for n, v, t in LID_LOCAL] + [(f"{n}, the tower's", v, t) for n, v, t in LID_LOCAL]
    return {
        "into the well, tower low": [("the stacks' difference", STACK_WC, "[derived from assumed] STACK, B-003")] + both,
        "out of the well, tower high": [("the stacks' difference", STACK_WC, "[derived from assumed] STACK, B-003")] + both + [
            ("column 0's lid: its rail seat printed low, half of it", LEDGE_TOL / 2, "[assumed] LEDGE_TOL"),
            (f"column 0's lid tilted front to back, at y {LEVER_Y:.0f}", 0.10 * (LEVER_Y - LID_Y0) / LID_SPAN, "[derived from assumed]"),
            (f"column 0's lid, its own weight at y {LEVER_Y:.0f}", even_ratio(LEVER_Y) * own, "[derived from assumed]"),
            (f"{TOP_LOAD_KG:g} kg on its middle, at y {LEVER_Y:.0f}", point_ratio(LEVER_Y) * TOP_LOAD_KG * per_kg, "[derived from assumed]"),
        ],
    }


# What the top level's offset has to make up when everything stands the wrong way.
NEED_DZ = [
    ("the tower's stack lower than column 0's", STACK_WC, "[derived from assumed] STACK, B-003"),
    ("the tab at its slots' top, printed low", 0.10, "[assumed]"),
    ("the switch set to trip early (the set-up's terms, the other way)", sum(v for _, v, _ in SET_UP), "[assumed] SET_UP"),
    ("the cup's lip under the beam, the head printed tall", HEAD_Z, "[assumed] TH-C1"),
]


def tower_low_report():
    """Every row must hold with the tower STACK_WC lower than column 0. Returns True if all do."""
    ok = True

    def row(label, value, limit, good, note=""):
        nonlocal ok
        ok &= good
        print(f"  {label}: {value:.3f} against {limit:.3f}  {'ok' if good else 'FAIL'}{'; ' + note if note else ''}")

    print(f"TOWER LOW (T-0247): the tower's stack up to {STACK_WC:.2f} mm lower than column 0's worst case, {STACK_RSS:.2f} "
          "root-sum-square [derived from assumed]; the tab at the top of its slots")
    print("  the trip itself: the lever meets the tab and the band is under the tower lid, as in 3. above; column 0's lid is further away: nothing is lost")
    steps = {}
    for way, terms in seam_steps().items():
        steps[way] = sum(v for _, v, _ in terms)
        print(f"  the ceiling's step, {way}: {steps[way]:.3f} worst case, "
              f"{math.sqrt(STACK_RSS ** 2 + sum(v * v for _, v, _ in terms[1:])):.2f} root-sum-square")
        for name, v, tag in terms:
            print(f"    {v:5.3f}  {name}  {tag}")
    most = max(steps.values())
    print(f"  the {ZH_LEAD_ELSEWHERE:g} mm every other edge has would NOT take them: past it the lever's side meets a face. "
          f"So {ZH_LEAD_TOWER:g} mm on both edges at this seam, drawn by T-0460")
    row("lead-in at the tower's seam: the largest step (mm)", most, ZH_LEAD_TOWER, most <= ZH_LEAD_TOWER)
    # Corrected by T-0460: T-0247 asked ONE lead-in and the gap to be no wider than the lever. Two meet here, so between level lids the
    # lever does rise, and slides out on either slope as long as that rise and the step stay on the 45 degrees.
    rise = max(0.0, (2 * ZH_LEAD_TOWER + SEAM_GAP - LEVER_W) / 2)
    row("the lever's rise between the two lead-ins, lids level (mm), inside the lead-in", rise, ZH_LEAD_TOWER, rise <= ZH_LEAD_TOWER,
        "riding it costs nothing; a HOME that starts with the lever right there trips that much late (finding T-0460)")
    low = steps["into the well, tower low"]
    past = low - 1.0 + FULL_STEP / 2
    row("HOME's way in, 1.0 mm under the first trip: the lever pressed past its trip (mm), against its overtravel", past, H.OT_MIN, past <= H.OT_MIN,
        "the second G28 Z then starts pressed, backs off 2 mm and homes on its second approach (section_check.py, T-0255)")
    row("  and released by that retract: mm below the trip, against MD", 2.0 - past, H.MD_MAX, 2.0 - past >= H.MD_MAX)
    room = GAP_AT_TRIP - sum(v for _, v, _ in SET_UP) + 1.0 - low - 0.05
    row("HOME's way in: the band under the tower lid (mm), beam rolled 0.05", room, 0.0, room >= 0.0)

    need = sum(v for _, v, _ in NEED_DZ)
    rss = math.sqrt(STACK_RSS ** 2 + NEED_DZ[1][1] ** 2 + sum(v * v for _, v, _ in SET_UP) + HEAD_Z ** 2)
    dz_max = P.LEVEL_DZ_MAX_MM
    short = max(0.0, need - dz_max)
    drive = sum(v for _, v, _ in DRIVE)
    print(f"  the offset the top level needs: {need:.3f} worst case, {rss:.2f} root-sum-square; dz_max {dz_max:g} (machine.cfg _CC) leaves {short:.3f} unmade")
    for name, v, tag in NEED_DZ:
        print(f"    {v:5.3f}  {name}  {tag}")
    left = P.CARD_CLEARANCE_MM - CARD_CURL_NEEDED_MM - drive - short
    row("a carried card over the wall tops, less its curl, the drive's own terms and what dz_max leaves (mm)", left, 0.0, left >= 0.0,
        f"with the whole +-{LIFT_TOL_MM:g} in place of the drive's {drive:.3f} it is {left + drive - LIFT_TOL_MM:+.3f}")
    print(f"    breaks: the tower more than {STACK_WC + left:.2f} mm lower; or a held card hanging more than {CARD_CURL_NEEDED_MM + left:.2f} mm "
          "below the lip in that worst case")
    first = P.CARD_CLEARANCE_MM + P.CARD_THICKNESS_MM - drive - need
    row("before the first calibration (offset 0, no card): the cup's lip over the wall tops (mm)", first, 0.0, first >= 0.0)
    park = GAP_AT_TRIP - sum(v for _, v, _ in SET_UP) - sum(v for _, v, _ in well_tower_lid()) + (1.0 - dz_max) - LIFT_TOL_MM
    row("PARK at dz_max: the band under the tower lid (mm)", park, 0.0, park >= 0.0, f"so dz_max may grow by {park:.2f} at most: it is not the way out")
    pressed = LIFT_TOL_MM - (1.0 - dz_max)
    row("PARK at dz_max: the lever pressed past its trip (mm), against its overtravel", pressed, H.OT_MIN, pressed <= H.OT_MIN)
    return ok


def lid_limit_kg(t, margin_home=MARGIN_WANTED, w=LID_W):
    """Largest load on a lid's middle that keeps (a) the top level's travel budget >= 0 and (b) both home trips that
    meet a lid >= margin_home. Returns (travel kg, home-under-lid kg, home-in-well kg). `w` is the lid's width: the sag under
    its own weight does not depend on it (nor does the home margin with nothing on top), the sag per kg does."""
    per_kg, own = lid_sag(t, w)
    # (a) travel height on the top level: the lid is the ceiling. The top bin's height (TH-C1) and the lid's seat on it
    # stand in for the bin above's; the lid's own sag, half its rail seat printing low and the load take the shelf's place.
    fixed = LIFT_TOL_MM + CEILING[0][1] + CEILING[1][1] + LEDGE_TOL / 2 + own
    kg_travel = (P.LID_CLEARANCE_MM - fixed) / per_kg
    kg_home = (home_margin(relief_lid(t, 0.0)) - margin_home) / ((1 - point_ratio(LEVER_Y)) * per_kg)
    kg_well = (home_margin(well_column0(t, 0.0)) - margin_home) / (point_ratio(DRIVE_Y) * per_kg)
    return kg_travel, kg_home, kg_well


def lid_report():
    """What a lid may carry on top under this budget, by thickness: a requirement on cad (T-0188), not a check of it."""
    print(f"LIDS: largest load on a {LID_W:g} mm lid's middle that the lift's budget allows (kg); "
          f"ADR-0018 quotes {TOP_LOAD_KG:g} kg")
    print(f"  {'lid':>5} {'travel':>7} {'home, lid':>10} {'home, well':>11} {'allowed':>8}   (ADR-0018's own figure, room 1.9 "
          f"with no lift error)")
    first = None
    for t in (5.0, 6.0, 7.0, 8.0):
        a, b, c = lid_limit_kg(t)
        lim = min(a, b, c)
        per_kg, own = lid_sag(t)
        adr = (P.LID_CLEARANCE_MM - LEDGE_TOL / 2 - own) / per_kg
        mark = "  <- drawn" if t == LID_T_DRAWN else ""
        print(f"  {t:4.0f}mm {a:7.2f} {b:10.2f} {c:11.2f} {lim:8.2f}   ({adr:.2f}){mark}")
        if first is None and lim >= TOP_LOAD_KG:
            first = t
    first_lid = min(lid_limit_kg(LID_T_DRAWN, w=LID_W_FIRST))
    print(f"  the starter's first column's lid is {LID_W_FIRST:g} mm: {first_lid:.2f} kg at {LID_T_DRAWN:g} mm; the narrower lid governs")
    print(f"  {TOP_LOAD_KG:g} kg on top needs a lid of {first:g} mm or more (one-way plate); the {LID_T_DRAWN:g} mm lid as drawn "
          f"allows {min(lid_limit_kg(LID_T_DRAWN)):.2f} kg. A requirement on cad (T-0188 picks the thickness): ICD-01 section 5")
    return first


if __name__ == "__main__":
    sys.exit(main())
