#!/usr/bin/env python3
"""Arithmetic behind ADR-0016 (T-0064, amended by T-0093 and T-0126): does the retriever fit inside the enclosed bins,
what carries an upper level, where do the top guide rail's loads go, what rides in that rail and how both rails are
seated (Amendment 2, last block)?

    python3 lanes/mech/section_check.py        prints every stack-up and fails on any that does not fit

Reads `simulation/twin/params.py`; the other inputs are the constants below, each with its evidence tag.
This is arithmetic on a layout, not a drawing and not evidence for contact physics: nothing here is measured.
Coordinates: X along the wall from the first bin's left edge; Y from the front of the pocket block (0): the outside
front face is at -3, pockets end at 194, the back panel's inner face is at 241 and the outside back face at 244;
Z up from the underside of the bottom bins (the top of the base module).
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "simulation" / "twin"))
import movetime as M  # noqa: E402
import params as P  # noqa: E402

# --- inputs not in params.py --------------------------------------------------------------------------------------
CARD_W, CARD_L = 63.5, 88.9     # [assumed] design card, ADR-0012, until B-004
CARD_G = 1.814                  # [verified: https://mtg.wiki/page/Card, 2026-12-01] via ADR-0003
POCKET_FLOOR = 3.0              # [assumed] finding T-0057
MOTOR_SQ, MOTOR_LEN = 42.3, 48  # 48 [verified: ADR-0005, 17HS19-2004S1 "42x48mm"]; 42.3 flange [assumed] NEMA 17 standard
MOTOR_KG = 0.39                 # [verified: ADR-0005]
RAIL = 20.0                     # 2020 V-slot section [verified: ADR-0003 source, by name]
PLATE = 65.0                    # [assumed] gantry plate width, ADR-0003
WHEEL_OD, WHEEL_OFF = 23.9, 9.6 # [assumed] V-wheel diameter and centre distance from the rail face
GAP = 2.0                       # [assumed] smallest gap allowed between two things that pass each other
E_STEEL, E_PLA = 200_000, 3_000 # MPa [assumed] textbook values
HEAD_KG = 0.15                  # [assumed] ADR-0003: head carriage, cup, hose
SPRING_RATE = 0.06              # N/mm [verified: RS 821-251 page, 2026-12-01, by T-0054]
SPRING_FITTED = 24.1            # mm compression when the tray is shut: 34.1 free - 10 fitted [verified free length; fitted assumed]
FRICTION = 0.3                  # [assumed] printed tray on printed runners
BEND_R = {"x": 40.0, "z": 20.0, "y": 15.0}  # [assumed] loop radii: track, mast, beam
# The tube rule (Amendment 2): a loop's radius must be at least the rated minimum bend radius of whatever bends in it.
TUBE_RATED_BEND = 10.0          # mm, SMC TU0425 (register row S-011) [verified: https://www.smcpneumatics.com/TU0425G4-153.html, 2026-12-05, via finding T-0077]; at 20 C
TUBE_REJECTED_BEND = 15.9       # mm, Zoro Select 1PBR3, the tube first registered [verified: https://www.zoro.com/zoro-select-tubing-25-idx4mm-od-100-ft-clear-blue-1pbr3/i/G2111182/, 2026-12-05, via T-0077]
CHAIN_RATED_BEND = 18.0         # mm, 10 x 10 mm drag chain (S-039) [verified: https://vxb.com/products/cnc-cable-drag-chain-10mm-by-10mm-inner-size-1-met, 2026-12-05, via T-0077]

rows = []
fails = []


def check(name, value, limit, ok, note=""):
    rows.append((name, value, limit, "ok" if ok else "FAIL", note))
    if not ok:
        fails.append(name)


depth = P.PITCH_Y_MM * P.POCKET_ROWS_PER_BLOCK                 # 194
bin_w = P.PITCH_X_MM * P.POCKET_COLS_PER_BLOCK                 # 216
clear = P.ENCLOSURE_CORRIDOR_MM - P.ENCLOSURE_SHELL_MM         # 47: the corridor, clear, in front of the back panel
bin_d = P.ENCLOSURE_SHELL_MM + depth + clear + P.ENCLOSURE_SHELL_MM   # 247 = 3 front wall + 194 pockets + 47 + 3 back panel (finding T-0067)
H = P.PITCH_Z_MM * P.BLOCKS_HIGH
wall_w = bin_w * P.BLOCKS_WIDE

# 1. the bin and the printer
for label, v in (("bin width", bin_w), ("bin depth", bin_d), ("bin height", P.PITCH_Z_MM),
                 ("tower depth", bin_d), ("tower width", P.ENCLOSURE_TOWER_MM)):
    check(label, v, 250, v <= 250, "A1, design limit")

# 2. why nothing retracts into the corridor
arm_needed = (depth - P.FRONT_POCKET_Y_MM) + 40                # corridor edge to front-row centre, plus 40 mm held in a bearing
check("rigid sliding arm: length behind the pockets", arm_needed, clear, False if arm_needed <= clear else True,
      f"needs {arm_needed:.1f}, corridor has {clear:.0f}: does NOT fit, so the reach is a fixed beam")
check("held card through the corridor", CARD_W, clear, CARD_W > clear,
      f"card {CARD_W} wide, corridor {clear:.0f}: does NOT pass, so levels change in the tower")

# 3. vertical budget in the headroom
headroom = P.PITCH_Z_MM - P.POCKET_WALL_TOP_MM
used = P.CARD_CLEARANCE_MM + 0.3 + P.HEAD_DROP_MM + P.BEAM_BAND_MM
check("headroom spent (card gap + card + head drop + beam band)", used, headroom, used + P.LID_CLEARANCE_MM <= headroom + 1e-6,
      f"leaves {headroom - used:.1f} under the bin above")
pocket_depth = P.POCKET_WALL_TOP_MM - POCKET_FLOOR             # 37.8
beam_over_wall = P.HEAD_DROP_MM - 1.5 - (pocket_depth - 0.3)   # 1.5 = switch trip plus stopping distance
check("beam above the wall tops with the cup on the last card", beam_over_wall, 1.0, beam_over_wall >= 1.0 - 1e-6)
band_at_90 = 90 - P.POCKET_WALL_TOP_MM - P.CARD_CLEARANCE_MM - 0.3 - P.HEAD_DROP_MM - P.LID_CLEARANCE_MM
check("beam band left at the old 90 mm pitch", band_at_90, 6.0, band_at_90 < 6.0,
      "a 6 mm GT2 belt does not fit: reason for the 100 mm pitch")

# 4. corridor section (Y)
check("lift or reach motor across the corridor", MOTOR_SQ, clear, MOTOR_SQ + 2 * GAP <= clear, "motor stands upright, beside the mast")
mast_stack = RAIL + 3 + 6                                      # mast, wheel spacers, lift plate in front of it
check("mast + lift plate", mast_stack, clear, mast_stack <= clear, f"leaves {clear - mast_stack:.0f} in front for the beam root and belt")
cart_wheels = RAIL + 2 * (WHEEL_OFF + WHEEL_OD / 2)
check("track cart on wheels across the corridor", cart_wheels, clear, cart_wheels > clear,
      f"{cart_wheels:.1f} wide: does NOT fit, so the track rail sits in the base under the pockets")

# 5. along the wall (X): carriage overhang decides the end modules
half = PLATE / 2 + GAP + MOTOR_SQ                              # mast centre to the outside of a motor
well_from_edge = -(P.WELL_X_MM + P.PITCH_X_MM / 2)             # 37
check("well: card edge to the first bin's side", well_from_edge - CARD_W / 2, 5.0, well_from_edge - CARD_W / 2 >= 5.0)
tower_need = well_from_edge + half + GAP + P.ENCLOSURE_SHELL_MM
check("tower width needed", tower_need, P.ENCLOSURE_TOWER_MM, tower_need <= P.ENCLOSURE_TOWER_MM)
cap_need = half - P.PITCH_X_MM / 2 + GAP + P.ENCLOSURE_SHELL_MM
check("end cap width needed", cap_need, P.ENCLOSURE_ENDCAP_MM, cap_need <= P.ENCLOSURE_ENDCAP_MM)
last_col = wall_w - P.PITCH_X_MM / 2
travel_x = last_col + well_from_edge
check("track travel, well to last column", travel_x, P.TRAVEL_X_ENCLOSED_MM, abs(travel_x - P.TRAVEL_X_ENCLOSED_MM) < 0.01)
rail_need = travel_x + PLATE
inside = P.ENCLOSURE_TOWER_MM + wall_w + P.ENCLOSURE_ENDCAP_MM - 2 * P.ENCLOSURE_SHELL_MM
check("track rail: needed under the cart", rail_need, inside, rail_need + 2 * 16 <= inside, f"{inside:.0f} inside the shell; a 750 mm rail fits")
outer = P.ENCLOSURE_TOWER_MM + wall_w + P.ENCLOSURE_ENDCAP_MM

# 6. lift (Z), for 2, 3 and 4 levels
lift = {}
for n in (2, 3, 4):
    top = n * P.PITCH_Z_MM
    low = P.POCKET_WALL_TOP_MM + 1.0                           # underside of the beam band, cup on the floor of the bottom level
    high = (n - 1) * P.PITCH_Z_MM + P.POCKET_WALL_TOP_MM + P.CARD_CLEARANCE_MM + 0.3 + P.HEAD_DROP_MM
    lift[n] = {"travel": high - low, "mast": top - 24 + 64, "screw": top - 24 + 6}
    check(f"{n} levels: reach motor top under the top guide", high - 10, top - 22, high - 10 <= top - 22 - GAP)
    check(f"{n} levels: beam band under the lid", high + P.BEAM_BAND_MM, top, high + P.BEAM_BAND_MM <= top - 1.5)
check("2 levels: lift travel against the twin", lift[2]["travel"], P.TRAVEL_Z_MM, lift[2]["travel"] <= P.TRAVEL_Z_MM)
trough = P.ENCLOSURE_BASE_MM - 3
check("lift motor + coupler under the nut", -trough + 3 + MOTOR_LEN + 25, low - 30, -trough + 3 + MOTOR_LEN + 25 <= low - 30 - GAP,
      "nut sits 30 below the beam band")
check("reach motor into the base at the lowest position", -(low - 60), trough, -(low - 60) <= trough, "base must be open under the corridor")

# 7. reach (Y)
travel_y = P.PITCH_Y_MM + 20
check("head travel on the beam", travel_y, P.TRAVEL_Y_BEAM_MM, abs(travel_y - P.TRAVEL_Y_BEAM_MM) < 0.01)
L = (depth + 18) - P.FRONT_POCKET_Y_MM                         # beam root at the lift plate (Y 212) to the front-row cup
F = HEAD_KG * 9.81
droop = {}
for label, inertia in (("steel flat 40 x 5", 40 * 5 ** 3 / 12), ("two 8 mm steel rods", 2 * math.pi * 8 ** 4 / 64)):
    droop[label] = F * L ** 3 / (3 * E_STEEL * inertia)
    check(f"beam droop at the front row, {label}", droop[label], 0.15, droop[label] <= 0.15, "repeatable; calibrated per row")

# 8. trays
stage1 = P.TRAY_EJECT_MM - P.TRAY_RUNNER_OVERLAP_MM
tilt = P.TRAY_RUNNER_PLAY_MM / P.TRAY_RUNNER_OVERLAP_MM
W = P.TRAY_LOADED_KG * 9.81
elastic = W * stage1 ** 3 / (3 * E_PLA * (50 * 4 ** 3 / 12))   # runner plate 50 x 4 mm [assumed]
tray_droop = tilt * P.TRAY_EJECT_MM + tilt * (P.TRAY_EJECT_MM - stage1) + elastic
check("tray droop, fully out, 100 cards", tray_droop, P.TRAY_DROOP_MM, tray_droop <= P.TRAY_DROOP_MM, "sill clearance needed: 1.5")
check("tray mass", 100 * CARD_G / 1000 + 0.06, P.TRAY_LOADED_KG, abs(100 * CARD_G / 1000 + 0.06 - P.TRAY_LOADED_KG) < 0.005)
hold = 2 * SPRING_RATE * SPRING_FITTED
pop = SPRING_FITTED - FRICTION * W / (2 * SPRING_RATE)
check("tray pop on release, full (ADR-0016's hook and springs: superseded by Amendment 4, no pop)", pop, P.TRAY_POP_MM, pop >= P.TRAY_POP_MM)
single = P.TRAY_RUNNER_PLAY_MM / 27 * 70                       # fallback: one stage, 70 mm travel, 27 mm overlap
stack_up = 3 + 4 + 2 + 100 * P.CARD_THICKNESS_MM
check("tray: bin floor + runner + tray floor + 100 cards", stack_up, P.POCKET_WALL_TOP_MM, stack_up <= P.POCKET_WALL_TOP_MM - 1.0)

# 9. level-change detour (time, at the placeholder track speed)
cols = P.BLOCKS_WIDE * P.POCKET_COLS_PER_BLOCK
to_well = [c * P.PITCH_X_MM - P.WELL_X_MM for c in range(cols)]
pairs = [(a, b) for a in range(cols) for b in range(cols)]
detour = sum(to_well[a] + to_well[b] - abs(a - b) * P.PITCH_X_MM for a, b in pairs) / len(pairs)
intake = 2 * to_well[0]

# 10. tube, valve to cup, one piece (ADR-0002 allows 2.0 m)
def tube(nx, nz):
    tx = nx * bin_w - P.PITCH_X_MM + well_from_edge
    tz = (nz - 1) * P.PITCH_Z_MM + 41.3
    return (300 + tx / 2 + math.pi * BEND_R["x"] + 60 + 80 + tz / 2 + math.pi * BEND_R["z"] + 40
            + P.TRAVEL_Y_BEAM_MM / 2 + math.pi * BEND_R["y"] + 30 + 60)
check("tube length, 3 x 2 wall", tube(3, 2), 2000, tube(3, 2) <= 2000)
check("tube length, 4 x 3 wall", tube(4, 3), 2000, tube(4, 3) <= 2000)
for axis, label in (("x", "track"), ("z", "mast"), ("y", "beam")):
    check(f"tube rule: {label} loop radius against the tube's rated bend radius", BEND_R[axis], TUBE_RATED_BEND, BEND_R[axis] >= TUBE_RATED_BEND,
          f"margin x{BEND_R[axis] / TUBE_RATED_BEND:.1f}")
check("tube rule: the first tube registered (1PBR3) in the beam loop", BEND_R["y"], TUBE_REJECTED_BEND, BEND_R["y"] < TUBE_REJECTED_BEND,
      "does NOT pass: reason S-011 is TU0425")
check("chain rule: mast loop radius against the drag chain's rated radius", BEND_R["z"], CHAIN_RATED_BEND, BEND_R["z"] >= CHAIN_RATED_BEND)

print(f"{'check':58} {'value':>8} {'limit':>8}  result")
for name, value, limit, res, note in rows:
    print(f"{name:58} {value:8.1f} {limit:8.1f}  {res}{'  (' + note + ')' if note else ''}")
print()
print(f"MVP outside: {outer:.0f} wide x {bin_d:.0f} deep x {H + P.ENCLOSURE_BASE_MM + P.ENCLOSURE_SHELL_MM:.0f} tall (tower {P.ENCLOSURE_TOWER_MM:.0f} + 3 bins + cap {P.ENCLOSURE_ENDCAP_MM:.0f})")
for n, v in lift.items():
    print(f"{n} levels: lift travel {v['travel']:.1f} mm, mast {v['mast']:.0f} mm, screw {v['screw']:.0f} mm")
print(f"beam: root to front-row cup {L:.1f} mm; droop " + ", ".join(f"{k} {v:.3f} mm" for k, v in droop.items()))
print(f"tray (hook and springs, superseded by Amendment 4): holds shut with {hold:.1f} N, pops {pop:.1f} mm full; droop {tray_droop:.2f} mm (two stages), {single:.2f} mm (one stage, 70 mm travel)")
print(f"level change: mean extra track travel {detour:.0f} mm = {detour / P.TRACK_SPEED_MM_S:.1f} s at {P.TRACK_SPEED_MM_S:.0f} mm/s; "
      f"intake from the feed tray {intake:.0f} mm = {intake / P.TRACK_SPEED_MM_S:.1f} s")
print(f"tube: {tube(3, 2):.0f} mm (3 x 2), {tube(4, 3):.0f} mm (4 x 3) of the 2000 mm piece")

# ---- T-0093: what carries an upper level, the top guide rail's load path, the travel rule ------------------------
# Inputs. Geometry is the drawn shell's (cad/parts/bin_shell.py, finding T-0067), copied here because this script
# does not build CAD; nothing below is measured.
BIN_CM3 = 454.0                 # [measured: cad build, finding T-0067] storage bin, plastic volume
BIN_CENTROID_Y = 78.5           # [derived] finding T-0067: its weight acts 80 mm behind the middle of the front wall
PLA_G_CM3 = 1.24                # [assumed] textbook PLA density
NECK_T, NECK_H = 3.85, 4.29     # [derived] finding T-0067: neck under the lintel, 3 front wall + 0.85; 45.1 - 40.81 tall
LINTEL_Y = 16.0                 # [assumed] cad: depth of the lintel behind the front wall
BEAM_TIP_Y = 18.5               # [derived from assumed] finding T-0067: nothing of the head or beam comes further forward
WEB_T, WEB_N = 3.0, 2           # [assumed] finding T-0067: a 3 mm web on each land between front pockets; only the two inner lands counted
CREEP = 2.0                     # [assumed] sustained load halves PLA's modulus over months (finding T-0067); swept below
HEIGHT_CHECK = P.CARD_THICKNESS_MM / 2    # the service calls a pocket suspect beyond half a card (simulation/twin/controller.py)
RAIL_I = 6531.0                 # mm4 second moment of a 2020 V-slot section, the lowest of two makers' figures (6,531 and 6,890)
                                # [verified: https://www.aluxprofile.com/aluminium-slot-profile-2020-v-slot/a3663?m=4257, 2026-12-05, via finding T-0077]; was 6,900 [assumed]
E_ALU = 70_000                  # MPa [assumed] textbook
BEAM_KG = 0.26                  # [derived] 40 x 5 x 164 mm steel flat at 7.85 g/cm3
MAST_GROUP_KG = 1.1             # [assumed] mast column, screw, lift motor, reach motor, plate and wheels (two motors [verified, ADR-0005] are 0.78)
MAST_Y, TRACK_Y = 229.0, 165.0  # [assumed] ADR-0016: mast and top guide centre; track rail centre
GUIDE_H = 240.0                 # [derived] mast length: cart to top guide, two levels
TOUCH_N = 1.5                   # [assumed] cup spring force when the contact switch trips; B-002 measures it
MOTOR_NM, SCREW_EFF = 0.59, 0.3 # 0.59 [verified: ADR-0005, 59 N cm holding]; screw efficiency [assumed]
TOUCH_SD = 0.030                # mm, lanes/qa/thresholds.md TH-H2 [assumed there]

g = 9.81
cards_n = P.POCKET_ROWS_PER_BLOCK * P.POCKET_COLS_PER_BLOCK * P.POCKET_CAPACITY * CARD_G / 1000 * g
bin_n = BIN_CM3 * PLA_G_CM3 / 1000 * g
m_empty = bin_n * (BIN_CENTROID_Y + 1.5)                           # N mm about the middle of the front wall
m_full = m_empty + cards_n * (depth / 2 + 1.5)                     # the cards at their rows, not at the bin's centroid
neck_i = bin_w * NECK_T ** 3 / 12


def webbed_i():
    """Second moment of the neck with a web on each inner land, WEB_T wide, from the pocket mouths to the lintel's back."""
    web_d = LINTEL_Y - 0.85
    a1, y1, a2, y2 = bin_w * NECK_T, -NECK_T / 2 + 0.85, WEB_N * WEB_T * web_d, 0.85 + web_d / 2
    yc = (a1 * y1 + a2 * y2) / (a1 + a2)
    return neck_i + a1 * (y1 - yc) ** 2 + WEB_N * WEB_T * web_d ** 3 / 12 + a2 * (y2 - yc) ** 2


