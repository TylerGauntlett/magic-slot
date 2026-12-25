"""Arithmetic behind ADR-0018 and its Amendment 1 (covers held by magnets, access for jams and loose cards).

Run: python3 lanes/mech/cover_check.py        (needs build123d: it reads the drawn shell, as CI's `cad` job does)
Fails (assert) if a figure quoted in ADR-0018 stops holding. Nothing here is measured.
Tags: [v] verified by lookup (source in ADR-0018), [a] assumed, [d] derived, [cad] read from cad/parts/bin_shell.py.

T-0126: the rail span, the sizes of a back cover, the ceiling room, the rows and the reach slot are no longer typed
here; they come from the drawn shell, so the figures move when `cad` moves a seat.
T-0153: the covers' weights, the pair gap, the pull and the load figure come from the drawn covers too
(`bin_shell.build_lid()`, `lid_load_kg()`, `lanes/cad/magnet_pull.py`); this script states ONE load figure: 0.45 kg since T-0188 (the lift's budget, ICD-01 section 5).
"""
import importlib.util
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cad" / "parts"))
import bin_shell as B  # noqa: E402

P = B.P

G = 9.81

# --- pieces: read from the drawn covers (T-0153; they were typed here from T-0067's 3 mm plates) ---
PLA_G_CM3 = B.PLA_G_CM3                                   # 1.24 [a] cad's constant


def grams(solid):
    return solid.volume / 1000.0 * PLA_G_CM3


# T-0251: lids and back covers lie between joint frames (ADR-0027): an add-on column's are 195.6 mm wide, the starter's
# first column's 205.8 (from the tower to the first frame). The heavier, the first column's, is the one every figure
# below uses: it needs the most to lift and tips the most.
lid_add_g, back_add_g = grams(B.build_lid()), grams(B.build_back())                  # [cad] 300 g and 145 g (T-0251)
lid_g, back_g = grams(B.build_lid(first=True)), grams(B.build_back(first=True))      # [cad] 316 g and 152 g (T-0251)
tower_lid_g, cap_lid_g = grams(B.build_lid(B.TOWER, end=True)), grams(B.build_lid(B.CAP, end=True, framed=True))
lid_n, back_n = lid_g / 1000 * G, back_g / 1000 * G
_bk = B.build_back(first=True).bounding_box()
BACK_W, BACK_H = _bk.size.X, _bk.size.Z                    # 205.6 x 199: one cover per column, base top to under the lid [cad]
print(f"as drawn: lid plate {B.LID_T:.0f} mm, {lid_g:.0f} g ({lid_add_g:.0f} g an add-on's) = {lid_n:.2f} N; back cover "
      f"{back_g:.0f} g ({back_add_g:.0f} g) = {back_n:.2f} N; tower lid {tower_lid_g:.0f} g, cap lid {cap_lid_g:.0f} g; "
      f"machine {B.OUTSIDE[2]:.0f} mm tall")
assert max(BACK_W, BACK_H) <= 250
assert lid_add_g < lid_g and back_add_g < back_g
assert B.LID_T == 5.0 and 310 <= lid_g <= 320, "the lid ADR-0018's Amendment 2 quotes (5 mm, 316 g since T-0251) has changed"
assert B.OUTSIDE[2] == 275.0, "ADR-0018's amendment says the machine is 275 mm tall"

# --- magnets: gaps as drawn, pull from cad's model. The pull is [a] until a magnet-pair coupon is pulled on a scale ---
PULL_STEEL_N = 2.28 * 4.448   # [v] Apex M6X3MMDI, 6 x 3 mm N48: calculated by the seller, to thick steel, zero gap
_spec = importlib.util.spec_from_file_location("magnet_pull", Path(__file__).resolve().parents[1] / "cad" / "magnet_pull.py")
MP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(MP)
_scale = MP.SELLER_PULL_N / MP._puller(*MP.GRID_NEAR)(MP.NEAR_MM)      # the model calibrated to the seller's figure at contact
GAP_RAIL = MP.GAPS_DRAWN["lid plate to its rail keeper"]               # 2.1 mm: behind the rail slot's 1.8 mm lips [cad, T-0124]
GAP_END = MP.GAPS_DRAWN["tower or cap lid to its boss"]                # 1.0 mm
assert abs(GAP_RAIL - (B.KEEPER_CLEAR + B.RAIL_LIP + 2 * (B.SEAT_T - B.MAG_T))) < 1e-9, "the pair gap no longer follows cad's constants"
pair_n, pair_end_n = MP.pair_pull(GAP_RAIL) * _scale, MP.pair_pull(GAP_END) * _scale
PAIRS = {"back cover": (P.BLOCKS_WIDE, 2), "lid plate": (P.BLOCKS_WIDE, 2), "tower lid": (1, 2), "cap lid": (1, 2)}
pairs = sum(n * k for n, k in PAIRS.values())
print(f"pull to steel {PULL_STEEL_N:.1f} N [v]; a pair {GAP_RAIL} mm apart {pair_n:.2f} N, {GAP_END} mm apart {pair_end_n:.2f} N "
      f"[assumed: cad's model, lanes/cad/magnet_pull.py; ADR-0018 first took 2.5 N at 1.0 mm]; {pairs} pairs = {2 * pairs} magnets")
