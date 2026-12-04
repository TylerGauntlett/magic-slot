#!/usr/bin/env python3
"""Arithmetic behind ADR-0016 (T-0064): does the retriever fit inside the enclosed bins?

    python3 lanes/mech/section_check.py        prints every stack-up and fails on any that does not fit

Reads `simulation/twin/params.py`; the other inputs are the constants below, each with its evidence tag.
This is arithmetic on a layout, not a drawing and not evidence for contact physics: nothing here is measured.
Coordinates: X along the wall from the first bin's left edge; Y from the bin's front face (0) to its back (244);
Z up from the underside of the bottom bins (the top of the base module).
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "simulation" / "twin"))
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
BEND_R = {"x": 40.0, "z": 20.0, "y": 15.0}  # [assumed] loop radii; the 4 mm tube's rated bend radius is NOT verified

rows = []
fails = []


def check(name, value, limit, ok, note=""):
    rows.append((name, value, limit, "ok" if ok else "FAIL", note))
    if not ok:
        fails.append(name)


depth = P.PITCH_Y_MM * P.POCKET_ROWS_PER_BLOCK                 # 194
bin_w = P.PITCH_X_MM * P.POCKET_COLS_PER_BLOCK                 # 216
bin_d = depth + P.ENCLOSURE_CORRIDOR_MM                        # 244
clear = P.ENCLOSURE_CORRIDOR_MM - P.ENCLOSURE_SHELL_MM         # 47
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
check("tray pop on release, full", pop, P.TRAY_POP_MM, pop >= P.TRAY_POP_MM)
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

print(f"{'check':58} {'value':>8} {'limit':>8}  result")
for name, value, limit, res, note in rows:
    print(f"{name:58} {value:8.1f} {limit:8.1f}  {res}{'  (' + note + ')' if note else ''}")
print()
print(f"MVP outside: {outer:.0f} wide x {bin_d:.0f} deep x {H + P.ENCLOSURE_BASE_MM + P.ENCLOSURE_SHELL_MM:.0f} tall (tower {P.ENCLOSURE_TOWER_MM:.0f} + 3 bins + cap {P.ENCLOSURE_ENDCAP_MM:.0f})")
for n, v in lift.items():
    print(f"{n} levels: lift travel {v['travel']:.1f} mm, mast {v['mast']:.0f} mm, screw {v['screw']:.0f} mm")
print(f"beam: root to front-row cup {L:.1f} mm; droop " + ", ".join(f"{k} {v:.3f} mm" for k, v in droop.items()))
print(f"tray: holds shut with {hold:.1f} N, pops {pop:.1f} mm full; droop {tray_droop:.2f} mm (two stages), {single:.2f} mm (one stage, 70 mm travel)")
print(f"level change: mean extra track travel {detour:.0f} mm = {detour / P.TRACK_SPEED_MM_S:.1f} s at {P.TRACK_SPEED_MM_S:.0f} mm/s; "
      f"intake from the feed tray {intake:.0f} mm = {intake / P.TRACK_SPEED_MM_S:.1f} s")
print(f"tube: {tube(3, 2):.0f} mm (3 x 2), {tube(4, 3):.0f} mm (4 x 3) of the 2000 mm piece")
if fails:
    sys.exit("section check FAILED: " + "; ".join(fails))
print("section check passed")