def neck_rad_per_nmm(modulus, inertia):
    return NECK_H / (modulus * inertia)


stiffer = webbed_i() / neck_i
stiffer_used = 5.5              # cad's own rough figure (finding T-0067); the section above gives more, so 5.5 is the careful one
shelf = {}
for label, factor in (("shelf as drawn", 1.0), ("with land webs", stiffer_used)):
    k = neck_rad_per_nmm(E_PLA, neck_i) / factor
    full, fill = k * m_full * depth, k * (m_full - m_empty) * (P.REAR_ROW_Y_BIN_MM + 1.5)
    shelf[label] = {"full": full, "creep": full * CREEP, "fill_rear": fill,
                    "break_clear": E_PLA * full / P.LID_CLEARANCE_MM, "break_check": E_PLA * fill / HEIGHT_CHECK}
plain, webs = shelf["shelf as drawn"], shelf["with land webs"]
check("shelf as drawn: back edge sag, full, after creep", plain["creep"], P.LID_CLEARANCE_MM, plain["creep"] < P.LID_CLEARANCE_MM, "clears the level below")
check("shelf as drawn: rear-row height change, empty to full", plain["fill_rear"], HEIGHT_CHECK, plain["fill_rear"] > HEIGHT_CHECK,
      "MORE than half a card: the height check would see the bin filling. Reason for the webs")