assert 2 * pairs <= 50, "more than one 50-pack"
assert 2 * pairs == len(B.cover_magnets()), "the drawn magnets are not two pairs a cover"

# A back cover stands in a groove; the magnets only stop its top tipping out.
TILT_DEG = 15.0               # [a] machine tipped while it is turned round
MARGIN = 4.0                  # [a] ADR-0018's own: count on a quarter of the modelled pull (skin, tolerance, glue)
tip_n = back_n * math.sin(math.radians(TILT_DEG)) * 0.5   # weight at mid height, held at the top
print(f"back cover: {tip_n:.2f} N needed at the top at {TILT_DEG:.0f} deg; a quarter of two pairs is {2 * pair_n / MARGIN:.2f} N "
      f"(x{2 * pair_n / MARGIN / tip_n:.0f}); fails below {tip_n / 2:.2f} N per pair")
assert 2 * pair_n / MARGIN > 5 * tip_n
MAX_LIFT_N = MP.MAX_LIFT_N    # 15 N [a]: a cover comes off with one hand
lift = {"lid plate": lid_n + 2 * pair_n, "tower lid": tower_lid_g / 1000 * G + 2 * pair_end_n,
        "cap lid": cap_lid_g / 1000 * G + 2 * pair_end_n, "back cover (pulled back at its head)": 2 * pair_n}
print("to take off: " + "; ".join(f"{k} {v:.1f} N" for k, v in lift.items()) + f" (limit {MAX_LIFT_N:.0f} N); the lid reads {lift['lid plate'] / G * 1000:.0f} g on a scale")
assert all(v < MAX_LIFT_N for v in lift.values()), "a cover should come off with one hand"
assert abs(lift["lid plate"] - 8.6) < 0.15, "ADR-0018's Amendment 2 quotes 8.6 N for the lid plate (8.8 before T-0251)"

# --- what may be put on top: ONE figure (T-0153; T-0188 for the lift's budget), from cad's lid_load_kg() ---
# The room over the beam band (1.9 mm) is not all the lid's to sag into: the lift sits +-0.5 mm about its travel height
# and both of HOME's trips meet a lid (ICD-01 section 5, T-0198). lanes/mech/lift_tolerance.py holds that budget for
# the narrower drawn lid (195.6 mm) on a rail held at every seam; lid_load_kg() takes the smallest of its three limits ("lift_kg").
# The rear-edge limit (the rail sagging between its supports until a lid lands on the back covers' heads) is on the drawn
# spans since T-0252: the rail is held at the tower socket and at every joint frame's rib, so an add-on column's lid lies
# on a 216 mm span and the starter's first on 307 mm (tower socket's centre to the frame at x 216); the longer governs.
# Both are far above the lift's limit (was 772 mm, socket to socket, before the frames held the rail).
LT = B._lift_tolerance()
L = B.lid_load_kg()
LID_WIDTHS = tuple(round(B.build_lid(first=f).bounding_box().size.X, 3) for f in (False, True))      # 195.6 and 205.8 [cad]
print(f"lids as drawn: {LID_WIDTHS[0]:g} mm wide, {LID_WIDTHS[1]:g} in the starter's first column; the lift's budget takes {LT.LID_W:g} and {LT.LID_W_FIRST:g}")
assert LID_WIDTHS == (LT.LID_W, LT.LID_W_FIRST), "lift_tolerance.py budgets lids of another width than the drawn ones (T-0287)"
LOAD_LIMIT_KG = 0.45          # THE figure ADR-0018 quotes: anywhere on top, long term. Rounded down from the lift's limit
                              # (0.53 kg at a lid's middle, T-0255; review's sweep, made when that was 0.51, of where the load stands gave 0.49 anywhere)
