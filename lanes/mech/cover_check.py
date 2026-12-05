"""Arithmetic behind ADR-0018 (covers held by magnets, access for jams and loose cards).

Run: python3 lanes/mech/cover_check.py
Fails (assert) if a figure quoted in ADR-0018 stops holding. Nothing here is measured.
Tags: [v] verified by lookup (source in ADR-0018), [a] assumed, [d] derived.
"""
import math

G = 9.81

# --- pieces (volumes: lanes/cad/findings/T-0067.md, measured in CAD; density assumed) ---
PLA_G_CM3 = 1.24                                          # [a]
LID_CM3, TOWER_LID_CM3, CAP_LID_CM3 = 160.0, 88.0, 37.0   # [measured in CAD, T-0067]
BACK_W, BACK_H, BACK_T = 216.0, 200.0, 3.0                # one cover per column, base top to lid [d]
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
SPAN = 700.0       # mm, tower seat to cap seat [d] ADR-0016 Amendment 1
w = 0.5 * 3 * lid_n / SPAN


def mid(p):
    return p * SPAN**3 / (48 * E_AL * I_2020)


d_own = 5 * w * SPAN**4 / (384 * E_AL * I_2020)
d_5kg_centre = mid(0.5 * 5 * G)     # a 5 kg object in the middle of a lid: half goes to the rail
d_5kg_rear = mid(5 * G)             # the same object on the rear edge
CEILING_ROOM = 1.9                  # mm between beam and ceiling at travel height [d] ADR-0016
kg_limit = CEILING_ROOM / mid(G)
print(f"rail sag under the lids alone {d_own:.3f} mm; 5 kg on a lid {d_5kg_centre:.2f} mm, on its rear edge "
      f"{d_5kg_rear:.2f} mm; the {CEILING_ROOM} mm of room is gone at {kg_limit:.0f} kg on the rear edge mid-wall")
assert d_own < 0.05 and d_5kg_rear < CEILING_ROOM / 2

# --- reach ---
Y_BACK_OUT, ROW_FRONT, ROW_REAR, CARD_L = 244.0, 48.5, 145.5, 88.9   # ADR-0016; card [a]
SLOT_H = 59.2                                                         # headroom above pocket walls [d]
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
print("ok")