check("with land webs: rear-row height change, empty to full", webs["fill_rear"], HEIGHT_CHECK, webs["fill_rear"] * CREEP < HEIGHT_CHECK,
      "under half a card even at half the modulus")
check("with land webs: back edge sag, full, after creep", webs["creep"], P.LID_CLEARANCE_MM, webs["creep"] < P.LID_CLEARANCE_MM)
card_side = P.PITCH_X_MM / 2 - CARD_W / 2 - WEB_T / 2 - P.Params(faults=P.FaultRates()).place_error_mm
check("held card going down between two land webs, per side", card_side, GAP, card_side >= GAP - 1e-9, "at its own pocket; it never crosses a web")
check("land web behind the beam tip", LINTEL_Y, BEAM_TIP_Y, LINTEL_Y + GAP <= BEAM_TIP_Y + 1e-9, "head and beam pass behind every web")
neck_mpa = m_full / (bin_w * NECK_T ** 2 / 6)
prop = P.PITCH_Z_MM - P.POCKET_WALL_TOP_MM - 0.2
check("two full bins on a base that supports them forward of y = 128", m_full / (bin_n + cards_n), 128, m_full / (bin_n + cards_n) < 128,
      "their weight acts this far back, inside the support: a bottom bin does not tip on its base")

# top guide rail: force on it, and where the force goes
head_n, beam_n, mast_n = HEAD_KG * g, BEAM_KG * g, MAST_GROUP_KG * g
beam_y = (P.FRONT_ROW_Y_BIN_MM + depth + 18) / 2
guide = {}
for label, head_y, touch in (("head at the rear row", P.REAR_ROW_Y_BIN_MM, 0.0), ("head at the front row", P.FRONT_ROW_Y_BIN_MM, 0.0),
                             ("touching at the front row", P.FRONT_ROW_Y_BIN_MM, TOUCH_N), ("touching at the rear row", P.REAR_ROW_Y_BIN_MM, TOUCH_N)):
    # moments about the track rail; positive tips the mast top backward. A touch pushes the cup up, in front of the rail
    moment = mast_n * (MAST_Y - TRACK_Y) - head_n * (TRACK_Y - head_y) - beam_n * (TRACK_Y - beam_y) + touch * (TRACK_Y - head_y)
    guide[label] = moment / GUIDE_H