CEILING_ROOM = P.LID_CLEARANCE_MM   # 1.9 mm between beam band and ceiling at travel height [cad: the twin's value]
FOLLOWER_DOWN = 1.9                 # mm the rail may come down on the mast's follower [d] section_check.py part 11
print(f"load on top, as drawn ({B.LID_T:g} mm lid): the lift's budget {L['lift_kg']:.2f} kg at a lid's middle "
      f"(travel, home under a lid, home in the well: {', '.join(f'{v:.2f}' for v in LT.lid_limit_kg(B.LID_T))}); "
      f"rear edge {L['rear_edge_kg']:.2f} kg (rail span {L['span_mm']:.0f} mm); "
      f"the plate alone with all 1.9 mm, as Amendment 1 counted: {L['centre_kg']:.2f} kg")
print(f"rail spans as drawn (T-0252): {', '.join(f'{v:.0f}' for v in L['spans_mm'])} mm; rear edge on an add-on's "
      f"{L['addon_span_mm']:.0f} mm span {L['rear_edge_addon_kg']:.1f} kg, on the starter's {L['span_mm']:.0f} mm "
      f"{L['rear_edge_kg']:.1f} kg [derived from assumed: E 69,000 MPa, I 6,531 mm4, simply supported]")
print(f"THE FIGURE: {LOAD_LIMIT_KG:g} kg anywhere on top; margin x{L['kg'] / LOAD_LIMIT_KG:.2f} on the lift's budget, "
      f"x{L['rear_edge_kg'] / LOAD_LIMIT_KG:.1f} on the rear edge")
assert L["addon_span_mm"] == 216.0 and max(L["spans_mm"]) == L["span_mm"] < 772.0, "the rail is no longer held at every joint frame (T-0252)"
assert L["rear_edge_addon_kg"] > L["rear_edge_kg"] > 10 * LOAD_LIMIT_KG, "the rear edge now limits what may stand on a lid"
assert L["kg"] >= LOAD_LIMIT_KG and L["kg"] == L["lift_kg"], "the lid no longer carries the figure ADR-0018 quotes, or the limit moved to the rear edge"
assert L["kg"] - LOAD_LIMIT_KG < 0.15, "the quoted figure is far under what the lift allows: raise it"   # 0.08 today; 0.45 >= 0.85 x 0.53 held by 0.002 (T-0247)
# what would break the figure: the long-term modulus at which the lift's budget no longer carries it
e_long = LT.E_LONG
lo, hi = 100.0, e_long
for _ in range(40):
    mid = (lo + hi) / 2
    LT.E_LONG = mid
    if min(LT.lid_limit_kg(B.LID_T)) >= LOAD_LIMIT_KG:
        hi = mid
    else:
        lo = mid
LT.E_LONG = e_long
e_break = hi
# and the home trips' slack: how far the margin kept at the worst corner (lift_tolerance MARGIN_WANTED, 0.10 mm) may grow
# before the figure no longer holds (review of T-0188: Amendment 2 said 0.06 mm; it is this)
m0 = LT.MARGIN_WANTED
lo, hi = m0, m0 + 1.0
for _ in range(40):
    mid = (lo + hi) / 2
    if min(LT.lid_limit_kg(B.LID_T, margin_home=mid)) >= LOAD_LIMIT_KG:
        lo = mid
    else:
        hi = mid
slack = lo - m0
print(f"breaks if: PLA's long-term modulus is under {e_break:.0f} MPa ({e_long:.0f} taken); or anything in the lift's "
      f"budget (lanes/mech/lift_tolerance.py) grows by more than {slack:.3f} mm (the home margin {m0:.2f} -> {lo:.3f}; "
      f"at {m0 + 0.02:.2f} the lift allows {min(LT.lid_limit_kg(B.LID_T, margin_home=m0 + 0.02)):.2f} kg)")
assert e_break < e_long
assert 0.010 < slack < 0.025, "ADR-0018 Amendment 2 says the lift's budget may grow by about 0.016 mm"
assert FOLLOWER_DOWN >= CEILING_ROOM

