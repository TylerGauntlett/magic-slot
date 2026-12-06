"""Arithmetic behind ADR-0018 and its Amendment 1 (covers held by magnets, access for jams and loose cards).

Run: python3 lanes/mech/cover_check.py        (needs build123d: it reads the drawn shell, as CI's `cad` job does)
Fails (assert) if a figure quoted in ADR-0018 stops holding. Nothing here is measured.
Tags: [v] verified by lookup (source in ADR-0018), [a] assumed, [d] derived, [cad] read from cad/parts/bin_shell.py.

T-0126: the rail span, the sizes of a back cover, the ceiling room, the rows and the reach slot are no longer typed
here; they come from the drawn shell, so the figures move when `cad` moves a seat.
T-0153: the covers' weights, the pair gap, the pull and the load figure come from the drawn covers too
(`bin_shell.build_lid()`, `lid_load_kg()`, `lanes/cad/magnet_pull.py`); this script states ONE load figure, 2 kg.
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


lid_g, back_g = grams(B.build_lid()), grams(B.build_back())          # [cad] 332 g and 159 g as drawn by T-0124
tower_lid_g, cap_lid_g = grams(B.build_lid(B.TOWER, end=True)), grams(B.build_lid(B.CAP, end=True))
lid_n, back_n = lid_g / 1000 * G, back_g / 1000 * G
BACK_W, BACK_H = B.W, P.BLOCKS_HIGH * B.H                 # 216 x 200: one cover per column, base top to lid [cad]
print(f"as drawn: lid plate {B.LID_T:.0f} mm, {lid_g:.0f} g = {lid_n:.2f} N; back cover {back_g:.0f} g = {back_n:.2f} N; "
      f"tower lid {tower_lid_g:.0f} g, cap lid {cap_lid_g:.0f} g; machine {B.OUTSIDE[2]:.0f} mm tall")
assert max(BACK_W, BACK_H) <= 250
assert B.LID_T == 5.0 and 325 <= lid_g <= 340, "the lid ADR-0018's amendment quotes (5 mm, 332 g) has changed"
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
assert abs(lift["lid plate"] - 8.8) < 0.15, "ADR-0018's amendment quotes 8.8 N for the lid plate"

# --- what may be put on top: ONE figure (T-0153), from cad's lid_load_kg() on the drawn machine ---
# Two limits, both after the socket ledge printing 0.2 mm low (seat drop) and the rail's sag under the lids alone:
#   centre of a lid, mid-wall: the 5 mm plate sags (PLA at half stiffness, creep) and its rear support comes down with
#     the rail, until the plate meets the beam band, 1.9 mm below it;
#   rear edge of a lid, mid-wall: all of the load goes into the top guide rail, which sags between its sockets until
#     the lid lands on the back covers' heads, 1.0 mm below it. (The beam still has room there: the cover gap closes first.)
L = B.lid_load_kg()
LOAD_LIMIT_KG = 2.0           # THE figure ADR-0018 quotes: anywhere on top, long term. Rounded down from the smaller limit
CEILING_ROOM = P.LID_CLEARANCE_MM   # 1.9 mm between beam band and ceiling at travel height [cad: the twin's value]
FOLLOWER_DOWN = 1.9                 # mm the rail may come down on the mast's follower [d] section_check.py part 11
print(f"load on top, as drawn: centre of a lid {L['centre_kg']:.2f} kg, rear edge {L['rear_edge_kg']:.2f} kg "
      f"(rail span {L['span_mm']:.0f} mm, {L['rail_mm_per_kg']:.3f} mm/kg; plate {L['plate_mm_per_kg']:.2f} mm/kg; seat drop {B.LEDGE_TOL} mm)")
print(f"THE FIGURE: {LOAD_LIMIT_KG:.0f} kg anywhere on top; margin x{L['kg'] / LOAD_LIMIT_KG:.2f} at a lid's centre, x{L['rear_edge_kg'] / LOAD_LIMIT_KG:.2f} on its rear edge")
assert L["kg"] >= LOAD_LIMIT_KG and L["kg"] == L["centre_kg"], "the lid no longer carries the figure ADR-0018 quotes, or the limit moved to the rear edge"
assert L["rear_edge_kg"] < 5.0 and L["centre_kg"] < 5.0, "ADR-0018's first claim (5 kg anywhere clears) would hold again: say so"
# what would break the figure
plate_per_kg, plate_own, room = B.lid_sag()
e_long = B.E_PLA / 2
budget = room - B.LEDGE_TOL / 2 - L["rail_own_mm"] / 2 - LOAD_LIMIT_KG * L["rail_mm_per_kg"] / 4      # what the plate may sag in all
e_break = e_long * (LOAD_LIMIT_KG * plate_per_kg + plate_own) / budget
ledge_break = 2 * (room - plate_own - L["rail_own_mm"] / 2 - LOAD_LIMIT_KG * (plate_per_kg + L["rail_mm_per_kg"] / 4))
print(f"breaks if: PLA's long-term modulus is under {e_break:.0f} MPa ({e_long:.0f} taken, half of {B.E_PLA:.0f}); or the rail's seats sit "
      f"{ledge_break:.1f} mm low ({B.LEDGE_TOL} taken); or the room over the beam is under {room - (budget - LOAD_LIMIT_KG * plate_per_kg - plate_own):.2f} mm ({room} taken)")
assert e_break < e_long and ledge_break > B.LEDGE_TOL
assert FOLLOWER_DOWN >= CEILING_ROOM


def centre_kg(lid_t, lid_w=B.W, rail_per_kg=L["rail_mm_per_kg"], rail_own=L["rail_own_mm"]):
    """lid_load_kg()'s centre limit for another plate thickness, lid width or rail support: the same arithmetic, scaled."""
    k = (B.LID_T / lid_t) ** 3
    return (room - B.LEDGE_TOL / 2 - plate_own * k * lid_t / B.LID_T - rail_own / 2) / (plate_per_kg * k * B.W / lid_w + rail_per_kg / 4)


# the cost of stiffening, should 2 kg be too little for a machine things get put on
for t in (6.0, 7.0, 8.0):
    print(f"what-if, lid {t:.0f} mm thick: centre {centre_kg(t):.1f} kg (rear edge still {L['rear_edge_kg']:.1f} kg until the rail is held per column); "
          f"lid {lid_g * t / B.LID_T:.0f} g, {lid_n * t / B.LID_T + 2 * pair_n:.1f} N to lift, machine {B.OUTSIDE[2] - B.LID_T + t:.0f} mm tall")
assert centre_kg(B.LID_T) == L["centre_kg"] or abs(centre_kg(B.LID_T) - L["centre_kg"]) < 1e-9
# what ADR-0027 will change (not drawn; T-0166 in review, T-0167 draws it): lids 196 mm wide between joint frames, the
# rail held at every column seam (216 mm apart), so the rail's sag all but vanishes and the plate alone limits the centre.
SEAM_SPAN, LID_W_0027 = B.W, B.W - 20.0
rail_216 = G * SEAM_SPAN ** 3 / (48 * B.E_ALU * B.RAIL_I)
c_0027 = centre_kg(B.LID_T, LID_W_0027, rail_216, 0.0)
print(f"after ADR-0027 (not drawn): rail {rail_216 * 1000:.1f} um/kg between seams; a 196 mm lid's centre {c_0027:.2f} kg: the figure stays {LOAD_LIMIT_KG:.0f} kg; "
      f"the rear edge is then limited by the joint frame's post, not the rail")
assert c_0027 >= LOAD_LIMIT_KG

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