g_lo, g_hi = min(guide.values()), max(guide.values())
check("top guide force, working: smallest (N, backward)", g_lo, 0.0, g_lo > 0.5, "never reverses, so joint play is taken up one way")
reverse_at = mast_n * (MAST_Y - TRACK_Y) / ((TRACK_Y - P.FRONT_ROW_Y_BIN_MM) * g + BEAM_KG / HEAD_KG * (TRACK_Y - beam_y) * g)
stall_n = 2 * math.pi * MOTOR_NM * SCREW_EFF / 0.008
guide_stall = stall_n * (TRACK_Y - P.FRONT_ROW_Y_BIN_MM) / GUIDE_H
# Amendment 2 (T-0126): both rails are 800 mm, centred in the shell, each end in a drop-in socket SOCKET_L long.
RAIL_LEN = 800.0                # mm [assumed design value]; a length also sold pre-cut [verified: https://ebay.com/itm/125445516093, 2026-12-05, via T-0077]
SOCKET_L = 40.0                 # mm [assumed design value] socket length, from the end module's outer wall inward
rail_x0 = (inside - RAIL_LEN) / 2 - (P.ENCLOSURE_TOWER_MM - P.ENCLOSURE_SHELL_MM)   # -111: rail end at the tower, in the bin frame
rail_x1 = rail_x0 + RAIL_LEN                                        # 689
wall_x0, wall_x1 = -(P.ENCLOSURE_TOWER_MM - P.ENCLOSURE_SHELL_MM), wall_w + P.ENCLOSURE_ENDCAP_MM - P.ENCLOSURE_SHELL_MM   # -117, 695: inner faces of the end walls
span = (wall_x1 - SOCKET_L / 2) - (wall_x0 + SOCKET_L / 2)          # 772: between socket centres (the careful reading)
span_inner = span - SOCKET_L                                        # 732: between the sockets' inner edges (where a tilting rail really bears)
rail_mm_per_n = span ** 3 / (48 * E_ALU * RAIL_I)                   # mid-span, the rail as a beam on the two end modules
z_up, z_low = P.PITCH_Z_MM - P.POCKET_WALL_TOP_MM - NECK_H / 2, 2 * P.PITCH_Z_MM - P.POCKET_WALL_TOP_MM - NECK_H / 2
shelf_mm_per_n = neck_rad_per_nmm(E_PLA, neck_i) * (z_up ** 2 + z_low ** 2)     # lid on the bins' fronts only: both necks bend
vary = g_hi - g_lo                                                  # what changes between rows and at a touch
arm = (MAST_Y - P.FRONT_ROW_Y_BIN_MM) / GUIDE_H                     # cup height change per mm the mast top moves
check("cup height change from guide give, rail on the end modules", vary * rail_mm_per_n * arm, TOUCH_SD, vary * rail_mm_per_n * arm < TOUCH_SD / 2,
      "under half of TH-H2; was under a third with a 700 mm span and 6,900 mm4, neither of which is what is drawn or sold")
check("the same if the lids on the bin fronts carried the rail", vary * shelf_mm_per_n * CREEP * arm, TOUCH_SD, True,
      "informative: the path NOT relied on; back panels carry nothing front to back")
rail_i_break = RAIL_I * (vary * rail_mm_per_n * arm) / TOUCH_SD
crash_m = stall_n * (P.REAR_ROW_Y_BIN_MM + 1.5)                     # lift stalled with the cup on a rear-row stack of an upper bin