# the cost of more: a thicker lid, the same budget (ICD-01 section 5's lid row)
for t in (6.0, 7.0, 8.0):
    print(f"what-if, lid {t:.0f} mm thick: {min(LT.lid_limit_kg(t)):.2f} kg; "
          f"lid {lid_g * t / B.LID_T:.0f} g, {lid_n * t / B.LID_T + 2 * pair_n:.1f} N to lift, machine {B.OUTSIDE[2] - B.LID_T + t:.0f} mm tall")
assert min(LT.lid_limit_kg(8.0)) >= 2.0 > min(LT.lid_limit_kg(7.0)), "ADR-0018 Amendment 2 says 2 kg needs an 8 mm lid"

# --- reach ---
Y_BACK_OUT, CARD_L = B.Y_BACK + B.SHELL, B.PS.CARD_L                 # 244 [cad]; 88.9 design card [a]
ROW_FRONT, ROW_REAR = B.POCKET_Y[0], B.POCKET_Y[-1]                   # 48.5 and 145.5 [cad]
SLOT_H = round(B.H - B.WALL_H, 1)                                     # 59.2 headroom above pocket walls [cad]
HAND_T, HAND_REACH = 30.0, 190.0                                      # [a] adult hand: thickness, length
front_edge = Y_BACK_OUT - (ROW_FRONT + CARD_L / 2)
front_centre = Y_BACK_OUT - ROW_FRONT
rear_edge = Y_BACK_OUT - (ROW_REAR + CARD_L / 2)
print(f"from the back face: rear-row card edge {rear_edge:.0f} mm, front-row card edge {front_edge:.0f} mm, "
      f"front-row centre {front_centre:.0f} mm, through a slot {SLOT_H} mm tall")
assert SLOT_H > HAND_T + 20 and front_edge < HAND_REACH
TROUGH_DEPTH, RAIL_UNDER = 67.0, 36.0      # [measured in CAD] / [a], T-0067
assert RAIL_UNDER > HAND_T
print(f"trough {TROUGH_DEPTH} mm deep; {RAIL_UNDER} mm under the track rail for a flat hand")

# --- why nothing may move with a cover off ---
MOTOR_NCM = 59.0                      # [v] ADR-0016 Amendment 1
PULLEY_R = 20 * 2.0 / (2 * math.pi)   # 20-tooth GT2 [a]
print(f"track at stall: {MOTOR_NCM*10/PULLEY_R:.0f} N at the belt; lift at stall 139 N at the cup (ADR-0016 A2)")

# --- the cover magnets and what passes near them (T-0126) ---
BR = 1.40                     # T, remanence of N48 [a] textbook (1.37 to 1.42)
MAG_R, MAG_T = 3.0, 3.0       # mm, the 6 x 3 mm disc [v]


def field_mt(z):
    """Field on the axis of the disc, z mm from its face, in millitesla. Off the axis it is weaker."""
    return 1000 * BR / 2 * ((z + MAG_T) / math.hypot(z + MAG_T, MAG_R) - z / math.hypot(z, MAG_R))


def pull_n(z):
    """Pull on thick steel z mm away, scaled from the seller's zero-gap figure by the field squared [d, rough]."""
    return PULL_STEEL_N * (field_mt(z) / field_mt(0.0)) ** 2


NEAR = {  # nearest approach to a cover magnet, mm [d from ADR-0018's seat envelopes and ADR-0016 Amendment 2; a]
    "follower's two steel bearings (0.4 g) passing under a lid magnet, through the rail": 13.0,
    "reach motor's steel body, at the top of the lift, passing a back cover's head magnet": 9.0,
    "lift home switch on the beam (steel spring), under a lid magnet": 6.0,
}
FOLLOWER_LOAD_N = 1.7         # N, the least the follower carries [d] section_check.py part 11
for what, z in NEAR.items():
    print(f"magnet: {what}: {z:.0f} mm, {field_mt(z):.0f} mT, at most {pull_n(z) * 1000:.0f} mN on thick steel there")
assert pull_n(NEAR[next(iter(NEAR))]) < FOLLOWER_LOAD_N / 100, "a cover magnet pulls on the follower with more than a hundredth of its load"
assert pull_n(9.0) < 0.39 * G / 100, "a cover magnet pulls on a motor with more than a hundredth of its weight"
print("vacuum sensor: in the base with the pump (ADR-0013), over 150 mm from any cover magnet: under 0.01 mT")
print("ok")
