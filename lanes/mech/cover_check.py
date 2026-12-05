"""Arithmetic behind ADR-0018 (covers held by magnets, access for jams and loose cards).

Run: python3 lanes/mech/cover_check.py        (needs build123d: it reads the drawn shell, as CI's `cad` job does)
Fails (assert) if a figure quoted in ADR-0018 stops holding. Nothing here is measured.
Tags: [v] verified by lookup (source in ADR-0018), [a] assumed, [d] derived, [cad] read from cad/parts/bin_shell.py.

T-0126: the rail span, the sizes of a back cover, the ceiling room, the rows and the reach slot are no longer typed
here; they come from the drawn shell, so the figures move when `cad` moves a seat.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cad" / "parts"))
import bin_shell as B  # noqa: E402

P = B.P

G = 9.81

# --- pieces (volumes: lanes/cad/findings/T-0067.md, measured in CAD; density assumed) ---
PLA_G_CM3 = 1.24                                          # [a]
LID_CM3, TOWER_LID_CM3, CAP_LID_CM3 = 160.0, 88.0, 37.0   # [measured in CAD, T-0067]
BACK_W, BACK_H, BACK_T = B.W, P.BLOCKS_HIGH * B.H, B.SHELL   # 216 x 200 x 3: one cover per column, base top to lid [cad]
back_cm3 = BACK_W * BACK_H * BACK_T / 1000.0
lid_n = LID_CM3 * PLA_G_CM3 / 1000 * G
back_n = back_cm3 * PLA_G_CM3 / 1000 * G
print(f"lid plate {LID_CM3*PLA_G_CM3:.0f} g = {lid_n:.2f} N; back cover {back_cm3*PLA_G_CM3:.0f} g = {back_n:.2f} N")
assert max(BACK_W, BACK_H) <= 250

# --- magnets ---
PULL_STEEL_N = 2.28 * 4.448   # [v] Apex M6X3MMDI, 6 x 3 mm N48: calculated, to thick steel, zero gap
GAP_FRACTION = 0.25           # [a] share of that left for a magnet pair through 1 mm of plastic and air
pair_n = PULL_STEEL_N * GAP_FRACTION
PAIRS = {"back cover": (3, 2), "lid plate": (3, 2), "tower lid": (1, 2), "cap lid": (1, 2)}
pairs = sum(n * k for n, k in PAIRS.values())
print(f"pull to steel {PULL_STEEL_N:.1f} N; taken per pair {pair_n:.1f} N [assumed fraction]; "
      f"{pairs} pairs = {2*pairs} magnets")
assert 2 * pairs <= 50, "more than one 50-pack"

# A back cover stands in a groove; the magnets only stop its top tipping out.
TILT_DEG = 15.0               # [a] machine tipped while it is turned round
tip_n = back_n * math.sin(math.radians(TILT_DEG)) * 0.5   # weight at mid height, held at the top
print(f"back cover: {tip_n:.2f} N needed at the top at {TILT_DEG:.0f} deg; held by {2*pair_n:.1f} N "
      f"(x{2*pair_n/tip_n:.0f}); fails below {tip_n/2:.2f} N per pair")
assert 2 * pair_n > 5 * tip_n
lift_n = lid_n + 2 * pair_n
print(f"lifting a lid plate: {lift_n:.1f} N ({lift_n/G*1000:.0f} g on a scale)")
assert lift_n < 15.0, "a lid should come off with one hand"

# --- the top guide rail now carries the rear edge of the lids ---
E_AL = 69000.0     # MPa [a]
I_2020 = 6531.0    # mm4 [v] lanes/bom/findings/T-0077.md
x0, x1 = B.top_rail_span()                       # the rail's two ends [cad]
SPAN = (x1 + B.RAIL_END_GAP - B.END_SEAT_L / 2) - (x0 - B.RAIL_END_GAP + B.END_SEAT_L / 2)   # between the middles of the two end seats [cad]
# 792 mm as drawn by T-0121 (ADR-0018 first said 700); 772 once cad draws ADR-0016 Amendment 2's 40 mm sockets.
w = 0.5 * P.BLOCKS_WIDE * lid_n / SPAN


def mid(p):
    return p * SPAN**3 / (48 * E_AL * I_2020)


d_own = 5 * w * SPAN**4 / (384 * E_AL * I_2020)
d_5kg_centre = mid(0.5 * 5 * G)     # a 5 kg object in the middle of a lid: half goes to the rail
d_5kg_rear = mid(5 * G)             # the same object on the rear edge
CEILING_ROOM = P.LID_CLEARANCE_MM   # 1.9 mm between beam and ceiling at travel height [cad: the twin's value]
FOLLOWER_DOWN = 1.9                 # mm the rail may come down on the mast's follower [d] section_check.py part 11
kg_limit = CEILING_ROOM / mid(G)
kg_half = kg_limit / 2
print(f"rail span {SPAN:.0f} mm between seat middles [cad]")
print(f"rail sag under the lids alone {d_own:.3f} mm; 5 kg on a lid {d_5kg_centre:.2f} mm, on its rear edge "
      f"{d_5kg_rear:.2f} mm; half the {CEILING_ROOM} mm of room is used at {kg_half:.1f} kg and all of it at "
      f"{kg_limit:.1f} kg on the rear edge mid-wall")
# What ADR-0018 claims after T-0126's correction: 5 kg in the middle of a lid uses under half the room; 5 kg on the
# worst spot (rear edge, mid-wall) still clears; and the follower lets the rail come down as far as the beam has room.
assert d_own < 0.05 and d_5kg_centre < CEILING_ROOM / 2 and d_5kg_rear < CEILING_ROOM
assert FOLLOWER_DOWN >= CEILING_ROOM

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