# travel rule: with a card on the cup the track moves only with the head over the rear row
def pos(pid):
    n = pid - 1
    cols_ = P.BLOCKS_WIDE * P.POCKET_COLS_PER_BLOCK
    return (P.WELL_TO_FIRST_COLUMN_MM + (n % cols_) * P.PITCH_X_MM,
            P.REACH_HOME_TO_REAR_ROW_MM + (n // cols_ % P.POCKET_ROWS_PER_BLOCK) * P.PITCH_Y_MM, n // (cols_ * P.POCKET_ROWS_PER_BLOCK))


def ruled_s(a, b):
    """A carried travel under the rule: back to the rear row, track (and well, lift), then forward."""
    (x0, y0, l0), (x1, y1, l1) = a, b
    if x0 == x1 and l0 == l1:
        return M.move_s(dy=y1 - y0)
    rear = P.REACH_HOME_TO_REAR_ROW_MM
    return M.move_s(dy=y0 - rear) + M.travel_s((x0, rear, l0), (x1, rear, l1)) + M.move_s(dy=y1 - rear)


LAYOUT = P.ENCLOSED_LAYOUT
storage = [pid for pid in range(1, 37) if pid not in LAYOUT.roles and pid not in LAYOUT.station]
feed = next(pid for pid, role in LAYOUT.roles.items() if role == "input")
station = pos(LAYOUT.station[0])
extra_move = [ruled_s(pos(a), pos(b)) - M.travel_s(pos(a), pos(b)) for a in storage for b in storage if a != b]
extra_file = [ruled_s(pos(feed), station) - M.travel_s(pos(feed), station) + ruled_s(station, pos(b)) - M.travel_s(station, pos(b)) for b in storage]
rule_move, rule_file = sum(extra_move) / len(extra_move), sum(extra_file) / len(extra_file)
check("travel rule: worst extra time on one carried travel (s)", max(extra_move), 2 * M.move_s(dy=P.PITCH_Y_MM), max(extra_move) <= 2 * M.move_s(dy=P.PITCH_Y_MM) + 1e-9)

print()
print(f"depth: {P.ENCLOSURE_SHELL_MM:.0f} front wall + {depth:.0f} pockets + {clear:.0f} corridor + {P.ENCLOSURE_SHELL_MM:.0f} back panel = {bin_d:.0f} mm outside")
print(f"upper bin: {bin_n / g:.2f} kg empty, {(bin_n + cards_n) / g:.2f} kg with 600 cards; moment on the shelf {m_empty / 1000:.2f} N m empty, {m_full / 1000:.2f} N m full")
for label, v in shelf.items():
    print(f"{label}: back edge {v['full']:.2f} mm full, {v['creep']:.2f} mm after creep (x{CREEP:g}); rear-row height changes {v['fill_rear']:.3f} mm empty to full; "
          f"touches the level below under {v['break_clear']:.0f} MPa; passes the half-card check above {v['break_check']:.0f} MPa")
print(f"land webs: section stiffer by {stiffer:.1f} [derived here]; {stiffer_used} used (cad's figure). Neck stress {neck_mpa:.1f} MPa as drawn, across the layers")
print(f"assembly prop: {prop:.1f} mm tall, on the rear pocket walls of the bin below")
print("top guide force, backward: " + "; ".join(f"{k} {v:.2f} N" for k, v in guide.items())
      + f". Reverses only if head and beam weighed {reverse_at / HEAD_KG:.1f} times what is assumed")
print(f"top guide give: rail spanning {span:.0f} mm between socket centres {rail_mm_per_n * 1000:.1f} um/N ({rail_mm_per_n * (span_inner / span) ** 3 * 1000:.1f} between their inner edges, {span_inner:.0f} mm); lids on the bin fronts {shelf_mm_per_n * 1000:.1f} um/N "
      f"({shelf_mm_per_n * CREEP * 1000:.1f} after creep). Cup height moves {arm:.2f} mm per mm at the mast top; "
      f"working change {vary:.2f} N gives {vary * rail_mm_per_n * arm * 1000:.1f} um against {TOUCH_SD * 1000:.0f} um; breaks below a rail I of {rail_i_break:.0f} mm4")
print(f"lift stalled on a stack (switch failed): {stall_n:.0f} N at the cup; {guide_stall:.0f} N on the top guide; {crash_m / 1000:.1f} N m on an upper bin's shelf, "
      f"{crash_m / m_full:.0f} times its working load")
print(f"travel rule: a carried travel takes {rule_move:.2f} s longer on average between storage pockets (worst {max(extra_move):.2f} s); "
      f"filing a card {rule_file:.2f} s longer, {rule_file * 100 / 60:.1f} min per 100")
# ---- T-0126 (Amendment 2): what rides the top guide rail, how both rails are seated, stock lengths ---------------
# Heights are in the bin frame for the top level of an n-level wall (z = 0 at the underside of the bottom bins).
N = P.BLOCKS_HIGH
TOP = N * P.PITCH_Z_MM                                              # 200: underside of the lids
RAIL_Z0 = TOP - RAIL                                                # 180: underside of the top guide rail
SLOT_W, SLOT_W_MAX = 6.0, 6.3   # mm slot opening [verified: Alux page above, 2026-12-05, via T-0077]
SLOT_DEPTH = 5.5                # mm slot depth, face to cavity floor [verified: same page, via T-0077]
LIP_T = 1.8                     # mm slot lip thickness [assumed], on no page (T-0077)
LIP_LAND = 0.35                 # mm flat part of the lip's edge above the V chamfer [assumed]; the roller runs on it. Swept below
BRG_OD, BRG_ID, BRG_W = 5.0, 2.0, 2.5   # mm MR52ZZ [verified: https://vxb.com/products/mr52zz-bearing-2x5x2-5mm-miniature-shielded, 2026-12-05]
BRG_STATIC_N = 50.0             # N static radial rating, the lowest of three sources: 50 N [verified: https://www.zoro.com/ezo-ball-bearing-00787in-dia-11-lb-shielded-smr52zzp6mc3af2/i/G2402255, 2026-12-05];
                                # 60 N on the VXB page; 5 kgf (49 N) on SMB's data sheet
BRG_N = 2                       # two bearings stacked on one pin: a roller 5 mm tall
PIN_D, PIN_L = 2.0, 10.0        # mm dowel pin, DIN 6325 / ISO 8734A [verified: https://www.zoro.com/i/G3423631/, 2026-12-05]; its m6 tolerance is the standard's [assumed], not on the page
MAST_CUT = {2: 236.0}           # mm column length, two levels [assumed design value]: 4 mm shorter than the 240 first drawn, for the cap
CAP_BODY_TOP = RAIL_Z0 - 2.2    # 177.8: top of the cap's body, and foot of the roller
ROLLER_Z = (CAP_BODY_TOP, CAP_BODY_TOP + BRG_N * BRG_W)             # 177.8 to 182.8
TONGUE = (16.0, 4.6)            # mm backstop tongue beside the roller: along the wall, across the slot
REACH_ACCEL = M.LIMITS.max_accel  # mm/s2 [assumed] machine.cfg [printer] max_accel, as the twin reads it
E_STAR = 1 / ((1 - 0.3 ** 2) / E_STEEL + (1 - 0.33 ** 2) / E_ALU)   # MPa contact modulus, steel on aluminium [assumed] textbook
ALU_YIELD = 145.0               # MPa 6063-T5 [assumed] textbook; the makers' pages name no temper
WHEEL_N_PER_MM = 1000.0         # N/mm [assumed] one V-wheel pushed along its axle; nobody states it. Swept below
SOCKET_FIT = 0.2                # mm per side [assumed] until B-003

# 11. the follower: why the mast needs it, what it carries, what it tolerates
mast_top = -trough + 3.0 + MAST_CUT[N]                              # 172
check("mast column top under the cap's body", mast_top, CAP_BODY_TOP, CAP_BODY_TOP - mast_top >= 5.0, f"{CAP_BODY_TOP - mast_top:.1f} mm of plastic for the pin")
wheel_top_home = (N - 1) * P.PITCH_Z_MM + P.POCKET_WALL_TOP_MM + P.CARD_CLEARANCE_MM + 0.3 + P.HEAD_DROP_MM + 1.5 - 10.0   # after HOME the lift stands 1.5 higher (ICD-03)
wheel_axle_top = wheel_top_home - WHEEL_OD / 2                      # where the top lift wheels touch the column
check("top lift wheels still on the shorter column", wheel_axle_top, mast_top, mast_top - wheel_axle_top >= 5.0, "wheel contact is at its axle height")
check("pin in the cap", PIN_L - BRG_N * BRG_W, CAP_BODY_TOP - mast_top, PIN_L - BRG_N * BRG_W <= CAP_BODY_TOP - mast_top - 0.5)
play = SLOT_W - BRG_OD, SLOT_W_MAX - BRG_OD
check("roller in the slot: play, forward only (mm)", play[0], 0.5, play[0] >= 0.5, f"{play[0]:.1f} to {play[1]:.1f}; the load holds it on the rear lip")
rail_down = min(SLOT_DEPTH - (ROLLER_Z[1] - RAIL_Z0) - 0.3, RAIL_Z0 - CAP_BODY_TOP - 0.3)        # ceiling over the roller; rail underside onto the cap
rail_up = ROLLER_Z[1] - (RAIL_Z0 + LIP_T)                           # the lip's top edge still on the roller
check("follower: the rail may come down (mm)", rail_down, P.LID_CLEARANCE_MM, rail_down >= P.LID_CLEARANCE_MM - 1e-9,
      "all the room the beam has under the ceiling; ADR-0018 asks 1.0")
check("follower: the rail may rise (mm)", rail_up, 1.0, rail_up >= 1.0 - 1e-9, "ADR-0018 asks 1.0")
beam_h = (N - 1) * P.PITCH_Z_MM + P.POCKET_WALL_TOP_MM + P.CARD_CLEARANCE_MM + 0.3 + P.HEAD_DROP_MM + P.BEAM_BAND_MM / 2 + 11.0   # beam above the track rail's top (-11)
accel_n = HEAD_KG * REACH_ACCEL / 1000.0 * beam_h / GUIDE_H         # what the head starting or stopping along the beam adds or takes
check("top guide force with the head accelerating (N, backward)", g_lo - accel_n, 0.5, g_lo - accel_n > 0.5,
      f"never reverses; would at {g_lo * GUIDE_H / (HEAD_KG * beam_h):.0f} m/s2")
work_n = g_hi + accel_n
line = work_n / LIP_LAND                                            # N/mm on the land
hertz = math.sqrt(line * E_STAR / (math.pi * BRG_OD / 2))
land_min = work_n * E_STAR / (math.pi * BRG_OD / 2) / (1.6 * ALU_YIELD) ** 2
bed_in = max(0.0, land_min - LIP_LAND)                              # a 45 degree chamfer worn back this far leaves a land that carries the load
check("roller on the slot lip: bedding-in before the land carries it (mm)", bed_in, 0.1, bed_in <= 0.1,
      f"{hertz:.0f} MPa on a {LIP_LAND} mm land against {1.6 * ALU_YIELD:.0f}; a land of {land_min:.2f} mm carries it. Even a knife edge beds in {land_min:.2f} mm, once")
check("roller: working load against one bearing's static rating", work_n, BRG_STATIC_N, work_n * 10 <= BRG_STATIC_N, f"x{BRG_STATIC_N / work_n:.0f}")
check("roller at a lift stall (no current limit yet)", guide_stall, BRG_STATIC_N, guide_stall > BRG_STATIC_N,
      "OVER one bearing's rating: reason for the backstop tongue 0.2 mm behind the roller, and for T-0052's current limit")
pin_arm = RAIL_Z0 + LIP_T - LIP_LAND / 2 - CAP_BODY_TOP             # contact height above the cap's body
embed = PIN_L - BRG_N * BRG_W
def pin_seat_mpa(force):
    return force * (4 * embed + 6 * pin_arm) / (PIN_D * embed ** 2)   # edge pressure of a pin pressed into a blind hole
check("pin's printed seat, working (MPa)", pin_seat_mpa(work_n), 5.0, pin_seat_mpa(work_n) <= 5.0, "PLA, sustained [assumed limit]")

# without the follower the cart's four wheels on one rail are all that holds the mast upright
roll_k = 2 * WHEEL_N_PER_MM * RAIL ** 2 / 2                         # N mm per rad: two wheels a side, 20 mm apart across the rail
d_moment = vary * GUIDE_H                                           # what changes between rows and at a touch, as a moment on the cart
cup_lever = TRACK_Y - P.FRONT_ROW_Y_BIN_MM                          # 116.5
mast_slope = d_moment * beam_h / (E_ALU * RAIL_I)                   # the column bending below the lift carriage
without = d_moment / roll_k * cup_lever + mast_slope * (MAST_Y - P.FRONT_ROW_Y_BIN_MM)
with_f = vary * rail_mm_per_n * arm
lean = g_hi * GUIDE_H / roll_k * GUIDE_H                            # how far back the mast top would stand, free
check("cup height change WITHOUT the follower", without, TOUCH_SD, without > TOUCH_SD, "does NOT hold TH-H2: why the mast needs it")
wheel_break = 2 * d_moment * cup_lever / (RAIL ** 2 * max(TOUCH_SD / 2 - mast_slope * (MAST_Y - P.FRONT_ROW_Y_BIN_MM), 1e-9))
check("cup height change WITH the follower", with_f, TOUCH_SD, with_f < TOUCH_SD / 2, f"{without / with_f:.1f} times less")
wheel_play_gain = cup_lever / RAIL                                  # cup height per mm of play at one wheel row

# 12. the rails in their sockets, and what is sold
gap_end = (inside - RAIL_LEN) / 2                                   # 6.0 between each rail end and the end wall
engage = SOCKET_L - gap_end
CAP_GAP = 2.0                                                       # mm left at the cap end; the tower end is the datum stop
expansion = RAIL_LEN * (68e-6 - 23e-6) * 10                         # PLA shell against the aluminium rail, per 10 K [assumed coefficients]
CUT_TOL = 1.5                                                       # mm [assumed] length error of a hand-cut or bought rail
check("800 mm rail: under the cart at both ends of the track", RAIL_LEN, rail_need, rail_x0 <= -(well_from_edge + PLATE / 2) - 20 and rail_x1 >= last_col + PLATE / 2 + 20)
check("800 mm rail: engaged in each socket (mm)", engage, 20.0, engage - CAP_GAP >= 20.0)
check("800 mm rail: gap at the cap end takes the cut and the heat", CAP_GAP, CUT_TOL + expansion, CAP_GAP >= CUT_TOL + expansion - 1e-9,
      f"{CUT_TOL} cut + {expansion:.2f} per 10 K")
foll_lo, foll_hi = -well_from_edge - TONGUE[0] / 2, last_col + TONGUE[0] / 2
check("follower's travel between the sockets", foll_hi - foll_lo, (wall_x1 - SOCKET_L) - (wall_x0 + SOCKET_L),
      foll_lo >= wall_x0 + SOCKET_L + 20 and foll_hi <= wall_x1 - SOCKET_L - 20)
plate_hi = last_col + PLATE / 2
check("cap socket clear of the lift plate at the last column", wall_x1 - SOCKET_L - plate_hi, GAP, wall_x1 - SOCKET_L - plate_hi >= GAP)
SOCKET_Z0 = RAIL_Z0 - 2.0                                           # 178: underside of a socket's ledge
passing_top = max(-trough + 3.0 + 240.0, wheel_top_home)            # umbilical and screw as drawn (176); wheels and reach motor after HOME
check("socket ledge over everything that passes under it", SOCKET_Z0 - passing_top, GAP, SOCKET_Z0 - passing_top >= GAP - 1e-9)
ledge_mpa = (5 * g / 2) * 20 / 4 / (SOCKET_L * 2.0 ** 2 / 6)        # 5 kg on a lid's rear edge mid-wall: half to each socket, ledge bridging 20 mm
check("socket ledge under 5 kg on top (MPa)", ledge_mpa, 10.0, ledge_mpa <= 10.0, "PLA, sustained [assumed limit]")
col_250_top = -trough + 3.0 + 250.0
check("250 mm column uncut", col_250_top, RAIL_Z0, col_250_top > RAIL_Z0, "does NOT fit: its top would stand inside the top guide rail; cut to 236")
screw_y = depth + clear / 2                                         # 217.5: where the envelope draws the screw, mid-corridor
screw_200_top = -6.0 + 200.0
rail_front, web_front = MAST_Y - RAIL / 2, MAST_Y - RAIL / 2 - 2.0  # 219 rail face; 217 the tower socket's front web
screw_y_max = web_front - GAP - 4.0                                 # 211
check("200 mm screw untrimmed, where it is drawn", screw_y + 4.0, rail_front, screw_y + 4.0 > rail_front and screw_200_top > RAIL_Z0,
      f"does NOT fit: top at {screw_200_top:.0f} inside the rail's height, {screw_y + 4.0 - rail_front:.1f} mm under it. Fits with its axis at y <= {screw_y_max:.0f}")
check("200 mm screw untrimmed, axis moved forward: under the lid", screw_200_top, TOP, screw_200_top <= TOP - GAP)

print()
print(f"rails: {RAIL_LEN:.0f} mm, x {rail_x0:.0f} to {rail_x1:.0f}; {gap_end:.0f} mm to each end wall; sockets {SOCKET_L:.0f} mm; supports {span:.0f} mm apart by centres, {span_inner:.0f} by inner edges")
print(f"follower: column {MAST_CUT[N]:.0f} mm, top at {mast_top:.0f}; cap body to {CAP_BODY_TOP:.1f}; roller {BRG_N} x MR52ZZ at z {ROLLER_Z[0]:.1f} to {ROLLER_Z[1]:.1f}; "
      f"play {play[0]:.1f} to {play[1]:.1f} mm; rail may move -{rail_down:.1f} / +{rail_up:.1f} mm")
print(f"follower load: {g_lo - accel_n:.2f} to {work_n:.2f} N working (reach acceleration {accel_n:.2f} N); {guide_stall:.0f} N at a lift stall. "
      f"Lip contact {hertz:.0f} MPa on a {LIP_LAND} mm land (limit {1.6 * ALU_YIELD:.0f}; {math.sqrt(work_n / LIP_T * E_STAR / (math.pi * BRG_OD / 2)):.0f} MPa if the lip is square). "
      f"Pin seat {pin_seat_mpa(work_n):.1f} MPa working, {pin_seat_mpa(guide_stall):.0f} MPa at a stall")
print(f"cup height change between rows and at a touch: without the follower {without * 1000:.0f} um (wheels {WHEEL_N_PER_MM:.0f} N/mm [assumed]; "
      f"the column's own bending is {mast_slope * (MAST_Y - P.FRONT_ROW_Y_BIN_MM) * 1000:.0f} um of it; passes half of TH-H2 only above {wheel_break / 1000:.0f} kN/mm a wheel), "
      f"with it {with_f * 1000:.1f} um. Free, the mast top would lean {lean:.2f} mm back, and 0.05 mm of play at a wheel would move the cup {0.05 * wheel_play_gain:.2f} mm")
print(f"stock: a 250 mm column would top out at {col_250_top:.0f}, {col_250_top - RAIL_Z0:.0f} mm into the rail; an untrimmed 200 mm screw tops out at {screw_200_top:.0f} "
      f"and needs its axis at y <= {screw_y_max:.0f} (drawn at {screw_y:.1f})")
# ---- T-0069 (Amendment 4): what holds a tray shut and tells the service it is shut; the lift's home switch ---------
# Frame: the input/output bin's own (cad/parts/bin_shell.py): x across the bin, y from the front of the pocket block
# (front face at -3), z up from the bin's underside. Tray centres at x 36, 108, 180. Copied here, not imported, because
# this script does not build CAD; each carries its source.
_rows_from = len(rows)
IO_SHELL = 3.0                  # mm front wall [cad: bin_shell.py SHELL]
OPEN_TOP = 41.4                 # mm top of a tray's face opening: FACE_TOP + 0.3 [cad: bin_shell.py]
NECK_TOP_IO, HOLLOW_Z0 = 45.1, 48.1   # mm underside of the lintel at its neck; where its hollow starts at y = 0 [cad: bin_shell.py]
LINTEL_SLOPE_Y = (0.85, 16.0)   # mm the lintel's 45 degree underside runs from y 0.85 at z 45.1 to y 16 [cad: bin_shell.py]
BAY_HALF_IO, PX_IO = 35.15, 72.0  # mm half a tray bay, pocket pitch [cad: bin_shell.py]
MAG_SEAT = (6.1, 3.1)           # mm magnet seat across and deep [cad: bin_shell.py SEAT_D, SEAT_T]
TRAY_MAG_Z = 47.0               # mm [assumed design value] the pair's axis, above the opening
TRAY_GAP_MAG = 1.0              # mm between the two magnet faces: 0.1 recess in the flange, 0.9 in the wall (bin side seat 4.0 deep)
PULL_AT_1MM = 5.18              # N a 6 x 3 mm N48 pair at 1.0 mm [derived: lanes/cad/magnet_pull.py, seller's 10.1 N on steel verified there]
PULL_AT_3MM = 1.75              # N the same at 3.0 mm [derived: same]
FLANGE_T, FLANGE_TOP = 3.0, 54.0   # mm the face's new lip: thickness in front of the bin face, top edge [assumed design value]
SW = (12.8, 6.5, 5.8)           # mm D2F case: along x, along y (lever side toward -y), up z [verified: cad/bought/d2f.py, Omron sheet]
SW_OP, SW_OP_TOL, SW_OT, SW_FP = 6.8, 1.5, 0.55, 10.0   # mm hinge lever, from the case's mid line [verified: cad/bought/d2f.py]
SW_Z0 = 43.6                    # mm [assumed design value] floor of the switch pocket: 2.2 mm of wall over the opening
SW_YC = 7.0                     # mm [assumed design value] the case's mid line; slotted +-1.5 mm to set the trip
TRIP_OUT = 0.25                 # mm the tray is out when the switch opens [assumed design value]; TH-Y4 asks under 0.5
CARD_EDGE_Y = 2.6               # mm furthest forward a held card's edge comes [cad: bin_shell.py CARD_Y_MIN]
TRAY_KG_FULL = P.TRAY_LOADED_KG

check("tray magnet seat: wall over the opening (mm)", TRAY_MAG_Z - MAG_SEAT[0] / 2 - OPEN_TOP, 1.5, TRAY_MAG_Z - MAG_SEAT[0] / 2 - OPEN_TOP >= 1.5)
seat_back = -IO_SHELL + TRAY_GAP_MAG - 0.1 + MAG_SEAT[1]          # 0.8: the bin-side seat ends here
solid_back = LINTEL_SLOPE_Y[0] + (TRAY_MAG_Z + MAG_SEAT[0] / 2 - NECK_TOP_IO)   # the sloped underside's y at the seat's top edge
check("tray magnet seat: inside solid plastic (mm behind its end)", solid_back - seat_back, 0.8, solid_back - seat_back >= 0.8)
check("tray hold: pair pull against a full tray's weight along the slide (x)", PULL_AT_1MM / (TRAY_KG_FULL * g), 1.0, PULL_AT_1MM / (TRAY_KG_FULL * g) >= 1.5,
      "it holds the tray against its face; nothing pushes it out but a hand")
check("tray hold: pull-out force by a finger on the lip (N)", PULL_AT_1MM + FRICTION * TRAY_KG_FULL * g, 10.0, PULL_AT_1MM + FRICTION * TRAY_KG_FULL * g <= 10.0,
      "about half a kilogram [assumed comfortable limit 1 kg]")
check("tray hold: draws a tray home from 2 mm out (N)", PULL_AT_3MM, FRICTION * TRAY_KG_FULL * g, PULL_AT_3MM > FRICTION * TRAY_KG_FULL * g)
sw_top = SW_Z0 + SW[2]
check("seated switch pocket: wall over the opening (mm)", SW_Z0 - OPEN_TOP, 2.0, SW_Z0 - OPEN_TOP >= 2.0)
check("seated switch pocket: under the flange's top edge (mm)", FLANGE_TOP - sw_top, 2.0, FLANGE_TOP - sw_top >= 2.0, "the lip covers the pocket when the tray is shut")
sw_x = BAY_HALF_IO - 3.0 - SW[0]                                   # the case's inner end from the tray centre
check("seated switch and magnet side by side on one tray (mm)", sw_x - MAG_SEAT[0] / 2, 3.0, sw_x - MAG_SEAT[0] / 2 >= 3.0,
      "magnet at the tray centre; switch toward the tray's right, inside its own bay width")
tip_rest = SW_YC - SW_FP - 1.5  # worst case: may stand 1.5 mm proud of the bin face with the tray out; the nose meets it first
nose_tip = SW_YC - SW_OP + TRIP_OUT
check("seated switch: lever pressed past its trip when seated (mm)", TRIP_OUT, SW_OT, TRIP_OUT <= SW_OT, f"nose reaches y {nose_tip:.2f}; OT min {SW_OT}")
check("seated switch: opens before the tray is 0.5 mm out (TH-Y4)", TRIP_OUT, 0.5, TRIP_OUT < 0.5, f"needs the switch set within +-{0.5 - TRIP_OUT:.2f} mm: slotted holes, a feeler at assembly")
check("seated switch: nose in front of a held card's path (mm)", CARD_EDGE_Y - nose_tip, GAP, CARD_EDGE_Y - nose_tip >= GAP,
      "the nose, switch and magnet stand above the walls only in front of y 2.6, where a held card never comes")

# the lift's home switch (ADR-0020) beside the beam, and its stop in the tower
FLAT_HALF = 31.75 / 2           # mm half the beam's steel flat: ADR-0016 Amendment 3 (T-0055, PR #152), [verified] there
HS_X = (-(FLAT_HALF) - 2.0 - 5.8, -(FLAT_HALF) - 2.0)            # case across x beside the flat: -23.7 to -17.9 from the mast
HS_Y = (181.0, 181.0 + SW[0])                                      # along y, over the rear pocket row, in front of y 194
check("Z home switch: over the bins, not the corridor (mm in front of y 194)", 194.0 - HS_Y[1], 0.0, HS_Y[1] <= 194.0)
check("Z home switch: 2 mm from the flat", -(FLAT_HALF) - HS_X[1], GAP, -(FLAT_HALF) - HS_X[1] >= GAP - 1e-9)
case_mid = P.BEAM_BAND_MM + P.LID_CLEARANCE_MM - 1.0 - SW_OP                 # trips with the lever's tip 0.9 mm under the ceiling at travel + 1.0
check("Z home switch: case inside the band", case_mid + SW[1] / 2, P.BEAM_BAND_MM, case_mid + SW[1] / 2 <= P.BEAM_BAND_MM and case_mid - SW[1] / 2 >= 0.0,
      f"case b + {case_mid - SW[1] / 2:.2f} to b + {case_mid + SW[1] / 2:.2f}")
check("Z home switch: overtravel left at the ceiling (mm)", P.LID_CLEARANCE_MM - 1.0, SW_OT, P.LID_CLEARANCE_MM - 1.0 >= SW_OT,
      "0.9 mm between the trip and the beam's band touching the ceiling, against OT min 0.55")
HS_STOP_X = (P.WELL_X_MM + P.PITCH_X_MM / 2) + HS_X[0] - 1.0, (P.WELL_X_MM + P.PITCH_X_MM / 2) + HS_X[1]
band_top_trip = TOP - P.LID_CLEARANCE_MM + 1.0 + 0.04            # the beam loop's tube (Amendment 3) tops out 0.04 over the band
check("Z home stop in the tower: over everything of the lift at the trip (mm)", TOP - band_top_trip, 0.5, TOP - band_top_trip >= 0.5,
      f"stop x {HS_STOP_X[0]:.1f} to {HS_STOP_X[1]:.1f}, y 180 to 195, underside at z {TOP:.0f}; it sits in a 2 mm recess of the tower lid")

print()
for name, value, limit, verdict, note in rows[_rows_from:]:
    print(f"{name:<92}{value:9.2f}{limit:9.2f}  {verdict}" + (f"  ({note})" if note else ""))
print(f"tray hold: one magnet pair a tray at z {TRAY_MAG_Z}, {TRAY_GAP_MAG} mm apart, {PULL_AT_1MM} N; pull-out about {(PULL_AT_1MM + FRICTION * TRAY_KG_FULL * g) / g * 1000:.0f} g. "
      f"Seated switch: D2F in a pocket at z {SW_Z0} to {sw_top:.1f}, case mid y {SW_YC} +-1.5, opens {TRIP_OUT} mm out")
print(f"Z home switch: x {HS_X[0]:.1f} to {HS_X[1]:.1f} from the mast, y {HS_Y[0]:.0f} to {HS_Y[1]:.1f}, case b + {case_mid - SW[1] / 2:.2f} to b + {case_mid + SW[1] / 2:.2f}; "
      f"stop in the tower at x {HS_STOP_X[0]:.1f} to {HS_STOP_X[1]:.1f} (bin frame), underside in the ceiling plane z {TOP:.0f}")
if fails:
    sys.exit("section check FAILED: " + "; ".join(fails))
print("section check passed")
